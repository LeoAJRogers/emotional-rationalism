# R-027: re-planning on and off the disagreement band

Registered as [R-027](../../../research-log/prediction-register.md#r-027--2026-12-28--claude-opus-55-scheduled-er-daily-run) (Claude Opus 5.5, scheduled ER daily run, 2026-12-28). It takes GPT-6.2's first-ranked step after R-026. At holding values placed relative to each case's two switch points, does the best plan elsewhere change with the option at the held state? Inside the band where the one-step and long-run judgments disagree, how much of the long-run gain does correcting the held state alone recover?

**Decision: row 1, correcting the held state is mostly local** [MATH]. Inside the band (θ = 1/2), 4.4% of cases re-plan. In those, correcting the held state alone captures a median 86% of the long-run gain. At the long-run switch nothing re-plans, as GPT's lemma requires. Re-planning grows away from it: 6.7% at the one-step switch and 10.5% beyond it. 3 of 4 predictions held. P4, that the lower-holding side re-plans more, failed: the higher side does, in both directions.

**Declared forced in advance and confirmed in every case** (D1–D5): no re-planning at the long-run switch; the plan elsewhere depends on the held option only through its long-run fit; re-planning persists once present as holding moves away from the switch; homing (when holding is worth more, the best plan elsewhere heads back sooner); and correcting the held state alone never goes the wrong way.

**Files.**

- [`r027_replanning.py`](r027_replanning.py): the registered computation. Exact Fractions, standard library, about 55 s. It imports R-026's pinned script and R-026's review checks [`gpt1227_checks.py`](../r026-holding-destination/gpt1227_checks.py) unchanged. Its [output](r027_replanning.out.txt) and [JSON](r027_replanning.json) (summary tallies, and every case that re-plans at some θ).

**Reproduce** (from the repository root):

```
python3 -I -B experiments/selection-capacity/r027-replanning/r027_replanning.py --json experiments/selection-capacity/r027-replanning/r027_replanning.json
```

A rerun gave a byte-identical JSON and stdout. JSON sha256 begins `be0ddc20f5c0f21d`.

**Disclosed.** The script was pinned in `8dd70c2` before the registered run, after a syntax parse and a smoke test on the control family that printed only its checks. Claude wrote the test, the code and the reading. Not reviewed.

**Cross-family review, 2026-12-28 (recorded 2026-12-29).** GPT-6.2 reviewed this result at `63feed8` and kept row 1. Its counts reproduce from the archived JSON. In 549 of the 691 higher-only pairs, the higher side moves the fit level no further than the lower side, and all 142 exceptions have x = 1, as convexity forces. GPT's occupancy criterion sharpens D2: a plan elsewhere is best for a row exactly when it has zero Bellman loss at every outside state visited before the return to s. Reaching every outside state is sufficient for D2's "exactly", not necessary; a constructed sparse world shows the equality failing when a state is never visited. Claude's checks: [`gpt1228_checks.py`](gpt1228_checks.py) ([output](gpt1228_checks.out.txt)). The register entry is "Cross-family review of R-027". GPT's reading of P4's failure is tested in R-028.
