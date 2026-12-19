"""Join frozen pre-decision evidence to the existing stall windows and proposal ledger."""
from collections import Counter, defaultdict
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
import csv
import json

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
STALL = HERE.parent/'stalls_20261218'
GAPS = HERE.parent/'rule_gaps_20261218'
V4 = HERE.parent/'evidence_v4_20261218'
MAIN = ('Major', 'Short')


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def save(name, rows):
    with (HERE / name).open('w', newline='') as f:
        w = csv.DictWriter(f,fieldnames=rows[0])
        w.writeheader()
        w.writerows(rows)


def key(row):
    return row['game']+'-'+str(row['level'])


def group(rows):
    data = defaultdict(list)
    for row in rows:
        data[key(row)].append(row)
    return data


@lru_cache(None)
def prompts(game):
    return {r['t']:r for r in json.loads((ROOT/'.cache'/HERE.name/(game+'.json')).read_bytes())}


def retention(row):
    n, game = int(row['game_action']), row['game']
    future = [q for t,q in prompts(game).items() if t>n]
    proposal = 'proposal' in row
    text = row['proposal'] if proposal else row['statement']
    data = dict(game=game,level=row['level'],move=row['move'],game_action=n,
                kind='proposal' if proposal else 'challenge', result=row.get('result',row.get('target')),
                ref=row.get('evidence',''),board=row['board'])
    for horizon in (1,4,5,10):
        shown = []
        status = 'no later prompt'
        indexed = ''
        if len(future) >= horizon:
            q = future[horizon-1]
            ev = q['evidence']
            rules = ev.get('rules',[])
            if proposal:
                if any(v['rule']==text for v in rules):
                    shown.append('saved')
                if any(v['rule']==text for v in ev.get('unsaved_rule_proposals',[])):
                    shown.append('pending')
                if horizon == 1:
                    assert q['t'] == int(row['next_prompt'])
                    assert ('saved' in shown) == (row['result']=='visible')
                    assert ('pending' in shown) == (row['result']!='visible')
            else:
                if any(rep['difference']==text for r in rules for rep in r.get('reported_exceptions',[])):
                    shown.append('exception')
                if any(v['reason']==text for v in ev.get('review',[])):
                    shown.append('review')
                indexed = int(any(row['evidence'] in v['compare']+v.get('earlier',[])
                                  for v in ev.get('review_index',{}).values()))
            status = '+'.join(shown) or 'absent'
        data[f'text_{horizon}'] = status
        data[f'indexed_{horizon}'] = indexed
    return dict(**data,text=text)


def find_divergences(level, history):
    """Audit only. Ignore the same meter strips as the stall screen, compare whole board too."""
    stored = json.loads((ROOT/'.cache/stall_audit_20261218'/(key(level)+'.json')).read_bytes())
    valid = np.ones((64,64),bool)
    assert stored['bars']==json.loads(level['ignored_counter_xyxy'])
    for x,y,u,v in stored['bars']:
        valid[y:v+1,x:u+1] = False
    mask = valid.ravel()
    lut = np.array([int(chr(i),16) if chr(i) in '0123456789abcdef' else 255 for i in range(256)],np.uint8)
    def decode(data):
        return lut[np.frombuffer(data.encode(),np.uint8)]
    prev = {}
    prior = None
    assert len(stored['steps']) == int(level['moves'])
    for step in stored['steps']:
        t, m = step['t'], step['m']
        assert t==int(level['first_action'])+m-1
        recorded = history[t-1]
        a, b = decode(step['before']), decode(step['after'])
        assert sha256(b.tobytes()).hexdigest()==recorded['last_frame']
        if t>1:
            assert sha256(a.tobytes()).hexdigest()==history[t-2]['last_frame']
        if prior is not None:
            assert np.array_equal(prior,a)
        prior = b
        if step['k'] != 'move':
            continue
        action = recorded['action']
        k = (a[mask].tobytes(),json.dumps(action,sort_keys=True))
        if k in prev:
            old, oa, ob = prev[k]
            diff = int((ob[mask]!=b[mask]).sum())
            if diff:
                prefix = '../stalls_20261218/explorer.html#'+key(level)+'/'
                yield dict(game=level['game'],level=level['level'],group=level['group'],
                           prior=old['m'],later=m,input=step['a'],different_end_cells=diff,
                           exact_start=bool(np.array_equal(oa,a)),same_attempt=old['attempt']==step['attempt'],
                           first_board=prefix+str(old['m']),second_board=prefix+str(m))
        prev[k] = step,a,b


def tally(records):
    c = Counter()
    for q in records:
        e = q['evidence']
        c['decisions'] += 1
        c['full'] += len(e.get('rules',[]))==16
        c['animation'] += 'frame_changes' in e
        c['sampled'] += e.get('frame_changes',{}).get('sampled',False)
        c['reported_exception'] += any('reported_exceptions' in r for r in e.get('rules',[]))
        c['measured_cell'] += any('measured_cell' in r for r in e.get('rules',[]))
        c['v4_either'] += 'rule_cases' in e
        for name in ('separated_change','different_destinations'):
            c[name] += name in e.get('rule_cases',{})
    return dict(c)


