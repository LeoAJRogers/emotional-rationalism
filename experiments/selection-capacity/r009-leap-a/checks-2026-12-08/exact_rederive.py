"""Independent exact re-derivation of R-009's A2-A4 numbers (reviewer script; imports nothing from the repo).

Different method from the author's matrix-tree formula: the stationary law is found by Gauss-Jordan
elimination over Fractions on v (M - I) = 0 with sum(v) = 1. The thresholds pi*_s are found by bisection on
the exact pooled contrast (not by the closed form), then confirmed as an exact root.
Usage: python3 -I exact_rederive.py
"""
from fractions import Fraction as Fr

K = 3
B = [[Fr(6, 10), Fr(3, 10), Fr(1, 10)], [Fr(2, 10), Fr(6, 10), Fr(2, 10)], [Fr(1, 10), Fr(3, 10), Fr(6, 10)]]
d = Fr(3, 20)

# WA (R-007's A_delta): mass d moves to state 2 from states 0 and 1, pro rata to B's row
WA = []
for r in B:
    WA.append([r[0] - d * r[0] / (r[0] + r[1]), r[1] - d * r[1] / (r[0] + r[1]), r[2] + d])
# 0->1: mass min(d, B[s,0]) moves from state 0 to state 1
D01 = []
for r in B:
    m = min(d, r[0])
    D01.append([r[0] - m, r[1] + m, r[2]])

for rows in (WA, D01):
    for row in rows:
        assert sum(row) == 1 and min(row) >= 0


def stationary(P1):
    M = [[(B[i][j] + P1[i][j]) / 2 for j in range(K)] for i in range(K)]
    # equations: for each j, sum_i v_i (M[i][j] - [i==j]) = 0; replace the last by sum_i v_i = 1
    A = [[M[i][j] - (1 if i == j else 0) for i in range(K)] for j in range(K)]
    rhs = [Fr(0)] * K
    A[K - 1] = [Fr(1)] * K
    rhs[K - 1] = Fr(1)
    # Gauss-Jordan
    for col in range(K):
        piv = next(r for r in range(col, K) if A[r][col] != 0)
        A[col], A[piv] = A[piv], A[col]
        rhs[col], rhs[piv] = rhs[piv], rhs[col]
        f = A[col][col]
        A[col] = [x / f for x in A[col]]
        rhs[col] = rhs[col] / f
        for r in range(K):
            if r != col and A[r][col] != 0:
                g = A[r][col]
                A[r] = [a - g * b for a, b in zip(A[r], A[col])]
                rhs[r] = rhs[r] - g * rhs[col]
    v = rhs
    assert all(sum(v[i] * M[i][j] for i in range(K)) == v[j] for j in range(K)) and sum(v) == 1
    return v


vA, vD = stationary(WA), stationary(D01)
cA = [[WA[s][e] - B[s][e] for e in range(K)] for s in range(K)]
cD = [[D01[s][e] - B[s][e] for e in range(K)] for s in range(K)]
G1A = [sum(max(B[s][e], WA[s][e]) for e in range(K)) - 1 for s in range(K)]
G1D = [sum(max(B[s][e], D01[s][e]) for e in range(K)) - 1 for s in range(K)]
GA = sum(vA[s] * G1A[s] for s in range(K))
GD = sum(vD[s] * G1D[s] for s in range(K))
print('stationary WA', [str(x) for x in vA], ' 0->1', [str(x) for x in vD])
print('G_1 WA', [str(x) for x in G1A], 'G =', GA, '| G_1 0->1', [str(x) for x in G1D], 'G =', GD)
assert [str(x) for x in vA] == ['13/59', '169/472', '199/472'] and [str(x) for x in vD] == ['8/47', '74/141', '43/141']
assert G1D == [Fr(3, 20), Fr(3, 20), Fr(1, 10)] and GD == Fr(19, 141) and GA == d
assert all(cD[s][2] == 0 for s in range(K)), 'A2'
print('A2: 0->1 contrast for state 2 is 0 from every origin:', [str(cD[s][2]) for s in range(K)])


def pooled(pi, s, e):
    """Expected pooled contrast (ratio of expected counts) at 0->1 share pi, origin s, destination e.
    Expected transitions from s under each prompt: (share of type) x 200 x v_type(s) / 2 (fair coins,
    stationary at every beep because each day starts at the stationary law)."""
    wa, wd = (1 - pi) * vA[s], pi * vD[s]
    return (wa * cA[s][e] + wd * cD[s][e]) / (wa + wd)


