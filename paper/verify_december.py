"""Audit December records offline. Use --write to regenerate the LaTeX exhibits."""
import argparse
import csv
from hashlib import sha256
import json
from math import isclose
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parent
DATA = ROOT / 'data/december'
WRITE = False


def read(name):
    return json.loads((DATA / name).read_text(encoding='utf-8'))


def rows(path):
    with path.open(encoding='utf-8', newline='') as src:
        return list(csv.DictReader(src))


def exhibit(name, lines):
    contents = '\n'.join(lines) + '\n'
    path = ROOT / name
    if WRITE:
        path.write_text(contents, encoding='utf-8')
    assert path.read_text(encoding='utf-8') == contents, name


def close(x, y):
    assert isclose(x, y, abs_tol=1e-9, rel_tol=1e-11), (x, y)


def score(actions, human, completed, levels=None):
    assert len(actions) == len(human) and 0 <= completed <= len(human)
    assert all(h > 0 for h in human) and all(a > 0 for a in actions[:completed])
    points = [min(115., 100*(h/a)**2) if i < completed else 0.
              for i, (a, h) in enumerate(zip(actions, human))]
    if levels is not None:
        assert len(points) == len(levels)
        for x, y in zip(points, levels):
            close(x, y)
    weighted = sum(i*x for i, x in enumerate(points, 1))
    cap = 100 * sum(range(1, completed + 1))
    return min(weighted, cap) / sum(range(1, len(actions) + 1))


def total(records, field):
    return sum(int(r[field]) for r in records)


def check_suite():
    manifest, dataset = read('replay.json'), read('suite.json')
    assert dataset['rule_limit'] == 16 and dataset['effort'] == 'high'
    assert dataset['model'] == 'claude-opus-5-5'
    card = manifest['official_scorecard']
    assert card['competition_mode'] and manifest['every_action_matched']
    assert card['card_id'] == manifest['card_id'] == '31de0c83-5db9-4ab9-8b3c-f098aaab1d69'
    assert manifest['scorecard_url'] == 'https://arcprize.org/scorecards/' + card['card_id']
    assert manifest['scorecard_url'] in (ROOT/'main.tex').read_text()
    games = {r['game']: r for r in dataset['games']}
    service = {r['id']: r for r in card['environments']}
    matches = {r['game']: r for r in manifest['games']}
    old = {r['game_id']: r for r in rows(ROOT/'data/layered_final_per_game.csv')}
    assert len(games) == len(dataset['games']) == len(card['environments']) == len(matches) == 25
    assert games.keys() == service.keys() == matches.keys() == old.keys()
    changed, saved, truncated, costs = [], [], [], []
    for name, r in games.items():
        short = name.split('-')[0]
        e, replay = service[name], matches[name]
        assert e['actions'] == replay['sent'] == replay['recorded_actions'] == replay['matched'] == r['actions']
        assert not replay['same_final_board_other_frames'] and replay['stopped'] is None
        run, = e['runs']
        for key in ('level_actions', 'level_baseline_actions', 'levels_completed', 'resets'):
            assert r[key] == run[key]
        a, b, done = r['level_actions'], r['level_baseline_actions'], r['levels_completed']
        assert len(a) == r['levels'] == int(old[name]['levels']) == e['level_count']
        assert sum(a) == r['actions'] <= r['action_cap']
        assert (done == len(b)) == e['completed'] == (r['stop_reason'] == 'win')
        value = score(a, b, done, r['level_scores'])
        close(value, score(a, b, done, run['level_scores']))
        for original in (e['score'], run['score'], r['score']):
            close(value, original)
        cap = int(old[name]['layer_cap'])
        if cap != r['action_cap']:
            changed.append((short, cap, r['action_cap']))
        count = min(done, sum(sum(a[:i]) <= cap for i in range(1, len(a)+1)))
        prefix = score(a, b, count)
        truncated.append((prefix, count, min(cap, sum(a)), int(count == len(b))))
        if short == 'wa30':
            assert sum(a[:8]) == 1883 and sum(a) == 2017 and count == 7
            assert round(prefix, 2) == 60.79 and round(value, 2) == 85.68
        saved.append(value)
        costs.extend((n-h, short, i, n, h) for i, (n, h) in enumerate(zip(a, b), 1))
    totals = (len(games), total(games.values(), 'levels'), total(games.values(), 'levels_completed'),
              sum(r['levels'] == r['levels_completed'] for r in games.values()), total(games.values(), 'actions'))
    assert totals == (25, 183, 181, 23, 10951) == tuple(card['total_'+key] for key in
        ('environments','levels','levels_completed','environments_completed','actions'))
    assert total(games.values(), 'resets') == 30 and sum(x == 100 for x in saved) == 15
    assert total(games.values(), 'action_cap') == 17675 and total(old.values(), 'layer_cap') == 17500
    assert changed == [('wa30', 1850, 2025)]
    assert {k[:4] for k, v in games.items() if v['levels'] != v['levels_completed']} == {'ls20','bp35'}
    for reported in (card['score'], dataset['summary']['score'], manifest['expected_card_score']):
        close(mean(saved), reported)
    scores, done, used, wins = zip(*truncated)
    assert (round(mean(saved), 2), round(mean(scores), 2), sum(done), sum(used), sum(wins)) == (94.01, 93.01, 179, 10784, 22)
    assert round(mean(saved) - mean(scores), 3) == 0.996
    delta = [r['score'] - float(old[k]['layer_score']) for k,r in games.items()]
    assert [sum(d > 1e-8 for d in delta), sum(abs(d) <= 1e-8 for d in delta), sum(d < -1e-8 for d in delta)] == [9,11,5]
    assert round(mean(scores) - mean(float(r['layer_score']) for r in old.values()), 2) == 7.64
    print('25 public games, 23 wins, 181/183 levels, 10,951 action matches')
    print(f'16 rules {mean(saved):.8f}%   November caps {mean(scores):.8f}%')
    return {k[:4]:r for k,r in games.items()}, {k[:4]:r for k,r in old.items()}, sorted(costs, reverse=True)


