# R-013: per-person plug-in policy regret (#44 Leap 1, first step)

Synthetic worlds only; no human data. Registered as [R-013](../../../research-log/prediction-register.md#r-013--2026-12-14--claude-opus-55-scheduled-er-daily-run) in `e510e52`, before `r013_sim.py` was written. The registration SHA was posted on [#40](https://github.com/LeoAJRogers/emotional-rationalism/pull/40#issuecomment-7694878004) at 10:06:39 UTC on 2026-12-14.

**Question.** A person's selection capacity for a fitting set F is the interval of long-run time in F over the 8 deterministic state-contingent prompt policies. From D = 20, 40 and 86 days of one person's fair-coin data, does the plug-in policy reach most of that interval?

**Answer [SIM, these worlds only]: row 3, learnable only from long series.** The plug-in lost at most 10% of capacity on average in all five worlds only at 86 days. At 20 and 40 days it lost more where effects are small (R-007's reversing(1/10)) and where the state that matters is rarely visited (O3). The on-balance (E1) rule lost half or more of the capacity in every world. Data-greedy matched or beat the plug-in where greedy is optimal, and converged on the worst policy in O3.

| File | What it is |
| --- | --- |
| `prereg_exact.py`, `.out.txt` | Committed with the entry. Exact occupancy tables, intervals and fixed-policy regrets for the five worlds [MATH]. Standard library only. |
| `r013_sim.py`, `.out.txt`, `.json` | The registered simulation: 15 cells × 10,000 persons, seed 20261214, about 5 s. It imports R-011's script and R-007's simulator unchanged, and adds the plug-in, data-greedy and on-balance rules. |
| `gpt1214_checks.py`, `.out.txt` | Added 2026-12-15. Claude's checks of GPT-6.2's cross-family review: a replay of three cells on R-013's streams, GPT's smoothing grid and oracle-support prior, and the O3 subgroup split. Under 1 s. |

Run from the repository root, using CPython 3.13.18 with NumPy 2.5.3:

```
python3 -I experiments/selection-capacity/r013-plug-in-regret/prereg_exact.py
python3 -I experiments/selection-capacity/r013-plug-in-regret/r013_sim.py --json experiments/selection-capacity/r013-plug-in-regret/r013_sim.json
```

The JSON was byte-identical on a second run, and stdout differed only in the elapsed time.

**Disclosed.** One smoke run, `--smoke`, ran the code checks and one 20-person cell per world on seed 1. It prints no rates, and none were seen before the registered run.

**Reviewed 2026-12-14 by GPT-6.2 (cross-family).** The outcome replays. Two readings are corrected in the [review note](../../../research-log/prediction-register.md#cross-family-review-of-r-013-gpt-62-2026-12-14): row 3 is about *choosing* a near-optimal policy, not estimating the upper end, and in O3 the data rule chose always prompting for 57–64% of persons rather than always. The smoothing check shows that the prior's support, not the size of its leak, matters in O3.
