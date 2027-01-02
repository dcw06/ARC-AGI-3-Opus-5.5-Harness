# Memory.2.2 with reasoning kept · All 25 public games

January 2, 2027 · Claude Opus 5.5 · High effort · One run per game · [ARC scorecard](https://arcprize.org/scorecards/07aad902-4790-486c-bdb2-a117b81e0dba)

**ARC finalized the 25-game scorecard at 98.1022%.** With one conversation per level, the player took 11% fewer moves per level than [Memory.2](../memory2_final_20261227/) (range 2.8% to 18.5%). It did not take detectably fewer than V5, an earlier player without kept conversations. Both Memory.2 and Memory.2.2 keep the same notes, lessons and rules. Memory.2.2 won 24 of 25 games and cleared 181 of 183 levels. Memory.2 scored 94.51% at the same move limits. At list prices it cost 36% less.

The games were played on local copies. The recorded moves were then replayed on ARC's server without a model. All 7,701 returned final boards matched. On two LF52 moves only the animation frames differed. ARC's scores, moves and levels equal the local ones in every game.

[Build and run the player](../../../research/level_brief_v1/memory2_2/README.md) · [ARC results](scorecard.json) · [Scores](scores.csv) · [Moves per level](levels.csv) · [Tokens and cost](usage.csv) · [Recorded moves and board hashes](actions.json)

## Result

| | Reasoning kept | Memory.2 |
|---|---:|---:|
| Score | 98.10% | 94.51% |
| Games won | 24 | 23 |
| Levels cleared | 181 | 179 |
| Moves, including restarts | 7,701 | 10,113 |
| Requests with no reply | 5 | 45 |
| Output tokens | 8.3 million | 26.6 million |
| Input tokens, new | 47.9 million | 208.5 million |
| Input tokens, read from cache | 1,610.2 million | 0 |
| Cost at list prices | $872 | $1,365 |

The main measure was the number of moves per level on levels that both players cleared, as an average ratio with a range of two standard errors counted by game. The rule was fixed after the first game, FT09, and before the other 24. The result counts as better only if the whole range is below 1.

| Games | Levels | Moves per level, as a share of Memory.2's | Reading |
|---|---:|---:|---|
| All 25 | 178 | 0.89 (0.815 to 0.972) | Better |
| The 6 where Memory.2 scored below 100% | 45 | 0.72 (0.58 to 0.89) | Fewer moves, but these games favor a second attempt |
| The 19 where Memory.2 scored 100% | 133 | 0.96 (0.89 to 1.03) | No detectable difference |

The saving is mostly fewer long failures on hard levels. The median level took the same number of moves. SU15 level 5, WA30 level 9 and SP80 level 5 supply about a third of the effect.

**Against V5 there is no detectable difference in moves.** V5 is a December player that used a fresh call for every move, like Memory.2. On the 177 levels both cleared, Memory.2.2 took 0.96 times as many moves (range 0.92 to 1.02). [V5's scorecard](https://arcprize.org/scorecards/22ba674f-49f3-46be-8283-83d1b4948e9d) records 94.26%, with 177 levels cleared and two games cut short. Its [moves per level](v5_levels.csv) are included here.

## Every game

Scores below Memory.2's are in bold.

| Game | Score, kept | Score, Memory.2 | Levels, kept | Levels, Memory.2 | Moves, kept | Moves, Memory.2 | Cost, kept | Cost, Memory.2 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| SU15 | 100 | 32.26 | 9/9 | 6/9 | 151 | 400 | $18 | $60 |
| BP35 | **62.22** | 70.64 | 7/9 | 8/9 | 700 | 700 | $109 | $134 |
| G50T | 100 | 82.25 | 7/7 | 7/7 | 359 | 448 | $40 | $54 |
| WA30 | 100 | 89.68 | 9/9 | 9/9 | 732 | 1,601 | $77 | $202 |
| SP80 | 100 | 92.11 | 6/6 | 6/6 | 157 | 394 | $17 | $58 |
| LF52 | 100 | 95.93 | 10/10 | 10/10 | 769 | 1,048 | $110 | $162 |
| AR25 | 100 | 100 | 8/8 | 8/8 | 262 | 263 | $22 | $30 |
| CD82 | 100 | 100 | 6/6 | 6/6 | 97 | 121 | $8 | $14 |
| CN04 | 100 | 100 | 6/6 | 6/6 | 210 | 264 | $20 | $34 |
| DC22 | 100 | 100 | 6/6 | 6/6 | 483 | 589 | $58 | $72 |
| FT09 | 100 | 100 | 6/6 | 6/6 | 75 | 75 | $6 | $8 |
| KA59 | 100 | 100 | 7/7 | 7/7 | 374 | 662 | $38 | $78 |
| LP85 | 100 | 100 | 8/8 | 8/8 | 104 | 98 | $11 | $12 |
| LS20 | 100 | 100 | 7/7 | 7/7 | 461 | 577 | $50 | $69 |
| M0R0 | 100 | 100 | 6/6 | 6/6 | 236 | 254 | $22 | $30 |
| R11L | 100 | 100 | 6/6 | 6/6 | 102 | 86 | $10 | $12 |
| RE86 | 100 | 100 | 8/8 | 8/8 | 560 | 579 | $64 | $62 |
| S5I5 | 100 | 100 | 8/8 | 8/8 | 248 | 264 | $23 | $35 |
| SB26 | 100 | 100 | 8/8 | 8/8 | 124 | 127 | $9 | $12 |
| SC25 | **96** | 100 | 6/6 | 6/6 | 218 | 181 | $21 | $20 |
| SK48 | 100 | 100 | 8/8 | 8/8 | 334 | 492 | $34 | $73 |
| TN36 | **94.33** | 100 | 7/7 | 7/7 | 309 | 205 | $42 | $30 |
| TR87 | 100 | 100 | 6/6 | 6/6 | 213 | 263 | $23 | $53 |
| TU93 | 100 | 100 | 9/9 | 9/9 | 225 | 223 | $22 | $28 |
| VC33 | 100 | 100 | 7/7 | 7/7 | 198 | 199 | $17 | $25 |
| **All** | **98.10** | **94.51** | **181/183** | **179/183** | **7,701** | **10,113** | **$872** | **$1,365** |

Both players are compared at Memory.2's original limits, 400 moves on SU15 and 700 on BP35. Memory.2's official 95.66% includes 50 extra moves on SU15.

## Where it did worse

Most of the lost points come from these levels.

- **BP35, level 8.** It used 403 moves without clearing the level. Memory.2 cleared it in 76. The agent never saw the switch that reverses gravity. At move 126 it saved a false rule that there was none, and its notes carried the rule into three later conversations. BP35 is the only game it did not win.
- **TN36, levels 2 and 5.** 120 moves against 27, and 54 against 22. On level 2 the first reply misread the target. The conversation kept that error for 107 moves, until it reached its size limit. The next conversation read the target correctly at once.
- **SC25, level 2.** 33 moves against 5.

Over all levels, wrong turns like these were no more common than chance would give. Ten levels took at least 1.5 times and 10 moves more than Memory.2. Twenty-nine took that much less.

## Limits

- Each player has one run, and single games vary a lot between runs. By the same two-standard-error method the 3.59-point score gap ranges from -2.1 to 9.3, so the score alone shows no detectable difference. The conclusion rests on the moves per level.
- These 25 public games were used to develop the player. The result says nothing yet about unseen games.
- A conversation keeps every board and move of the level as well as the model's reasoning. Memory.2 sees only its last 8 moves. This run cannot separate the two, so the result belongs to the whole conversation and not to the reasoning alone.
- Memory.2.2 also waits longer for a reply after a timeout. That is unlikely to explain the gain, because only four replies took more than 240 seconds.
- When a conversation continues, Claude Code adds the line "No response requested." as if the model had said it. Its effect on play is unknown.
- It processed about seven times as many tokens in total, 1,666 million against 235 million. Nearly all of them are rereads of the conversation from the cache, which cost a twentieth of new input.
- Requests with no reply report no usage, so tokens and costs are lower bounds for both players.

## Check it

```sh
python -B reports/level_brief_v1/memory2_2_final_20270102/verify.py
```

This checks the scorecard and recomputes every score, the moves per level, all the ranges above and the costs from the published files. With the [public game files](../../../README.md#running-it) in place, `--replay` also plays all 7,701 recorded moves locally. Every final board matched. On the same two LF52 moves only the animation frames differed.

All 25 runs recorded the 18 source hashes that the [published build](../../../research/level_brief_v1/memory2_2/prepare.py) checks. They used Claude Code 2.1.318. Costs use $4 per million new input tokens, $8 for one-hour cache writes, $0.20 for cache reads and $20 for output.
