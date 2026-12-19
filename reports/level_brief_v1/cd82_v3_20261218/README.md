# CD82 with V3 · 18 December 2026

The [updated 16-rule harness](../evidence_v3_20261218/README.md) cleared all six levels in **104 actions**, with no resets. It used 43 fewer actions (29.3%) than the previous run. The largest saving came on level 3. Level 5 took one extra action.

[Open both replays](replay.html) · [Results and build hashes](results.json)

| Level | Previous actions | Updated actions | Actions saved |
| --- | ---: | ---: | ---: |
| 1 | [38](replay.html#previous/1/0) | [29](replay.html#updated/1/0) | 9 |
| 2 | [14](replay.html#previous/2/0) | [6](replay.html#updated/2/0) | 8 |
| 3 | [33](replay.html#previous/3/0) | [18](replay.html#updated/3/0) | 15 |
| 4 | [27](replay.html#previous/4/0) | [16](replay.html#updated/4/0) | 11 |
| 5 | [18](replay.html#previous/5/0) | [19](replay.html#updated/5/0) | −1 |
| 6 | [17](replay.html#previous/6/0) | [16](replay.html#updated/6/0) | 1 |
| **Total** | **147** | **104** | **43** |

Both runs started from the opening board of `cd82-fb555c5d` with Opus 5.5 at high effort and a 200-action cap. The updated run took 29 minutes 19 seconds. The event audit passed, and replaying both runs in the local game engine reproduced every recorded observation.

The local score rose from **96.78 to 100.00**. Levels 2 and 4 reached the per-level score cap this time. The other four levels already scored at that cap in the previous run. No new ARC scorecard was submitted.

The updated harness showed frame changes on 23 decisions. The agent proposed 28 rule notes and left the optional conditions, explanation, comparison and test fields unused. One run per version on a known game cannot establish which changes helped or how they will perform on unseen games.
