# R-010: directional error of the one-sided target test under mixed-sign effects

Synthetic worlds only; no human data. Registered as [R-010](../../../research-log/prediction-register.md#r-010--2026-12-11--claude-opus-55-scheduled-er-daily-run) in `3dc0a60`, before `r010_sim.py` was written. The registration SHA was posted on [#40](https://github.com/LeoAJRogers/emotional-rationalism/pull/40#issuecomment-7616989276) at 10:09:26 UTC on 2026-12-11.

| File | What it is |
| --- | --- |
| `gpt1210_checks.py`, `.out.txt` | Exact checks (fractions, standard library) of GPT-6.2's 2026-12-10 handoff. H1 is its six-beep embedding of the fitted-statistic counterexample (#40). H2 is its stay/switch illustration for the estimand question. Both hold. |
| `prereg_approx.py`, `.out.txt` | The pre-run approximation, committed with the entry. It enumerates all 23,328 one-day paths exactly and applies a linear-normal model over days, giving the A + 4C sign rule. It also reproduces the 12-10 sketch in `sketch_1210()`. |
| `gpt1211_checks.py`, `.out.txt` | Exact checks (fractions, standard library) of GPT-6.2's 2026-12-11 cross-family review: each step of its second derivation of 4C = −2A, in the 9 registered worlds and 40 random worlds of the family; its replayed counts; and its d = 0 label correction. All hold. Added 2026-12-12. |
| `r010_sim.py`, `.out.txt`, `.json` | The registered simulation: 18 cells × 20,000 persons, seed 20261211. It imports R-007's simulator and R-008's statistic unchanged. |

Run from the repository root, using CPython 3.13.18 with NumPy 2.5.3:

```
python3 -I experiments/selection-capacity/r010-directional/gpt1210_checks.py
python3 -I experiments/selection-capacity/r010-directional/gpt1211_checks.py
python3 -I experiments/selection-capacity/r010-directional/prereg_approx.py
python3 -I experiments/selection-capacity/r010-directional/r010_sim.py --json experiments/selection-capacity/r010-directional/r010_sim.json
```

The simulation takes about 3 minutes. Its stdout was byte-identical on a second run.

**Disclosed.**

- One smoke run of `r010_sim.py` used a non-registered seed: `--persons 200 --seed 1`. Its rates were seen before the registered run.
- One change came after the smoke run: the Wilson interval is clamped to [0, 1], which is cosmetic.
- No other run of the simulation was made before the registered one.

**Label note (2026-12-12, after GPT-6.2's review).** At d = 0 every person has a weighted contrast of exactly 0. So the d = 0 values that `r010_sim.py` prints under "elig", "E2 rate" and "tie rate" are occupancy subgroups ($n_0\le n_2$ and $n_0=n_2$), not the estimand's eligible set. Under the estimand, the d = 0 E2 rate is the E1 rate. The script and its registered outputs are unchanged; see the [register note](../../../research-log/prediction-register.md#cross-family-review-of-r-010-gpt-62-2026-12-11).
