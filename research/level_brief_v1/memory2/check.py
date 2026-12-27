"""Focused offline tests against the isolated revised V3 memory build."""
from copy import deepcopy
import sys
from types import SimpleNamespace as NS
import unittest

from prepare import build

tree = build()
sys.path.insert(0, str(tree))
from research.level_brief_v1 import rule_checks, review, v3_memory


class RuleManagement(unittest.TestCase):
    def setUp(self):
        history = [dict(action=dict(action_id=1), before=dict(levels_completed=int(i > 20)),
                        observed=dict(level_increased=i == 20)) for i in range(1, 31)]
        self.p = NS(record=review.Record(history), history=history, rules=[], hypotheses=[],
                    interactions=NS(saved=[]), config=NS(history_limit=8), rule_limit=16)
        self.manager = v3_memory.RuleManager(self.p)
        for i in range(1, 17):
            text = f'Tile {i} shifts by +1.'
            self.p.rules.append(dict(rule=text, level=1))
            self.p.record.notes[f'rule:{i}'] = review.Note(text, (f't{i}',), i)
        self.notes = self.p.record.notes

    def stage(self, *edits, challenge=None):
        notes = [dict(rule=text, replaces=slot) for slot, text, _ in edits]
        citations = {f'rule_notes.{i}': list(refs) for i, (_, _, refs) in enumerate(edits)}
        pending, _, changes = rule_checks.prepare(notes, citations, self.p.record, 16-len(self.p.rules),
                                                 self.manager, 2, challenge)
        return notes, citations, pending, changes

    def test_protection_use_and_recency(self):
        self.notes['rule:1'].basis = ('t1', 't2')
        self.notes['rule:2'].reviews.add('t2')
        self.notes['rule:3'].written = 29
        self.notes['rule:4'].basis = ('t20',)
        self.p.rules[4]['level'] = 2
        self.p.hypotheses = [dict(status='supported_locally', statement='Use Rule #6', evidence_ids=['o7'])]
        self.notes['brief'] = review.Note('won by', ('t8',), 20)
        self.p.interactions.saved = [NS(source=NS(n=9), misses=[], claim={})]
        expected = set(range(10, 17))
        expected.update((1, 2))
        self.assertEqual(set(self.manager.candidates(2)), expected)
        self.notes['rule:16'].basis = ()
        self.assertEqual(self.manager.candidates(2)[0], 16)

    def test_redundancy_preserves_control_and_prefers_shared_observation(self):
        self.p.history[0]['action']['action_id'] = 4
        self.notes['rule:15'].basis = ('t16',)
        ranked = self.manager.candidates(2)
        self.assertEqual(ranked[:2], [15, 16])
        self.assertEqual(ranked[-1], 1)

    def test_merge_identical_and_keep_different_claims_separate(self):
        self.p.rules.pop()
        notes, citations, pending, changes = self.stage(
            (0, 'Tile  1 shifts by +1.', ['t24']), (0, 'Tile 1 shifts by +1.', ['t25']),
            (0, 'Tile 1 shifts by -1.', ['t26']))
        self.assertEqual([x['replaces'] for x in notes], [1, 0])
        self.assertEqual(citations, {'rule_notes.0': ['t1', 't24', 't25'], 'rule_notes.1': ['t26']})
        self.assertEqual(changes, [dict(slot=1, operation='consolidated')])
        self.assertFalse(pending)

    def test_protected_duplicate_and_failed_revision(self):
        self.notes['rule:1'].basis = ('t1', 't2')
        _, basis, _, changes = self.stage((0, self.p.rules[0]['rule'], ['t24']))
        self.assertEqual(basis, {'rule_notes.0': ['t1','t2','t24']})
        self.assertEqual(changes, [dict(slot=1, operation='consolidated')])
        notes, _, pending, updates = self.stage((1, 'Revised.', ['t24']))
        self.assertEqual((notes, updates), ([], []))
        self.assertIn('an original observation', pending[0]['reason'])

    def test_acknowledgement_and_reserved_slots(self):
        snapshot = deepcopy(self.notes)
        notes, basis, pending, updates = self.stage(
            (0, 'New A', ['t28']), (1, 'Edit', ['t25']), (0, 'New B', ['t27']), challenge='rule:2')
        self.assertFalse(pending)
        self.assertEqual(snapshot, self.notes)
        self.assertEqual(self.manager.last, [])
        slots = {change['slot'] for change in updates}
        self.assertEqual(len(slots), 2)
        self.assertFalse(slots & {1, 2})
        expected = {'Edit': 't25', 'New A': 't28', 'New B': 't27'}
        for i, item in enumerate(notes):
            self.assertEqual(basis[f'rule_notes.{i}'], [expected[item['rule']]])
        self.manager.commit(dict(learning=dict(rule_updates=updates)))
        self.assertTrue(all(f'rule:{s}' not in self.notes for s in slots))
        self.assertIn('rule:1', self.notes)

    def test_weak_evidence_stays_pending_and_clear_wins_last_slot(self):
        for r in self.p.rules:
            r['level'] = 2
        self.assertFalse(self.manager.candidates(2))
        self.p.rules.pop()
        notes, basis, pending, updates = self.stage(
            (0, 'No evidence', []), (0, 'Current', ['t25']), (0, 'Won', ['t20']))
        self.assertEqual(notes, [dict(rule='Won', replaces=0)])
        self.assertEqual(basis['rule_notes.0'], ['t20'])
        self.assertEqual({p['rule'] for p in pending}, {'No evidence', 'Current'})
        self.assertFalse(updates)

    def test_no_uncited_or_stale_eviction(self):
        notes, _, pending, updates = self.stage((0, 'Old', ['t10']), (0, 'Unknown', []))
        self.assertEqual((notes, updates), ([], []))
        self.assertEqual(len(pending), 2)

    def test_duplicate_explicit_targets_and_unexpected_comparison(self):
        with self.assertRaises(ValueError):
            self.stage((1, 'A', ['t11']), (1, 'B', ['t13']))
        with self.assertRaises(ValueError):
            rule_checks.prepare([dict(rule='A', replaces=0, comparison={})], {}, self.p.record, 0,
                                self.manager, 2, None)


