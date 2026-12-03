# The fresh look: tests made after the paper

These tests were made between 30 November and 2 December 2026, after the results in the paper. They ask one
question: when a level has run long, does it help to let the agent look at the whole level again without its own
notes?

The short answer is that no version of the idea did better than the unchanged harness by the rule fixed before
each test. The fresh look is not part of the harness. Its switch was off in every run reported in the paper, and
its code is not in this repository.

## The sixteen positions

All tests start from the same 16 moments. Each is a point where a whole-game run had spent, on one level, the
larger of 100 actions and 1.5 times the human count. Nine come from the scored run (the 85.37 scorecard). Seven
come from a second run of the same harness, which was played to see how much two runs differ; that run's own
results are not in this repository.

A run from a position first repeats the saved game up to that moment with no model call, so the agent has the same
notes it had then. It then plays on until the level is completed or 100 more actions have been used.

## 1. One call at each position (`solve_test/`)

At each position the model was asked once for the whole list of actions that completes the level. Three inputs
were compared, three trials each: the request the agent had at that moment (`as_now`), the whole record of the
level with the agent's notes (`whole_level`), and the whole record without the notes (`whole_level_no_notes`).
Every list was played on a local copy of the game.

| Input | Trials solved, of 42 on the 14 counted positions |
|---|---|
| What the agent saw at the time | 8 |
| The whole level, with its notes | 11 |
| The whole level, without its notes | 17 |

Both planned comparisons read "no detectable difference". Two positions the test was designed from are given
apart in `results.json`. A fourth input, the whole level at maximum effort, was stopped because none of its calls
came back; `deviation.md` says what happened and why the verdict printed for it means nothing.

## 2. The fresh look in play (`fresh_look/`)

Three forms were played from the positions, one run a position:

- **First fresh look.** After the level has run long, the agent gets one turn with the whole level and none of its
  notes, and writes the list of actions that should complete the level. The controller plays the list, then
  ordinary turns go on.
- **Looks one after another.** Each look says what has never been tried, whether to restart the level, and writes
  a short list. When a list ends without completing the level, the next look comes at once.
- **Looks with turns in between.** As the second form, with 40 ordinary turns of the agent after every list.

Actions needed to complete the level from the position ("no": not completed in 100 actions):

| Position | From | Unchanged harness | First fresh look | Looks one after another | Looks with turns in between |
|---|---|---|---|---|---|
| ka59 L6 | second run | 53 | 70 | 82 | 76 |
| lf52 L6 | scored run | no | no | no | no |
| lf52 L9 | second run | no | no | no | no |
| ls20 L5 | scored run | 31 | 33 | 33 | 33 |
| ls20 L7 | scored run | no | no | no | no |
| sc25 L4 | scored run | no | no | 50 | no |
| sc25 L1 | second run | no | no | 19 | 71 |
| sk48 L4 | second run | no | no | 80 | no |
| sp80 L4 | scored run | 43 | 37 | 55 | 42 |
| su15 L5 | scored run | 51 | 58 | 46 | 7 |
| tn36 L1 | scored run | 10 | 3 | 30 | 3 |
| tn36 L7 | scored run | no | 59 | no | no |
| tr87 L2 | second run | 17 | 26 | no | no |
| tr87 L3 | second run | no | 6 | no | no |
| wa30 L7 | scored run | no | no | 100 | 98 |
| wa30 L7 | second run | no | no | 100 | no |

Levels completed, of 16: unchanged harness 6, first fresh look 8, looks one after another 10, looks with turns in
between 7.

| Batch | What was played | Result by the rule fixed before it |
|---|---|---|
| `20261130T080423Z` | First fresh look and unchanged harness, all 16 positions | 8 against 6 on the 14 counted positions: "no detectable difference" |
| `20261130T185933Z` | Looks one after another, the 8 positions neither side had completed | 5 of 8: "better", but this form was written from these eight positions |
| `20261130T200859Z` | Looks one after another, the other 8 positions | 5 of 8, against 8 and 6: "no detectable difference", and more actions where both completed |
| `20261201T085305Z` | Looks with turns in between, all 16 positions | 7 of 16, against 10, 8 and 6: "no detectable difference" against each |

Many looks never came back. A look is a long call, and the model's safety filter stopped a large share of them:
41 of 62 in the third batch and 24 of 46 in the fourth. At tn36 level 7, tr87 level 2 and tr87 level 3 every look
of the fourth batch was refused, so those runs were ordinary play. A refused look is passed over and play goes on;
no request was reworded to get a look through.

## 3. Whole games (`whole_cycles/`)

Four games (lf52, sk48, tr87, sc25) were then started from their first action with the looks one after another.
The runs were stopped on 2 December with three games unfinished, so the rule fixed before them gives no reading.
`stopped-20261201T184611Z.json` holds each game where it stood, beside the scored run:

| Game | State | Levels | Actions | Scored run |
|---|---|---|---|---|
| sc25 | ended at its cap | 4 of 6 | 350 | 3 of 6 in 350 |
| lf52 | stopped | 5 of 10 | 952 | 5 of 10 in 1,350 |
| sk48 | stopped | 4 of 8 | 285 | 8 of 8 in 494 |
| tr87 | stopped | 1 of 6 | 242 | 4 of 6 in 259 |

On lf52 level 6, 49 looks were made and 463 actions were played from their lists without completing the level.
On tr87 level 2, 11 of 12 looks were refused.

## How to read this

- Every position was used to design one form or another, so a level completed here is no evidence for other levels.
- Each side has one run a position. Two runs of the same harness differ a lot on a single game, so a difference at
  one position may be chance.
- The rule for each batch was written before its first call and is in its plan file, with the hashes of the code
  that was run.

## What is not here

- The code of the fresh look and of these tests. The harness in this repository is the one the paper describes.
- The results of the second run of the harness. The plans and summaries name it where a position starts from one
  of its saved games, and say how that run did on the level.
- The raw run logs and the replay pages.
