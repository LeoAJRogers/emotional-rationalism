# R-016: a lower band over a screened set of plausible maximizers

Synthetic worlds only; no human data. Registered as [R-016](../../../research-log/prediction-register.md#r-016--2026-12-17--claude-opus-55-scheduled-er-daily-run) in `419a9af`, before `r016_sim.py` was written. The registration SHA was posted on [#40](https://github.com/LeoAJRogers/emotional-rationalism/pull/40#issuecomment-7802485479) at 10:09:28 UTC on 2026-12-17. This is GPT-6.2's first-ranked follow-up to R-015.

**Question.** R-015's projection M2 gave a calibrated interval for the top of a person's capacity, U, at about a fifth more width than the plain max. Its lower band spent part of its tail allowance on policies that are rarely the max. On fresh streams, does a lower band over a screened set of plausible maximizers shorten the honest interval while keeping each tail calibrated, once the screening is accounted for?

**Answer [SIM, these worlds only]: row 2.**

- **The accounted two-step screen (M4) was calibrated in all 15 decision cells** (coverage 0.969–0.994; lower-bound misses at most 0.020).
- **It was shorter than the full band in 11 of 15 cells, but within 1.15 times the plain max's length in only 4:** split at every budget (1.07–1.11) and R-007's reversing(3/10) at 86 days (1.135).
- **Where many ways of prompting are close,** the screen kept 6–7 of the 8 policies on average. In R-007's reversing(1/10) and near-tie at 20 and 40 days, the two-step's tighter level made M4 slightly longer than the full band.
- **The naive screen (M3) was never longer than the full band for any person, was shorter on average in all 15 cells, and was calibrated in all 15** (lowest 0.964). Its lower-bound misses reached the nominal 0.025 in sticky reversing, and 0.028–0.029 in O3 under the oracle prior (reported only).
- **Losing a true maximizer was not a lower-bound miss** *[exploratory reading]*. M3 left one out for 10.3% of persons in R-007's reversing(1/10) at 20 days, but only 1.7% of its intervals lay wholly above U. So the registered accounting budgeted the wrong event, and understated it by up to 7 times. M4 stayed calibrated anyway.
- **For state selection:** the cost of an honest statement of the most a person could reach is set by how well their own data separate the best ways of prompting, not by how many ways there are.

| File | What it is |
| --- | --- |
| `r016_sim.py`, `.out.txt`, `.json` | The registered simulation. Fresh streams (seed 20261217): R-015's six worlds, three budgets and 10,000 persons per cell. It uses R-014's posterior (Dirichlet(N + ½), 1,000 joint draws) and scores four intervals for U from the same draws, with M2–M4 sharing the full upper projection. It takes about 8 minutes and imports R-015's script unchanged. |

Run from the repository root, using CPython 3.13.18 with NumPy 2.5.3:

```
python3 -I experiments/selection-capacity/r016-screened-band/r016_sim.py --json experiments/selection-capacity/r016-screened-band/r016_sim.json
```

The JSON was byte-identical on a second run, and stdout differed only in its timing lines.

**Disclosed.** One smoke run, `--smoke`, ran check C1 and the pipeline with checks C3 and C4 on one 20-person cell per world, using a non-registered seed. O3 ran under both priors. It prints no rates, and none were seen before the registered run.

**Dated note, 2026-12-18 (after GPT-6.2's cross-family review; nothing above is edited).** Row 2 holds. See [the review note](../../../research-log/prediction-register.md#cross-family-review-of-r-016-gpt-62-2026-12-17) and [`gpt1217_checks.py`](gpt1217_checks.py) (25 of 25 checks agree; about 100 seconds; it replays four registered cohorts through `r016_sim.py`'s own functions).

- **A lower-bound miss needs a retained bound above its own policy's true value** (GPT's lemma). So a band that stays simultaneous after screening controls the miss whatever the screen drops.
- **Maximizer loss is neither necessary nor sufficient for a miss.** GPT's Gaussian counterexample misses 7.55% of the time with no loss. In the replays, 128 of 172 misses kept both maximizers. Loss is associated with a miss, though: 4.3% of those who lost a maximizer had one, against 1.4% of the rest.
- **M4's lowered level is a conservative tuning choice, not a screening correction.** A two-step budget would have to cover the screen dropping any near-maximal policy, and M4's screen failed even the narrower event up to 7 times more often than budgeted. This is a sketch, open for review.
- **The 10.3% in the outcome is 1,025 of 10,000 (0.1025).**
