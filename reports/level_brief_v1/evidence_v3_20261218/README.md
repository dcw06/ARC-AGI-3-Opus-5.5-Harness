# Evidence handling for the 16-rule agent

The five changes are available as a separate, opt-in build. The recorded 16-rule agent and the root experiment retain their original behavior. This is an offline engineering check. Fresh solve rates and performance on unseen games remain unknown.

[Implementation](../../../research/level_brief_v1/evidence_v3/evidence.py) · [Integration patch](../../../research/level_brief_v1/evidence_v3/variant.patch) · [Synthetic checks](synthetic.log) · [Existing tests](regression.log) · [Full replay](results.json) · [Cell comparisons](cell_probe.json)

## What changed

| Change | Behavior | Scope |
|---|---|---|
| Retrieve comparison values | For a protected rule revision the player supplies the original and later transition IDs and a coordinate. The harness reads both before/after pairs from the recorded frames and exposes them as measured_cell. | It still checks that both citations are available, in order, distinct and relevant to the earlier rule's evidence, and that the chosen cell differs across transitions. The player remains responsible for choosing a meaningful cell. Old replies that explicitly give wrong values still fail the check. |
| Preserve counterexamples | A direct rule challenge or a verified trial explicitly testing a rule can attach a player-reported exception to that version. The prompt shows the two most recent reports and an older count. | Reports survive resets and expiry of the general review queue. Prior versions are identified. A slot repurposed for an unrelated claim with disjoint evidence starts clean. An original citation alone cannot serve as its own counterexample. |
| Separate execution from prediction | A planned test can identify a rule with tests_rule. A case result can carry a verdict of supports, contradicts or inconclusive. The harness verifies the starting cells and input sequence independently. | Pending, mismatched and unplanned trials cannot certify a verdict. A direct challenge of that same rule version citing the same unverified trial is withheld, including after the test closes. Unlinked hypotheses remain the player's interpretations. |
| Show animation changes | On multi-frame turns, frame_changes reports chronological counts, bounding boxes and before/after color groups relative to the immediately preceding frame. It can show a transient even if the original board is restored. | The display samples at most eight changed frames including the first and last, and up to three color groups per frame. Ties at the cutoff are omitted together. Sampling and omitted counts are explicit. A level transition excludes the next level's board. A reset does not erase the preceding loss animation. |
| Separate rule content | The rule field describes the observed effect. Optional conditions and explanation fields separate setup from the player's tentative account of the cause. | The combined fields retain the original 300-character limit per rule. The agent can still write ordinary prose, so semantic accuracy remains unverified. |

## Checks against overfitting

The added policy logic reads only prior actions, observations and the current player's notes and test plans. It has no game identifiers, level-specific triggers, preferred colors, target positions, routes, solver calls or reference-score inputs. It does not choose actions, block repeated moves or impose a new experiment quota. Only the runner reads the per-game action allowances.

The synthetic checks ran before the full historical replay. They include 32 independently generated board configurations, each tested in eight orientations with a randomized palette. For every transformation the tests check the actual changed cells, bounds, colors and comparison lookup against the generated boards. Other tests include false citations, no visible change, input mismatch, setup mismatch, incomplete results, reused slots, resets, discarded drafts and explicit challenges. The sample and text limits bound prompt size. They were not selected by optimizing game scores.

| Check | Result |
|---|---|
| [New synthetic tests](../../../research/level_brief_v1/evidence_v3/check.py) | 16 passed, including the 256 transformed cases |
| [Existing regression suite](regression.py) | 55 passed, including restored prefixes and scripted actions |
| [Recorded replies](replay.py) | All 10,921 accepted decisions and 30 controller resets replayed across 25 games. All executed actions and the numbered rule text, levels, write positions and citations in the playable prompts matched. |
| [Cell lookup in isolation](cell_probe.py) | Of the 22 submitted comparisons, eight already passed. All eight that previously misreported colors passed when the harness read them directly. All six invalid citation combinations stayed blocked. |

The lookup check holds the player's chosen cell, citations and surrounding history fixed. It removes only the supplied color pairs. It does not save any edits. The result shows a narrow reduction in transcription errors. It cannot establish the correctness of an explanation. The 49 missing comparisons and 195 additions attempted at capacity were outside this check. The 16-slot limit remains in place.

## Cost and limits

The fixed-history replay used the December 18 plan, including the extended WA30 allowance of 2,025 and its win at 2,017. The combined action allowance remained 17,675. The variant exposed timelines on 3,558 prompts, including 793 sampled timelines. A measured comparison was visible on 2,767 prompts and a reported exception on 1,274. These are repeated appearances, not unique discoveries.

Across the recorded decision prompts, the user-message text grew by about **1.53%**. Median growth was 160 characters, the 95th percentile was 1,885 and the maximum was 2,417. This is a character comparison against the recorded accepted requests. It excludes schema overhead, discarded model attempts and future differences in player behavior.

The public games informed development. The replay tests compatibility under previously accepted replies and cannot measure which actions a fresh player would choose. The new optional fields are exercised by synthetic replies. A separate evaluation should freeze the build first, compare it with the original 16-rule player under identical budgets and model settings, and report outcomes for all available unseen games together. Track levels cleared, steps, prompt cost, mistaken reversals and regressions on fast clears. Keep those games out of subsequent design if they are to remain an independent evaluation set.

## Reproduction

From the project root with the project environment and the standalone baseline available, the following commands work offline. The last three also require the corresponding local histories and prior review files.

    V=research/level_brief_v1/evidence_v3
    E=reports/level_brief_v1/evidence_v3_20261218
    .venv/bin/python -B "$V/check.py" -v
    .venv/bin/python -B "$E/regression.py"
    .venv/bin/python -B "$E/replay.py"
    .venv/bin/python -B "$E/cell_probe.py"

[prepare.py](../../../research/level_brief_v1/evidence_v3/prepare.py) creates a fresh tree under .cache/alternatives, applies the patch and records source hashes in build.json. The default build links local game assets and excludes the recorded agent histories. The regression script explicitly requests history links to check older prefixes. To inspect the isolated runner without starting a game, use the commands below.

    PY="$PWD/.venv/bin/python"
    TREE=$("$PY" -B research/level_brief_v1/evidence_v3/prepare.py)
    (cd "$TREE" && "$PY" -B -m research.level_brief_v1.alternative_runs play --help)

The runner keeps its existing explicit send gate for paid model calls. Its control option selects the original base policy, so use the separate preserved 16-rule build for a matched comparison with this variant.
