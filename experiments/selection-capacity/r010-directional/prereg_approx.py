"""R-010 pre-registration approximation (not a result). Claude daily run, 2026-12-11.

Committed with the R-010 register entry, before the simulation script exists. NumPy plus the
standard library; deterministic (no random numbers). Run: python3 -I prereg_approx.py

Question. When the prompt's effects on F = {2} have mixed signs across states, how often does the
one-sided target test (R-008's T_F, 199 i.i.d. label redraws with the path held fixed) reject when
the directional null holds? Two estimands, following GPT-6.2's 2026-12-10 design advice:
  E1  long-run (fixed reference law): Delta_F(pi) = sum_s pi_s c_s, pi the stationary law of the
      half-and-half chain. In the reversing worlds below Delta_F(pi) = 0 exactly, so every
      person is at the boundary and the unconditional rejection rate is the directional error.
  E2  realized shares: Delta_F(w_hat) = sum_s w_hat_s c_s, w_hat the person's own transition-start
      shares. Eligible persons have Delta_F(w_hat) <= 0; the directional error is the rejection
      rate among them.

Worlds ("reversing" prompt; chosen for an exact zero, not realism). Prompt 0 uses a reflection-
symmetric base B; prompt 1 moves mass d from state 0 to state 2 in row 0 and from state 2 to
state 0 in row 2. State contrasts for F = {2}: c = (+d, 0, -d). Bases: R-007's B (diagonal 0.6)
and a stickier base (diagonal 0.9), as in the 12-10 design sketch. R-007's base at d = 0.6 is the
one registered cell where the half-and-half chain jumps between the ends more than it stays
(lambda = M00 - M02 < 0).

Approximation. Linearize T_F = sum_s w_s [H_s1/M_s1 - H_s0/M_s0] around the true rows:
    T_F ~ Delta_F(w_hat) + (2/n) sum_t (2 a_t - 1) eps_t,   eps_t = 1{x_t+1 = 2} - P(2 | x_t, a_t),
a sum of i.i.d. per-day terms. One day (start from pi, 5 transitions, fair prompts) has
3 * 2^5 * 3^5 = 23,328 paths; their exact joint law gives the per-day mean and covariance of
X = N_0 - N_2 (so Delta_F(w_hat) = d X_sum / n) and Y = sum_t c(x_t) + 2 U. Persons sum D days and
are treated as bivariate normal. Unlike the 12-10 sketch, this keeps the covariance between the
outcome noise and later occupancy (the path's dependence on the labels), which drives E2's
selection effect. The randomization law of T_F given the path is approximated as normal, mean 0,
variance (4/n) sum_s pi_s pbar_s (1 - pbar_s); the 199-redraw rule p <= 0.05 is applied through
Pr(Binomial(199, S) <= 9), S = Pr(redraw >= observed). Empty cells, the second-order terms and the
person-to-person spread of the randomization variance are ignored.
"""
import itertools
from math import erf, exp, lgamma, log, sqrt

import numpy as np

K, T, F = 3, 5, 2
BASES = {'R007': [[.6, .3, .1], [.2, .6, .2], [.1, .3, .6]],
         'sticky': [[.9, .07, .03], [.05, .9, .05], [.03, .07, .9]]}
DS = {'R007': (0.1, 0.3, 0.5, 0.6), 'sticky': (0.1, 0.3, 0.5)}   # registered cells
DAYS = (40, 86)
REDRAWS, MAX_EXCEED = 199, 9                  # p = (1 + #exceed) / 200 <= 0.05  <=>  #exceed <= 9

Phi = np.vectorize(lambda x: 0.5 * (1.0 + erf(x / sqrt(2.0))))


def worlds(base, d):
    b = np.array(base, float)
    a = b.copy()
    a[0, 0] -= d; a[0, 2] += d; a[2, 2] -= d; a[2, 0] += d
    return b, a


def stationary(m):
    vals, vecs = np.linalg.eig(m.T)
    v = np.real(vecs[:, np.argmin(np.abs(vals - 1))])
    return v / v.sum()


PATHS = np.array(list(itertools.product(range(K), *([(0, 1)] * T), *([range(K)] * T))))
X1, LAB, NXT = PATHS[:, 0], PATHS[:, 1:1 + T], PATHS[:, 1 + T:]
FROM = np.column_stack([X1, NXT[:, :-1]])                       # x_1..x_5 (transition starts)


