"""Pre-registration design check of Leap A (ER #42, section 5), 2026-12-06 daily run.

Not a test and not a result: exact design facts about the world Leap A names, plus normal
approximations. No Monte Carlo of the Leap A test is run here; that waits for its registration.

World (from R-007/R-008 and the 12-06 check): states 0, 1, 2; prompt-0 matrix B; prompt-1 matrix is
  WA  : R-008's A_delta, delta = 3/20 (mass moves to state 2 from states 0 and 1 pro rata);
  D01 : the 12-06 check's "0->1" world (mass min(delta, B[s,0]) moves from state 0 to state 1).
Sampling as registered in R-007: 5 within-day transitions a day, prompts fair coins, every day
starting from the stationary law of the person's half-and-half chain (B + P1) / 2.
Leap A's target for person i from origin s: the states whose pooled prompt contrast is > 0 in
everyone else's data.

Exact parts (fractions): stationary laws, the expected pooled contrast as a function of the
minority share pi, and the shares pi* at which state 1 enters the population target.
Approximate parts (normal): the chance that the realized target includes state 1, and powers.
Usage: python3 -I leapA_design_1206.py
"""
from fractions import Fraction as Fr
from math import erf, sqrt

Phi = lambda z: 0.5 * (1 + erf(z / sqrt(2)))
B = [[Fr(6, 10), Fr(3, 10), Fr(1, 10)], [Fr(2, 10), Fr(6, 10), Fr(2, 10)], [Fr(1, 10), Fr(3, 10), Fr(6, 10)]]
d = Fr(3, 20)


def rows_WA():
    P = []
    for s in range(3):
        r = B[s][0] + B[s][1]
        P.append([B[s][0] - d * B[s][0] / r, B[s][1] - d * B[s][1] / r, B[s][2] + d])
    return P


def rows_D01():
    P = []
    for s in range(3):
        m = min(d, B[s][0])
        P.append([B[s][0] - m, B[s][1] + m, B[s][2]])
    return P


def stat_law(P1):
    """Exact stationary law of (B + P1) / 2 by solving v M = v, sum v = 1 (3x3, Cramer-free elimination)."""
    M = [[(B[i][j] + P1[i][j]) / 2 for j in range(3)] for i in range(3)]
    # equations: sum_i v_i (M[i][j] - [i==j]) = 0 for j = 0, 1 ; v0 + v1 + v2 = 1
    A = [[M[i][j] - (1 if i == j else 0) for i in range(3)] for j in range(2)] + [[Fr(1)] * 3]
    b = [Fr(0), Fr(0), Fr(1)]
    n = 3
    for c in range(n):
        p = next(r for r in range(c, n) if A[r][c] != 0)
        A[c], A[p] = A[p], A[c]; b[c], b[p] = b[p], b[c]
        for r in range(n):
            if r != c and A[r][c] != 0:
                f = A[r][c] / A[c][c]
                A[r] = [A[r][k] - f * A[c][k] for k in range(n)]; b[r] -= f * b[c]
    v = [b[i] / A[i][i] for i in range(n)]
    assert sum(v) == 1 and all(sum(v[i] * M[i][j] for i in range(3)) == v[j] for j in range(3))
    return v


WA, D01 = rows_WA(), rows_D01()
for P in (WA, D01):
    assert all(sum(r) == 1 and min(r) >= 0 for r in P)
cA = [[WA[s][e] - B[s][e] for e in range(3)] for s in range(3)]
cD = [[D01[s][e] - B[s][e] for e in range(3)] for s in range(3)]
vA, vD = stat_law(WA), stat_law(D01)
G = lambda c, v: sum(v[s] * sum(max(x, 0) for x in c[s]) for s in range(3))  # sum_s w_s TV_s
print('stationary law, WA type :', [str(x) for x in vA], '=', [round(float(x), 4) for x in vA])
print('stationary law, 0->1 type:', [str(x) for x in vD], '=', [round(float(x), 4) for x in vD])
print('per-person G: WA', str(G(cA, vA)), '| 0->1', str(G(cD, vD)), '=', round(float(G(cD, vD)), 4))


def pooled(pi):
    """Expected pooled prompt contrast by (origin, destination) at minority (0->1) share pi."""
    out = []
    for s in range(3):
        wa, wd = (1 - pi) * vA[s], pi * vD[s]
        out.append([(wa * cA[s][e] + wd * cD[s][e]) / (wa + wd) for e in range(3)])
    return out


