# How the agent interpreted the rules

[Open the searchable review](review.html) · [All 68 reviewed cases](cases.tsv) · [All 183 levels](levels.csv) · [Board explorer](../stalls_20261218/explorer.html)

The most consequential pattern in this run was **losing the conditions under which a rule worked**. The agent often knew how to grab, pair, jump, grow or rotate. Its prediction broke down when ownership, orientation, remaining space, the visible area or the timing changed. Sometimes it had already described the missing condition correctly.

This review covers the December 17–18 public development run of the **16-rule agent**. It uses one continuous WA30 history with the **2,025-action allowance**, ending in a win at 2,017. The 25 games include 181 clears in 183 levels, 10,921 accepted decisions and 30 controller resets. LS20 L7 and BP35 L9 remained uncleared.

The [review](review.html) separates 29 cases about mechanics, 15 about carrying a rule into another situation or retaining a correction, 12 about reading the current state, seven unresolved explanations, three planning cases and two games with little evidence of recurring mistakes. Each row groups related events, sometimes across levels. These are **review judgments**, including productive probes. They are unsuitable as a count of unique wrong rules.

## Where the biggest delays came from

Move numbers restart at 1 on each level, including resets. A reply at move 94 usually describes the result of move 93 and proposes the next input. In raw notes, t560 means game action 560 and o560 means the observation after it. Letters such as f, c and e are hexadecimal board colors whose roles vary by game.

