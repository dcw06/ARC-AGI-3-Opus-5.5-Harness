"""Recheck recorded SC25 decisions and run four offline controls at the saved move-269 checkpoint."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
record = json.loads((HERE/'checkpoint.json').read_bytes())['updated_v3']
log, = (ROOT/'.cache/alternatives').glob('evidence-v3-*/.cache/claude_arc_runs/'+record['run']+'/events.jsonl')
assert sha256(log.read_bytes()).hexdigest()==record['event_log_sha256']
sys.path[:0] = [str(log.parents[3]), str(ROOT)]
from agent.action import ActionDecision
from research.action_waste_v1.local_game import LocalGame


def load():
    evidence, reply, transitions = {}, {}, {}
    for raw in log.open('rb'):
        e = json.loads(raw)
        n = len(transitions)+1
        if e['kind']=='model_entered':
            evidence[n] = json.loads(e['request']['messages'][1]['content'])['evidence']
            last = None
        elif e['kind']=='model_returned':
            last = e['content']
        elif e['kind']=='transition':
            transitions[n] = e
            if e['action']['action_id']:
                reply[n] = json.loads(last)
                assert reply[n]['action']==e['action']
    assert len(transitions)==269
    return evidence, reply, transitions


def branch(ts, start, inputs):
    """Use a new local client. All inputs replay actions already present in the checkpoint."""
    engine = LocalGame(ts[1]['game_id'])
    client = engine.bootstrap(ts[1]['game_id'])
    def apply(i):
        a = ts[i]['action']
        return engine.dispatch(client, ActionDecision(a['action_id'],a['action_data'],source='recorded_replay'))
    for i in range(1,start+1):
        assert apply(i).canonical_hash==ts[i]['after']['observation_sha256']
    for i in inputs:
        after = apply(i)
    # In these level 5 checks the cup is above row 15. Only the movable piece
    # occupies palette indices 9 or 10 below the cup.
    board = after.frames[-1]
    y,x = np.where(np.isin(board,[9,10]) & (np.arange(len(board))[:,None]>14))
    assert x.size in (4,16)
    return [int(x.min()),int(y.min()),int(x.max()),int(y.max())]


def check():
    ev, replies, ts = load()
    def frame(n,k):
        return np.asarray(ts[n][k]['frames'][-1])
    def unchanged_area(n,area):
        return np.array_equal(frame(n,'before')[area],frame(n,'after')[area])
    def rule(prompt,number):
        return next(x for x in ev[prompt]['rules'] if x['number']==number)

    # Repeated inputs from the same visible board can give different outcomes.
    assert np.array_equal(frame(2,'before'),frame(59,'before'))
    assert ts[2]['action']==ts[59]['action']
    assert frame(2,'after')[55,30]==14 and frame(59,'after')[55,30]==2
    assert any(l['after']=='t59' for l in ev[270]['no_effect_lessons'])

    # The same citation appears in the accurate draft and the later saved claim.
    assert unchanged_area(114,np.s_[22:26,43:47])
    assert np.all(frame(114,'after')[22:26,55:59]==2)
    assert not unchanged_area(114,np.s_[22:26,55:59])
    draft = replies[115]['rule_notes'][0]
    saved = rule(125,9)
    assert draft['basis']==saved['basis']==['t114']
    assert 'stayed in place' in draft['rule'] and 'moving the tip into' in saved['rule']
    assert ev[124]['interaction']['observed']=='t114'
    unsaved = {(q['proposed_at'], q['rule']):q['reason'] for d in ev.values()
               for q in d.get('unsaved_rule_proposals',[])}
    assert unsaved[115,draft['rule']]=='All rule slots are in use.'
    capacity = [n for (n,_),reason in unsaved.items() if reason=='All rule slots are in use.']

    # The only excluded cells are the timer columns. Compare whole animations.
    assert ts[151]['action']==ts[186]['action']
    assert np.array_equal(frame(151,'before')[:,:62],frame(186,'before')[:,:62])
    assert np.array_equal(*[np.array(ts[n]['after']['frames'])[:,:,:62] for n in (151,186)])
    assert any('t151' in x['compare'] for x in ev[157]['review'])
    assert any('t151' in x['compare'] for x in ev[186]['review'])

    comparison = replies[215]['rule_notes'][0]['comparison']
    x,y = comparison['at']
    pairs = {n:[int(frame(n,k)[y,x]) for k in ['before','after']] for n in [144,214]}
    assert pairs[144]==pairs[214] and rule(270,9)['recorded_at']=='o144'
    assert 'measured_cell' in rule(228,14)

    jump = [241,242,243]
    resize = [237,238,239,240]
    controls = dict(jump_from_264=branch(ts,264,jump),
                    resize_then_jump_from_264=branch(ts,264,resize+jump),
                    move_onto_small_pad_then_jump_from_269=branch(ts,269,[269,269]+jump),
                    resize_then_jump_from_269=branch(ts,269,resize+jump))
    return dict(through=269,same_visible_center_click_different_outcome=[2,59],
                position_unchanged_at_114=True,first_full_prompt=min(i for i in ev if len(ev[i].get('rules',[]))==16),
                rejected_for_capacity=capacity,unsaved_by_reason=dict(Counter(unsaved.values())),
                level1_rules_created_before_or_at_101_still_present=sum(int(x['recorded_at'][1:])<=101 for x in ev[270]['rules']),
                repeated_inputs=[151,186],identical_frames_excluding_timer=len(ts[151]['after']['frames']),
                cell_at_215=comparison['at'],observed_pairs=pairs,
                piece_bounds_after_offline_controls=controls)


if __name__=='__main__':
    print(json.dumps(check(),indent=2))
