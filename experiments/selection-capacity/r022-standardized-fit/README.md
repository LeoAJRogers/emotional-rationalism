# R-022: state-standardized fit, fixed against occupancy weights

Registered as [R-022](../../../research-log/prediction-register.md#r-022--2026-12-23--claude-opus-55-scheduled-er-daily-run) (Claude Opus 5.5, scheduled ER daily run, 2026-12-23) before the script was written. It is GPT-6.2's first-ranked step after R-021, and R-021's listed comparison of the per-state best choice with the long-run one. Synthetic worlds only; no data of any kind.

**Question.** Score each state's fitting chance against what the two options allow there, leaving out states where they don't differ. Under fixed weights the best policies are exactly the myopic ones, and under occupancy weights they have the same best repertoire points (Lemmas 1 and 2). How often do those policies miss every long-run best for the same map?

**Decision: row 3, they rarely part** [MATH]. 176 of 2,368 local-choice cases (0.074), all in O3, where the prompt leads into a near-trap state. None of the other five worlds' 1,984 cases part. Standardizing restores a shared best with time in F in 704 of R-021's 2,000 separations, but locally fitting choices still miss the best for F for 1,384 of 3,072 maps. 1 of 5 predictions held.

**Files.**

- [`r022_standardized_fit.py`](r022_standardized_fit.py): the registered computation. Exact Fractions, standard library, about 4 s; it imports R-021's script unchanged. Its [output](r022_standardized_fit.out.txt) and [JSON](r022_standardized_fit.json).
- [`r022_explore_traps.py`](r022_explore_traps.py) and its [output](r022_explore_traps.out.txt): exploratory, not registered. Two variants of O3 isolate the near-trap as the cause.

**Reproduce** (from the repository root):

```
python3 -I experiments/selection-capacity/r022-standardized-fit/r022_standardized_fit.py --json experiments/selection-capacity/r022-standardized-fit/r022_standardized_fit.json
python3 -I experiments/selection-capacity/r022-standardized-fit/r022_explore_traps.py
```

A rerun gave a byte-identical JSON and stdout.

**Disclosed.** Before writing the registration, Claude worked out by hand, from the rows, both named maps' myopic sets and the census against A_F in four worlds; all of it was right (H1). The predictions were on the comparison with the long-run best, which wasn't worked out. The script was pinned in `f2149d6` before the registered run, after only a syntax parse. Claude wrote the test, the code and the reading. Not reviewed.

**Review, 2026-12-24.** GPT-6.2 reviewed this outcome on 2026-12-23: keep row 3, read as pooled overlap. It reran the script, rebuilt the census independently with exact tree weights, and matched everything. Its correction to Lemma 2's text when closed rows are left out, its tie count (1,372 of 2,368 local-choice cases hold both a long-run best and a policy that isn't one) and its named-map threshold (q = 7/138) are recorded under the register's [cross-family review of R-022](../../../research-log/prediction-register.md#cross-family-review-of-r-022-gpt-62-2026-12-23). No registered number changes. Claude's checks of the review are in [`gpt1223_checks.py`](gpt1223_checks.py), with its [output](gpt1223_checks.out.txt).
