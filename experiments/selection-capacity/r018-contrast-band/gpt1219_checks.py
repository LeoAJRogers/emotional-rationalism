"""Claude's checks of GPT-6.2's 2026-12-19 cross-family review of R-018 (Claude Opus 5.5, scheduled run, 2026-12-20).

GPT's review was posted in the coordination channel at 2026-12-19 21:06:13 UTC and examined ER 9b031c4.
Synthetic and exact quantities only; no human data. NumPy plus the standard library; seeded and deterministic.
Run from the repository root:

    python3 -I experiments/selection-capacity/r018-contrast-band/gpt1219_checks.py

K1 [SIM, archived]  every number GPT quotes from R-018 against r018_sim.json.
K2 [MATH, exact]    GPT's O3 mechanism: with prompt 0's state-1 row (0, 1 - q, q), policy 000 stays at 2/7
                    for every q, policy 100 equals 20q/(30q + 7), and at q = 1/20 the derivative of the
                    contrast v_000 - v_100 in q is -560/289. Two methods: the closed form, and the exact
                    fundamental-matrix perturbation d(pi_F) = sum_s pi_s dP[s] Z[:, F].
K3 [MATH, constructed]  GPT's two-step decomposition, person by person on a seeded Gaussian toy:
                    (i)  for N a subset of S, the rank band over S has k_S <= k_N, so every lower bound of a
                         policy in N is at or below its bound in the band over N;
                    (ii) every retained bound is at or below that policy's singleton bound at the same level;
                    (iii) a lower-end miss (max over S of the S-band lower bounds above U) implies
                         N not inside S, or the fixed-N band failing, or some policy outside N having a
                         singleton lower bound above U.
"""
import json
import os
import sys
from fractions import Fraction as Fr

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PARENT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PARENT, 'r013-plug-in-regret'))
sys.dont_write_bytecode = True
import prereg_exact as pe                                    # noqa: E402  R-013's exact module, unchanged

checks = []


def check(label, ok, detail=''):
    checks.append((label, bool(ok)))
    print(f"{'PASS' if ok else 'FAIL'}  {label}{(': ' + detail) if detail else ''}")


# ---------- K1: GPT's quoted numbers against the archived JSON
doc = json.load(open(os.path.join(HERE, 'r018_sim.json')))
cell = {(c['world'], c['d'], c['days']): c for c in doc['cells']}
o3 = cell[('O3', '-', 86)]['scores']
quoted = {'T': 0.0022, 'G51': 0.0119, 'K51': 0.2196, 'Gm': 0.2472}      # GPT: 0.22%, 1.19%, 21.96%, 24.72%
for e, q in quoted.items():
    check(f'K1 O3 D=86 {e} shows a choice for {100 * q:.2f}%', abs(o3[e]['shows_choice'] - q) < 5e-5,
          f"archived {o3[e]['shows_choice']}")
g_counts = {D: doc['calibration'][str(D)]['G51_count'] for D in (20, 40, 86)}
check('K1 the low-rate fit rests on 12-27 G51 rejections per 20,000 calibration persons',
      min(g_counts.values()) == 12 and max(g_counts.values()) == 27
      and all(doc['calibration'][str(D)]['persons'] == 20000 for D in (20, 40, 86)), str(g_counts))
for world, d, t_q, g_q in (('null', '0', 9, 4), ('dyn-null', '1/3', 11, 7)):
    s = cell[(world, d, 86)]['scores']
    n = cell[(world, d, 86)]['persons']
    t_n, g_n = round(s['T']['shows_choice'] * n), round(s['G51']['shows_choice'] * n)
    check(f'K1 {world} D=86: T {t_q} against G51 {g_q} false positives per 10,000', n == 10000 and
          (t_n, g_n) == (t_q, g_q), f'archived T {t_n}, G51 {g_n} of {n}')
check('K1 these D=86 null counts are R-018\'s own scoring cells (not new draws): T above G51 in both nulls',
      all(round(cell[(w, d, 86)]['scores']['T']['shows_choice'] * 10000) >
          round(cell[(w, d, 86)]['scores']['G51']['shows_choice'] * 10000) for w, d in (('null', '0'), ('dyn-null', '1/3'))))

# ---------- K2: the exact O3 mechanism
P0, P1 = pe.O3


def with_q(q):
    """O3 with prompt 0's state-1 row replaced by (0, 1 - q, q); prompt 1's rows unchanged."""
    p0 = [r[:] for r in P0]
    p0[1] = [Fr(0), 1 - q, q]
    return p0, [r[:] for r in P1]


def inv3(M):
    """Exact inverse of a 3x3 Fraction matrix by Gauss-Jordan."""
    n = len(M)
    A = [list(M[i]) + [Fr(int(i == j)) for j in range(n)] for i in range(n)]
    for c in range(n):
        p = next(r for r in range(c, n) if A[r][c] != 0)
        A[c], A[p] = A[p], A[c]
        piv = A[c][c]
        A[c] = [x / piv for x in A[c]]
        for r in range(n):
            if r != c and A[r][c] != 0:
                f = A[r][c]
                A[r] = [x - f * y for x, y in zip(A[r], A[c])]
    return [row[n:] for row in A]


