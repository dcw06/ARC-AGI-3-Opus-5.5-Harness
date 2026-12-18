"""Synthetic tests for rule revisions and experiment tracking in the 16-rule harness."""
import json
import unittest

from research.claude_arc_v1 import policy
from research.level_brief_v1 import learning
from tests.test_claude_arc_v1_attempt_plan import fill
from tests.test_layered_learning import comparison, start


def rule(slot, claim, *basis, **extra):
    return dict(rule=claim, replaces=slot, **(dict(basis=list(basis)) if basis else {}), **extra)


class Rules(unittest.TestCase):
    def setUp(self):
        self.g = start()
        self.g.turn()
        self.g.turn()
        self.g.turn(rule_notes=[rule(0, 'Marker moved', 't1', 't2')])
        self.check = dict(earlier='t1', later='t3', at=[1, 12], prior=[7, 0], current=[0, 0])

    def evidence(self):
        return self.g.body()['evidence']

    def test_preserve_rule_and_retrieve_older_citation(self):
        self.g.turn(rule_notes=[rule(1, 'New theory', 't1', 't2', 't3')])
        e = self.evidence()
        self.assertEqual(e['rules'][0]['rule'], 'Marker moved')
        self.assertEqual(e['protected_rules'], [1])
        self.assertEqual([o['after'] for o in e['revision_evidence']['observations']], ['t1', 't2', 't3'])
        self.assertEqual(e['unsaved_rule_proposals'][0]['rule'], 'New theory')
        for _ in range(4):
            self.g.turn()
        self.assertNotIn('unsaved_rule_proposals', self.evidence())
        self.assertEqual(self.evidence()['rules'][0]['rule'], 'Marker moved')

    def test_reject_false_fact_then_allow_checked_revision(self):
        bad = dict(self.check, prior=[7, 7])
        self.g.turn(rule_notes=[rule(1, 'Misread', 't1', 't3', comparison=bad)])
        self.assertEqual(self.evidence()['unsaved_rule_proposals'][0]['observed'], self.check)
        self.assertEqual(self.evidence()['rules'][0]['rule'], 'Marker moved')
        self.g.turn(rule_notes=[rule(1, 'Marker left the cell once', 't1', 't3', comparison=self.check)])
        self.assertEqual(self.evidence()['rules'][0]['rule'], 'Marker left the cell once')
        self.assertNotIn('unsaved_rule_proposals', self.evidence())

    def test_no_downgrade_self_comparison_or_future_citation(self):
        self.g.turn(rule_notes=[rule(1, 'Marker moved', 't1')])
        self.assertEqual(self.evidence()['rules'][0]['basis'], ['t1', 't2'])
        for check in (dict(self.check, later='t1'), dict(self.check, at=[63, 63]),
                      dict(self.check, at=[0, 0], prior=[0, 0], current=[0, 0])):
            self.g.turn(rule_notes=[rule(1, 'Misread', 't1', 't3', comparison=check)])
            self.assertEqual(self.evidence()['rules'][0]['rule'], 'Marker moved')
        with self.assertRaises(ValueError):
            self.g.turn(rule_notes=[rule(1, 'Future', 't1', 't999', comparison=self.check)])

    def test_only_acknowledged_actions_can_change_memory(self):
        before = self.evidence()
        value = fill(self.g.body(), rule_notes=[rule(1, 'Draft', 't1', 't3')])
        self.g.policy.parse(json.dumps(value), self.g.now)
        with self.assertRaises(ValueError):
            self.g.send(dict(value, unexpected=True))
        self.assertEqual(before, self.evidence())

    def test_capacity_schema_and_mixed_edits(self):
        cfg = self.g.policy.config
        schema = learning.reply_schema(cfg)['properties']['rule_notes']
        self.assertEqual(schema['maxItems'], 16)
        self.assertEqual(schema['items']['properties']['replaces']['maximum'], 16)
        self.assertEqual(policy.response_schema(cfg.stage, cfg)['properties']['rule_notes']['maxItems'], 12)
        self.g.turn(rule_notes=[rule(0, f'New {i}') for i in range(14)])
        self.assertIn('Available slots 1.', self.g.body()['output_contract']['rule_notes'][0]['replaces'])
        self.g.turn(rule_notes=[rule(0, 'Last', 't1'), rule(0, 'Extra', 't2'), rule(2, 'Update', 't3')])
        e = self.evidence()
        self.assertEqual(len(e['rules']), 16)
        self.assertEqual(e['rules'][15]['basis'], ['t1'])
        self.assertEqual(e['rules'][1]['basis'], ['t3'])
        self.assertEqual(e['unsaved_rule_proposals'][0]['basis'], ['t2'])
        self.assertNotIn('0 to add', self.g.body()['output_contract']['rule_notes'][0]['replaces'])
        self.g.turn(rule_notes=[rule(0, 'Additional idea'), rule(16, 'Revised', 't4')])
        self.assertEqual(self.evidence()['rules'][15]['rule'], 'Revised')
        self.assertEqual(len(self.evidence()['rules']), 16)
        with self.assertRaises(ValueError):
            self.g.turn(rule_notes=[rule(0, 'Bad', bogus=True)])
        with self.assertRaises(ValueError):
            self.g.turn(rule_notes=[rule(2, 'A'), rule(2, 'B')])