def main():
    levels = read(STALL/'levels.csv')
    reference = json.loads((V4/'results.json').read_bytes())
    path = ROOT/'reports/level_brief_v1/data/recorded_actions_16rules_20261218.json'
    assert sha256(path.read_bytes()).hexdigest()==reference['plan_sha256']
    plan = {g[:4].upper():data['steps'] for g,data in json.loads(path.read_bytes())['plan'].items()}
    orig = {key(r):r for r in read(GAPS/'levels.csv')}
    classes = {key(r):r['group'] for r in levels}
    edits = read(GAPS/'proposals.csv')
    challenges = [r for r in read(GAPS/'flags.csv') if r['kind']=='challenge']
    kept = [dict(group=classes[key(r)], **retention(r)) for r in edits+challenges]
    save('retention.csv',kept)
    assert len(edits)==855 and len(challenges)==47
    proposals = group(edits)
    probes = {(x['game'],x['action']) for x in json.loads(
        (HERE.parent/'evidence_v3_20261218/cell_probe.json').read_bytes())
        if x['prior_result']=='mismatch' and not x['blocked_by']}
    per_level, windows, cases, conflicts = [], [], [], []
    review = group([r for r in read(STALL/'intervals.csv') if r['reason']=='review'])
    for row in levels:
        code, level = row['game'], int(row['level'])
        base = int(row['first_action'])-1
        qs = [q for q in prompts(code).values() if q['level']==level]
        assert all(base<q['t']<=int(row['last_action']) for q in qs)
        stats = tally(qs)
        old = orig[key(row)]
        assert stats['decisions']==int(old['replies']) and stats['full']==int(old['full'])
        info = dict(game=code,level=level,group=row['group'])
        for q in qs:
            e = q['evidence']
            for name,case in e.get('rule_cases',{}).items():
                cases.append(dict(**info,move=q['t']-base,game_action=q['t'],kind=name,
                                  linked_rules=' '.join(str(r['number']) for r in e['rules']
                                                        if name in r.get('check_cases',[])),
                                  evidence=json.dumps(case,separators=(',',':'))))
        reviewed = set()
        for w in review[key(row)]:
            lo, hi = int(w['first_action']),int(w['last_action'])
            selected = [q for q in qs if lo<=q['t']<=hi]
            windows.append(dict(**info,first_move=w['first_move'],last_move=w['last_move'],
                                **tally(selected),board='../stalls_20261218/'+w['link']))
            reviewed.update(q['t'] for q in selected)
        inside = tally([q for q in qs if q['t'] in reviewed])
        differing = list(find_divergences(row,plan[code]))
        conflicts.extend(differing)
        recoverable = sum((code,int(r['game_action'])) in probes and r['result']=='mismatch'
                          for r in proposals[key(row)])
        per_level.append(dict(**info,moves=row['moves'],human=row['human'],outcome=row['outcome'],
                first_action=row['first_action'],last_action=row['last_action'],
                **stats,review_decisions=len(reviewed),review_with_cases=inside.get('v4_either',0),
                **{k:int(old[k]) for k in ('proposed','visible','full_store','citation_or_comparison',
                                           'mismatch','challenges')},lookup_eligible=recoverable,
                divergent_results=len(differing),review_moves=row['review_moves'],
                board='../stalls_20261218/explorer.html#'+key(row)+'/1'))
    assert len(per_level)==183 and len(windows)==95
    for dest,field in [('decisions','decisions'),('with_cases','v4_either'),
                       ('separated_change','separated_change'),('different_destinations','different_destinations')]:
        assert sum(r[field] for r in per_level)==reference['totals'][dest]
    save('levels.csv',per_level)
    save('windows.csv',windows)
    save('comparisons.csv',cases)
    save('divergences.csv',conflicts)
    for groups in [MAIN, ('Major',),('Short',),('Cap',),('Probe','Setback'),tuple(sorted(set(classes.values())))]:
        rows = [r for r in per_level if r['group'] in groups]
        print(' '.join(groups),len(rows),{k:sum(int(r[k]) for r in rows) for k in rows[0]
                if k not in ('game','level','group','outcome','review_moves','board','first_action','last_action')})
    for what in ('challenge','proposal'):
        items = [r for r in kept if r['group'] in MAIN and r['kind']==what and r['result']!='visible']
        for h in (1,4,5,10):
            print(what,h,dict(Counter(r[f'text_{h}'] for r in items)),
                  'indexed',sum(r[f'indexed_{h}'] or 0 for r in items))

if __name__ == '__main__':
    main()
