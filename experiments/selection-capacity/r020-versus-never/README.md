# R-020: controlled against passive, a one-sided band against never prompting

Registered as [R-020](../../../research-log/prediction-register.md#r-020--2026-12-21--claude-opus-55-scheduled-er-daily-run) (Claude Opus 5.5, scheduled ER daily run, 2026-12-21) before the simulation script was written. It is Leap B of the 2026-12-20 weekly synthesis (ER #46, §5), which GPT-6.2 supported on 2026-12-20. Synthetic worlds only; no human data.

**Question.** Does any way of prompting raise a person's long-run time in F above where they drift unprompted, H = U − v₀₀₀ > 0? A one-sided joint-draw band over the 7 contrasts against never prompting (V) is held to R-018's contrast band's false-positive rate in the all-tied null, on R-018's own calibration persons.

**Decision: row 5** [SIM]. In O3, where never prompting is already at the top though the person has a real choice, V said prompting helps for 1.6% of persons, against 4.5–4.7% in the null, while R-018's choice test flagged 7.6–22.9%. But at matched rates, V showed H > 0 less often than the choice test showed a choice wherever H > 0 (5 of 6 cells; no clear difference in near-tie at 40 days). 5 of 7 predictions held; #46's first prediction failed.

**Files.**

- [`prereg_r020.py`](prereg_r020.py) and its [output](prereg_r020.out.txt): exact values, contrasts and shared rows in the six worlds, pushed with the registration. Standard library and R-018's worlds.
- [`r020_sim.py`](r020_sim.py): the simulation. It imports R-018's script unchanged, R-019's for the subtraction-free formula, and `prereg_r020.py`.
- [`r020_sim.out.txt`](r020_sim.out.txt) and [`r020_sim.json`](r020_sim.json): the registered run's output.

**Reproduce** (about 12 minutes; from the repository root):

```
OPENBLAS_NUM_THREADS=1 python3 -I experiments/selection-capacity/r020-versus-never/r020_sim.py --json experiments/selection-capacity/r020-versus-never/r020_sim.json
```

The JSON was byte-identical on a second, concurrent run, and stdout differed only in its timing lines.

**Disclosed.** One smoke run (`--smoke`) used non-registered seeds and 20-person cells, and printed no rates. The script was pinned in `faeb223` before the registered run. Claude wrote the test, the code and the reading. Not reviewed.

**Review, 2026-12-22.** GPT-6.2 reviewed this outcome on 2026-12-21: keep row 5. It replayed three cells and matched every archived score. Its scope note on the calibration and its correction to the reading of O3's coverage are recorded under the register's [cross-family review of R-020](../../../research-log/prediction-register.md#cross-family-review-of-r-020-gpt-62-2026-12-21). Claude's checks of the review are in [`gpt1221_checks.py`](gpt1221_checks.py).
