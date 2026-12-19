"""Produce a self-contained, offline view of the 18 stalls and the budget cutoff."""
import csv
from html import escape as esc
import json
from audit import HERE, ROOT, prompts, read, key, group


def link(s, m, label):
    return f'<a href="../stalls_20261218/explorer.html#{s}/{m}">{esc(label)}</a>'


def main():
    levels = {key(r):r for r in read(HERE/'levels.csv')}
    retention = group(read(HERE/'retention.csv'))
    tests = {key(r):r for r in read(HERE/'returns.csv')}
    windows = group(read(HERE/'windows.csv'))
    findings = list(csv.DictReader((HERE/'findings.tsv').open(),delimiter='\t'))
    assert len(findings)==19 and {v['id'] for v in findings}=={
        k for k,r in levels.items() if r['group'] in ('Major','Short','Cap')}
    top = []
    blocks = []
    for f in findings:
        s = f['id']
        r = levels[s]
        name = r['game']+' L'+r['level']
        m = int(f['move'])
        t = int(r['first_action'])+m-1
        e = prompts(r['game'])[t]['evidence']
        history = json.loads((ROOT/'.cache/stall_audit_20261218'/(s+'.json')).read_bytes())
        step = history['steps'][m-1]
        assert step['t']==t and step['m']==m and step['reply']['thing_check']
        reply = step['reply']
        rules = []
        for item in f['rules'].split():
            rule = e['rules'][int(item)-1]
            assert rule['number']==int(item)
            rules.append('<p><b>Rule '+item+'</b> · '+esc(rule['rule'])+'</p>')
        cases = e.get('rule_cases',{})
        if cases:
            rules.append('<details><summary>V4 comparison on this decision</summary><pre>'+
                         esc(json.dumps(cases,indent=2))+'</pre></details>')
        if not rules:
            rules.append('<p>No numbered rule selected for this observation.</p>')
        board = link(s,m,'Inspect move '+str(m))
        headers = ' · '.join(link(s, w['first_move'], w['first_move']+'–'+w['last_move']) for w in windows[s])
        cue = r['review_with_cases']+' / '+r['review_decisions']
        stored = r['visible']+' / '+r['proposed'] if int(r['proposed']) else '—'
        alt = ''
        if s in tests:
            x = tests[s]
            stop = x['omit_first']+'–'+x['omit_last']
            alt = 'Skipped '+link(s,x['omit_first'],stop)+' in a fresh copy. '
            if x['cleared']=='True':
                alt += 'The remaining inputs cleared in '+x['actions_played']+' moves, down from '+x['original']+'.'
            else:
                alt += 'The remaining inputs failed to clear.'
            if x['first_divergence']:
                j=x['first_divergence']
                alt += ' The first difference outside the meter appeared at the input from '+link(s,j,'move '+j)+'.'
        else:
            alt = 'No winning suffix to test.' if r['outcome']=='capped' else 'No eligible return on the successful attempt.'
        changes = []
        for edit in sorted(retention[s],key=lambda x:int(x['move'])):
            if edit['result']=='visible':
                continue
            title = 'Challenge to '+edit['result'] if edit['kind']=='challenge' else {
                'full_store':'No available slot','mismatch':'Cell mismatch',
                'citation_or_comparison':'Comparison or citation missing'}[edit['result']]
            changes.append('<p>'+link(s,edit['move'],'m'+edit['move'])+' · <b>'+esc(title)+'</b> · '+
                           esc(edit['text'])+'</p>')
        details = ('<details><summary>Deferred edits and challenges ('+str(len(changes))+')</summary>'+
                   ''.join(changes)+'</details>') if changes else ''
        aim = esc(reply['thing_check'])
        if reply.get('challenge'):
            aim += '</p><p><b>Challenge</b> · '+esc(reply['challenge']['difference'])
        top.append(f'''<tr><th><a href="#{s}">{name}</a></th><td>{esc(f['focus'])}</td>
            <td>{r['moves']}</td><td>{stored}</td><td>{cue}</td></tr>''')
        blocks.append(f'''<article id="{s}"><a class="up" href="#index">All levels ↑</a>
            <small>{r['group']} · {r['moves']} moves · {r['outcome']}</small>
            <h2>{name} · {esc(f['focus'])}</h2><p>{esc(f['diagnosis'])}</p>
            <p class="advice"><b>Check</b> · {esc(f['check'])}</p>
            <div class="cols"><section><h3>Rules before move {m}</h3>{''.join(rules)}</section>
            <section><h3>Recorded aim · {board}</h3><p>{aim}</p>
            <h3>Local replay</h3><p>{alt}</p></section></div>
            <p>Review windows &nbsp; {headers}</p>{details}</article>''')
    doc = '''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Rule evidence at 18 stalls</title>
<style>
*{box-sizing:border-box}body{margin:auto;max-width:1050px;padding:3vw;color:#1b3032;background:#f5f6f3;font:16px/1.55 system-ui,sans-serif}
h1,h2,h3,p{margin:0 0 .8em}h1,h2{letter-spacing:-.03em;line-height:1.18}h1{font-size:clamp(30px,4vw,46px)}h2{margin-top:.4em}h3{font-size:16px}
a,summary{color:#00645c;text-underline-offset:3px;cursor:pointer}small{font-weight:bold;color:#4e6364;text-transform:uppercase;letter-spacing:.06em}
article,header{background:white;border:1px solid #d2ded9;border-radius:15px;margin:0 0 22px;padding:clamp(14px,3vw,32px)}
article:target{border-color:#16786c}table{width:100%;border-collapse:collapse;font-size:14px;font-variant-numeric:tabular-nums}
td,th{padding:7px;text-align:left;border-bottom:1px solid #dae5dd}th{white-space:nowrap}
td:nth-child(n+3),thead th:nth-child(n+3){text-align:right;white-space:nowrap}thead{color:#52686a}.scroll{overflow:auto}
.cols{display:grid;grid-template-columns:1fr 1fr;gap:20px}section{font-size:14px;min-width:0;background:#f4f6f5;border-radius:10px;padding:16px;margin:8px 0 15px}
.up{float:right;font-size:14px}pre{max-height:350px;overflow:auto}details{font-size:14px}summary{font-weight:600;margin-bottom:8px}
.advice{border-left:3px solid #11776b;padding-left:12px}tr:hover{background:#eff6f2}
@media(max-width:710px){.cols{grid-template-columns:1fr;gap:0}td,th{padding:6px}}
</style><body><header id="index"><small>Local 94.01% run · 25 games · extended WA30</small>
<h1>Which rule evidence reached the player?</h1>
<p>V4 showed a comparison during 3 of the 62 stall windows, all in SC25 L6. These were earlier shots. The agent already had the size rule when planning its jump.</p>
<p>Select a level to compare rules in the reconstructed prompt with the original player's stated aim. The next columns show level moves, proposals visible in a numbered slot on the next decision, and decisions with a V4 comparison inside the review windows. The final row is a separate budget cutoff.</p>
<div class="scroll"><table><thead><tr><th>Level</th><th>Issue to inspect</th><th>Moves</th><th>Saved / proposed</th><th>V4 / reviewed</th></tr></thead><tbody>'''
    doc += ''.join(top)+'''</tbody></table></div><p>Each local test omits one return to a previous board on the winning attempt, ignoring known meter strips. It reuses the later actions. These checks use hindsight. A fresh model can choose differently.</p>
<a href="README.md">Methods and limitations</a> · <a href="levels.csv">All 183 levels</a> · <a href="retention.csv">Retention checks</a></header>'''
    (HERE/'review.html').write_text(doc+''.join(blocks)+'</body></html>')

if __name__=='__main__':
    main()
