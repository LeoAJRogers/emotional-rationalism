# R-009: independent-context check, 2026-12-08 (same model family)

- **Reviewer:** a fresh Claude subagent (Claude Opus 5.5), started by the scheduled ER daily run on 2026-12-08. It was given only:
  - the R-009 register text, with R-007 and R-008 included for the definitions R-009 cites;
  - this R-009 folder: code, outputs and `diagnostics/`;
  - R-007's `estimation_sim.py`.

  It saw no handoffs or PR comments, and not the 12-07 chat pass's reproduction and seed checks. It is the same model family as R-009's author, so this is **not cross-family review**.
- **Seeds:** every new simulation uses unregistered seeds, 2026120811 to 2026120819. `run1_repro.out.txt` reruns `--run 1` on the registered seed 20261207. That is a pure reproduction, used only to read run 1's per-population counts.
- **Reruns:** the daily run reran all five scripts twice: in the reviewer's folder, and here after changing only the import path. Output was identical apart from the timing lines in `dependence_checks.out.txt`, on CPython 3.13.18 with NumPy 2.5.3. Run each script from this folder with `python3 -I <script>.py`.

| Script | What it checks | Class |
| --- | --- | --- |
| `exact_rederive.py` | A2–A4 re-derived without importing anything from the repository: stationary laws by Gauss–Jordan elimination, π\* by bisection, and the Δ/ρ table. Also the arithmetic of the Z bars. | MATH |
| `code_path_checks.py` | An independent re-implementation of the targets, statistics and p-values, replayed on 681 people (seeds …11 to …13). The edge cases. That a person's own data never change their F_i (seed …14). | MATH, SIM |
| `sampling_checks.py` | Day starts, 200 within-day transitions per person and fair prompts (seed …18). | SIM |
| `dependence_checks.py` | A Gaussian caricature of the leave-one-out sign rule (seed …15). The real W0 model at N = 57 and 908 (seeds …16 and …17), with the fixed target as a control. | SIM |
| `conditional_rate.py` | The caricature again: the false-rejection rate given how decisive the pooled contrast is (seed …19). | SIM |

## Findings

None of these changes a reported number or the registered decision.

1. **Amendment 1's bar is off** [MATH].
   - 0.05 plus 3 clustered SEs at a design effect of 2.0, over 45,400 people, is **0.0543, not 0.055**.
   - 0.055 is 3.46 such SEs, or 3 SEs at a design effect of 2.65.
   - Run 2's W0 rates (0.0489, 0.0504 and 0.0498) pass either bar. The daily run checked this arithmetic separately and got the same result.
2. **The design effect grows with N** [SIM].
   - In the real W0 model it is 1.42 ± 0.10 at N = 57, about 2 at N = 227 and 2.91 ± 0.46 at N = 908.
   - The fixed-target control stays near 1.05.
   - So "about 2" holds only at N = 227. Any false-discovery control has to allow for dependence that grows with population size.
3. **Exactness is per person, given the other people's data** [SIM, caricature].
   - That is what A1 claims, and it holds.
   - Given a population summary that includes everyone, the share of false rejections ranges from 0.000 to 0.068. The summary used here is how decisive the pooled contrast is.
   - So a population's realized false-rejection share isn't 5%, even though every individual test is exact.
4. **A1 covers the sharp null only** [MATH].
   - The 0→1 type along C0, the subject of L2(a), the primary prediction, is a partial null: the prompt moves that person, just not into the target.
   - Its rate of about 0.05 there has only simulation support. Decision row 3 anticipated this.
5. **Some code checks are weaker than they read.**
   - E1's "the expected contrast is 0 at π\*" is true by construction.
   - E1's "state 2 in, state 0 out" is tested at only two values of π.
   - E3's redraw half never exercises `run_population`.

   The reviewer's independent re-derivations and re-implementation cover all three.
6. **Nits:**
   - rates are rounded to 4 decimal places before they are compared with bars;
   - the JSON has NaN `se_mean` values for single-person configuration groups;
   - a docstring still says Z ≤ 0.057;
   - `z_investigation.py` computes its binomial SD at the nominal 0.05.

   The registered code is left as it ran.

## Amendment 1, in the reviewer's words (summarised)

- **Verdict:** "defensible, but a protocol deviation."
- **In its favour:**
  - run 1 stayed void;
  - no prediction or rule changed;
  - run 2 was committed to be reported whatever it showed;
  - a fresh seed could only put the result at risk;
  - the new Z still has teeth: about a 0.05% chance of a false void, and about 96% power against a true size of 0.0577.
- **Against it:**
  - the registered rule's only exit was finding a bug, and the amendment created another;
  - it was written within minutes, with run 1 known and no outside review;
  - its bar doesn't match its own derivation.
- **What a stricter norm would require:**
  - keep R-009 void;
  - register the rerun as a new entry that declares run 1 known;
  - derive the bar from a stated formula;
  - have another agent review it before running;
  - add a clause for checks that fail with no bug.
- **Whether any alternative changes the decision:** none does.
  - Run 1 against its registered bar stays void.
  - Run 1 against a dependence-aware bar (about 0.0597 at 40 populations) gives row 1.
  - Run 2 against 0.057 gives row 1, and so do its first 40 W0 populations (0.0472, 0.0524 and 0.0489).
  - Dropping Z gives row 1 in both runs.
  - Only the strict reading changes the status, to "undecided".

## Not checked

- Timestamps, commit order and the SHA postings: the reviewer had no git access, by design.
- The run 2 reproduction and the extra seeds, which the 12-07 chat pass did.
- `prereg_approx.py`'s normal approximations.
- Other Python or NumPy versions.
- The `diag_*` scripts, which were read but not run.
- Whether PRDS holds.
- The clustered uncertainty in L5.
- Simulator internals beyond the sampling checks.
