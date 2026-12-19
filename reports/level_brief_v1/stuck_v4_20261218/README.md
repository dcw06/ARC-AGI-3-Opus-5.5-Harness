# Rule use across the 94.01% run

[Open the level review](review.html) · [All 183 levels](levels.csv) · [All 95 review windows](windows.csv) · [Prior stall analysis](../stalls_20261218/README.md)

**V4 added comparisons during 3 of 62 stall windows, all on SC25 L6.** They described shots. The size and destination comparison never appeared during a stall window. Rule 14 already described the size relationship when the agent predicted a different jump. This makes checking whether the current plan fits the evidence a useful next experiment.

I replayed the original December 17–18 run with the extended 2,025-action WA30 allowance and its win at 2,017. This is the 181/183 clear run. The subsequent live SC25 and CD82 experiments are separate. I kept the policy frozen and reused the original replies. The check measures what the player could see. It cannot tell us whether a fresh player would choose different actions or earn a higher score.

## What reached the player

The original [review list](../stalls_20261218/review.tsv) defines the sample. The 18 stalled levels used 4,492 actions including 23 controller resets. Their selected windows contained 3,199 playable decisions. BP35 L9 was cut short after 17 moves. Nine recovered setbacks and 17 weaker flags provide additional checks. The other 138 levels were also replayed.

| Levels | Decisions on entire levels | Full rule list | Proposals saved at next decision | New V4 comparison in review windows |
|---|---:|---:|---:|---:|
| 9 major delays | 3,584 | 3,584 | 19 / 59 | 41 / 2,906 |
| 9 shorter stalls | 885 | 758 | 33 / 43 | 0 / 293 |
| BP35 L9 | 16 | 16 | No proposals | 0 / 16 |
| 26 setbacks and weaker flags | 1,719 | 1,330 | 91 / 130 | 0 / 445 |

The [new comparisons](comparisons.csv) on SC25 L3 started at move 36, after the stall at 10–27. The shot comparison appeared during L4 and L5, both fast clears in this run. The size comparison appeared only at L5 moves 31–35. V4 clears destination examples at a level change because coordinates lose their meaning. On L6 the agent retained rule 14, then aimed for a different destination on move 30. When it tried again at 80, the review index still pointed to the earlier result. The detailed review explaining that failure was absent. The growth inputs also failed at 34, 53 and 84 before working at 93 in a wider area.

The earlier V3 features still supplied frame changes on 1,463 of the 4,469 decisions on stalled levels, player-reported rule exceptions on 713 and measured comparison cells on 1,312. These include repeated displays of old facts. For example, the exception visible on G50T L7 concerned an earlier level. Presence alone cannot establish relevance.

## Where corrections went

The [retention ledger](retention.csv) follows each proposal and explicit challenge into later playable prompts within the same game. The following numbers use all decisions on the 18 stalled levels.

* **50 of 102 proposed edits were deferred.** Forty hit the 16-slot limit. Seven lacked a required citation or comparison. Three supplied incorrect earlier cell values. The earlier [cell lookup check](../evidence_v3_20261218/cell_probe.json) shows that using the short comparison form would pass validation for BP35 L7 move 165, BP35 L8 move 94 and SC25 L6 move 29. The historical replies still supplied their own values.
* **Pending text expired quickly.** All 50 appeared as pending on the next prompt. At the fourth later decision, 48 remained. At the fifth, none of the 49 with enough subsequent decisions still had the exact wording in either pending proposals or numbered rules.
* **References outlasted explanations.** Of 28 challenge submissions, 24 targeted hypotheses, two targeted object notes and two targeted the same numbered rule. At the next decision, 26 submissions had their exact explanation in a review or attached exception. At the tenth later decision, 14 still had their cited move listed as a comparison in the review index. Just two had their exact explanation visible there in the review text or as an exception. Both referred to LF52 L7 move 106.

These are snapshots of particular prompt fields. Other notes may paraphrase the lesson, and review text can reappear. A cited move can also support several claims. Neither a missing sentence nor a full list proves the agent forgot a rule.

## Where to look first

