"""Local regression fixtures only. These routes must never be imported by the player.

Restore each scored prefix and use a scripted actor after the first new cue.
This tests availability of the evidence and reachability of the next level,
not how often a language model would use it.
"""
from argparse import Namespace
from contextlib import redirect_stdout
from dataclasses import replace
from io import StringIO
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import numpy as np

from agent.e1_policy import CompletionResult
from research.claude_arc_v1 import audit, run
from research.level_brief_v1 import alternative_runs as trials, interactions, whole_games as W
from research.level_brief_v1.alternatives import Alternatives, move


def trajectory(row, level):
    for e in trials.events(row['source']):
        if e['kind'] == 'transition' and e['before']['levels_completed'] == level-1:
            yield move(e['action'])


class Script:
    """Only the future actions in the test live here. No model, tools or network."""

    last_record = {'outcome': 'script'}

    def __init__(self, cfg, actions):
        self.config, self.budget = cfg, W.Budget(cfg)
        self.actions = iter(actions)
        self.turns = []

    def complete(self, request):
        self.budget.settle(self.budget.reserve(), 0, 0)
        body = json.loads(request['messages'][1]['content'])
        self.turns.append(body)
        key = next(self.actions)
        action = (dict(action_id=6, action_data=dict(x=key[0], y=key[1])) if isinstance(key, tuple)
                  else dict(action_id=key, action_data={}))
        reply = dict(action=action, hypotheses=[])
        for field in ('thing_check', 'lesson_check'):
            if field in body['output_contract']:
                reply[field] = 'Scripted offline move.'
        if 'level_brief' in body['output_contract']:
            reply['level_brief'] = {k: 'Offline test.' for k in body['output_contract']['level_brief']}
            reply['rule_notes'] = []
        if any(p.startswith('Your last attempt ended in GAME_OVER') for p in body['procedure']):
            reply['game_over_lesson'] = dict(rule='Previous attempt ended.', applies_when='After a loss.')
        if any(p.startswith('Explain now') for p in body['procedure']):
            reply['no_effect_lesson'] = dict(rule='No visible effect.', applies_when='Unchanged board.', replaces=0)
        return CompletionResult(json.dumps(reply), 0, 0, 0)


@unittest.skipUnless((W.REPORT / 'data/scorecard_replay_manifest_second_run.json').exists()
                     and (W.L.RUNS / 'whole-lf52-20261121T235533Z/events.jsonl').exists(),
                     'Needs local scorecard logs and games')