qs = [Fr(1, 100), Fr(1, 20), Fr(1, 10), Fr(1, 5), Fr(1, 2), Fr(9, 10), Fr(1)]
ok_000 = all(pe.occupancy(*with_q(q), (0, 0, 0)) == Fr(2, 7) for q in qs)
ok_100 = all(pe.occupancy(*with_q(q), (1, 0, 0)) == 20 * q / (30 * q + 7) for q in qs)
check('K2 policy 000 stays at 2/7 for every q (it never visits state 1)', ok_000)
check('K2 policy 100 equals 20q/(30q + 7) exactly at seven rational q', ok_100)
check('K2 at q = 1/20 these are O3\'s values: 2/7 and 2/17, a contrast of 20/119',
      pe.occupancy(*with_q(Fr(1, 20)), (1, 0, 0)) == Fr(2, 17) and Fr(2, 7) - Fr(2, 17) == Fr(20, 119))
q = Fr(1, 20)
closed = -Fr(140) / (30 * q + 7) ** 2                         # d/dq [2/7 - 20q/(30q + 7)]


def d_occ_dq(pol, q):
    """Exact derivative of pol's time in F when prompt 0's state-1 row moves mass from stay (1->1) to F (1->2)."""
    p0, p1 = with_q(q)
    P = [(p1 if pol[s] else p0)[s] for s in range(3)]
    pi = pe.stationary(P)
    Z = inv3([[Fr(int(i == j)) - P[i][j] + pi[j] for j in range(3)] for i in range(3)])
    if pol[1] != 0:                                          # the policy doesn't use the perturbed row
        return Fr(0)
    return pi[1] * (Z[2][2] - Z[1][2])                         # dP[1] = (0, -1, +1)


fm = d_occ_dq((0, 0, 0), q) - d_occ_dq((1, 0, 0), q)
check('K2 the shared-row derivative of the contrast v_000 - v_100 at q = 1/20 is -560/289 (closed form)',
      closed == Fr(-560, 289), str(closed))
check('K2 ... and by the exact fundamental-matrix perturbation (000 contributes 0, since pi_1 = 0)',
      fm == Fr(-560, 289) and d_occ_dq((0, 0, 0), q) == 0, str(fm))

# ---------- K3: the two-step decomposition, person by person on a seeded Gaussian toy
rng = np.random.default_rng([20261220, 7])
persons, Bt, jt = 20000, 200, 11                              # 11th smallest min rank: about a 95% band at B = 200
v = np.array([0.50, 0.49, 0.47, 0.40, 0.30, 0.30, 0.20, 0.10])  # true values; U = 0.50
U = v.max()
sig = 0.03
centre = v + sig * rng.standard_normal((persons, 8))          # each person's posterior centre
x = centre[:, None, :] + sig * rng.standard_normal((persons, Bt, 8))  # (persons, B, 8) posterior draws
order = np.argsort(x, axis=1)
rank = np.empty_like(order)
np.put_along_axis(rank, order, np.arange(1, Bt + 1)[None, :, None], axis=1)
srt = np.take_along_axis(x, order, axis=1)
mr = np.minimum(rank, Bt + 1 - rank)                         # two-sided rank of each draw, per policy
ar = np.arange(persons)


def band_lower(mask):
    """Rank band over the policies in mask (persons, 8): k = jt-th smallest per-draw min rank; lower bounds."""
    m = np.where(mask[:, None, :], mr, Bt + 1).min(axis=-1)    # (persons, B)
    k = np.sort(m, axis=1)[:, jt - 1]
    return k, np.where(mask, srt[ar, k - 1, :], -np.inf)


allp = np.ones((persons, 8), bool)
k_all, l_all = band_lower(allp)
u_all = srt[ar, Bt - k_all, :]
S = u_all >= l_all.max(axis=1, keepdims=True)                 # a data-driven screen: keep the plausibly top
Nmask = np.broadcast_to(v >= U - 0.015, (persons, 8))         # a fixed near-max set: 0.50, 0.49 (0.47 outside)
# First run (not archived) used v >= U - 0.05; no policy outside N was near U, so the third event never
# occurred and the last check failed. The margin was narrowed so that all three events occur.
kS, lS = band_lower(S)
kN, lN = band_lower(Nmask)
single = np.stack([band_lower(np.broadcast_to(np.arange(8) == i, (persons, 8)))[1][:, i] for i in range(8)], axis=1)
nested = np.all(~Nmask | S, axis=1)
check('K3(i) where N is inside S: k_S <= k_N, and every lower bound in N is at or below its N-band bound',
      np.all(kS[nested] <= kN[nested]) and np.all(np.where(Nmask, lS <= lN, True)[nested]),
      f'{int(nested.sum())} of {persons} persons nested')
check('K3(ii) every retained lower bound is at or below that policy\'s singleton bound at the same level',
      np.all(np.where(S, lS <= single, True)))
miss = lS.max(axis=1) > U
E1 = ~nested
E2 = np.any(Nmask & (lN > v), axis=1)
E3 = np.any(~Nmask & (single > U), axis=1)
check('K3(iii) every lower-end miss lies in (N not inside S) or (fixed-N band fails) or (outside-N singleton > U)',
      not np.any(miss & ~(E1 | E2 | E3)),
      f'misses {miss.mean():.4f}; P(E1) {E1.mean():.4f}, P(E2) {E2.mean():.4f}, P(E3) {E3.mean():.4f}; '
      f'sum {E1.mean() + E2.mean() + E3.mean():.4f}')
check('K3 the toy exercises the bound (misses occur; each of the three events occurs)',
      miss.any() and E1.any() and E2.any() and E3.any())

n_fail = sum(not ok for _, ok in checks)
print(f'\n{len(checks) - n_fail} of {len(checks)} checks agree' + ('' if n_fail == 0 else f'; {n_fail} FAILED'))
sys.exit(1 if n_fail else 0)