| Level and evidence | What the agent missed | What the run established |
|---|---|---|
| [WA30 L8](review.html#WA30/cases) · 1,356 moves | The agent conflated highlighting, ownership and transfer of a block. It expected opponents to stop, mirror a move or leave a delivery alone. | It had described removing an opponent on [L6 m17](review.html#WA30/proposals/6). At [L8 m1](review.html#WA30/claims/8/m1) it treated the same color as new. Removal worked at m141. Two attempts still expired after both opponents disappeared. On the winning attempt it removed the last one at m1346 and gave the helper time to release the final block at m1356. |
| [CN04 L6](review.html#CN04/cases) · 520 | It treated a 0, a plain body cell, a hidden tab and a displayed pairing as interchangeable clues. It also priced selection clicks as free. | The board contradicted each shortcut. A click shortened the bar on 38 of 230 nonterminal clicks. At [m518](../stalls_20261218/explorer.html#CN04-6/518) both sampled sites showed 3 without a clear. Rotating twice worked. The exact global acceptance rule remains open. |
| [LF52 L9](review.html#LF52/cases) · 408 | A single visible e became a global count. The agent repeatedly sought connections through a notch and treated scrolling as new exploration. | At [m31](../stalls_20261218/explorer.html#LF52-9/31) the view exposed more of the map. The agent saved a scrolling rule after m32. At [m301](review.html#LF52/claims/9/m301) it corrected an empty-board claim. Replay still cleared after skipping m244–342. |
| [LS20 L7](review.html#LS20/cases) · 333, capped | The agent could rotate the key, but struggled to keep track of the hidden goal and moving modifier between lives. | At [m93](../stalls_20261218/explorer.html#LS20-7/93) it made the correct key. At [m94](review.html#LS20/claims/7/m94) it recognized the match and looked north. The life expired at m104. At [m196](../stalls_20261218/explorer.html#LS20-7/196) it was beside the goal with the key one turn short. The right pattern and the right location occurred on different lives. |
| [BP35 L7](review.html#BP35/cases/7) · 267 | It guessed where a shaft ended, treated filling the counter as a restart and tested whether undo just toggled positions. | The shaft ended beside a spike. The bar changed color and continued. Repeated undo restored successive earlier boards while the counter advanced. Its proposed undo edit cited an incorrect old cell. |
| [TN36 L7](review.html#TN36/cases) · 220 | It inferred the portal exit, entry direction, wall behavior and step consumption from programs that all returned to the same board. It also misread the encoded inputs. | Twenty-five executions left no lasting change outside the meter. A different checkpoint route worked. The run never isolated the precise portal rule. |
| [KA59 L6](review.html#KA59/cases) · 203 | The agent mixed up push distance and timed launch. It treated entry into one frame as enough while the plus was displaced. | At [m97](review.html#KA59/claims/6/m97) it read the three-cell offset correctly. It then spent m99–123 trying to restart, based on its cost estimate. The evidence does not establish that recovery was impossible. |
| [BP35 L8](review.html#BP35/cases/8) · 187 | It repeatedly reconsidered whether clicking a block toggled occupied neighbors. | An occupied neighbor stayed filled at [m93](../stalls_20261218/explorer.html#BP35-8/93). Between m21 and m94 five proposed edits to slot 6 failed the comparison requirement. The last two deaths were deliberate restarts. L9 had only 17 moves left. |
| [SC25 L6](review.html#SC25/cases) · 112 | It treated an f-marked spot as sufficient for growth, expected a different teleport destination and overestimated the reach of a small head. | The same four pad inputs failed at one location and grew the head at another. A later shot from close range with the larger head worked. Several conditions changed together. |

## What was lost between decisions

The [rule-edit ledger](proposals.csv) tracks 855 proposals and checks each against the **next playable prompt** when available. There were 595 visible in numbered slots, 195 deferred because the store was full, 49 missing a required comparison, six missing the required original and later citations, and eight with a cell comparison that disagreed with the saved boards. Two final-action proposals had no subsequent prompt. Deferred text could still appear briefly in pending proposals, hypotheses, object notes or other lessons.

Every one of the **3,584 decision prompts on the nine levels above already contained 16 rules**. Only 19 of the 59 edits proposed on those levels appeared in the next numbered rule list. Of the remaining 40, 31 hit capacity and nine failed evidence checks. Across the other 174 levels, 5,408 of 7,337 prompts also had all slots filled. Longer and later levels naturally encounter fuller stores. These associations cannot quantify the benefit of extra slots.

* [WA30](review.html#WA30/proposals) opened L8 with 16 rules from L1–3. It had already proposed descriptions of theft and removal on L6 and L7. Another addition at L8 m897 failed. Replacing slot 9 at m901 made removal visible at m902.
* [CN04](review.html#CN04/proposals/6) saved an L5 summary on L6 m1. All seven later additions about tabs were deferred. Slot 2 already described hidden pairing, while slots 1 and 8 still called clicks free. Even a loss lesson at m202 that recognized click cost did not remove the conflicting wording.
* [LS20](review.html#LS20/proposals/7) proposed five edits on L7. Both moving-rotation observations were deferred. All three successful updates revised the refill-ring rule.
* [BP35](review.html#BP35/proposals/8) offers an example of a good observation paired with a bad citation. At m94 the proposed comparison claimed that at (44,44) the old transition t497 had color 15 throughout. The stored pair was 10 to 10. The recent pair at t589 was correctly read as 15 to 15.
* [TU93](review.html#TU93/final) ended with two incompatible accounts of the same follower. Slot 10 described a fixed two-action trail. Slot 12 described graph pursuit. The agent had already identified a [branch where they diverged](review.html#TU93/claims/8/m23).

## Tests that distinguish explanations

The agent opened [11 formal two-case tests](tests.csv). Seven of the 22 individual cases had the declared starting cells and input sequence confirmed by the recorded harness. None of the tests had both cases confirmed. Ten stopped early and one remained open when LS20 L5 cleared. Some stops were sensible. WA30 m896 demonstrated removal immediately, and DC22 found a path to the goal. Informal comparisons also occurred outside this feature.

The risky pattern is **rejecting a mechanism after a test that changed several conditions**. TN36 L7 stopped its first comparison after noticing a misread column. Its second proposed test had an input mismatch, yet the stop note drew a conclusion about the portal. At [m18](../stalls_20261218/explorer.html#TN36-7/18) the recorded eight frames showed the piece moving before the board reverted. The next prompt's no-effect summary reported 125 differing cells and a bounding box, with no listed trajectory. The player's evidence was less specific than the raw animation available to this audit.

I made separate offline comparisons from verified prefixes of the same run. They used only game actions and returned frames. Each alternative started from a fresh replay. These are hindsight checks, and their results do not establish what the agent could have discovered at that point.

| Local comparison | Result |
|---|---|
| [LF52 L9 after m243](../stalls_20261218/explorer.html#LF52-9/243) | Applying m343–408 immediately cleared in **309 instead of 408** moves. Two shorter omissions also cleared. Their intervals overlap. |
| [TN36 L7 after m12](../stalls_20261218/explorer.html#TN36-7/12) | Seven panel clicks set up the later successful program. Replaying m203–220 cleared in **37 instead of 220** moves. A second replay from m155 re-created the later setup outside the meter and also cleared. |
| [SC25 L6 after m80 and m89](../stalls_20261218/explorer.html#SC25-6/80) | The identical sequence changed zero final cells outside the meter in the first setup and 22 in the second. Skipping the first four clicks still cleared in 108 moves. |
| [CN04 L6 after m518](../stalls_20261218/explorer.html#CN04-6/518) | Two clicks at (15,42), up then down, and a single rotation each failed. Two rotations cleared. This supports rechecking configuration even with two visible 3s. |
| [LS20 L7 after m92](../stalls_20261218/explorer.html#LS20-7/92) | Only up among the four directions changed the sampled key, producing 858/885/588, identical to the target later visible at m196. At m196 the key was 858/588/885. Whether enough time remained to reach the hidden target after m93 is unresolved. |
| [WA30 L8 after m1345](../stalls_20261218/explorer.html#WA30-8/1345) | Action 5 removed all remaining f pixels. Every direction left an f-colored piece. Earlier, after m26, action 5 left the highlighted cargo's border at 3. The target of the interaction mattered. |

## Other games and shorter corrections

The same review covered efficient clears. For example, [WA30 L9](review.html#WA30/claims/9/m10) had no explicit contradicted hypothesis. The player initially assumed f could never escape the maze and later acknowledged the escape after the reset. The hypothesis labels alone miss this case.

| Games | What to inspect |
|---|---|
| [SK48](review.html#SK48/cases) · [DC22](review.html#DC22/cases) | Which blocks retract, hang or get pushed. Which bars carry a rider and which moves are rejected. A click can select an object or change a covered tile without a visible change. |
| [SU15](review.html#SU15/cases) · [TU93](review.html#TU93/cases) · [G50T](review.html#G50T/cases) | Goal protection, direct obstacle clicks, pursuit versus delayed replay, toggled gates, successful steps and simultaneous plate entry. |
| [VC33](review.html#VC33/cases) · [SP80](review.html#SP80/cases) | Arrow footprints at active crossings, coupled region sizes, platform placement and ambiguous stream splits. |
| [TR87](review.html#TR87/cases) · [AR25](review.html#AR25/cases) | Missing rotations, reflections and ambiguous image overlap. A one-cell glyph error changed the inferred correspondence. |
| [CD82](review.html#CD82/cases) · [FT09](review.html#FT09/cases) · [LP85](review.html#LP85/cases) | Pose-dependent stamping, marked neighbors, boundary effects and wrap direction. |
| [M0R0](review.html#M0R0/cases) · [RE86](review.html#RE86/cases) · [S5I5](review.html#S5I5/cases) | Exact merging, coupled controls, which arm deforms, remaining targets and minimum length. |
| [R11L](review.html#R11L/cases) · [SB26](review.html#SB26/cases) | The trace supports short control-discovery steps. Neither game showed clear evidence of recurring rule misinterpretation. |

## What I would change first

1. **Keep a counterexample with each important rule.** Record the actor, target, required state, trigger, expected effect and a near miss. When new evidence conflicts, narrow the old statement in every place that supplies it. Test this on CN04 clicks, BP35 neighbors and the TU93 follower.
2. **Preserve high-value corrections when the rule list is full.** Combine repetitive directional notes and select relevant older observations for the current board. Supply verified earlier and later cell values when asking for a revision. Track whether the agent uses the correction on the next similar situation.
3. **Separate the map from the rules.** Keep stable positions, the current view, consumed resources, moving objects, visited connections and the latest valid key or cargo state. Test on LF52, LS20 and WA30.
4. **Show the first point where a prediction failed.** For a reverted program, show intermediate piece positions, the first unexpected transition and whether the intended inputs ran. Leave alternatives open when both predict the same final board. TN36 and DC22 are useful tests.

## Evidence and limitations

The [player flags](flags.csv) contain all 47 explicit challenges and 313 contradicted mentions spanning 249 distinct game, level and case-folded hypothesis ID combinations. At least one of these signals occurred on 75 levels. ID reuse, rewording, alternative guesses and abandoned plans make these counts screening evidence only. For example, [S5I5 L5 m17](review.html#S5I5/claims/5/m17) marked a route contradicted when a shorter plan was found. The [review](review.html) also searches all 41,289 hypothesis entries, including tentative and locally supported ones. The [other notes](notes.csv) cover 155 no-effect lessons, 30 loss lessons, 319 object notes, 49 test updates and 162 level briefs. [Last rules](last_rules.csv) records the final playable prompt per game.

The accepted text and returned frames reveal observable errors and uncertainty. They cannot expose unspoken beliefs or establish an exhaustive specification of each game. A win can leave an explanation unresolved. The largest delays are from the [prior stall review](../stalls_20261218/README.md). The stall windows, flags, edits and reviewed cases overlap. No action savings are attributed to hypothetical agent changes.

The source is the WA30-win plan for the 16-rule harness from the [original baseline commit](https://github.com/dcw06/ARC-AGI-3/commit/04fad64b77874fb8b4be7400ce74eda937c7a2c0). Extraction verifies the dry replay plan hash, source code binding, executed inputs, before and after observation identifiers, final board hashes and reply alignment. Only the reply accepted for each dispatched action contributes. Rebuild from the repository root with the recorded local logs and game files. The review links to the adjacent stall explorer. A current browser with gzip DecompressionStream support is needed for the full hypotheses view.

    R=reports/level_brief_v1/rule_gaps_20261218
    .venv/bin/python -B "$R/extract.py"
    .venv/bin/python -B "$R/branches.py"
    .venv/bin/python -B "$R/build.py"

[Raw offline comparison results](branches.json) · [Case judgments](cases.tsv) · [Reconstruction](extract.py) · [Replay checks](branches.py) · [Review builder](build.py)
