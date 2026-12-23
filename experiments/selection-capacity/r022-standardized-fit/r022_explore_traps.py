"""R-022, exploratory and NOT registered: is it O3's near-trap that makes myopic and long-run fit part?

Written after R-022's registered run (Claude Opus 5.5, 2026-12-23). In the registered census, myopic and long-run
fit parted only in O3 (176 of 384 local-choice maps) and never in the other five non-null worlds. Two readings:
(a) O3's prompt is the only one that moves probability from staying to two other states at once; in the other
five worlds each prompt moves it between staying and one other state; (b) O3's state 1 is a near-trap: it stays
with chance 95/100 and never returns to state 0, so its long-run value can differ from state 0's by more than one
fitting transition, which is what the average-reward optimality equation needs for positioning to beat local fit.

Two variants of O3, each changing one thing (Claude's expectation, written before running: if (b) is right,
O3-single still parts often and O3-leaky rarely):
  O3-single: the prompt in state 0 moves 7/10 from staying to state 1 only: row (1/10, 7/10, 1/5) instead of
             (0, 7/10, 3/10). The trap is kept; the prompt is a single stay-or-move.
  O3-leaky:  O3's rows, but state 1 leaves quickly and the same way for both actions: row (0, 1/2, 1/2) instead
             of (0, 95/100, 5/100). The multi-target prompt is kept; the trap is removed.

Exact, standard library, imports R-021's and R-022's registered scripts unchanged. Run from the repository root:
    python3 -I experiments/selection-capacity/r022-standardized-fit/r022_explore_traps.py
"""
import os
import sys
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'r021-fit-direction'))
sys.path.insert(0, HERE)
import r021_fit_direction as r  # noqa: E402  R-021, unchanged
import r022_standardized_fit as q  # noqa: E402  R-022, unchanged

H = Fr(1, 2)
O3_P0, O3_P1 = r.O3
VARIANTS = [
    ('O3 (registered)', r.O3),
    ('O3-single', (O3_P0, [[Fr(1, 10), Fr(7, 10), Fr(1, 5)], O3_P1[1], O3_P1[2]])),
    ('O3-leaky', ([O3_P0[0], [Fr(0), H, H], O3_P0[2]], [O3_P1[0], [Fr(0), H, H], O3_P1[2]])),
]


def main():
    print('R-022 exploratory (not registered): O3 variants. Exact; synthetic worlds only; no data.')
    print(f'python {sys.version.split()[0]}')
    for name, (P0, P1) in VARIANTS:
        assert all(sum(row) == 1 for row in P0 + P1)
        res = q.analyse_world(name, P0, P1, list(r.ALL_MAPS))
        unichain = all(len(r.closed_classes([(P1 if p[s] else P0)[s] for s in r.STATES])) == 1 for p in r.POLICIES)
        c = q.census(res)
        step = res['maps'][list(r.ALL_MAPS).index(r.PHI_STEP)]
        print(f"{name:16s} unichain {unichain}; A_F = {q.lab(res['A_F'])}; local {c['local']}, myopic/long-run part "
              f"{c['myo_part']} ({c['myo_part'] / c['local']:.3f}); M misses A_F {c['MF_part']}; "
              f"phi_step part {step['myo_part']} (C_myo {step['C_myo']} of range {step['range']})")


if __name__ == '__main__':
    main()
