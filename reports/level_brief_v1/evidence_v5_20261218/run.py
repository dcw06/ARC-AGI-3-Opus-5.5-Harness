"""Evaluate V5 against the frozen offline V4 checks. Uses the recorded decisions."""
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CACHE = ROOT/'.cache'/HERE.name
V4 = HERE.parent/'evidence_v4_20261218'
sys.path[:0] = [str(ROOT/'research/level_brief_v1/evidence_v5'), str(V4)]
import prepare
import replay


def collect(job):
    tree, source, game, expected, inspect = job
    sys.path[:0] = [str(tree),str(ROOT)]
    from research.level_brief_v1 import learning
    assert Path(learning.decision_checks.__file__).is_relative_to(tree)
    original = learning.LearningPolicy
    rows = []
    class Capture(original):
        def request(self, observation, *args, **kw):
            request = super().request(observation, *args, **kw)
            body = json.loads(request['messages'][1]['content'])
            ev = body['evidence']
            check = ev.get('decision_check',{})
            n = len(self.history)+1
            refs = []
            for field in ('reported_difference','unsaved_observation'):
                item = check.get(field)
                if not item:
                    continue
                refs.extend(item['basis'])
                refs.append(item.get('proposed_at') or item['reported_at'])
                if field=='reported_difference':
                    refs.append(item['after'])
                    assert int(item['after'][1:]) < int(item['reported_at'][1:])
                else:
                    assert all(p['rule']!=item['rule'] for p in ev.get('unsaved_rule_proposals',()))
            for r in ev.get('rules',()):
                if 'related_report' in r:
                    item = check['reported_difference']
                    assert item['reported_at']==r['related_report'] and set(item['basis']).intersection(r['basis'])
            visits = check.get('visits',{})
            for v in visits.get('earlier_choices',()):
                refs.append(v['at'])
            if last := visits.get('last_input_again'):
                refs.extend([last['prior'],last['latest']])
                assert last['latest']==f't{n-1}'
            assert all(0 < int(t[1:]) < n for t in refs)
            rows.append(dict(t=n,level=observation.levels_completed+1,check=check,
                             linked=[r['number'] for r in ev['rules'] if 'related_report' in r],
                             condition='required starting condition' in body['output_contract'].get('thing_check',''),
                             direct=[x['difference'] for r in ev['rules'] for x in r.get('reported_exceptions',[])],
                             reasons=[x['reason'] for x in ev.get('review',())]))
            return request
    learning.LearningPolicy = Capture
    try:
        res, snapshots = replay.replay(job)
    finally:
        learning.LearningPolicy = original
    assert len(rows)==res['counts']['decisions']
    if inspect:
        assert snapshots[124]['cases']['separated_change']['observed']=='t114'
        assert snapshots[265]['cases']['different_destinations']['current']['same_size']==['t243']
    tag = game[:4].upper()+('' if 'steps' in expected else '-recent')
    (CACHE/(tag+'.json')).write_text(json.dumps(rows,separators=(',',':')))
    res['checks'] = dict(Counter(name for r in rows for name in r['check']))
    return res


def main():
    CACHE.mkdir(parents=True,exist_ok=True)
    archive = json.loads((V4/'results.json').read_bytes())
    small = json.loads((V4/'examples.json').read_bytes())
    tree = prepare.build()
    print('Testing',tree.name,flush=True)
    version = json.loads((tree/'build.json').read_bytes())
    assert set(version['files'])-set(archive['build']['files'])=={'decision_checks.py'}
    assert {k for k,v in archive['build']['files'].items() if v != version['files'][k]}=={'learning.py','alternative_runs.py'}
    plan = json.loads(replay.PLAN.read_bytes())
    digest = sha256(replay.PLAN.read_bytes()).hexdigest()
    assert digest==archive['plan_sha256']
    jobs = [(tree,ROOT/r['source']/'events.jsonl',r['game'],
             dict(plan['plan'][r['game']],actions=r['actions']),False)
            for r in sorted(plan['expected'],key=lambda r:-r['actions'])]
    with ProcessPoolExecutor(max_workers=4) as pool:
        games = list(pool.map(collect,jobs))
        recent = list(pool.map(collect,replay.saved_games(tree)))
    for current,old in [(games,archive['games']),(recent,small['checks'])]:
        prior = {r['game']:r['counts'] for r in old}
        assert len(prior)==len(current)
        for r in current:
            counts = prior[r['game']]
            assert {**r['counts'],'characters':counts['characters']} == counts
            r['v4_characters'] = counts['characters']
    total = Counter()
    for r in games:
        total.update(r['counts'])
        total.update(r['checks'])
    assert total['decisions']==10921 and total['resets']==30
    res = dict(build=version, plan_sha256=digest, games=games, recent=recent,
               totals=dict(total), v4_characters=archive['totals']['characters'])
    (HERE/'results.json').write_text(json.dumps(res,indent=2)+'\n')
    print('Totals',dict(total),flush=True)

if __name__=='__main__':
    main()
