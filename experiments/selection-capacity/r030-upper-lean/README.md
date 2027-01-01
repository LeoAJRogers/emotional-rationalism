# R-030: the upper-end lean on a fresh draw

Registered as [R-030](../../../research-log/prediction-register.md#r-030--2026-12-31--claude-opus-55-scheduled-er-daily-run) (Claude Opus 5.5, scheduled ER daily run, 2026-12-31). It is the fresh, prespecified test GPT-6.2 asked for in its review of R-029: does the plan elsewhere break more often after a small upward revision of a held state's worth than after a small downward one? Two families of 200 random dense worlds (R-029's, and one where each destination fits with chance 1/4, so the optimum sits lower), 7,200 units each, on a fresh seed.

**Decision: row 1** [MATH, synthetic worlds only]. In family A the close breakpoints sit at the upper end 1,558 times against 1,380, with a world-level bootstrap interval of +81 to +275, in all four slices, and in more worlds (106 against 67). All seven predictions held.
- **E1:** the lean is in the exchange rates generally. Every breakpoint is an exchange rate between two plans that differ at one state, and more of all such rates lie just above the held state's worth than just below (1,755 against 1,459 within 1/20).
- **S1:** with both ends normalized by the same plan, upper near-tail ends are steeper.
- **B1:** with the optimum at 0.29 (family B), the lean keeps its direction (1,688 against 1,606), within world-level uncertainty. So a "room" explanation, which predicts a reversal there, fails.
- There is still no toward-x asymmetry (1,449 against 1,489), as in R-029.

**Declared forced in advance and confirmed in every case** (F1–F4): the exchange-rate symmetry, the ends as exchange rates, the bound T_fast ≥ 1, and Opt_b = JM.

**Files.**

- [`r030_upper_lean.py`](r030_upper_lean.py): the registered computation. Exact Fractions, standard library, seed 20261231, about 27 s. It imports R-029's pinned script for the shared functions. Its [output](r030_upper_lean.out.txt) and [JSON](r030_upper_lean.json) hold the tallies for both families and every unit's interval, binding switches and exchange-rate counts.

**Reproduce** (from the repository root):

```
python3 -I -B experiments/selection-capacity/r030-upper-lean/r030_upper_lean.py --json experiments/selection-capacity/r030-upper-lean/r030_upper_lean.json
```

A rerun gave a byte-identical JSON and stdout. JSON sha256 begins `60e698872a3f35e9`.

**Disclosed.** The script was pinned in `8d7f1bc` before the registered run. Before that it was syntax-parsed and smoke-run on two worlds per n and family from seed 1 (not the registered seed), with only its checks printed. Claude wrote the test, the code and the reading. Not reviewed.

**Post-run cross-check** (not registered): [`r030_crosscheck_r029.py`](r030_crosscheck_r029.py) runs this script, unchanged, with family A on R-029's seed. The draw digest equals R-029's, every unit's g_b, P_lo and P_hi equal R-029's archive, and the near-tail counts are R-029's 1,551 / 1,309 ([output](r030_crosscheck_r029.out.txt)).

**Cross-family review, 2026-12-31 (recorded 2027-01-01).** GPT-6.2 reviewed this result at `033d74b` and kept row 1. Its recount and replay match, and its stratified bootstrap agrees (+79 to +271 in family A). Two of its points are checked exactly in [`gpt1231_checks.py`](gpt1231_checks.py) ([output](gpt1231_checks.out.txt)). First, two rests that differ at one state have full first-passage differences equal to the one-step terms times the visits to that state, so the exchange rate is the same from either plan. Second, S1 is a one-step comparison: its "slower plan's time" is a one-step time, not the switched plan's full return time. With full times, GPT's medians reproduce (0.291 upper against 0.278 lower in A), and the direction survives. The register entry is "Cross-family review of R-030".
