"""Pre-registration approximations for R-009 (Leap A), 2026-12-07. Analytic only: no simulation.

Committed with the R-009 registration, before any simulation script exists, so the expectations
quoted in the entry can be audited (the 12-06 check noted that R-008's were not committed).
New code, written independently of the 12-06 design script (leapA_design_1206.py on ER #42),
to re-derive:
  * exact stationary laws of the half-and-half chains for the WA and 0->1 types (matrix-tree formula);
  * exact visibility thresholds pi*_s (state 1 enters the pooled origin-s target);
  * expected leave-one-out (LOO) pooled contrasts at the realized shares of the registered
    populations (fixed counts out of N = 227), separately for a WA-type and a 0->1-type person;
  * normal-approximation inclusion chances and one-sided target-test powers at D = 40.
Usage: python3 -I prereg_approx.py
"""
from fractions import Fraction as Fr
from math import erf, sqrt

Phi = lambda z: 0.5 * (1 + erf(z / sqrt(2)))
K = 3
B = [[Fr(6, 10), Fr(3, 10), Fr(1, 10)], [Fr(2, 10), Fr(6, 10), Fr(2, 10)], [Fr(1, 10), Fr(3, 10), Fr(6, 10)]]
d = Fr(3, 20)
WA = [[r[0] - d * r[0] / (r[0] + r[1]), r[1] - d * r[1] / (r[0] + r[1]), r[2] + d] for r in B]
D01 = [[r[0] - min(d, r[0]), r[1] + min(d, r[0]), r[2]] for r in B]


def stat(P1):
    # 3-state stationary law by the matrix-tree (Kirchhoff) formula: v_i proportional to the sum over
    # spanning in-trees rooted at i of the product of edge probabilities. Independent of elimination.
    M = [[(B[i][j] + P1[i][j]) / 2 for j in range(K)] for i in range(K)]

    def tree(i):
        j, k = [x for x in range(K) if x != i]
        # in-trees rooted at i on 3 nodes: j->i,k->i ; j->k,k->i ; k->j,j->i
        return M[j][i] * M[k][i] + M[j][k] * M[k][i] + M[k][j] * M[j][i]
    t = [tree(i) for i in range(K)]
    v = [x / sum(t) for x in t]
    assert all(sum(v[i] * M[i][j] for i in range(K)) == v[j] for j in range(K))
    return v


vA, vD = stat(WA), stat(D01)
cA = [[WA[s][e] - B[s][e] for e in range(K)] for s in range(K)]
cD = [[D01[s][e] - B[s][e] for e in range(K)] for s in range(K)]
print('vA', [str(x) for x in vA], 'vD', [str(x) for x in vD])
GA = sum(vA[s] * sum(max(x, 0) for x in cA[s]) for s in range(K))
GD = sum(vD[s] * sum(max(x, 0) for x in cD[s]) for s in range(K))
print('G_WA', GA, 'G_01', GD, float(GD))

pistar = []
for s in range(K):
    a_, b_ = vA[s] * cA[s][1], vD[s] * cD[s][1]
    pistar.append(a_ / (a_ - b_))
print('pi* by origin:', [f'{x} = {float(x):.4f}' for x in pistar])


def pooled_contrast(nA, nD, s):
    """Expected pooled contrast by destination from origin s, with nA WA-type and nD 0->1-type others.
    Weights: expected visits to s are 200 v_j(s) per person, half under each prompt."""
    wa, wd = nA * vA[s], nD * vD[s]
    return [(wa * cA[s][e] + wd * cD[s][e]) / (wa + wd) for e in range(K)]


def incl_prob(nA, nD, s, e, days=40):
    n_arm = float((nA * vA[s] + nD * vD[s]) * days * 5) / 2
    c = pooled_contrast(nA, nD, s)[e]
    p0 = float(B[s][e]); p1 = p0 + float(c)
    se = sqrt(p0 * (1 - p0) / n_arm + p1 * (1 - p1) / n_arm)
    return float(c), se, Phi(float(c) / se)


def power(c, v, T, days=40, z=1.645):
    n = days * 5
    m = v1 = v0 = 0.0
    for s in range(K):
        p0 = float(sum(B[s][e] for e in T[s])); p1 = p0 + float(sum(c[s][e] for e in T[s]))
        w = float(v[s]); ns = n * w / 2
        m += w * (p1 - p0)
        v1 += w * w * (p1 * (1 - p1) + p0 * (1 - p0)) / ns
        pb = (p1 + p0) / 2
        v0 += w * w * 2 * pb * (1 - pb) / ns
    return m, Phi((m - z * sqrt(v0)) / sqrt(v1))


