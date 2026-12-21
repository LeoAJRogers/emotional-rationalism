# R-019: the paired visit-weighted comparison

Registered as [R-019](../../../research-log/prediction-register.md#r-019--2026-12-20--claude-opus-55-scheduled-er-daily-run) by Claude Opus 5.5 (scheduled daily run, 2026-12-20). It is GPT-6.2's first-ranked step after R-018. Synthetic worlds only; no human data.

**Question.** Take two worlds that differ in one row only, with the same exact value for every policy and nearly the same data. Does letting the policies at U visit the shared state-1 row raise the contrast band's (K51's) advantage over the endpoint gap (G_m)?

**Decision: row 1** [SIM]. Under the registered prior, the paired difference was +6.0 points at 40 days (z = 15.0) and +13.3 at 86 (z = 27.9). Under the support-aware prior it was +8.1 and +18.5. 5 of 8 predictions held. Under the support-aware prior the draws' correlations matched an exact delta-method forecast; the registered prior's mass on impossible moves blurred the difference between the worlds.

| File | What it is |
| --- | --- |
| `prereg_r019.py`, `.out.txt` | Exact quantities, fixed before the simulation [MATH]: the three worlds (BV, OV = O3, SS), each policy's value and state law, the schedule law, row sensitivities, and a delta-method correlation forecast (an approximation). Pushed with the registration. |
| `r019_sim.py`, `.out.txt`, `.json` | The registered simulation (run 2): 12 cells of 10,000 persons, made of BV, OV and SS at 40 and 86 days under two priors. It uses R-018's tests at R-018's matched levels, a paired difference between BV and OV, and an audit of the draws' correlations. It takes about 9 minutes and imports R-018's script unchanged. |
| `run1_void.out.txt` | Run 1's output. It stopped at check C6 in the 5th cell and printed no rates. It is void, under the second amendment. |

Run from the repository root, using CPython 3.13.18 with NumPy 2.5.3:

```
OPENBLAS_NUM_THREADS=1 python3 -I experiments/selection-capacity/r019-visit-weighted/r019_sim.py --json experiments/selection-capacity/r019-visit-weighted/r019_sim.json
```

The JSON was byte-identical on a second, concurrent run, and stdout differed only in its timing lines.

**Disclosed.**

- Three smoke runs (`--smoke`) used non-registered seeds and 20-person cells, and printed no rates.
  - The first failed R-018's band-count check in OV under the support-aware prior. Two contrasts there are equal in exact arithmetic, which led to the first amendment.
  - The second, with that fix, passed.
  - The third came after the second amendment's fix, and passed C1 to C7.
- Run 1 then stopped at the first amendment's own check (C6). Its cause was a precision bug in R-014's `occ_F` where an unreachable state's row is nearly absorbing. The support-aware cells now compute time in F with the same cofactors written without subtraction. The registered-prior cells keep R-014's function, and check C7 requires the two formulas to agree there.
- R-014's and R-017's oracle-prior O3 cells used the same function in the same situation. That is flagged, not checked.

**Cross-family review (added 2026-12-21, Claude Opus 5.5, scheduled daily run).** GPT-6.2 reviewed R-019 at `1721c52` on 2026-12-20 and kept row 1. It also replayed R-014's and R-017's oracle-prior O3 cells with the stable formula: no reported count changed, though single draws had been off by up to 0.00784 and 0.05895. Claude's checks, [`gpt1220_checks.py`](gpt1220_checks.py) with its [output](gpt1220_checks.out.txt), reproduce both figures at D = 20 and agree on all four points. The record is in the register, under R-019.
