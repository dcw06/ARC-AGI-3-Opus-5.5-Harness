"""Read the December 18 WA30-win plan and acknowledged local logs only."""
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]

CACHE = ROOT / '.cache/stall_audit_20261218'
PLAN = ROOT / 'reports/level_brief_v1/data/recorded_actions_16rules_20261218.json'
BASE = ROOT / 'reports/baseline_continue_v1/data/scorecard_replay_manifest_3.json'


def read():
    plan = json.loads(PLAN.read_bytes())
    proof = json.loads(PLAN.with_name('scorecard_replay_manifest_16rules_wa30_win_20261218.json').read_bytes())
    assert sha256(PLAN.read_bytes()).hexdigest() == proof['plan_sha256']
    humans = {r['id']: r['runs'][0]['level_baseline_actions']
              for r in json.loads(BASE.read_bytes())['official_scorecard']['environments']}
    assert len(plan['expected']) == len(set(r['game'] for r in plan['expected'])) == 25
    for r in sorted(plan['expected'], key=lambda r: r['game']):
        game = r['game']
        history = plan['plan'][game]
        assert len(history['steps']) == r['actions']
        folder = ROOT / r['source']
        summary = json.loads((folder / 'summary.json').read_bytes())
        end, = summary['games']
        assert not summary['problems'] and not end['actions_uncertain']
        n = 0
        levels = defaultdict(list)
        with (folder / 'events.jsonl').open('rb') as stream:
            source = json.loads(next(stream))
            assert source['restored'] == 0 and source['code_sha256'] == plan['code_sha256']
            if game.startswith('wa30-'):
                assert source['action_allowance'] == 2025 and r['actions'] == 2017 and r['levels_completed'] == 9
            last = history['first']
            draft = None
            for line in stream:
                if b'"kind":"model_returned"' in line:
                    draft = json.loads(line)['content']
                elif b'"kind":"transition"' in line:
                    e = json.loads(line)
                    a, b, action = e['before'], e['after'], e['action']
                    s = history['steps'][n]
                    n += 1
                    assert e['game_id'] == game and e['transition_id'] == f't{n}'
                    assert a['observation_sha256'] == last and s['action'] == action
                    last = b['observation_sha256']
                    assert s['after'] == last and b['state'] == s['state']
                    assert a['levels_completed'] == s['before_levels'] and b['levels_completed'] == s['levels']
                    before, after = (np.array(o['frames'][-1], dtype=np.uint8) for o in (a,b))
                    assert sha256(after.tobytes()).hexdigest() == s['last_frame']
                    aid = action['action_id']
                    answer = json.loads(draft) if aid else {}
                    if aid:
                        assert answer['action'] == action
                    draft = None
                    key = str(aid) if aid != 6 else '6({x},{y})'.format(**action['action_data'])
                    level = a['levels_completed'] + 1
                    kind = ('reset' if not aid else 'clear' if b['levels_completed'] == level else
                            'loss' if b['state'] == 'GAME_OVER' else 'move')
                    levels[level].append(dict(t=n, m=len(levels[level])+1, a=key, k=kind, before=before, after=after,
                                              reply=answer, frames=len(b['frames'])))
        assert end['stop_reason'] in ('win', 'action_cap')
        assert n == end['actions_acknowledged'] == r['actions']
        assert [len(levels[i+1]) for i in range(r['levels'])] == r['level_actions']
        for i, steps in levels.items():
            assert (i <= r['levels_completed']) == (steps[-1]['k'] == 'clear')
            yield dict(id=f'{game[:4].upper()}-{i}', game=game[:4].upper(), level=i, ref=humans[game][i-1],
                       source=r['source'], cap=source['action_allowance'], steps=steps)


def measures(row):
    steps = row['steps']
    # Only the counter strips reviewed on this run. The general Bars detector
    # can also match moving pipes, changing platforms and other playable cells.
    g, i = row['game'], row['level']
    counters = {'AR25': [63,0,63,63], 'CN04':[16,0,47,0], 'LP85':[0,0,0,63],
                'R11L':[0,0,0,63], 'LS20':[13,61,54,62], 'SC25':[62,0,63,63],
                'SB26':[0,53,63,53], 'SK48':[0,53,63,53], 'TN36':[1,1,61,1]}
    if g in ('LF52','VC33') or (g == 'SP80' and i in (1,4,6)):
        row['bars'] = [[0,0,63,0]]
    elif g == 'M0R0':
        row['bars'] = [[0,0,63,0], [0,63,63,63]]
    else:
        row['bars'] = [counters.get(g, [0,63,62 if g == 'G50T' and i >= 5 else 63,63])]
    mask = np.zeros((64,64), dtype=bool)
    for x1,y1,x2,y2 in row['bars']:
        mask[y1:y2+1, x1:x2+1] = True
    def key(frame):
        return sha256(frame[~mask].tobytes()).hexdigest()[:24]
    last, edges, raw = {}, {}, {}
    attempt = 1
    for s in steps:
        i = s['m']
        b, a = s['before'], s['after']
        s['life'] = (g == 'LS20' and s['k'] == 'move' and
                     bool((b[61, 13:55] == 3).all() and (a[61, 13:55] == 11).all()) and s['frames'] == 6)
        if s['k'] == 'reset':
            last.clear()
            edges.clear()
            attempt += 1
        s['attempt'] = attempt if s['k'] != 'reset' else attempt-1
        x, y = key(b), key(a)
        s['cells'] = int(np.count_nonzero((a != b) & ~mask))
        s['unchanged'] = bool(s['k'] == 'move' and x == y)
        if s['k'] != 'reset':
            last[x] = i-1
            edge = (x, s['a'], y)
            rawkey = (b.tobytes(), s['a'])
            s['exact'] = raw.get(rawkey)
            raw[rawkey] = i
            s['again'] = edges.get(edge)
            if s['k'] == 'move':
                s['back'] = last.get(y)
                edges[edge] = i
        s['before'] = b.tobytes().hex()[1::2]
        s['after'] = a.tobytes().hex()[1::2]
        if s['life']:
            last.clear()
            edges.clear()


def extract():
    CACHE.mkdir(exist_ok=True, parents=True)
    records = []
    for row in read():
        measures(row)
        (CACHE / (row['id'] + '.json')).write_text(json.dumps(row, separators=(',', ':')))
        records.append((row['id'], len(row['steps'])))
    assert len(records) == 183 and sum(n for k,n in records) == 10951
    (CACHE / 'index.json').write_text(json.dumps(records))
    print(len(records), 'levels verified', sum(n for k,n in records), 'actions')


def rows():
    for ident, n in json.loads((CACHE/'index.json').read_bytes()):
        row = json.loads((CACHE / (ident+'.json')).read_bytes())
        assert len(row['steps']) == n
        yield row

if __name__ == '__main__':
    extract()