class ConditionalProtection(unittest.TestCase):
    setUp = RuleManagement.setUp
    stage = RuleManagement.stage

    def test_full_store_with_multiple_citations(self):
        for i in range(1, 17):
            self.notes[f'rule:{i}'].basis = (f't{i}', 't18')
        self.notes['rule:1'].basis = ('t1', 't20')
        snapshot = deepcopy(self.notes)
        notes, _, pending, changes = self.stage((0, 'A different finding', ['t30']))
        self.assertEqual(self.notes, snapshot)
        self.assertFalse(pending)
        slot = notes[0]['replaces']
        self.assertNotIn(slot, (0, 1))
        self.assertEqual(changes, [dict(slot=slot, operation='replaced')])
        self.manager.commit(dict(learning=dict(rule_updates=changes)))
        self.p.record.write(f'rule:{slot}', notes[0]['rule'], ['t30'])
        new = self.notes[f'rule:{slot}']
        self.assertIsNone(new.previous)
        self.assertEqual(new.basis, ('t30',))
        self.assertFalse(new.reviews)

    def test_grounded_revision_and_chronology(self):
        old = self.notes['rule:1']
        old.basis = ('t5', 't8')
        self.p.history[23]['action']['action_id'] = 0
        for refs in ([], ['t5'], ['t5', 't8'], ['t4', 't5'], ['t8', 't24'], ['t28', 't29']):
            with self.subTest(refs=refs):
                notes, _, pending, changes = self.stage((1, 'Narrower scope', refs))
                self.assertEqual((notes, changes, len(pending)), ([], [], 1))
        notes, basis, pending, changes = self.stage((1, 'Narrower scope', ['t29', 't5']))
        self.assertEqual((len(notes), pending, changes), (1, [], []))
        self.assertEqual(old.basis, ('t5', 't8'))
        self.assertEqual(basis, {'rule_notes.0': ['t29', 't5']})

    def test_requested_comparison_never_falls_back_to_semantic(self):
        self.notes['rule:1'].basis = ('t1', 't2')
        for idx, color in ((0, 2), (24, 3)):
            self.p.history[idx]['before']['frames'] = [[[1]]]
            self.p.history[idx]['after'] = dict(frames=[[[color]]])
        for current, accepted in (([1, 3], True), ([1, 4], False)):
            check = dict(earlier='t1', later='t25', at=[0, 0], prior=[1, 2], current=current)
            notes = [dict(rule='Revised cell', replaces=1, comparison=check)]
            citations = {'rule_notes.0': ['t1', 't25']}
            pending, checks, updates = rule_checks.prepare(notes, citations, self.p.record, 0,
                                                          self.manager, 2, None)
            self.assertEqual((bool(notes), bool(checks), bool(pending)), (accepted, accepted, not accepted))
            self.assertFalse(updates)
            if not accepted:
                self.assertEqual(pending[0]['observed']['current'], [1, 3])

    def test_mixed_failed_revision_and_reuse(self):
        self.notes['rule:1'].basis = ('t1', 't3')
        notes, citations, pending, changes = self.stage(
            (1, 'Missing a source', ['t27']), (0, 'Different mechanism', ['t29']), challenge='rule:2')
        self.assertEqual(len(notes), 1)
        self.assertEqual(citations, {'rule_notes.0': ['t29']})
        self.assertEqual(pending[0]['replaces'], 1)
        self.assertNotIn(changes[0]['slot'], (1, 2))
        self.assertEqual(notes[0]['replaces'], changes[0]['slot'])

    def test_cross_level_evidence_and_reset(self):
        for i in range(1, 17):
            self.notes[f'rule:{i}'].basis = (f't{i}', 't21')
        self.p.history[24]['action']['action_id'] = 0
        for refs in (['t22'], ['t25']):
            self.assertEqual(len(self.stage((0, 'Weak', refs))[2]), 1)
        self.assertEqual(len(self.stage((0, 'Repeated', ['t28', 't29']))[3]), 1)

    def test_eligibility_does_not_depend_on_game_or_colors(self):
        before = self.manager.candidates(2)
        for index, row in enumerate(self.p.history):
            row['before'].update(game_id='synthetic', frames=[[[index % 16]]])
        self.assertEqual(before, self.manager.candidates(2))


if __name__ == "__main__":
    unittest.main()
