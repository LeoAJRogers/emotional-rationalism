"""R-024, exploratory and NOT registered: why split 7/10 never parts (worlds whose options differ only in holding).

Written after R-024's registered run (Claude Opus 5.5, 2026-12-25). The run found that no state's stickiness parts
any map in split 7/10, which made P1 fail and decided row 3. Claude's suspicion, written before running this:

  In split, both options at a state leave it for the same places (from 0 and 1 the only exit is state 2, and state 2
  is closed). They differ only in how long the state holds. Call such a world holding-only. Then, for every fit map:
  - by renewal-reward, Phi = sum_s nu_s [(H_s - 1) x_s + y_s] / sum_s nu_s H_s, where nu is the jump chain's stationary
    law (the same for every policy), H_s the expected stay under the policy's option at s, x_s = [s in phi(s)] and
    y_s the chance that leaving s fits;
  - Phi is linear-fractional in each H_s, and sign(dPhi/dH_s) = sign(x_s - Phi): holding s longer never hurts when
    holding fits (x_s = 1) and never helps when it doesn't (x_s = 0);
  - the myopic option at an open state holds longer exactly when x_s = 1, since g_a(s) = x_s + (y_s - x_s)/H_a(s);
  - so the policy that holds longer exactly where holding fits is both myopic and long-run best: nothing parts.
    Mixing a state with staying keeps a world holding-only, so nothing parts at any stickiness either.
  So a parting needs some state whose options lead to different places. Checked here: E1 split is holding-only;
  E2 the renewal formula equals R-021's Phi in split, every map and policy; E3 no parting in seeded random
  holding-only worlds, at four stickiness levels for each state; E4 one destination variant of split, in which
  option 1 at state 0 leads to state 1 instead of 2, counted with R-024's own functions.

Exact, standard library, imports R-021's, R-022's and R-024's scripts unchanged. Run from the repository root:
    python3 -I -B experiments/selection-capacity/r024-other-world-stickiness/r024_explore_holding.py
"""
import os
import random
import sys
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
for _d in ('r021-fit-direction', 'r022-standardized-fit', 'r023-trap-threshold'):
    sys.path.insert(0, os.path.join(BASE, _d))
sys.path.insert(0, HERE)
import r021_fit_direction as r  # noqa: E402  R-021, unchanged
import r022_standardized_fit as z  # noqa: E402  R-022, unchanged
import r024_other_world_stickiness as w  # noqa: E402  R-024, unchanged

POL, S, MAPS = r.POLICIES, r.STATES, r.ALL_MAPS
LAMS = [Fr(0), Fr(1, 2), Fr(9, 10), Fr(99, 100)]


def exits(row, s):
    out = 1 - row[s]
    return tuple(row[t] / out if t != s else Fr(0) for t in S)


def holding_only(P0, P1):
    return all(exits(P0[s], s) == exits(P1[s], s) for s in S)


def renewal_phi(P, phi):
    """Phi from the jump chain: nu solves nu = nu E, E the exit law; stays H_s = 1 / (1 - P(s, s))."""
    E = [list(exits(P[s], s)) for s in S]
    nu = r.stationary(E)
    H = [1 / (1 - P[s][s]) for s in S]
    x = [Fr(int(s in phi[s])) for s in S]
    y = [sum((E[s][t] for t in phi[s]), Fr(0)) for s in S]
    return sum(nu[s] * ((H[s] - 1) * x[s] + y[s]) for s in S) / sum(nu[s] * H[s] for s in S)


def random_holding_world(rng):
    P0, P1 = [], []
    for s in S:
        wts = [rng.randint(1, 3) if t != s else 0 for t in S]
        e = [Fr(v, sum(wts)) for v in wts]
        for P in (P0, P1):
            stay = Fr(rng.randint(0, 9), 10)
            P.append([(1 - stay) * e[t] + (stay if t == s else 0) for t in S])
    return P0, P1


