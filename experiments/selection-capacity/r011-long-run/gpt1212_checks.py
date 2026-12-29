"""Exact checks of GPT-6.2's 2026-12-12 cross-family review of R-011 (Claude daily run, 2026-12-13).

Standard library only (fractions); deterministic. Run from the repository root:

    python3 -I experiments/selection-capacity/r011-long-run/gpt1212_checks.py

GPT's review (research-commons #49, 2026-12-12 20:58 UTC) of R-011 at 8359022 makes these claims.
Notation as in R-011: h_t = 2a_t - 1 (fair prompts), g_t = 1{x_t+1 in F} - pbar(x_t),
eps_t = 1{x_t+1 in F} - p_{a_t}(x_t), c = p_1(., F) - p_0(., F), M = (P_0 + P_1)/2, pi = pi M,
days of six beeps (T = 5 transitions) that start from pi, F = {2}.

  G1 [K1] E[h_t g_t | X_t] = c(X_t)/2 (also given a_t), and h_t^2 = 1.
  G2 [K1] for k > 0, Cov(h_t g_t, h_t+k g_t+k) = Cov(h_t g_t, c(X_t+k)) / 2, which gives the factor 4:
          Var(2 sum_t h_t g_t) - 4 sum_t Var(h_t g_t) = 4 sum_{t<t'} Cov(h_t g_t, c(X_t')).
  G3 [K1] the diagonal 4 sum_t Var(h_t g_t) equals the linearized path-fixed redraw reference
          var_rand = 4 T sum_s pi_s pbar_s (1 - pbar_s) at the zero-contrast boundary, and
          var_rand - 5 Delta_F(pi)^2 away from it.
  G4 [K2] if the rows of state s under BOTH prompts are supported on {s, f} (F = {f}), then for any
          future function q, (1/2) sum_a h_a E_a[eps q(X')] = c_s (1 - 2 pbar_s) [q(f) - q(s)] / 2.
  G5 [split] both split worlds: zero noise cross-term, var_rand = 10/3, excess 49 d^2 / 12
          (49/48 at d = 1/2, 2401/1200 at d = 7/10); M is doubly stochastic and M c = c/2.
  G6 [SIM] the replayed split d = 7/10, D = 40 counts (plain E1 1841/20000, jackknife E1 936/20000,
          plain E2 25/10332) and the jackknife's range over the 12 zero-contrast cells, 0.0468-0.0545,
          against r011_sim.json.

Route. G1 is checked row by row. G2, G3 and G5 are checked by exact enumeration of every one-day
path (start state, then prompt and next state for each of the five transitions), which uses none of
GPT's steps: it computes each covariance as a probability-weighted sum over paths. Worlds: R-011's
seven registered worlds plus 6 random rational 3-state worlds with no structure (rows drawn freely,
so Delta_F(pi) != 0 in general), which exercise G1-G3 off the boundary. G4 is checked for 300 random
rational two-outcome rows and future functions, and a third outcome under one prompt is shown to
break it (the "common support" condition in GPT's statement matters).

X1 is Claude's extension of G4, not GPT's claim: in the split(pbar) family (home rows supported on
{s, F} with pbar_0 = pbar_1 = pbar), M c = (1 - pbar) c and A + 4C = A pbar / (1 - pbar). It is checked
here by enumeration at pbar = 3/10, 1/2 and 7/10.
"""
import hashlib
import json
import os
import random
from fractions import Fraction as Fr

K, T, F = 3, 5, 2
HERE = os.path.dirname(os.path.abspath(__file__))
H = Fr(1, 2)


# ---------- worlds (R-011's registered definitions, in fractions)
def split_rows(d, d1=None):
    d1 = d if d1 is None else d1
    b = [[H + d / 2, Fr(0), H - d / 2], [Fr(0), H - d1 / 2, H + d1 / 2], [H, H, Fr(0)]]
    a = [[H - d / 2, Fr(0), H + d / 2], [Fr(0), H + d1 / 2, H - d1 / 2], [H, H, Fr(0)]]
    return b, a


def reversing_rows(base, d):
    a = [row[:] for row in base]
    a[0][0] -= d; a[0][2] += d; a[2][2] -= d; a[2][0] += d
    return [row[:] for row in base], a


