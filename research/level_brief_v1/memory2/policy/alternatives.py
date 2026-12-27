"""Recall neglected alternatives from this game's observations, without consulting a solver.

The memory consumes acknowledged transitions only. It cannot see a game ID, a
budget, unplayed moves, other runs or even the model's claims about progress.
The policy attaches a short-lived cue to an otherwise ordinary layered turn.
"""
from collections import deque
from dataclasses import dataclass
import json

import numpy as np

from research.claude_arc_v1.policy import Policy


def bounds(mask):
    y, x = np.nonzero(mask)
    if len(y):
        return (int(x.min()), int(y.min()), int(x.max()), int(y.max()))


def crop(a, box):
    x, y, u, v = box
    return a[y:v+1, x:u+1]


def center(box):
    x, y, u, v = box
    return ((x + u) // 2, (y + v) // 2)


def inside(point, box):
    x, y, u, v = box
    return x <= point[0] <= u and y <= point[1] <= v


def pixels(a):
    return [''.join(format(int(c), 'x') for c in row) for row in a]


def move(action):
    if action['action_id'] == 6:
        d = action['action_data']
        return (d['x'], d['y'])
    return action['action_id']


def inner(a, box):
    x, y, u, v = box
    return x > 0 and y > 0 and u < a.shape[1]-1 and v < a.shape[0]-1


def around(box):
    x, y, u, v = box
    return x-1, y-1, u+1, v+1


def view(a):
    """Ignore only simple edge bars in view comparisons, never the board sent to the model."""
    result = a.copy()
    for oriented, out in ((a, result), (a[::-1], result[::-1]), (a.T, result.T), (a.T[::-1], result.T[::-1])):
        strip = oriented[0]
        if np.count_nonzero(strip[1:] != strip[:-1]) <= 1:
            width = 1
            while width < len(oriented) // 16 and np.array_equal(strip, oriented[width]):
                width += 1
            out[:width] = 0
    return result


def moving_effect(a, frames, clicks):
    """Bounding boxes of a travelling transient, excluding the input area and lasting edits."""
    if len(frames) < 3 or any(f.shape != a.shape for f in frames):
        return []
    xs, ys = zip(*clicks)
    stable = a == frames[-1]
    # Mask an animated control cluster. A path must move away from that cluster.
    pad = max(1, min(a.shape) // 16)
    stable[max(0, min(ys)-pad):max(ys)+pad+1, max(0, min(xs)-pad):max(xs)+pad+1] = False
    path = []
    for mid in frames[:-1]:
        box = bounds((a != mid) & stable)
        if box:
            if crop(a, box).size > a.size // 8:
                return []
            if not path or box != path[-1]:
                path.append(box)
    return path if len(path) >= 3 and center(path[0]) != center(path[-1]) else []


@dataclass
class Cue:
    kind: str
    facts: dict
    until: int
    reconsidered: bool = False
    reminded: bool = False


GUIDANCE = {
    'return': (
        'The view at the return matched an earlier one ignoring possible edge counters. The recorded inputs took '
        'a distinct region out of sight. '
        'Visibility alone cannot show it was lost. Before leaving again, test interacting with it here. '
        'If a selection reveals a new destination, check that option before moving on.'),
    'reset': (
        'A moving color disappeared after this local interaction and stayed absent until the attempt ended. '
        'It is visible again. Was that useful? If it removed interference, reproduce the setup early, '
        'allowing for a different location. Infer the relative positions and what changed just before it.'),
}
COMMON = (' Treat this as a hypothesis. Keep the test in mind until you see a distinguishing outcome. '
          'In thing_check if present, explain the change you are testing, or give concrete evidence '
          'for keeping your plan. Coordinates are [x,y], boxes are inclusive [left,top,right,bottom]. '
          'Inputs are action numbers or click coordinates.')


class Alternatives:
    """One rolling window of recent evidence plus sparse memories of exceptional transitions."""

    def __init__(self, window):
        self.window = max(2, window)
        self.new_level()

    def new_level(self):
        self.used = set()
        self.visits = deque(maxlen=self.window * 2)
        self.reset_attempt()

    def reset_attempt(self):
        self.recent = deque(maxlen=self.window)
        self.losses = {}
        self.cue = self.reminder = None

    def offer(self, kind, facts, n, duration=None):
        if kind not in self.used and not self.cue:
            self.used.add(kind)
            self.cue = Cue(kind, facts, n + (duration or self.window))

    def observe(self, n, a, action, frames, state, advanced):
        """n is the number of acknowledged actions in this game, including this action."""
        b = frames[-1]
        if advanced or a.ndim != 2 or b.shape != a.shape or not b.size:
            self.new_level()
            return
        key = move(action)
        if key == 0:
            self.on_reset(n, b)
            return
        if state != 'NOT_FINISHED':
            self.cue = None
            return
        if self.cue and n >= self.cue.until:
            if not self.cue.reminded and self.cue.kind == 'reset':
                self.reminder = self.cue
            self.cue = None
        if self.visits:
            at, _, route = self.visits[-1]
            if n == at + len(route) + 1 and len(route) < self.window:
                route.append((key, set(np.unique(b))))
        self.track_loss(n, a, b, key)
        self.recent.append((n, a.copy(), key))
        if np.count_nonzero(a != b) >= a.size / 4:
            self.arrive(n, b)
        self.refresh(n, b)

    def track_loss(self, n, a, b, key):
        if 'reset' in self.used:
            return
        for color in list(self.losses):
            if np.any(b == color):
                del self.losses[color]
        if len(self.recent) < self.window or np.count_nonzero(a != b) > a.size // 8:
            return
        for c in np.setdiff1d(a, b):
            box = bounds(a == c)
            if not inner(a, box) or crop(a, box).size > a.size // 16:
                continue
            past = [bounds(old == c) for _, old, _ in self.recent]
            if None in past or len({center(p) for p in past}) < 2:
                continue
            x, y, u, v = box
            # Keep the contact and its immediate surroundings, even if other notes are overwritten.
            pad = min(5, max(u-x+1, v-y+1) * 2)
            area = max(0, x-pad), max(0, y-pad), min(a.shape[1]-1, u+pad), min(a.shape[0]-1, v+pad)
            self.losses[int(c)] = (n, dict(at=f't{n}', color=format(c, 'x'), box=box,
                                           contact=pixels(crop(a, around(box))),
                                           previous_action=self.recent[-1][2], action=key, area=area,
                                           before=pixels(crop(a, area)), after=pixels(crop(b, area))))

    def on_reset(self, n, board):
        losses = self.losses
        self.reset_attempt()
        for c, (when, event) in reversed(losses.items()):
            # Do not count the terminal frame or the RESET as playable observations.
            if n-when-2 >= self.window and np.any(board == c):
                self.offer('reset', dict(event, absent_for=n-when-2, visible_now=bounds(board == c)), n)
                break

    def arrive(self, n, b):
        """Record a decision after a large view change and inspect the earlier departure on return."""
        if 'return' not in self.used:
            for at, prior, route in self.visits:
                if (len(route) < 2 or n-at <= self.window or not np.array_equal(view(prior), view(b))):
                    continue
                for color in sorted(set(np.unique(prior)) - route[-1][1]):
                    box = bounds(prior == color)
                    if (not inner(prior, box) or crop(prior, box).size > prior.size // 16
                            or any(isinstance(k, tuple) and inside(k, box) for k, _ in route)):
                        continue
                    self.offer('return', dict(earlier=f'o{at}', returned_at=f'o{n}', then=[k for k, _ in route],
                                             color=format(color, 'x'), left_view=box), n, 2)
                    break
        self.visits.append((n, b.copy(), []))

    def refresh(self, n, b):
        # The approach can outlast the history window. Reopen the evidence for
        # one decision if the earlier interaction becomes available again.
        if self.reminder:
            item = self.reminder
            facts = item.facts
            current = bounds(b == int(facts['color'], 16))
            if not current:
                self.reminder = None
            ready = current and inner(b, current) and pixels(crop(b, around(current))) == facts['contact']
            if self.reminder and ready and not self.cue:
                self.cue, self.reminder = item, None
                item.reminded, item.until = True, n+1
        if self.cue and self.cue.kind == 'reset':
            facts = self.cue.facts
            facts['visible_now'] = bounds(b == int(facts['color'], 16))
            if not facts['visible_now']:
                self.cue = None


class AlternativePolicy(Policy):
    """Reconsider at most one repeated proposal per cue, within the existing retry budget."""

    def __init__(self, config, budget=None):
        super().__init__(config)
        self.alternatives = Alternatives(config.history_limit)
        self.budget = budget
        self.first_call = None

    def observe(self, before, decision, after, answer):
        row = super().observe(before, decision, after, answer)
        self.alternatives.observe(len(self.history), before.latest_frame, row['action'], after.frames,
                                  after.state.name, row['observed']['level_increased'])
        return row

    def request(self, observation, rejection=None, recovery=None, **kwargs):
        request = super().request(observation, rejection, recovery, **kwargs)
        cue = self.alternatives.cue
        self.first_call = None
        if not cue or observation.state.name != 'NOT_FINISHED':
            return request
        message = request['messages'][1]
        body = json.loads(message['content'])
        body['evidence']['alternative'] = dict(kind=cue.kind, **cue.facts)
        if cue.reminded:
            body['evidence']['alternative']['setup_seen_again'] = True
        body['procedure'].append(GUIDANCE[cue.kind] + COMMON)
        if (self.budget and self.config.model_retries_per_action and not rejection
                and not cue.reconsidered and cue.kind == 'return' and self.looks_shown):
            self.first_call = self.budget.calls + 1
            body['procedure'].append(
                'If deliberately repeating an earlier input from the same view, start thing_check '
                'with KEEP and explain what makes the repeat useful.')
        message['content'] = json.dumps(body, separators=(',', ':'), allow_nan=False)
        return request

    def parse(self, text, observation, recovery=None):
        decision, answer = super().parse(text, observation, recovery)
        cue = self.alternatives.cue
        # A timeout can reuse the request without calling request() again. Never
        # spend a second retry or the last available model call on reconsideration.
        if (cue and not cue.reconsidered and self.first_call is not None
                and self.budget.calls == self.first_call < self.config.max_model_calls
                and not answer.get('thing_check', '').lstrip().upper().startswith('KEEP ')):
            conflict = self.repeated(observation.latest_frame, answer['action'])
            if conflict:
                cue.reconsidered = True
                raise ValueError(f'This input repeats {conflict} from a matching view, ignoring possible edge '
                                 'counters. No action was sent. Check evidence.alternative before proceeding. '
                                 'Test a different setup or explain why repeating is useful in thing_check.')
        return decision, answer

    def repeated(self, board, action):
        """Only reconsider the first input of a previous departure."""
        cue = self.alternatives.cue
        if cue.kind != 'return' or move(action) != cue.facts['then'][0]:
            return None
        now = view(board)
        for row in reversed(self.history):
            if row['observed']['level_increased']:
                break
            if row['action'] == action and np.array_equal(now, view(np.asarray(row['before']['frames'][-1]))):
                return row['transition_id']
        return None
