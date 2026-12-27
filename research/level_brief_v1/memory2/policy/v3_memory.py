"""Prioritize additions to revised V3's bounded rule store using observed play only."""
from collections import Counter
import re

from .experiments import wording


def claim(text):
    # Keep case, punctuation, coordinates, operators and negations significant.
    return ' '.join(text.split())


def phrases(text):
    words = re.findall(r'[^\W\d_]+', text.casefold())
    return set(zip(words, words[1:], words[2:]))


class RuleManager:
    def __init__(self, policy):
        self.policy = policy
        self.last = []

    def candidates(self, level, reserved=()):
        """Return eligible slots in eviction order. Similarity breaks ties, never merges claims."""
        p = self.policy
        active = {f't{item.source.n}' for item in p.interactions.saved
                  if not item.misses and not item.claim.get('later_disputed')}
        referenced = set(reserved)
        for h in p.hypotheses:
            if h['status'] != 'contradicted':
                referenced.update(int(n) for n in re.findall(r'\brule\s*#?\s*(\d{1,2})\b',
                                                              h['statement'], re.I))
            if h['status'] == 'supported_locally':
                active.update('t' + ref[1:] for ref in h['evidence_ids'] if ref != 'o0')
        brief = p.record.notes.get('brief')
        if brief:
            active.update(brief.basis)
        recent = len(p.history) - p.config.history_limit
        # A common phrase can describe different controls. Prefer freeing a
        # repeated observation, then a control covered elsewhere, before using text.
        def control(ref):
            return p.history[int(ref[1:])-1]['action']['action_id']

        sources = Counter()
        controls = Counter()
        for i in range(1, len(p.rules)+1):
            note = p.record.notes.get(f'rule:{i}')
            if note and i not in reserved:
                sources.update(note.basis)
                controls.update({control(t) for t in note.basis})
        texts = [phrases(r['rule']) for r in p.rules]
        counts = Counter(part for parts in texts for part in parts)
        ranked = []
        for number, rule in enumerate(p.rules, 1):
            note = p.record.notes.get(f'rule:{number}')
            if (number in referenced or note is None
                    or note.written >= recent or active.intersection(note.basis)):
                continue
            if any(p.history[int(ref[1:])-1]['observed']['level_increased'] for ref in note.basis):
                continue
            # Avoid cycling through useful current-level facts just because they are old.
            if note.basis and rule['level'] >= level:
                continue
            parts = texts[number-1]
            overlap = sum(counts[t] > 1 for t in parts) / max(1, len(parts))
            unique_source = any(sources[t] == 1 for t in note.basis)
            unique_control = any(controls[control(t)] == 1 for t in note.basis)
            # Multiple citations increase retention without permanently consuming a slot.
            # A disputed explanation has weaker support, but never overrides the exclusions above.
            levels = {p.history[int(t[1:])-1]['before']['levels_completed'] for t in note.basis}
            rank = (bool(note.basis), unique_control, len(levels), not bool(note.reviews),
                    len(note.basis), unique_source, rule['level'], -overlap,
                    note.written, number)
            ranked.append((rank, number))
        return [number for _, number in sorted(ranked)]

    def prompt(self, body, level):
        p = self.policy
        evidence = body['evidence']
        if self.last:
            evidence['rule_updates'] = self.last
        if len(p.rules) < p.rule_limit:
            return
        candidates = self.candidates(level)
        evidence['replaceable_rules'] = candidates
        evidence['protected_rules'] = [i for i in range(1, len(p.rules)+1) if i not in candidates]
        body['output_contract']['rule_notes'][0]['replaces'] = (
            'Rule number to revise. For a new finding use 0 with basis. At capacity it may replace '
            'an eligible rule in replaceable_rules, otherwise it stays unsaved.')
        body['procedure'].append(
            'Keep reusable mechanics and conditions. Consolidate related observations into one scoped '
            'rule using its number and citations. Avoid separate entries for repeated examples. '
            'Use [] if nothing new. The first candidate is considered first. protected_rules are excluded '
            'from automatic reuse on this move. Their interpretations can still be corrected with evidence.')

    def plan(self, items, bases, room, level, challenge):
        """Route validated additions on a private draft. Explicit edits always own their slots."""
        p = self.policy
        reserved = {item['replaces'] for item in items if item['replaces']}
        reserved.update(i for i in range(1, len(p.rules)+1) if challenge == f'rule:{i}')
        known = {claim(r['rule']): i for i, r in enumerate(p.rules, 1)}
        draft, additions, updates = [], {}, []
        for item, refs in zip(items, bases):
            if item['replaces']:
                draft.append((item, refs))
                continue
            key = claim(item['rule'])
            if key in additions:
                # Keep the first four distinct sources, as in the reply contract.
                prior = additions[key]
                prior[:] = list(dict.fromkeys(prior + refs))[:4]
                continue
            additions[key] = refs
            draft.append((item, refs))

        # Fold identical additions without dropping any old citations.
        kept, new = [], []
        for item, refs in draft:
            if item['replaces']:
                kept.append((item, refs))
                continue
            number = known.get(claim(item['rule']))
            if number:
                old = p.record.notes.get(f'rule:{number}')
                if (number not in reserved and old and not old.reviews and len(old.basis) < 4
                        and set(refs).difference(old.basis)):
                    item['replaces'] = number
                    kept.append((item, list(dict.fromkeys([*old.basis, *refs]))[:4]))
                    updates.append(dict(slot=number, operation='consolidated'))
                reserved.add(number)
                continue
            new.append((item, refs))

        if len(new) > room:
            # A level clear is direct evidence of success. Otherwise prefer distinct
            # observations to a single citation. Preserve the model's order on ties.
            def support(pair):
                rows = (p.history[int(t[1:])-1] for t in pair[1])
                observations = [row for row in rows if row['action']['action_id'] != 0]
                return (any(row['observed']['level_increased'] for row in observations),
                        any(row['before']['levels_completed']+1 == level for row in observations),
                        len(observations))

            new.sort(key=support, reverse=True)
            for item, refs in new[room:]:
                cleared, current, distinct = support((item, refs))
                if not (cleared or current):
                    continue
                for number in self.candidates(level, reserved):
                    note = p.record.notes[f'rule:{number}']
                    if (set(refs).intersection(note.basis + note.nearby)
                            or wording(item['rule']) == wording(note.claim)):
                        continue
                    # One isolated observation should not displace corroboration across levels.
                    if not cleared and distinct == 1 and len({
                            p.history[int(t[1:])-1]['before']['levels_completed'] for t in note.basis}) > 1:
                        continue
                    item['replaces'] = number
                    reserved.add(number)
                    updates.append(dict(slot=number, operation='replaced'))
                    break
        return kept + new, updates

    def commit(self, answer):
        """Run on acknowledgement, before recording the new claim under the reused number."""
        self.last = answer.get('learning', {}).get('rule_updates', [])
        for change in self.last:
            if change['operation'] == 'replaced':
                # A newly allocated rule has no inherited prior version or nearby evidence.
                key = f"rule:{change['slot']}"
                self.policy.record.notes.pop(key, None)
                for review in self.policy.record.reviews:
                    review.targets.discard(key)
