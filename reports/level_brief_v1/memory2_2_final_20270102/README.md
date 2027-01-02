# Memory.2.2 · Results on all 25 public games

January 2, 2027 · Claude Opus 5.5 · High effort · One run per game

**Official score: [98.10%](https://arcprize.org/scorecards/07aad902-4790-486c-bdb2-a117b81e0dba).** Memory.2.2 plays each level as one conversation, so the model still sees its own reasoning and every earlier board.

- **Games:** 24 of 25 won and 181 of 183 levels cleared, in 7,701 moves.
- **Against [Memory.2](../memory2_final_20261227/README.md):** 11% fewer moves per level (range 2.8% to 18.5%) and 36% lower cost at list prices.
- **Against V5,** an earlier player with a fresh call for every move: no detectable difference in moves.
- **Main limits:** one run, on public games that informed development.

**[Comparison](#comparison-with-memory2)** · **[Every game](#every-game)** · **[Where it did worse](#where-it-did-worse)** · **[Limits](#limits)** · **[Check it](#check-it)** · **[Files](#files)** · **[Build and run](../../../research/level_brief_v1/memory2_2/README.md)**

## Comparison with Memory.2

Both players use the same move limits here, 400 on SU15 and 700 on BP35. Memory.2's official 95.66% includes 50 extra moves on SU15.

| | Memory.2.2 | Memory.2 |
|---|---:|---:|
| Score | **98.10%** | 94.51% |
| Games won | **24** | 23 |
| Levels cleared | **181** | 179 |
| Moves, including restarts | **7,701** | 10,113 |
| Cost at list prices | **$872** | $1,365 |
| Requests with no reply | 5 | 45 |
| Output tokens | 8.3 million | 26.6 million |
| Input tokens, new | 47.9 million | 208.5 million |
| Input tokens, read from cache | 1,610.2 million | 0 |

### Moves per level

This was the main measure. It is the average ratio on levels that both players cleared, with a range of two standard errors counted by game. A result counts as better only if the whole range is below 1. The rule was fixed after the first game, FT09, and before the other 24.

| Compared with | Levels | Ratio (range) | Reading |
|---|---:|---:|---|
| **Memory.2, all 25 games** | 178 | **0.89 (0.815 to 0.972)** | **Better** |
| Memory.2, the 6 games it scored below 100% | 45 | 0.72 (0.58 to 0.89) | Fewer moves, but these games favor a second attempt |
| Memory.2, the 19 games it scored 100% | 133 | 0.96 (0.89 to 1.03) | No detectable difference |
| V5, all 25 games | 177 | 0.96 (0.92 to 1.02) | No detectable difference |

- **Where the saving comes from:** mostly fewer long failures on hard levels. The median level took the same number of moves. SU15 level 5, WA30 level 9 and SP80 level 5 supply about a third of the effect.
- **About V5:** it is a December player whose [scorecard](https://arcprize.org/scorecards/22ba674f-49f3-46be-8283-83d1b4948e9d) records 94.26%, with 177 levels cleared and two games cut short.

## Every game

Scores below Memory.2's are in bold. Both players cleared every level in 23 games. On SU15 Memory.2.2 cleared 9 of 9 and Memory.2 cleared 6. On BP35 they cleared 7 and 8 of 9.

**Games where either player lost points**

| Game | Score, Memory.2.2 | Score, Memory.2 | Moves, Memory.2.2 | Moves, Memory.2 | Cost, Memory.2.2 | Cost, Memory.2 |
|---|---:|---:|---:|---:|---:|---:|
| SU15 | 100 | 32.26 | 151 | 400 | $18 | $60 |
| BP35 | **62.22** | 70.64 | 700 | 700 | $109 | $134 |
| G50T | 100 | 82.25 | 359 | 448 | $40 | $54 |
| WA30 | 100 | 89.68 | 732 | 1,601 | $77 | $202 |
| SP80 | 100 | 92.11 | 157 | 394 | $17 | $58 |
| LF52 | 100 | 95.93 | 769 | 1,048 | $110 | $162 |
| SC25 | **96** | 100 | 218 | 181 | $21 | $20 |
| TN36 | **94.33** | 100 | 309 | 205 | $42 | $30 |

<details>
<summary><b>The 17 games where both scored 100</b></summary>

| Game | Score, Memory.2.2 | Score, Memory.2 | Moves, Memory.2.2 | Moves, Memory.2 | Cost, Memory.2.2 | Cost, Memory.2 |
|---|---:|---:|---:|---:|---:|---:|
| AR25 | 100 | 100 | 262 | 263 | $22 | $30 |
| CD82 | 100 | 100 | 97 | 121 | $8 | $14 |
| CN04 | 100 | 100 | 210 | 264 | $20 | $34 |
| DC22 | 100 | 100 | 483 | 589 | $58 | $72 |
| FT09 | 100 | 100 | 75 | 75 | $6 | $8 |
| KA59 | 100 | 100 | 374 | 662 | $38 | $78 |
| LP85 | 100 | 100 | 104 | 98 | $11 | $12 |
| LS20 | 100 | 100 | 461 | 577 | $50 | $69 |
| M0R0 | 100 | 100 | 236 | 254 | $22 | $30 |
| R11L | 100 | 100 | 102 | 86 | $10 | $12 |
| RE86 | 100 | 100 | 560 | 579 | $64 | $62 |
| S5I5 | 100 | 100 | 248 | 264 | $23 | $35 |
| SB26 | 100 | 100 | 124 | 127 | $9 | $12 |
| SK48 | 100 | 100 | 334 | 492 | $34 | $73 |
| TR87 | 100 | 100 | 213 | 263 | $23 | $53 |
| TU93 | 100 | 100 | 225 | 223 | $22 | $28 |
| VC33 | 100 | 100 | 198 | 199 | $17 | $25 |

</details>

**All 25 games:** score 98.10 against 94.51, levels 181 against 179 of 183, moves 7,701 against 10,113, cost $872 against $1,365.

## Where it did worse

Most of the lost points come from these levels.

| Level | Moves | Memory.2 | What happened |
|---|---:|---:|---|
| BP35, level 8 | 403, not cleared | 76 | The agent never saw the switch that reverses gravity. At move 126 it saved a false rule that there was none, and its notes carried the rule into three later conversations. |
| TN36, level 2 | 120 | 27 | The first reply misread the target. The conversation kept that error for 107 moves, until it reached its size limit. The next conversation read the target correctly at once. |
| TN36, level 5 | 54 | 22 | Ordinary trial and error. |
| SC25, level 2 | 33 | 5 | It tried selections before finding the rule. |

Over all levels, wrong turns like these were no more common than chance would give. Ten levels took at least 1.5 times and 10 moves more than Memory.2. Twenty-nine took that much less.

## Limits

- **Public games.** These 25 games were used to develop the player. The result says nothing yet about unseen games.
- **One run each.** The 3.59-point score gap ranges from -2.1 to 9.3 by the same method, so the score alone shows no detectable difference. The conclusion rests on the moves per level.
- **More than reasoning.** A conversation keeps every board and move of the level as well as the model's reasoning. Memory.2 sees only its last 8 moves. This run cannot separate the two.
- **Longer waits.** Memory.2.2 also waits longer for a reply after a timeout. That is unlikely to explain the gain, because only four replies took more than 240 seconds.
- **An added line.** When a conversation continues, Claude Code adds "No response requested." as if the model had said it. Its effect on play is unknown.
- **More tokens.** It processed 1,666 million tokens in total, against 235 million. Nearly all of them are rereads from the cache, which cost a twentieth of new input. Requests with no reply report no usage, so tokens and costs are lower bounds for both players.

## Check it

```sh
python -B reports/level_brief_v1/memory2_2_final_20270102/verify.py
```

This checks the scorecard and recomputes every score, ratio, range and cost on this page from the published files. Add `--replay` to play all 7,701 recorded moves locally, with the [public game files](../../../README.md#running-it) in place.

- **ARC replay:** the games were played on local copies, and the recorded moves were then sent to ARC's server without a model. ARC's scores, moves and levels equal the local ones in every game, and all 7,701 final boards matched. On two LF52 moves only the animation frames differed.
- **Same code:** all 25 runs recorded the 18 source hashes that the [published build](../../../research/level_brief_v1/memory2_2/prepare.py) checks. They used Claude Code 2.1.318.
- **Prices used:** $4 per million new input tokens, $8 for one-hour cache writes, $0.20 for cache reads and $20 for output.

## Files

| File | Contents |
|---|---|
| [scorecard.json](scorecard.json) | What ARC returned |
| [scores.csv](scores.csv) · [levels.csv](levels.csv) | Scores by game, moves by level |
| [usage.csv](usage.csv) | Tokens and cost by game |
| [actions.json](actions.json) | Every recorded move with board hashes |
| [v5_levels.csv](v5_levels.csv) | V5's moves by level |