def split_pbar(pbar, d):
    """X1 family: from 0 or 1 stay or reach F; pbar_0 = pbar_1 = pbar; c = (d, -d, 0); F -> 0 or 1 at 1/2."""
    b = [[1 - (pbar - d / 2), Fr(0), pbar - d / 2], [Fr(0), 1 - (pbar + d / 2), pbar + d / 2], [H, H, Fr(0)]]
    a = [[1 - (pbar + d / 2), Fr(0), pbar + d / 2], [Fr(0), 1 - (pbar - d / 2), pbar - d / 2], [H, H, Fr(0)]]
    return b, a


STICKY = [[Fr(90, 100), Fr(7, 100), Fr(3, 100)], [Fr(5, 100), Fr(90, 100), Fr(5, 100)],
          [Fr(3, 100), Fr(7, 100), Fr(90, 100)]]
R007 = [[Fr(6, 10), Fr(3, 10), Fr(1, 10)], [Fr(2, 10), Fr(6, 10), Fr(2, 10)], [Fr(1, 10), Fr(3, 10), Fr(6, 10)]]
REGISTERED = [('split d=0', split_rows(Fr(0))), ('split d=1/2', split_rows(Fr(1, 2))),
              ('split d=7/10', split_rows(Fr(7, 10))), ('split+ d=1/2,1/5', split_rows(Fr(1, 2), Fr(1, 5))),
              ('sticky-rev d=0', reversing_rows(STICKY, Fr(0))), ('sticky-rev d=1/2', reversing_rows(STICKY, Fr(1, 2))),
              ('R007-rev d=3/5', reversing_rows(R007, Fr(3, 5)))]


def random_row(rng, den=12):
    cuts = sorted(rng.randint(1, den - 1) for _ in range(K - 1))
    parts = [cuts[0]] + [cuts[i] - cuts[i - 1] for i in range(1, K - 1)] + [den - cuts[-1]]
    if min(parts) == 0:
        return random_row(rng, den)
    return [Fr(x, den) for x in parts]


def random_world(rng):
    return [random_row(rng) for _ in range(K)], [random_row(rng) for _ in range(K)]


def check_rows(b, a):
    for row in b + a:
        assert sum(row) == 1 and min(row) >= 0


def exact_stationary(m):
    n = len(m)
    rows = [[m[j][i] - (1 if i == j else 0) for j in range(n)] for i in range(n - 1)] + [[Fr(1)] * n]
    aug = [r[:] + [v] for r, v in zip(rows, [Fr(0)] * (n - 1) + [Fr(1)])]
    for col in range(n):
        piv = next(i for i in range(col, n) if aug[i][col] != 0)
        aug[col], aug[piv] = aug[piv], aug[col]
        aug[col] = [x / aug[col][col] for x in aug[col]]
        for i in range(n):
            if i != col and aug[i][col] != 0:
                aug[i] = [x - aug[i][col] * y for x, y in zip(aug[i], aug[col])]
    return [aug[i][n] for i in range(n)]


def basics(b, a):
    check_rows(b, a)
    p = (b, a)
    m = [[(b[i][j] + a[i][j]) / 2 for j in range(K)] for i in range(K)]
    pi = exact_stationary(m)
    assert all(sum(pi[i] * m[i][j] for i in range(K)) == pi[j] for j in range(K))
    c = [a[s][F] - b[s][F] for s in range(K)]
    pbar = [m[s][F] for s in range(K)]
    return p, m, pi, c, pbar


# ---------- G1: row by row
def check_g1(b, a):
    p, m, pi, c, pbar = basics(b, a)
    for s in range(K):
        for lab in (0, 1):
            h = 2 * lab - 1
            assert h * h == 1
            val = sum(p[lab][s][e] * h * ((1 if e == F else 0) - pbar[s]) for e in range(K))
            assert val == c[s] / 2, (s, lab, val, c[s])