print('\n1. Expected pooled contrast at pi = 3/10 (stationary-weighted; #42 used unweighted 0.7/0.3):')
P30 = pooled(Fr(3, 10))
for s in range(3):
    print(f'   from {s}:', [round(float(x), 4) for x in P30[s]])

print('\n2. Exact minority shares pi* at which state 1 enters the population target from origin s')
print('   (state 2 is in every target for pi < 1; state 0 never is):')
pistar = {}
for s in range(3):
    a, b_ = vA[s] * cA[s][1], vD[s] * cD[s][1]   # a < 0 < b_
    assert a < 0 < b_ and all(cA[s][2] > 0 and cD[s][2] == 0 for s in range(3))
    pistar[s] = a / (a - b_)
    print(f'   origin {s}: pi* = {pistar[s]} = {float(pistar[s]):.4f}   (unweighted value: '
          f'{float(cA[s][1] / (cA[s][1] - cD[s][1])):.4f})')
    assert pooled(pistar[s])[s][1] == 0


def targets(pi_):
    return [[e for e in range(3) if pooled(pi_)[s][e] > 0] for s in range(3)]


def approx_power(c, v, T, n=200):
    """One-sided target-contrast power, normal approximation (same form as approx_1206.py)."""
    m = v1 = v0 = 0.0
    for s in range(3):
        F = T[s]; p0 = float(sum(B[s][e] for e in F)); p1 = p0 + float(sum(c[s][e] for e in F))
        w = float(v[s]); ns = n * w / 2
        m += w * (p1 - p0)
        v1 += w ** 2 * (p1 * (1 - p1) + p0 * (1 - p0)) / ns
        pb = (p1 + p0) / 2; v0 += w ** 2 * 2 * pb * (1 - pb) / ns
    return m, Phi((m - 1.645 * sqrt(v0)) / sqrt(v1))


print('\n3. Chance the realized leave-one-out target from origin s includes state 1 (normal approx.;')
print('   226 others x 200 transitions, D = 40; one draw per simulated population, shared by its members):')
for s in (0, 1):
    for pi_ in (Fr(3, 20), Fr(1, 4), Fr(3, 10), Fr(7, 20), Fr(9, 20)):
        n_tot = 226 * 200
        vbar = float((1 - pi_) * vA[s] + pi_ * vD[s]); n_arm = n_tot * vbar / 2
        p0 = float(B[s][1]); p1 = p0 + float(pooled(pi_)[s][1])
        se = sqrt(p0 * (1 - p0) / n_arm + p1 * (1 - p1) / n_arm)
        print(f'   origin {s}, pi = {float(pi_):.2f}: expected contrast {float(pooled(pi_)[s][1]):+.4f}, '
              f'SE {se:.4f}, P(include) = {Phi(float(pooled(pi_)[s][1]) / se):.3f}')

print('\n4. Normal-approximation one-sided powers at D = 40 by minority share (expected targets):')
print('   pi    targets by origin        WA: Delta  power   0->1: Delta  power   (WA true-target power)')
_, pw_true = approx_power(cA, vA, [[2]] * 3)
for pi_ in (Fr(1, 10), Fr(3, 20), Fr(3, 10), Fr(9, 20), Fr(1, 2)):
    T = targets(pi_)
    mA, pA = approx_power(cA, vA, T); mD, pD = approx_power(cD, vD, T)
    print(f'   {float(pi_):.2f}  {str(T):24s}  {mA:.4f}  {pA:.3f}     {mD:.4f}  {pD:.3f}     ({pw_true:.3f})')

print('\n5. The two target configurations Leap A at pi = 0.3 can produce, D = 40:')
for name, T in (('origin-0 target {2}   ', [[2]] * 3), ('origin-0 target {1, 2}', [[1, 2], [2], [2]])):
    mA, pA = approx_power(cA, vA, T); mD, pD = approx_power(cD, vD, T)
    print(f'   {name}: WA power {pA:.3f} (Delta {mA:.4f}); 0->1 power {pD:.3f} (Delta {mD:.4f})')

print('\n6. Alignment with the population witness, rho_i = Delta_i / G_i (12-06 check: the target test')
print('   beats the plug-in above rho of about 0.54 at D = 40):')
for pi_ in (Fr(3, 10), Fr(1, 2)):
    T = targets(pi_)
    for nm, c, v in (('WA  ', cA, vA), ('0->1', cD, vD)):
        Dl = sum(v[s] * sum(c[s][e] for e in T[s]) for s in range(3))
        print(f'   pi = {float(pi_):.1f}, {nm}: rho = {Dl}/{G(c, v)} = {float(Dl / G(c, v)):.3f}')
