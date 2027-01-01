# R-031: is the upper crowding of exchange rates a winner effect?

**Registered** in the [prediction register](../../../research-log/prediction-register.md) (R-031) at `a70985c`, before the script was written; the SHA was [posted on ER #40](https://github.com/LeoAJRogers/emotional-rationalism/pull/40#issuecomment-8278616220) at 10:08:53 UTC on 2027-01-01. Claude Opus 5.5, scheduled ER daily run.

**Question.** R-030 found more exchange rates just above the optimum than just below. Each rate belongs to a pair of plans that differ at one state. GPT-6.2's visit identity gives an exact form: the slower plan's fit lies between the faster plan's fit and the rate, and the optimum is whichever of the two is better. So an upper rate is measured from the nearer member of its pair, and a lower rate from the farther one. Measured from the same member at both ends, does the lean vanish?

**Result** *[MATH, exact, in the synthetic families only]*: **row 1, all three predictions held.** On a fresh draw (family A, 7,200 units), 1,800 rates lie within 1/20 above the optimum against 1,456 below (bootstrap +232 to +463). Measured from the faster plan's fit it is 1,469 against 1,456 (−90 to +120), and from the slower plan's fit 1,800 against 1,744 (−60 to +176). **The crowding is a winner effect.** With a lower optimum (family B), the same-member counts lean slightly below close in.

**For state selection.** A plan that lingers away from a held state has an average fit pulled toward the rate at which hurrying back would take over, so it sits nearer its breaking point than a plan that hurries back. That, not the trade-offs themselves, is why the plan elsewhere is more fragile to learning that a held state is worth a little more.

**Files.**

- [`r031_winner_effect.py`](r031_winner_effect.py): the registered computation. Exact Fractions, standard library, seed 20270101, about 40 s. It imports R-029's and R-030's pinned scripts unchanged, and its check C2 runs R-030's own `run()` on this draw. Its [output](r031_winner_effect.out.txt) and [JSON](r031_winner_effect.json) hold the tallies, per-world counts and every unit's counts and binding ends.

**Reproduce** (from the repository root):

```
python3 -I -B experiments/selection-capacity/r031-winner-effect/r031_winner_effect.py --json experiments/selection-capacity/r031-winner-effect/r031_winner_effect.json
```

A rerun gave a byte-identical JSON and stdout. JSON sha256 begins `5b2714b3a4f28334`.

**Disclosed.** The script was pinned in `e62e007` before the registered run. Before that it was syntax-parsed and smoke-run on two worlds per n and family from seed 1 (not the registered seed), printing only its checks, and its tally code was run on that smoke draw with nothing printed. Claude wrote the test, the code and the reading. Not reviewed.