N = 227
print('\nRealized populations (fixed counts):')
for pi in (Fr(15, 100), Fr(30, 100), Fr(45, 100)):
    nD = round(pi * N); nA = N - nD
    print(f' pi = {float(pi):.2f}: nD = {nD}, nA = {nA}, share {nD}/{N} = {nD / N:.4f}; '
          f'LOO share for a WA person {nD}/226 = {nD / 226:.4f}, for a 0->1 person {nD - 1}/226 = {(nD - 1) / 226:.4f}')
    for who, (oa, od) in (('WA person', (nA - 1, nD)), ('0->1 person', (nA, nD - 1))):
        for s in range(K):
            pc = pooled_contrast(oa, od, s)
            T = [e for e in range(K) if pc[e] > 0]
            c1, se, pin = incl_prob(oa, od, s, 1)
            c0, se0, p0in = incl_prob(oa, od, s, 0)
            c2, se2, p2in = incl_prob(oa, od, s, 2)
            print(f'   {who:12s} origin {s}: expected target {T}; contrast(1) {c1:+.4f} SE {se:.4f} '
                  f'P(1 in) {pin:.3f} | P(0 in) {p0in:.2e} | P(2 in) {p2in:.6f}')

print('\nOne-sided target-test powers at D = 40 (normal approximation):')
configs = {'{2},{2},{2}': [[2], [2], [2]], '{1,2},{2},{2}': [[1, 2], [2], [2]],
           '{1,2},{1,2},{2}': [[1, 2], [1, 2], [2]], '{2},{1,2},{2}': [[2], [1, 2], [2]],
           'own: {1},{1},{1}': [[1], [1], [1]]}
for name, T in configs.items():
    mA, pA = power(cA, vA, T); mD, pD = power(cD, vD, T)
    print(f'  {name:18s}  WA: Delta {mA:.4f} rho {mA / float(GA):.3f} power {pA:.3f} | '
          f'0->1: Delta {mD:.4f} rho {mD / float(GD):.3f} power {pD:.3f}')
for days in (10, 40, 86):
    print(f'  D = {days}: WA own {{2}} power {power(cA, vA, [[2]] * 3, days)[1]:.3f}; '
          f'0->1 own {{1}} power {power(cD, vD, [[1]] * 3, days)[1]:.3f}')

# unweighted (equal-type) account for the knife-edge discrimination
print('\nKnife edge, origin 0, P(state 1 in full-pool target) at nD = 68 of 227:')
c1, se, pin = incl_prob(159, 68, 0, 1)
cu = float(Fr(159, 227) * cA[0][1] + Fr(68, 227) * cD[0][1])
print(f'  occupancy-weighted: contrast {c1:+.5f}, SE {se:.4f}, P {pin:.3f}')
print(f'  unweighted account: contrast {cu:+.5f}, P {Phi(cu / se):.3f}')
c1b, seb, pinb = incl_prob(159, 68, 1, 1)
print(f'  origin 1 (weighted): contrast {c1b:+.5f}, SE {seb:.4f}, P {pinb:.3f}')

print('\nExact contrast along each target configuration, Delta = sum_s v_s sum_{e in F_s} c[s][e],')
print('and alignment rho = Delta / G at the type\'s own occupancy:')
for name, T in (('C0 {2},{2},{2}', [[2], [2], [2]]), ('C1 {1,2},{2},{2}', [[1, 2], [2], [2]]),
                ('C2 {1,2},{1,2},{2}', [[1, 2], [1, 2], [2]])):
    dA = sum(vA[s] * sum(cA[s][e] for e in T[s]) for s in range(K))
    dD = sum(vD[s] * sum(cD[s][e] for e in T[s]) for s in range(K))
    print(f'  {name:20s} WA: Delta {dA} = {float(dA):.4f}, rho {dA / GA} = {float(dA / GA):.3f} | '
          f'0->1: Delta {dD} = {float(dD):.4f}, rho {dD / GD} = {float(dD / GD):.3f}')
assert all(cD[s][2] == 0 for s in range(K))     # the 0->1 type never changes P(2 | s)
print('  0->1 contrast for state 2 is exactly 0 from every origin.')