def audit_reviews(games, costs):
    levels, windows, pairs, rules = [rows(DATA / (s+'.csv')) for s in ('levels','windows','divergences','rules')]
    stalls = ('Major', 'Short')
    assert len(levels) == len(rules) == 183 and len(windows) == 95
    label = lambda r: (r['game'].lower(), int(r['level']))
    assert len({label(r) for r in levels}) == 183
    ledger = {label(r): r for r in rules}
    major = [r for r in levels if r['group'] == 'Major']
    assert {label(r) for r in major} == {(g, i) for d, g, i, _, _ in costs if d >= 50}
    assert len(major) == 9 and sum(c[0] for c in costs[:9]) == 2240
    assert sum(max(d, 0) for d, *_ in costs) == 2402
    for r in levels:
        g, i = label(r)
        assert int(ledger[g,i]['actions']) == games[g]['level_actions'][i-1]
        assert r['decisions'] == ledger[g,i]['replies']
    assert (total(levels,'decisions'), total(levels,'reminders')) == (10921,2456)
    assert tuple(total(rules,k) for k in ('full','proposed','visible','full_store','citation_or_comparison','mismatch','last')) == (8992,855,595,195,55,8,2)
    heavy = [ledger[label(r)] for r in major]
    assert tuple(total(heavy,k) for k in ('replies','full','proposed','visible','clears')) == (3584,3584,59,19,8)
    for groups, expected in [(stalls,(18,62,60,3199,832,675)), (('Probe','Setback','Cap'),(27,33,29,461,142,53))]:
        ls = [r for r in levels if r['group'] in groups]
        ws = [r for r in windows if r['group'] in groups]
        # Per-level window_* columns already use the union of reviewed intervals.
        observed = (len(ls), len(ws), sum(int(r['reminders'])>0 for r in ws),
                    total(ls,'window_decisions'), total(ls,'window_reminders'), total(ls,'window_beyond_rule_links'))
        assert observed == expected, observed
    pairs = [p for p in pairs if p['group'] in stalls]
    assert len(pairs) == 23 and sum(r['prior_shown_before']=='True' for r in pairs) == 21
    assert all(r['detected_after']=='True' for r in pairs)
    print('Rule edits and V5 prompt coverage, 183 levels and 95 review intervals, agree')


