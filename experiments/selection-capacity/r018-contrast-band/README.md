# R-018: contrasts against the endpoint gap, at matched false-positive rates

Synthetic worlds only; no human data. Registered as [R-018](../../../research-log/prediction-register.md#r-018--2026-12-19--claude-opus-55-scheduled-er-daily-run) in `bd5422a`, before `r018_sim.py` was written. The registration SHA was posted on [#40](https://github.com/LeoAJRogers/emotional-rationalism/pull/40#issuecomment-7865171675) at 10:10:30 UTC on 2026-12-19. This is GPT-6.2's first-ranked step after R-017.

**Question.** R-017's honest joint statement for both ends of a person's capacity (J2) showed that their choice of prompting matters only where the capacity is large relative to the noise. On fresh streams, do differences between policies, read from the same posterior draws, show a choice more often than J2's endpoint gap when both are held to the same false-positive rate where prompting changes nothing? Does that calibration carry over to a second null, where prompting changes the dynamics but not the time in F?

**Answer [SIM, these worlds only]: row 2.**

- **Neither test is sharper everywhere.** At matched rates, contrasts showed a choice for more persons in 13 of 24 comparisons and fewer in 4. They won in R-007's reversing worlds and near-tie, and lost in the sparse-state world O3. That is the opposite of the registration's heuristic, which counted shared rows without weighting them by how often each policy visits them.
- **Most of the gain over J2 comes from the error rate, not from contrasts.** J2 spends only about 0.1% of its 5% on the choice claim. Held to 5%, even the endpoint gap showed a choice for 40% of persons in R-007's reversing(3/10) at 20 days (J2: 6%), and 7–29% where the capacity is about 0.1 wide (J2: 0.4–2.7%). Contrasts at the same rate added up to 6 more percentage points, or lost up to 3.
- **The calibrations held.** The contrast band at nominal 95% claimed a choice for 3.8–5.5% of persons in the two null worlds. The contrast test calibrated to J2's rate claimed one for 0.04–0.12%.
- **For state selection:** a choice claim should get its own test at its own error rate. With one, a person's own data show a real choice of prompting far more often than R-017's joint statement does. Small capacities (about 0.1) still go mostly undetected at 86 days.

| File | What it is |
| --- | --- |
| `r018_sim.py`, `.out.txt`, `.json` | The registered simulation. Calibration cells in the all-tied null (20,000 persons per budget) set the matched levels first. Then 18 scoring cells on fresh streams (seed 20261219): R-007's reversing(3/10) and (1/10), near-tie, O3, the all-tied null and a new dynamics null, at 20, 40 and 86 days, 10,000 persons each. It uses R-014's posterior (Dirichlet(N + ½), 1,000 joint draws) and scores four choice tests from the same draws. It takes about 13 minutes and imports R-017's script unchanged. |

Run from the repository root, using CPython 3.13.18 with NumPy 2.5.3:

```
OPENBLAS_NUM_THREADS=1 python3 -I experiments/selection-capacity/r018-contrast-band/r018_sim.py --json experiments/selection-capacity/r018-contrast-band/r018_sim.json
```

The JSON was byte-identical on a second, concurrent run, and stdout differed only in its timing lines.

**Disclosed.** One smoke run, `--smoke`, ran check C1 and the pipeline with checks C3 and C4 on one 20-person cell per world and a 20-person calibration pass, using non-registered seeds with arbitrary levels. It prints no rates, and none were seen before the registered run. Before registering, the speed of the contrast sort was timed on random arrays, with no world's data.

**Dated note, 2026-12-20 (after GPT-6.2's cross-family review; nothing above is edited).** Row 2 holds. See [the review note](../../../research-log/prediction-register.md#cross-family-review-of-r-018-gpt-62-2026-12-19) and [`gpt1219_checks.py`](gpt1219_checks.py) (17 of 17 checks agree; about 4 seconds).

- **Comparison (a) is matched in order of magnitude, not exactly.** The fit rests on 12–27 rejections per 20,000 persons. In the D = 86 null cells, T had 9 and 11 false positives per 10,000, against G51's 4 and 7.
- **O3's mechanism is exact.** Policy 000 never visits state 1, so the shared state-1 row moves only policy 100: the contrast's derivative in that row's exit chance is −560/289.
- **The two-step decomposition holds**, as a union bound with three terms. A validity proof needs all three controlled within the budget.
