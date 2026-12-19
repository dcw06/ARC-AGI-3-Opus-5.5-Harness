"""Offline contract replay of the accepted replies from the 16-rule public run."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / 'research/level_brief_v1/evidence_v3'))
from prepare import build
TREE = build()
sys.path[:0] = [str(TREE), str(ROOT)]
from research.level_brief_v1 import learning, whole_games as W
from tests.test_layered_learning_replay import observation
from agent.action import ActionDecision

assert W.ROOT == TREE
PLAN = ROOT / 'reports/level_brief_v1/data/recorded_actions_16rules_20261218.json'


def rules(body):
    return [{k: rule.get(k) for k in ('number','rule','level','recorded_at','basis')}
            for rule in body['evidence'].get('rules', [])]


def replay(game, plan):
    name = game['game']
    cfg = W.settings(name, W.CAPS[name.split('-')[0]])
    policy = learning.LearningPolicy(cfg)
    counts = Counter()
    sizes = []
    last = plan['plan'][name]['first']
    steps = plan['plan'][name]['steps']
    raw = original = None
    with (ROOT / game['source'] / 'events.jsonl').open('rb') as log:
        bindings = json.loads(next(log))
        assert not bindings['restored'] and bindings['code_sha256']==plan['code_sha256']
        assert bindings['action_allowance']==cfg.max_actions_per_game
        config = json.loads(next(log))['config']
        for key in ('max_input_tokens', 'max_output_tokens', 'max_model_calls', 'max_actions_per_game',
                    'resets_per_game', 'model', 'effort', 'model_retries_per_action'):
            assert config[key] == getattr(cfg,key), (name,key)
        for line in log:
            if b'"kind":"model_entered"' in line:
                original = json.loads(line)['request']['messages'][1]['content']
                raw = None
            elif b'"kind":"model_returned"' in line:
                raw = json.loads(line)['content']
            elif b'"kind":"transition"' in line:
                event = json.loads(line)
                i = len(policy.history)
                step = steps[i]
                assert event['game_id']==name and event['transition_id']==f't{i+1}'
                assert event['before']['observation_sha256']==last and event['action']==step['action']
                last = event['after']['observation_sha256']
                assert last==step['after']
                before,after = observation(event['before']), observation(event['after'])
                assert sha256(after.latest_frame.tobytes()).hexdigest()==step['last_frame']
                if event['action']['action_id']==0:
                    assert original is None and raw is None
                    decision = ActionDecision(0, {}, source='controller_level_reset')
                    answer = dict(action=event['action'], hypotheses=list(policy.hypotheses))
                    counts['resets'] += 1
                else:
                    prompt = policy.request(before)['messages'][1]['content']
                    new,old = json.loads(prompt), json.loads(original)
                    assert rules(new)==rules(old), (name,i,'changed historical rule')
                    assert len(policy.rules)<=16
                    e = new['evidence']
                    counts['decisions'] += 1
                    counts['original_characters'] += len(original)
                    counts['variant_characters'] += len(prompt)
                    sizes.append(len(prompt)-len(original))
                    if 'frame_changes' in e:
                        counts['timelines'] += 1
                        counts['sampled'] += int(e['frame_changes'].get('sampled',False))
                        counts['returned'] += int(e['frame_changes']['returned_to_start'])
                    for field in ('reported_exceptions','measured_cell'):
                        counts[field+'_prompts'] += int(any(field in r for r in e['rules']))
                    decision,answer = policy.parse(raw,before)
                    assert answer['action']==event['action']
                row = policy.observe(before,decision,after,answer)
                assert row['action']==step['action'] and row['transition_id']==event['transition_id']
                raw = original = None
    assert len(policy.history)==len(steps)==game['actions']
    return dict(game=name,cap=cfg.max_actions_per_game,counts=dict(counts)),sizes


if __name__ == '__main__':
    digest = sha256(PLAN.read_bytes()).hexdigest()
    assert digest==json.loads(PLAN.with_name('scorecard_replay_manifest_16rules_wa30_win_20261218.json').read_bytes())['plan_sha256']
    plan = json.loads(PLAN.read_bytes())
    total, sizes, games = Counter(), [], []
    for game in plan['expected']:
        item, deltas = replay(game,plan)
        games.append(item)
        sizes.extend(deltas)
        total.update(item['counts'])
        print(item['game'],item['counts']['decisions'], 'decisions checked',flush=True)
    assert len(games)==25 and total['decisions']==10921 and total['resets']==30
    sizes.sort()
    result=dict(build=json.loads((TREE/'build.json').read_text()),plan_sha256=digest,totals=dict(total),
                extra_prompt_characters=dict(median=sizes[len(sizes)//2],p95=sizes[len(sizes)*95//100],
                                             maximum=sizes[-1]),games=games)
    print(result['totals'],result['extra_prompt_characters'])
    (HERE/'results.json').write_text(json.dumps(result,indent=2)+'\n')
