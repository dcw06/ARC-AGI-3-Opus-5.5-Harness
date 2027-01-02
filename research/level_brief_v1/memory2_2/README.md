# Memory.2.2 · One conversation per level

Does the player do better when it can still see its own earlier reasoning? In [Memory.2](../memory2/) every move is a separate call. The model sees the board, recent moves and its written notes, but its earlier thinking is gone. Memory.2.2 adds a switch, `--keep-reasoning`, that plays each level as one conversation. Notes, lessons, rules and action limits are those of Memory.2.

**Result, January 2, 2027.** In one run of the 25 public games with the switch on, it took 11% fewer moves per level than Memory.2 (range 2.8% to 18.5%) and scored 98.10% on the [official ARC scorecard](https://arcprize.org/scorecards/07aad902-4790-486c-bdb2-a117b81e0dba), against 94.51% for Memory.2 at the same move limits. It did worse on three games, and it did not take detectably fewer moves than V5, an earlier player with a fresh call for every move. [Full results and limits](../../../reports/level_brief_v1/memory2_2_final_20270102/README.md). The switch is off by default. Turn it on to reproduce this result.

## What changes

| Part | Without the switch | With `--keep-reasoning` |
| --- | --- | --- |
| Run label | `v3-memory-2.2` | `v3-memory-2.2-reasoning` |
| First move of a level | Full request | Full request |
| Later moves | Full request, new call | Only what is new or changed, same conversation |
| Earlier reasoning | Not available | Stays in the conversation |
| [Reply limits](v3_reply_limit.py) | 240 seconds, then 10 and 15 minutes | Same |

The player builds the same full request every move. [The conversation backend](v3_conversation.py) works out what differs from the previous one and sends that. It names any part that no longer applies. A new conversation opens with the full request when

- a level begins,
- a call brings no reply,
- the conversation has passed 800,000 tokens, or
- the Claude CLI has shortened the conversation by itself.

The reply limits apply with or without the switch. A game starts at 240 seconds per reply. The first reply lost to the limit raises it to 10 minutes and the second to 15 minutes for the rest of the game. Other errors leave it alone, and the model is never told about it. Without the switch, this is the only difference from Memory.2.

## Build and test offline

Use Python 3.12 with the [repository dependencies](../../../requirements.txt) and Git. Run the following from the repository root.

```sh
V=research/level_brief_v1/memory2_2
PY="$(python -c 'import sys; print(sys.executable)')"
"$PY" -B "$V/check.py"
TREE=$("$PY" -B "$V/prepare.py")
(cd "$TREE" && "$PY" -B -m research.level_brief_v1.alternative_runs play --help)
```

The [check](check.py) plays a made-up game through the real runner with a stand-in for the Claude CLI. It needs no account, model, game files or saved logs. It tests that

- the full requests and actions are the same with and without the switch,
- every full request can be rebuilt from the changes that were sent,
- new conversations start only in the four cases above, and
- the reply limits rise only after lost replies.

The [builder](prepare.py) starts from the verified Memory.2 sources, applies the [reply-limit](v3_memory_2_1.patch) and [conversation](v3_memory_2_2.patch) patches, checks the [source hashes](source_hashes.json) and prints a new directory under `.cache/alternatives/`. The hashes match the player used in all 25 runs.

## Fresh play

Install and sign in to the Claude CLI and add the public game files as described in [Running it](../../../README.md#running-it). The following command spends subscription quota. Replace `sc25` with any public game code.

```sh
(cd "$TREE" && "$PY" -B -m research.level_brief_v1.alternative_runs play sc25 --keep-reasoning --send)
```

Fresh play uses Opus 5.5 at high effort. The 25 published runs used Claude Code 2.1.318. Each run writes `$TREE/.cache/claude_arc_runs/<run>/events.jsonl`, which holds the full request for every move, the text really sent, the conversation id and its size. With the switch on, the Claude CLI also saves each conversation under `~/.claude/projects`. In these logs `notional_cost_usd` is a running total for each conversation, so add up the last value of each one.
