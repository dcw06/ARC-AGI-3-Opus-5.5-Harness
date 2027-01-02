# ARC-AGI-3 Opus 5.5 Harness

This harness lets Claude Opus 5.5 play the 25 public [ARC-AGI-3](https://arcprize.org) games and remember what it learns. The model works out each game's rules from play. Its memory carries across levels and resets within a game, and every new game starts with empty memory.

**Best result: [98.10% on the official ARC scorecard](https://arcprize.org/scorecards/07aad902-4790-486c-bdb2-a117b81e0dba).** It won 24 of 25 games and cleared 181 of 183 levels in 7,701 actions.

**[Results](#results)** · **[How it works](#how-it-works)** · **[Running it](#running-it)** · **[Where to find things](#where-to-find-things)** · **[Paper](paper/Dai_Layered_Memory_for_ARC-AGI-3_Agents.pdf)**

## Results

Each row is one run of all 25 games, 183 levels in total, with Opus 5.5 at high effort. Player names link to details and scores link to ARC's scorecards.

| Player | Date | ARC score | Games won | Levels | Actions |
|---|---|---:|---:|---:|---:|
| **[Memory.2.2](reports/level_brief_v1/memory2_2_final_20270102/README.md)** · one conversation per level | Jan&nbsp;2,&nbsp;2027 | **[98.10%](https://arcprize.org/scorecards/07aad902-4790-486c-bdb2-a117b81e0dba)** | 24 | 181 | 7,701 |
| [Memory.2](reports/level_brief_v1/memory2_final_20261227/README.md) · ranks which rules to keep | Dec&nbsp;27,&nbsp;2026 | [95.66%](https://arcprize.org/scorecards/69c5e2f3-903f-45d3-bcc9-250a9c99bb9a) | 23 | 181 | 10,136 |
| [V5](research/level_brief_v1/evidence_v5/README.md) · rechecks remembered rules | Dec&nbsp;20,&nbsp;2026 | [94.26%](https://arcprize.org/scorecards/22ba674f-49f3-46be-8283-83d1b4948e9d) | 21 | 177 | 9,845 |
| [16-rule player](reports/level_brief_v1/local_16rules_20261217/README.md) · tests its rules, keeps 16 | Dec&nbsp;18,&nbsp;2026 | [94.01%](https://arcprize.org/scorecards/31de0c83-5db9-4ab9-8b3c-f098aaab1d69) | 23 | 181 | 10,951 |
| [Layered player](reports/level_brief_v1/november_2026/README.md) · four memory layers | Nov&nbsp;23,&nbsp;2026 | [85.37%](https://arcprize.org/scorecards/96932ddf-ab6a-4354-94b2-9644447dae14) | 17 | 166 | 10,686 |
| [Baseline](reports/level_brief_v1/november_2026/README.md) · no memory layers | Nov&nbsp;21,&nbsp;2026 | [46.20%](https://arcprize.org/scorecards/0f882c2e-0451-41bd-86c5-211a54785c56) | 7 | 125 | 16,560 |

**Read these with care**

- **Public games only.** They informed development, so the scores do not show how the harness does on unseen games.
- **One run per player.** Small gaps between rows can be chance.
- **Action limits differ a little.** Memory.2's card includes 50 extra actions on SU15. At the original limits it scored 94.51%. V5 was stopped early on two games.
- **Recorded play.** The games ran on local copies. ARC's server then scored the recorded actions, without a model.

### What Memory.2.2 changed

In Memory.2 every move was a separate request. Memory.2.2 plays each level as one conversation, so the model still sees its own reasoning and every earlier board of the level.

- **Against Memory.2:** 11% fewer moves per level (range 2.8% to 18.5%) and 36% lower cost at list prices.
- **Against V5:** no detectable difference in moves per level.
- **Points lost:** BP35 (62%), TN36 (94%) and SC25 (96%). All other games scored 100%.

[Full results and limits](reports/level_brief_v1/memory2_2_final_20270102/README.md)

## How it works

On every turn:

1. The harness sends the model the current board as text, along with recent moves and saved notes.
2. The model returns one action and any changes to its notes.
3. The harness checks that the action is legal, plays it and records what changed.

Every player except the baseline keeps four kinds of memory:

| Memory | What it holds |
|---|---|
| Lessons after a game over | What ended the attempt, stated as a general lesson |
| Lessons after an action that changed nothing | Why it had no effect. The model checks later actions against these. |
| Object ledger | The things on the board, grouped by look, and what happened at each |
| Rules and a level brief | Rules the model has confirmed, and a short plan at the start of each level |

The model writes its lessons, rules and plans from its own play. The harness does not check them against a game's real rules. [More detail on the four layers](reports/level_brief_v1/november_2026/README.md#how-the-original-harness-works)

## Running it

You need Python 3.12, Git and the packages in [requirements.txt](requirements.txt). Run everything from the repository root.

**1. Check the code.** This needs no model, account or game files.

```sh
python -m unittest discover -s tests -t .
python -B research/level_brief_v1/memory2_2/check.py
```

Tests that need private run logs are skipped.

**2. Add the games.** Put the public game files under `environment_files/<game>/<version>/<game>.py`, the layout the ARC toolkit downloads.

**3. Play a game with the best player.** Install the Claude Code CLI and sign in to a Claude subscription. The last command uses that subscription's quota. Replace `sc25` with any public game code.

```sh
PY="$(python -c 'import sys; print(sys.executable)')"
TREE=$("$PY" -B research/level_brief_v1/memory2_2/prepare.py)
(cd "$TREE" && "$PY" -B -m research.level_brief_v1.alternative_runs play sc25 --keep-reasoning --send)
```

The run is saved under `$TREE/.cache/claude_arc_runs/`. Each player's page has its own commands. Sending a scorecard to ARC also needs an API key in `.env` as `ARC_API_KEY=...`.

## Where to find things

| To see | Go to |
|---|---|
| The paper, its source and data | [PDF](paper/Dai_Layered_Memory_for_ARC-AGI-3_Agents.pdf) · [paper/](paper/) |
| Memory.2.2 | [Results](reports/level_brief_v1/memory2_2_final_20270102/README.md) · [Build and run](research/level_brief_v1/memory2_2/README.md) · [Recorded moves](reports/level_brief_v1/memory2_2_final_20270102/actions.json) · [Tokens and cost](reports/level_brief_v1/memory2_2_final_20270102/usage.csv) |
| Memory.2 | [Results and failure analysis](reports/level_brief_v1/memory2_final_20261227/README.md) · [Build and run](research/level_brief_v1/memory2/README.md) |
| V5 | [How it works, three test games and commands](research/level_brief_v1/evidence_v5/README.md) |
| 16-rule player | [Scores by game and command](reports/level_brief_v1/local_16rules_20261217/README.md) |
| Memory layers on and off | [November comparison, game by game](reports/level_brief_v1/november_2026/README.md) |
| Four experimental players, no scores yet | [Memory.8 A to D](research/level_brief_v1/memory8/README.md) |
| A game move by move | Replay pages, such as [SC25](reports/level_brief_v1/sc25_v5_20261218/replay.html) and [CD82](reports/level_brief_v1/cd82_v5_20261219/replay.html). Download the file and open it in a browser. |

<details>
<summary><b>Folders in this repository</b></summary>

| Folder | Contents |
|---|---|
| `research/claude_arc_v1/` | The harness: prompt and layers (`policy.py`, `things.py`), controller (`run.py`), Claude Code backend (`backends.py`), configuration and audit |
| `research/level_brief_v1/` | The later players, the whole-game runner, checks, results and scorecard replay |
| `research/baseline_continue_v1/` | The baseline's runner and its scorecard replay |
| `research/action_waste_v1/` | No-effect lessons study, local game adapter and replay page builder |
| `research/memory_fix_v1/` | Game-over lessons study |
| `research/object_ledger_v1/` | Object ledger study |
| `research/recovery_v1/` | Recovery study, stopped with a negative result |
| `reports/` | Plans written before each test, results, scorecard records and replay pages |
| `config/` | The configuration every run used |
| `tests/` | The harness tests |
| `agent/` | The interface the harness imports: actions, observations and the ARC adapter |
| `paper/` | The paper: PDF, LaTeX source, data and scripts that recompute its numbers |

</details>

**Not included:** the raw run logs, which are large and stay local, and the parent project's own agent.

## License

Apache License 2.0. The ARC-AGI-3 games belong to the ARC Prize Foundation and are not included.
