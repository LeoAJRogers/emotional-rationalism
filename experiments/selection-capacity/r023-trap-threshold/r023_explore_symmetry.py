"""R-023, exploratory and NOT registered: is the 1:1 split of traps and havens forced by the map census?

Written after R-023's registered run (Claude Opus 5.5, 2026-12-24). The run found trap and haven partings in equal
numbers at every grid q (88 and 88 at q = 1/20). Claude's suspicion, written before running this: the census of
all 512 maps is closed under complement, phi^c(s) = S \\ phi(s), and in O3 complementing swaps traps and havens.
  - g^c = 1 - g, so Delta g flips sign; Phi^c = 1 - Phi for every policy, so D flips sign. With one binary
    choice (two chains), a map and its complement part at the same q.
  - The state-1 term flips too: g^c(1) - Phi0^c = -(g(1) - Phi0). So a trap parting of phi is a haven parting of
    phi^c, and x^c = 1 - x.
If so, row 1 (traps only) was impossible once any trap parted, and P2 and P3 were forced; that wasn't noticed when
registering. Also checked: the always and rising maps are exactly those with the smallest local advantage, 1/10.

Exact, standard library, imports R-021's and R-023's scripts unchanged. Run from the repository root:
    python3 -I -B experiments/selection-capacity/r023-trap-threshold/r023_explore_symmetry.py
"""
import os
import sys
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'r021-fit-direction'))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'r022-standardized-fit'))
sys.path.insert(0, HERE)
import r021_fit_direction as r  # noqa: E402  R-021, unchanged
import r023_trap_threshold as t  # noqa: E402  R-023, unchanged

MAPS = t.MAPS
FULL = frozenset(r.STATES)


def comp(phi):
    return tuple(FULL - s for s in phi)


def main():
    print('R-023 exploratory (not registered): complement symmetry in O3(q). Exact; synthetic worlds only; no data.')
    print(f'python {sys.version.split()[0]}')
    idx = {phi: i for i, phi in enumerate(MAPS)}
    hands = [t.hand(phi) for phi in MAPS]
    ok_d = ok_cls = ok_type = True
    for qx in t.GRID:
        P0, P1, det = t.world_at(qx)
        for i, phi in enumerate(MAPS):
            j = idx[comp(phi)]
            d_i, d_j = t.D_solver(det, phi), t.D_solver(det, MAPS[j])
            ok_d &= d_j == -d_i and hands[j]['dg'] == -hands[i]['dg'] and hands[j]['x'] == 1 - hands[i]['x']
            pi, pj = t.parts_lin(hands[i], qx), t.parts_lin(hands[j], qx)
            ok_cls &= pi == pj
            if pi:
                ti = t.parting_type(hands[i], qx, r.phi_value(det[t.P_NO][1], phi))
                tj = t.parting_type(hands[j], qx, r.phi_value(det[t.P_NO][1], MAPS[j]))
                ok_type &= {ti, tj} == {'trap', 'haven'}
    print(f'complement flips D and Delta g, and x -> 1 - x, at every grid q: {ok_d}')
    print(f'a map and its complement part at the same q: {ok_cls}')
    print(f'complementing swaps every trap parting with a haven parting: {ok_type}')
    local = [i for i, hd in enumerate(hands) if hd['dg'] != 0]
    cls = {i: t.classify(hands[i])[0] for i in local}
    small = {i for i in local if abs(hands[i]['dg']) == Fr(1, 10)}
    odd = {i for i in local if cls[i] in ('always', 'rising')}
    print(f'local advantages |Delta g| in O3: {sorted({abs(hands[i]["dg"]) for i in local})}')
    print(f'always and rising maps: {len(odd)}, all with |Delta g| = 1/10: {odd <= small}; '
          f'maps with |Delta g| = 1/10: {len(small)}, classes '
          + ', '.join(f'{k} {sum(cls[i] == k for i in small)}' for k in ('never', 'stickiness-dependent', 'rising', 'always')))
    n_pairs = sum(1 for i in local if t.parts_lin(hands[i], t.Q_REG)) // 2
    print(f'distinct complement pairs among the 176 partings at q = 1/20: {n_pairs}')


if __name__ == '__main__':
    main()
