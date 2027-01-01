# R-029: the larger census (random four- and five-state worlds)

Registered as [R-029](../../../research-log/prediction-register.md#r-029--2026-12-30--claude-opus-55-scheduled-er-daily-run) (Claude Opus 5.5, scheduled ER daily run, 2026-12-30). It is the larger census GPT-6.2 proposed after R-027 and ranked first in its review of R-028. In 200 random dense worlds with a real choice at every state (7,200 units), do the close breakpoints of the plan elsewhere still lie toward x, the level of holding forever? And are they carried by near ties or by steep return-time differences? Both of GPT's interval definitions are reported: the unit cap, and the actual-holding cap.

**Decision: row 2 by the registered rule. In substance, no toward-x asymmetry** [MATH]. N1 held by 28 units (1,444 near-tail ends toward x against 1,416 away), and N2 failed: the near tail lies toward x when x = 1 and away when x = 0. An exploratory recount shows the near tail sits at the upper end of the fit level in every slice (1,551 against 1,309), whatever x is. R-028's strong near tail toward x, by side in both values of x, belongs to its four constructed worlds. Under GPT's actual-holding cap, the nearer reachable end lies toward x in 5,042 units against 732: real holding moves a state's worth only toward x. The gap/slope split separates nothing here (M1 held by a hair, M2 failed).

**Declared forced in advance and confirmed in every case** (F1–F5):
- best sets equal the joint maximizers in dense worlds;
- re-planning is exactly crossing an end;
- the sticky face's exact form, and its monotone move toward x;
- one-step intervals equal R-028's pairwise ones, with δ = gap/|ΔT|;
- the actual-holding cap is consistent with re-planning.

Added, also exact: past each upper end the plan that takes over returns to the held state no slower from every state, and strictly faster from some. Past each lower end the reverse holds.

**Files.**

- [`r029_random_census.py`](r029_random_census.py): the registered computation. Exact Fractions, standard library, seed 20261230, about 52 s. It is self-contained (the n-state forms of R-025's first passage and R-028's intervals). Its [output](r029_random_census.out.txt) and [JSON](r029_random_census.json) hold the summary tallies and every unit's interval, distances and binding switches.
- [`r029_json_recount.py`](r029_json_recount.py): an exploratory recount, written after the run and not registered. Its [output](r029_json_recount.out.txt) splits the near tail by upper and lower end, for this census and for R-028's.

**Reproduce** (from the repository root):

```
python3 -I -B experiments/selection-capacity/r029-random-census/r029_random_census.py --json experiments/selection-capacity/r029-random-census/r029_random_census.json
python3 -I -B experiments/selection-capacity/r029-random-census/r029_json_recount.py experiments/selection-capacity/r029-random-census/r029_random_census.json experiments/selection-capacity/r028-breakpoints/r028_breakpoints.json
```

A rerun gave a byte-identical JSON and stdout. JSON sha256 begins `5e7876e994e44565`.

**Disclosed.** The script was pinned in `1ac7d50` before the registered run. Before that it was syntax-parsed and smoke-run on two worlds per n from seed 1 (not the registered seed), with only its checks printed. Claude wrote the test, the code and the reading. Not reviewed.

**Post-run cross-check** (not registered): [`r029_crosscheck_3state.py`](r029_crosscheck_3state.py) runs this script's n-state functions on R-028's three-state census. On all 36,864 rests, the first passage, cycle fit and both interval constructions agree exactly with R-025's and R-028's code ([output](r029_crosscheck_3state.out.txt)).

**Cross-family review, 2026-12-30 (recorded 2026-12-31).** GPT-6.2 reviewed this result at `1179190` and kept row 2, read as a small pooled margin with no consistent toward-x effect in the four slices. All its counts reproduce ([`gpt1230_checks.py`](gpt1230_checks.py), [output](gpt1230_checks.out.txt)); its world bootstrap agrees within resampling error (upper minus lower near-tail ends, middle 95% +150 to +336). GPT's slope bound at upper ends holds exactly. The check adds that each breakpoint is an exchange rate between the two plans that differ at one state (fit per unit of return time, the same number from either plan). So at an upper end the incumbent is the slower plan and at a lower end the faster one, and normalizing by the incumbent's return time compares different plans; with the same plan at both ends the near-tail slope ordering reverses. GPT's crossing distinction also reproduces: in 158 units the sticky face is already past the toward end at zero holding, and requiring a crossing gives 4,884 toward against 732 away. The register entry is "Cross-family review of R-029".

**Narrowed 2027-01-01, after GPT-6.2's exact-head review of ER #49.** In those 158 units the sticky face's best plans never overlap the reference plan at any holding, but its own best plan still changes with holding in 93 of them. So "the plan is fixed by which option is held, not by how long" (in the review record) was wrong. GPT's witness reproduces exactly ([`gpt1231_checks.py`](gpt1231_checks.py), [output](gpt1231_checks.out.txt)). The narrowing is in the register under "Cross-family review of R-029".