def selected(games):
    trials = {}
    build = None
    for short in ('sc25','cd82','tn36'):
        d, g = read(short+'.json'), games[short]
        assert d['game'] == g['game'] and d['action_cap'] == g['action_cap']
        assert d['model'] == 'claude-opus-5-5' and d['effort'] == 'high' and d['rule_limit'] == 16
        assert d['restored_actions'] == 0 and d['level_baseline_actions'] == g['level_baseline_actions']
        assert d['previous_v2']['level_actions'] == g['level_actions']
        close(d['previous_v2']['local_score'], g['score'])
        assert build is None or build == d['updated_build']
        build = d['updated_build']
        for key in ('previous_v2','previous_v3','updated_v5'):
            if key not in d:
                continue
            r = d[key]
            assert sum(r['level_actions']) == r['actions'] == r['offline_replay_actions_matched'] <= d['action_cap']
            close(score(r['level_actions'],d['level_baseline_actions'],r['levels_completed'],r['level_scores']),r['local_score'])
        v = d['updated_v5']
        assert v['record_integrity_verified'] and v['build_hashes_verified'] and v['actions_uncertain'] == 0
        assert all(segment['next_request_matched'] for segment in v['verified_continuations'])
        trials[short] = d
        print(f"{short.upper()} V5  {v['levels_completed']} levels, {v['actions']} actions, {v['local_score']:.2f}% locally")
    assert trials['sc25']['updated_v5']['actions'] == 244 and trials['cd82']['updated_v5']['actions'] == 91
    tn = trials['tn36']
    latest, previous = tn['updated_v5'], tn['previous_v2']
    assert latest['actions'] == 208 and latest['level_actions'] == [13,15,22,15,19,64,60]
    assert latest['levels_completed'] == 7 and latest['resets'] == 0
    assert [s['through_action'] for s in latest['verified_continuations']] == [87,150]
    assert previous['actions'] == 349 and previous['level_actions'][-2:] == [24,220]
    assert sum(latest['level_actions'][:6])-sum(previous['level_actions'][:6]) == 19
    assert round(previous['local_score'], 2) == 88.19 and latest['local_score'] == 100
    assert '208 actions' in (ROOT/'sections/05_results.tex').read_text()
    return trials


