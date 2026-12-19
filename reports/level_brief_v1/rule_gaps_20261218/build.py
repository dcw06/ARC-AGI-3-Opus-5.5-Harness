"""Summarize all accepted turns. No classification by text pattern."""
import csv
import base64
import gzip
from collections import Counter, defaultdict
import json
from extract import HERE, GAMES, action_data


def dump(path, rows):
    with (HERE/path).open('w', newline='') as f:
        out = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


def pack(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(',', ':')) if obj else ''


def anchor(g, s):
    return dict(game=g, level=s['level'], move=s['m'], game_action=s['t'],
                board=f"../stalls_20261218/explorer.html#{g}-{s['level']}/{s['m']}")


def ledger():
    levels, proposals, flags, other, final = [], [], [], [], []
    tests, claims = [], []
    for entry in sorted(GAMES['expected'], key=lambda x: x['game']):
        g = entry['game'][:4].upper()
        steps = action_data(g)
        prompts = [s for s in steps if s['reply']]
        stats = defaultdict(Counter)
        seen, prior = set(), {}
        for s in steps:
            counts = stats[s['level']]
            counts['actions'] += 1
            counts['clears'] += s['clear']
        for r in prompts[-1]['e'].get('rules', []):
            final.append(dict(game=g, last_prompt=prompts[-1]['t'], slot=r['number'], from_level=r['level'],
                              recorded=r['recorded_at'], rule=r['rule'], basis=pack(r['basis']), review=pack(r.get('review'))))
        for i, s in enumerate(prompts):
            loc, e, r = anchor(g, s), s['e'], s['reply']
            c = stats[s['level']]
            c['replies'] += 1
            c['full'] += len(e.get('rules', [])) == 16
            c['max_rules'] = max(c['max_rules'], len(e.get('rules', [])))
            nxt = prompts[i+1] if i+1<len(prompts) else None
            report=e.get('last_test') or (e.get('open_test') if s['clear'] else None)
            if report:
                start=int(report['opened'][1:])
                assert steps[start]['reply']['test']['fixed']==report['fixed']
                matched=sum(bool(t.get('setup_and_inputs_matched')) for t in report['results'])
                tests.append(dict(**anchor(g,steps[start]), cases=len(report['cases']), matched=matched,
                                  complete=report['completed'], last_prompt=s['t'],
                                  reason=report.get('stop','Open when level cleared'),
                                  mismatch=pack(report.get('progress',{}).get('mismatch')),
                                  test=pack(report)))
            for a in r.get('rule_notes', []):
                c['proposed'] += 1
                old = next((b['rule'] for b in e.get('rules', []) if b['number']==a['replaces']), '')
                rules = nxt['e'].get('rules', []) if nxt else []
                saved = next((b for b in rules if b['rule']==a['rule']), {})
                held = next((b for b in nxt['e'].get('unsaved_rule_proposals', []) if
                             b['proposed_at']==s['t'] and b['rule']==a['rule']), {}) if nxt else {}
                assert int(bool(saved)) + int(bool(held)) == int(bool(nxt))
                reason = held.get('reason','')
                result = ('visible' if saved else 'last' if not nxt else 'full_store' if reason.startswith('All rule')
                          else 'mismatch' if held.get('observed') else 'citation_or_comparison')
                c[result] += 1
                proposals.append(dict(**loc, result=result, next_prompt=nxt['t'] if nxt else '',
                                      slot=saved.get('number',''), replaces=a['replaces'], proposal=a['rule'],
                                      previous=old, reason=reason, basis=pack(a.get('basis')),
                                      comparison=pack(a.get('comparison')), observed=pack(held.get('observed'))))
            claims.append(dict(**loc, claims=r.get('hypotheses', [])))
            for h in r.get('hypotheses', []):
                key = (s['level'],h['id'].lower())
                last = prior.get(key, {})
                if h['status']=='contradicted':
                    first = key not in seen
                    seen.add(key)
                    c['ids'] += first
                    c['mentions'] += 1
                    flags.append(dict(**loc, kind='contradicted', target=h['id'], first=int(first),
                                      statement=h['statement'], evidence=pack(h.get('evidence_ids')),
                                      prior_status=last.get('status',''), prior_wording=last.get('statement','')))
                prior[key]=h
            if r.get('challenge'):
                a=r['challenge']
                c['challenges'] += 1
                flags.append(dict(**loc, kind='challenge', target=a['target'], first='', statement=a['difference'],
                                  evidence=a['after'], prior_status='', prior_wording=''))
            for k in ('no_effect_lesson','game_over_lesson','thing_note','test','level_brief'):
                if r.get(k):
                    c[k] += 1
                    other.append(dict(**loc, kind=k, content=pack(r[k])))
        for level,c in stats.items():
            assert c['actions']==entry['level_actions'][level-1]
            names=('actions clears replies full max_rules proposed visible full_store citation_or_comparison mismatch last '
                   'ids mentions challenges no_effect_lesson game_over_lesson thing_note test level_brief').split()
            levels.append(dict(game=g,level=level,**{k:c[k] for k in names}))
    assert len(levels)==183 and sum(x['actions'] for x in levels)==10951
    print({k:sum(x[k] for x in levels) for k in levels[0] if k not in ('game','level','max_rules')})
    for k in ('ids','challenges','full_store','mismatch','full'):
        print(k,sum(bool(x[k]) for x in levels),len({x['game'] for x in levels if x[k]}))
    print('reasons',Counter(p['reason'] for p in proposals))
    print('IDs by game',[(g,sum(l['ids'] for l in levels if l['game']==g)) for g in sorted({l['game'] for l in levels})])
    assert len(tests)==sum(1 for a in other if a['kind']=='test' and 'fixed' in json.loads(a['content']))
    print('tests, cases, matched, complete',len(tests),*(sum(t[k] for t in tests) for k in ['cases','matched','complete']))
    dump('tests.csv',tests)
    dump('levels.csv',levels)
    dump('proposals.csv',proposals)
    dump('flags.csv',flags)
    dump('notes.csv',other)
    dump('last_rules.csv',final)
    return dict(levels=levels,proposals=proposals,flags=flags,notes=other,final=final,tests=tests,claims=claims)


def build():
    data=ledger()
    with (HERE/'cases.tsv').open() as f:
        cases=list(csv.DictReader(f, delimiter='\t'))
    counts={(r['game'],r['level']):r['actions'] for r in data['levels']}
    for x in cases:
        x['level'],x['move']=int(x['level']),int(x['move'])
        assert 1<=x['move']<=counts[x['game'],x['level']]
        x['board']=f"../stalls_20261218/explorer.html#{x['game']}-{x['level']}/{x['move']}"
    assert {x['game'] for x in cases}=={g for g,l in counts}
    data['cases']=cases
    print('cases', Counter(x['kind'] for x in cases))
    claims=data.pop('claims')
    assert len(claims)==10921 and sum(len(x['claims']) for x in claims)==41289
    payload=base64.b64encode(gzip.compress(pack(claims).encode(),mtime=0)).decode()
    template=(HERE/'template.html').read_text().replace('CLAIMS_PAYLOAD',payload)
    (HERE/'review.html').write_text(template.replace('/*DATA*/',pack(data).replace('<', r'\u003c')))


if __name__=='__main__':
    build()
