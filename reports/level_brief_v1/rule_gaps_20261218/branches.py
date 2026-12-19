"""Offline comparisons. Only public actions and returned frames are used."""
from hashlib import sha256
import json
import sys
import numpy as np
from extract import GAMES,HERE,ROOT
sys.path.insert(0,str(ROOT))
from research.action_waste_v1.local_game import game_class,perform


def steps(code,level):
    entry,=[r for r in GAMES['expected'] if r['game'].startswith(code.lower()+'-')]
    history=GAMES['plan'][entry['game']]
    start=sum(entry['level_actions'][:level-1])
    end=start+entry['level_actions'][level-1]
    engine=game_class(entry['game'])()
    perform(engine,{'action_id':0})
    moves=[s['action'] for s in history['steps'][start:end]]
    for i,s in enumerate(history['steps'][:end],1):
        out=perform(engine,s['action'])
        a=np.asarray(out.frame[-1],dtype=np.uint8)
        assert sha256(a.tobytes()).hexdigest()==s['last_frame'] and out.levels_completed==s['levels'], (code,i,i-start,out.levels_completed,s['levels'])
        if i>start:
            yield i-start,engine,moves,a,out


def act(a):
    if isinstance(a,dict):
        return a
    if isinstance(a,tuple):
        return dict(action_id=6,action_data=dict(x=a[0],y=a[1]))
    return dict(action_id=a,action_data={})


def follow(code, level, at, actions):
    # Some game objects share state even after a deep copy. Start each trial
    # with a new local game and check every original board up to the branch.
    for m, branch, _, _, out in steps(code,level):
        if m==at:
            break
    assert m==at and out.levels_completed==level-1
    for j,a in enumerate(actions,1):
        assert act(a)["action_id"] in [int(getattr(x,"value",x)) for x in out.available_actions]
        out=perform(branch,act(a))
        if out.state.name!='NOT_FINISHED' or out.levels_completed>=level:
            break
    return j,out,np.asarray(out.frame[-1],dtype=np.uint8)


def pattern(a):
    return '/'.join(''.join('%x'%v for v in row) for row in a)


def check():
    ans={}
    for m,engine,moves,a,out in steps('LS20',7):
        if m in (25,92,138):
            outcomes={}
            for direction in [1,2,3,4]:
                _,q,b=follow('LS20',7,m,[direction])
                outcomes[direction]=pattern(b[55:61:2,3:9:2])
            assert [k for k,v in outcomes.items() if v!=pattern(a[55:61:2,3:9:2])]==[moves[m]['action_id']]
            ans['LS20.7.'+str(m)]=dict(before=pattern(a[55:61:2,3:9:2]),after=outcomes,played=moves[m]['action_id'])
        if m==196:
            target=pattern(a[51:54,30:33])
            ans['LS20.7.196']=dict(target=target,key=pattern(a[55:61:2,3:9:2]))
            assert ans['LS20.7.92']['after'][1]==target
    for m,engine,moves,a,out in steps('LF52',9):
        if m in (243,272,304):
            stop=342 if m==243 else 334
            n,q,b=follow('LF52',9,m,moves[stop:])
            ans[f'LF52.9.{m}']=dict(skip_through=stop,remaining_inputs=n,actions=m+n,cleared=q.levels_completed==9)
    for m,engine,moves,a,out in steps('SC25',6):
        if m in (80,89):
            assert moves[80:84]==moves[89:93]
            _,q,b=follow('SC25',6,m,moves[80:84])
            ans[f'SC25.6.{m}']=dict(frames=len(q.frame),changed_outside_counter=int((a[:,:62]!=b[:,:62]).sum()),
                                      spot=pattern(b[33:37,17:21]),small=pattern(b[41:43,13:15]))
        if m==80:
            n,q,_=follow('SC25',6,m,moves[84:])
            ans['SC25.6.skip']=dict(skipped=[81,84],cleared=q.levels_completed==6,actions=m+n)
    for m,engine,moves,a,out in steps('CN04',6):
        if m==518:
            trials={}
            for name,actions in [('click twice',[(15,42)]*2),('move back and forth',[1,2]),
                                 ('rotate once',[5]),('rotate twice',[5,5])]:
                n,q,b=follow('CN04',6,m,actions)
                trials[name]=dict(steps=n,cleared=q.levels_completed==6,
                                  two_spots_first_frame=[int(q.frame[0][y][x]) for x,y in [(12,36),(15,51)]])
            ans['CN04.6.518']=dict(before=[int(a[y,x]) for x,y in [(12,36),(15,51)]],outcomes=trials)
    # Use independent fresh replays. Check both settings of the bottom left selector.
    for m,engine,moves,a,out in steps('TN36',7):
        if m==202:
            target=a.copy()
    for start,switch in [(12,False),(12,True),(155,False)]:
        for m,engine,moves,a,out in steps('TN36',7):
            if m==start:
                break
        if switch:
            a=np.asarray(perform(engine,act((5,58))).frame[-1])
        delta=[(x,y) for x in (34,39,44,49,54,59) for y in (33,36,39,42,45,48) if target[y,x]!=a[y,x]]
        for x in delta:
            b=np.asarray(perform(engine,act(x)).frame[-1])
        same=bool(np.array_equal(target[2:],b[2:]))
        for x in moves[202:]:
            out=perform(engine,x)
        cleared=out.levels_completed==7
        ans[f'TN36.7.{start}.{int(switch)}']=dict(selector=[5,58] if switch else None,toggle=delta,
            matches_outside_meter=same,suffix_from=203,actions=start+int(switch)+len(delta)+len(moves[202:]),cleared=cleared)
        assert cleared and same==(switch or start==155)
    for m,engine,moves,a,out in steps('WA30',8):
        if m in (26,140,1345):
            cases={}
            for x in [1,2,3,4,5]:
                n,q,b=follow('WA30',8,m,[x])
                cases[x]=dict(f_pixels=int((b[:-1]==15).sum()),at_block=pattern(b[12:16,28:32]))
            ans['WA30.8.'+str(m)]=dict(f_pixels=int((a[:-1]==15).sum()),at_block=pattern(a[12:16,28:32]),cases=cases)
    assert all(r['cleared'] for r in ans.values() if 'cleared' in r)
    assert [k for k,v in ans['CN04.6.518']['outcomes'].items() if v['cleared']]==['rotate twice']
    assert [k for k,v in ans['WA30.8.1345']['cases'].items() if not v['f_pixels']]==[5]
    assert ans['SC25.6.80']['changed_outside_counter']==0 and ans['SC25.6.89']['changed_outside_counter']>0
    return ans

if __name__=='__main__':
    result=check()
    print(json.dumps(result))
    (HERE/'branches.json').write_text(json.dumps(result,indent=2)+'\n')