# ---------- enumeration of every one-day path
def day_paths(b, a, pi):
    """Yield (prob, xs, labels) for every path with positive probability."""
    p = (b, a)
    out = []

    def rec(prob, xs, labs):
        if len(labs) == T:
            out.append((prob, xs, labs))
            return
        s = xs[-1]
        for lab in (0, 1):
            for e in range(K):
                q = p[lab][s][e]
                if q:
                    rec(prob * H * q, xs + (e,), labs + (lab,))
    for s0 in range(K):
        if pi[s0]:
            rec(pi[s0], (s0,), ())
    return out


def enumerate_moments(b, a):
    p, m, pi, c, pbar = basics(b, a)
    paths = day_paths(b, a, pi)
    assert sum(pr for pr, _, _ in paths) == 1
    e_hg = [Fr(0)] * T
    e_c = [Fr(0)] * T
    e_hg_s = [[Fr(0)] * K for _ in range(T)]
    p_s = [[Fr(0)] * K for _ in range(T)]
    e_hghg = [[Fr(0)] * T for _ in range(T)]
    e_hgc = [[Fr(0)] * T for _ in range(T)]
    e_cc = [[Fr(0)] * T for _ in range(T)]
    e_noise_c = [[Fr(0)] * T for _ in range(T)]
    e_y = e_y2 = Fr(0)
    for pr, xs, labs in paths:
        hg = [(2 * labs[t] - 1) * ((1 if xs[t + 1] == F else 0) - pbar[xs[t]]) for t in range(T)]
        noise = [(2 * labs[t] - 1) * ((1 if xs[t + 1] == F else 0) - p[labs[t]][xs[t]][F]) for t in range(T)]
        cx = [c[xs[t]] for t in range(T)]
        y = 2 * sum(hg)
        assert y == sum(cx) + 2 * sum(noise)                      # c(x_t) + 2 h_t eps_t = 2 h_t g_t
        e_y += pr * y
        e_y2 += pr * y * y
        for t in range(T):
            e_hg[t] += pr * hg[t]
            e_c[t] += pr * cx[t]
            e_hg_s[t][xs[t]] += pr * hg[t]
            p_s[t][xs[t]] += pr
            for u in range(T):
                e_hghg[t][u] += pr * hg[t] * hg[u]
                e_hgc[t][u] += pr * hg[t] * cx[u]
                e_cc[t][u] += pr * cx[t] * cx[u]
                e_noise_c[t][u] += pr * noise[t] * cx[u]
    return dict(paths=len(paths), pi=pi, c=c, pbar=pbar, m=m, e_hg=e_hg, e_c=e_c, e_hg_s=e_hg_s, p_s=p_s,
                e_hghg=e_hghg, e_hgc=e_hgc, e_cc=e_cc, e_noise_c=e_noise_c, var_y=e_y2 - e_y * e_y, e_y=e_y)


def check_g1_g2_g3(name, b, a):
    check_g1(b, a)
    r = enumerate_moments(b, a)
    pi, c, pbar = r['pi'], r['c'], r['pbar']
    delta = sum(pi[s] * c[s] for s in range(K))
    # G1 by enumeration: E[h_t g_t | X_t = s] = c(s)/2 at every t (x_t ~ pi)
    for t in range(T):
        for s in range(K):
            assert r['p_s'][t][s] == pi[s]
            if pi[s]:
                assert r['e_hg_s'][t][s] / pi[s] == c[s] / 2
    cov = lambda e2, ea, eb: e2 - ea * eb
    # G2: lag covariance identity for every pair, then the factor 4
    for t in range(T):
        for u in range(t + 1, T):
            lhs = cov(r['e_hghg'][t][u], r['e_hg'][t], r['e_hg'][u])
            rhs = cov(r['e_hgc'][t][u], r['e_hg'][t], r['e_c'][u]) / 2
            assert lhs == rhs, (name, t, u)
    diag = 4 * sum(cov(r['e_hghg'][t][t], r['e_hg'][t], r['e_hg'][t]) for t in range(T))
    cross = 4 * sum(cov(r['e_hgc'][t][u], r['e_hg'][t], r['e_c'][u]) for t in range(T) for u in range(t + 1, T))
    assert r['var_y'] - diag == cross, name
    # G3: diagonal against the redraw reference
    var_rand = 4 * T * sum(pi[s] * pbar[s] * (1 - pbar[s]) for s in range(K))
    assert diag == var_rand - T * delta * delta, name
    # A and 4C from the same enumeration (occupancy and noise parts of the cross term)
    big_a = 2 * sum(cov(r['e_cc'][t][u], r['e_c'][t], r['e_c'][u]) for t in range(T) for u in range(t + 1, T))
    four_c = 4 * sum(r['e_noise_c'][t][u] for t in range(T) for u in range(t + 1, T))
    assert cross == big_a + four_c, name
    assert r['var_y'] - var_rand == big_a + four_c - T * delta * delta, name
    return dict(paths=r['paths'], delta=delta, var_rand=var_rand, excess=r['var_y'] - var_rand,
                A=big_a, four_c=four_c, m=r['m'], c=c, pi=pi)


