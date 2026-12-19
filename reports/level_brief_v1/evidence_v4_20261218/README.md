# Checking remembered rules against observed events

The [opt-in V4 harness](../../../research/level_brief_v1/evidence_v4/README.md) puts the two missing comparisons in the prompt before the relevant SC25 decisions. It keeps the 16 rule slots and the previous action allowances. **The checks replay recorded replies. Whether a fresh player uses this evidence well is still unknown.**

[Observed failures](../sc25_v3_20261218/reasoning.md) · [Decision snapshots](examples.json) · [25-game results](results.json) · [Implementation](../../../research/level_brief_v1/evidence_v4/rule_cases.py)

## What the player sees on SC25

Each decision below is numbered by the action that would follow it. For instance, decision 124 uses evidence through action 123. Positions are zero-based and boxes include both endpoints.

| Decision | What the prompt now shows | Why it matters |
| --- | --- | --- |
| 115, after [action 114](../sc25_v3_20261218/replay.html#updated/3/8) | An animation began at columns 45–46, eight cells away from the region at columns 55–58. The starting pixels ended unchanged. The animation ended beside the region that changed. | The player described the shot accurately, but its proposed rule could not fit. The measurement lives independently of all 16 slots. |
| [124, level 4 opening](../sc25_v3_20261218/replay.html#updated/4/1) | The exact target pattern occurs once at (7, 28). The prompt retrieves action 114 with its input, measured gap and restored starting pixels. From decision 125 the rule in slot 9 points back to this evidence. | Before assuming contact is required, the player can check where the motion began and which pixels stayed in place. |
| [215, after the second distant hit](../sc25_v3_20261218/replay.html#updated/4/92) | The measured gap for action 214 was 22 cells. The same local edit is linked to actions 114, 144 and 176. | A barrier cell that changed identically in both examples cannot distinguish which starting conditions were necessary. The player is asked to compare the setups. |
| 244, after [action 243](../sc25_v3_20261218/replay.html#updated/5/17) | The same last three inputs sent the 4×4 patch to (51, 35) on action 230 and the 2×2 patch to (29, 39) on action 243. The current size matches action 243. | This is the first decision with both examples. The prompt identifies the relevant size and retains both starting positions. |
| [265, before planning the return jump](../sc25_v3_20261218/replay.html#updated/5/39) | The piece is 2×2. Only the 4×4 example reached the right side. The prompt shows action 240, where the piece shrank, and links rules 6 and 7. | The player can check what would have to change before expecting the other destination. Reversing a resize may depend on available space. |
| 275 and 342 | At 275 the player sees that action 274 left the same pixels at the small pad. At 342 both 274 and 285 are still available after a reset, along with another small-piece jump on action 308. | The player can identify an unchanged end position even when there was an animation. A reset alone supplies no evidence that the rule changed. |

The earlier [local branch checks](../sc25_v3_20261218/reasoning_check.json) support testing a resize in the wider area. Those branch results are excluded from the player's inputs. Size, position and local surroundings can all vary across examples. The measurements do not establish size as the sole cause.

## Scope and risk of overfitting

The policy has no game names, target coordinates, preferred colors, directions, sizes or action sequences. It stores observations only after acknowledged transitions. Current rule citations determine which entries receive a link. A different use of the same slot starts clean. The procedure asks the player to explain a relevant match or a changed condition in the existing response. It never selects a move, forces a resize or rejects a reply based on a proposed cause.

The remote comparison uses the existing click-animation detector and requires a unique localized edit near the path's end. The destination comparison requires an intact rectangular patch at a distinct site, a repeated input ending, different observed sizes and distinct displacements. It groups appearances across turns, reflections and exact integer scaling. The player can see contrary outcomes for the same size. These filters can miss overlapping moves, deformations, duplicate objects and effects without enough frames. Shared inputs or matching patches can still coincide by chance.

**Only SC25 triggered the new comparisons in the archived 25 games.** The archive includes games used during development. It provides a compatibility check and little evidence about transfer to unseen games. V4 remains separate so the preserved V3 player can serve as the baseline for a future comparison with matched model settings and budgets.

## Verification

| Check | Result |
| --- | --- |
| [New tests](synthetic.log) | 10 passed. Two tests exercise 64 transformed boards each, varying the palette, orientation, location, magnification, controls and direction of the relationship. Other cases include vertical travel, contrary outcomes at the same size, unchanged inner pixels, ambiguous swaps, duplicate objects, partial gestures, equal displacements, full rule memory, draft retries, slot reuse and resets. |
| [Previous suites](regression.log) | All 16 V3 checks and 55 existing regression tests passed on V4. |
| [Recent V3 runs](examples.json) | All 350 SC25 and 104 CD82 actions matched. SC25 had evidence on 213 of 346 playable decisions, including 182 distance comparisons and 106 destination comparisons with overlap. User-message characters grew by 2.27%. CD82 had no new comparisons and unchanged text length. |
| [25-game archive](results.json) | All 10,921 accepted decisions and 30 controller resets matched, including the extended WA30 run through action 2,017. Evidence appeared on 167 decisions. Total user-message characters increased from 409,169,491 to 409,336,728, about 0.041% versus [V3](../evidence_v3_20261218/results.json). |

The replay verifies the recent event log hashes, the archived plan digest, continuity of observations, accepted actions, and saved rule numbers, text, levels, write positions and citations. It checks that every displayed example predates the decision. Counts measure appearances across prompts, so a single observation can count many times. Character counts exclude discarded model attempts and schema overhead. No new model calls or scores were produced.

## Reproduction

From the repository root, with the project environment, the standalone baseline and the local histories in place, run these commands.

    V=research/level_brief_v1/evidence_v4
    R=reports/level_brief_v1/evidence_v4_20261218
    .venv/bin/python -B "$V/check.py" -v
    .venv/bin/python -B "$R/regression.py"
    .venv/bin/python -B "$R/replay.py"

Use `--examples-only` on [replay.py](replay.py) to check just the two recent runs. Both JSON outputs include the build's source hashes.
