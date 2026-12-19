"""Model-free regression checks against two optional local histories.

Only previously acknowledged observations and accepted replies enter the policy.
These replays measure available evidence, not new choices or scores.
"""
import json
import unittest

from arcengine import GameState
import numpy as np

from agent.action import ActionDecision
from agent.state import Observation
from research.level_brief_v1 import alternative_runs as runner
from research.level_brief_v1.learning import LearningPolicy
from research.level_brief_v1.review import entries


def observation(value):
    return Observation(value['game_id'], tuple(np.asarray(f, np.uint8) for f in value['frames']),
                       GameState[value['state']], value['levels_completed'], value['win_levels'],
                       'offline', tuple(value['available_actions']), value['full_reset'])


class SavedHistories(unittest.TestCase):
    def replay(self, name, total, checkpoints):
        source = runner.W.L.RUNS / name
        if not (source / 'events.jsonl').exists():
            self.skipTest('Requires local recorded events')
        policy = reply = None
        checkpoints_seen = {}
        for event in runner.events(source):
            if event['kind'] == 'model_returned':
                reply = event['content']
            if event['kind'] != 'transition':
                continue
            before, after = observation(event['before']), observation(event['after'])
            if policy is None:
                policy = LearningPolicy(runner.W.settings(before.game_id))
            if event['action']['action_id'] == 0:
                decision = ActionDecision(0, {}, source='controller_level_reset')
                answer = dict(action=event['action'], hypotheses=list(policy.hypotheses))
            else:
                request = policy.request(before)
                n = len(policy.history) + 1
                if n in checkpoints:
                    checkpoints_seen[n] = json.loads(request['messages'][1]['content'])['evidence']
                decision, answer = policy.parse(reply, before)
                self.assertEqual(answer['action'], event['action'])
            row = policy.observe(before, decision, after, answer)
            self.assertEqual(row['transition_id'], event['transition_id'])
            reply = None
        self.assertEqual(len(policy.history), total)
        self.assertEqual(set(checkpoints_seen), checkpoints)
        return checkpoints_seen

    def test_lost_plan_and_independent_options(self):
        turns = self.replay('alternatives-tr87-20261216T110658Z-c20261216T160001Z-c20261216T210001Z',
                            182, {89, 143})
        self.assertEqual(turns[89]['variations']['repeated_combination'][4]['unseen_in_combination'], 0)
        late = turns[143]
        self.assertEqual(late['earlier_tentative']['written_at'], 'o119')
        self.assertIn('set s3', late['earlier_tentative']['statement'])
        self.assertEqual(late['earlier_tentative']['later_version']['status'], 'supported_locally')
        self.assertNotIn('h90', {h['id'] for h in late['hypotheses']})
        region = late['variations']['repeated_combination'][2]
        self.assertEqual(region['unseen_in_combination'], 6)
        self.assertIn('o65', region['examples'])

    def test_motion_and_stale_advice(self):
        turns = self.replay('alternatives-sc25-20261216T110658Z-c20261216T132213Z-c20261216T142329Z',
                            350, {47, 77, 99, 162, 270, 282})
        for n in (47, 77, 270):
            actual = turns[n]['measured']
            self.assertEqual(actual['after'], f't{n-1}')
            self.assertEqual(actual['origin_before']['pixels'], actual['origin_after'])
            self.assertNotEqual(*actual['transient_start_end'])
        self.assertIn('t76', turns[99]['rules'][11]['review'])
        marked = dict(entries(turns[162]))
        for key in ('rule:12', 'thing:AA'):
            self.assertIn('t46', marked[key]['review'])
            self.assertIn('t76', marked[key]['review'])
        disputes = {r['source']: r for r in turns[162]['review']}
        self.assertTrue(disputes['t46']['reset_between_misses'])
        self.assertFalse(disputes['t76']['reset_between_misses'])
        self.assertEqual([r['after'] for r in disputes['t46']['observations']], ['t46', 't161'])
        self.assertIn('review', dict(entries(turns[282]))['thing:AA'])
        self.assertNotIn('review', turns[282])
        for _, item in entries(turns[282]):
            for ref in item.get('review', ()):
                self.assertIn(ref, turns[282]['review_index'])
