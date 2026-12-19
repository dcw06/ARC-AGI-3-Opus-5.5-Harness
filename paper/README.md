# Learning from Earlier Actions: Layered Memory for ARC-AGI-3 Agents

Chongwei (Alan) Dai · December 19, 2026

The December 16-rule harness scored **94.01%** on the 25 public ARC-AGI-3 games. The [ARC replay](https://arcprize.org/scorecards/31de0c83-5db9-4ab9-8b3c-f098aaab1d69) matched 10,951 recorded actions, including 30 resets, with 181 of 183 levels completed and 23 games won. The final WA30 cap was 2,025. Truncating the same history at the November limit of 1,850 yields 93.01% across the 25 games.

The [December code and evidence archive](https://github.com/dcw06/ARC-AGI-3-Opus-5.5-Harness/tree/98a08f59b37060608dad4ac5ec3c99a81680446c) includes the 16-rule player and the V3, V4 and V5 extensions. V5 adds checks before the next decision. The offline study covers all 25 recorded games. Its 60 of 62 figure counts reviewed stall intervals containing a reminder. Across the union of those intervals, reminders occurred on 832 of 3,199 decisions.

The fresh V5 tests used selected public development games. SC25, CD82 and TN36 each scored 100 locally, in 244, 91 and 208 actions respectively. The TN36 trial finished after the pinned archive. Its verified measurements are included in `data/december/tn36.json`. There is no full-suite V5 score.

## Reproduce the paper

Run these commands from the directory containing `main.tex` with Python 3.10 or later, pdfLaTeX, BibTeX and latexmk.

```sh
python3 -B verify_december.py
python3 -B verify_layered.py
python3 -B verify_continuation.py
python3 -B verify_followup.py
latexmk -pdf -halt-on-error main.tex
```

- `data/december/sources.json` identifies the source commit and hashes. `suite.json` and `replay.json` preserve the local per-level counts and ARC response. The CSV files contain the rule audit and pre-decision coverage. Individual game files include the results, source bindings and continuation checks.
- `python3 -B verify_december.py --write` regenerates the per-game and selected-run tables and the delay chart. The verifier also checks the SC25 board matrices and lossless renderings. To check the four matrices against the pinned replay in a repository checkout, run `python3 -B figures/render_jumps.py --replay ../reports/level_brief_v1/sc25_v5_20261218/replay.html`.
- The [November archive](https://github.com/dcw06/ARC-AGI-3-Opus-5.5-Harness/tree/17d00cfdef7944dda9fd9388efa49fccce4877aa) covers the [46.20% baseline](https://arcprize.org/scorecards/0f882c2e-0451-41bd-86c5-211a54785c56) and [85.37% original layered harness](https://arcprize.org/scorecards/96932ddf-ab6a-4354-94b2-9644447dae14). Both used the same final per-game caps. The 35.5% action reduction and 11.0% reported token reduction concern those two runs. Calls that timed out had no reported token counts. The earlier baseline, November plans, review notes and interim evidence retain their original scope.
- `figures/make_result_figures.py` redraws the November charts with Matplotlib. The remaining verification scripts check historical baseline continuations and Tycho cases.

These checks need no subscription or model calls. Reconstructing the prompt study from scratch requires private event logs. The recorded runs used public games that informed development. They cannot measure variation across trials or establish transfer to unseen games.
