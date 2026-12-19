"""Check SC25's opening clicks and hint timing offline. Reads only saved events and local game files."""
import hashlib
import json
from pathlib import Path
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RUN = 'evidence-v3-sc25-20261218T060314Z'
log, = (ROOT/'.cache/alternatives').glob(f'evidence-v3-*/.cache/claude_arc_runs/{RUN}/events.jsonl')
tree = log.parents[3]
sys.path[:0] = [str(tree), str(ROOT)]
from agent.action import ActionDecision
from research.action_waste_v1.local_game import LocalGame
from research.level_brief_v1.alternatives import Alternatives, move


def read_prefix(path, stop):
    actions, hints = {}, []
    for line in path.open('rb'):
        e = json.loads(line)
        if e['kind']=='source_bindings':
            digest = e['code_sha256']['research/level_brief_v1/alternatives.py']
        elif e['kind']=='configuration':
            window = e['config']['history_limit']
        elif e['kind']=='model_entered':
            evidence = json.loads(e['request']['messages'][1]['content'])['evidence']
            if evidence.get('alternative',{}).get('kind')=='layout':
                hints.append(len(actions)+1)
        elif e['kind']=='transition':
            actions[len(actions)+1] = e
            if len(actions)==stop:
                break
    assert len(actions)==stop
    return actions, hints, window, digest


def layout_prompts(actions, window, omit_from_coverage=None):
    memory = Alternatives(window)
    hints = []
    for n, e in actions.items():
        if memory.cue and memory.cue.kind=='layout':
            hints.append(n)
        memory.observe(n, np.array(e['before']['frames'][-1],np.uint8), e['action'],
                       [np.array(f,np.uint8) for f in e['after']['frames']],
                       e['after']['state'], e['observed']['level_increased'])
        if n==omit_from_coverage:
            memory.clicks.remove(move(e['action']))
    return hints


def branch(actions, through, repeat):
    engine = LocalGame(actions[1]['game_id'])
    client = engine.bootstrap(actions[1]['game_id'])
    def apply(n):
        a = actions[n]['action']
        return engine.dispatch(client, ActionDecision(a['action_id'],a['action_data'],source='recorded_replay'))
    for n in range(1,through+1):
        assert apply(n).canonical_hash==actions[n]['after']['observation_sha256']
    return apply(repeat)


def check():
    actions, hints, window, digest = read_prefix(log, 91)
    manifest = json.loads((HERE.parent/'data/scorecard_replay_manifest_16rules_wa30_win_20261218.json').read_bytes())
    source, = [e['source'] for e in manifest['expected'] if e['game']==actions[1]['game_id']]
    old, old_hints, _, old_digest = read_prefix(ROOT/source/'events.jsonl', 37)
    assert digest==hashlib.sha256((tree/'research/level_brief_v1/alternatives.py').read_bytes()).hexdigest()
    assert actions[1]['after']['frames']==actions[59]['after']['frames']
    results = []
    for n in (1,59):
        e = actions[n]
        x,y = move(e['action'])
        repeat = branch(actions,n,n)
        first = np.array(e['after']['frames'][-1])
        assert np.array_equal(e['before']['frames'][-1],first)
        results.append(dict(move=n,cell=[x,y],flash_frames=len(e['after']['frames']),
                            first_final=int(first[y,x]),repeat_final=int(repeat.frames[-1][y,x]),
                            changed_cells=int(np.count_nonzero(first!=repeat.frames[-1]))))
    assert layout_prompts(actions,window)==hints
    counterfactual = layout_prompts(actions,window,omit_from_coverage=1)
    without_icon = branch(actions,89,91)
    assert without_icon.canonical_hash==actions[91]['after']['observation_sha256']
    return dict(identical_opening_animations=True,repeat_checks=results,
                first_layout_prompt=hints[0],first_if_opening_click_excluded_from_coverage=counterfactual[0],
                prior_first_layout_prompt=old_hints[0],same_alternatives_source_in_prior_run=digest==old_digest,
                skip_90_matches_recorded_91=True)


if __name__=='__main__':
    print(json.dumps(check(),indent=2))
