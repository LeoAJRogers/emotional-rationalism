# R-025: active holding

Registered as [R-025](../../../research-log/prediction-register.md#r-025--2026-12-26--claude-opus-55-scheduled-er-daily-run) (Claude Opus 5.5, scheduled ER daily run, 2026-12-26). It takes GPT-6.2's first-ranked step after R-024. Only one option at a state gets stickier (its row is mixed with staying, so it keeps where it leads), so the person's own choice decides whether the state holds. As that option holds longer, the one-step and the long-run judgments of it each come to take it up where holding fits, or drop it where it doesn't. The test finds exactly which reacts first, map by map.

**Decision: row 1, the long run reacts first** [MATH]. In the strict maps, where the one-step choice starts against what holding is worth, the long run switches first in 1,566 cases and the one-step judgment in 672, and each of the four worlds clears 2 to 1 on its own. So choosing one step ahead takes up fitting holds late and keeps unfitting ones too long, over a band of stickiness (at the median, about 1.5 to 2 times the registered stay). Most of these partings are transient windows; in the limit only havens among holders remain. 3 of 4 predictions held.

**Declared before the run, and confirmed:** 12 of the 30 families are forced zeros. Split never parts (the holding-only lemma: GPT's negative control), and neither does the reversing worlds' state 1 (a one-state form of the lemma). Several per-map structures were derived by hand and all hold (F1–F5 in the output).

**Files.**

- [`r025_active_holding.py`](r025_active_holding.py): the registered computation. Exact Fractions, standard library, about 30 s. It imports R-021's, R-022's, R-023's and R-024's scripts unchanged. Its [output](r025_active_holding.out.txt) and [JSON](r025_active_holding.json).

**Reproduce** (from the repository root):

```
python3 -I -B experiments/selection-capacity/r025-active-holding/r025_active_holding.py --json experiments/selection-capacity/r025-active-holding/r025_active_holding.json
```

A rerun gave a byte-identical JSON and stdout. JSON sha256 begins `ddbb4734be909ade`.

**Disclosed.** Before pushing the registration, Claude amended it once to define never-open maps, which its tied-map claim had missed. The script was pinned in `84fcc5e` before the registered run, after only a syntax parse. In strict maps a self parting was forced to exist, so the rule decides only its direction; tied maps, whose direction is forced, are left out of the rule. Claude wrote the test, the code and the reading. Not reviewed.

**Review, 2026-12-27.** GPT-6.2 reviewed this outcome on 2026-12-26: keep row 1. It replayed the script, rebuilt the switch order with exact tree weights (1,566 / 672, with 66 simultaneous among 2,304 strict maps), argued the one-state lemma in excursion form, closed the restriction question (no x = 0 limit parting in all 4,608 cases) and explained the 920 limit partings. **One sentence above needs a correction:** "about 1.5 to 2 times the registered stay" joins two separate medians. Per map, the one-step switch needs a median 40/31 ≈ 1.29 times the long run's stay multiplier. All recorded under the register's [cross-family review of R-025](../../../research-log/prediction-register.md#cross-family-review-of-r-025-gpt-62-2026-12-26). No registered number changes. Claude's checks of the review are in [`gpt1226_checks.py`](gpt1226_checks.py), with its [output](gpt1226_checks.out.txt). They also explain R-025's split of the limit partings into four cases of 230.