def exhibits(games, old, costs, trials):
    games_tex = [r'\begin{table}[H]\centering\small',
        r'\begin{tabular*}{\linewidth}{@{\extracolsep{\fill}}lrrrrrrr@{}}\toprule',
        r' & \multicolumn{2}{c}{November RHAE (\%)} & \multicolumn{5}{c}{December, 16 rules}\\',
        r'\cmidrule(lr){2-3}\cmidrule(l){4-8}',
        r'Game & Baseline & Layered & Cap & Actions & Resets & Levels & RHAE (\%)\\\midrule']
    for short, g in sorted(games.items()):
        p = old[short]
        row = [r'\texttt{'+short+'}', f"{float(p['baseline_score']):.2f}", f"{float(p['layer_score']):.2f}",
               f"{g['action_cap']:,}", f"{g['actions']:,}", str(g['resets']), f"{g['levels_completed']}/{g['levels']}", f"{g['score']:.2f}"]
        games_tex.append((r'\rowcolor{wash}' if g['levels_completed']<g['levels'] else '')+' & '.join(row)+r'\\')
    games_tex.extend([r'\midrule All games & 46.20 & 85.37 & 17,675 & 10,951 & 30 & 181/183 & 94.01\\\bottomrule',
        r'\end{tabular*}',
        r'\caption{Competition-mode replay by game. The last row sums counts and averages unrounded game scores. Shading marks the two unfinished December games. Only \texttt{wa30} had a higher December cap. Table~\ref{tab:layered-games} gives the corresponding November counts.}\label{tab:dec-games}',
        r'\end{table}'])
    exhibit('tables/december_games.tex',games_tex)
    chart = [r'\begin{figure}[H]\centering\small', r'\setlength{\tabcolsep}{4pt}',
        r'\begin{tabular}{@{}lrrlr@{}}\toprule',
        r'Level & Agent & Human & \multicolumn{2}{l@{}}{Actions above the human reference}\\\midrule']
    for d, short, i, n, h in costs[:9]:
        color = 'accent' if i <= games[short]['levels_completed'] else 'black!65'
        bar = r'\makebox[0.40\linewidth][l]{\textcolor{'+color+r'}{\rule{'+f'{0.4*d/costs[0][0]:.5f}'+r'\linewidth}{6pt}}}'
        chart.append(r'\texttt{'+short+'} L'+str(i)+f' & {n:,} & {h:,} & '+bar+f' & +{d}'+r'\\')
    chart.extend([r'\bottomrule\end{tabular}',
        r'\caption{The nine largest positive differences in the December 16-rule run. The bars start at zero. The gray bar marks the only unfinished level in this group. Counts include explicit resets.}\label{fig:delays}', r'\end{figure}'])
    exhibit('figures/delays.tex',chart)
    fresh = [r'\begin{table}[H]\centering\small',
        r'\begin{tabular*}{\linewidth}{@{\extracolsep{\fill}}lrrrrrrr@{}}\toprule',
        r' & & \multicolumn{2}{c}{16 rules} & \multicolumn{2}{c}{V3} & \multicolumn{2}{c}{V5}\\',
        r'\cmidrule(lr){3-4}\cmidrule(lr){5-6}\cmidrule(l){7-8}',
        r'Game & Cap & Actions & Score & Actions & Score & Actions & Score\\\midrule']
    detail = [r'\begin{table}[H]\centering\small',
        r'\begin{tabular*}{\linewidth}{@{\extracolsep{\fill}}llrrrrrrrr@{}}\toprule',
        r'Game & Run & L1 & L2 & L3 & L4 & L5 & L6 & L7 & Resets\\\midrule']
    for short, d in trials.items():
        code = r'\texttt{'+short+'}'
        line = [code, str(d['action_cap'])]
        ref = d['level_baseline_actions']
        detail.append(' & '.join([code,'Human']+list(map(str,ref))+['--']*(8-len(ref)))+r'\\')
        for key, label in [('previous_v2','16 rules'),('previous_v3','V3'),('updated_v5','V5')]:
            if key not in d:
                line.extend(['--','--'])
                continue
            r = d[key]
            line.extend([str(r['actions']),f"{r['local_score']:.2f}"])
            cells = [str(n) if i<r['levels_completed'] else (str(n)+'*' if n else '--') for i,n in enumerate(r['level_actions'])]
            detail.append(' & '.join(['',label]+cells+['--']*(7-len(cells))+[str(r['resets'])])+r'\\')
        detail.append(r'\addlinespace[2pt]')
        fresh.append(' & '.join(line)+r'\\')
    fresh.extend([r'\bottomrule\end{tabular*}',
        r'\caption{One run per available version on each selected game. Scores are percentages calculated locally. The 16-rule columns repeat the corresponding December records. The other columns use fresh play. A dash means no V3 trial. Table~\ref{tab:dec-levels} gives per-level action counts.}\label{tab:fresh}',
        r'\end{table}'])
    detail.extend([r'\bottomrule\end{tabular*}',
        r'\caption{Actions per level, including resets. Human rows show the scoring references. An asterisk marks an unfinished level. A dash indicates an unreached or inapplicable entry.}\label{tab:dec-levels}',r'\end{table}'])
    exhibit('tables/selected_trials.tex',fresh)
    exhibit('tables/december_levels.tex',detail)


def main():
    global WRITE
    if not __debug__:
        raise RuntimeError('Run the verifier without -O')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true',help='update generated tables and chart')
    WRITE = parser.parse_args().write
    source = read('sources.json')
    for file, record in source['files'].items():
        assert sha256((DATA/file).read_bytes()).hexdigest() == record['file_sha256'], file
    assert source['commit'] in (ROOT/'main.tex').read_text()
    from figures.render_jumps import check
    check()
    games, old, costs = check_suite()
    audit_reviews(games,costs)
    trials = selected(games)
    exhibits(games,old,costs,trials)
    for path in ['main.tex','sections/01_introduction.tex','sections/05_results.tex','sections/06_discussion.tex']:
        tex = (ROOT/path).read_text(encoding='utf-8')
        assert '94.01' in tex and '16-rule' in tex and 'V5' in tex, path
    assert all(x in (ROOT/'sections/05_results.tex').read_text() for x in
               ('93.01', '10,951', '10,784', '179/183', '181/183', '832 of 3,199', '60 of 62'))
    print('December tables and figure agree with the saved records.')


if __name__ == '__main__':
    main()