def no_parting(P0, P1):
    """True if, for every state s, stickiness level and local-choice map, the myopic set meets the long-run best."""
    det = z.world_points(P0, P1)
    ok, n = True, 0
    for phi in MAPS:
        g, b, wl, o, open_, best, M = z.local(P0, P1, phi)
        if not open_:
            continue
        F = {p: r.phi_value(det[p][1], phi) for p in POL}
        for s in S:
            m = {p: det[p][0][s] for p in POL}
            x = Fr(int(s in phi[s]))
            for lam in LAMS:
                ok &= not w.evaluate(F, m, x, lam, M)[0]
                n += 1
    return ok, n


def main():
    print('R-024 exploratory (not registered): holding-only worlds. Exact; synthetic worlds only; no data.')
    print(f'python {sys.version.split()[0]}')
    worlds = dict(r.WORLDS)
    P0, P1 = worlds['split 7/10']
    print(f'E1 split 7/10 is holding-only (both options leave each state for the same places): {holding_only(P0, P1)}')
    print('   the other four non-null worlds and O3 holding-only: '
          + ', '.join(f'{k} {holding_only(*v)}' for k, v in r.WORLDS[1:6]))
    e2 = all(r.phi_value(r.repertoire_point([(P1 if p[s] else P0)[s] for s in S])[1], phi)
             == renewal_phi([(P1 if p[s] else P0)[s] for s in S], phi) for p in POL for phi in MAPS)
    print(f'E2 renewal formula = R-021 Phi in split, all 512 maps x 8 policies: {e2}')
    # the myopic option at an open state holds longer exactly when x_s = 1 (split)
    e2b = True
    for phi in MAPS:
        g, b, wl, o, open_, best, M = z.local(P0, P1, phi)
        for s in open_:
            longer = 0 if P0[s][s] > P1[s][s] else 1
            e2b &= (best[s] == longer) == (s in phi[s])
    print(f'E2b in split, the myopic option at every open state holds longer exactly when holding fits: {e2b}')
    ok, n = no_parting(P0, P1)
    print(f'   split itself, by the same test: no parting {ok} ({n} map-state-lam cases)')

    rng = random.Random(20261225)
    all_ok, tot, kept = True, 0, 0
    while kept < 40:
        Q0, Q1 = random_holding_world(rng)
        if not all(len(r.closed_classes(r.mixed_rows(Q0, Q1, qq))) == 1
                   for qq in __import__('itertools').product((Fr(0), Fr(1, 2), Fr(1)), repeat=r.K)):
            continue
        assert holding_only(Q0, Q1)
        ok, n = no_parting(Q0, Q1)
        all_ok &= ok
        tot += n
        kept += 1
    print(f'E3 40 seeded random holding-only worlds: no parting at lam in {[str(x) for x in LAMS]} for any state: '
          f'{all_ok} ({tot} map-state-lam cases)')

    # E4: a destination variant of split: option 1 at state 0 leaves for state 1 instead of state 2
    V0 = [row[:] for row in P0]
    V1 = [row[:] for row in P1]
    V1[0] = [Fr(3, 20), Fr(17, 20), Fr(0)]
    print(f'E4 split with option 1 at state 0 leading to state 1: holding-only {holding_only(V0, V1)}')
    ch, ex = {f'C{k}': True for k in range(1, 7)}, {'grid status = segment status': True}
    for s in S:
        fam = w.analyse_family('split-dest', V0, V1, s, ch, ex)
        sm = w.summarise(fam)
        print(f"   s = {s}: local {sm['local']}; part at lam = 0: {sm['T_grid'][Fr(0)]}; T(1-) {sm['T_limit']}; "
              f"classes " + ', '.join(f"{c} {v}" for c, v in sm['classes'].items() if v)
              + f"; limit types {sm['types']}")
    print(f"   R-024's own checks on the variant (C2-C4, C6 and the segment check): "
          f"{all(ch[k] for k in ('C2', 'C3', 'C4', 'C6')) and all(ex.values())}")


if __name__ == '__main__':
    main()
