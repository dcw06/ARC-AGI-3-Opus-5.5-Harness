"""Verify the published Memory.2 results offline. --replay also runs local game files."""
import argparse
import csv
import hashlib
import json
from math import isclose
from pathlib import Path
from statistics import mean
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
from research.baseline_continue_v1.replay_scorecard import game_score, level_actions


def load(name):
    return json.loads((HERE / name).read_bytes())


def table(name):
    with (HERE / name).open(newline='') as stream:
        return list(csv.DictReader(stream))


def replay(game, record):
    from agent.action import ActionDecision
    from research.action_waste_v1.local_game import LocalGame

    adapter = LocalGame(game)
    client = adapter.bootstrap(game)
    assert client.observation.canonical_hash == record['first'], game
    changed = 0
    try:
        for i, step in enumerate(record['steps'], 1):
            action = step['action']
            decision = ActionDecision(action['action_id'], action['action_data'], source='recorded_replay')
            obs = adapter.dispatch(client, decision)
            assert obs.levels_completed == step['levels'] and obs.state.name == step['state'], (game, i)
            assert hashlib.sha256(obs.frames[-1].tobytes()).hexdigest() == step['last_frame'], (game, i)
            changed += obs.canonical_hash != step['after']
    finally:
        adapter.finalize_client(client)
    return changed


def check(run_games):
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    card, records, usage = load('scorecard.json'), load('actions.json'), load('usage.json')
    assert card['competition_mode'] and card['card_id'] == usage['scorecard_id']
    scores = {r['Game']: r for r in table('scores.csv')}
    levels = {(r['game'], int(r['level'])): r for r in table('levels.csv')}
    games = {r['id']: r for r in card['environments']}
    assert games.keys() == scores.keys() == records.keys() and len(games) == 25
    assert len(levels) == card['total_levels'] == 183
    for scope, totals in usage['totals'].items():
        rows = [r for r in usage['per_game'] if r['scope'] == scope]
        assert len(rows) == 25
        for field, value in totals.items():
            assert sum(r[field] for r in rows) == value, (scope, field)
        assert totals['total_input'] + totals['output_tokens'] == totals['total_tokens']
        assert totals['replies'] + totals['unreported'] == totals['requests']
    tokens = {r['game']: r for r in usage['per_game'] if r['scope'] == 'arc_snapshot'}
    changed = 0
    for game, record in records.items():
        code = game[:4].upper()
        env, steps = games[game], record['steps']
        run, = env['runs']
        used, cleared = level_actions(steps, env['level_count'])
        assert all(s['before_levels'] == (steps[i-1]['levels'] if i else 0)
                   for i, s in enumerate(steps)), game
        assert used == run['level_actions'] and cleared == env['levels_completed'], game
        assert len(steps) == env['actions'] == tokens[code]['actions'] == int(scores[game]['Actions'])
        assert sum(s['action']['action_id'] == 0 for s in steps) == tokens[code]['resets']
        score, per_level = game_score(used, run['level_baseline_actions'], cleared)
        assert isclose(score, env['score']) and isclose(score, float(scores[game]['ARC score (%)'])), game
        assert all(isclose(a, b) for a, b in zip(per_level, run['level_scores'], strict=True)), game
        ledger = [levels[code, i+1] for i in range(len(used))]
        assert [int(r['actions']) for r in ledger] == used
        assert [int(r['human']) for r in ledger] == run['level_baseline_actions']
        assert sum(int(r['total_tokens']) for r in ledger) == tokens[code]['total_tokens']
        if run_games:
            changed += replay(game, record)
    assert sum(e['levels_completed'] for e in games.values()) == card['total_levels_completed'] == 181
    assert sum(e['actions'] for e in games.values()) == card['total_actions'] == 10136
    assert sum(e['completed'] for e in games.values()) == card['total_environments_completed'] == 23
    assert isclose(mean(e['score'] for e in games.values()), card['score'])
    print(f"Verified 25 games, 181/183 levels, 10,136 actions, {card['score']:.4f}%")
    print(f"Reported tokens through the cutoffs: {usage['totals']['arc_snapshot']['total_tokens']:,}")
    if run_games:
        print(f"All final boards matched. Different full observation hashes: {changed}")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--replay', action='store_true', help='Requires the public game files')
    check(parser.parse_args().replay)
