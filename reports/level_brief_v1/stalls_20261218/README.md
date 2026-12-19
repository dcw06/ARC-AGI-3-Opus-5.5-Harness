# Where the 16-rule agent got stuck

[Open the offline explorer](explorer.html) · [All 183 levels](levels.csv) · [Review windows and automatic flags](intervals.csv) · [All 10,951 moves](actions.csv)

The December 17–18 run contains **nine major delays and nine shorter stalls**. Eight of the major delays ended in a clear. **LS20 L7** was the one sustained stall that remained unsolved. **BP35 L9** also remained unsolved, with just 17 actions left after the previous levels.

The run includes the final **2,025-action WA30 allowance**. WA30 cleared L8 at game action 1,883 and L9 at 2,017. It contributes one continuous history. The complete local run cleared 181 of 183 levels and solved 23 of 25 games, with a local score of 94.01%. These are public development games.

## The nine largest delays

These levels took 3,606 actions against a combined human reference of 1,366. They account for **2,240 of the 2,402 actions above reference** when counting only positive differences on individual levels. This measure locates expensive levels. It cannot tell us how many actions were avoidable.

The links open the evidence at a useful point. Move numbers start at 1 on each level. The game column gives the full level's cumulative action range, including resets. The observations below group related attempts. The agent also made progress within those ranges.

