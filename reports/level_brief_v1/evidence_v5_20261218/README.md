# V5 decision checks on the 94.01% run

[Implementation](../../../research/level_brief_v1/evidence_v5/README.md) · [Selected prompt excerpts](examples.json) · [All 183 levels](levels.csv) · [All 95 review windows](windows.csv) · [Prior diagnosis](../stuck_v4_20261218/README.md)

**V5 supplied additional context in 60 of the 62 reviewed stall windows across all 18 stalled levels.** The two windows without a new reminder were LF52 L7 moves 47–48 and WA30 L7 moves 55–67. The reminders appeared on 832 of 3,199 decisions inside these windows. Of those, 675 included an earlier challenge, a deferred observation or context from a repeat. The rest supplied rule links alone.

These are availability counts. The previous V4 measure covered only the two narrower visual comparisons. The V5 count includes more kinds of information. Neither count measures how often the player acts correctly. The 94.01% score belongs to the original 16-rule run. No new live solve was performed.

## Before the action

| Decision | Evidence available to the player |
| --- | --- |
| [SC25 L6 move 30](../stalls_20261218/explorer.html#SC25-6/30) | Rule 14 comes first, with both cited jump outcomes from L5. A deferred observation from L6 describes where the smaller piece went. The previous V4 comparison concerned a shot. |
| [SC25 L6 move 80](../stalls_20261218/explorer.html#SC25-6/80) | The report now gives the failed prediction at move 30 and what actually happened. It links to rules 13 and 14 through their shared evidence. |
| [SC25 L6 move 84](../stalls_20261218/explorer.html#SC25-6/84) | The player sees the earlier report that the resize input left the small piece unchanged in the same location. A different setup later worked. |
| [WA30 L8 opening](../stalls_20261218/explorer.html#WA30-8/1) | The earlier L7 draft about another actor taking a released block reappears. Its status remains unverified. |
| [LF52 L9 move 305](../stalls_20261218/explorer.html#LF52-9/305) | The prompt includes the earlier rightward move from a similar view and the intervening inputs. The following 30 recorded transitions repeated earlier ones. |
| [BP35 L7 move 190](../stalls_20261218/explorer.html#BP35-7/190) | The choice from move 180 and its preceding inputs are available before the player re-enters the shaft. |
| [G50T L7 move 59](../stalls_20261218/explorer.html#G50T-7/59) | The prompt recalls that the plate had been vacated two steps early on the previous attempt. The player can intentionally replay a route with different timing. |

The separate 350-action SC25 history provides two additional checks. At its [level 4 opening](../sc25_v3_20261218/replay.html#updated/4/1) V5 retrieves the unsaved description of a stationary tip alongside V4's measured gap. Before action 285 it retrieves the failed jump at 274. At 344 the earlier move at 274 is identified as belonging to a previous attempt. The 104-action CD82 history also replayed successfully.

## What persisted

[Retention checks](retention.csv) follow the prior review's 28 explicit challenge submissions and 50 deferred edits on stalled levels. The counts below use exact wording in the reviewed fields at a fixed number of subsequent playable decisions. An explanation can reappear later. Other notes can paraphrase it.

| Evidence | V4 | V5 |
| --- | ---: | ---: |
| Challenge explanation on the next decision | 26 / 28 | 28 / 28 |
| Challenge explanation on the fifth later decision | 4 / 28 | 8 / 28 |
| Challenge explanation on the tenth later decision | 2 / 28 | 4 / 28 |
| Deferred wording on the fifth later decision | 0 / 49 | 5 / 49 |
| Deferred wording on the tenth later decision | 0 / 47 | 0 / 47 |

Across later decisions, the new retrieval mechanism surfaced 22 of the 28 challenges and 26 of the 40 additions blocked for capacity at least once. Earlier direct exceptions and active reviews remain available separately. The ten failed evidence checks did not enter the new draft queue. A draft stays outside the numbered rules. A shared citation can connect distinct claims, so the report names which claim was challenged. An unchanged citation on a continuing hypothesis refreshes once per history window. The longest consecutive display of an identical added challenge was three decisions in the final replay.

## Repeated views and uncertainty

Of the [23 previously identified pairs](divergences.csv) on stalled levels where a similar start and identical input led to different outcomes, V5 showed the specific earlier choice **before 21** of the later actions. It missed CN04 L6 move 267 and G50T L7 move 18 in advance. On the next decision it identified the different result for all 23 pairs, including the three with pixel-identical starting boards. The prior-choice count means the earlier event was listed. The player could not yet know the new outcome.

V5 also showed prompts on 142 of 461 reviewed decisions on the remaining 27 flagged levels, including probes and intentional repetitions. This is one reason to keep the checks advisory. The archive helped motivate these mechanisms. A fresh comparison on independent games with identical model settings, budgets and accounting is still needed to measure value and distraction.

## Verification

* [12 new tests](synthetic.log) cover retries, report versions, reused slots, drafts, citation spacing, gestures, resets, preserved outcomes, different click locations, both directions of meter motion, palette changes and invalidation when a line ceases to look like a bar.
* [All 81 prior tests](regression.log) passed on V5.
* [Offline replay](results.json) matched 10,921 accepted decisions and 30 controller resets across 25 games. It used the extended WA30 allowance of 2,025 and its win at action 2,017. All accepted actions and numbered rule text, levels, write positions and citations were preserved. V4 visual comparison counts also matched.
* User-message text grew from 409,336,728 to 412,195,661 characters, **0.70%** over V4. The separate recent SC25 and CD82 histories grew by 1.66% and 0.97%. These figures exclude rejected attempts, schema overhead and changes in future replies.

The [summary](summary.json) distinguishes context triggered by a match from the general request to check a rule's conditions. Level and window fields can overlap. The harness only uses earlier observations. The [post-hoc evaluator](evaluate.py) alone uses the prior review's window definitions, target examples and comparison pairs.

## Standalone verification

The standalone build reproduced the archived decision counts, reminder counts and comparisons. Its three reporting helpers (`whole_games_official.py`, `whole_results.py` and `whole_verify.py`) come from this repository. They differ from the original evaluation workspace. All 18 source files bound to the player and runner matched. Replaying the 244-action SC25 win with saved responses also reproduced all 245 model requests and every action and observation.

Run [the offline checks](../../../research/level_brief_v1/evidence_v5/README.md#build-and-test) to test the player without the original histories. The [action file](../data/recorded_actions_16rules_20261218.json) contains the inputs and observation hashes from the 94.01% baseline. Private event logs are required to rebuild the prompt analysis.

## Reproduction

From the project root with the local histories, project environment and previous review present, run the following commands. The replay writes intermediate traces to `.cache/evidence_v5_20261218`.

    V=research/level_brief_v1/evidence_v5
    R=reports/level_brief_v1/evidence_v5_20261218
    .venv/bin/python -B "$V/check.py" -v > "$R/synthetic.log" 2>&1
    .venv/bin/python -B "$R/regression.py" > "$R/regression.log" 2>&1
    .venv/bin/python -B "$R/run.py" > "$R/replay.log" 2>&1
    .venv/bin/python -B "$R/evaluate.py"
