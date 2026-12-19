"""One prespecified same-board omission per eligible flagged level, with a control."""
import csv
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
STALL = HERE.parent / 'stalls_20261218'
PLAN = ROOT / 'reports/level_brief_v1/data/recorded_actions_16rules_20261218.json'
sys.path.insert(0, str(ROOT))
from research.action_waste_v1.local_game import game_class, perform


def candidates():
    actions = defaultdict(list)
    with (STALL / 'actions.csv').open() as f:
        for r in csv.DictReader(f):
            actions[r['game'], r['level']].append(r)
    with (STALL / 'levels.csv').open() as f:
        levels = list(csv.DictReader(f))
    for level in levels:
        if level['group'] == 'Other' or level['outcome'] != 'cleared':
            continue
        rows = actions[level['game'], level['level']]
        assert len(rows) == int(level['moves']) and rows[-1]['event'] == 'clear'
        choices = []
        for r in rows:
            # Use the previous appearance, as recorded by the prior stall screen.
            prev = r['previous_board_after_move']
            if r['attempt'] != rows[-1]['attempt'] or not prev or r['event'] != 'move':
                continue
            a, b = int(prev), int(r['move'])
            if b - a >= 2:
                choices.append((a, b))
        if choices:
            a, b = min(choices, key=lambda p: (p[0] - p[1], p[0]))
            yield level, a, b


def check(job):
    row, a, b = job
    plan = json.loads(PLAN.read_bytes())
    game, = [k for k in plan['plan'] if k.startswith(row['game'].lower()+'-')]
    level = int(row['level'])
    start, end = int(row['first_action']) - 1, int(row['last_action'])
    steps = plan['plan'][game]['steps']
    assert b < end - start
    valid = np.ones((64,64), dtype=bool)
    for x,y,u,v in json.loads(row['ignored_counter_xyxy']):
        valid[y:v+1,x:u+1] = False

    def pixels(out):
        return np.asarray(out.frame[-1],dtype=np.uint8).copy()

    def new():
        engine = game_class(game)()
        out = perform(engine, {'action_id':0})
        return engine, out

    def verified(engine, step):
        out = perform(engine, step['action'])
        assert sha256(pixels(out).tobytes()).hexdigest() == step['last_frame']
        assert out.levels_completed == step['levels'] and out.state.name == step['state']
        return out

    # Original control. Save the actual boards along the suffix to detect the
    # first divergence, even if the branch ultimately clears too.
    engine, out = new()
    boards = {0:pixels(out)}
    for i, step in enumerate(steps[:end],1):
        out = verified(engine, step)
        if i >= start + a:
            boards[i] = pixels(out)
    assert out.levels_completed == level
    pa, pb = boards[start+a], boards[start+b]
    assert np.array_equal(pa[valid],pb[valid])
    result = dict(game=row['game'],level=level,group=row['group'],original=end-start,
                  omit_first=a+1,omit_last=b,length=b-a,exact_board=bool(np.array_equal(pa,pb)),
                  first_divergence=None,cleared=False)
    engine, out = new()
    for step in steps[:start+a]:
        out = verified(engine,step)
    assert out.levels_completed == level - 1 and np.array_equal(pixels(out),pa)
    used = a
    for i in range(start+b+1, end+1):
        act = steps[i-1]['action']
        assert act['action_id'] != 0
        if act['action_id'] not in [int(getattr(x,'value',x)) for x in out.available_actions]:
            result['stop'] = 'input unavailable'
            break
        out = perform(engine, act)
        used += 1
        if result['first_divergence'] is None and (out.levels_completed != steps[i-1]['levels'] or
                out.state.name != steps[i-1]['state'] or not np.array_equal(pixels(out)[valid],boards[i][valid])):
            result['first_divergence'] = i-start
        if out.levels_completed == level:
            result.update(cleared=True,stop='clear')
            break
        if out.state.name != 'NOT_FINISHED':
            result['stop'] = out.state.name
            break
    result.setdefault('stop','suffix exhausted')
    result['actions_played'] = used
    return result


def main():
    assert sha256(PLAN.read_bytes()).hexdigest() == json.loads(
        (HERE.parent/'evidence_v4_20261218/results.json').read_bytes())['plan_sha256']
    jobs = list(candidates())
    with ProcessPoolExecutor(max_workers=4) as pool:
        rows = list(pool.map(check,jobs))
    with (HERE/'returns.csv').open('w',newline='') as f:
        writer = csv.DictWriter(f,fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
    print(len(rows),'paired local checks,',sum(r['cleared'] for r in rows),'clears after omission')

if __name__ == '__main__':
    main()
