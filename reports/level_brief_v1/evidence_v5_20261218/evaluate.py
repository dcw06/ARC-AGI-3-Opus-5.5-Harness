"""Post-hoc scoring of prompt evidence, separate from the player and the replay."""
import csv
from collections import Counter
from functools import lru_cache
from itertools import groupby
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PREV = HERE.parent/'stuck_v4_20261218'
STALL = ('Short','Major')


def read(name):
    with (PREV/name).open() as f:
        return list(csv.DictReader(f))


def save(name, rows):
    with (HERE/name).open('w',newline='') as f:
        writer = csv.DictWriter(f,fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)


@lru_cache(None)
def game(code):
    records = json.loads((ROOT/'.cache'/HERE.name/(code+'.json')).read_bytes())
    return {q['t']:q for q in records}


def stats(rows):
    checks = [q['check'] for q in rows]
    return dict(decisions=len(rows),condition_request=sum(q['condition'] for q in rows),
                reminders=sum(bool(c) for c in checks),
                beyond_rule_links=sum(bool(set(c)-{'compare_rules'}) for c in checks),
                compare_rules=sum('compare_rules' in c for c in checks),
                recalled_challenge=sum('reported_difference' in c for c in checks),
                recalled_draft=sum('unsaved_observation' in c for c in checks),
                repeat_context=sum('visits' in c for c in checks),
                earlier_choices=sum('earlier_choices' in c.get('visits',{}) for c in checks),
                diverged=sum(c.get('visits',{}).get('last_input_again',{}).get('same_visible_end') is False
                             for c in checks))


def compare_retention():
    records = []
    for old in read('retention.csv'):
        if old['group'] not in STALL or old['result']=='visible':
            continue
        code = old['game']
        t = int(old['game_action'])
        later = [q for i,q in game(code).items() if i>t]
        challenge = old['kind']=='challenge'
        r = {k:old[k] for k in ('game','level','move','kind','result','board')}
        field = 'reported_difference' if challenge else 'unsaved_observation'
        def recalled(q):
            p = q['check'].get(field,{})
            return p.get('reported_at' if challenge else 'proposed_at')==f't{t}' and (
                p.get('difference' if challenge else 'rule')==old['text'])
        reminders = [q['t'] for q in later if recalled(q)]
        r.update(first_recall=reminders[0] if reminders else '',prompts_recalled=len(reminders))
        for h in (1,4,5,10):
            before = old[f'text_{h}']
            if len(later)<h:
                assert before=='no later prompt'
                r[f'v4_at_{h}']=r[f'v5_at_{h}']=''
                continue
            q = later[h-1]
            prior = before!='absent'
            if challenge:
                assert prior==(old['text'] in q['direct']+q['reasons'])
            r[f'v4_at_{h}']=int(prior)
            r[f'v5_at_{h}']=int(prior or recalled(q))
        records.append(r)
    save('retention.csv',records)
    summary = {}
    for kind in ('challenge','proposal'):
        rows = [r for r in records if r['kind']==kind]
        out = summary[kind] = dict(total=len(rows),recalled=sum(bool(r['first_recall']) for r in rows))
        for h in (1,4,5,10):
            eligible = [r for r in rows if r[f'v5_at_{h}']!='']
            out[h] = dict(available=len(eligible),v4=sum(r[f'v4_at_{h}'] for r in eligible),
                          v5=sum(r[f'v5_at_{h}'] for r in eligible))
    return summary


