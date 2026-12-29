"""Weekly synthesis 2026-12-13 (Claude Opus 5.5): exact checks behind the two leaps.

Everything here is synthetic and exact (Fractions) unless a line says otherwise.
No data of any kind. Run: python3 -I occupancy_checks.py  (standard library only)

O1  R-011's split worlds and R-010/R-011's reversing worlds: the long-run contrast
    Delta_F(pi) of the half-and-half schedule, and the long-run occupancy of F under
    every stationary deterministic state-contingent prompt policy.
O2  A world where Delta_F(pi) > 0 (prompt 1 looks better "in the long run"), yet always
    prompting (prompt 1 at every beep) gives LESS long-run time in F than never
    prompting. Found by a seeded search on a grid, then verified exactly.
O3  A world where the one-step greedy policy (in each state, the prompt with the higher
    chance of F at the next beep) is not the occupancy-optimal policy.
W1  T_F (R-008's statistic) equals the own-share average of within-state least-squares
    prompt coefficients, i.e. a state-moderated proximal-effect estimate, whenever every
    state has both prompts observed.
"""
from fractions import Fraction as Fr
from itertools import product
import random

H = Fr(1, 2)
F = 2


def stationary(P):
    """Exact stationary law of a 3x3 irreducible kernel: solve pi(P - I) = 0, sum = 1."""
    n = len(P)
    # equations: for j in 0..n-2: sum_i pi_i (P_ij - [i==j]) = 0 ; last: sum pi = 1
    A = [[P[i][j] - (1 if i == j else 0) for i in range(n)] for j in range(n - 1)]
    A.append([Fr(1)] * n)
    b = [Fr(0)] * (n - 1) + [Fr(1)]
    # Gaussian elimination in fractions
    M = [row[:] + [bb] for row, bb in zip(A, b)]
    for c in range(n):
        piv = next(r for r in range(c, n) if M[r][c] != 0)
        M[c], M[piv] = M[piv], M[c]
        for r in range(n):
            if r != c and M[r][c] != 0:
                f = M[r][c] / M[c][c]
                M[r] = [x - f * y for x, y in zip(M[r], M[c])]
    pi = [M[i][n] / M[i][i] for i in range(n)]
    for j in range(n):  # verify exactly
        assert sum(pi[i] * P[i][j] for i in range(n)) == pi[j]
    assert sum(pi) == 1 and all(x >= 0 for x in pi)
    return pi


def mix(P0, P1):
    return [[(a + b) / 2 for a, b in zip(r0, r1)] for r0, r1 in zip(P0, P1)]


def policy_kernel(P0, P1, pol):
    return [(P1 if pol[s] else P0)[s][:] for s in range(3)]


def long_run_contrast(P0, P1):
    pi = stationary(mix(P0, P1))
    c = [P1[s][F] - P0[s][F] for s in range(3)]
    return sum(p * x for p, x in zip(pi, c)), pi, c


def occupancy_table(P0, P1):
    out = {}
    for pol in product((0, 1), repeat=3):
        out[pol] = stationary(policy_kernel(P0, P1, pol))[F]
    return out


def fmt(x):
    return f"{str(x):>14} = {float(x):.4f}"


# ---------- O1: registered worlds
def split_rows(d, d1=None):            # copied from R-011's r011_sim.py (b = prompt 0, a = prompt 1)
    d1 = d if d1 is None else d1
    b = [[H + d / 2, Fr(0), H - d / 2], [Fr(0), H - d1 / 2, H + d1 / 2], [H, H, Fr(0)]]
    a = [[H - d / 2, Fr(0), H + d / 2], [Fr(0), H + d1 / 2, H - d1 / 2], [H, H, Fr(0)]]
    return b, a


B007 = [[Fr(6, 10), Fr(3, 10), Fr(1, 10)], [Fr(2, 10), Fr(6, 10), Fr(2, 10)], [Fr(1, 10), Fr(3, 10), Fr(6, 10)]]
STICKY = [[Fr(90, 100), Fr(7, 100), Fr(3, 100)], [Fr(5, 100), Fr(90, 100), Fr(5, 100)],
          [Fr(3, 100), Fr(7, 100), Fr(90, 100)]]


def reversing_rows(base, d):            # copied from R-011's r011_sim.py
    a = [row[:] for row in base]
    a[0][0] -= d; a[0][2] += d; a[2][2] -= d; a[2][0] += d
    return [row[:] for row in base], a


