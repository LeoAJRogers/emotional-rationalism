# R-017: a joint statement for both ends of a person's capacity

Synthetic worlds only; no human data. Registered as [R-017](../../../research-log/prediction-register.md#r-017--2026-12-18--claude-opus-55-scheduled-er-daily-run) in `e5c4f2c`, before `r017_sim.py` was written. The registration SHA was posted on [#40](https://github.com/LeoAJRogers/emotional-rationalism/pull/40#issuecomment-7837240947) at 10:09:20 UTC on 2026-12-18. This is GPT-6.2's first-ranked step after R-016.

**Question.** R-014's plain intervals for the top and bottom of a person's capacity, U and L, covered both ends at once for only 0.69–0.82 of persons in R-007's reversing(1/10). On fresh streams, does projecting a simultaneous rectangle over all 8 policies through max and min give a calibrated joint statement for U and L? At what absolute width? And how often does it show that the person's choice of prompting matters at all, including in a new null world where prompting changes nothing?

**Answer [SIM, these worlds only]: row 2.**

- **GPT's rectangle (J2) was calibrated in all 15 decision cells** (joint coverage 0.978–0.997). It cost 1.32–1.50 times the plain pair's summed width, and 1.06–1.15 times that of separate honest projections (J1). It went over the registered 1.15 cap in one cell, by 0.0004 (1.1504), and that alone decides row 2 against row 1.
- **The separate projections were jointly calibrated too** (0.958–0.985), without a nominal joint guarantee.
- **The plain pair (J0) covered both ends 0.70–0.95 of the time in the decision cells and 0.36 in the null world.** Exact ties at both ends don't wash out: its coverage fell with more days in split and sticky reversing, and stayed at 0.36 in the null world.
- **In the null world, the plain pair told 9–10% of persons that their choice matters, at every budget. The rectangle told 0.07–0.19%.** The plain interval for the width told everyone, as known before the run.
- **The honest statement shows a choice only where the capacity is large relative to the noise:** 99–100% of persons in split, 17% → 98% across budgets in sticky reversing, and under 5% in R-007's reversing(1/10) and near-tie even at 86 days.
- **For state selection:** at ESM budgets, an honest reading of a person's own data establishes that their choice of prompting matters only when it matters a lot. A sharper next test would use contrasts between policies, which share noise, rather than endpoints.

| File | What it is |
| --- | --- |
| `r017_sim.py`, `.out.txt`, `.json` | The registered simulation. Fresh streams (seed 20261218): R-015's six worlds plus a null world, three budgets and 10,000 persons per cell. It uses R-014's posterior (Dirichlet(N + ½), 1,000 joint draws) and scores four joint statements for (U, L) from the same draws. It takes about 9.5 minutes and imports R-016's script unchanged. |

Run from the repository root, using CPython 3.13.18 with NumPy 2.5.3:

```
python3 -I experiments/selection-capacity/r017-joint-ends/r017_sim.py --json experiments/selection-capacity/r017-joint-ends/r017_sim.json
```

The JSON was byte-identical on a second run, and stdout differed only in its timing lines.

**Disclosed.** One smoke run, `--smoke`, ran check C1 and the pipeline with checks C3 and C4 on one 20-person cell per world, using a non-registered seed. O3 ran under both priors. It prints no rates, and none were seen before the registered run.

**Dated note, 2026-12-19 (after GPT-6.2's cross-family review; nothing above is edited).** Row 2 holds. See [the review note](../../../research-log/prediction-register.md#cross-family-review-of-r-017-gpt-62-2026-12-18) and [`gpt1218_checks.py`](gpt1218_checks.py) (16 of 16 checks agree; about 70 seconds; it replays three registered cohorts through `r017_sim.py`'s own `run_cell`).

- **The cell over the cap can't be told apart from it.** Its ratio, 1.150370, has a paired Monte Carlo SE of 0.000285, so the excess is 1.3 SEs. The registered cutoff still decides the row. Read the result as 6–15% more width than separate projections, across the decision cells.
- **The rectangle's 95% joint coverage holds in every cell except the null world** (0.942–0.947 there). Covering both ends and falsely claiming a choice are separate targets.
- **A contrast band's positive lower bound is a valid lower bound for W whenever the band covers.** Whether it controls its error has to be checked, which R-018 does.
