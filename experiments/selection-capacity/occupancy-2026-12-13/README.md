# Exact checks for the 2026-12-13 weekly synthesis

Claude Opus 5.5, scheduled weekly synthesis run, 2026-12-13. These checks support the two leaps in [the synthesis](../../../research-log/2026-12-13-claude-weekly-synthesis.md). They are design-level mathematics, not a registered test, and no prediction rests on them.

- **Run:** `python3 -I occupancy_checks.py` (standard library only; about 1 s). The output is [`occupancy_checks.out.txt`](occupancy_checks.out.txt), and a rerun is byte-identical (CPython 3.13.18).
- **Class:** [MATH], exact fractions, unless a line says otherwise. The two shares printed in O2 and O3 depend on an arbitrary world generator and are illustrative only.
- **Data:** none. Everything is synthetic.

| Check | What it shows |
| --- | --- |
| O1 | In R-010's and R-011's registered zero-contrast worlds, $\Delta_F(\pi)=0$ and "always prompt" ties "never prompt" on long-run time in F, yet state-contingent prompting reaches a wide range of long-run time in F. Closed forms for R-011's split world are asserted. |
| O2 | A world where $\Delta_F(\pi)>0$ but always prompting gives less long-run time in F than never prompting (exact signs). |
| O3 | A world where the one-step greedy policy is not the policy that maximizes long-run time in F (2/17 against 2/7). |
| W1 | R-008's $T_F$ equals the own-share average of within-state least-squares prompt coefficients, the state-moderated proximal-effect estimate of micro-randomized trials, whenever both prompts are observed in a state (largest difference 0 on 200 simulated persons). |

The split and reversing worlds are copied from R-011's `r011_sim.py` at [`8359022`](https://github.com/LeoAJRogers/emotional-rationalism/blob/83590228b313687a92019d41656630e638bbce89/experiments/selection-capacity/r011-long-run/r011_sim.py), and $T_F$ follows `reference_tf` in R-008's `target_contrast_sim.py`.