class ScoredPrefixes(unittest.TestCase):
    @staticmethod
    def row(code, card=1):
        return next(r for r in trials.card(card) if r['game'].startswith(code + '-'))

    def test_from_opening_does_not_consume_any_target_level_replies(self):
        for code, level, card, restored, first in (
                ('lf52', 6, 1, 243, (19, 19)), ('sc25', 4, 1, 83, (30, 50)),
                ('wa30', 7, 1, 639, 1), ('sc25', 1, 2, 0, 1)):
            with self.subTest(code=code, level=level), tempfile.TemporaryDirectory() as tmp:
                output = StringIO()
                actor = Script(W.settings(self.row(code, card)['game'], restored+1), [first])
                args = Namespace(game=code, level=level, actions=1, card=card,
                                 from_opening=True, control=False)
                with patch.object(W.L, 'RUNS', Path(tmp)), redirect_stdout(output), \
                        patch.object(W, 'ClaudeCodeBackend', return_value=actor):
                    trials.play(args)
                final = json.loads(output.getvalue().splitlines()[-1])
                self.assertEqual(final['restored'], restored)
                game = final['games'][0]
                self.assertEqual((game['actions_acknowledged'], game['levels_completed'],
                                  game['stop_reason']), (restored+1, level-1, 'action_cap'))
                self.assertEqual(len(actor.turns), 1)
                self.assertNotIn('alternative', actor.turns[0]['evidence'])
                recalled = actor.turns[0]['evidence'].get('interaction')
                if code == 'wa30':
                    self.assertEqual(recalled['observed'], 't605')
                    self.assertEqual(recalled['earlier_hypothesis']['id'], 'H164')
                    self.assertEqual(recalled['inputs'], [5])
                    self.assertEqual(recalled['now']['at'], [40, 32, 43, 35])
                    self.assertEqual(recalled['appearance_before_contact'], ['ffff'] * 4)
                    self.assertIn('bffb', ''.join(recalled['setup']['pixels']))
                elif code == 'sc25' and level == 4:
                    self.assertEqual(recalled['observed'], 't74')
                    self.assertEqual(recalled['now']['at'], [7, 28, 10, 31])
                    self.assertIn('origin', recalled['setup'])
                else:
                    self.assertIsNone(recalled)

    def test_opening_rejects_unreached_and_misaligned_levels(self):
        row = self.row('sc25')
        with self.assertRaises(ValueError):
            trials.opening(row, row['levels_completed'] + 2)
        cue = trials.opening(row, 4)
        cue['after'] += 1
        with self.assertRaisesRegex(ValueError, 'level opening'):
            trials.Trial(W.settings(row['game']), row, None, cue, False, None)

    def test_continuous_levels_share_one_allowance(self):
        row = self.row('wa30')
        actions = list(trajectory(row, 6)) + [1]
        args = Namespace(game='wa30', level=6, through_level=7, card=1,
                         actions=len(actions), from_opening=True, control=False)
        with tempfile.TemporaryDirectory() as tmp, patch.object(W.L, 'RUNS', Path(tmp)):
            output = StringIO()
            def offline(cfg, budget):
                self.assertEqual(cfg.stop_after_levels, 7)
                self.assertEqual(cfg.max_actions_per_game, 591 + len(actions))
                return Script(cfg, actions)
            with patch.object(W, 'ClaudeCodeBackend', side_effect=offline), redirect_stdout(output):
                trials.play(args)
            summary = json.loads(output.getvalue().splitlines()[-1])
            self.assertEqual(summary['restored'], 591)
            result = summary['games'][0]
            self.assertEqual(result['levels_completed'], 6)
            self.assertEqual(result['stop_reason'], 'action_cap')
            self.assertEqual(result['actions_acknowledged'] - 591, len(actions))

    def test_recorded_rule_after_reset_and_contradiction(self):
        # This is the first trial where a clear path was observed and then lost.
        source = W.L.RUNS / 'alternatives-sc25-L4-opening-20261216T014513Z'
        if not (source / 'events.jsonl').exists():
            self.skipTest('Requires the local 100-action trial')
        row = self.row('sc25')
        cue = trials.scan(row, 4)[-1]
        self.assertEqual((cue['move'], cue['kind']), (1, 'interaction'))
        cfg = replace(W.settings(row['game'], 139), stop_after_levels=4)
        _, expected = trials.prefix(source, cfg.max_actions_per_game)
        start = cue['after']

        def dispatched():
            # The restored prefix checks every original retry. For the scripted
            # turns replay only acknowledged moves. Old capacity rejections
            # would now dispatch a move and shift every subsequent observation.
            for event in trials.events(source):
                if event['kind'] == 'model_returned':
                    reply = event['content']
                elif event['kind'] == 'transition':
                    if int(event['transition_id'][1:]) > start and event['action']['action_id']:
                        self.assertEqual(json.loads(reply)['action'], event['action'])
                        yield reply

        class Recorded:
            budget = W.Budget(cfg)
            last_record = {'outcome': 'offline'}

            def complete(self, request):
                self.budget.settle(self.budget.reserve(), 0, 0)
                return CompletionResult(next(self.replies), 0, 0, 0)

        actor = Recorded()
        actor.replies = dispatched()
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / 'recorded'
            backend = trials.Trial(cfg, row, folder, cue, False, actor)
            with trials.variant(backend.budget, start):
                results = run.evaluate(cfg, backend, W.L.LocalGame(row['game']), run.Evidence(folder))
            self.assertTrue(backend.verified)
            self.assertEqual(results['problems'], [])
            actual, turns = [], {}
            for event in trials.events(folder):
                if event['kind'] == 'transition':
                    actual.append(trials.step(event))
                elif event['kind'] == 'model_entered':
                    turns[len(actual)+1] = json.loads(event['request']['messages'][1]['content'])
            self.assertEqual(actual, expected)
            reset = turns[127]['evidence']['interaction']
            self.assertEqual((reset['reason'], reset['observed']), ('reset', 't122'))
            self.assertEqual(reset['setup']['at'], [7, 28, 10, 31])
            self.assertEqual(reset['same_color_disappeared_elsewhere'], [47, 35, 49, 38])
            self.assertEqual(reset['inputs'], [[30, 50], [30, 55], [30, 60]])
            self.assertNotIn('interaction', turns[130]['evidence'])
            conflict = turns[139]['evidence']['interaction']
            self.assertEqual(conflict['setup'], reset['setup'])
            self.assertEqual(conflict['unchanged_after_same_inputs'], ['t129', 't138'])
            self.assertEqual(conflict['rules_written_just_after'], [11])
            self.assertEqual(conflict['differences']['preceding_inputs'], [3, 4])
            self.assertTrue(conflict['differences']['visible_motion_differs'])
            self.assertIn('different_pixels_relative_to_subject', conflict['differences'])
            audit.audit(folder)

    def test_recall_at_missed_contact_under_new_palette_and_rotation(self):
        run_id = 'alternatives-wa30-L7-opening-20261216T014513Z'
        if not (W.L.RUNS / run_id / 'events.jsonl').exists():
            self.skipTest('Requires the local 100-action trial')
        memory = interactions.InteractionMemory(8)
        palette = np.random.default_rng(7129).permutation(16).astype(np.uint8)
        def transform(frame):
            return palette[np.rot90(frame)]
        for event in trials.events(W.L.RUNS / run_id):
            if event['kind'] == 'model_returned':
                answer = json.loads(event['content'])
            if event['kind'] != 'transition':
                continue
            n = int(event['transition_id'][1:])
            if n <= 591:
                continue
            a, b = event['before'], event['after']
            # Give the tracker no descriptive language, even in the citations.
            for h in answer.get('hypotheses', ()):
                h['statement'] = 'Observation.'
            memory.observe(n, transform(a['frames'][-1]), event['action'], list(map(transform, b['frames'])),
                           b['state'], a['levels_completed'] != b['levels_completed'], answer)
            if n == 688:
                break
        self.assertEqual(n, 688)
        cue = memory.cue
        self.assertEqual((cue['observed'], cue['reason']), ('t605', 'adjacent'))
        self.assertEqual(cue['now']['at'], (28, 60, 31, 63))
        self.assertEqual(cue['neighbor_now']['at'], (28, 56, 31, 59))

    def solve(self, row, level, when, kind, actions, challenge=False):
        # Keep the original cue fixtures even if a new interaction is recalled earlier.
        cue = next(c for c in trials.scan(row) if c['level'] == level and c['kind'] == kind)
        self.assertEqual((cue['move'], cue['kind']), (when, kind))
        count = cue['after'] + len(actions)
        cfg = replace(W.settings(row['game'], W.CAPS[row['game'][:4]]), stop_after_levels=level)
        self.assertLessEqual(count, cfg.max_actions_per_game)
        self.assertFalse(cfg.game_over_choice or cfg.progress_reflection or cfg.plan_ahead)
        # Propose the recorded departure once to test the pre-dispatch check.
        actor = Script(cfg, ([cue['facts']['then'][0]] if challenge else []) + actions)
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / 'trial'
            backend = trials.Trial(cfg, row, folder, cue, False, actor)
            with trials.variant(backend.budget, cue['after']):
                result = run.evaluate(cfg, backend, W.L.LocalGame(row['game']), run.Evidence(folder))
            self.assertTrue(backend.verified, result['problems'])
            self.assertEqual(result['problems'], [], [e.get('error') for e in trials.events(folder)
                                                     if e['kind'] == 'game_failed'])
            self.assertEqual(result['games'][0]['actions_acknowledged'], count)
            self.assertEqual(result['games'][0]['levels_completed'], level)
            self.assertEqual(len(actor.turns), len(actions) + challenge)
            self.assertEqual(actor.turns[0]['evidence']['alternative']['kind'], kind)
            audit.audit(folder)
        return actor.turns

    def test_return_before_leaving(self):
        # Second play loaded the other piece on moves 76-77. Keep the FIRST run's prefix.
        tail = list(trajectory(self.row('lf52', 2), 6))[75:]
        self.assertEqual(tail[:2], [(23, 43), (35, 43)])
        turns = self.solve(self.row('lf52'), 6, 87, 'return', tail, challenge=True)
        self.assertIn('repeats t266', turns[1]['previous_reply_rejected'])
        self.assertEqual(turns[0]['evidence']['alternative']['left_view'], [22, 42, 25, 45])

    def test_preserve_local_change_through_game_over(self):
        # Last successful attempt, executed immediately after the first reset.
        tail = list(trajectory(self.row('wa30'), 7))[882:]
        self.assertEqual(len(tail), 39)
        turns = self.solve(self.row('wa30'), 7, 127, 'reset', tail)
        self.assertEqual(turns[0]['evidence']['alternative']['at'], 't747')
        self.assertEqual(turns[18]['evidence']['alternative']['action'], tail[18])
        self.assertNotIn('alternative', turns[19]['evidence'])

    def test_compare_trigger_and_target(self):
        # Shrink, move into alignment, face left, activate, go through the opening.
        edges = [(30, 50), (25, 55), (35, 55), (30, 60)]
        middle = [(30, 50), (30, 55), (30, 60)]
        actions = [4, 4, 2, 2] + edges + [2, 3] + middle + [4, 4, 2, 2, 2, 4, 4, 4]
        turns = self.solve(self.row('sc25'), 4, 4, 'effect', actions)
        effect = turns[0]['evidence']['alternative']
        self.assertEqual(effect['earlier'], 't74')
        self.assertEqual(effect['same_color_lost_elsewhere'], [27, 34, 30, 36])
        self.assertEqual(effect['now_at'], [7, 28, 10, 31])
        self.assertTrue(turns[12]['evidence']['alternative']['setup_seen_again'])
        self.assertNotIn('alternative', turns[13]['evidence'])

    def test_exact_pattern(self):
        extras = [(35, 50), (30, 55), (25, 60), (35, 60)]
        edges = [(30, 50), (25, 55), (35, 55), (30, 60)]
        turns = self.solve(self.row('sc25', 2), 1, 26, 'layout', extras + edges + [3]*4)
        for i in range(len(edges)):
            facts = turns[len(extras)+i]['evidence']['alternative']
            self.assertEqual(facts['still_changed'], [])
            self.assertEqual(list(map(tuple, facts['remaining'])), edges[i:])
        self.assertNotIn('alternative', turns[8]['evidence'])

    def test_recolored_rotated_prefixes(self):
        # Transform observations and click coordinates consistently. No original
        # ID, text, success suffix or absolute location is passed to the tracker.
        for game, card, stop, kind in (('lf52', 1, 329, 'return'), ('wa30', 1, 765, 'reset'),
                                       ('sc25', 1, 86, 'effect'), ('sc25', 2, 25, 'layout')):
            with self.subTest(game=game, card=card):
                memory = Alternatives(8)
                palette = np.random.default_rng(1024).permutation(16).astype(np.uint8)
                for event in trials.events(self.row(game, card)['source']):
                    if event['kind'] != 'transition':
                        continue
                    n = int(event['transition_id'][1:])
                    a, b = event['before'], event['after']
                    board = palette[np.rot90(a['frames'][-1])]
                    frames = [palette[np.rot90(frame)] for frame in b['frames']]
                    key = event['action']
                    if key['action_id'] == 6:
                        x, y = move(key)
                        key = dict(action_id=6, action_data=dict(x=y, y=board.shape[0]-1-x))
                    memory.observe(n, board, key, frames, b['state'],
                                   a['levels_completed'] != b['levels_completed'])
                    if memory.cue:
                        break
                self.assertIsNotNone(memory.cue)
                self.assertEqual((n, memory.cue.kind), (stop, kind))
