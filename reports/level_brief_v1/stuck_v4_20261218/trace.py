"""Read-only instrumentation of the published V4 offline replay for the WA30-win archive."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CACHE = ROOT / '.cache' / HERE.name
V4 = HERE.parent / 'evidence_v4_20261218'
sys.path.insert(0, str(V4))
import replay


def collect(job):
    tree, path, name, plan, counts = job
    sys.path[:0] = [str(tree), str(ROOT)]
    from research.level_brief_v1 import learning
    assert Path(learning.__file__).is_relative_to(tree)
    policy = learning.LearningPolicy
    rows = []
    class Inspect(policy):
        def request(self, *args, **kwargs):
            request = super().request(*args, **kwargs)
            n = len(self.history) + 1
            ev = json.loads(request['messages'][1]['content'])['evidence']
            level = plan['steps'][n-1]['before_levels'] + 1
            rows.append(dict(t=n, level=level, evidence={k:ev[k] for k in
                ('rules','rule_cases','frame_changes','unsaved_rule_proposals','revision_evidence',
                 'interaction','review_index','open_test','last_test','review','alternative','level_brief')
                if k in ev}, fields=sorted(ev)))
            return request
    learning.LearningPolicy = Inspect
    try:
        result, _ = replay.replay((tree, path, name, plan, False))
    finally:
        learning.LearningPolicy = policy
    assert result['counts'] == counts and len(rows) == counts['decisions']
    game = name[:4].upper()
    (CACHE / f'{game}.json').write_text(json.dumps(rows,separators=(',',':')))
    return game


def main():
    reference = json.loads((V4/'results.json').read_bytes())
    tree = replay.build()
    assert json.loads((tree/'build.json').read_bytes()) == reference['build']
    print('Verified build',tree.name,flush=True)
    assert sha256(replay.PLAN.read_bytes()).hexdigest() == reference['plan_sha256']
    plan = json.loads(replay.PLAN.read_bytes())
    counts = {row['game']:row['counts'] for row in reference['games']}
    CACHE.mkdir(exist_ok=True, parents=True)
    jobs = []
    for row in plan['expected']:
        name = row['game']
        path = ROOT / row['source'] / 'events.jsonl'
        with path.open('rb') as f:
            source = json.loads(next(f))
        assert source['restored'] == 0 and source['code_sha256'] == plan['code_sha256']
        if name.startswith('wa30-'):
            assert source['action_allowance'] == 2025 and row['actions'] == 2017
        jobs.append((tree,path,name,dict(plan['plan'][name],actions=row['actions']),counts[name]))
    jobs.sort(key=lambda j: (not j[2].startswith('sc25-'),-j[3]['actions']))
    with ProcessPoolExecutor(max_workers=4) as pool:
        assert len(set(pool.map(collect,jobs))) == len(counts) == 25
    print('Matched all archived game counts and V4 request lengths.')

if __name__ == '__main__':
    main()
