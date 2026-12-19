"""Hold citations and cell choice fixed, remove only the model-supplied color pairs."""
import csv
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / 'research/level_brief_v1/evidence_v3'))
from prepare import build
tree = build()
sys.path[:0] = [str(tree), str(ROOT)]
from research.level_brief_v1 import rule_checks

assert Path(rule_checks.__file__).resolve().is_relative_to(tree)


def probe():
    # Derive both tests from the original acknowledged history. Nothing is committed.
    folder = HERE.parent / 'rule_gaps_20261218'
    with (folder / 'proposals.csv').open() as f:
        proposals = [p for p in csv.DictReader(f) if p['comparison']]
    manifest = json.loads((HERE.parent / 'data/scorecard_replay_manifest_16rules_wa30_win_20261218.json').read_bytes())
    result = []
    for game in manifest['expected']:
        name = game['game'][:4].upper()
        edits = [p for p in proposals if p['game']==name]
        if not edits:
            continue
        history = []
        with (ROOT / game['source'] / 'events.jsonl').open('rb') as f:
            for line in f:
                if b'"kind":"model_entered"' in line:
                    request = json.loads(line)['request']['messages'][1]['content']
                elif b'"kind":"transition"' in line:
                    event = json.loads(line)
                    n = len(history)+1
                    assert event['game_id']==game['game'] and event['transition_id']==f't{n}'
                    for p in edits:
                        if int(p['game_action'])!=n:
                            continue
                        old = json.loads(request)['evidence']['rules'][int(p['replaces'])-1]
                        assert old['rule']==p['previous']
                        refs = json.loads(p['basis'])
                        original = json.loads(p['comparison'])
                        short = {k:original[k] for k in ('earlier','later','at')}
                        legacy = rule_checks.compare(history,old['basis'],refs,original)
                        observed = rule_checks.compare(history,old['basis'],refs,short)
                        assert (legacy is None)==(p['result']=='visible')
                        result.append(dict(game=name, action=n, prior_result=p['result'], cell=short,
                                           blocked_by=observed and observed['reason']))
                    history.append({k:dict(frames=[event[k]['frames'][-1]]) for k in ('before','after')})
    assert len(result)==len(proposals)
    return result


if __name__ == '__main__':
    rows = probe()
    (HERE / 'cell_probe.json').write_text(json.dumps(rows,indent=2)+'\n')
    for outcome in sorted(set(r['prior_result'] for r in rows)):
        cases = [r for r in rows if r['prior_result']==outcome]
        print(outcome,len(cases),'passed after lookup',sum(r['blocked_by'] is None for r in cases))
