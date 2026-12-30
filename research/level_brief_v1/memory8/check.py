"""Check each Memory.8 player in its own process. No provider calls or private logs."""
import argparse
from copy import deepcopy
from dataclasses import replace
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from prepare import ARMS, POLICY, build


GUIDES = {
    'B': 'Reconsider the evidence already available before choosing your next action.',
    'C': 'Check whether past negative conclusions apply under the current conditions.',
    'D': 'Keep one unresolved question when useful. Choose each action independently.',
}
OPEN = dict(op='open', question='Does the order matter?', test='Compare two orders',
            expect='Both give the same result')
REVISE = dict(op='revise', test='Change the order', expect='A different result')
DROP = dict(op='drop', reason='No longer relevant')


def control():
    """Load A alongside a candidate. The shared modules have identical hashes in both builds."""
    base = build('A') / POLICY
    spec = importlib.util.spec_from_file_location('research.level_brief_v1.reference', base / 'learning.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class Comparison(unittest.TestCase):
    def test_runtime_and_schema(self):
        self.assertEqual(runner.W.ROOT, tree)
        self.assertEqual(json.loads((tree / 'build.json').read_bytes())['arm'], ARMS[variant])
        self.assertEqual({(len(g.split()), len(g)) for g in GUIDES.values()}, {(10, 75)})
        for game, cap in runner.W.CAPS.items():
            cfg = runner.W.settings(game, cap)
            with runner.variant(runner.W.Budget(cfg)):
                policy = runner.run.Policy(cfg)
                self.assertEqual(policy.rule_limit, 16)
                self.assertTrue(hasattr(policy, 'route') and hasattr(policy, 'retry'))
                self.assertEqual(hasattr(policy, 'pending_question'), variant == 'D')
                schema = runner.policy.response_schema(cfg.stage, cfg)
            if variant == 'D':
                self.assertEqual(schema['properties'].pop('pending_question'), runner.learning.v3_question.schema())
            self.assertEqual(schema, reference.reply_schema(cfg))

    def test_only_intended_changes_to_requests(self):
        import numpy as np
        from arcengine import GameState
        from agent.state import Observation

        for game, cap, side in [('xx00-offline', 10, 8), ('zz99-offline', 500, 32)]:
            cfg = runner.W.settings(game, cap)
            frame = np.zeros((side, side), dtype=np.uint8)
            frame[1:3, 2:4] = 7
            obs = Observation(game, (frame,), GameState.NOT_FINISHED, 0, 2, 'offline', (1, 2, 6))
            a, candidate = (m.LearningPolicy(cfg) for m in (reference, runner.learning))

            def compare(board, pending=None, rejection=None):
                req = candidate.request(board, rejection=rejection)
                self.assertEqual(req, candidate.request(board, rejection=rejection))
                msg = req['messages'][1]
                body = json.loads(msg['content'])
                if variant != 'A' and board.state == GameState.NOT_FINISHED:
                    self.assertEqual(body['procedure'].pop(), GUIDES[variant])
                    if variant == 'D':
                        self.assertTrue(body['output_contract'].pop('pending_question'))
                        self.assertEqual(body['evidence'].pop('pending_question', None), pending)
                    msg['content'] = json.dumps(body, separators=(',', ':'), allow_nan=False)
                self.assertEqual(req, a.request(board, rejection=rejection))

            compare(obs)
            reply = json.loads(runner.W.R.StandIn(cfg).complete(a.request(obs)).content)
            reply['route'] = dict(checkpoint='Reach marker', constraints=[], expect='Marker moves', then=[])
            old, original = a.parse(json.dumps(reply), obs)
            if variant == 'D':
                reply['pending_question'] = OPEN
                with self.assertRaises(ValueError):
                    candidate.parse(json.dumps(dict(reply, action={})), obs)
                compare(obs, rejection='ValueError: rejected action')
            decision, answer = candidate.parse(json.dumps(reply), obs)
            self.assertEqual(old, decision)
            compare(obs)
            self.assertEqual(a.observe(obs, old, obs, original), candidate.observe(obs, decision, obs, answer))
            pending = dict(question=OPEN['question'], test=OPEN['test'], expect=OPEN['expect'],
                           basis=[], opened_at='o0', as_of='o0')
            compare(obs, pending)
            self.assertTrue(candidate.route.active)
            for player in (a, candidate):
                player.observe(obs, old, obs, dict(action=original['action'], hypotheses=[]))
                self.assertIsNone(player.route.active)
            compare(obs, pending)
            compare(replace(obs, state=GameState.GAME_OVER))

    def test_retry_review(self):
        from research.level_brief_v1.v3_retry import Retry
        tracker = Retry()
        board = dict(frames=[[[1]]], available_actions=[1, 2], state='NOT_FINISHED', levels_completed=0)
        lost = dict(board, state='GAME_OVER')
        for n, (before, action, after) in enumerate([(board, 1, lost), (lost, 0, board)], 1):
            row = dict(transition_id=f't{n}', action=dict(action_id=action, action_data={}),
                       before=before, after=after, observed=dict(level_increased=False, final_frame_changed=False))
            tracker.observe(row, {}, None)
        body = dict(procedure=[], evidence={}, output_contract={})
        tracker.prompt(body)
        self.assertEqual(body['evidence']['retry']['game_over']['at'], 't1')
        self.assertIn('retry_plan', body['output_contract'])


class Question(unittest.TestCase):
    def setUp(self):
        if variant != 'D':
            self.skipTest('Only D has a pending question')
        self.slot = runner.learning.v3_question.PendingQuestion()
        self.n = 0

    def move(self, edit=None, *, action=1, level=0, state='NOT_FINISHED', full=False):
        self.n += 1
        row = dict(action=dict(action_id=action), before=dict(levels_completed=0),
                   after=dict(levels_completed=level, state=state, full_reset=full))
        self.slot.observe(row, {} if edit is None else dict(pending_question=edit), self.n)
        body = dict(procedure=[], output_contract={}, evidence={})
        self.slot.prompt(body)
        return body['evidence'].get('pending_question')

    def test_lifetime_and_invalid_edits(self):
        self.assertIsNone(self.move(dict(OPEN, basis=['t1'])))
        first = self.move(dict(OPEN, basis=['t1']))
        saved = deepcopy(first)
        first['basis'].clear()
        for _ in range(40):
            self.assertEqual(self.move(), saved)
        for edit in (dict(OPEN, question='Another question'), dict(REVISE, expect=' '),
                     dict(REVISE, question='Replacement'), dict(DROP, reason='x'*161), {},
                     dict(op='resolve', reason='Guess'), dict(REVISE, basis=['t1', 't1']),
                     dict(REVISE, basis=['t999']), dict(REVISE, basis=[{}])):
            self.assertEqual(self.move(edit), saved)
        at = f'o{self.n}'
        self.assertEqual(self.move(REVISE), dict(saved, test=REVISE['test'], expect=REVISE['expect'], as_of=at))
        self.assertIsNone(self.move(dict(op='resolve', reason='Observed', basis=[f't{self.n}'])))
        self.assertIsNone(self.move(REVISE))
        self.assertTrue(self.move(OPEN))
        self.assertIsNone(self.move(DROP))

    def test_attempt_boundaries(self):
        for boundary in (dict(action=0), dict(level=1), dict(full=True), dict(state='GAME_OVER'), dict(state='WIN')):
            self.assertTrue(self.move(OPEN))
            prior = f't{self.n}'
            self.assertIsNone(self.move(REVISE, **boundary))
            self.assertIsNone(self.move(dict(OPEN, basis=[prior])))
            self.assertIsNone(self.move())


def rehearse():
    """Exercise the local engine, event audit and saved-reply continuation with scripted actions."""
    W = runner.W

    class Script(W.R.StandIn):
        def complete(self, request):
            result = super().complete(request)
            if variant != 'D':
                return result
            slot = self.requests[-1]['evidence'].get('pending_question')
            if not slot:
                edit = OPEN
            elif self.turn % 6 == 3:
                edit = REVISE
            elif self.turn % 6 == 4:
                edit = dict(op='resolve', basis=[f't{self.turn-1}'], reason='Scripted observation')
            elif self.turn % 6 == 0:
                edit = DROP
            else:
                return result
            return replace(result, content=json.dumps(dict(json.loads(result.content), pending_question=edit)))

    def play(folder, game, cfg, actor):
        with runner.variant(actor.budget):
            result = runner.run.evaluate(cfg, actor, W.L.LocalGame(game), runner.run.Evidence(folder))
        if result['problems']:
            raise AssertionError((game, result['problems']))
        runner.audit.audit(folder)

    games = json.loads(W.BASELINE.read_bytes())['expected']
    actions = 0
    with tempfile.TemporaryDirectory(dir=tree) as root:
        for item in games:
            game = item['game']
            cfg = W.settings(game, 12)
            folder, replay = Path(root) / game, Path(root) / (game + '-replay')
            play(folder, game, cfg, Script(cfg))
            saved = W.replies_of(folder)
            again = W.Continued(cfg, saved, None)
            play(replay, game, cfg, again)
            count = W.actions_in(folder)
            if not count or again.given != len(saved) or not W.same_actions(folder, replay, count):
                raise AssertionError(f'Replay mismatch for {game}')
            actions += count
    print(variant, 'verified', len(games), 'games and', actions, 'scripted actions', flush=True)


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('variant', nargs='?', type=str.upper, choices=ARMS, help='Defaults to all four')
    cli.add_argument('--games', action='store_true', help='Also rehearse on the installed public game files')
    args = cli.parse_args()
    if args.variant is None:
        for key in ARMS:
            subprocess.run([sys.executable, '-B', __file__, key, *sys.argv[1:]], check=True)
        sys.exit(0)
    variant = args.variant
    tree = build(variant)
    sys.path.insert(0, str(tree))
    from research.level_brief_v1 import alternative_runs as runner
    reference = control()
    print(variant, ARMS[variant], flush=True)
    if not unittest.main(argv=[__file__], exit=False).result.wasSuccessful():
        sys.exit(1)
    if args.games:
        rehearse()
