"""Memory.4. Keep a level-local strategy across controller resets, never a move queue."""
from copy import deepcopy

from .v3_route import LIMIT, compact, valid, valid_text


REVIEW = (
    'Review the failed attempt in evidence.retry. Sampled aims were forecasts, not confirmed progress. '
    'Use observed results to identify what worked and the earliest choice worth changing, which may '
    'precede the loss. Write retry_plan if useful. If a previous change failed, revise it. '
    'Do not assume the last input caused the loss. Use unknown for rethink if you cannot locate '
    'the choice. Do not name the opening just because you plan to change something later.'
)
FOLLOW = (
    'Treat retry as provisional. Preserve useful subgoals only if the setup still fits. Check for the '
    'decision to rethink before repeating it. Matching views may hide different states. '
    'Choose each input independently. Revise retry_plan if contradicted.'
)


def schema():
    short = dict(type='string', minLength=1, maxLength=LIMIT)
    return dict(type='object', additionalProperties=False, required=['keep', 'rethink', 'change'],
                properties=dict(keep=short, rethink=dict(type='string', minLength=2, maxLength=16),
                                change=short))


def same_view(a, b):
    return (a['frames'][-1] == b['frames'][-1]
            and a['available_actions'] == b['available_actions'])


def fact(row):
    return dict(at=row['transition_id'], input=compact(row['action']),
                final_frame_changed=row['observed']['final_frame_changed'])


class Retry:
    """Reference acknowledged history rows. Only the last failed attempt can anchor a new plan."""

    def __init__(self):
        self._clear()

    def _clear(self):
        self.start = None
        self.current = []
        self.failed = []
        self.plan = None
        self.previous = None
        self.matched = False

    def _review(self):
        # Sample in time order so a long tail cannot crowd out the opening.
        aims = [(row, aim) for row, aim in self.failed if aim]
        sample = sorted({i * (len(aims)-1) // 3 for i in range(4)}) if aims else []
        review = dict(actions=len(self.failed), first=self.failed[0][0]['transition_id'],
                      game_over=fact(self.failed[-1][0]),
                      sampled_aims=[dict(fact(aims[i][0]), aim=aims[i][1]) for i in sample])
        if self.previous:
            review['prior_plan_for_failed_attempt'] = self.previous
        return review

    def prompt(self, body):
        if not self.failed:
            return
        first = not self.current
        cue = self._review() if first else {}
        if self.plan:
            cue['plan'] = self.plan
        if self.matched:
            cue['same_visible_prefix_actions'] = len(self.current)
        board = self.start if first else self.current[-1][0]['after']
        last = self.failed[-1][0]
        if same_view(board, last['before']):
            cue['same_view_before_game_over'] = fact(last)
        if self.plan and self.plan['rethink'] != 'unknown':
            pivot = self._pivot(self.plan['rethink'])
            if same_view(board, pivot['before']):
                cue['same_view_before_rethink'] = fact(pivot)
            recent = self.current[-1][0]
            if (recent['action'] == pivot['action'] and same_view(recent['before'], pivot['before'])):
                cue['repeated_rethink_input'] = dict(
                    earlier=pivot['transition_id'], now=recent['transition_id'],
                    same_visible_result=same_view(recent['after'], pivot['after']))
        if not cue:
            return
        body['evidence']['retry'] = deepcopy(cue)
        body['procedure'].append(REVIEW if first else FOLLOW)
        if 'repeated_rethink_input' in cue:
            body['procedure'].append(
                'You just repeated the input marked for reconsideration. If it still makes sense, '
                'revise retry_plan to explain what to keep and where to change course. '
                'Otherwise reconsider the next step now.')
        body['output_contract']['retry_plan'] = dict(
            keep=f'Optional plan for this attempt. What worked and under which conditions, or unknown. Text <= {LIMIT} chars.',
            rethink='First input you intend to change in the last failed attempt (tN), or unknown.',
            change=f'What to try differently and when to abandon it, <= {LIMIT} chars.')

    def _pivot(self, ref):
        return next((row for row, _ in self.failed if row['transition_id'] == ref), None)

    def _accept(self, draft):
        if not isinstance(draft, dict) or set(draft) != {'keep', 'rethink', 'change'}:
            return
        ref = draft['rethink']
        if (valid_text(draft['keep']) and valid_text(draft['change'])
                and isinstance(ref, str) and len(ref) <= 16
                and (ref == 'unknown' or self._pivot(ref) is not None)):
            self.plan = draft.copy()

    def observe(self, row, answer, route):
        """Called after route.observe. A loss is reviewed only after a same-level reset."""
        after = row['after']
        if (row['observed']['level_increased'] or after.get('full_reset')
                or after['levels_completed'] != row['before']['levels_completed']
                or after['state'] not in ('NOT_FINISHED', 'GAME_OVER')):
            self._clear()
            return
        if not row['action']['action_id']:
            if (not self.current or self.current[-1][0]['after']['state'] != 'GAME_OVER'
                    or after['state'] != 'NOT_FINISHED'):
                self._clear()
                return
            self.failed, self.current = self.current, []
            self.previous, self.plan = self.plan, None
            self.start = after
            self.matched = same_view(after, self.failed[0][0]['before'])
            return

        if self.failed and 'retry_plan' in answer:
            self._accept(answer['retry_plan'])
        if self.matched:
            prior = self.failed[len(self.current)][0]
            self.matched = (row['action'] == prior['action']
                            and same_view(after, prior['after'])
                            and len(self.current)+1 < len(self.failed))
        # The route clears on a loss. Preserve the intended checkpoint separately if valid.
        aim = route['checkpoint'] if route else None
        if after['state'] == 'GAME_OVER' and valid(answer.get('route')):
            aim = answer['route']['checkpoint']
        self.current.append((row, aim))
