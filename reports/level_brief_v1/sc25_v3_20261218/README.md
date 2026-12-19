# SC25 with the updated harness · 18 December 2026

The V3 agent cleared **four of six levels** and reached the 350-action cap on level 5. It scored **40.35** using the local scoring rule. The previous run finished all six in 263 actions and scored **78.00**. Both runs used Opus 5.5 at high effort. No new ARC scorecard was submitted.

[Open the replay](replay.html) · [Results and build hashes](results.json) · [Reasoning review through move 269](reasoning.md) · [Level 1 controls](level1.md)

| Level | Previous actions | V3 actions | V3 result |
| --- | ---: | ---: | --- |
| 1 | [37](replay.html#previous/1/0) | [101](replay.html#updated/1/0) | Cleared after one reset |
| 2 | [5](replay.html#previous/2/0) | [5](replay.html#updated/2/0) | Cleared |
| 3 | [44](replay.html#previous/3/0) | [17](replay.html#updated/3/0) | Cleared |
| 4 | [29](replay.html#previous/4/0) | [103](replay.html#updated/4/0) | Cleared after two resets |
| 5 | [36](replay.html#previous/5/0) | [124](replay.html#updated/5/0) | One reset, then the action cap |
| 6 | [112](replay.html#previous/6/0) | — | Unreached |

## Where the final attempt stalled

The agent cleared both barriers by move 264. It expected jumping from the small pad to take the piece to the cup track. The jump at [move 274](replay.html#updated/5/48) left the 2×2 piece on the small pad. A resize attempt there also failed. The level timer ran out on move 291, and move 292 reset the level. The next prompt reminded the agent that the jump had failed.

On the second attempt it cleared both barriers again by move 330. [Moves 335–348](replay.html#updated/5/109) then reproduced [moves 265–278](replay.html#updated/5/39). All 14 inputs and all 47 resulting frames matched outside the two timer columns. The agent turned the piece and started another jump test on [move 350](replay.html#updated/5/124).

In a [separate local test](reasoning_check.json) from move 264, resizing in the wider area before jumping sent the 4×4 piece to the cup track. The agent had already considered that piece size might matter. It did not carry that condition into its return plan. These tests were kept out of the live run.

## Verification

The run paused after actions 137 and 269. Both continuations reproduced the previous commands, observations and next model request before sending any new requests. The 16-rule V3 build and 350-action allowance stayed fixed throughout.

The record audits passed. All 350 actions matched an independent local replay, with zero uncertain actions. The comparison viewer contains 1,117 recorded post-action frames for V3 and 908 for the previous run. The score difference reflects one run per version on a known game.

[Local viewer](http://localhost:8948/#sc25-v3/5/124) · [All four SC25 and CD82 runs](http://localhost:8948/#live)

To restart the viewer from the project root, use `.venv/bin/python -B reports/level_brief_v1/sc25_v3_20261218/serve.py`.
