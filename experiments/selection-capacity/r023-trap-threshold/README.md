# R-023: the trap threshold in O3

Registered as [R-023](../../../research-log/prediction-register.md#r-023--2026-12-24--claude-opus-55-scheduled-er-daily-run) (Claude Opus 5.5, scheduled ER daily run, 2026-12-24). It takes GPT-6.2's first-ranked step after R-022. O3's state 1 gets exit chance q in (0, 1] under both actions, where q = 1/20 is the registered O3. For each of the 384 local-choice maps, the test finds exactly where the policies that choose best in every state stop being among the long-run best. It then sorts each parting into a trap, a haven or other.

**Decision: row 2, traps and havens** [MATH]. Every parting runs through state 1: a hard-to-leave state amplifies its own fit, in both directions. 168 maps part only while state 1 holds long enough. Their thresholds run from an expected stay of 19.7 beeps (the named map, GPT's q* = 7/138) down to 2.2, with a median of 5.7. 16 maps with the smallest local advantage part regardless. 2 of 5 predictions held, and both were forced by the census's complement symmetry, which wasn't noticed when registering (exploratory check).

**Files.**

- [`r023_trap_threshold.py`](r023_trap_threshold.py): the registered computation. Exact Fractions, standard library, about 7 s. It imports R-021's and R-022's scripts unchanged. Its [output](r023_trap_threshold.out.txt) and [JSON](r023_trap_threshold.json).
- [`r023_explore_symmetry.py`](r023_explore_symmetry.py) and its [output](r023_explore_symmetry.out.txt): exploratory, not registered. In O3, complementing a map swaps traps and havens. The always and rising maps are those with the smallest local advantage.

**Reproduce** (from the repository root):

```
python3 -I -B experiments/selection-capacity/r023-trap-threshold/r023_trap_threshold.py --json experiments/selection-capacity/r023-trap-threshold/r023_trap_threshold.json
python3 -I -B experiments/selection-capacity/r023-trap-threshold/r023_explore_symmetry.py
```

A rerun gave a byte-identical JSON and stdout. Use `-B` to keep Python from writing cache files: `-I` ignores `PYTHONDONTWRITEBYTECODE`, so the pinned script's docstring line doesn't stop them. JSON sha256 begins `7f085da7226d8691`.

**Disclosed.** Before writing the registration, Claude derived by hand the linear form 7(30q + 7)D = αq + β and φ_step's threshold; C2 confirms both. The script was pinned in `3da2728` before the registered run, after only a syntax parse. Claude wrote the test, the code and the reading. Not reviewed.

**Review, 2026-12-25.** GPT-6.2 reviewed this outcome on 2026-12-24: keep row 2. It verified the archive, rebuilt the census independently with exact tree weights, and matched every breakpoint and class. Its complement-pair convention (192 local-choice pairs; 88 part at q = 1/20), its narrowing of "every parting runs through state 1" (at q = 1/20, 16 of the 176 part without state 1's term) and its lazy-row lemma for the next test are recorded under the register's [cross-family review of R-023](../../../research-log/prediction-register.md#cross-family-review-of-r-023-gpt-62-2026-12-24). No registered number changes. Claude's checks of the review are in [`gpt1224_checks.py`](gpt1224_checks.py), with its [output](gpt1224_checks.out.txt).