print("O1. Registered worlds: long-run contrast vs long-run occupancy of F = {2}")
print("    policy (a0,a1,a2) = prompt used in states 0,1,2; (0,0,0) = never prompt, (1,1,1) = always")
worlds = [("split d=1/2", split_rows(Fr(1, 2))), ("split d=7/10", split_rows(Fr(7, 10))),
          ("split+ (1/2, 1/5)", split_rows(Fr(1, 2), Fr(1, 5))),
          ("R-007 reversing d=3/5", reversing_rows(B007, Fr(3, 5))),
          ("sticky reversing d=1/2", reversing_rows(STICKY, Fr(1, 2)))]
for name, (P0, P1) in worlds:
    dF, pi, c = long_run_contrast(P0, P1)
    occ = occupancy_table(P0, P1)
    lo, hi = min(occ.values()), max(occ.values())
    print(f"  {name}: Delta_F(pi) = {dF}; schedule occupancy pi(F) = {pi[F]} = {float(pi[F]):.4f}")
    print(f"    never {float(occ[(0,0,0)]):.4f}  always {float(occ[(1,1,1)]):.4f}  "
          f"state-contingent range [{float(lo):.4f}, {float(hi):.4f}]  "
          f"best {[k for k,v in occ.items() if v == hi]}  worst {[k for k,v in occ.items() if v == lo]}")
# closed forms for split(d): constant (1-d^2)/(3-d^2), best (1+d)/(3+d), worst (1-d)/(3-d), schedule 1/3
for d in (Fr(1, 2), Fr(7, 10)):
    occ = occupancy_table(*split_rows(d))
    assert occ[(0, 0, 0)] == occ[(1, 1, 1)] == (1 - d * d) / (3 - d * d)
    assert max(occ.values()) == (1 + d) / (3 + d) and min(occ.values()) == (1 - d) / (3 - d)
    assert stationary(mix(*split_rows(d)))[F] == Fr(1, 3)
print("  closed forms for split(d) verified exactly: never = always = (1-d^2)/(3-d^2), "
      "best (1+d)/(3+d), worst (1-d)/(3-d), schedule 1/3")
# reversing family: never = always = 2/7 in R-007's base for every d
for d in (Fr(1, 10), Fr(3, 10), Fr(1, 2), Fr(3, 5)):
    occ = occupancy_table(*reversing_rows(B007, d))
    assert occ[(0, 0, 0)] == occ[(1, 1, 1)] == Fr(2, 7)
print("  R-007 reversing, d in {1/10,3/10,1/2,3/5}: never = always = 2/7 exactly")


# ---------- O2: sign disagreement between Delta_F(pi) and always-vs-never occupancy
def rand_row(rng, den=10):
    cuts = sorted(rng.sample(range(1, den), 2))
    parts = [cuts[0], cuts[1] - cuts[0], den - cuts[1]]
    return [Fr(p, den) for p in parts]          # every entry >= 1/den, so kernels are irreducible


rng = random.Random(20261213)
found, trials, disagree, greedy_suboptimal = None, 2000, 0, 0
for t in range(trials):
    P0 = [rand_row(rng) for _ in range(3)]
    P1 = [rand_row(rng) for _ in range(3)]
    dF, _, _ = long_run_contrast(P0, P1)
    occ = occupancy_table(P0, P1)
    gap = occ[(1, 1, 1)] - occ[(0, 0, 0)]
    if dF * gap < 0:
        disagree += 1
        if found is None:
            found = (t, P0, P1, dF, gap)
    greedy = tuple(1 if P1[s][F] > P0[s][F] else 0 for s in range(3))
    if occ[greedy] < max(occ.values()):
        greedy_suboptimal += 1
print("\nO2. Long-run contrast vs sustained prompting (seeded grid search, denominator 10)")
t, P0, P1, dF, gap = found
print(f"  first disagreement at draw {t}:")
print(f"    prompt 0 rows {[[str(x) for x in r] for r in P0]}")
print(f"    prompt 1 rows {[[str(x) for x in r] for r in P1]}")
occ = occupancy_table(P0, P1)
print(f"    Delta_F(pi) = {fmt(dF)}   (> 0: the one-step contrast at the schedule's long-run law favours prompt 1)")
print(f"    always - never occupancy of F = {fmt(gap)}   (< 0: sustained prompting lowers time in F)")
print(f"  share of {trials} draws with opposite signs: {disagree}/{trials} = {disagree/trials:.3f}"
      "  [illustrative: depends on this generator]")

