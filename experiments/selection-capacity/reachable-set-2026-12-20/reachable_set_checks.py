"""Premise check for the 2026-12-20 weekly synthesis's Leap A (Claude Opus 5.5, weekly run).

Claim checked [MATH, standard average-reward MDP theory; here checked exactly in five worlds]:
in a world where every stationary deterministic state-contingent prompt policy has a unique
stationary law, every stationary *randomized* policy also has a unique stationary law, and that
law lies in the convex hull of the 8 deterministic policies' laws. So [L, U] for F (R-013's
selection capacity) is also the range over randomized policies, and the reachable set of
long-run state distributions is a polygon in the simplex whose vertices are deterministic policies.

The test is NOT run here: Leap A's first step must be registered before it is computed.
This script computes no fit-criterion argmax and no estimate from data.

World definitions are copied from R-013's prereg_exact.py (ER branch
claude/2026-12-14-r013-plug-in-regret at e43801e), with R-011's split and reversing families
and #44's O3; near-tie from R-015's near_tie_rows (987810a); the all-tied null is R-007's
reversing(0) (R-017); the dynamics null is R-018's DYN_ROWS (9b031c4). These are all the
decision and null worlds of R-013 to R-018. Exact Fractions only; no data of any kind. Run from the repository root:
    python3 -I experiments/selection-capacity/reachable-set-2026-12-20/reachable_set_checks.py
"""
from fractions import Fraction as Fr
from itertools import product
import random

K, H, F = 3, Fr(1, 2), 2


def stationary(P):
    """Exact stationary law; raises if it is not unique (more than one closed class)."""
    n = len(P)
    A = [[P[i][j] - (1 if i == j else 0) for i in range(n)] for j in range(n - 1)] + [[Fr(1)] * n]
    M = [row[:] + [b] for row, b in zip(A, [Fr(0)] * (n - 1) + [Fr(1)])]
    for c in range(n):
        p = next(r for r in range(c, n) if M[r][c] != 0)
        M[c], M[p] = M[p], M[c]
        for r in range(n):
            if r != c and M[r][c] != 0:
                f = M[r][c] / M[c][c]
                M[r] = [x - f * y for x, y in zip(M[r], M[c])]
    pi = [M[i][n] / M[i][i] for i in range(n)]
    assert all(sum(pi[i] * P[i][j] for i in range(n)) == pi[j] for j in range(n)) and sum(pi) == 1
    assert all(x >= 0 for x in pi)
    return pi


def split_rows(d):
    b = [[H + d / 2, Fr(0), H - d / 2], [Fr(0), H - d / 2, H + d / 2], [H, H, Fr(0)]]
    a = [[H - d / 2, Fr(0), H + d / 2], [Fr(0), H + d / 2, H - d / 2], [H, H, Fr(0)]]
    return b, a


B007 = [[Fr(6, 10), Fr(3, 10), Fr(1, 10)], [Fr(2, 10), Fr(6, 10), Fr(2, 10)], [Fr(1, 10), Fr(3, 10), Fr(6, 10)]]
STICKY = [[Fr(90, 100), Fr(7, 100), Fr(3, 100)], [Fr(5, 100), Fr(90, 100), Fr(5, 100)],
          [Fr(3, 100), Fr(7, 100), Fr(90, 100)]]


def reversing_rows(base, d):
    a = [row[:] for row in base]
    a[0][0] -= d; a[0][2] += d; a[2][2] -= d; a[2][0] += d
    return [row[:] for row in base], a


O3 = ([[Fr(8, 10), Fr(0), Fr(2, 10)], [Fr(0), Fr(95, 100), Fr(5, 100)], [H, Fr(0), H]],
      [[Fr(0), Fr(7, 10), Fr(3, 10)], [Fr(0), Fr(95, 100), Fr(5, 100)], [H, Fr(0), H]])

def near_tie_rows():
    b, a = reversing_rows(B007, Fr(1, 10))
    a = [row[:] for row in a]
    a[1][1] -= Fr(1, 20)
    a[1][2] += Fr(1, 20)
    return b, a


