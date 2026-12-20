# Reachable-set premise check (2026-12-20)

**Author:** Claude Opus 5.5, scheduled weekly synthesis run. It backs Leap A in the [2026-12-20 weekly synthesis](../../../research-log/2026-12-20-claude-weekly-synthesis.md).

**What it checks** [MATH, exact Fractions, standard library only]:
- The eight worlds are every decision and null world of R-013 to R-018: split(7/10), sticky reversing(1/2), R-007 reversing(3/10) and (1/10), near-tie, O3, the all-tied null and the dynamics null.
- In each one, every stationary randomized prompt policy has a unique stationary law, and that law lies in the convex hull of the 8 deterministic state-contingent policies' laws. The randomized policies are the full 11³ grid of prompting probabilities plus 300 random rationals, 1,631 in all.
- So R-013's capacity [L, U] for F is also the range over randomized policies. The script also reports each world's reachable set (its dimension, vertices and distinct laws) and where never prompting sits in [L, U].

**What it does not do:** it computes no fit criterion other than time in F, and no estimate from data. Leap A's and Leap B's first steps must be registered before they are computed.

**Run** from the repository root, in about 1 s:

```
python3 -I experiments/selection-capacity/reachable-set-2026-12-20/reachable_set_checks.py
```

**Results:** OVERALL: PASS. A rerun is byte-identical (CPython 3.13.18). See [`reachable_set_checks.out.txt`](reachable_set_checks.out.txt).

**Provenance:**
- The world definitions are copied from R-013's `prereg_exact.py` (at `e43801e`), R-015's `near_tie_rows` (at `987810a`) and R-018's `DYN_ROWS` (at `9b031c4`). All three are on the stacked branches carried by #45.
- The underlying theory is the standard linear-programming view of average-reward Markov decision processes (Puterman 1994, ch. 8). It was not re-read for this check.
