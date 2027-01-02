"""Verify the published Memory.2.2 results offline. --replay also runs local game files."""
import argparse
import csv
import json
from math import exp, isclose, log, sqrt
from pathlib import Path
from statistics import mean, stdev
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
from reports.level_brief_v1.memory2_final_20261227.verify import replay
from research.baseline_continue_v1.replay_scorecard import game_score, level_actions

MEMORY2 = HERE.parent / 'memory2_final_20261227'
AFTER_RECORD = {'bp35-0a0ad940': 27}     # Memory.2 played BP35 to 700. Its published record ends at 673, on level 9
PRICE = dict(new_input=4, cache_write=8, cache_read=.2, output=20)     # Opus 5.5, dollars per million tokens


def table(path):
    with path.open(newline='') as stream:
        return list(csv.DictReader(stream))


def ratio(pairs):
    """Moves per level against Memory.2 over levels both cleared, with two standard errors counted by game."""
    games = [(sum(log(a / b) for a, b in levels), len(levels)) for levels in pairs]
    n, k = sum(m for _, m in games), len(games)
    centre = sum(s for s, _ in games) / n
    error = sqrt(sum((s - centre * m) ** 2 for s, m in games) * k / (k - 1)) / n
    return [round(exp(centre + z * error), 3) for z in (0, -2, 2)], n


def check(run_games):
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    records = json.loads((HERE / 'actions.json').read_bytes())
    earlier = json.loads((MEMORY2 / 'actions.json').read_bytes())
    scores = {r['game']: r for r in table(HERE / 'scores.csv')}
    usage = {r['game']: r for r in table(HERE / 'usage.csv')}
    levels = {(r['game'], int(r['level'])): r for r in table(HERE / 'levels.csv')}
    assert records.keys() == earlier.keys() == scores.keys() == usage.keys() and len(records) == 25
    assert len(levels) == 183
    card = json.loads((HERE / 'scorecard.json').read_bytes())
    official = {e['id']: e for e in card['environments']}
    assert card['competition_mode'] and official.keys() == records.keys()
    pairs, changed = {}, 0
    for game, record in records.items():
        row, limit = scores[game], int(scores[game]['move_limit'])
        rows = [levels[game, i + 1] for i in range(int(row['levels']))]
        human, cleared = [int(r['human']) for r in rows], {}
        for side, steps in (('', record['steps']), ('memory2_', earlier[game]['steps'][:limit])):
            assert all(s['before_levels'] == (steps[i - 1]['levels'] if i else 0) for i, s in enumerate(steps)), game
            used, done = level_actions(steps, len(rows))
            total, per_level = game_score(used, human, done)
            if side:
                used[done:done + 1] = [n + AFTER_RECORD.get(game, 0) for n in used[done:done + 1]]
            assert isclose(total, float(row[side + 'score'])) and done == int(row[side + 'levels_cleared']), game
            assert sum(used) == int(row[side + 'moves']) <= limit, game
            assert [int(r[side + 'moves']) for r in rows] == used, game
            assert all(isclose(a, float(r[side + 'level_score'])) for a, r in zip(per_level, rows, strict=True)), game
            if not side:
                env, (run,) = official[game], official[game]['runs']
                assert run['level_actions'] == used and run['level_baseline_actions'] == human, game
                assert env['levels_completed'] == done and isclose(env['score'], total), game
            cleared[side] = used[:done]
        pairs[game] = list(zip(cleared[''], cleared['memory2_']))
        tokens = usage[game]
        assert isclose(sum(int(tokens[k]) * v for k, v in PRICE.items()) / 1e6, float(tokens['cost_usd']), abs_tol=1e-4)
        # one accepted reply per move, except restarts made by the player itself
        assert int(tokens['replies']) - int(tokens['rejected_replies']) == int(row['moves']) - int(row['restarts'])
        if run_games:
            changed += replay(game, record)
    total = lambda field, rows=scores: sum(float(r[field]) for r in rows.values())
    assert total('levels_cleared') == 181 and total('memory2_levels_cleared') == 179
    assert total('moves') == 7701 and total('memory2_moves') == 10113
    print(f"Verified 25 games: score {mean(float(r['score']) for r in scores.values()):.2f} against "
          f"{mean(float(r['memory2_score']) for r in scores.values()):.2f}, levels 181 against 179 of 183, "
          'moves 7,701 against 10,113')
    assert card['total_actions'] == 7701 and card['total_levels_completed'] == 181
    assert card['total_environments_completed'] == 24
    assert isclose(card['score'], mean(float(r['score']) for r in scores.values()))
    print(f"ARC scorecard {card['card_id']}: {card['score']:.4f}%, equal in every game")
    gaps = [float(r['score']) - float(r['memory2_score']) for r in scores.values()]
    gap, error = mean(gaps), stdev(gaps) / sqrt(len(gaps))
    print(f'Score gap {gap:.2f} points ({gap - 2 * error:.1f} to {gap + 2 * error:.1f})')
    full = [g for g, r in scores.items() if isclose(float(r['memory2_score']), 100)]
    for name, games in (('All games', list(pairs)), ('Memory.2 below 100', [g for g in pairs if g not in full]),
                        ('Memory.2 at 100', full)):
        (centre, low, high), n = ratio([pairs[g] for g in games])
        print(f'{name} ({len(games)}): moves per level {centre} times Memory.2 ({low} to {high}) on {n} levels')
    v5 = {}
    for r in table(HERE / 'v5_levels.csv'):
        if r['cleared'] == 'True':
            v5.setdefault(r['game'], []).append(int(r['moves']))
    mine = {g: [int(r['moves']) for (name, _), r in levels.items() if name == g and r['cleared'] == 'True'] for g in v5}
    (centre, low, high), n = ratio([list(zip(mine[g], v5[g])) for g in v5])
    print(f'Against V5 ({len(v5)}): moves per level {centre} times V5 ({low} to {high}) on {n} levels')
    old = [r for r in table(MEMORY2 / 'usage.csv') if r['scope'] == 'original_caps' and r['game'] != 'TOTAL']
    assert len(old) == 25
    cost = sum(int(r['total_input']) * 4 + int(r['output_tokens']) * 20 for r in old) / 1e6
    tokens = sum(int(r[k]) for r in usage.values() for k in PRICE)
    print(f"Tokens {tokens:,} against {sum(int(r['total_tokens']) for r in old):,}. "
          f"List-price cost ${total('cost_usd', usage):,.2f} against ${cost:,.2f}")
    if run_games:
        print(f'All final boards matched. Different full observation hashes: {changed}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--replay', action='store_true', help='Requires the public game files')
    check(parser.parse_args().replay)
