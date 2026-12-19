"""Offline prompt replay. No player responses are generated and no game is scored."""
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT/'research/level_brief_v1/evidence_v4'))
from prepare import build

PLAN = ROOT/'reports/level_brief_v1/data/recorded_actions_16rules_20261218.json'
V3 = HERE.parent/'evidence_v3_20261218/results.json'
CHECKPOINTS = (114,115,124,125,145,157,174,215,216,230,243,244,265,270,274,275,293,331,342,344)


def replay(data):
    tree, source, game, expected, inspect = data
    sys.path[:0] = [str(tree),str(ROOT)]
    from research.level_brief_v1 import learning, whole_games as W
    from tests.test_layered_learning_replay import observation
    from agent.action import ActionDecision
    assert W.ROOT==tree
    cfg = W.settings(game,W.CAPS[game.split('-')[0]])
    player = learning.LearningPolicy(cfg)
    requests = Counter()
    snapshots = {}
    original = reply = None
    last = expected.get('first')
    with source.open('rb') as stream:
        binding = json.loads(next(stream))
        assert binding['kind']=='source_bindings' and binding['action_allowance']==cfg.max_actions_per_game
        for raw in stream:
            if b'"kind":"model_entered"' in raw:
                original = json.loads(raw)['request']['messages'][1]['content']
                reply = None
            elif b'"kind":"model_returned"' in raw:
                reply = json.loads(raw)['content']
            elif b'"kind":"transition"' in raw:
                event = json.loads(raw)
                i = len(player.history)
                assert event['game_id']==game and event['transition_id']==f't{i+1}'
                assert last is None or last==event['before']['observation_sha256']
                last = event['after']['observation_sha256']
                before, after = observation(event['before']),observation(event['after'])
                if 'steps' in expected:
                    step = expected['steps'][i]
                    assert step['after']==last and step['action']==event['action']
                    assert sha256(after.latest_frame.tobytes()).hexdigest()==step['last_frame']
                if not event['action']['action_id']:
                    decision = ActionDecision(0,{},source='controller_level_reset')
                    answer = dict(action=event['action'], hypotheses=list(player.hypotheses))
                    requests['resets'] += 1
                else:
                    request = player.request(before)
                    chars = sum(len(m['content']) for m in request['messages'])
                    assert chars//2 <= cfg.max_input_tokens
                    message = request['messages'][1]['content']
                    body = json.loads(message)
                    ev = body['evidence']
                    old = json.loads(original)['evidence']
                    def rules(e):
                        return [tuple(q.get(k) for k in ('number','rule','level','recorded_at','basis'))
                                for q in e.get('rules',())]
                    assert rules(ev)==rules(old) and len(player.rules)<=16, (game,i)
                    requests['decisions'] += 1
                    requests['characters'] += len(message)
                    if 'steps' not in expected:
                        requests['original_characters'] += len(original)
                    if cases := ev.get('rule_cases'):
                        requests['with_cases'] += 1
                        if 'thing_check' in body['output_contract']:
                            assert 'setup matches' in body['output_contract']['thing_check']
                            requests['cases_with_check'] += 1
                        requests.update(cases.keys())
                        for item in cases.values():
                            sequences = [item]
                            for group in ('same_edit','observed_resizes','cases','same_pixels_at_end'):
                                sequences.extend(item.get(group,()))
                            assert all(int(x['observed'][1:])<=i for x in sequences if 'observed' in x)
                    if inspect and i+1 in CHECKPOINTS:
                        snapshots[i+1] = dict(cases=ev.get('rule_cases',{}),
                            linked_rules={str(r['number']):r['check_cases'] for r in ev['rules'] if 'check_cases' in r})
                    decision,answer = player.parse(reply,before)
                    assert answer['action']==event['action']
                row = player.observe(before,decision,after,answer)
                assert row['action']==event['action'] and row['transition_id']==event['transition_id']
                original=reply=None
    assert len(player.history)==expected['actions']
    print(game,len(player.history),'actions matched',dict(requests),flush=True)
    return dict(game=game,counts=dict(requests)),snapshots


def saved_games(tree):
    for name in ['sc25_v3_20261218','cd82_v3_20261218']:
        report = json.loads((HERE.parent/name/'results.json').read_bytes())
        result = report['updated_v3']
        path, = (ROOT/'.cache/alternatives').glob('evidence-v3-*/.cache/claude_arc_runs/'+result['run']+'/events.jsonl')
        assert sha256(path.read_bytes()).hexdigest()==result['event_log_sha256']
        yield tree, path, report['game'], result, name.startswith('sc25')


def main():
    tree = build()
    print('Frozen build',tree.name,flush=True)
    version = json.loads((tree/'build.json').read_bytes())
    with ProcessPoolExecutor(max_workers=4) as pool:
        checks = list(pool.map(replay,saved_games(tree)))
        shots = checks[0][1]
        remote = lambda n: shots[n]['cases']['separated_change']
        destinations = lambda n: shots[n]['cases']['different_destinations']
        assert 'separated_change' not in shots[114]['cases']
        assert remote(124)['observed']=='t114' and remote(124)['gap_before']==8
        assert remote(124)['start_pixels_restored'] and remote(124)['matching_region_now']==[7,28,10,31]
        assert 'separated_change' in shots[125]['linked_rules']['9']
        assert remote(145)['same_edit'][-1]['observed']=='t144'
        assert remote(157)['observed']=='t114'
        assert remote(215)['observed']=='t214' and remote(215)['gap_before']==22
        assert 't144' in {r['observed'] for r in remote(215)['same_edit']}
        assert 'separated_change' in shots[215]['linked_rules']['9']
        assert 'different_destinations' not in shots[243]['cases']
        for n in [244,265,270,274,331,342,344]:
            pair = destinations(n)
            assert [(x['size'],x['after'][:2]) for x in pair['cases'][:2]]==[([4,4],[51,35]),([2,2],[29,39])]
            assert 't243' in pair['current']['same_size'] and 't230' not in pair['current']['same_size']
        assert destinations(265)['observed_resizes'][0]['observed']=='t240'
        assert any(x['observed']=='t274' for x in destinations(342)['same_pixels_at_end'])
        sample = dict(build=version,checks=[c[0] for c in checks],decisions=shots)
        (HERE/'examples.json').write_text(json.dumps(sample,indent=2)+'\n')
        if '--examples-only' in sys.argv:
            return
        plan = json.loads(PLAN.read_bytes())
        reference = json.loads(V3.read_bytes())
        digest = sha256(PLAN.read_bytes()).hexdigest()
        assert digest==reference['plan_sha256']
        jobs = [(tree,ROOT/row['source']/'events.jsonl',row['game'],
                 dict(plan['plan'][row['game']],actions=row['actions']),False)
                for row in sorted(plan['expected'],key=lambda x:-x['actions'])]
        games = [row for row,_ in pool.map(replay,jobs)]
    totals = Counter()
    for row in games:
        totals.update(row['counts'])
    assert len(games)==25 and totals['decisions']==10921 and totals['resets']==30
    previous = reference['totals']['variant_characters']
    result = dict(build=version,plan_sha256=digest,totals=dict(totals),
                  v3_characters=previous,change_pct=100*(totals['characters']/previous-1),games=games)
    print('Total',result['totals'], 'change %',result['change_pct'])
    (HERE/'results.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':
    main()