reg = [Fr(611, 2027), Fr(71487, 211199), Fr(252531, 414899)]
for s in range(K):
    lo, hi = Fr(0), Fr(1)
    assert pooled(lo, s, 1) < 0 and pooled(hi - Fr(1, 10**9), s, 1) > 0
    for _ in range(60):                                    # bisection to ~1e-18
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if pooled(mid, s, 1) < 0 else (lo, mid)
    root = reg[s]
    assert pooled(root, s, 1) == 0 and lo <= root <= hi, (s, float(lo), float(root))
    # sign of state 0 and state 2 for all pi in [0, 1): the numerators are linear in pi, so checking the
    # endpoints suffices; at pi = 1 the state-2 numerator is exactly 0 (0->1 never changes P(2|s)).
    num = lambda pi, e: (1 - pi) * vA[s] * cA[s][e] + pi * vD[s] * cD[s][e]
    assert num(Fr(0), 2) > 0 and num(Fr(1), 2) == 0 and num(Fr(0), 0) < 0 and num(Fr(1), 0) < 0
    print(f'pi*_{s}: bisection bracket [{float(lo):.12f}, {float(hi):.12f}]; registered {root} = {float(root):.12f}'
          f' is an exact root; state 2 in for all pi<1, state 0 never')

cfgs = {'C0': [[2], [2], [2]], 'C1': [[1, 2], [2], [2]], 'C2': [[1, 2], [1, 2], [2]], 'X {2},{1,2},{2}': [[2], [1, 2], [2]]}
regD = {'C0': (Fr(3, 20), Fr(0)), 'C1': (Fr(41, 295), Fr(6, 235)), 'C2': (Fr(3727, 37760), Fr(49, 470))}
for name, T in cfgs.items():
    dA = sum(vA[s] * sum(cA[s][e] for e in T[s]) for s in range(K))
    dD = sum(vD[s] * sum(cD[s][e] for e in T[s]) for s in range(K))
    if name in regD:
        assert (dA, dD) == regD[name], name
    print(f'{name:16s} WA Delta {str(dA):>11} = {float(dA):.4f} rho {float(dA / GA):.3f} | '
          f'0->1 Delta {str(dD):>7} = {float(dD):.4f} rho {float(dD / GD):.3f}')

# The witness property behind A4/N1: for each origin, the positive-part set maximizes P1(F) - P0(F) over all F
from itertools import combinations
for rows, name in ((WA, 'WA'), (D01, '0->1')):
    for s in range(K):
        best = max(sum(rows[s][e] - B[s][e] for e in F) for r in range(K + 1) for F in combinations(range(K), r))
        assert best == sum(max(rows[s][e] - B[s][e], 0) for e in range(K)) == sum(max(B[s][e], rows[s][e]) for e in range(K)) - 1
print('witness check: sum of positive parts = max_F contrast = G_1(s) for both types, every origin')

# Z bar arithmetic
import math
for label, n, deff in (('registered Z (9,080 iid)', 9080, 1.0), ('amendment Z (45,400, deff 2.0)', 45400, 2.0),
                       ('amendment Z with run 2 deff 2.24', 45400, 2.24)):
    se = math.sqrt(deff * 0.05 * 0.95 / n)
    print(f'{label}: SE {se:.5f}; 0.05 + 3 SE = {0.05 + 3 * se:.5f}')
se2 = math.sqrt(2.0 * 0.05 * 0.95 / 45400)
print(f'0.055 is 0.05 + {(0.005) / se2:.2f} clustered SEs at deff 2.0, or 3 SEs at deff {(0.005 / 3 / math.sqrt(0.05 * 0.95 / 45400)) ** 2:.2f}')
b = math.sqrt(227 * 0.05 * 0.95)
for lab, sd, rate in (('seed 11', 4.48, 0.0554), ('seed 12', 4.65, 0.0505), ('run 2', 4.861, 0.0489)):
    bb = math.sqrt(227 * rate * (1 - rate))
    print(f'design effect {lab}: (SD/3.28)^2 = {(sd / b) ** 2:.2f}; vs binomial at the observed rate {bb:.2f}: {(sd / bb) ** 2:.2f}')
