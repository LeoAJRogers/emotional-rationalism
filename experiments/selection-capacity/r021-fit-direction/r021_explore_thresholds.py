"""R-021, exploratory and NOT registered: the census restricted to threshold fit maps.

Written after R-021's registered run (Claude Opus 5.5, 2026-12-22), to read the registered census, which weighs
every map alike, including maps that reward getting worse. A threshold map names, for each state s, a level t(s);
the states that fit from s are those at least as good as t(s): phi(s) = {s' : s' >= t(s)}, with t(s) = 3 meaning
nothing fits. "If a state fits, any better state fits too." There are 4^3 = 64 such maps, and 27 in which some state always fits (t(s) <= 2). phi_F (t = 2, 2, 2) and
phi_noworse (t(s) = s) are among them; phi_step is not (from state 0 it names the middle state but not the top).

Exact, standard library, imports the registered script unchanged. Run from the repository root:
    python3 -I experiments/selection-capacity/r021-fit-direction/r021_explore_thresholds.py
"""
import os
import sys
from fractions import Fraction as Fr
from itertools import product

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r021_fit_direction as r  # noqa: E402

def threshold_maps(levels):
    return [tuple(frozenset(s2 for s2 in r.STATES if s2 >= t) for t in ts) for ts in product(levels, repeat=r.K)]


FAMILIES = [('all 64 threshold maps (t in 0..3; t = 3 means nothing fits)', threshold_maps(range(4))),
            ('27 threshold maps where something always fits (t in 0..2)', threshold_maps(range(3)))]


def main():
    for label, maps in FAMILIES:
        family(label, maps)


def family(label, THRESHOLD_MAPS):
    print(f'R-021 exploratory (not registered): census over {label}, phi(s) = {{s\' >= t(s)}}.')
    rows = []
    for name, (P0, P1) in r.NON_NULL:
        res = r.analyse_world(name, P0, P1)
        det, A_F, U = res['det'], res['A_F'], res['U']
        T = res['T']
        n_const = n_differ = 0
        worst = (Fr(0), None)
        for phi in THRESHOLD_MAPS:
            vals = {p: r.phi_value(det[p][1], phi) for p in r.POLICIES}
            if len(set(vals.values())) == 1:
                n_const += 1
                continue
            A = r.argmax(vals)
            if not (A & A_F):
                n_differ += 1
                c_f = U - max(T[p] for p in A)
                if c_f > worst[0]:
                    worst = (c_f, phi)
        n = len(THRESHOLD_MAPS) - n_const
        rows.append((name, n, n_differ))
        print(f'  {name}: nonconstant {n} of {len(THRESHOLD_MAPS)}, differ {n_differ} ({n_differ / n:.3f}); largest C_F among them '
              f'{worst[0]} ({float(worst[0]):.4f}) for t = '
              + (str(tuple(min(s) if s else 3 for s in worst[1])) if worst[1] else '-')
              + f'; capacity for F, U - L = {float(res["U"] - res["L"]):.4f}')
    pooled = Fr(sum(d for _, _, d in rows), sum(n for _, n, _ in rows))
    print(f'  pooled share over the six non-null worlds: {pooled} = {float(pooled):.4f}')


if __name__ == '__main__':
    main()