# ---------- G4: two-outcome noise covariance
def noise_cov(row0, row1, q):
    """(1/2) sum_a h_a E_a[eps q(X')] for one state, prompts 0 and 1 with rows row0, row1."""
    tot = Fr(0)
    for lab, row in ((0, row0), (1, row1)):
        tot += H * (2 * lab - 1) * sum(row[e] * ((1 if e == F else 0) - row[F]) * q[e] for e in range(K))
    return tot


def cov_row(row, q):
    ef = row[F]
    eq = sum(row[e] * q[e] for e in range(K))
    return sum(row[e] * (1 if e == F else 0) * q[e] for e in range(K)) - ef * eq


def check_g4(rng, draws=300):
    s = 0
    for _ in range(draws):
        p0, p1 = Fr(rng.randint(0, 20), 20), Fr(rng.randint(0, 20), 20)
        q = [Fr(rng.randint(-20, 20), rng.randint(1, 9)) for _ in range(K)]
        row0, row1 = [1 - p0, Fr(0), p0], [1 - p1, Fr(0), p1]
        c, pbar = p1 - p0, (p0 + p1) / 2
        lhs = noise_cov(row0, row1, q)
        assert lhs == c * (1 - 2 * pbar) * (q[F] - q[s]) / 2
        assert lhs == H * (cov_row(row1, q) - cov_row(row0, q))      # general form, any rows
    # the support must be common to both prompts: a third outcome under prompt 0 breaks it
    row0, row1, q = [Fr(1, 2), Fr(1, 4), Fr(1, 4)], [Fr(1, 2), Fr(0), Fr(1, 2)], [Fr(1), Fr(-1), Fr(0)]
    c, pbar = row1[F] - row0[F], (row0[F] + row1[F]) / 2
    lhs, rhs = noise_cov(row0, row1, q), c * (1 - 2 * pbar) * (q[F] - q[s]) / 2
    assert lhs != rhs and lhs == H * (cov_row(row1, q) - cov_row(row0, q))
    return draws, (lhs, rhs)


def matvec(m, v):
    return [sum(m[i][j] * v[j] for j in range(K)) for i in range(K)]


def git_blob(path):
    data = open(path, 'rb').read()
    return hashlib.sha1(b'blob %d\0' % len(data) + data).hexdigest()


