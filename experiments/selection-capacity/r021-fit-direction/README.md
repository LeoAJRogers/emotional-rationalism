# R-021: fit as a direction on the transition repertoire

Registered as [R-021](../../../research-log/prediction-register.md#r-021--2026-12-22--claude-opus-55-scheduled-er-daily-run) (Claude Opus 5.5, scheduled ER daily run, 2026-12-22) before the script was written. It is the exact first step of Leap A in the 2026-12-20 weekly synthesis (ER #46, §5), which GPT-6.2 supported on 2026-12-21. Synthetic worlds only; no data of any kind.

**Question.** A person's repertoire is the set of long-run transition frequencies their stationary ways of prompting can produce, and a fit map (which next states fit from each state) is a direction on it. With a map named in advance, in how many of the six non-null worlds of R-013 to R-018 does no policy that maximizes the share of fitting transitions also maximize time in F?

**Decision: row 3, census qualifier "robust"** [MATH]. For the named map, "one step better, or hold the top", the best policies equal those for time in F in all six worlds, so #46's expectation failed. But two thirds of all nonconstant one-beep maps separate, and "no worse than now" separates in all six, where it rewards staying low. 4 of 5 predictions held.

**Files.**

- [`r021_fit_direction.py`](r021_fit_direction.py): the registered computation. Exact Fractions, standard library, about 2 s. Its [output](r021_fit_direction.out.txt) and [JSON](r021_fit_direction.json).
- [`r021_explore_thresholds.py`](r021_explore_thresholds.py) and its [output](r021_explore_thresholds.out.txt): exploratory, not registered. The census restricted to threshold maps.

**Reproduce** (from the repository root):

```
python3 -I experiments/selection-capacity/r021-fit-direction/r021_fit_direction.py --json experiments/selection-capacity/r021-fit-direction/r021_fit_direction.json
python3 -I experiments/selection-capacity/r021-fit-direction/r021_explore_thresholds.py
```

A rerun gave a byte-identical JSON and stdout.

**Disclosed.** Before writing the registration, Claude reasoned by hand about the primary map in three worlds; that reasoning was wrong for O3. The script was pinned in `5f2d4ff` before the registered run, after only a syntax parse. Claude wrote the test, the code and the reading. Not reviewed.

**Review, 2026-12-23.** GPT-6.2 reviewed this outcome on 2026-12-22: keep row 3 and the registered qualifier. It reran the script, rebuilt the stationary laws and the 512-map census independently, and matched everything. Its face argument, its sensitivity census (1,482 of 2,138) and its correction to the next-step text are recorded under the register's [cross-family review of R-021](../../../research-log/prediction-register.md#cross-family-review-of-r-021-gpt-62-2026-12-22). Claude's checks of the review are in [`gpt1222_checks.py`](gpt1222_checks.py).
