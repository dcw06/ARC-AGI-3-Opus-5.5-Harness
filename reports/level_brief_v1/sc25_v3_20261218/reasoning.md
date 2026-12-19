# SC25 reasoning review through action 269

**The agent can observe an effect accurately and later act on a different explanation.** This happened when carrying a rule from level 3 into level 4. The agent also repeated a failed test after a reset and dropped a condition from its level 5 plan.

This review uses the [saved run](checkpoint.json) through four clears and 43 actions on level 5. Level 6 had not started. The recorded proposals, board frames, and independent local checks support the findings below. The tests did not change the player's history, instructions, or game state.

| Level | Previous actions | V3 actions | What changed |
| --- | ---: | ---: | --- |
| 1 | 37 | 101 | The first animation led the agent to rule out four usable cells. |
| 2 | 5 | 5 | The agent recognized the jump and cleared quickly. |
| 3 | 44 | 17 | It cleared the barrier at a distance. Its first account of the event was accurate. |
| 4 | 29 | 103 | The agent twice walked up to a target that it could hit from a distance. |
| 5 | 36 | 43 so far | It cleared both barriers. The proposed return jump failed in an isolated copy. |

Levels 1 and 4 cost 138 extra actions combined. Level 3 saved 27. Through four clears, V3 used 226 actions against 115 previously. These differences describe two attempts and cannot establish how many moves a particular change would save.

## 1. The opening click led to a false general rule

The agent inferred that black grid cells were fixed after [one click](replay.html#updated/1/1). The same 22-frame animation played after reset on a different cell. [Move 2](replay.html#updated/1/2) and [move 59](replay.html#updated/1/59) even had identical visible starting boards and identical center clicks, with different outcomes. The later lesson claiming the center cannot toggle in this setup was still present in the request for move 270.

The harness contributed to the delay. A single attempted click disqualified the entire group from the layout hint. Excluding only that opening click from the coverage check moved the hint from decision 83 to 11. The previous run used the same code for this check. [Detailed controls](level1.md)

## 2. An accurate observation became a false cause

On [move 114](replay.html#updated/3/8), the tip stayed at columns 43–46 while a shot removed a box at columns 55–58 and cleared the barrier. At decision 115 the agent correctly described the stationary tip. The 16 rule slots were full, so the proposal appeared in the unsaved list for decisions 116–119.

At [decision 124](replay.html#updated/4/1), the agent cited the same move to claim it had moved the tip into the box. It saved that claim in slot 9. The prompt still contained the prior pattern inputs and motion evidence. Capacity mattered, but the agent also changed the meaning of the cited observation.

On level 4 it walked next to the box twice before firing, on [moves 144](replay.html#updated/4/21) and [176](replay.html#updated/4/53). On [move 214](replay.html#updated/4/91) it finally cleared the same barrier from a distance.

## 3. A reset led to a repeat of an already failed test

On [move 151](replay.html#updated/4/28) the agent tested whether the vertical pattern would jump the piece toward the green marker. It stayed put. The harness showed the failure again after the reset. On [move 186](replay.html#updated/4/63) the agent tried the same input with the same board apart from the timer. All 25 animation frames matched outside the timer columns. It had less time left on the second attempt.

## 4. The comparison checked the shared outcome

At [decision 215](replay.html#updated/4/92), the agent tried to revise the proximity rule by comparing moves 144 and 214. It selected a barrier cell at (48, 36) that changed from 13 to 2 in both cases. That captured what the two shots accomplished. The important difference was where the piece started. The harness rejected the comparison, and slot 9 still described the adjacent case at the checkpoint. The player later succeeded with a separate comparison about entering the cup.

Of 13 distinct unsaved proposals, 11 hit the rule limit, one selected the identical cell change, and one lacked the required comparison. Eight of the 16 slots still contained entries recorded by the end of level 1. Some were still useful. These counts alone do not establish that adding more slots would help.

## 5. The level 5 plan dropped a condition the agent had already noticed

The opening brief proposed that the two jump destinations corresponded to different piece sizes. After [clearing both barriers](replay.html#updated/5/38), the agent planned to move onto the small pad and jump to the cup track. We tested that prediction in fresh local copies using inputs already recorded on this level.

| Saved position | Offline test | Result |
| --- | --- | --- |
| After 264, in the wider area | Jump with the 2×2 piece | Small pad at (29, 39) |
| After 264 | Resize first, then jump | 4×4 piece on the cup track at (51, 35) |
| After [269](replay.html#updated/5/43), in the narrow area | Move onto the small pad, then jump | Back on the same small pad |
| After 269 | Try resizing first, then jump | Still 2×2 on the small pad |

These results show why the planned jump needs a check. They do not establish a universal size rule or predict what the agent will decide when play resumes.

## Low-risk changes to test separately

1. Keep the observed input and effect next to a saved explanation. Flag a later rewrite that changes what moved or what triggered the effect without new evidence.
2. Before treating a group as tested, distinguish an attempted input, a transient animation and a lasting edit. Keep uncertain negative claims open to revision when the same visible setup behaves differently.
3. When a test repeats after a reset, show the previous result and ask which relevant condition changed. Preserve intentional repeats where a hidden state or randomness is plausible.
4. For comparisons with the same outcome, ask which starting condition distinguishes the examples. Check that a plan still satisfies the conditions in its own supporting rule.

Evaluate these on independent games and synthetic cases before changing the harness. No player policy changes were made during this run.

[Verification script](reasoning_check.py) · [Measured results](reasoning_check.json) · [Opening checks](level1_check.json)

With the local histories available, run `.venv/bin/python -B reports/level_brief_v1/sc25_v3_20261218/reasoning_check.py` from the project root. The checks replay the recorded inputs, run local branches and make no model calls.