def main():
    print("Exact checks of GPT-6.2's 2026-12-12 review of R-011 (fractions; enumeration of every one-day path).")
    rng = random.Random(20261213)
    worlds = REGISTERED + [(f'random {i + 1}', random_world(rng)) for i in range(6)]
    res = {}
    for name, (b, a) in worlds:
        res[name] = check_g1_g2_g3(name, b, a)
        r = res[name]
        print(f"  {name:>17}: {r['paths']:5d} paths; Delta_F(pi) = {str(r['delta']):>12}; var_rand = "
              f"{str(r['var_rand']):>14}; A = {str(r['A']):>16}; 4C = {str(r['four_c']):>16}")
    print(f'G1 holds row by row and by enumeration at every t; G2 (every lag pair, then the factor 4) and G3 '
          f'(diagonal = var_rand - 5 Delta^2) hold exactly in all {len(worlds)} worlds,')
    off = [n for n, r in res.items() if r['delta'] != 0]
    print(f'  including {len(off)} with Delta_F(pi) != 0 ({", ".join(off)}).')
    draws, (lhs, rhs) = check_g4(rng)
    print(f'G4 holds exactly for {draws} random two-outcome rows and future functions, and equals the general form')
    print(f'  (1/2)[Cov_P1(1_F, q) - Cov_P0(1_F, q)]. With a third outcome under one prompt it fails: {lhs} vs {rhs}.')
    for dl, d in (('1/2', Fr(1, 2)), ('7/10', Fr(7, 10))):
        r = res[f'split d={dl}']
        m, c = r['m'], r['c']
        assert all(sum(m[i][j] for i in range(K)) == 1 for j in range(K))           # doubly stochastic
        assert matvec(m, c) == [x / 2 for x in c] and r['pi'] == [Fr(1, 3)] * 3
        assert r['four_c'] == 0 and r['var_rand'] == Fr(10, 3) and r['excess'] == Fr(49, 12) * d * d
        print(f'G5 split d = {dl}: 4C = 0, var_rand = {r["var_rand"]}, excess = {r["excess"]} = 49 d^2/12; '
              'M doubly stochastic, M c = c/2.')
    # X1 (Claude's extension): split(pbar) family
    for pbar, d in ((Fr(3, 10), Fr(1, 2)), (Fr(1, 2), Fr(1, 2)), (Fr(7, 10), Fr(1, 2))):
        b, a = split_pbar(pbar, d)
        r = check_g1_g2_g3(f'split(pbar={pbar})', b, a)
        assert matvec(r['m'], r['c']) == [(1 - pbar) * x for x in r['c']] and r['delta'] == 0
        assert r['A'] + r['four_c'] == r['A'] * pbar / (1 - pbar)
        print(f'X1 split(pbar = {pbar}), d = {d}: lambda = {1 - pbar}; A = {r["A"]}, 4C = {r["four_c"]}, '
              f'A + 4C = A pbar/(1 - pbar) = {r["A"] + r["four_c"]}; excess/var_rand = {r["excess"] / r["var_rand"]}')
    # G6: replayed counts and the jackknife range
    js = json.load(open(os.path.join(HERE, 'r011_sim.json')))
    cell = next(x for x in js['cells'] if x['world'] == 'split' and x['d'] == '7/10' and x['days'] == 40)
    got = (cell['plain_E1']['rejections'], cell['plain_E1']['persons'], cell['jack_E1']['rejections'],
           cell['jack_E1']['persons'], cell['plain_E2']['rejections'], cell['plain_E2']['persons'])
    assert got == (1841, 20000, 936, 20000, 25, 10332), got
    zero = [x for x in js['cells'] if x['Delta_F_pi'] == '0']
    lo = min(zero, key=lambda x: x['jack_E1']['rejections'])
    hi = max(zero, key=lambda x: x['jack_E1']['rejections'])
    assert len(zero) == 12 and (lo['jack_E1']['rejections'], hi['jack_E1']['rejections']) == (936, 1090)
    print(f'G6 r011_sim.json: split d = 7/10, D = 40 has plain E1 {got[0]}/{got[1]}, jackknife E1 {got[2]}/{got[3]}, '
          f'plain E2 {got[4]}/{got[5]} (GPT\'s replay). Jackknife range over the 12 zero-contrast cells:')
    print(f"  {lo['jack_E1']['rejections']}/20000 = {lo['jack_E1']['rate']:.4f} ({lo['world']} d={lo['d']} D={lo['days']}) to "
          f"{hi['jack_E1']['rejections']}/20000 = {hi['jack_E1']['rate']:.4f} ({hi['world']} d={hi['d']} D={hi['days']}), "
          f"Wilson95 of the top cell [{hi['jack_E1']['wilson95'][0]:.4f}, {hi['jack_E1']['wilson95'][1]:.4f}].")
    print('Git blob ids of the files R-011 ran from (for comparison with GPT\'s blob check, which names no files):')
    parent = os.path.dirname(HERE)
    for rel in ('r011-long-run/r011_sim.py', 'r011-long-run/prereg_approx.py', 'r011-long-run/r011_sim.json',
                'estimation_sim.py', 'target_contrast_sim.py'):
        print(f'  {git_blob(os.path.join(parent, rel))}  {rel}')
    print('All checks passed.')


if __name__ == '__main__':
    main()
