# ARC-AGI-3 Opus 5.5 Harness

This harness plays the 25 public [ARC-AGI-3](https://arcprize.org) games with Claude Opus 5.5.
The model chooses actions from board observations and the evidence it collects during play.
Its memory carries across levels and resets within a game. Each new game starts with empty memory.

## Memory.2.2 · One conversation per level

[**98.10% ARC scorecard**](https://arcprize.org/scorecards/07aad902-4790-486c-bdb2-a117b81e0dba) · [Results and limits](reports/level_brief_v1/memory2_2_final_20270102/) · [Build and run](research/level_brief_v1/memory2_2/README.md) · [Tokens and cost](reports/level_brief_v1/memory2_2_final_20270102/usage.csv)

With one conversation per level, Memory.2.2 won 24 of 25 public games and cleared 181 of 183 levels in 7,701 moves, using Opus 5.5 at high effort. Memory.2 scored 94.51% at the same move limits, in 10,113 moves. Memory.2.2 took 11% fewer moves per level (range 2.8% to 18.5%) and cost 36% less at list prices. Against V5, an earlier player with a fresh call for every move, there is no detectable difference in moves. All 7,701 moves matched in ARC replay. This is one run on the development games. The score gap alone could be chance, so the comparison rests on moves per level.

[Build and check Memory.2.2](research/level_brief_v1/memory2_2/README.md) with Python 3.12 and Git. It is Memory.2 with longer reply limits after a timeout and an optional switch, `--keep-reasoning`, that plays each level as one conversation, so the model still sees its own reasoning and every earlier board of the level. The switch is off by default. Run `python -B research/level_brief_v1/memory2_2/check.py` for offline checks without game files or a model.

## Memory.8 · Four experimental players

[Build and check A, B, C and D](research/level_brief_v1/memory8/README.md) with Python 3.12 and Git. A is the unchanged Memory.4 control with short routes and retry plans. B adds a general evidence reminder, C asks whether earlier negative conclusions still apply, and D can retain one unresolved question across route changes. Each player builds separately. Run `python -B research/level_brief_v1/memory8/check.py` for offline checks without game files or a model.

These are experimental builds. The published scores below belong to earlier players.

## V3 Memory.2 · December 27, 2026

[**95.66% ARC scorecard**](https://arcprize.org/scorecards/69c5e2f3-903f-45d3-bcc9-250a9c99bb9a) · [Run Memory.2](research/level_brief_v1/memory2/) · [Results and failure analysis](reports/level_brief_v1/memory2_final_20261227/) · [Token usage](reports/level_brief_v1/memory2_final_20261227/usage.csv)

Memory.2 won 23 of 25 public games and cleared 181 of 183 levels using Opus 5.5 at high effort. All 10,136 actions matched in ARC replay. The snapshot includes SU15 through action 450 and BP35 through action 673. With the original 400 and 700 action limits, the local score is 94.51%. The snapshot used 235.60 million reported tokens, 8.15% fewer than the 46.20% November baseline. This is a development-set result.

## Research paper · December 19, 2026

[Read the revised paper](paper/Dai_Layered_Memory_for_ARC-AGI-3_Agents.pdf) · [Source, data and offline checks](paper/) · [94.01% ARC replay](https://arcprize.org/scorecards/31de0c83-5db9-4ab9-8b3c-f098aaab1d69)

The 16-rule harness won 23 of 25 public games. The paper reports the 94.01% full run and a 93.01% calculation using the earlier WA30 cap. It describes V5 separately, with an offline review of those decisions and fresh trials on selected games.

## V5 decision checks

[V5](research/level_brief_v1/evidence_v5/README.md) asks the player to check whether a remembered
rule fits the current board. It can show earlier counterexamples, compare outcomes of similar inputs
and recall observations that did not fit in the 16 rule slots. Each game starts with a fresh history.

Three fresh runs with Opus 5.5 at high effort reached the local score cap. Follow the links for the results by level.

| Game | Earlier 16-rule actions | V3 actions | V5 actions | V5 levels | V5 local score |
| --- | ---: | ---: | ---: | ---: | ---: |
| [SC25](reports/level_brief_v1/sc25_v5_20261218/README.md) | 263 | 350, capped on level 5 | 244 | 6/6 | 100.00 |
| [CD82](reports/level_brief_v1/cd82_v5_20261219/README.md) | 147 | 104 | 91 | 6/6 | 100.00 |
| [TN36](paper/data/december/tn36.json) | 349 | No trial | 208 | 7/7 | 100.00 |

The [SC25 replay](reports/level_brief_v1/sc25_v5_20261218/replay.html) shows how the player used a distant shot and learned to match a jump to the piece size. In the [CD82 replay](reports/level_brief_v1/cd82_v5_20261219/replay.html), the player reused stamp positions across levels. On TN36, V5 took 40 more actions on level 6 and 160 fewer on level 7 than the earlier 16-rule run. All three games informed development. These trials cannot establish performance on unseen games.

The [offline evaluation](reports/level_brief_v1/evidence_v5_20261218/README.md) measures what information
was available before recorded actions. It covers 10,921 decisions and 30 resets from the previous
25-game run. Its score belongs to that earlier player. The [stall analysis](reports/level_brief_v1/stalls_20261218/README.md),
[rule review](reports/level_brief_v1/rule_gaps_20261218/README.md) and
[V4 comparison](reports/level_brief_v1/stuck_v4_20261218/README.md) explain what prompted these changes.

### Run V5

Use Python 3.12 with the [project dependencies](requirements.txt) and Git installed. The standalone
builder checks the source files against the [baseline manifest](research/level_brief_v1/evidence_v3/base_files.json),
applies the three variants in order and prints the path to an isolated build. These checks run offline.

```sh
PY="$(python -c 'import sys; print(sys.executable)')"
V=research/level_brief_v1/evidence_v5
"$PY" -B "$V/check.py" -v
"$PY" -B reports/level_brief_v1/evidence_v5_20261218/regression.py
TREE=$("$PY" -B "$V/prepare.py")
(cd "$TREE" && "$PY" -B -m research.level_brief_v1.alternative_runs play --help)
```

For a fresh game, install the [game files and Claude CLI](#running-it) and use the same shell.
The following command spends subscription quota. Substitute any public game ID for `sc25`.

```sh
(cd "$TREE" && "$PY" -B -m research.level_brief_v1.alternative_runs play sc25 --send)
```

The runner writes to `$TREE/.cache/claude_arc_runs/`. The first event identifies the variant as
`evidence-v5`. Running the original command from the repository root still selects the previous player.

## December 2026 full evaluation

The 16-rule harness scored **94.01% locally and in ARC action replay**. It solved **23 of 25 games** and completed
**181 of 183 levels** in 10,951 actions. Only BP35 level 9 and LS20 level 7 remained unsolved.

The [baseline runner](research/level_brief_v1/alternative_runs.py) keeps up to 16 rules.
It remembers how objects responded under different conditions, tracks unfinished experiments
and checks proposed rule changes against earlier observations. Some public games informed
these changes, so this is a development-set result.

- [Local scores and action budgets by game](reports/level_brief_v1/local_16rules_20261217/README.md)
- [Per-level results, human baselines and source hashes](reports/level_brief_v1/local_16rules_20261217/results.json)
- [Recorded actions and observation hashes](reports/level_brief_v1/data/recorded_actions_16rules_20261218.json)
- [ARC scorecard for the recorded actions](https://arcprize.org/scorecards/31de0c83-5db9-4ab9-8b3c-f098aaab1d69)

## November comparison

The tables below compare the November baseline (**46.20%**) with the original layered harness (**85.37%**) under the same per-game caps. The [November evidence archive](https://github.com/dcw06/ARC-AGI-3-Opus-5.5-Harness/tree/17d00cfdef7944dda9fd9388efa49fccce4877aa) preserves that experiment.

| | Baseline | With the layers |
|---|---|---|
| Official score | 46.20 | 85.37 |
| Levels completed | 125 of 183 | 166 of 183 |
| Games won | 7 of 25 | 17 of 25 |
| Actions used | 16,560 | 10,686 |
| Tokens, input and output | 256.5M | 228.3M |

- Baseline scorecard: https://arcprize.org/scorecards/0f882c2e-0451-41bd-86c5-211a54785c56
- Layered scorecard: https://arcprize.org/scorecards/96932ddf-ab6a-4354-94b2-9644447dae14

The layered runs used 35.5% fewer actions and 11.0% fewer tokens in total. Each action costs more with the layers
(about 42% more input), but far fewer actions are needed. Token counts leave out calls that were cut off at the
time limit, which report no usage.

Scores are ARC's own (competition mode). The games were played on local copies of the public game files, and each
scorecard was then made by sending the recorded actions to the ARC service, with no model call. All final boards matched. In the November layered replay, 25 LF52 actions differed in intermediate animation frames.

### Per game

| Game | Baseline: levels | Baseline: actions | Baseline: score | Layers: levels | Layers: actions | Layers: score | How the layered run ended |
|---|---|---|---|---|---|---|---|
| ar25 | 8 of 8 | 393 | 100.0 | 8 of 8 | 263 | 100.0 | won |
| bp35 | 4 of 9 | 700 | 3.6 | 8 of 9 | 397 | 80.0 | halted on slow model calls |
| cd82 | 2 of 6 | 200 | 14.3 | 6 of 6 | 112 | 100.0 | won |
| cn04 | 4 of 6 | 800 | 47.6 | 6 of 6 | 303 | 100.0 | won |
| dc22 | 4 of 6 | 1,250 | 40.3 | 6 of 6 | 619 | 100.0 | won |
| ft09 | 6 of 6 | 75 | 100.0 | 6 of 6 | 75 | 100.0 | won |
| g50t | 2 of 7 | 900 | 10.7 | 7 of 7 | 359 | 100.0 | won |
| ka59 | 3 of 7 | 750 | 10.2 | 7 of 7 | 508 | 100.0 | won |
| lf52 | 4 of 10 | 1,350 | 8.5 | 5 of 10 | 1,350 | 27.3 | action cap |
| lp85 | 8 of 8 | 124 | 100.0 | 8 of 8 | 107 | 100.0 | won |
| ls20 | 2 of 7 | 800 | 10.7 | 6 of 7 | 800 | 70.9 | action cap |
| m0r0 | 2 of 6 | 1,150 | 14.3 | 6 of 6 | 260 | 100.0 | won |
| r11l | 6 of 6 | 159 | 92.3 | 6 of 6 | 92 | 100.0 | won |
| re86 | 6 of 8 | 1,300 | 58.3 | 8 of 8 | 655 | 100.0 | won |
| s5i5 | 8 of 8 | 486 | 85.3 | 6 of 8 | 201 | 58.3 | halted on slow model calls |
| sb26 | 8 of 8 | 127 | 100.0 | 8 of 8 | 125 | 100.0 | won |
| sc25 | 3 of 6 | 350 | 27.1 | 3 of 6 | 350 | 28.6 | action cap |
| sk48 | 4 of 8 | 1,100 | 15.9 | 8 of 8 | 494 | 100.0 | won |
| sp80 | 4 of 6 | 550 | 47.6 | 6 of 6 | 447 | 99.2 | won |
| su15 | 7 of 9 | 400 | 45.9 | 9 of 9 | 291 | 94.7 | won |
| tn36 | 4 of 7 | 350 | 19.1 | 6 of 7 | 350 | 75.0 | action cap |
| tr87 | 4 of 6 | 450 | 27.1 | 4 of 6 | 259 | 47.6 | halted on slow model calls |
| tu93 | 8 of 9 | 500 | 62.2 | 9 of 9 | 200 | 100.0 | won |
| vc33 | 7 of 7 | 446 | 72.3 | 7 of 7 | 219 | 100.0 | won |
| wa30 | 7 of 9 | 1,850 | 41.4 | 7 of 9 | 1,850 | 52.7 | action cap |

Every game score in this table equals the one on the official scorecard. Two earlier scorecards were taken on 22 November 2026 while games were still playing (82.56 and 84.14); their records are in `reports/level_brief_v1/data/`.

Three games halted before their cap because the model's reply to one turn kept running past the harness's
time limit (tr87, bp35, s5i5). They are counted where they stopped. s5i5 is the one game that did worse than
the baseline, which had won it.

## How the original harness works

**Baseline.** Every turn the model receives the board as text, the last eight transitions, and up to eight
hypotheses it wrote itself. It returns one action and its updated hypotheses as JSON. The harness checks that the
action is legal and sends it. Nothing is kept between games.

**The four layers.** Each is a switch in the configuration and all are off in the baseline.

| Layer | Switch | What it adds |
|---|---|---|
| Lessons after a game over | `game_over_lessons` | After a game over the model writes a general lesson. It stays in every later request. |
| Lessons after an action that changed nothing | `no_effect_lessons`, `lesson_check` | When an action leaves the board as it was, the model explains why within a few turns, keeps the lesson, and checks each later action against its lessons. |
| Object ledger | `object_ledger` | The harness lists the things on the board, grouped by look, with what has happened at each. The model notes what a look does and says which thing it is going for. |
| Kept rules and a level brief | `level_brief` | Up to 12 rules the model records as confirmed are kept for the whole game. On the first turn of each new level it is shown the board that completed the level before and writes a short brief: what completed it, what is different now, why, and what to try first. |

Everything in these layers is written by the model from its own play, or derived by the harness from the boards.
None of it is checked against the game's real rules.

## How the November comparison was made

- All 25 public games, the same per-game cap table on both sides, the same
  model and harness code, one run per game.
- The baseline is the harness with every layer off. The layered runs start each game from its first action.
- A game that was interrupted (usage limit, slow calls, lost connection) continues from its own saved replies:
  each rebuilt request must equal the saved one before the model is asked again. No game was played again because
  of its result.

Limits to keep in mind:

- These are the public games, and there is no hidden test set. Eight games were used to design or tune layers, or
  had their replays studied (bp35, cd82, g50t, ls20, tr87, s5i5, su15, vc33); baseline summaries from all 25 informed development.
- One run per game on each side, on different days, so a difference in a single game may be chance.
- The comparison is all four layers together against none. It does not show what each layer contributes. The level
  brief package was tested separately on 16 games, mostly from saved positions, with mixed results
  (`reports/level_brief_v1/results-*.json`).
- About 4% of replies (461 of 11,111) were sent back and asked again because the 12-rule list was full, and slow
  replies halted three games. Both are costs of the layers. An earlier version of this page said about 6%: that
  count took a reply once for every part of an interrupted game that repeated it
  (`reports/level_brief_v1/whole-log-counts.json` has the corrected counts and how they are made).

## What is in this repository

```
research/claude_arc_v1/         the harness: prompt and layers (policy.py, things.py), controller (run.py),
                                Claude Code backend (backends.py), configuration, audit
research/level_brief_v1/        whole-game runner, checks, results and scorecard replay for the layered runs
research/baseline_continue_v1/  the baseline's runner and its scorecard replay
research/action_waste_v1/       no-effect lessons study, local game adapter, replay page builder
research/memory_fix_v1/         game-over lessons study
research/object_ledger_v1/      object ledger study
research/recovery_v1/           recovery study (stopped; negative result)
reports/                        plans written before each test, results, scorecard records, replay pages
config/                         the configuration every run used
tests/                          the harness tests
agent/                          the small interface the harness imports: actions, observations, ARC adapter
paper/                          the paper: PDF, LaTeX source, data, and scripts that recompute its numbers
```

The replay pages under `reports/` are single HTML files. Download one and open it in a browser to step through a
game action by action, with what the model wrote on each turn.

Useful starting points:

- `reports/level_brief_v1/figures/`: moments from the runs for each layer, with what the model wrote at that
  moment; `panels/` holds each board as an image of its own.
- `reports/level_brief_v1/whole-results-*.json`: results of the whole-game runs.
- `reports/level_brief_v1/whole-plan-*.json`: what was fixed before each set of runs, with code hashes.
- `reports/level_brief_v1/data/`: what the ARC service returned for each scorecard.
- `reports/level_brief_v1/token_usage.json`: token use beside the baseline.
- `reports/level_brief_v1/whole-log-counts.json`: replies, replies sent back and failed calls, counted from the
  run logs.
- `reports/level_brief_v1/game_over_counts.json`: game overs per game in the baseline runs and in the layered
  runs, with how each count is made.
- `reports/level_brief_v1/figures/worked_example_wa30.json`: one game over in the layered wa30 run, the lesson
  the model wrote from it, and the next request with the model's check, word for word.
- `reports/memory_fix_v1/bp35_rule_trace.json`: what the baseline's notes said about the fatal tiles of bp35
  level 2, reply by reply, between its first two game overs.
- `reports/baseline_continue_v1/README.md`: how the baseline was run.
- `reports/logic_test_v1/README.md`: tests after the November comparison of a "fresh look" at levels that run long. No
  version did better than the unchanged harness by the rule fixed before each test; it is not part of the harness.

## Running it

Requirements: Python 3.12, the packages in `requirements.txt`, and the Claude Code CLI signed in to a Claude
subscription (every model call counts against that plan's usage limits). Sending a scorecard also needs an ARC API
key in `.env` as `ARC_API_KEY=...`.

```sh
python -m unittest discover -s tests -t .
```

The tests make no model calls. Checks that depend on private run histories skip when the corresponding
logs are absent. The archived evaluations include aggregate results and public replay pages.

Put the public game files under `environment_files/<game>/<version>/<game>.py` in the layout
the ARC toolkit downloads. To play a fresh game with the earlier 16-rule player, run the following
from the repository root. The `--send` flag enables calls to your Claude subscription.

```sh
python -m research.level_brief_v1.alternative_runs play sc25 --send
```

The original whole-game workflow uses these commands.

```
python research/level_brief_v1/whole_games.py plan <stamp>
python research/level_brief_v1/whole_games.py game <game id> <stamp> --send
python research/level_brief_v1/whole_results.py <out.json> <stamp>
```

`whole_games.py check` and `rehearse` make no model call, but compare against the 6 November run log and so need
that log. `scripts/run_claude_arc_opus55.sh` runs the baseline against the live ARC service.

## What is not here

- The raw run logs (every request and reply). They are large and stay local; the results, plans, scorecard records
  and replay pages are here.
- The parent project's own agent. `agent/` holds only the interface types the harness imports.

## License

Apache License 2.0. The ARC-AGI-3 games belong to the ARC Prize Foundation and are not included.
