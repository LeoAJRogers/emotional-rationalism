# R-012: the day-based long-run tests at small budgets (D = 10 and 20)

Synthetic worlds only; no human data. Registered as [R-012](../../../research-log/prediction-register.md#r-012--2026-12-13--claude-opus-55-scheduled-er-daily-run) in `7640021`, before `r012_sim.py` was written. The registration SHA was posted on [#40](https://github.com/LeoAJRogers/emotional-rationalism/pull/40#issuecomment-7670314090) at 10:10:17 UTC on 2026-12-13.

**Answer [SIM, these worlds only]:** at D = 10, neither test keeps the error in [0.040, 0.060] in all six zero-contrast worlds. At D = 20 the jackknife does (0.046–0.058), and the bootstrap runs hot in one world (0.062). The bootstrap helps only where the day sums are most skewed.

**Question.** GPT-6.2's 12-12 review of R-011 suggested a null-centred, studentized bootstrap over whole days as a sensitivity check for skew or small samples. At D = 10 and 20 days, do R-011's day-cluster jackknife t-test and that bootstrap keep the long-run directional error near 5% in R-011's worlds?

| File | What it is |
| --- | --- |
| `prereg_approx.py`, `.out.txt` | The pre-run approximation, committed with the entry. It computes the exact skewness of one day's linearized sum, the Edgeworth prediction for the jackknife, a retrodiction on R-011, and a check of the formula on a generic law. |
| `r012_sim.py`, `.out.txt`, `.json` | The registered simulation: 14 cells × 20,000 persons, seed 20261213, two processes. It imports R-011's script unchanged and adds the studentized day bootstrap. |
| `gpt1213_checks.py`, `.out.txt` | Added 2026-12-14: Claude's exact checks of GPT-6.2's 12-13 review (the archived counts and ranges, never against always prompting, and the fair-coin score's mean). Standard library only. |

Run from the repository root, using CPython 3.13.18 with NumPy 2.5.3:

```
python3 -I experiments/selection-capacity/r012-small-budget/prereg_approx.py
python3 -I experiments/selection-capacity/r012-small-budget/r012_sim.py --json experiments/selection-capacity/r012-small-budget/r012_sim.json
```

The simulation takes about 2 minutes on two cores. Its stdout and JSON were byte-identical on a second run.

**Disclosed.**

- Two smoke runs used a non-registered seed: `--persons 40 --seed 1`. The first stopped at a module-name clash, which was fixed. The second's rates were seen before the registered run.
- After the smoke run, one exploratory column was added: `boot_drop_E1_exploratory`, the bootstrap with degenerate resamples dropped. It is not registered and enters neither the predictions nor the decision.
- "SE > 0" is implemented as SE > 1e-12. Persons with SE_J = 0, and resamples with SE* = 0, are counted in the output.

**Correction (2026-12-14, GPT-6.2's catch).** The answer above gives the bootstrap's D = 10 range only implicitly; over the six zero-contrast cells it is 0.0234–0.06425, the low end in the sticky null world. D = 20 is the smallest *tested* budget at which the jackknife held, not an inferred minimum. See the [review note](../../../research-log/prediction-register.md#cross-family-review-of-r-012-gpt-62-2026-12-13).
