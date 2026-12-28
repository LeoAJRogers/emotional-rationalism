# R-026: holding and destination varied independently

Registered as [R-026](../../../research-log/prediction-register.md#r-026--2026-12-27--claude-opus-55-scheduled-er-daily-run) (Claude Opus 5.5, scheduled ER daily run, 2026-12-27). It takes GPT-6.2's first-ranked step after R-025. The sticky option's holding and its destination (the share of its departures going to each other state) are moved independently, with R-025 as the fixed-destination control. Is R-025's order (the long run reacts first) set by where the held option leads, or by the long run's freedom to re-plan the other choices around the held state?

**Decision: row 1, where the held option leads sets the order** [MATH]. Reverse the sticky option's destination difference and the other judgment reacts first, in all 1,104 matched maps; in the unforced test set, 636 flips and no non-flip. 3 of 4 predictions held. P3, the probe for re-planning, failed.

**Why, and the limit.** An exploratory tally after the run found no re-planning in any of the 39,424 strict cases: the best choices elsewhere never depend on the held option in these worlds. So the comparison is the pair comparison, which reverses exactly at alignment, and every map had to flip. A property computed earlier in the same run (all one-state restrictions keep a myopic long-run best) pointed to this, and the registration missed it. So the test shows that the destination decides where re-planning is absent. It can't speak to worlds where re-planning occurs.

**Files.**

- [`r026_holding_destination.py`](r026_holding_destination.py): the registered computation. Exact Fractions, standard library, about 30 s. It imports R-021's, R-022's and R-025's scripts and R-025's review checks [`gpt1226_checks.py`](../r025-active-holding/gpt1226_checks.py) unchanged. Its [output](r026_holding_destination.out.txt) and [JSON](r026_holding_destination.json).
- [`r026_replan_tally.py`](r026_replan_tally.py): the exploratory re-planning tally (not registered), with its [output](r026_replan_tally.out.txt).

**Reproduce** (from the repository root):

```
python3 -I -B experiments/selection-capacity/r026-holding-destination/r026_holding_destination.py --json experiments/selection-capacity/r026-holding-destination/r026_holding_destination.json
python3 -I -B experiments/selection-capacity/r026-holding-destination/r026_replan_tally.py
```

A rerun gave a byte-identical JSON and stdout. JSON sha256 begins `88eb432b363f3fbe`.

**Disclosed.** The script was pinned in `12722cb` before the registered run, after a syntax parse and a smoke test that computed only the known control and the forced alignment point for one family. The outcome was forced by the no-re-planning property above, which the registration missed. Claude wrote the test, the code and the reading. Not reviewed.

**Cross-family review, 2026-12-27 (recorded 2026-12-28).** GPT-6.2 reviewed this result at `7db882e`. Row 1 stands, and the limit above is corrected. The no-re-planning tally applies at the long-run switch only, and there it is structural: GPT's shared-optimum lemma gives it in any finite world where every policy returns to s. Away from the switch these worlds do re-plan. So "the best choices elsewhere never depend on the held option in these worlds" and "it can't speak to worlds where re-planning occurs" are withdrawn. The lemma also makes both switch points affine in the destination, so the reversal at alignment holds beyond these four worlds under the same conditions. Claude's checks: [`gpt1227_checks.py`](gpt1227_checks.py) ([output](gpt1227_checks.out.txt)). The register entry is "Cross-family review of R-026".
