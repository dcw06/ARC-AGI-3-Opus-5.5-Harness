"""Reconstruct what the player actually saw, from the accepted dispatches only."""
import json
from hashlib import sha256
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CACHE = ROOT / '.cache/rule_gaps_20261218'
PLAN = ROOT / 'reports/level_brief_v1/data/recorded_actions_16rules_20261218.json'
GAMES = json.loads(PLAN.read_bytes())
def action_data(code):
    return json.loads((CACHE/(code+'.json')).read_bytes())

def collect():
    CACHE.mkdir(parents=True,exist_ok=True)
    assert sha256(PLAN.read_bytes()).hexdigest() == json.loads(PLAN.with_name('scorecard_replay_manifest_16rules_wa30_win_20261218.json').read_bytes())['plan_sha256']
    n=0
    for entry in GAMES['expected']:
        name=entry['game']
        code=name[:4].upper()
        expected=GAMES['plan'][name]
        steps=[]
        evidence=answer=None
        last=expected['first']
        with (ROOT / entry['source'] / 'events.jsonl').open('rb') as f:
            source=json.loads(next(f))
            assert source['code_sha256']==GAMES['code_sha256'] and source['restored']==0
            if code=='WA30':
                assert source['action_allowance']==2025 and entry['actions']==2017 and entry['levels_completed']==9
            for line in f:
                if b'"kind":"model_entered"' in line:
                    event=json.loads(line)
                    evidence=json.loads(event['request']['messages'][1]['content'])['evidence']
                    answer=None
                elif b'"kind":"model_returned"' in line:
                    answer=json.loads(line)['content']
                elif b'"kind":"transition"' in line:
                    t=len(steps)+1
                    ev=json.loads(line)
                    b,a=ev['before'],ev['after']
                    exp=expected['steps'][t-1]
                    assert ev['game_id']==name and ev['transition_id']==f't{t}' and ev['action']==exp['action']
                    assert last==b['observation_sha256'] and a['observation_sha256']==exp['after']
                    last=exp['after']
                    assert sha256(np.asarray(a['frames'][-1],dtype=np.uint8).tobytes()).hexdigest()==exp['last_frame']
                    if ev['action']['action_id']:
                        reply=json.loads(answer)
                        assert reply['action']==ev['action'] and evidence is not None
                    else:
                        assert answer is None
                        reply,evidence={},{}
                    level=b['levels_completed']+1
                    m=t-sum(entry['level_actions'][:level-1])
                    assert 1<=m<=entry['level_actions'][level-1]
                    keys=('rules','unsaved_rule_proposals','review_index','protected_rules','level_brief','open_test',
                          'last_test','hypotheses','no_effect_lessons','game_over_lessons','measured','interaction')
                    saved={k:evidence[k] for k in keys if k in evidence}
                    saved['objects']=[{k:v[k] for k in ('look','does','basis','review') if k in v}
                                      for v in evidence.get('things',{}).get('looks',[]) if v.get('does')]
                    steps.append(dict(t=t,level=level,m=m,reply=reply,e=saved,clear=a['levels_completed']==level,
                                      state=a['state'],frames=len(a['frames']),act=ev['action']['action_id']))
                    answer=evidence=None
        assert len(steps)==entry['actions']
        (CACHE/(code+'.json')).write_text(json.dumps(steps,separators=(',',':')))
        n+=len(steps)
    assert n==10951
    print(len(GAMES['expected']),'games,',n,'acknowledged moves checked')

if __name__=='__main__':
    collect()