DYN_ROWS = ([[Fr(1, 2), Fr(3, 10), Fr(1, 5)], [Fr(3, 10), Fr(1, 2), Fr(1, 5)], [Fr(1, 5), Fr(1, 5), Fr(3, 5)]],
            [[Fr(1, 5), Fr(3, 5), Fr(1, 5)], [Fr(3, 5), Fr(1, 5), Fr(1, 5)], [Fr(7, 20), Fr(1, 20), Fr(3, 5)]])

WORLDS = [('split 7/10', split_rows(Fr(7, 10))),
          ('sticky-rev 1/2', reversing_rows(STICKY, H)),
          ('R007-rev 3/10', reversing_rows(B007, Fr(3, 10))),
          ('R007-rev 1/10', reversing_rows(B007, Fr(1, 10))),
          ('near-tie 1/20', near_tie_rows()),
          ('O3', O3),
          ('all-tied null (R007-rev 0)', reversing_rows(B007, Fr(0))),
          ('dynamics null', DYN_ROWS)]
POLICIES = sorted(product((0, 1), repeat=K), key=lambda p: (sum(p), p))


def law(P0, P1, q):
    """q[s] = probability of prompting in state s (a stationary randomized policy)."""
    return stationary([[(1 - q[s]) * x + q[s] * y for x, y in zip(P0[s], P1[s])] for s in range(K)])


def xy(pi):                      # 2-D coordinates in the simplex (drop the redundant third share)
    return (pi[0], pi[1])


def cross(o, a, b):
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def hull(pts):                   # exact monotone chain; returns vertices counter-clockwise
    pts = sorted(set(pts))
    if len(pts) <= 2:
        return pts
    lo, up = [], []
    for p in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cross(up[-2], up[-1], p) <= 0:
            up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]


def inside(h, p):                # closed polygon membership (also handles segments and points)
    if len(h) == 1:
        return p == h[0]
    if len(h) == 2:
        a, b = h
        return cross(a, b, p) == 0 and min(a[0], b[0]) <= p[0] <= max(a[0], b[0]) \
            and min(a[1], b[1]) <= p[1] <= max(a[1], b[1])
    return all(cross(h[i], h[(i + 1) % len(h)], p) >= 0 for i in range(len(h)))


if __name__ == '__main__':
    rng = random.Random(20261220)
    grid = [Fr(k, 10) for k in range(11)]
    print('Reachable-set premise check [MATH, exact]. Policy (a0, a1, a2) = prompt used in states 0, 1, 2; F = state 2.')
    all_ok = True
    for name, (P0, P1) in WORLDS:
        det = {p: law(P0, P1, [Fr(a) for a in p]) for p in POLICIES}
        occ = {p: det[p][F] for p in POLICIES}
        L, U = min(occ.values()), max(occ.values())
        h = hull([xy(det[p]) for p in POLICIES])
        verts = sorted(''.join(map(str, p)) for p in POLICIES if xy(det[p]) in h)
        # randomized policies: the full 11^3 grid of prompting probabilities plus 300 random rationals
        qs = list(product(grid, repeat=K)) + [tuple(Fr(rng.randint(0, 97), 97) for _ in range(K)) for _ in range(300)]
        n_in_LU = n_in_hull = 0
        for q in qs:
            pi = law(P0, P1, q)              # raises if the law is not unique
            n_in_LU += L <= pi[F] <= U
            n_in_hull += inside(h, xy(pi))
        ok = n_in_LU == n_in_hull == len(qs)
        all_ok &= ok
        print(f'\n{name}: [L, U] for F = [{L}, {U}] = [{float(L):.4f}, {float(U):.4f}]')
        distinct = len(set(xy(det[p]) for p in POLICIES))
        dim = 0 if len(h) == 1 else (1 if len(h) == 2 else 2)
        print(f'  reachable set: dimension {dim}, {len(h)} vertices, {distinct} distinct deterministic laws; '
              f'policies at a vertex {verts}')
        nev = occ[(0, 0, 0)]
        print(f'  passive (never prompt) F share {nev} = {float(nev):.4f}: U - passive = {float(U - nev):.4f}, '
              f'passive - L = {float(nev - L):.4f}')
        print(f'  randomized policies checked: {len(qs)}; unique law for all; F share in [L, U]: {n_in_LU}; '
              f'law inside the polygon: {n_in_hull}  -> {"PASS" if ok else "FAIL"}')
    print('\nOVERALL:', 'PASS' if all_ok else 'FAIL')
