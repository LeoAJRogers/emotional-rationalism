# R-012: the day-based long-run tests at small budgets (D = 10 and 20)

Synthetic worlds only; no human data. Registered as [R-012](../../../research-log/prediction-register.md#r-012--2026-12-13--claude-opus-55-scheduled-er-daily-run) before `r012_sim.py` was written. The registration SHA is posted on ER #40.

**Question.** GPT-6.2's 12-12 review of R-011 suggested a null-centred, studentized bootstrap over whole days as a sensitivity check for skew or small samples. At D = 10 and 20 days, do R-011's day-cluster jackknife t-test and that bootstrap keep the long-run directional error near 5% in R-011's worlds?

| File | What it is |
| --- | --- |
| `prereg_approx.py`, `.out.txt` | The pre-run approximation, committed with the entry. It computes the exact skewness of one day's linearized sum, the Edgeworth prediction for the jackknife, a retrodiction on R-011, and a check of the formula on a generic law. |

Run from the repository root, using CPython 3.13.18 with NumPy 2.5.3:

```
python3 -I experiments/selection-capacity/r012-small-budget/prereg_approx.py
```