# ---------- O3: greedy vs occupancy-optimal (hand-built, exact)
G0 = [[Fr(8, 10), Fr(0), Fr(2, 10)], [Fr(0), Fr(95, 100), Fr(5, 100)], [H, Fr(0), H]]   # prompt 0
G1 = [[Fr(0), Fr(7, 10), Fr(3, 10)], [Fr(0), Fr(95, 100), Fr(5, 100)], [H, Fr(0), H]]   # prompt 1
occ = occupancy_table(G0, G1)
greedy = tuple(1 if G1[s][F] > G0[s][F] else 0 for s in range(3))
best = max(occ.values())
print("\nO3. One-step greedy vs occupancy-optimal (hand-built world; from F a person returns to 0)")
print(f"  greedy policy {greedy}: occupancy {fmt(occ[greedy])}")
print(f"  optimal policies {[k for k,v in occ.items() if v == best]}: occupancy {fmt(best)}")
assert occ[greedy] < best
print(f"  share of the O2 draws where greedy is not optimal: {greedy_suboptimal}/{trials} = "
      f"{greedy_suboptimal/trials:.3f}  [illustrative: depends on this generator]")


# ---------- W1: T_F = own-share average of within-state least-squares prompt coefficients
def simulate(rng, P0, P1, pi, days, beeps=6):
    s_from, a, e_to = [], [], []
    for _ in range(days):
        x = rng.choices(range(3), weights=[float(p) for p in pi])[0]
        for _ in range(beeps - 1):
            act = rng.randrange(2)
            row = (P1 if act else P0)[x]
            y = rng.choices(range(3), weights=[float(p) for p in row])[0]
            s_from.append(x); a.append(act); e_to.append(y); x = y
    return s_from, a, e_to


def tf_reference(s_from, a, e_to):          # R-008's definition (reference_tf in target_contrast_sim.py)
    n = len(s_from); tf = Fr(0)
    for s in range(3):
        n0 = sum(1 for x, b in zip(s_from, a) if x == s and b == 0)
        n1 = sum(1 for x, b in zip(s_from, a) if x == s and b == 1)
        if n0 and n1:
            h1 = sum(1 for x, b, y in zip(s_from, a, e_to) if x == s and b == 1 and y == F)
            h0 = sum(1 for x, b, y in zip(s_from, a, e_to) if x == s and b == 0 and y == F)
            tf += Fr(n0 + n1, n) * (Fr(h1, n1) - Fr(h0, n0))
    return tf


def ols_slope(xs, ys):                       # least squares of y on (1, x), exact
    m = len(xs); mx = Fr(sum(xs), m); my = Fr(sum(ys), m)
    sxx = sum((x - mx) ** 2 for x in xs); sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    return sxy / sxx


def tf_wcls(s_from, a, e_to):
    """Within each state: regress 1{next in F} on an intercept and the centred prompt (a - 1/2).
    With fair coins the WCLS weights are all 1. Average the slopes with own transition shares."""
    n = len(s_from); tot = Fr(0)
    for s in range(3):
        idx = [t for t, x in enumerate(s_from) if x == s]
        xs = [Fr(a[t]) - H for t in idx]; ys = [Fr(int(e_to[t] == F)) for t in idx]
        if len(set(a[t] for t in idx)) == 2:
            tot += Fr(len(idx), n) * ols_slope(xs, ys)
    return tot


rng2 = random.Random(20261214)
P0, P1 = split_rows(Fr(7, 10))
pi = stationary(mix(P0, P1))
worst = 0
for person in range(200):
    s, a, y = simulate(rng2, P0, P1, pi, days=rng2.choice([2, 5, 40]))
    diff = abs(tf_reference(s, a, y) - tf_wcls(s, a, y))
    worst = max(worst, diff)
print("\nW1. T_F vs own-share average of within-state least-squares prompt coefficients")
print(f"  200 simulated persons in split(7/10), 2-40 days: largest |difference| = {worst} (exact)")
assert worst == 0
print("\nAll assertions passed.")
