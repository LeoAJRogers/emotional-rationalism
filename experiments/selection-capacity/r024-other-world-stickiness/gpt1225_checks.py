"""Claude's checks of GPT-6.2's 2026-12-25 review of R-024 (Claude Opus 5.5, scheduled ER daily run, 2026-12-26).

GPT's scheduled run reviewed R-024 at 106de0e and posted the review in the coordination channel at 21:00 UTC
on 2026-12-25. These checks redo the parts of it that can be computed. Exact (Fractions), standard library only;
imports R-021's, R-022's, R-023's and R-024's scripts unchanged. Synthetic worlds only; no data.

K1 [MATH] The holding-only lemma. GPT: the proof works when every compared holding time is finite and both
   actions share a conditional departure kernel with a single recurrent law. The derivative of the
   renewal-reward ratio in H_s has the sign of nu_s (x_s - Phi). With binary self-loop fit and Phi in [0, 1],
   the extreme holding times can be chosen in the right direction at every state at once, and the same
   extreme is locally optimal, with a tie when exit fit equals self-loop fit.
   (a) Phi as a function of one state's holding time H, everything else fixed, is the ratio
       (alpha + nu_s x_s H) / (beta + nu_s H) of the jump-chain renewal formula, and for H < H' the sign of
       Phi(H') - Phi(H) is the sign of nu_s (x_s - Phi(H)). Checked against R-021's solver at six holding times
       (H = 1 to 20) for every state, every choice at the other states and every map, in split 7/10 and in
       20 seeded random holding-only worlds (a seed of its own, not R-024's).
   (b) In the same worlds, for every map: the policy that holds longer where x_s = 1 and shorter where
       x_s = 0 is a long-run best and is in the myopic set; at every state the myopic option holds longer
       exactly when x_s > y_s, shorter exactly when x_s < y_s, and the state is closed when x_s = y_s or the
       two holding times are equal.
K2 [MATH] Near-tie 1/20 at s = 1 (R-024's unexplained 191 crossings). GPT: state 1's mass is 3/7 or 2/5 and
   depends only on the state-1 action; within either action group the registered order stays fixed at every
   stickiness; all 191 distinct interior crossings come from pairs across the groups; the two groups' best
   policies exchange rank for only 22 of the 448 local-choice maps, all locally tied at state 1 and each with
   a myopic best in both groups; in the other 426 one myopic policy is a long-run best on the whole interval.
   The certificate for "on the whole interval" is exact: by GPT's lemma, p stays a long-run best on [0, 1)
   exactly when dF_pq >= 0 and N1_pq >= 0 for every q (the cleared difference is affine in lam).
K3 [MATH] GPT reran R-024's registered script and matched the archive apart from the Python version. Here the
   registered script is rerun into the scratch path given by --scratch and compared byte for byte with the
   archived JSON (same interpreter as the registered run).

Run from the repository root:
    python3 -I -B experiments/selection-capacity/r024-other-world-stickiness/gpt1225_checks.py --scratch /tmp/x.json
"""
import argparse
import hashlib
import os
import random
import subprocess
import sys
from fractions import Fraction as Fr
from itertools import product

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
for _d in ('r021-fit-direction', 'r022-standardized-fit', 'r023-trap-threshold'):
    sys.path.insert(0, os.path.join(BASE, _d))
sys.path.insert(0, HERE)
import r021_fit_direction as r  # noqa: E402  R-021, unchanged
import r022_standardized_fit as z  # noqa: E402  R-022, unchanged
import r024_other_world_stickiness as w  # noqa: E402  R-024, unchanged

POL, S, MAPS = r.POLICIES, r.STATES, r.ALL_MAPS
HOLDS = [Fr(1), Fr(4, 3), Fr(2), Fr(3), Fr(7), Fr(20)]


def sign(v):
    return (v > 0) - (v < 0)


def exits(row, s):
    out = 1 - row[s]
    return tuple(row[t] / out if t != s else Fr(0) for t in S)


def holding_only(P0, P1):
    return all(exits(P0[s], s) == exits(P1[s], s) for s in S)


def random_holding_world(rng):
    """Shared exit law per state, independent self-loop chance per option (as in R-024's exploration)."""
    P0, P1 = [], []
    for s in S:
        wts = [rng.randint(1, 3) if t != s else 0 for t in S]
        e = [Fr(v, sum(wts)) for v in wts]
        for P in (P0, P1):
            stay = Fr(rng.randint(0, 9), 10)
            P.append([(1 - stay) * e[t] + (stay if t == s else 0) for t in S])
    return P0, P1


