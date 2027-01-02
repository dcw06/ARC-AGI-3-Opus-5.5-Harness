# Evidence V5 for the 16-rule player

V5 is an opt-in extension of [V4](../evidence_v4/README.md). It helps the player check the conditions for a proposed move, retrieve earlier objections to a claim and compare earlier choices from similar views.

[Evaluation on the 94.01% run](../../../reports/level_brief_v1/evidence_v5_20261218/README.md) · [Decision checks](decision_checks.py) · [Integration patch](variant.patch) · [Synthetic tests](check.py)

## What changes

* When rules and the existing `thing_check` field are available, the contract asks the player to name the rule it relies on, check the starting condition and predict the effect. A deliberate probe can state what it tests. This is guidance. The harness cannot judge the truth of arbitrary prose.
* When observations match, `evidence.decision_check.compare_rules` shows up to three numbered rules with their matched transition IDs. Signals include a return to a similar start on this level, two distinct clicks in the same order before an earlier click, and an observation cited by a tentative hypothesis or recalled interaction. A citation by itself refreshes once per history window for a continuing hypothesis. Locations need checking again on a new level.
* `reported_difference` recalls the actual earlier claim and the player's challenge. The harness captures the challenged version before the reply can retire it. Other rules with explicit citations in common can point to it through `related_report`. This does not change their status. Direct rule exceptions retain V3's version checks. Disputing the original observation itself does not create a new trial.
* `unsaved_observation` can retrieve one cited addition deferred for capacity, including on a level change or reset. The player sees the draft's original level and source. The harness skips proposals already shown as pending, drops drafts when their wording or full basis has been saved, and excludes replacements that failed validation. Separate queues retain one history window of indirect reports and of drafts. The 16 numbered slots are unchanged.
* `visits` compares earlier controls, preceding inputs, changes and outcomes from a similar view. The policy stores raw frames within the current level. It can compare across resets, which are identified separately. It clears that history at level changes. When the same input leads to a different result, it preserves both examples. When a repeat has just happened, `last_input_again` describes the observed result on the following decision.

The online bar detector looks for long lines near the perimeter that change in order. It can follow another sweep of a saturated line and rebuild its view index when the mask changes. The player still receives the full board and can see whether a match was exact or involved suspected meter cells. A playable line can look like a meter. Timing, recordings, undo history, a different camera view or unobserved state can also change the result. No repeat is vetoed.

State updates happen only after acknowledged transitions. Prompt assembly and retries consume no reminders. The new policy has no access to archived answers, level labels from the audit, offline meter masks, solution paths or scores. Its game history and queues start empty for each game.

## Results on three games

Three fresh runs with Opus 5.5 at high effort reached the local score cap. Follow the links for the results by level.

| Game | Earlier 16-rule actions | V3 actions | V5 actions | V5 levels | V5 local score |
| --- | ---: | ---: | ---: | ---: | ---: |
| [SC25](../../../reports/level_brief_v1/sc25_v5_20261218/README.md) | 263 | 350, capped on level 5 | 244 | 6/6 | 100.00 |
| [CD82](../../../reports/level_brief_v1/cd82_v5_20261219/README.md) | 147 | 104 | 91 | 6/6 | 100.00 |
| [TN36](../../../paper/data/december/tn36.json) | 349 | No trial | 208 | 7/7 | 100.00 |

The [SC25 replay](../../../reports/level_brief_v1/sc25_v5_20261218/replay.html) shows how the player used a distant shot and learned to match a jump to the piece size. In the [CD82 replay](../../../reports/level_brief_v1/cd82_v5_20261219/replay.html), the player reused stamp positions across levels. On TN36, V5 took 40 more actions on level 6 and 160 fewer on level 7 than the earlier 16-rule run. All three games informed development. These trials cannot establish performance on unseen games.

The [offline evaluation](../../../reports/level_brief_v1/evidence_v5_20261218/README.md) measures what information
was available before recorded actions. It covers 10,921 decisions and 30 resets from the previous
25-game run. Its score belongs to that earlier player. The [stall analysis](../../../reports/level_brief_v1/stalls_20261218/README.md),
[rule review](../../../reports/level_brief_v1/rule_gaps_20261218/README.md) and
[V4 comparison](../../../reports/level_brief_v1/stuck_v4_20261218/README.md) explain what prompted these changes.

## Build and test

The builder reads the [standalone source manifest](../evidence_v3/base_files.json) and verifies each baseline file against its SHA-256 hash. It copies the verified sources, carries over the published action limits and uses Git to apply each integration patch in sequence. A shallow clone or source download works with Git installed. The parent repository and its Git history are unnecessary.

From the repository root with the project environment, run these commands.

    PY="$PWD/.venv/bin/python"
    V=research/level_brief_v1/evidence_v5
    "$PY" -B "$V/check.py" -v
    "$PY" -B reports/level_brief_v1/evidence_v5_20261218/regression.py
    TREE=$("$PY" -B "$V/prepare.py")
    (cd "$TREE" && "$PY" -B -m research.level_brief_v1.alternative_runs play --help)

[prepare.py](prepare.py) applies the small integration patch to a fresh isolated V4 build, installs the checks beside the policy and writes source hashes to `build.json`. The printed path is under `.cache/alternatives`. The commands above make no model calls. The live runner retains its explicit `--send` gate. The default build excludes the local agent histories. Use `--with-history` for restored prefixes. Use a separate V4 tree when comparing V5 with V4, since the runner's control flag selects the original base player.

## Local runs

To play a fresh game, install the [game files and Claude CLI](../../../README.md#running-it) and use the same shell.
The following command spends subscription quota. Substitute any public game ID for `sc25`.

```sh
(cd "$TREE" && "$PY" -B -m research.level_brief_v1.alternative_runs play sc25 --send)
```

The runner writes to `$TREE/.cache/claude_arc_runs/`. The first event records
`evidence-v5` and the implementation hashes. Running the original command from the repository root still selects the previous player.

The [SC25 comparison](../../../reports/level_brief_v1/sc25_v5_20261218/README.md) includes three local runs. Its replay page works offline. To inspect the runs via localhost, run `python reports/level_brief_v1/sc25_v5_20261218/serve.py` from the repository root and visit [the viewer](http://localhost:8949/).
