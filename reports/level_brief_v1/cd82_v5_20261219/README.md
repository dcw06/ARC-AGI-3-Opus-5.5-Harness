# CD82 with V5 · 19 December 2026

**V5 won all six levels in 91 of 200 actions with no resets.** Its local score was **100.00**, matching V3. V5 used 13 fewer actions than V3 (12.5%) and 56 fewer than the earlier 16-rule player (38.1%).

[Compare the three replays](replay.html) · [Winning move](replay.html#updated/6/16) · [Results and source hashes](results.json) · [V5 checks](../evidence_v5_20261218/README.md)

| Level | V2 actions | V3 actions | V5 actions | V5 saving vs V3 |
| --- | ---: | ---: | ---: | ---: |
| 1 | [38](replay.html#previous/1/0) | [29](replay.html#prior/1/0) | [23](replay.html#updated/1/0) | 6 |
| 2 | [14](replay.html#previous/2/0) | [6](replay.html#prior/2/0) | [6](replay.html#updated/2/0) | 0 |
| 3 | [33](replay.html#previous/3/0) | [18](replay.html#prior/3/0) | [17](replay.html#updated/3/0) | 1 |
| 4 | [27](replay.html#previous/4/0) | [16](replay.html#prior/4/0) | [16](replay.html#updated/4/0) | 0 |
| 5 | [18](replay.html#previous/5/0) | [19](replay.html#prior/5/0) | [13](replay.html#updated/5/0) | 6 |
| 6 | [17](replay.html#previous/6/0) | [16](replay.html#prior/6/0) | [16](replay.html#updated/6/0) | 0 |
| **Total** | **147** | **104** | **91** | **13** |
| **Local score** | **96.78** | **100.00** | **100.00** | |

## How the agent used earlier observations

On [move 30](replay.html#updated/3/1) the agent clicked a new small stamp to test its function. It used the stamp at the top of the canvas to [finish level 3](replay.html#updated/3/17). On [move 62](replay.html#updated/4/16) it predicted the cells that would change with the stamp on the left and finished level 4. It [recorded both positions](replay.html#updated/5/1) and used the left position again for [the final move](replay.html#updated/6/16).

On level 5 the agent recognized that the remaining mismatch was a lower-right triangle. Before [move 75](replay.html#updated/5/13) it checked both the stamp position and selected color against the observation from [level 2](replay.html#updated/2/6). The stamp completed the level.

The harness surfaced earlier rules on 29 decisions. It never needed to display a disputed claim or a deferred observation in this run. Both V3 and V5 reached the 115-point cap on every level. This comparison covers one run per version on a public development game. It cannot isolate the effect of V5 on action count.

## Verification

The V5 run started with empty history and used Opus 5.5 at high effort. It paused after action 46. The continuation reproduced the prior actions, frames and next request before [move 47](replay.html#updated/4/1). All 91 actions matched an independent offline replay with zero uncertain actions. The standalone repository build also reproduced all 91 model requests and observations using saved responses. The viewer matched all 432 V5 post-action frames. No new ARC scorecard was submitted.

Open the replay directly or run `python reports/level_brief_v1/cd82_v5_20261219/serve.py` from the repository root and visit [the local viewer](http://localhost:8950/#live).
