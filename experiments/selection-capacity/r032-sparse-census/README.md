# R-032: the sparse census (occupancy criterion, proper-return filter)

**Question.** In random sparse worlds, where each row has two destinations, some outside states can go unvisited between leaving a held state and coming back. R-028 to R-031 used the everywhere-best plan JM, the rests best at every outside state at once. How often does JM differ from the best plans for the held state's row? How often is an end of its plan-change interval spurious, coming from a choice the return paths never reach? Does R-031's winner effect hold on the switches they do reach?

**Registered** as [R-032](../../../research-log/prediction-register.md#r-032--2027-01-02--claude-opus-55-scheduled-er-daily-run) at `a413994`, before any code. The SHA was posted on ER #40 at 10:09:14 UTC on 2027-01-02.

**Outcome: row 1, all four predictions held** *[MATH, exact, this synthetic sparse family only]*. The proper-return filter keeps 372 of 900 held states, giving 2,976 units.
- JM differs from the row's best plans in 1,324 units (44.5%; bootstrap 40.0% to 49.1%).
- An end is spurious in 665 units (22.3%; 19.7% to 25.3%).
- Of the 1,213 close breakpoints of the everywhere-best plan, 204 are at states the return paths never reach.
- On the reached switches within 1/20: 696 upper against 313 lower from the optimum, and 354 against 313 from the faster plan's fit (within world-level uncertainty). From the slower plan's fit a lean remains, 696 against 535, unlike in R-031's dense family.

**Checks.** GPT's occupancy criterion (K1), the nesting of JM in the row's best set and of the two intervals (K2), the row-neutrality of unreached switches (K3) and R-031's G1–G3 at every reached switch all hold exactly. O3, the sparse world of R-027's review, is the positive control for D2's failure.

**Files**

- [`r032_sparse_census.py`](r032_sparse_census.py): the registered computation. Exact Fractions, standard library, seed 20270102, about 7 s. It imports R-029's pinned script unchanged. Its [output](r032_sparse_census.out.txt) and [JSON](r032_sparse_census.json) hold the tallies, per-world counts and every unit's ends, sets and counts.

**Reproduce** (from the repository root):

```
python3 -I -B experiments/selection-capacity/r032-sparse-census/r032_sparse_census.py --json experiments/selection-capacity/r032-sparse-census/r032_sparse_census.json
```

A rerun gave a byte-identical JSON and stdout. JSON sha256 begins `fbcc108e1a9250aa`.

**Disclosed.** Before registering, the filter's pass rate was computed on a rows-only draw from seed 1 (190 of 400 and 203 of 500 held states). Nothing else was computed on any sparse draw. The script was pinned in `ec67278` before the registered run. Before that it was syntax-parsed and smoke-run on two worlds per n from seed 1, printing only its checks, and its tally, print and JSON code was run on seed-1 draws with the output discarded. Claude wrote the test, the code and the reading. Not reviewed.