| Level | Game actions | Used / human | Over | What to inspect, in level moves |
|---|---:|---:|---:|---|
| [WA30 L8](explorer.html#WA30-8/1209) | 528–1,883 | 1,356 / 442 | +914 | Eight attempts expired at 150 moves apiece. The opposing pieces kept pulling blocks out. Attempts 3 and 6 still failed after both disappeared. Attempt 9 cleared in 148 moves. |
| [CN04 L6](explorer.html#CN04-6/100) | 178–697 | 520 / 113 | +407 | The agent kept checking which tabs paired. Moves 100–107 and 115–129 all led to familiar boards. It challenged seven predictions. Two 200-move attempts expired before a new arrangement cleared in 118 moves. |
| [LF52 L9](explorer.html#LF52-9/273) | 634–1,041 | 408 / 164 | +244 | The carrier went back and forth looking for a dock. Recurring stretches include 46–59, 113–162, 175–225 and 255–361. All 62 results at 273–334 were familiar. It returned to moving the board pegs at 362. |
| [BP35 L7](explorer.html#BP35-7/176) | 230–496 | 267 / 86 | +181 | The agent got boxed in around 67–96 and revisited a shaft at 153–204. It used 37 undos. Moves 180, 190 and 200 repeated the same transition. The fifth attempt cleared in 52 moves. |
| [TN36 L7](explorer.html#TN36-7/18) | 130–349 | 220 / 62 | +158 | Sixteen program executions at 18–120 and nine more after the reset produced no lasting board change. The second attempt secured checkpoints at 155 and 203, then cleared at 220 with one game action left. |
| [LS20 L7](explorer.html#LS20-7/197) | 468–800 | 333 / 186 | +147 | Two lives expired at 104 and 205. The target refused entry at 197. Searching for a rotation tile continued through 272. After reset at 273, the agent was cycling the key shape at the cap. |
| [KA59 L6](explorer.html#KA59-6/99) | 231–433 | 203 / 132 | +71 | It repeated timed launches around 25–40 and 48–53. It then judged a plus unreachable and deliberately spent moves 99–123 trying to force a restart, including 22 consecutive down inputs. |
| [SC25 L6](explorer.html#SC25-6/31) | 152–263 | 112 / 50 | +62 | Teleport and growth predictions failed at 30 and 53. After losing at 60, the agent moved into cleared space, grew at 90–93, teleported at 94–96 and reached the goal at 112. |
| [BP35 L8](explorer.html#BP35-8/87) | 497–683 | 187 / 131 | +56 | Four runs ended on spikes at 43, 60, 94 and 130 during ceiling and climbing tests. The last two deaths were planned resets. The fifth attempt cleared in 56 moves. |

### Three places where the distinction matters

* **WA30 L8 was a repeated failure across attempts.** The [eight resets](explorer.html#WA30-8/151) were at 151, 302, 453, 604, 755, 906, 1,057 and 1,208. Only one move repeated the exact visible transition inside its own attempt after removing the meter. The old 1,850 cap fell at L8 move 1,323, already inside the winning attempt. The last opposing piece disappeared at [1,346](explorer.html#WA30-8/1346). The player then gave a helper time to deliver the last block. It needed 33 extra moves to clear L8 and another 134 to finish L9.
* **LF52 L9 was a visible loop.** At [305–334](explorer.html#LF52-9/305) every input, starting board and result matched an earlier transition in that attempt, ignoring the top meter. The matches came from more than one earlier sequence. At 342 the board matched the one after 243, 99 actions earlier. The agent's notes continued to describe a search for new docks or off-screen pegs.
* **BP35 L9 was cut short.** L7 and L8 used 454 actions combined. [L9](explorer.html#BP35-9/5) began at game action 684, lost at level move 5 and reset at 6. Its second attempt had 11 moves. That is insufficient evidence to call L9 a prolonged reasoning stall.

## Nine smaller stalls

These include situations where the agent changed course, retraced a route or found a better explanation before the level became unusually long. The indicated windows are places to inspect, not counts of wasted moves.

| Level | Level moves | Evidence and recovery |
|---|---|---|
| [SU15 L5](explorer.html#SU15-5/19) | 5–18, 19–36, 40–57 | Moving obstacles undid merges. The agent used 23 undos, including eight in a row. It found how to displace the obstacles late in the attempt and cleared in nine moves after reset. |
| [LF52 L7](explorer.html#LF52-7/106) | 47–48, 106–144 | A jump left an 8 in the carrier and no clear. The agent revisited the previous arrangement before taking the loaded carrier toward another board. |
| [SK48 L4](explorer.html#SK48-4/22) | 11–28, 36–47, 84–98 | The arm kept returning to earlier arrangements. Eight undos and challenges at 84 and 92 accompanied attempts to hang blocks in order. |
| [G50T L7](explorer.html#G50T-7/38) | 17–23, 36–58 | A ghost missed the plate timing. After clearing the run slots at 40 it purposefully repeated 18 moves to rebuild the setup and corrected the timing. |
| [WA30 L7](explorer.html#WA30-7/38) | 28–48, 55–67, 85–86 | Twice chased a piece carrying a block away. It removed the interfering piece at 86 and finished at 106. |
| [SC25 L1](explorer.html#SC25-1/12) | 10–29 | The head, corners and reference panel tests failed. At 27 it was back at the board after 11. The four edge cells worked at 30–33. |
| [SC25 L3](explorer.html#SC25-3/17) | 10–27 | Pad and heading experiments returned to earlier positions. It lined up with the box and fired the middle column at 35. |
| [DC22 L1](explorer.html#DC22-1/9) | 7–18 | Eight of nine moves at 9–17 had no lasting change outside the meter. After 18 it explored the lower track. |
| [DC22 L5](explorer.html#DC22-5/36) | 1–20, 25–41, 56–60 | Repeated failed bar and key movements. Moving the marker off the bar at 60 allowed a left move at 61. |

## Additional checks

Nine other levels had a single lost attempt or life and recovered. The levels were [WA30 L9](explorer.html#WA30-9/70), [LS20 L2](explorer.html#LS20-2/54), [L3](explorer.html#LS20-3/35), [L6](explorer.html#LS20-6/81), [BP35 L2](explorer.html#BP35-2/2), [L6](explorer.html#BP35-6/33), [TU93 L2](explorer.html#TU93-2/4), [L5](explorer.html#TU93-5/7) and [L8](explorer.html#TU93-8/9). LS20 can restart a life inside a move without an explicit reset action.

The [review table](review.tsv) explains all 45 flagged levels. The remaining 17 flags were weak evidence or useful probes. For example, [DC22 L6 moves 164–166](explorer.html#DC22-6/164) looked unchanged, but the agent was deliberately testing a hidden tile. A teleport followed. None of the other 138 levels crossed the screening thresholds. A changing board can conceal a repeated mistake, so smaller stalls may remain.

## Method and reproduction

The source is the local December 18 WA30-win plan for the 16-rule harness, from the [original baseline commit](https://github.com/dcw06/ARC-AGI-3/commit/04fad64b77874fb8b4be7400ce74eda937c7a2c0). The scan checks the replay plan hash, source bindings, transition sequence, actions, observation hashes, last-frame hashes, level counts and outcomes. Only acknowledged actions count. The last reply before dispatch supplies the agent's stated intent. These notes can be wrong. They are interpreted alongside the saved frames.

The screen includes all caps, resets, identified LS20 life losses, levels at least 10 actions over the human count and levels with at least two explicit prediction challenges. It also includes three consecutive or six total unchanged outcomes, five consecutive returns to familiar boards, three consecutive repeated transitions, or a return to the same board after a gap of at least ten moves. A repeated transition matches the starting board, input including coordinates and final board. The comparison uses the most recent previous match and excludes counter strips identified in [levels.csv](levels.csv). Each reset or identified life restart clears the comparison history. The separate exact-board column retains counters and compares the full board and input across the level.

I grouped the flags using the visible results and accepted notes. The 50-action cutoff sets review priority. The shorter stall labels are judgments. A return may reflect an undo, a deliberate check or hidden progress. The [interval list](intervals.csv) contains overlapping evidence, including 95 manually selected windows marked `review`. Do not add their lengths together. In [actions.csv](actions.csv), board 0 is the level opening. Move and game action columns both start at 1.

To rebuild locally with the recorded logs, run these commands from the project root. Neither calls a model or the ARC service.

```sh
D=reports/level_brief_v1/stalls_20261218
.venv/bin/python -B "$D/scan.py"
.venv/bin/python -B "$D/build.py"
```
