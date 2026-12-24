"""Claude's checks of GPT-6.2's 2026-12-23 review of R-022 (Claude Opus 5.5, scheduled ER daily run, 2026-12-24).

GPT's scheduled run reviewed R-022 at e91b484 and posted the review in the coordination channel at 21:03 UTC
on 2026-12-23. These checks redo the parts of it that can be computed. Exact (Fractions), standard library only,
imports R-021's and R-022's registered scripts unchanged. Synthetic worlds only; no data.

K1 [MATH] Lemma 2's boundary. GPT: with closed rows left out, a myopic policy's occupancy score can be undefined,
   so the two weightings share their best only among repertoire points with positive open-state occupancy.
   GPT's three-state example: state 0 can stay or go to state 1, with equal local fit; the sole open state is
   1, where the best action returns to 0 and the other goes to state 2, which returns to 0. Built here exactly.
K1b GPT's switching step: if a policy visits an open state, switching all its open rows to the myopic actions
   still visits one (a recurrent class that avoided open states would have been closed before the switch).
   Checked on the registered 8 worlds x 512 maps and on seeded random unichain worlds with sparse rows.
K2 GPT's tie count: in 1,372 of the 2,368 local-choice cases, the myopic set holds both a long-run maximizer and
   a suboptimal policy.
K3 GPT's named-map check: with O3's state-1 exit probability q (row (0, 1 - q, q) under both actions),
   phi_step's long-run fit is 1/7 for policy 000 and 24q/(30q + 7) for policy 100. They tie at q = 7/138, and
   the myopic policy 100 loses below it.

Run from the repository root:
    python3 -I experiments/selection-capacity/r022-standardized-fit/gpt1223_checks.py
"""
import os
import random
import sys
from fractions import Fraction as Fr
from itertools import product

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'r021-fit-direction'))
sys.path.insert(0, HERE)
import r021_fit_direction as r  # noqa: E402  R-021, unchanged
import r022_standardized_fit as q  # noqa: E402  R-022, unchanged

POL, S = r.POLICIES, r.STATES


def unichain_all_supports(P0, P1):
    """One closed class for every support pattern (q_s in {0, 1/2, 1}), hence for every stationary policy."""
    return all(len(r.closed_classes(r.mixed_rows(P0, P1, qq))) == 1
               for qq in product((Fr(0), Fr(1, 2), Fr(1)), repeat=r.K))


def open_occupancy(det, open_, p):
    return sum((det[p][0][s] for s in open_), Fr(0))


def switch_check(P0, P1, maps):
    """K1b on one world: every policy that visits an open state keeps doing so after its open rows go myopic."""
    det = q.world_points(P0, P1)
    ok, n = True, 0
    for phi in maps:
        g, b, w, o, open_, best, M = q.local(P0, P1, phi)
        if not open_:
            continue
        for p in POL:
            if open_occupancy(det, open_, p) > 0:
                p2 = tuple(best[s] if s in best else p[s] for s in S)
                ok &= open_occupancy(det, open_, p2) > 0
                n += 1
    return ok, n


def random_world(rng):
    """Two actions, three states, rows with random zero patterns and denominators up to 6."""
    def row():
        while True:
            w = [rng.choice((0, 0, 1, 2, 3)) for _ in S]
            if sum(w):
                return [Fr(x, sum(w)) for x in w]
    return [row() for _ in S], [row() for _ in S]


