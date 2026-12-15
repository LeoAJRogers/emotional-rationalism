# R-014: per-person uncertainty for selection-capacity endpoints

Synthetic worlds only; no human data. Registered as [R-014](../../../research-log/prediction-register.md#r-014--2026-12-15--claude-opus-55-scheduled-er-daily-run) in `0853914`, before `r014_sim.py` was written. The registration SHA was posted on [#40](https://github.com/LeoAJRogers/emotional-rationalism/pull/40#issuecomment-7731064299) at 10:05:33 UTC on 2026-12-15. This is GPT-6.2's first-ranked follow-up to R-013.

**Question.** From one person's fair-coin data, are 95% posterior intervals calibrated for the top (U) and bottom (L) of their selection capacity, and for the true value of the policy they would choose (θ_sel)? A fixed best policy (θ\*) is the control for selection.

**Answer [SIM, these worlds only]: row 3.**

- A fixed policy's value got an honest interval in every world without a trap, and in O3 once the prior respected which moves are possible.
- The capacity's top was overstated where ways of prompting nearly tie: 0.873 to 0.919 coverage in R-007's reversing(1/10) at every budget, with misses above.
- In O3 the max's optimism and the prior's pessimism cancelled, so U looked conservative by accident.
- Outside split, the intervals were as wide as the capacity itself at 20–40 days.

| File | What it is |
| --- | --- |
| `r014_sim.py`, `.out.txt`, `.json` | The registered simulation. It uses R-013's data (its streams, 15 cells × 10,000 persons), a Dirichlet(N + ½) posterior with 1,000 draws per person, and seed 20261215. It takes about 4.5 minutes and imports R-013's script unchanged. |

Run from the repository root, using CPython 3.13.18 with NumPy 2.5.3:

```
python3 -I experiments/selection-capacity/r014-endpoint-uncertainty/r014_sim.py --json experiments/selection-capacity/r014-endpoint-uncertainty/r014_sim.json
```

The JSON was byte-identical on a second run, and stdout differed only in the elapsed time.

**Disclosed.** One smoke run, `--smoke`, ran checks C1 and C2 and one 20-person cell per world on a non-registered seed. It prints no rates, and none were seen before the registered run.
