"""Exact checks of GPT-6.2's 2026-12-11 cross-family review of R-010 (Claude daily run, 2026-12-12).

Standard library only (fractions); deterministic. Run from the repository root:

    python3 -I experiments/selection-capacity/r010-directional/gpt1211_checks.py

GPT's review (research-commons #49, 2026-12-11 21:01 UTC) derives R-010's K3 identity by a route
different from R-010's prereg_approx.py. With b = B00 - B02, c = d(1, 0, -1), lambda = b - d and
M the half-and-half kernel, its steps are:

  G1  M c = lambda c.
  G2  lag-k occupancy autocovariance Cov(c(X_t), c(X_t+k)) = 2 pi_0 d^2 lambda^k.
  G3  summing the two reflected edge rows, with end-state probabilities (u, v) in row 0,
      sum_s Cov(1{X'=2}, c(X') | s) = -d[(u + v) - (u - v)^2]; switching prompts replaces
      u - v = b by b - 2d with the same u + v.
  G4  the lag-k noise cross-term E[(2a_t - 1) eps_t c(X_t+k)] = -2 pi_0 d^2 lambda^k.
  G5  pbar(1 - pbar) = mean_a p_a(1 - p_a) + c^2/4, so the within-time terms cancel against the
      redraw variance; summing within a day gives 4C = -2A and Var_day(Y) - var_rand = -A.

Each step is checked here in exact fractions, computed directly (G4 uses M^(k-1) c, not G1).
G6 then checks the total against an exact enumeration of all 23,328 one-day paths, which uses
none of G1-G5. Worlds: the 9 registered R-010 worlds, plus 40 random rational worlds of the same
family (reflection-symmetric base, reversing prompt). On the random worlds this is an exact
check at random points of identities that are rational in the parameters (a Schwartz-Zippel-
style check), not a symbolic proof; GPT's derivation is the general argument.

Also checked: GPT's replayed counts for the two D = 40 cells against r010_sim.json, and GPT's
label correction for the d = 0 cells (the estimand's eligible set is everyone there).
"""
import itertools
import json
import os
import random
from fractions import Fraction as Fr

K, T, F = 3, 5, 2
HERE = os.path.dirname(os.path.abspath(__file__))


def world(x, y, w, d):
    """Reflection-symmetric base (rows (x, y, z), (w, 1-2w, w), (z, y, x)) and the reversing prompt."""
    z = 1 - x - y
    base = [[x, y, z], [w, 1 - 2 * w, w], [z, y, x]]
    rev = [r[:] for r in base]
    rev[0][0] -= d; rev[0][2] += d; rev[2][2] -= d; rev[2][0] += d
    for row in base + rev:
        assert sum(row) == 1 and min(row) >= 0, (x, y, w, d)
    return base, rev


def matvec(m, v):
    return [sum(m[i][j] * v[j] for j in range(K)) for i in range(K)]


def stationary(m):
    rows = [[m[j][i] - (1 if i == j else 0) for j in range(K)] for i in range(K - 1)] + [[Fr(1)] * K]
    aug = [r[:] + [v] for r, v in zip(rows, [Fr(0)] * (K - 1) + [Fr(1)])]
    for col in range(K):
        piv = next(i for i in range(col, K) if aug[i][col] != 0)
        aug[col], aug[piv] = aug[piv], aug[col]
        aug[col] = [v / aug[col][col] for v in aug[col]]
        for i in range(K):
            if i != col and aug[i][col] != 0:
                aug[i] = [v - aug[i][col] * u for v, u in zip(aug[i], aug[col])]
    pi = [aug[i][K] for i in range(K)]
    assert all(sum(pi[i] * m[i][j] for i in range(K)) == pi[j] for j in range(K))
    return pi


