"""Check Memory.2.2 offline on a made-up game. No model call, account, game file or saved log is needed.

The real play command runs with a stand-in for the claude program. With --keep-reasoning the stand-in follows each
conversation and must be able to rebuild every full request from the changes it was sent.
"""
from functools import partial
import json
import os
import shutil
import subprocess
import sys
from types import SimpleNamespace as NS
import unittest

from prepare import ARM, build

GAME, LEVELS, MOVES = 'ft09', 3, 12     # the id only selects settings. The boards below are made up.


class Engine:
    """Three levels of twelve moves. Level 2 is lost once after six."""

    def __init__(self):
        self.level = self.step = self.lost = 0

    def perform_action(self, action, raw=True):
        from arcengine import GameAction, GameState
        import numpy as np
        state = GameState.NOT_FINISHED
        if action.id == GameAction.RESET:
            self.step = 0
        else:
            self.step += 1
            if self.level == 1 and self.step == 6 and not self.lost:
                self.lost, state = 1, GameState.GAME_OVER
            elif self.step == MOVES:
                self.level, self.step = self.level + 1, 0
                state = GameState.WIN if self.level == LEVELS else state
        board = np.full((16, 16), self.level, dtype=np.uint8)
        board[self.step, 2:5] = 9
        return NS(frame=[board], state=state, levels_completed=self.level, win_levels=LEVELS,
                  available_actions=[1, 2, 3, 4], full_reset=False)


class Reader:
    """What someone following one conversation knows."""

    def __init__(self, full):
        self.body, self.rows, self.boards = json.loads(json.dumps(full)), {}, {}
        self.learn(self.body['evidence']['history'])

    def learn(self, rows):
        for row in rows:
            assert row['transition_id'] not in self.rows, 'sent twice'
            self.rows[row['transition_id']] = row
        now = self.body['evidence']['current']
        self.boards[now['observation_id']] = now['final_frame']

    def hear(self, short):
        for part in ('evidence', 'output_contract'):
            self.body[part].update({k: v for k, v in short.get(part, {}).items() if k != 'history'})
        for name in short.get('withdrawn', ()):
            part, key = name.split('.', 1)
            del self.body[part][key]
        self.body['procedure'] += short.get('procedure', [])
        self.learn(short.get('evidence', {}).get('history', []))

    def check(self, full):
        mine, real = self.body, full
        assert mine['output_contract'] == real['output_contract']
        assert {**mine['evidence'], 'history': 0} == {**real['evidence'], 'history': 0}
        assert set(real['procedure']) <= set(mine['procedure'])
        for row in real['evidence']['history']:
            known = self.rows[row['transition_id']]
            for one in (row, known):
                assert set(one) == set(row) and {k: v for k, v in one.items() if k != 'after'} == {
                    k: v for k, v in row.items() if k != 'after'}
            assert {**row['after'], 'final_frame': 0} == {**known['after'], 'final_frame': 0}
            board, at = row['after']['final_frame'], row['after']['observation_id']
            if isinstance(board, list):     # a board written out must be one this conversation has already shown
                assert board in (self.boards.get(at), known['after']['final_frame'])