| Major delay | Evidence to inspect |
|---|---|
| [WA30 L8](review.html#WA30-8) | A highlight failed to predict ownership. The removal observation took until move 902 to reach a slot. Two attempts still ran out after removal. |
| [CN04 L6](review.html#CN04-6) | Seven tab updates were deferred. The free-click wording survived 38 visible meter reductions. Local matches failed to predict completion. |
| [LF52 L9](review.html#LF52-9) | Rule 4 described scrolling. The player kept looking for fresh connections while repeating known transitions. |
| [BP35 L7](review.html#BP35-7) | The same shaft transition recurred at 180, 190 and 200. An undo can lead to a different result from the same apparent starting point. |
| [TN36 L7](review.html#TN36-7) | The timeline reveals motion before a program reverts. Reversion still leaves several portal explanations open. |
| [LS20 L7](review.html#LS20-7) | The matching key and goal were reached on different lives. Two moving-rotation observations were deferred. |
| [KA59 L6](review.html#KA59-6) | The offset was already recorded when the agent chose to spend moves 99–123 seeking a reset. |
| [SC25 L6](review.html#SC25-6) | The visible rule described size. The plan dropped the condition, and the comparison described a different mechanic. |
| [BP35 L8](review.html#BP35-8) | Four revisions lacked a comparison. A fifth supplied an incorrect cell. Occupied neighbors were still marked untested. |

The shorter cases are [SU15 L5](review.html#SU15-5), [LF52 L7](review.html#LF52-7), [SK48 L4](review.html#SK48-4), [G50T L7](review.html#G50T-7), [WA30 L7](review.html#WA30-7), [SC25 L1](review.html#SC25-1), [SC25 L3](review.html#SC25-3), [DC22 L1](review.html#DC22-1) and [DC22 L5](review.html#DC22-5). [BP35 L9](review.html#BP35-9) is listed separately. Each entry pairs selected pre-decision rules with the recorded aim, links to the original board windows and lists deferred edits and challenges.

## Testing a repeat in a fresh local game

I checked whether a repeated view was safe to treat as the same situation. For each flagged level that cleared, I considered the final attempt and selected the longest recorded return to the nearest previous appearance of that board, with at least two actions between appearances. Ties use the earliest start. This covers the whole successful attempt, so a selected interval can fall outside the original stall windows. The existing stall screen excludes known meter strips.

For each eligible level I first replayed the entire original game prefix through the clear, verifying every final board hash, state and level. In a fresh game I verified the prefix to the earlier board, skipped the selected interval, and applied the remaining recorded actions. [Paired results](returns.csv) cover 27 levels. Twenty-four shortened sequences cleared.

* **11 of 12 eligible stalled levels cleared** with 232 actions omitted across separate trials. LF52 L9 went from 408 to 309. G50T L7 went from 83 to 43 by skipping the original recording cycle. The initial attempt could have supplied essential knowledge. These numbers are hindsight checks, with no estimate of attainable savings.
* **LF52 L7 failed** after omitting 106–137. The first difference outside the meter appeared at the input from 140. Two additional controls, G50T L5 and LS20 L3, also failed.
* The [transition check](divergences.csv) found 23 instances on five stalled levels where a move from the same visible board with the same input produced a different final board outside the meter. Three starts matched even with every counter pixel included, at CN04 L6 moves 265/267, LF52 L9 moves 326/359 and LS20 L7 moves 19/294. The check compares the most recent earlier matching nonterminal move within the level, including across attempts. It identifies ambiguity without inferring the underlying cause.

## Low-risk follow-up

1. When the player cites a rule or proposes repeating a failed test, show the earlier observation and the reason it was challenged. Ask which setup still applies and what changed. Keep reports separate from verified facts.
2. Keep relative conditions across levels while requiring a fresh check of locations. Include the actor, target and relevant starting state in the comparison. A correction can concern the plan even when the rule text is already accurate.
3. Use a repeated transition to prompt a check of recording state, undo history, visibility and timing. Permit intentional repeats. Measure irrelevant reminders on the shorter probes and independent games before making any change the default.

## Reproduction and scope

The scripts read the archived plan and local assets. [trace.py](trace.py) checks the build hashes against the frozen [V4 replay](../evidence_v4_20261218/results.json) and uses its action, observation and rule verification. [audit.py](audit.py) joins prompts to the previous stall and rule reviews. [returns.py](returns.py) runs the local omission checks. [page.py](page.py) uses the [level findings](findings.tsv) and the archived agent's own submitted text. From the repository root with the local histories, stall scan cache and project environment available, run the following commands.

    N=reports/level_brief_v1/stuck_v4_20261218
    .venv/bin/python -B "$N/trace.py"
    .venv/bin/python -B "$N/audit.py"
    .venv/bin/python -B "$N/returns.py"
    .venv/bin/python -B "$N/page.py"

If needed, rebuild the stall cache using the [previous scan](../stalls_20261218/scan.py). The review windows, retention checks and branch tests measure different things. No game-specific filters from the analysis enter the policy. No agent code, run limits or recorded game histories were changed.
