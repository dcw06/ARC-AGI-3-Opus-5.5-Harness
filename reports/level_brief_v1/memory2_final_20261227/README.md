# V3 Memory.2 · Final 25-game review

27 December 2026 · Claude Opus 5.5 · High effort · [ARC scorecard](https://arcprize.org/scorecards/69c5e2f3-903f-45d3-bcc9-250a9c99bb9a)

**ARC finalized the 25-game scorecard at 95.6616%.** All 10,136 returned observations matched exactly. The 25 game scores, per-level action counts and per-level scores agree with the frozen local replay. Memory.2 won 23 games, cleared 181 of 183 levels and scored 100% in 19 games. Six games explain the entire 4.34-point gap. SU15 and BP35 account for 63% of it. Both reached level 9 but left it unfinished.

The original V3 score was 94.01%. The original Memory.2 allowances yield 94.51%, a gain of 0.51 percentage points using unrounded scores. Extending SU15 from 400 to 450 accounts for another 1.15 points. The full 1.65-point gain includes this allowance change. These comparisons use single runs and different timeout histories.

[Build Memory.2](../../../research/level_brief_v1/memory2/) · [ARC results](scorecard.json) · [Recorded actions and observation hashes](actions.json) · [Token comparison with the 46.20% baseline](baseline_token_comparison.csv)

## What was counted

| Scope | SU15 | BP35 | Actions | Levels | Score |
|---|---:|---:|---:|---:|---:|
| Original action caps | 400 | 700 | 10,113 | 179/183 | 94.51% |
| ARC snapshot | 450 | 673 | 10,136 | 181/183 | 95.66% |
| All recorded local play | 506 | 700 | 10,219 | 181/183 | 95.66% |

SU15 cleared levels 7 and 8 at actions 408 and 440. The user stopped its extra run at 506. BP35 cleared levels 7 and 8 at 383 and 459 and hit the 700-action cap on level 9. Neither game earned another level after the snapshot. All counts below use the snapshot unless labeled otherwise. The original results are preserved.

## Reported Claude token usage

| Scope | Input | Output | Of which thinking | Total | Replies | Requests with unknown usage |
|---|---:|---:|---:|---:|---:|---:|
| Original action caps | 208,455,436 | 26,578,406 | 19,403,655 | 235,033,842 | 10,088 | 45 |
| ARC snapshot | 208,948,886 | 26,651,747 | 19,456,047 | 235,600,633 | 10,112 | 45 |
| All recorded local play | 210,849,074 | 26,970,671 | 19,710,715 | 237,819,745 | 10,194 | 46 |

The [46.20% baseline](https://arcprize.org/scorecards/0f882c2e-0451-41bd-86c5-211a54785c56) used 256,501,320 reported tokens. Memory.2 used 20,900,687 fewer tokens (8.15%) for its ARC snapshot. Average tokens per reply rose from 15,609 to 23,299, while the reply count fell from 16,433 to 10,112.

Each reply was counted in its original run segment only. All 10,194 session IDs were distinct. Input includes reported cache reads and writes, both zero. Thinking is included in output and represented 73.0% of output in the snapshot. Token totals are lower bounds. Unanswered calls reported no usage, including 41 timeouts, four requests in interrupted logs and the final SU15 interruption outside the snapshot. The reported totals include 12 responses that failed validation. The replay itself made no model calls. Separate probes and other harnesses are excluded.

WA30 L9 alone consumed 22,767,931 tokens, about 9.7% of the snapshot total. LF52 L7 used 10,430,615 and KA59 L7 used 7,115,192. BP35 had the highest average reported tokens per reply, about 28,901.

## Score losses and likely causes

| Game | Score | Gap to overall 100% in points | What happened |
|---|---:|---:|---|
| SU15 | 60.93% | 1.563 | L5 took 249 actions against 36. Six attempts and frequent undos exhausted most of the allowance. L6 and L7 also ran over. Only ten L9 actions were included. |
| BP35 | 70.64% | 1.174 | Gravity changes exposed off-screen hazards and dead ends. L5 and L7 exceeded the human count. L9 remained unfinished after 214 actions in the snapshot. |
| G50T | 82.25% | 0.710 | L5–7 used 100, 66 and 104 actions against 96, 54 and 67. The agent waited for gates and rebuilt recordings to synchronize events. |
| WA30 | 89.68% | 0.413 | L4 took 149 against 98. In L9 the agent repeatedly changed how it divided deliveries between itself and the helpers. Twelve failed attempts and resets consumed 852 actions. The winning attempt took 70. |
| SP80 | 92.11% | 0.316 | L5 took 221 against 96. Two failed layouts and resets consumed 161 actions. The winning layout took 60. |
| LF52 | 95.93% | 0.163 | L7 and L9 took 370 and 223 against 244 and 164. The agent repeatedly repositioned carriers and pegs before coordinating the last captures. It solved L10 in 48 moves. |

These contributions measure the gap to perfect game scores. They cannot establish the effect of changing one feature. Nineteen cleared levels exceeded the reference. In KA59, LS20, SC25, TN36 and TR87 faster clears on other levels offset the excess. A perfect game score can conceal operational problems, as SK48 demonstrates.

### Final positions outside the snapshot

* **BP35 L9** ended after 241 actions on the level. The last long attempt lasted 128 actions. At action 699 the model recognized that only one step remained and its route could no longer reach the goal. The final action was a controller reset. Earlier failures included both deliberate restarts and unexpected deaths. Carry forward the last verified safe position and check the budget before a long commitment.
* **SU15 L9** received 66 actions in the local continuation, including 29 undos. The agent was still trying to preserve two pieces while avoiding demotions and interpreting the third target. This is evidence of an unresolved coordination problem. It was stopped manually, so we do not know when it would have cleared. The main earlier cost was L5, which used 249 actions and included 61 undos.

## Development priorities

1. **Preserve useful progress across attempts.** The 36 controller resets and the actions preceding them account for 1,911 actions, 18.9% of the snapshot. WA30 L9, SU15 L5, SP80 L5 and BP35 L7 account for 1,324. Record the best verified partial solution, the condition that broke it and the next alternative to try. Treat the 1,911 as exposure to failure. Some exploration was useful and some in-game life losses never trigger a controller reset.
2. **Estimate the cost and timing of a route.** Track level actions, remaining game allowance and visible resource counters separately. Ask which prerequisites must occur together and whether an earlier choice would avoid waiting. Check action costs before committing and allow deliberate waiting. Target G50T L6–7, LF52 L7/L9 and SU15 L5. Preserve safety conditions when scrolling hides hazards in BP35. Avoid hardcoded baseline values, coordinates or game identifiers.
3. **Fix optional evidence validation independently.** Eleven basis errors placed an observation ID in a transition-only field. Eight occurred in level briefs, two in game-over lessons and one in a rule note. Three stopped BP35 after actions 233, 334 and 571. Eight retried. One invalid challenge also retried. Validate each optional annotation separately and discard unsupported entries while preserving a legal action. Keep action legality and dispatch checks strict.
4. **Recover from timeouts without repeating an expensive failure.** There were 41 deadline failures at 26 positions across eight games. SK48 had 15, LF52 nine, SP80 eight, BP35 four, KA59 two, and G50T, LS20 and SU15 one each. Five failures stopped workers. Two stops followed SK48 action 458. Use bounded timeout escalation at the same verified state and request a smaller next step after repeated failure. These interruptions cost time and unreported usage. They consumed no board actions directly.
5. **Consolidate redundant current-level rules.** The store was full on 8,112 of 10,100 model-selected actions. On 1,291, no automatic replacement candidate was available. Explicit corrections remained possible. Of 1,648 submitted notes on acknowledged moves, 1,418 were saved, including 697 automatic replacements. Capacity deferred 124 and evidence requirements deferred 106. No deferral was due to a failed pixel comparison. LF52 L7 had 315 decisions without an automatic candidate and 34 capacity deferrals. SU15 L5 had 212 and 25. By contrast WA30 L9 and G50T L7 had zero capacity deferrals. CN04 L6 had 16 and still beat the reference.
6. **Test selective retention of failed assumptions and unsaved discoveries.** The policy keeps at most three pending suggestions for up to four transitions. In long levels, test retaining a short, evidence-backed exception across attempts. Repeated notes need deduplication. A deferred edit does not establish that an insight was lost. The review index appeared 8,215 times. I found no evidence isolating an adverse effect from its frequency, previous versions or interaction recall.

## All 25 games

The V3 column gives the original game's score. Deferrals show capacity / revision. Excess actions count cleared levels only.

| Game | Status | Levels | Actions | M.2 % | V3 % | Resets | Timeouts | Invalid basis | Deferrals | Over human |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| SU15 | Snapshot | 8/9 | 450 | 60.93 | 100.00 | 7 | 1 | 1 | 34 / 20 | L5 (+213), L6 (+12), L7 (+3) |
| BP35 | Snapshot | 8/9 | 673 | 70.64 | 63.82 | 10 | 4 | 3 | 3 / 8 | L5 (+14), L7 (+74) |
| G50T | Won | 7/7 | 448 | 82.25 | 88.62 | 0 | 1 | 1 | 0 / 1 | L5 (+4), L6 (+12), L7 (+37) |
| WA30 | Won | 9/9 | 1601 | 89.68 | 85.68 | 13 | 0 | 1 | 0 / 1 | L4 (+51), L9 (+507) |
| SP80 | Won | 6/6 | 394 | 92.11 | 100.00 | 3 | 8 | 1 | 2 / 2 | L5 (+125) |
| LF52 | Won | 10/10 | 1048 | 95.93 | 98.83 | 0 | 9 | 0 | 40 / 4 | L7 (+126), L9 (+59) |
| AR25 | Won | 8/8 | 263 | 100.00 | 100.00 | 0 | 0 | 0 | 0 / 0 | — |
| CD82 | Won | 6/6 | 121 | 100.00 | 96.78 | 0 | 0 | 0 | 3 / 1 | — |
| CN04 | Won | 6/6 | 264 | 100.00 | 83.49 | 0 | 0 | 0 | 18 / 2 | — |
| DC22 | Won | 6/6 | 589 | 100.00 | 100.00 | 0 | 0 | 0 | 1 / 1 | — |
| FT09 | Won | 6/6 | 75 | 100.00 | 100.00 | 0 | 0 | 0 | 0 / 0 | — |
| KA59 | Won | 7/7 | 662 | 100.00 | 91.80 | 1 | 2 | 0 | 1 / 3 | L1 (+1) |
| LP85 | Won | 8/8 | 98 | 100.00 | 100.00 | 0 | 0 | 0 | 0 / 0 | — |
| LS20 | Won | 7/7 | 577 | 100.00 | 75.00 | 0 | 1 | 0 | 1 / 6 | L7 (+13) |
| M0R0 | Won | 6/6 | 254 | 100.00 | 100.00 | 0 | 0 | 0 | 0 / 0 | — |
| R11L | Won | 6/6 | 86 | 100.00 | 100.00 | 0 | 0 | 1 | 0 / 1 | — |
| RE86 | Won | 8/8 | 579 | 100.00 | 100.00 | 0 | 0 | 0 | 0 / 1 | — |
| S5I5 | Won | 8/8 | 264 | 100.00 | 100.00 | 0 | 0 | 1 | 0 / 2 | — |
| SB26 | Won | 8/8 | 127 | 100.00 | 100.00 | 0 | 0 | 0 | 0 / 0 | — |
| SC25 | Won | 6/6 | 181 | 100.00 | 78.00 | 0 | 0 | 0 | 1 / 0 | L6 (+10) |
| SK48 | Won | 8/8 | 492 | 100.00 | 100.00 | 0 | 15 | 1 | 7 / 24 | — |
| TN36 | Won | 7/7 | 205 | 100.00 | 88.19 | 0 | 0 | 0 | 0 / 1 | L1 (+8), L4 (+6) |
| TR87 | Won | 6/6 | 263 | 100.00 | 100.00 | 0 | 0 | 1 | 11 / 26 | L4 (+8) |
| TU93 | Won | 9/9 | 223 | 100.00 | 100.00 | 2 | 0 | 0 | 0 / 1 | — |
| VC33 | Won | 7/7 | 199 | 100.00 | 100.00 | 0 | 0 | 0 | 2 / 1 | — |

## Evidence and scope

[Verified ARC game scores](scores.csv) · [Token totals by game and scope](usage.csv) · [Machine-readable totals and segment bounds](usage.json) · [All 183 levels](levels.csv) · [Failure ledger](failures.csv)

The level ledger uses acknowledged transitions, including controller resets. Attempt lengths exclude the resets themselves. The action count through the last reset includes those resets. A negative difference from human means a faster clear. Rule edits were recovered by replaying the frozen Memory.2 policy against recorded observations and answers, checking the presented rules and proposals against the saved requests. Failures use only events after each continuation's restored prefix. Validation failures are reported separately from the deferred edits on accepted moves.

The local scoring calculation uses the recorded human level baselines. Each completed level receives the squared ratio of human actions to agent actions, capped at 115%. A game's level scores are weighted by level number, then capped by the share of weight completed. The 25 game scores are averaged. All three scopes use the same calculation.