def day_moments(b, a):
    p = np.stack([b, a])                                         # p[label, from, to]
    pi = stationary((a + b) / 2)
    c = a[:, F] - b[:, F]
    prob = pi[X1] * np.prod(0.5 * p[LAB, FROM, NXT], axis=1)
    assert abs(prob.sum() - 1) < 1e-12
    x = (FROM == 0).sum(axis=1) - (FROM == 2).sum(axis=1)
    occ = c[FROM].sum(axis=1)
    u = ((2 * LAB - 1) * ((NXT == F) - p[LAB, FROM, F])).sum(axis=1)
    y = occ + 2 * u
    mean = np.array([prob @ x, prob @ y])
    dx, dy = x - mean[0], y - mean[1]
    cov = np.array([[prob @ (dx * dx), prob @ (dx * dy)], [prob @ (dx * dy), prob @ (dy * dy)]])
    # checks against the 12-10 sketch's closed forms
    var_u = prob @ (u - prob @ u) ** 2
    pbar = (p[0, :, F] + p[1, :, F]) / 2
    within = T * np.sum(pi * (p[0, :, F] * (1 - p[0, :, F]) + p[1, :, F] * (1 - p[1, :, F])) / 2)
    assert abs(var_u - within) < 1e-12
    return pi, c, pbar, mean, cov, prob @ (2 * u * (occ - prob @ occ))


def decomposition(b, a):
    """Per-day terms of Var(Y) - var_rand at the long-run boundary, in closed form.

    Var(Y) - 20 sum_s pi_s pbar_s (1 - pbar_s) = A + 4C, where
      A = 2 sum_{t<t'} Cov(c(x_t), c(x_t'))  (persistence of the contrast within a day) and
      C = Cov(O, U) = sum_{t<t'} sum_s pi_s sum_a (1/2)(2a - 1) Cov_{e ~ P_a(s)}(1{e = 2}, (M^(t'-t-1) c)(e))
          (outcome noise feeding later occupancy). Both are computed here without the path
    enumeration, as an independent check of day_moments.
    """
    m = (a + b) / 2
    pi = stationary(m)
    c = a[:, F] - b[:, F]
    p = np.stack([b, a])
    big_a, big_c = 0.0, 0.0
    for t in range(T):
        for tp in range(t + 1, T):
            g = np.linalg.matrix_power(m, tp - t - 1) @ c
            big_a += 2 * (pi @ (c * (np.linalg.matrix_power(m, tp - t) @ c)) - (pi @ c) ** 2)
            for s in range(K):
                for lab in (0, 1):
                    row = p[lab, s]
                    big_c += pi[s] * 0.5 * (2 * lab - 1) * np.sum(row * ((np.arange(K) == F) - row[F]) * g)
    return big_a, big_c


def binom_le(k, n, s):
    """Pr(Binomial(n, s) <= k) for an array s in (0, 1)."""
    s = np.clip(s, 1e-300, 1 - 1e-16)
    terms = [np.exp(lgamma(n + 1) - lgamma(j + 1) - lgamma(n - j + 1) + j * np.log(s)
                    + (n - j) * np.log1p(-s)) for j in range(k + 1)]
    return np.sum(terms, axis=0)


def rates(pi, pbar, mean, cov, days):
    n = T * days
    mu_x, mu_y = days * mean
    vx, vy, cxy = days * cov[0, 0], days * cov[1, 1], days * cov[0, 1]
    sd_rand = sqrt(4.0 / n * np.sum(pi * pbar * (1 - pbar)))
    sd_true = sqrt(vy) / n
    rho = cxy / sqrt(vx * vy)
    z = np.linspace(-9, 9, 36001)                                # standardized Y
    w = np.exp(-z * z / 2)
    w /= w.sum()
    t = (mu_y + z * sqrt(vy)) / n                                # T_F (linearized)
    q = binom_le(MAX_EXCEED, REDRAWS, 1 - Phi(t / sd_rand))      # Pr(reject | T_F = t)
    e1 = float(w @ q)
    # X_sum is an integer; X_sum <= 0  <=>  X_sum < 1/2 (continuity correction)
    mu_x_given = mu_x + rho * sqrt(vx) * z
    p_elig_given = Phi((0.5 - mu_x_given) / (sqrt(vx) * sqrt(1 - rho * rho)))
    p_elig = float(w @ p_elig_given)
    e2 = float(w @ (q * p_elig_given)) / p_elig
    return {'sd_rand': sd_rand, 'sd_true': sd_true, 'ratio': sd_true / sd_rand, 'rho_XY': rho,
            'slope': cxy / vx, 'e1': e1, 'p_elig': p_elig, 'e2': e2,
            'mean_x_elig': mu_x - sqrt(vx) * exp(-0.5 * ((0.5 - mu_x) / sqrt(vx)) ** 2)
            / sqrt(2 * np.pi) / float(Phi((0.5 - mu_x) / sqrt(vx)))}


