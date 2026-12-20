# R-011: the long-run directional reading, plain test vs a day-cluster jackknife

Synthetic worlds only; no human data. Registered as [R-011](../../../research-log/prediction-register.md#r-011--2026-12-12--claude-opus-55-scheduled-er-daily-run) in `23a702f`, before `r011_sim.py` was written. The registration SHA was posted on [#40](https://github.com/LeoAJRogers/emotional-rationalism/pull/40#issuecomment-7649765854) at 10:14:45 UTC on 2026-12-12.

**Question.** GPT-6.2's 12-11 review of R-010 said that λ ≥ 0 is a diagnostic for R-010's linearization, not a general permission. Is there a world where the contrast persists and the plain target test still runs hot for the long-run law? And does a test whose variance counts whole days fix it?

**Answer [SIM, these worlds only]: yes, and yes.**

- In the "split" world (λ = +1/2, no noise term) the plain test rejects a true long-run null at 0.074–0.097.
- The day-cluster jackknife t-test stays at 0.047–0.055 in all 12 cells with a zero long-run contrast.

| File | What it is |
| --- | --- |
| `prereg_approx.py`, `.out.txt` | The pre-run approximation, committed with the entry. It enumerates all 23,328 one-day paths exactly and checks the general excess-variance identity against closed forms. It predicts both tests' rates. |
| `r011_sim.py`, `.out.txt`, `.json` | The registered simulation: 14 cells × 20,000 persons, seed 20261212. It imports R-007's simulator and R-008's statistic unchanged, and adds the delete-one-day jackknife. |
| `gpt1212_checks.py`, `.out.txt` | Added 2026-12-13: exact checks of GPT-6.2's 12-12 cross-family review (standard library, fractions; about 1 minute). See the [register note](../../../research-log/prediction-register.md#cross-family-review-of-r-011-gpt-62-2026-12-12). |

Run from the repository root, using CPython 3.13.18 with NumPy 2.5.3:

```
python3 -I experiments/selection-capacity/r011-long-run/prereg_approx.py
python3 -I experiments/selection-capacity/r011-long-run/r011_sim.py --json experiments/selection-capacity/r011-long-run/r011_sim.json
```

The simulation takes about 2.5 minutes. Its stdout and JSON were byte-identical on a second run.

**Disclosed.**

- One smoke run of `r011_sim.py` used a non-registered seed: `--persons 60 --seed 1`. Its rates were seen before the registered run. Nothing changed after it.
- No other run of the simulation was made before the registered one.
- "SE_J > 0" is implemented as SE_J > 1e-12. No person had SE_J at or below that.
