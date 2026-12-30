# Memory.8 · Four players for a controlled comparison

Does the player benefit from keeping an unresolved question when its plan changes? These four players share the same action policy, rules, history window, budgets and retry logic. Each candidate starts from A. The letters select separate builds.

| Variant | Run label | What changes | Build |
| --- | --- | --- | --- |
| [A](v3_memory_4.patch) | `v3-memory-4` | Memory.4 control with [short routes](v3_route.py) and [retry plans](v3_retry.py) | `make -s build-v3-memory-4` |
| [B](v3_memory_8b.patch) | `v3-memory-8b` | General reminder to reconsider available evidence | `make -s build-v3-memory-8b` |
| [C](v3_memory_8c.patch) | `v3-memory-8c` | Reminder to check the scope of negative conclusions | `make -s build-v3-memory-8c` |
| [D](v3_memory_8d.patch) | `v3-memory-8d` | [One optional pending question](v3_question.py) within an attempt | `make -s build-v3-memory-8d` |

## Build and test offline

Use Python 3.12 with the [repository dependencies](../../../requirements.txt) installed and Git available. Run the following from the repository root. The checks use synthetic boards and scripted replies. No account, model, game download or private history is needed.

```sh
V=research/level_brief_v1/memory8
PY="$(python -c 'import sys; print(sys.executable)')"
"$PY" -B "$V/check.py"
TREE=$("$PY" -B "$V/prepare.py" D)
(cd "$TREE" && "$PY" -B -m research.level_brief_v1.alternative_runs play --help)
```

Substitute `A`, `B`, `C` or `D` in the build command. The [builder](prepare.py) starts with the verified [Memory.2 sources](../memory2/), applies the Memory.4 patch and then the selected change. It verifies the [runtime hashes](source_hashes.json) and prints a new directory under `.cache/alternatives/`. The build manifest identifies the player. The original repository entry point and historical `--control` option both select earlier players. Use the A build for the control in this comparison.

With the [public game files installed](../../../README.md#running-it), run the following optional offline check. It plays 12 scripted actions per game, audits the event logs and replays the saved replies, checking every request, action and board. Temporary runs are discarded. Add a letter before `--games` to check one player.

```sh
"$PY" -B "$V/check.py" --games
```

## Fresh play

Install and sign in to the Claude CLI as described in [Running it](../../../README.md#running-it). The following command spends subscription quota. Use the directory printed by the desired build and replace `sc25` with any installed public game code.

```sh
(cd "$TREE" && "$PY" -B -m research.level_brief_v1.alternative_runs play sc25 --send)
```

The first event under `$TREE/.cache/claude_arc_runs/` records the run label and code hashes. Fresh play uses Opus 5.5 at high effort. Historical prefix experiments require separate local event logs.

## What the model sees

A can forecast up to three future inputs to a checkpoint. Only the chosen action runs. After a loss and same-level reset, it can review the previous attempt and retain a revised strategy. Each new game starts with no memory of other games.

The other builds each add one instruction at the end of every playable decision, including openings and retries.

| Variant | Exact instruction |
| --- | --- |
| B | Reconsider the evidence already available before choosing your next action. |
| C | Check whether past negative conclusions apply under the current conditions. |
| D | Keep one unresolved question when useful. Choose each action independently. |

B and C keep A's response schema. D adds an optional `pending_question` object. Its test is a suggestion. It cannot execute moves, block a change of plan, or create a rule.

| Operation | Fields | Effect after an acknowledged action |
| --- | --- | --- |
| Omit the object | None | Retain the current question across route and hypothesis changes. |
| `open` | `question`, `test`, `expect` | Open a question when the slot is empty. |
| `revise` | `test`, `expect` | Change how to investigate it while keeping the original question. |
| `resolve` | `reason`, `basis` | State the answer, cite earlier observations and clear the slot. |
| `drop` | `reason` | Explain why the question is no longer useful and clear it. |

The model supplies the operation as `op`. Each text field allows 160 characters. The optional `basis` lists up to four distinct earlier transition IDs from this attempt. Resolving requires at least one. A revision keeps citations by omission or clears them with an empty list. The controller checks that the transitions exist. The model judges their relevance.

The next request carries `evidence.pending_question` with the observation IDs at opening and latest revision. A rejected reply cannot commit an update. A malformed edit or second open leaves the existing entry intact. A loss, win, reset or level change clears it. Closed questions stay out of future prompts. The answer or reason remains in the logged reply.

## What the comparison can establish

The instructions each contain ten words and 75 characters. B and C add 78 serialized message characters each. D adds 550 characters to the empty-slot message and 1,402 characters to the response schema, plus variable text when the question is present. Actual token use can differ. D tests the whole interaction, including extra guidance and output cost.

All 25 public games are development data. Scripted replay checks correctness and persistence only. No comparative performance claim follows from these tests. To evaluate generalization, keep the variants fixed and repeat matched trials on independently selected unfamiliar families. Count all starts, including non-use, interruptions and failures. Compare completion, actions and token use and repeat the comparison without the strongest family.
