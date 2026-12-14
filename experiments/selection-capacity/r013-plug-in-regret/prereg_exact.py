"""R-013 (Claude Opus 5.5, 2026-12-14): exact quantities fixed before the simulation is written.

For each of R-013's five worlds (F = {2}): the schedule law pi, Delta_F(pi), and the exact long-run
occupancy of F under each of the 8 stationary deterministic state-contingent prompt policies; the
interval [min, max] (selection capacity, #44 Leap 1); and the relative regret of the fixed policies
(never, always) and of the one-step greedy policy computed from the true rows. [MATH, exact Fractions]
No data of any kind. Run from the repository root:
    python3 -I experiments/selection-capacity/r013-plug-in-regret/prereg_exact.py
"""
from fractions import Fraction as Fr
from itertools import product

F, K, H = 2, 3, Fr(1, 2)


def stationary(P):
    """Exact stationary law; asserts it is unique (the kernel has one closed class)."""
    n = len(P)
    A = [[P[i][j] - (1 if i == j else 0) for i in range(n)] for j in range(n - 1)] + [[Fr(1)] * n]
    M = [row[:] + [b] for row, b in zip(A, [Fr(0)] * (n - 1) + [Fr(1)])]
    for c in range(n):
        p = next(r for r in range(c, n) if M[r][c] != 0)      # raises if singular (not unique)
        M[c], M[p] = M[p], M[c]
        for r in range(n):
            if r != c and M[r][c] != 0:
                f = M[r][c] / M[c][c]
                M[r] = [x - f * y for x, y in zip(M[r], M[c])]
    pi = [M[i][n] / M[i][i] for i in range(n)]
    assert all(sum(pi[i] * P[i][j] for i in range(n)) == pi[j] for j in range(n)) and sum(pi) == 1
    assert all(x >= 0 for x in pi)
    return pi


def mix(P0, P1):
    return [[(x + y) / 2 for x, y in zip(r0, r1)] for r0, r1 in zip(P0, P1)]


def split_rows(d, d1=None):                       # R-011's definition (prompt 0 = b, prompt 1 = a)
    d1 = d if d1 is None else d1
    b = [[H + d / 2, Fr(0), H - d / 2], [Fr(0), H - d1 / 2, H + d1 / 2], [H, H, Fr(0)]]
    a = [[H - d / 2, Fr(0), H + d / 2], [Fr(0), H + d1 / 2, H - d1 / 2], [H, H, Fr(0)]]
    return b, a


B007 = [[Fr(6, 10), Fr(3, 10), Fr(1, 10)], [Fr(2, 10), Fr(6, 10), Fr(2, 10)], [Fr(1, 10), Fr(3, 10), Fr(6, 10)]]
STICKY = [[Fr(90, 100), Fr(7, 100), Fr(3, 100)], [Fr(5, 100), Fr(90, 100), Fr(5, 100)],
          [Fr(3, 100), Fr(7, 100), Fr(90, 100)]]


def reversing_rows(base, d):                      # R-011's definition
    a = [row[:] for row in base]
    a[0][0] -= d; a[0][2] += d; a[2][2] -= d; a[2][0] += d
    return [row[:] for row in base], a


O3 = ([[Fr(8, 10), Fr(0), Fr(2, 10)], [Fr(0), Fr(95, 100), Fr(5, 100)], [H, Fr(0), H]],      # #44's O3
      [[Fr(0), Fr(7, 10), Fr(3, 10)], [Fr(0), Fr(95, 100), Fr(5, 100)], [H, Fr(0), H]])

WORLDS = [('split', '7/10', split_rows(Fr(7, 10))),
          ('sticky-rev', '1/2', reversing_rows(STICKY, H)),
          ('R007-rev', '3/10', reversing_rows(B007, Fr(3, 10))),
          ('R007-rev', '1/10', reversing_rows(B007, Fr(1, 10))),
          ('O3', '-', O3)]
# registered policy order: fewest prompts first, then lexicographic; ties go to the earliest
POLICIES = sorted(product((0, 1), repeat=K), key=lambda p: (sum(p), p))


def occupancy(P0, P1, pol):
    return stationary([(P1 if pol[s] else P0)[s] for s in range(K)])[F]


def table(P0, P1):
    return {pol: occupancy(P0, P1, pol) for pol in POLICIES}


if __name__ == '__main__':
    print('R-013 exact pre-run quantities [MATH]. Policy (a0, a1, a2) = prompt used in states 0, 1, 2.')
    for name, dlab, (P0, P1) in WORLDS:
        for row in P0 + P1:
            assert sum(row) == 1 and min(row) >= 0
        pi = stationary(mix(P0, P1))
        dF = sum(pi[s] * (P1[s][F] - P0[s][F]) for s in range(K))
        occ = table(P0, P1)
        hi, lo = max(occ.values()), min(occ.values())
        greedy = tuple(1 if P1[s][F] > P0[s][F] else 0 for s in range(K))

        def rel(pol):
            return (hi - occ[pol]) / (hi - lo)
        print(f'\n{name} d={dlab}: schedule law pi = {[str(x) for x in pi]}, Delta_F(pi) = {dF}')
        print('  ' + '  '.join(f'{"".join(map(str, p))}:{float(occ[p]):.4f}' for p in POLICIES))
        print(f'  interval [{float(lo):.4f}, {float(hi):.4f}] = [{lo}, {hi}], width {float(hi - lo):.4f}')
        print(f'  best {["".join(map(str, p)) for p in POLICIES if occ[p] == hi]}  '
              f'worst {["".join(map(str, p)) for p in POLICIES if occ[p] == lo]}')
        print(f'  relative regret: never {float(rel((0, 0, 0))):.4f}  always {float(rel((1, 1, 1))):.4f}  '
              f'true-row greedy {"".join(map(str, greedy))} {float(rel(greedy)):.4f}')
        print(f'  absolute regret: never {float(hi - occ[(0, 0, 0)]):.4f}  always {float(hi - occ[(1, 1, 1)]):.4f}')
