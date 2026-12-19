# SC25 with V5 · 18–19 December 2026

**V5 won all six levels in 244 of 350 actions with one reset.** It scored **100.00** locally. V3 scored **40.35** and stopped on level 5 at the cap. V2, from the 94.01% run, won in 263 actions and scored **78.00** on SC25.

[Compare the three runs](replay.html) · [Winning move](replay.html#updated/6/61) · [Results and build hashes](results.json) · [Local viewer](http://localhost:8949/#live) · [V5 checks](../evidence_v5_20261218/README.md) · [V3 results](../sc25_v3_20261218/README.md)

| Level | V2 actions | V3 actions | V5 actions |
| --- | ---: | ---: | ---: |
| 1 | [37](replay.html#previous/1/0) | [101](replay.html#prior/1/0) | [20](replay.html#updated/1/0) |
| 2 | [5](replay.html#previous/2/0) | [5](replay.html#prior/2/0) | [5](replay.html#updated/2/0) |
| 3 | [44](replay.html#previous/3/0) | [17](replay.html#prior/3/0) | [23](replay.html#updated/3/0) |
| 4 | [29](replay.html#previous/4/0) | [103](replay.html#prior/4/0) | [32](replay.html#updated/4/0) |
| 5 | [36](replay.html#previous/5/0) | [124, capped](replay.html#prior/5/124) | [103, one reset](replay.html#updated/5/0) |
| 6 | [112](replay.html#previous/6/0) | Unreached | [61](replay.html#updated/6/0) |
| **Total** | **263** | **350** | **244** |

The first five levels each earned the maximum 115 points. Level 6 earned 67.19 against a 50-action baseline. Weighting the levels from 1 through 6 gives 101.34 before the game score is capped at 100.

## How the agent applied the two rules

**Shooting across a gap.** On [move 42](replay.html#updated/3/17), a shot crossed a 20-cell gap on level 3. On level 4, [the first shot](replay.html#updated/4/7) failed at a narrow passage. The agent shrank the piece and cited the earlier hit when predicting that a smaller shot would reach the target. [Move 64](replay.html#updated/4/16) removed the target and the barrier across a 14-cell gap.

**Matching the jump to the piece size.** On level 5 the agent initially expected the small piece to jump from the left pad to the right. [Move 112](replay.html#updated/5/32) left the piece on the left pad. [Trying to grow there](replay.html#updated/5/36) also failed. The agent moved into open space, [grew successfully](replay.html#updated/5/47) and noticed that the destination marker had moved.

The agent predicted the right landing before [move 140](replay.html#updated/5/60). The following decision showed both destinations together for the first time. The agent [compared the two sizes](replay.html#updated/5/61) and recorded the matching rule. The timer expired near the goal. After [the reset](replay.html#updated/5/66), it predicted and executed the [2×2 jump left](replay.html#updated/5/73), [grew in open space](replay.html#updated/5/84) and made the [4×4 jump right](replay.html#updated/5/97). The second attempt took [37 actions](replay.html#updated/5/103).

**What carried into level 6.** The agent predicted [the small landing](replay.html#updated/6/7) but repeated [the failed growth attempt](replay.html#updated/6/26) and [the jump from the same pad](replay.html#updated/6/29). From another location it [predicted a new destination](replay.html#updated/6/35), but the small piece returned to the original pad. The agent still needed to distinguish where it could grow from where it could land.

After [growing in open space](replay.html#updated/6/44), it correctly predicted two different landings for the same 4×4 piece. It jumped [to the right](replay.html#updated/6/48), [shot the target from a distance](replay.html#updated/6/51) and noticed a new marker [near the goal](replay.html#updated/6/52). It then [jumped to that marker](replay.html#updated/6/54) and [won](replay.html#updated/6/61). The agent used the visible marker as well as piece size.

The first correct prediction of the 4×4 landing on level 5 preceded the comparison prompt. This single run on a game that informed the design cannot establish how much the prompt helped or whether the change generalizes.

## Verification

This local run used Opus 5.5 at high effort with a fixed 16-rule V5 build. The run paused after actions 49 and 184. The last segment started at [move 185](replay.html#updated/6/2). Both continuations reproduced the saved actions, frames and pending request. An independent offline replay matched all 244 actions with zero uncertain actions. The viewer matched all 819 post-action frames. No ARC scorecard was submitted.

To restart the local viewer from the project root, run `.venv/bin/python -B reports/level_brief_v1/sc25_v5_20261218/serve.py`.