def plans():
    return dict(comparison(), plans=[
        dict(start=[[2, 2, 3]], inputs=[1, [2, 2]]),
        dict(start=[[2, 2, 3]], inputs=[2, 3])])


def report(case, n, **extra):
    return dict(case=case, after=f't{n}', result='Observed', **extra)


class Coverage(unittest.TestCase):
    def setUp(self):
        self.g = start()

    def active(self):
        return self.g.body()['evidence']['open_test']

    def test_progress_does_not_truncate_a_trial(self):
        self.g.turn(1, test=plans())
        self.g.turn(6, test=dict(report(1, 1), result='Outcome expected at t2'))
        self.g.turn(2, test=report(1, 2))
        self.assertEqual(self.active()['results'][0]['started'], 'o0')
        self.g.turn(3)
        self.g.turn(test=report(2, 4))
        closed = self.g.body()['evidence']['last_test']
        self.assertTrue(closed['completed'])
        self.assertTrue(all(r['setup_and_inputs_matched'] for r in closed['results']))

    def test_same_trial_cannot_cover_a_different_case(self):
        self.g.turn(1, test=plans())
        self.g.turn(6)
        self.g.turn(1, test=report(1, 2))
        self.g.turn(6)
        self.g.turn(2, test=report(2, 4))
        self.assertEqual(self.active()['remaining'], [2])
        self.assertEqual(self.active()['progress']['mismatch']['observed_inputs'], [1, [2, 2]])
        self.g.turn(3)
        self.g.turn(test=report(2, 6))
        self.assertTrue(self.g.body()['evidence']['last_test']['completed'])

    def test_wrong_setup_and_overlapping_trials(self):
        test = plans()
        test['plans'][1] = dict(start=[[2, 2, 4]], inputs=[1, [2, 2]])
        self.g.turn(1, test=test)
        self.g.turn(6)
        self.g.turn(test=report(2, 2))
        self.assertEqual(self.active()['progress']['mismatch']['reason'], 'starting cell mismatch')
        self.assertEqual(self.active()['remaining'], [1, 2])
        self.g.turn(test=dict(stop='No match'))
        self.assertFalse(self.g.body()['evidence']['last_test']['completed'])
        test['plans'][1] = dict(start=[[2, 2, 3]], inputs=[1, [2, 2], 2])
        self.g.turn(1, test=test)
        self.g.turn(6)
        self.g.turn(2, test=report(1, 6))
        self.g.turn(test=report(2, 7))
        self.assertEqual(self.active()['remaining'], [2])

    def test_loss_boundary(self):
        self.g.turn(1, test=plans())
        self.g.turn(6, result='GAME_OVER')
        self.g.reset()
        self.g.turn(3, test=report(1, 2))
        self.assertTrue(self.active()['results'][0]['setup_and_inputs_matched'])
        self.g.turn(test=report(2, 4))
        self.assertEqual(self.active()['remaining'], [2])

    def test_invalid_or_indistinguishable_plans(self):
        for bad in [[], [True], [6], [[1, 64]], [1, [2, 2]]]:
            test = plans()
            test['plans'][1]['inputs'] = bad
            with self.assertRaises(ValueError):
                self.g.turn(test=test)