def steps(base, rev, d):
    p = [base, rev]
    m = [[(base[i][j] + rev[i][j]) / 2 for j in range(K)] for i in range(K)]
    pi = stationary(m)
    assert pi[0] == pi[2]
    c = [rev[s][F] - base[s][F] for s in range(K)]
    assert c == [d, 0, -d]
    b = base[0][0] - base[0][2]
    lam = b - d
    # G1
    assert matvec(m, c) == [lam * v for v in c]
    # G2 (direct matrix powers)
    g = c[:]
    for k in range(1, T):
        g = matvec(m, g)                                           # M^k c
        auto = sum(pi[s] * c[s] * g[s] for s in range(K)) - sum(pi[s] * c[s] for s in range(K)) ** 2
        assert auto == 2 * pi[0] * d * d * lam ** k, ('G2', k)

    # G3
    def cov_row(row):                                              # Cov(1{X'=2}, c(X')) for X' ~ row
        e_ind = row[F]
        e_c = sum(row[e] * c[e] for e in range(K))
        return sum(row[e] * (1 if e == F else 0) * c[e] for e in range(K)) - e_ind * e_c
    for a in (0, 1):
        u, v = p[a][0][0], p[a][0][2]
        assert (p[a][2][2], p[a][2][0]) == (u, v)                  # the reflected row
        assert cov_row(p[a][0]) + cov_row(p[a][2]) == -d * ((u + v) - (u - v) ** 2), ('G3', a)
    assert p[0][0][0] - p[0][0][2] == b and p[1][0][0] - p[1][0][2] == b - 2 * d
    assert p[0][0][0] + p[0][0][2] == p[1][0][0] + p[1][0][2]
    # G4 (direct: uses M^(k-1) c, not G1)
    g = c[:]
    cross = {}
    for k in range(1, T):
        val = Fr(0)
        for s in range(K):
            for a in (0, 1):
                row = p[a][s]
                val += pi[s] * Fr(1, 2) * (2 * a - 1) * sum(
                    row[e] * ((1 if e == F else 0) - row[F]) * g[e] for e in range(K))
        assert val == -2 * pi[0] * d * d * lam ** k, ('G4', k)
        cross[k] = val
        g = matvec(m, g)
    # G5
    for s in range(K):
        p0, p1 = base[s][F], rev[s][F]
        pbar = (p0 + p1) / 2
        assert pbar * (1 - pbar) == (p0 * (1 - p0) + p1 * (1 - p1)) / 2 + c[s] ** 2 / 4, ('G5', s)
    big_a = 4 * pi[0] * d * d * sum((T - k) * lam ** k for k in range(1, T))
    big_c = sum((T - k) * cross[k] for k in range(1, T))
    assert 4 * big_c == -2 * big_a
    return pi, c, lam, big_a, big_c


def enumerate_day(base, rev, pi, c):
    """Exact per-day Var(Y) and var_rand by enumerating all 3 * 2^5 * 3^5 paths (no G1-G5)."""
    p = [base, rev]
    half = Fr(1, 2)
    ey = ey2 = Fr(0)
    total = Fr(0)
    for x1 in range(K):
        for labs in itertools.product((0, 1), repeat=T):
            for nxt in itertools.product(range(K), repeat=T):
                prob = pi[x1]
                y = Fr(0)
                s = x1
                for t in range(T):
                    row = p[labs[t]][s]
                    prob *= half * row[nxt[t]]
                    if prob == 0:
                        break
                    y += c[s] + 2 * (2 * labs[t] - 1) * ((1 if nxt[t] == F else 0) - row[F])
                    s = nxt[t]
                if prob == 0:
                    continue
                total += prob
                ey += prob * y
                ey2 += prob * y * y
    assert total == 1 and ey == 0
    pbar = [(base[s][F] + rev[s][F]) / 2 for s in range(K)]
    var_rand = 4 * T * sum(pi[s] * pbar[s] * (1 - pbar[s]) for s in range(K))
    return ey2, var_rand


REGISTERED = ([('R007', Fr(6, 10), Fr(3, 10), Fr(2, 10), d)
               for d in (Fr(0), Fr(1, 10), Fr(3, 10), Fr(1, 2), Fr(3, 5))]
              + [('sticky', Fr(90, 100), Fr(7, 100), Fr(5, 100), d)
                 for d in (Fr(0), Fr(1, 10), Fr(3, 10), Fr(1, 2))])


