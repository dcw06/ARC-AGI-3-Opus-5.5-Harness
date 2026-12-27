# V3 Memory.2

[25-game review](../../../reports/level_brief_v1/memory2_final_20261227/) · [ARC scorecard](https://arcprize.org/scorecards/69c5e2f3-903f-45d3-bcc9-250a9c99bb9a)

Memory.2 keeps up to 16 rules within a game. It ranks older entries for replacement using their evidence, overlap, use in recent reasoning and relevance to the current level. Recent claims, evidence of a level clear and active dependencies receive protection. The model can revise a supported interpretation by citing an earlier observation and a distinct later transition. Exact cell comparisons remain available for claims about pixel changes. Proposed changes take effect only after the action is acknowledged.

The [seven policy modules](policy/) come from the evaluated build. The [builder](prepare.py) stages the shared baseline from this repository, overlays those modules and checks the [16 runtime file hashes](source_hashes.json) recorded with the run. It leaves the original player and the paper experiments intact. No private Git history is needed.

## Offline verification

Use Python 3.12 with the repository's [dependencies](../../../requirements.txt). From the repository root, run

```sh
V=research/level_brief_v1/memory2
R=reports/level_brief_v1/memory2_final_20261227
python -B "$V/check.py" -v
python -B "$R/verify.py"
```

The first command tests memory protection, replacement and revision. The second checks the archived actions against level counts, scores and aggregate token records. Neither requires Claude, credentials or a network connection.

To replay the actions against the public games, install the game files in `environment_files/<game>/<version>/<game>.py` as described in the [setup instructions](../../../README.md#running-it). Use the versions in [scores.csv](../../../reports/level_brief_v1/memory2_final_20261227/scores.csv).

```sh
python -B "$R/verify.py" --replay
```

This checks the opening, every final board, state and level count. A separate count tracks differences in full observation hashes because intermediate animation frames can vary. The online ARC replay matched all 10,136 full observations.

## Fresh play

Install and sign in to the Claude CLI. The following creates an isolated tree under `.cache/alternatives` and displays the game runner's options.

```sh
PY="$(python -c 'import sys; print(sys.executable)')"
TREE=$("$PY" -B research/level_brief_v1/memory2/prepare.py)
(cd "$TREE" && "$PY" -B -m research.level_brief_v1.alternative_runs play --help)
```

Only run the following command if you intend to use Claude subscription quota. Replace `sc25` with any of the 25 public game codes.

```sh
(cd "$TREE" && "$PY" -B -m research.level_brief_v1.alternative_runs play sc25 --send)
```

Fresh games use Opus 5.5 at high effort. The first event in `$TREE/.cache/claude_arc_runs/<run>/events.jsonl` identifies the arm as `v3-memory-2`. A fresh run can produce different actions. Historical prefix experiments require local event logs, which are excluded here.

The archived replay used SU15 through action 450 and BP35 through action 673. Fresh play defaults to 400 and 700 respectively. For those snapshot limits use `play su15 --from-opening --level 1 --through-level 9 --actions 450 --send` or `play bp35 --actions 673 --send` in place of `play sc25 --send`. The original runs included manual continuations and longer per-request timeouts on some games. The published action replay is the way to reproduce the scored trajectory without model calls.
