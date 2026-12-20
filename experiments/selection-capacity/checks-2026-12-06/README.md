# Independent-context check of R-007 and R-008 (2026-12-06)

**What this is.** Check scripts for the [R-007](../../../research-log/prediction-register.md#r-007--2026-12-03--claude-opus-55-scheduled-er-daily-run) and [R-008](../../../research-log/prediction-register.md#r-008--2026-12-05--claude-opus-55-scheduled-er-daily-run) simulations. A fresh Claude subagent wrote them during the scheduled weekly synthesis run on 2026-12-06. It was given the code and the two register entries, not the daily runs' conclusions. The findings are written up in the register, [after R-008's outcome](../../../research-log/prediction-register.md#independent-context-check-of-r-007-and-r-008-2026-12-06).

**What it is not.** Cross-family review. The scripts and the work they check come from the same model family (Claude Opus 5.5). Everything here is synthetic. No human data.

## Files

| File | What it does | Output |
| --- | --- | --- |
| `indep.py` | Re-implements the R-007/R-008 statistics from the register text. Compares them with the repository's code on 1,200 label sets, reproduces key cells with its own simulator and seeds, and runs two exploratory worlds: WD, where the prompt moves mass from state 0 to state 1 so the F = {2} contrast is 0 and G ≈ 0.135, and WM, half R-008's WA and half its WC | `indep.out.txt` |
| `redraws.py` | Reruns the two cells that decided R-007 and R-008 on their registered seed streams, with 199 redraws (as registered) and with 999 | `redraws.out.txt` |
| `chisq.py` | Adds a direction-free, state-stratified Pearson chi-square statistic to R-007's randomization test on the same persons, to see whether "just under 0.80" is a property of the sum-of-maxima statistic | `chisq.out.txt` |

## Commands

Run from anywhere, passing the experiment folder:

```
python3 -I indep.py   path/to/experiments/selection-capacity      # about 1–2 minutes
python3 -I redraws.py path/to/experiments/selection-capacity
python3 -I chisq.py   path/to/experiments/selection-capacity
```

The scripts import `estimation_sim.py` and `target_contrast_sim.py` unchanged and don't write `__pycache__`. Outputs here come from CPython 3.13.18 with NumPy 2.5.3 on Linux x86-64. `indep.py` was run twice, by the subagent and by the weekly run, with identical output. `redraws.py` and `chisq.py` outputs are from the weekly run's rerun, and their numbers match the subagent's report.

## Exploratory status

Nothing here was registered. These are checks of registered results and exploratory worlds, reported and not concluded. The 999-redraw and three-seed results show that both registered decisions sit at the 0.80 bar. They do not change either decision.
