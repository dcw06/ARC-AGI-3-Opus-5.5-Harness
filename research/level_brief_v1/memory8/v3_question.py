"""Memory.8D. One model-proposed question for the current attempt."""
from copy import deepcopy
import re

from .v3_route import LIMIT, valid_text


GUIDE = 'Keep one unresolved question when useful. Choose each action independently.'
FIELDS = {
    'open': ('question', 'test', 'expect'),
    'revise': ('test', 'expect'),
    'resolve': ('reason',),
    'drop': ('reason',),
}


def schema():
    text = dict(type='string', minLength=1, maxLength=LIMIT)
    variants = []
    for op, fields in FIELDS.items():
        required = ['op', *fields]
        if op == 'resolve':
            required.append('basis')
        props = dict(op=dict(type='string', enum=[op]), **{key: text for key in fields})
        props['basis'] = dict(type='array', minItems=int(op == 'resolve'), maxItems=4,
                              items=dict(type='string', minLength=2, maxLength=16))
        variants.append(dict(type='object', additionalProperties=False, required=required, properties=props))
    return dict(anyOf=variants)


class PendingQuestion:
    def __init__(self):
        self.active = None
        self.start = 0

    def prompt(self, body):
        body['procedure'].append(GUIDE)
        body['output_contract']['pending_question'] = dict(
            op='Optional. Omit to keep the question for this attempt. Use open if empty, else revise, resolve or drop. '
               f'Text <= {LIMIT} chars.',
            question='open only. What remains uncertain?',
            test='open or revise. One possible way to check',
            expect='open or revise. What observation would be informative?',
            reason='resolve or drop. Answer or reason to abandon',
            basis=['Up to 4 distinct prior tN in this attempt. Required for resolve. Omit on revise to keep.'])
        if self.active:
            body['evidence']['pending_question'] = deepcopy(self.active)

    def observe(self, row, answer, n):
        """Apply an edit only after acknowledgement. It was written before transition tN."""
        after = row['after']
        if (not row['action']['action_id'] or after.get('full_reset') or after['state'] != 'NOT_FINISHED'
                or after['levels_completed'] != row['before']['levels_completed']):
            self.active = None
            self.start = n
            return

        edit = answer.get('pending_question')
        if not isinstance(edit, dict):
            return
        op = edit.get('op')
        if not isinstance(op, str) or op not in FIELDS:
            return
        if (op == 'open') != (self.active is None):
            return
        fields = FIELDS[op]
        if set(edit) - {'op', 'basis'} != set(fields) or not all(valid_text(edit[key]) for key in fields):
            return
        refs = edit.get('basis', [])
        if not isinstance(refs, list) or len(refs) > 4 or (op == 'resolve' and not refs):
            return
        # Transition IDs are consecutive. Check only the supplied IDs, before the carrying action.
        for ref in refs:
            if (not isinstance(ref, str) or not re.fullmatch(r't[1-9][0-9]{0,14}', ref)
                    or not self.start < int(ref[1:]) < n):
                return
        if len(set(refs)) != len(refs):
            return

        if op == 'open':
            self.active = dict(question=edit['question'], opened_at=f'o{n-1}', basis=[])
        elif op in ('resolve', 'drop'):
            self.active = None
            return
        # A revision changes the proposed test, never the question it was meant to answer.
        self.active.update(test=edit['test'], expect=edit['expect'], as_of=f'o{n-1}')
        if 'basis' in edit:
            self.active['basis'] = list(refs)