def play(keep, trouble=()):
    """One whole game. trouble: what goes wrong the first time a move is asked for, by move number."""
    W, trouble, calls, sessions = runner.W, dict(trouble), [], {}
    settings, game = W.settings, next(r['game'] for r in json.loads(W.BASELINE.read_bytes())['expected']
                                      if r['game'].startswith(GAME))
    stand_in = W.R.StandIn(settings(game, 99))
    replies, asked = {}, []

    def program(argv, text, env, cwd, timeout):
        option = {name: argv[argv.index(name) + 1] for name in ('--resume', '--session-id') if name in argv}
        assert argv[argv.index('--tools') + 1] == '' and os.listdir(cwd) == []
        assert bool(option) == keep == ('--no-session-persistence' not in argv) == ('DISABLE_PROMPT_CACHING' not in env)
        body = json.loads(text)
        if '--resume' in option:
            one = sessions[option['--resume']]
            assert body['continues'] == conversation.NOTE and one.cwd == cwd
            one.reader.hear(body)
        else:
            one = NS(reader=Reader(body), cwd=cwd, tokens=0)
            if keep:
                assert option['--session-id'] not in sessions
                sessions[option['--session-id']] = one
        one.reader.check(asked[-1])
        at = one.reader.body['evidence']['current']['observation_id']
        first = at not in replies
        if first:
            replies[at] = json.loads(stand_in.complete(dict(messages=[{}, dict(content=json.dumps(one.reader.body))])).content)
        move = list(replies).index(at)
        what = trouble.pop(move, None)
        calls.append(NS(move=move, level=one.reader.body['evidence']['current']['levels_completed'], what=what,
                        new='--resume' not in option, timeout=timeout, size=len(text),
                        rejected='previous_reply_rejected' in body))
        if what == 'lost':
            raise subprocess.TimeoutExpired(argv, timeout)
        reply = dict(replies[at], action=dict(action_id=7, action_data={})) if what == 'rejected' else replies[at]
        one.tokens = {'full': conversation.LIMIT + 1, 'shortened': 5}.get(what, one.tokens + 1000)
        return 0, json.dumps(dict(subtype='success', is_error=False, num_turns=1, modelUsage={'claude-opus-5-5': {}},
                                  usage=dict(input_tokens=1, cache_read_input_tokens=one.tokens, output_tokens=1),
                                  structured_output=reply)), ''

    class Local(W.L.LocalGame):
        def __init__(self, name):
            self.game_id, self.actions = name, 0

    module = conversation if keep else reply_limit
    real = module.Backend, W.L.LocalGame, local_game.game_class

    class Watched(module.Backend):
        def complete(self, request, **options):
            asked.append(json.loads(request['messages'][1]['content']))
            return super().complete(request, **options)

    module.Backend = partial(Watched, runner=program, executable='claude', version=(99, 0, 0))
    W.L.LocalGame, local_game.game_class = Local, lambda name: Engine
    W.settings = lambda *args: runner.replace(settings(*args), model_retry_backoff_seconds=0)
    try:
        runner.play(NS(game=GAME, level=None, from_opening=False, actions=None, through_level=None, control=False,
                       card=1, keep_reasoning=keep))
    finally:
        module.Backend, W.L.LocalGame, local_game.game_class = real
        W.settings = settings
    folder, = W.L.RUNS.glob('*')
    log = W.events_of(folder)
    assert log[0]['arm'] == ARM + '-reasoning' * keep
    end, = json.loads((folder / 'summary.json').read_bytes())['games']
    assert (end['stop_reason'], end['levels_completed']) == ('win', LEVELS) and not trouble
    full = [e['request'] for e in log if e['kind'] == 'model_entered']
    steps = [(e['action'], e['after']['observation_sha256']) for e in log if e['kind'] == 'transition']
    shutil.rmtree(folder)       # folders are named by the second
    return NS(calls=calls, full=full, steps=steps)


class Check(unittest.TestCase):
    def test_same_player_without_and_with_the_switch(self):
        off, on = play(False), play(True)
        self.assertEqual(off.full, on.full)         # the player builds the same full requests
        self.assertEqual(off.steps, on.steps)
        self.assertTrue(all(c.new for c in off.calls))
        starts = [next(c.move for c in on.calls if c.level == level) for level in range(LEVELS)]
        self.assertEqual([c.move for c in on.calls if c.new], starts)
        self.assertLess(sum(c.size for c in on.calls), sum(c.size for c in off.calls))

    def test_when_a_new_conversation_starts(self):
        run = play(True, {2: 'lost', 5: 'rejected', 8: 'full', 20: 'shortened', 30: 'lost'})
        starts = [next(c.move for c in run.calls if c.level == level) for level in range(LEVELS)]
        self.assertEqual([c.move for c in run.calls if c.new], sorted(starts + [2, 9, 21, 30]))
        first, again = (c for c in run.calls if c.move == 5)
        self.assertEqual((first.rejected, again.rejected, again.new), (False, True, False))

    def test_reply_limits(self):
        for keep in (False, True):
            limits = [(c.move, c.timeout) for c in play(keep, {2: 'lost', 9: 'lost'}).calls]
            self.assertEqual(limits[:3], [(0, 240), (1, 240), (2, 240)])
            self.assertEqual({t for m, t in limits[3:] if m < 9}, {600})
            self.assertEqual([t for m, t in limits if m == 9], [600, 900])
            self.assertEqual({t for m, t in limits if m > 9}, {900})


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    os.environ.pop('ARC_CLAUDE_TOKEN_FILE', None)
    tree = build()
    try:
        sys.path.insert(0, str(tree))
        from research.action_waste_v1 import local_game
        from research.level_brief_v1 import (alternative_runs as runner, v3_conversation as conversation,
                                             v3_reply_limit as reply_limit)
        assert runner.W.ROOT == tree
        good = unittest.main(argv=[__file__], exit=False, buffer=True).result.wasSuccessful()
    finally:
        shutil.rmtree(tree)
    sys.exit(not good)
