# Why the agent stalled on SC25 level 1

The opening click produced misleading evidence. The agent turned it into a rule about all black cells. A separate harness check then delayed the hint that could have challenged that rule.

## What happened

- On [move 1](replay.html#updated/1/1), clicking the top black cell produced a 22-frame animation. All four black cells lit up in sequence and reverted. Before move 3 the agent concluded that black cells could never be edited. No other black grid cell had been tried. The harness kept this explanation in the lessons the player checks before acting.
- The agent reached the narrow track on [move 14](replay.html#updated/1/14) and kept trying patterns on the other five cells. It lost on [move 57](replay.html#updated/1/57) and reset on move 58. The first click after reset, [move 59](replay.html#updated/1/59), targeted the center gray cell. All 22 frames were identical to the first animation despite the different target.
- Before move 83 the harness pointed out the match between the reference icon and the four edge cells. The agent clicked the icon on [move 90](replay.html#updated/1/90), then tried the top black cell again on move 91. This time it stayed lit. Moves 92–94 lit the other three. Clearing the extra selections [shrunk the piece on move 97](replay.html#updated/1/97).
- The previous run first clicked the center cell. It received the pattern hint before move 24 and [lit the four edge cells on moves 30–33](replay.html#previous/1/30).

## What the offline controls showed

| Check | Result |
| --- | --- |
| Repeat the exact same click immediately after move 1 or 59 in a separate copy of the game | Both repeats changed all nine pixels of the clicked cell. A single unchanged final frame did not establish a permanent constraint. |
| Replay through move 89, skip the icon click, then apply move 91 | The observation hash matched the original move 91. Clicking the icon was unnecessary in that state. The live agent had tested different cells for the comparison, which the harness correctly flagged as a mismatch. |
| Keep every logged action and frame, omit only move 1 from the set of previously clicked positions | The same four-cell hint first appeared before move 11 instead of move 83. This measures when the hint is offered. The agent's response to an earlier hint is unknown. |

The [layout check](../../../research/level_brief_v1/alternatives.py#L103) skips an entire candidate group if any member has been clicked. The [click tracker](../../../research/level_brief_v1/alternatives.py#L254) counts a click even when the board returns to its starting state. The source hashes for this module were identical in both runs.

A general improvement worth testing is to distinguish a click from a confirmed edit when evaluating coverage. Preserve the observation and its animation, keep uncertain explanations revisable, and avoid treating the whole group as explored. Test on independent cases with genuine inactive cells, temporary changes and actions that affect other objects before changing the policy.

[Offline check](level1_check.py) · [Recorded results](level1_check.json)

From the project root with the saved runs present, use `.venv/bin/python -B reports/level_brief_v1/sc25_v3_20261218/level1_check.py`. It sends no model requests and leaves the live run untouched.