def selection_shift(r, d, days):
    """E[T_F - Delta_F(w_hat) | eligible] in the linear-normal model: (slope - d) E[X | elig] / n."""
    return (r['slope'] - d) * r['mean_x_elig'] / (T * days)


def sketch_1210(b, a, days):
    """The 12-10 design sketch's rate (occupancy + within terms, no covariance), for comparison."""
    m = (a + b) / 2
    pi = stationary(m)
    c = a[:, F] - b[:, F]
    n = T * days
    cov = lambda k: pi @ (c * (np.linalg.matrix_power(m, k) @ c)) - (pi @ c) ** 2
    vday = sum(cov(abs(j - k)) for j in range(T) for k in range(T))
    pbar, p1, p0 = m[:, F], a[:, F], b[:, F]
    var_rand = 4 / n * np.sum(pi * pbar * (1 - pbar))
    var_true = days * vday / n ** 2 + 2 / n * np.sum(pi * (p1 * (1 - p1) + p0 * (1 - p0)))
    return 1 - float(Phi(1.645 * sqrt(var_rand / var_true)))


print('R-010 pre-registration approximation (normal, linearized; not a result).')
print(f"{'base':>6} {'d':>4} {'D':>3} | {'pi':>21} | {'sd_true/sd_rand':>15} {'rho(X,Y)':>8} | "
      f"{'E1 rate':>7} {'12-10':>6} | {'Pr(elig)':>8} {'shift/sd_rand':>13} {'E2 rate':>7}")
for name, base in BASES.items():
    for d in (0.0,) + DS[name]:
        b, a = worlds(base, d)
        pi, c, pbar, mean, cov, cov_occ_2u = day_moments(b, a)
        assert abs(pi[0] - pi[2]) < 1e-12 and abs(mean[0]) < 1e-10 and abs(mean[1]) < 1e-10
        for days in DAYS:
            r = rates(pi, pbar, mean, cov, days)
            if d > 0:
                old = f"{sketch_1210(b, a, days):6.3f}"
                tail = (f"{r['p_elig']:8.3f} {selection_shift(r, d, days) / r['sd_rand']:+13.3f} "
                        f"{r['e2']:7.4f}")
                rho = f"{r['rho_XY']:+8.3f}"
            else:
                old, rho, tail = '   n/a', '     n/a', '     n/a           n/a     n/a'
            print(f"{name:>6} {d:4.1f} {days:3d} | {np.array2string(pi, precision=4):>21} | "
                  f"{r['ratio']:15.4f} {rho} | {r['e1']:7.4f} {old} | {tail}")
print()
print('Per-day decomposition at the long-run boundary: Var(Y) - var_rand = A + 4C (closed form;')
print('checked against the path enumeration). In these reflection-symmetric worlds 4C = -2A, and')
print('A = 4 pi_0 d^2 sum_k (5 - k) lambda^k with lambda = B00 - B02 - d, so the linearized E1 test is')
print('conservative when lambda > 0 (persistent contrast) and anti-conservative when lambda < 0.')
for name, base in BASES.items():
    for d in DS[name]:
        b, a = worlds(base, d)
        pi, c, pbar, mean, cov, cov_occ_2u = day_moments(b, a)
        big_a, big_c = decomposition(b, a)
        lam = b[0, 0] - b[0, 2] - d                       # M00 - M02: persistence of the contrast
        closed = 4 * pi[0] * d * d * sum((T - k) * lam ** k for k in range(1, T))
        assert abs(closed - big_a) < 1e-12 and abs(4 * big_c + 2 * big_a) < 1e-12
        assert abs(2 * big_c - cov_occ_2u) < 1e-12
        var_rand_day = 4 * T * np.sum(pi * pbar * (1 - pbar))
        assert abs(cov[1, 1] - var_rand_day - (big_a + 4 * big_c)) < 1e-12
        print(f'{name:>6} d={d:.1f}: lambda = {lam:+.2f}, A = {big_a:+.4f}, 4C = {4 * big_c:+.4f}, '
              f'A + 4C = {big_a + 4 * big_c:+.4f} (var_rand per day {var_rand_day:.4f})')
print('E1: unconditional one-sided rejection rate (every person has Delta_F(pi) = 0 exactly).')
print('E2: rejection rate among persons with Delta_F(w_hat) <= 0 (n_0 <= n_2); d = 0 is the sharp null.')
print('shift/sd_rand: E[T_F - Delta_F(w_hat) | eligible] in units of the randomization SD (selection).')
print('12-10: the 12-10 sketch (no covariance between outcome noise and later occupancy; z = 1.645).')