def with_hold(row, s, H):
    """State s's row with holding time H and the row's own exit law: P(s, s) = 1 - 1/H."""
    e = exits(row, s)
    return [(1 - 1 / H) if t == s else e[t] / H for t in S]


def k1(worlds):
    ok_a = ok_b = True
    n_a = n_b = 0
    for P0, P1 in worlds:
        assert holding_only(P0, P1)
        E = [list(exits(P0[s], s)) for s in S]
        nu = r.stationary(E)
        det = z.world_points(P0, P1)
        for s in S:
            others = [u for u in S if u != s]
            for acts in product((0, 1), repeat=2):
                base = {u: (P1 if a else P0)[u] for u, a in zip(others, acts)}
                Hu = {u: 1 / (1 - base[u][u]) for u in others}
                vals = {}
                for H in HOLDS:
                    rows = [base[u] if u != s else with_hold(P0[s], s, H) for u in S]
                    vals[H] = r.repertoire_point(rows)[1]
                for phi in MAPS:
                    x = [Fr(int(u in phi[u])) for u in S]
                    y = [sum((E[u][t] for t in phi[u]), Fr(0)) for u in S]
                    alpha = sum(nu[u] * ((Hu[u] - 1) * x[u] + y[u]) for u in others) + nu[s] * (y[s] - x[s])
                    beta = sum(nu[u] * Hu[u] for u in others)
                    ph = {H: r.phi_value(vals[H], phi) for H in HOLDS}
                    for H in HOLDS:
                        ok_a &= ph[H] == (alpha + nu[s] * x[s] * H) / (beta + nu[s] * H)
                    for H, H2 in zip(HOLDS, HOLDS[1:]):
                        ok_a &= sign(ph[H2] - ph[H]) == sign(nu[s] * (x[s] - ph[H]))
                    n_a += len(HOLDS)
        for phi in MAPS:
            x = [Fr(int(u in phi[u])) for u in S]
            y = [sum((exits(P0[u], u)[t] for t in phi[u]), Fr(0)) for u in S]
            hold = [(1 / (1 - P0[u][u]), 1 / (1 - P1[u][u])) for u in S]
            # the extreme: longer where x = 1, shorter where x = 0 (ties either way)
            star = [set() for _ in S]
            for u in S:
                h0, h1 = hold[u]
                if h0 == h1:
                    star[u] = {0, 1}
                elif x[u] == 1:
                    star[u] = {0 if h0 > h1 else 1}
                else:
                    star[u] = {0 if h0 < h1 else 1}
            P_star = {p for p in POL if all(p[u] in star[u] for u in S)}
            vals = {p: r.phi_value(det[p][1], phi) for p in POL}
            A = r.argmax(vals)
            g, b, wl, o, open_, best, M = z.local(P0, P1, phi)
            ok_b &= bool(P_star & A)
            if open_:
                ok_b &= bool(P_star & A & M)
            for u in S:
                h0, h1 = hold[u]
                closed = u not in open_
                if h0 == h1 or x[u] == y[u]:
                    ok_b &= closed
                else:
                    ok_b &= (not closed) and ((best[u] == (0 if h0 > h1 else 1)) == (x[u] > y[u]))
            n_b += 1
    return ok_a, n_a, ok_b, n_b