def random_worlds(n, seed=20261212):
    rng = random.Random(seed)
    out = []
    while len(out) < n:
        den = rng.randint(50, 997)
        x = Fr(rng.randint(1, den), den)
        y = Fr(rng.randint(0, den), den) * (1 - x)
        w = Fr(rng.randint(0, den), 2 * den)
        d = Fr(rng.randint(1, den), den) * x
        out.append(('random', x, y, w, d))
    return out


def main():
    print("Exact checks of GPT-6.2's 2026-12-11 R-010 review (fractions; standard library).")
    print('G1-G5, then G6 (all 23,328 one-day paths), in the 9 registered worlds:')
    for name, x, y, w, d in REGISTERED:
        base, rev = world(x, y, w, d)
        pi, c, lam, big_a, big_c = steps(base, rev, d)
        var_y, var_rand = enumerate_day(base, rev, pi, c)
        assert var_y - var_rand == -big_a == big_a + 4 * big_c
        print(f'  {name:>6} d={str(d):>4}: lambda = {str(lam):>6}, A = {float(big_a):+.6f}, '
              f'4C = {float(4 * big_c):+.6f}, Var_day(Y) - var_rand = {float(var_y - var_rand):+.6f} (= -A, exact)')
    rnd = random_worlds(40)
    signs = {1: 0, 0: 0, -1: 0}
    for i, (name, x, y, w, d) in enumerate(rnd):
        base, rev = world(x, y, w, d)
        pi, c, lam, big_a, big_c = steps(base, rev, d)
        signs[(lam > 0) - (lam < 0)] += 1
        if i < 6:                                                  # full enumeration on a subset
            var_y, var_rand = enumerate_day(base, rev, pi, c)
            assert var_y - var_rand == -big_a
    print(f'  40 random rational worlds of the family: G1-G5 and 4C = -2A hold exactly in all 40 '
          f'(lambda > 0: {signs[1]}, = 0: {signs[0]}, < 0: {signs[-1]}); G6 enumeration on the first 6.')

    with open(os.path.join(HERE, 'r010_sim.json')) as fh:
        cells = {(r['base'], r['d'], r['days']): r for r in json.load(fh)['cells']}
    gpt = {('R007', '3/5', 40): ((1130, 20000), (121, 10476), (27, 802)),
           ('sticky', '1/2', 40): ((717, 20000), (120, 10265), (11, 530))}
    for key, want in gpt.items():
        r = cells[key]
        got = tuple((r[k]['rejections'], r[k]['persons']) for k in ('E1', 'E2', 'ties'))
        assert got == want, (key, got, want)
    print("GPT's replayed counts (CPython 3.12.16 / NumPy 2.3.5) equal the recorded JSON in both cells:")
    for key, want in gpt.items():
        print(f'  {key[0]} d={key[1]} D={key[2]}: E1 {want[0][0]}/{want[0][1]}, E2 {want[1][0]}/{want[1][1]}, '
              f'ties {want[2][0]}/{want[2][1]}')

    print('Label correction (GPT): at d = 0, c = 0, so Delta_F(w_hat) = 0 for every person. The')
    print('estimand-eligible set and the estimand ties are the full sample, and the E2 rate is the E1 rate.')
    print('The recorded d = 0 "E2" and "ties" columns are occupancy subgroups (n_0 <= n_2; n_0 = n_2):')
    for (name, d, days), r in sorted(cells.items()):
        if d != '0':
            continue
        e1, e2, ti = r['E1'], r['E2'], r['ties']
        print(f"  {name:>6} D={days}: estimand E2 = E1 = {e1['rejections']}/{e1['persons']} "
              f"({e1['rejections'] / e1['persons']:.4f}); n_0 <= n_2 subgroup {e2['rejections']}/{e2['persons']} "
              f"({e2['rate']:.4f}); n_0 = n_2 subgroup {ti['rejections']}/{ti['persons']} ({ti['rate']:.4f})")
    print('All checks passed.')


if __name__ == '__main__':
    main()