def main():
    replay = json.loads((HERE/'results.json').read_bytes())
    path = (HERE/'replay.log').read_text().splitlines()[0].split()[-1]
    assert json.loads((ROOT/'.cache/alternatives'/path/'build.json').read_bytes())==replay['build']
    levels = {(r['game'],r['level']):r for r in read('levels.csv')}
    windows = []
    for r in read('windows.csv'):
        code = r['game']
        base = int(levels[code,r['level']]['first_action'])-1
        qs = [q for t,q in game(code).items() if int(r['first_move'])<=t-base<=int(r['last_move'])]
        assert len(qs)==int(r['decisions'])
        info = {k:r[k] for k in ('game','level','group','first_move','last_move','board')}
        windows.append(dict(**info,**stats(qs)))
    save('windows.csv',windows)
    coverage = []
    for (code,level),r in levels.items():
        qs = [q for q in game(code).values() if q['level']==int(level)]
        assert len(qs)==int(r['decisions'])
        w = [x for x in windows if x['game']==code and x['level']==level]
        inside = {i for x in w for i in range(int(x['first_move']),int(x['last_move'])+1)}
        selected = [q for q in qs if q['t']-int(r['first_action'])+1 in inside]
        assert len(selected)==int(r['review_decisions'])
        coverage.append(dict(game=code,level=level,group=r['group'],**stats(qs),
            **{'window_'+k:v for k,v in stats(selected).items()},board=r['board']))
    save('levels.csv',coverage)
    tests = []
    for r in read('divergences.csv'):
        code = r['game']
        base = int(levels[code,r['level']]['first_action'])-1
        q = game(code)[base+int(r['later'])+1]
        prior = f"t{base+int(r['prior'])}"
        last = q['check'].get('visits',{}).get('last_input_again',{})
        match = last.get('same_visible_end') is False and last['prior']==prior
        if match:
            assert last['identical_start']==(r['exact_start']=='True')
        before = game(code)[q['t']-1]['check'].get('visits',{})
        offered = any(x['at']==prior for x in before.get('earlier_choices',[]))
        tests.append(dict(**r,prior_shown_before=offered,detected_after=match))
    save('divergences.csv',tests)
    summary = dict(retention=compare_retention())
    for name,groups in [('stalls',STALL),('other_flags',('Cap','Probe','Setback'))]:
        ws = [w for w in windows if w['group'] in groups]
        ls = [l for l in coverage if l['group'] in groups]
        ts = [x for x in tests if x['group'] in groups]
        summary[name] = dict(levels=len(ls),levels_with_reminders=sum(l['window_reminders']>0 for l in ls),
             windows=len(ws),windows_with_reminders=sum(w['reminders']>0 for w in ws),
             window_totals={k:sum(l['window_'+k] for l in ls) for k in stats([])},
             diverging_pairs=len(ts),prior_shown=sum(t['prior_shown_before'] for t in ts),
             detected_after=sum(t['detected_after'] for t in ts))
    summary['all'] = {k:sum(l[k] for l in coverage) for k in stats([])}
    assert summary['all']['decisions']==10921
    for k in ['visits','reported_difference','unsaved_observation','compare_rules']:
        counts = Counter()
        longest = 0
        for row in replay['games']:
            values = game(row['game'][:4].upper()).values()
            for shown, members in groupby(values, key=lambda q:q['check'].get(k)):
                if shown:
                    length = len(list(members))
                    counts['total']+=length
                    longest = max(longest,length)
        assert counts['total']==replay['totals'][k]
        summary.setdefault('longest_identical_run',{})[k]=longest
    # Selected checkpoints are evaluation fixtures, never installed in the policy.
    checks = {}
    for name, m in [('SC25',30),('SC25',80),('SC25',84),('BP35',190),('LF52',305),
                    ('G50T',59),('WA30',1),('CN04',268)]:
        level = {'SC25':6,'BP35':7,'LF52':9,'G50T':7,'WA30':8,'CN04':6}[name]
        t = int(levels[name,str(level)]['first_action'])+m-1
        checks[f'{name} L{level} m{m}']=game(name)[t]['check']
    for t in (124,265,274,285,344):
        checks[f'SC25 recent t{t}']=game('SC25-recent')[t]['check']
    (HERE/'examples.json').write_text(json.dumps(checks,indent=2)+'\n')
    (HERE/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps(summary))
    assert checks['SC25 L6 m30']['compare_rules'][0]['rule']==14
    assert checks['SC25 L6 m80']['reported_difference']['after']=='t181'
    assert checks['SC25 L6 m84']['reported_difference']['after']=='t204'
    assert checks['SC25 recent t124']['unsaved_observation']['proposed_at']=='t115'
    assert checks['SC25 recent t285']['reported_difference']['after']=='t274'
    assert checks['WA30 L8 m1']['unsaved_observation']['proposed_at']=='t430'
    assert checks['CN04 L6 m268']['visits']['last_input_again']['same_visible_end'] is False
    for name,ref in [('LF52 L9 m305','t906'),('BP35 L7 m190','t409')]:
        assert ref in [q['at'] for q in checks[name]['visits']['earlier_choices']]

if __name__=='__main__':
    main()