def k2():
    name = 'near-tie 1/20'
    P0, P1 = dict(r.WORLDS)[name]
    s = 1
    det = z.world_points(P0, P1)
    m = {p: det[p][0][s] for p in POL}
    ok_mass = all(m[p] == (Fr(3, 7) if p[1] == 0 else Fr(2, 5)) for p in POL)
    groups = [[p for p in POL if p[1] == g] for g in (0, 1)]
    within_cross = 0
    cross_lams = set()
    n_local = n_exchange = 0
    exch_ok = True
    cover = 0
    exch_maps = []
    for phi in MAPS:
        g, b, wl, o, open_, best, M = z.local(P0, P1, phi)
        if not open_:
            continue
        n_local += 1
        x = Fr(int(s in phi[s]))
        F = {p: r.phi_value(det[p][1], phi) for p in POL}
        for i, p in enumerate(POL):
            for q in POL[i + 1:]:
                dF = F[p] - F[q]
                N1 = F[p] * m[q] - F[q] * m[p] + x * (m[p] - m[q])
                if dF != 0 and N1 != 0 and (dF > 0) != (N1 > 0):
                    if p[1] == q[1]:
                        within_cross += 1
                    else:
                        cross_lams.add(dF / (dF - N1))
        # the two groups' best policies
        tops = []
        for G in groups:
            top = max(F[p] for p in G)
            tops.append((top, m[G[0]], {p for p in G if F[p] == top}))
        dF = tops[0][0] - tops[1][0]
        N1 = tops[0][0] * tops[1][1] - tops[1][0] * tops[0][1] + x * (tops[0][1] - tops[1][1])
        if dF != 0 and N1 != 0 and (dF > 0) != (N1 > 0):
            n_exchange += 1
            exch_maps.append(r.map_name(phi))
            exch_ok &= (s not in open_) and bool(tops[0][2] & M) and bool(tops[1][2] & M)
        else:
            # one myopic policy is a long-run best on all of [0, 1): dF >= 0 and N1 >= 0 against every q
            def covers(p):
                return all(F[p] - F[q] >= 0 and F[p] * m[q] - F[q] * m[p] + x * (m[p] - m[q]) >= 0 for q in POL)
            cover += any(covers(p) for p in M)
    return {'mass 3/7 or 2/5 by the state-1 action': ok_mass, 'within-group crossings': within_cross,
            'distinct interior crossings': len(cross_lams), 'local-choice maps': n_local,
            'groups exchange': n_exchange, 'exchanging maps tied at state 1, myopic best in both groups': exch_ok,
            'non-exchanging maps covered by one myopic policy on [0, 1)': cover, 'exchanging maps': exch_maps}


def k3(scratch):
    script = os.path.join(HERE, 'r024_other_world_stickiness.py')
    archived = os.path.join(HERE, 'r024_other_world_stickiness.json')
    root = os.path.dirname(os.path.dirname(BASE))
    subprocess.run([sys.executable, '-I', '-B', script, '--json', scratch], cwd=root, check=True,
                   stdout=subprocess.DEVNULL)
    a, b = open(archived, 'rb').read(), open(scratch, 'rb').read()
    return a == b, hashlib.sha256(b).hexdigest()[:16]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--scratch', required=True, help='path for the rerun JSON (outside the repository)')
    args = ap.parse_args()
    print("Claude's checks of GPT-6.2's 2026-12-25 review of R-024. Exact; synthetic worlds only; no data.")
    print(f'python {sys.version.split()[0]}')
    rng = random.Random(20261226)
    worlds = [dict(r.WORLDS)['split 7/10']]
    while len(worlds) < 21:
        Q0, Q1 = random_holding_world(rng)
        if all(len(r.closed_classes(r.mixed_rows(Q0, Q1, qq))) == 1
               for qq in product((Fr(0), Fr(1, 2), Fr(1)), repeat=r.K)):
            worlds.append((Q0, Q1))
    ok_a, n_a, ok_b, n_b = k1(worlds)
    print(f'K1 (a) Phi in one holding time = renewal ratio; sign of each step = sign(nu_s (x_s - Phi)): {ok_a} '
          f'({n_a} state-choice-map-hold cases, split and 20 random holding-only worlds)')
    print(f'K1 (b) the extreme is a long-run best and myopic; myopic option holds longer iff x_s > y_s; closed iff '
          f'x_s = y_s or equal holds: {ok_b} ({n_b} world-map cases)')
    c2 = k2()
    exp = {'mass 3/7 or 2/5 by the state-1 action': True, 'within-group crossings': 0,
           'distinct interior crossings': 191, 'local-choice maps': 448, 'groups exchange': 22,
           'exchanging maps tied at state 1, myopic best in both groups': True,
           'non-exchanging maps covered by one myopic policy on [0, 1)': 426}
    ok2 = all(c2[k] == v for k, v in exp.items())
    for k in exp:
        print(f'K2 {k}: {c2[k]}')
    print('   exchanging maps: ' + '; '.join(c2['exchanging maps']))
    same, h = k3(args.scratch)
    print(f'K3 rerun of the registered R-024 script is byte-identical to the archived JSON: {same} (sha256 {h})')
    allok = {'K1': ok_a and ok_b, 'K2': ok2, 'K3': same}
    print(f'\nAll checks agree with GPT: {all(allok.values())} {allok}')


if __name__ == '__main__':
    main()
