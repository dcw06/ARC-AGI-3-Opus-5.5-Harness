"""An optional, short forecast for one attempt. Only the model selects actions."""
from copy import deepcopy


HORIZON = 3
LIMIT = 160
MAX_CONSTRAINTS = 3

GUIDE = (
    'For interacting goals or a difficult route, use route to plan to the next observable checkpoint. '
    'Work backward from the goal: which prerequisite must come first, and what must remain true for '
    'the other goals to stay reachable? Include those conditions in constraints. Forecast only as far '
    'as you can check. Stop at uncertainty and choose an informative move rather than solving the whole '
    'level now. Omit route for simple moves.'
)
FOLLOW = (
    'Treat evidence.route as a forecast. Compare last.expect to the actual result in history and check '
    'every constraint on the current board. A changed frame alone proves nothing. If still sound, choose '
    'the next input as action and omit route. If blocked, unsafe, or a prerequisite changed, replace '
    'the route or choose a different action. At a checkpoint, recheck the other goals. Only action runs.'
)


def schema():
    short = dict(type='string', minLength=1, maxLength=LIMIT)
    step = dict(type='object', additionalProperties=False, required=['input', 'expect'],
                properties=dict(input=dict(type='array', minItems=1, maxItems=3,
                                           items=dict(type='integer', minimum=0, maximum=63)),
                                expect=short))
    return dict(type='object', additionalProperties=False,
                required=['checkpoint', 'constraints', 'expect', 'then'],
                properties=dict(checkpoint=short, constraints=dict(type='array', maxItems=MAX_CONSTRAINTS,
                                                                    items=short),
                                expect=short, then=dict(type='array', maxItems=HORIZON, items=step)))


def valid_text(s):
    return isinstance(s, str) and bool(s.strip()) and len(s) <= LIMIT


def valid_step(step):
    if not isinstance(step, dict) or set(step) != {'input', 'expect'} or not valid_text(step['expect']):
        return False
    a = step['input']
    return (isinstance(a, list) and 1 <= len(a) <= 3 and all(type(x) is int and 0 <= x <= 63 for x in a)
            and 1 <= a[0] <= 7 and len(a) == (3 if a[0] == 6 else 1))


def valid(value):
    if not isinstance(value, dict) or set(value) != {'checkpoint', 'constraints', 'expect', 'then'}:
        return False
    limits, steps = value['constraints'], value['then']
    return (valid_text(value['checkpoint']) and valid_text(value['expect'])
            and isinstance(limits, list) and len(limits) <= MAX_CONSTRAINTS and all(map(valid_text, limits))
            and isinstance(steps, list) and len(steps) <= HORIZON and all(map(valid_step, steps)))


def compact(action):
    key = action['action_id']
    if key == 6:
        return [key, action['action_data']['x'], action['action_data']['y']]
    return [key]


class Route:
    def __init__(self):
        self.active = None

    def prompt(self, body):
        body['output_contract']['route'] = dict(
            checkpoint=f'Optional route object. Next visible subgoal. Each string at most {LIMIT} characters.',
            constraints=[f'Up to {MAX_CONSTRAINTS} conditions to preserve or prerequisites to satisfy'],
            expect='Visible result of the action chosen NOW',
            then=[dict(input=f'Up to {HORIZON} FUTURE steps, each input [action_id] or [6,x,y]. Use [] for then if unsure.',
                       expect='Checkable outcome of this future input')])
        body['procedure'].append(GUIDE)
        if self.active:
            body['evidence']['route'] = deepcopy(self.active)
            body['procedure'].append(FOLLOW)

    def observe(self, row, answer):
        """Called only on acknowledgement. Never infer a successful subgoal from pixel changes."""
        action = row['action']
        if (not action['action_id'] or row['observed']['level_increased']
                or row['after']['state'] != 'NOT_FINISHED' or row['after'].get('full_reset')):
            self.active = None
            return

        chosen = compact(action)
        if 'route' in answer:
            draft = answer['route']
            if not valid(draft):
                self.active = None  # A bad optional forecast should never invalidate a legal action.
                return
            record = deepcopy(draft)
            expect = record.pop('expect')
            record['from'] = row['transition_id']
        elif self.active and self.active['then'] and self.active['then'][0]['input'] == chosen:
            record = self.active
            expect = record['then'].pop(0)['expect']
        else:
            self.active = None
            return

        record['last'] = dict(after=row['transition_id'], input=chosen, expect=expect)
        # Show the last expectation once for review, but never suggest an unavailable
        # action or advance a suffix on an unchanged board, including transient motion.
        if not row['observed']['final_frame_changed']:
            record['then'] = []
            record['review'] = 'Same final board. Recheck the outcome before planning further.'
        elif record['then'] and record['then'][0]['input'][0] not in row['after']['available_actions']:
            record['then'] = []
            record['review'] = 'Next input unavailable. Check prerequisites again.'
        self.active = record
