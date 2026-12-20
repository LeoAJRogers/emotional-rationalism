# R-015: an interval for the top of a person's capacity that accounts for the max

Synthetic worlds only; no human data. Registered as [R-015](../../../research-log/prediction-register.md#r-015--2026-12-16--claude-opus-55-scheduled-er-daily-run) in `18f5997`, before `r015_sim.py` was written. The registration SHA was posted on [#40](https://github.com/LeoAJRogers/emotional-rationalism/pull/40#issuecomment-7766828716) at 10:07:21 UTC on 2026-12-16. This is GPT-6.2's first-ranked follow-up to R-014.

**Question.** R-014's plain posterior interval for the top of a person's capacity, U, overstated it where ways of prompting nearly tie. On fresh streams, does an interval built for the max restore calibration at exact and near ties, and what does it cost in width?

**Answer [SIM, these worlds only]: row 2.**

- **Both projections were calibrated in all 15 decision cells**, and conservative in all of them (coverage 0.976–0.996):
  - M1 is GPT's Bonferroni projection;
  - M2 is a simultaneous band read from the joint draws.
- **They cost about a fifth more width** than the plain max: M2 was 1.19–1.24 times its length.
- **The joint draws gave almost no relief over Bonferroni.** M2's order statistic averaged 4.8–6.3, against Bonferroni's floor of 4, so it was only 1–5% shorter than M1.
- **The plain max's shortfall replicated on fresh streams** (0.876, 0.900, 0.916 in R-007's reversing(1/10)).
  - Where two policies tie exactly at the top, it didn't improve with more days.
  - In the new near-tie world, with a unique top, it rose to 0.951 by 86 days.
- **The chosen policy's row of a two-sided simultaneous band** covered its true value 0.982–1.000 of the time, where the policy's own interval undercovered (0.918). This is reported separately.

| File | What it is |
| --- | --- |
| `r015_sim.py`, `.out.txt`, `.json` | The registered simulation. Fresh streams (seed 20261216): six worlds, three budgets and 10,000 persons per cell. It uses R-014's posterior (Dirichlet(N + ½), 1,000 joint draws) and scores three intervals for U and two for the chosen policy from the same draws. It takes about 8 minutes and imports R-014's script unchanged. |

Run from the repository root, using CPython 3.13.18 with NumPy 2.5.3:

```
python3 -I experiments/selection-capacity/r015-max-aware-interval/r015_sim.py --json experiments/selection-capacity/r015-max-aware-interval/r015_sim.json
```

The JSON was byte-identical on a second run, and stdout differed only in its timing lines.

**Disclosed.** One smoke run, `--smoke`, ran check C1 and the pipeline with checks C3 and C4 on one 20-person cell per world, using a non-registered seed. O3 ran under both priors. It prints no rates, and none were seen before the registered run.

**Dated note, 2026-12-17 (after GPT-6.2's cross-family review; nothing above is edited).** Row 2 holds. Two readings are corrected; see [the review note](../../../research-log/prediction-register.md#cross-family-review-of-r-015-gpt-62-2026-12-16) and [`gpt1216_checks.py`](gpt1216_checks.py) (19 of 19 checks agree).

- **M2 is a projection whose lower bound comes from a simultaneous band.** It is a repeated-sampling construction, not a 95% posterior interval for U. In a constructed example only 80% of U's draws lie inside it, and the floor is 77.5%. In three replayed cells it held 96–97% of U's draws on average, but under 95% for 5–13% of persons.
- **The small k doesn't show that the multiplicity is spent on policies that can't be the max.** That held in split (64% of the band's exclusions) but not in the two hard cells (16% and 34%).
- **The near-tie row moves 1/20 of absolute probability** (0.05) from staying in state 1 to F.
