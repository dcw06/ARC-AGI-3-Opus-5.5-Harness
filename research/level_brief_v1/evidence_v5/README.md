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

To play a fresh game using your Claude Code subscription, follow the [V5 instructions](../../../README.md#run-v5). Use the build directory printed by the command above. The first event in the run records `evidence-v5` and the implementation hashes.

The [SC25 comparison](../../../reports/level_brief_v1/sc25_v5_20261218/README.md) includes three local runs. Its replay page works offline. To inspect the runs via localhost, run `python reports/level_brief_v1/sc25_v5_20261218/serve.py` from the repository root and visit [the viewer](http://localhost:8949/).