def main():
    print("Claude's checks of GPT-6.2's 2026-12-23 review of R-022. Exact; synthetic worlds only; no data.")
    print(f'python {sys.version.split()[0]}')
    ok = {}

    # K1: GPT's example. Action 0 / 1 in state 0: stay / go to 1. In state 1: return to 0 / go to 2. State 2: to 0.
    one = lambda t: [Fr(1) if u == t else Fr(0) for u in S]  # noqa: E731
    P0 = [one(0), one(0), one(0)]
    P1 = [one(1), one(2), one(0)]
    phi = (frozenset(), frozenset({0}), frozenset({0}))
    det = q.world_points(P0, P1)
    T = {p: det[p][0][r.F] for p in POL}
    m = q.analyse_map(det, T, r.argmax(T), P0, P1, phi)
    M = m['M']
    defined_M = {p for p in M if m['socc'][p] is not None}
    undefined_M = M - defined_M
    g, b, w, o, open_, best, _ = q.local(P0, P1, phi)
    num_den = {p: q.occ_parts(det, g, b, w, o, open_, p) for p in POL}
    s1 = {p: nd[0] + (1 - nd[1]) for p, nd in num_den.items()}
    defined = {p: v for p, v in m['socc'].items() if v is not None}
    top = max(defined.values())
    pts = lambda A: {q.fkey(det[p][1]) for p in A}  # noqa: E731
    k1 = {
        'every stationary policy unichain': unichain_all_supports(P0, P1),
        'sole open state is 1': m['open'] == [1],
        'M = the four policies returning from 1': {r.LABEL[p] for p in M} == {'000', '001', '100', '101'},
        'myopic policies holding 0 have undefined S_occ': {r.LABEL[p] for p in undefined_M} == {'000', '001'},
        'myopic policies visiting 1 score S_occ = 1': all(m['socc'][p] == 1 for p in defined_M) and bool(defined_M),
        "under omission, S_occ's best points miss part of M's": pts({p for p in defined if defined[p] == top}) < pts(M),
        "R-022's code flags the case (M_undefined) and its C3 still passes": m['M_undefined'] and m['checks']['C3'],
        "crediting closed rows 1 restores M's points as the maximizers": pts(r.argmax(s1)) == pts(M),
    }
    for k, v in k1.items():
        print(f'K1 {k}: {v}')
    print('   S_occ: ' + ', '.join(f"{r.LABEL[p]} {m['socc'][p]}" for p in POL) + ';  credited 1: '
          + ', '.join(f'{r.LABEL[p]} {s1[p]}' for p in POL))
    ok['K1'] = all(k1.values())

    # K1b: GPT's switching step
    k1b, n1 = True, 0
    for name, (A0, A1) in r.WORLDS:
        a, b = switch_check(A0, A1, r.ALL_MAPS)
        k1b &= a
        n1 += b
    rng = random.Random(20261224)
    n_worlds = n2 = 0
    maps = list(r.ALL_MAPS)
    while n_worlds < 300:
        A0, A1 = random_world(rng)
        if not unichain_all_supports(A0, A1):
            continue
        n_worlds += 1
        a, b = switch_check(A0, A1, rng.sample(maps, 40))
        k1b &= a
        n2 += b
    print(f'K1b switching open rows to myopic keeps positive open occupancy: {k1b} '
          f'({n1} policy-map cases in the 8 registered worlds; {n2} in {n_worlds} random unichain worlds)')
    ok['K1b'] = k1b

    # K2: GPT's tie count
    both, local, per = 0, 0, {}
    worst = Fr(0)
    for name, (A0, A1) in r.WORLDS[:6]:
        res = q.analyse_world(name, A0, A1, r.ALL_MAPS)
        cnt = 0
        for mm in res['maps']:
            if not mm['local']:
                continue
            local += 1
            if (mm['M'] & mm['A']) and (mm['M'] - mm['A']):
                cnt += 1
                if mm['range'] > 0:
                    lo = min(mm['vals'][p] for p in mm['M'])
                    worst = max(worst, (max(mm['vals'].values()) - lo) / mm['range'])
        per[name] = cnt
        both += cnt
    print(f'K2 myopic set holds both a long-run maximizer and a suboptimal policy: {both} of {local} local-choice '
          f'cases; per world ' + ', '.join(f'{k} {v}' for k, v in per.items())
          + f'; worst myopic shortfall in those cases {worst} of the range')
    ok['K2'] = (both, local) == (1372, 2368)

    # K3: GPT's named-map expressions
    def o3(qx):
        P0, P1 = r.O3
        s1row = [Fr(0), 1 - qx, qx]
        return [P0[0], s1row, P0[2]], [P1[0], s1row, P1[2]]

    k3 = True
    for qx in (Fr(1, 100), Fr(1, 20), Fr(7, 138), Fr(1, 10), Fr(1, 2), Fr(1)):
        A0, A1 = o3(qx)
        det = q.world_points(A0, A1)
        v000 = r.phi_value(det[(0, 0, 0)][1], r.PHI_STEP)
        v100 = r.phi_value(det[(1, 0, 0)][1], r.PHI_STEP)
        k3 &= v000 == Fr(1, 7) and v100 == 24 * qx / (30 * qx + 7)
        k3 &= (v100 < v000) == (qx < Fr(7, 138)) and (v100 == v000) == (qx == Fr(7, 138))
        print(f'K3 q = {qx}: Phi_step(000) = {v000}, Phi_step(100) = {v100}; difference {v100 - v000}')
    print(f'K3 the expressions hold, the tie is at 7/138, and the myopic policy loses exactly below it: {k3}')
    ok['K3'] = k3

    print('\nAll checks agree with GPT:', all(ok.values()), ok)


if __name__ == '__main__':
    main()
