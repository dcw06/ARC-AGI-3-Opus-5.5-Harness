"""Combine the offline measurements with the review of the saved player notes."""
import base64
import csv
import gzip
from itertools import groupby
import json
from collections import Counter
from scan import HERE, rows


def write(name, values):
    with (HERE / name).open('w', newline='') as file:
        out = csv.DictWriter(file, fieldnames=list(values[0]), lineterminator='\n')
        out.writeheader()
        out.writerows(values)


def ranges(steps, predicate, minimum):
    for valid, group in groupby(steps, key=predicate):
        seq = list(group)
        if valid and len(seq) >= minimum:
            yield seq[0]['m'], seq[-1]['m']


def flags(row):
    steps = row['steps']
    if len(steps) >= row['ref'] + 10:
        yield '10+ above reference', 1, len(steps)
    if steps[-1]['k'] != 'clear':
        yield 'game cap', len(steps), len(steps)
    if sum(s['unchanged'] for s in steps) >= 6:
        yield '6+ unchanged results', 1, len(steps)
    if sum('challenge' in s['reply'] for s in steps) >= 2:
        yield '2+ challenged claims', 1, len(steps)
    for label, check, n in [
            ('unchanged', lambda s:s['unchanged'], 3),
            ('familiar boards', lambda s:s.get('back') is not None, 5),
            ('repeated transitions', lambda s:bool(s.get('again')), 3)]:
        for a,b in ranges(steps,check,n):
            yield label,a,b
    start = 1
    for s in steps:
        m = s['m']
        if s['k'] == 'loss':
            yield 'attempt lost',start,m
        if s['k'] == 'reset' or s['life']:
            if s['life']:
                yield 'life lost',start,m
            start = m+1
        if s.get('back') is not None and m-s['back'] >= 10:
            yield 'returned to earlier board',s['back']+1,m


def metrics(r):
    st = r['steps']
    key = r['id']
    note = cases.get(key, {})
    signals = list(flags(r))
    assert bool(signals) == bool(note), (key,signals)
    k = len(st)
    start = st[0]['t']
    assert st[-1]['t'] == start + k-1
    assert all(s['after']==n['before'] for s,n in zip(st,st[1:]))
    status = 'cleared' if st[-1]['k']=='clear' else 'capped'
    group = note.get('group','Other')
    base = dict(game=r['game'],level=r['level'],group=group)
    windows = []
    for span in note.get('windows','').split():
        a,b = map(int,span.split('-'))
        assert 1 <= a <= b <= k
        windows.append([a,b])
    for why, a,b in [('review',*w) for w in windows]+signals:
        group_steps = st[a-1:b]
        intervals.append(dict(**base,reason=why,first_move=a,last_move=b,first_action=start+a-1,last_action=start+b-1,
                              moves=len(group_steps),link=f'explorer.html#{key}/{a}'))
    indicators = dict(resets=sum(s['k']=='reset' for s in st), life_restarts=sum(s['life'] for s in st),
                      undos=sum(s['a']=='7' for s in st), unchanged=sum(s['unchanged'] for s in st),
                      revisits=sum(s.get('back') is not None for s in st),
                      repeat_transitions=sum(bool(s.get('again')) for s in st),
                      exact_board_input_repeats=sum(bool(s.get('exact')) for s in st),
                      challenges=sum('challenge' in s['reply'] for s in st))
    def fmt(seq):
        return ' '.join(f'{a}-{b}' for a,b in seq)
    summary = dict(**base,outcome=status,moves=k,human=r['ref'],difference=k-r['ref'],first_action=start,
                   last_action=start+k-1,**indicators,review_moves=fmt(windows),
                   review_game_actions=fmt([(a+start-1,b+start-1) for a,b in windows]),
                   findings=note.get('finding',''),signals=' | '.join(dict.fromkeys(w for w,a,b in signals)),
                   ignored_counter_xyxy=json.dumps(r['bars']),source=r['source'])
    levels.append(summary)
    compact = []
    for s in st:
        action = s['a']
        extra = s['reply']
        evidence = [extra.get('thing_check','')]
        if 'challenge' in extra:
            evidence.append('Challenge — '+extra['challenge']['difference'])
        if 'game_over_lesson' in extra:
            evidence.append('After the loss — '+extra['game_over_lesson']['rule'])
        compact.append([action,s['k'],s['after'],s.get('back'),s.get('again'),s['cells'],
                        s['frames'],s['life'],'\n\n'.join(evidence)])
        actions.append(dict(game=r['game'],level=r['level'],move=s['m'],game_action=s['t'],attempt=s['attempt'],
                            input=action,event='life restart' if s['life'] else s['k'],frames=s['frames'],
                            changed_cells=s['cells'],previous_board_after_move=s.get('back'),
                            previous_matching_transition=s.get('again'),previous_full_board_input=s.get('exact'),
                            challenge='challenge' in extra))
    encoded = gzip.compress(json.dumps([st[0]['before'],compact],ensure_ascii=False,separators=(',',':')).encode(),
                            compresslevel=5,mtime=0)
    details[key] = base64.b64encode(encoded).decode()
    return dict(id=key,**{k:v for k,v in summary.items() if k not in ('source','ignored_counter_xyxy')},windows=windows)


if __name__ == '__main__':
    with (HERE/'review.tsv').open() as f:
        cases = {r['level']:r for r in csv.DictReader(f,delimiter='\t')}
    levels,intervals,actions,details = [],[],[],{}
    order = list(cases)
    meta = [metrics(r) for r in rows()]
    meta.sort(key=lambda d:order.index(d['id']) if d['id'] in cases else 999)
    assert len(meta)==183 and len(actions)==10951 and sum(r['resets'] for r in meta)==30
    assert len({(s['game'],s['game_action']) for s in actions})==len(actions)
    assert sum(r['outcome']=='cleared' for r in meta)==181 and len(cases)==45
    assert all((r['difference'] >= 50) == (r['group']=='Major') for r in meta)
    print(Counter(r['group'] for r in meta),len(intervals),'intervals')
    for g in ['Major','Short','Cap','Setback','Probe','Other']:
        part = [r for r in meta if r['group']==g]
        print(g, 'games',len(set(d['game'] for d in part)), 'moves, ref, resets, life',
              [sum(r[k] for r in part) for k in ['moves','human','resets','life_restarts']])
    write('levels.csv',levels)
    write('intervals.csv',intervals)
    write('actions.csv',actions)
    template=HERE/'template.html'
    if template.exists():
        html = template.read_text().replace('/*META*/[]',json.dumps(meta,ensure_ascii=False).replace('<','\\u003c'))
        html = html.replace('/*DATA*/{}',json.dumps(details,separators=(',',':')))
        (HERE/'explorer.html').write_text(html)
