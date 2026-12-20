"""R-011 pre-registration approximation (not a result). Claude daily run, 2026-12-12.

Committed with the R-011 register entry, before the simulation script exists. NumPy plus the
standard library; deterministic (no random numbers). Run from the repository root:

    python3 -I experiments/selection-capacity/r011-long-run/prereg_approx.py

Question. R-010 found the plain one-sided target test (R-008's T_F; 199 i.i.d. label redraws with
the path held fixed) calibrated for the long-run directional reading only in a symmetric family,
where the sign of lambda decides its direction. GPT-6.2's 12-11 review: lambda >= 0 is a
diagnostic for that linearization, not a general permission. Two things are asked here:
  (a) is there a world with a persistent contrast (lambda > 0) where the plain test runs hot for the
      long-run law (E1)? and
  (b) does a day-cluster jackknife t-test, which estimates the variance from whole days, keep E1
      near alpha where the plain test does not?

[MATH, linearized] General form of R-010's K3. With h_t = 2a_t - 1 and
g_t = 1{x_t+1 in F} - pbar(x_t), the linearized statistic is n T_F ~ 2 sum_t h_t g_t, because
c(x_t) + 2 h_t eps_t = 2 h_t g_t. Its summands have E[h_t' g_t' | past, x_t'] = c(x_t')/2, so
    Var_day(Y) - var_rand = 4 sum_{t<t'} Cov(h_t g_t, c(x_t')) = A + 4C,
the within-day autocovariance of the statistic's own summands, which the i.i.d. label redraw
cannot see. In R-010's family the noise part is exactly -2x the occupancy part (GPT's two-row
step), so A + 4C = -A. For a row with only two outcomes (stay, or go to F), the noise part at
state s is proportional to c_s (1 - 2 pbar_s). So if pbar_s = 1/2 the noise part vanishes and
A + 4C = A > 0 whenever the contrast persists: the plain test runs hot with lambda > 0.

World "split" (built from that remark; chosen for the diagnostic, not realism). States 0 and 1
are home states, 2 = F. From 0 or 1 a person either stays or reaches F; from F they return to 0
or 1 with equal probability, whatever the prompt. Prompt 1 raises P(F | 0) from 1/2 - d/2 to
1/2 + d/2 and lowers P(F | 1) from 1/2 + d/2 to 1/2 - d/2. So c = (d, -d, 0), the half-and-half
kernel is the same for every d, pi = (1/3, 1/3, 1/3), Delta_F(pi) = 0, and M c = c / 2
(lambda = +1/2: the contrast persists). "split+" lowers P(F | 1) by only 0.2 under prompt 1
(c = (0.5, -0.2, 0)), so Delta_F(pi) = 0.1: a power cell. Reversing worlds from R-010 (sticky
d = 0.5, lambda = +0.37; R-007's base d = 0.6, lambda = -0.1) are kept as comparators.

Approximation. All 23,328 one-day paths are enumerated exactly for the per-day mean and variance
of Y = sum_t c(x_t) + 2 U (and its covariance with X = N_0 - N_other for the realized-share
estimand). Over D days the statistic is treated as normal. Plain test: the randomization law
given the path is normal with variance (4/n) sum_s pi_s pbar_s (1 - pbar_s), and the 199-redraw
rule is applied through Pr(Binomial(199, S) <= 9), as in R-010. Jackknife t-test (reject if
T_F / SE_jack >= t_{0.95, D-1}): if the day sums were normal it would be exact, so its predicted
rejection rate is 1 - F_t(t_crit - mu / sd_true) with F_t the t law, which gives 0.05 at the
boundary. Empty cells, the ratio-estimator bias and non-normality of day sums are ignored; those
are what the simulation is for.
"""
import itertools
from math import erf, exp, lgamma, log, pi as PI, sqrt

import numpy as np

K, T, F = 3, 5, 2
DAYS = (40, 86)
REDRAWS, MAX_EXCEED = 199, 9
T_CRIT = {40: 1.6848751217112248, 86: 1.662978499701904}       # t_{0.95, D-1}; checked below

Phi = np.vectorize(lambda x: 0.5 * (1.0 + erf(x / sqrt(2.0))))


def t_cdf(x, nu, steps=20000):
    """CDF of Student's t by Simpson's rule on [0, |x|] (standard library check of T_CRIT)."""
    c = exp(lgamma((nu + 1) / 2) - lgamma(nu / 2)) / sqrt(nu * PI)
    f = lambda u: c * (1 + u * u / nu) ** (-(nu + 1) / 2)
    a, b = 0.0, abs(x)
    h = (b - a) / steps
    s = f(a) + f(b) + sum((4 if i % 2 else 2) * f(a + i * h) for i in range(1, steps))
    half = s * h / 3
    return 0.5 + half if x >= 0 else 0.5 - half


for D, q in T_CRIT.items():
    assert abs(t_cdf(q, D - 1) - 0.95) < 1e-9, (D, t_cdf(q, D - 1))


def split(d, d1=None):
    d1 = d if d1 is None else d1
    b = np.array([[.5 + d / 2, 0, .5 - d / 2], [0, .5 - d1 / 2, .5 + d1 / 2], [.5, .5, 0]])
    a = np.array([[.5 - d / 2, 0, .5 + d / 2], [0, .5 + d1 / 2, .5 - d1 / 2], [.5, .5, 0]])
    return b, a


def reversing(base, d):
    b = np.array(base, float)
    a = b.copy()
    a[0, 0] -= d; a[0, 2] += d; a[2, 2] -= d; a[2, 0] += d
    return b, a


STICKY = [[.9, .07, .03], [.05, .9, .05], [.03, .07, .9]]
R007 = [[.6, .3, .1], [.2, .6, .2], [.1, .3, .6]]
WORLDS = [('split', 0.0, split(0.0), 1), ('split', 0.5, split(0.5), 1), ('split', 0.7, split(0.7), 1),
          ('split+', 0.5, split(0.5, 0.2), None), ('sticky-rev', 0.0, reversing(STICKY, 0.0), 2),
          ('sticky-rev', 0.5, reversing(STICKY, 0.5), 2), ('R007-rev', 0.6, reversing(R007, 0.6), 2)]


def stationary(m):
    vals, vecs = np.linalg.eig(m.T)
    v = np.real(vecs[:, np.argmin(np.abs(vals - 1))])
    return v / v.sum()


PATHS = np.array(list(itertools.product(range(K), *([(0, 1)] * T), *([range(K)] * T))))
X1, LAB, NXT = PATHS[:, 0], PATHS[:, 1:1 + T], PATHS[:, 1 + T:]
FROM = np.column_stack([X1, NXT[:, :-1]])


def day_moments(b, a, other):
    """Exact per-day moments of X = N_0 - N_other and Y = sum c(x_t) + 2U (path enumeration)."""
    p = np.stack([b, a])
    m = (a + b) / 2
    pi = stationary(m)
    c = a[:, F] - b[:, F]
    prob = pi[X1] * np.prod(0.5 * p[LAB, FROM, NXT], axis=1)
    assert abs(prob.sum() - 1) < 1e-12
    occ = c[FROM].sum(axis=1)
    u = ((2 * LAB - 1) * ((NXT == F) - p[LAB, FROM, F])).sum(axis=1)
    y = occ + 2 * u
    x = (FROM == 0).sum(axis=1) - (FROM == other).sum(axis=1) if other is not None else np.zeros(len(y))
    mean = np.array([prob @ x, prob @ y])
    dx, dy = x - mean[0], y - mean[1]
    cov = np.array([[prob @ (dx * dx), prob @ (dx * dy)], [prob @ (dx * dy), prob @ (dy * dy)]])
    pbar = m[:, F]
    var_rand = 4 * T * np.sum(pi * pbar * (1 - pbar))
    # closed-form A and 4C (no enumeration), as a cross-check of the excess
    big_a = big_c = 0.0
    for t in range(T):
        for tp in range(t + 1, T):
            g = np.linalg.matrix_power(m, tp - t - 1) @ c
            big_a += 2 * (pi @ (c * (np.linalg.matrix_power(m, tp - t) @ c)) - (pi @ c) ** 2)
            for s in range(K):
                for lab in (0, 1):
                    row = p[lab, s]
                    big_c += pi[s] * 0.5 * (2 * lab - 1) * np.sum(row * ((np.arange(K) == F) - row[F]) * g)
    # Var_day(Y) - var_rand = A + 4C - T (pi.c)^2; the last term is 0 at the long-run boundary
    assert abs(cov[1, 1] - var_rand - (big_a + 4 * big_c - T * (pi @ c) ** 2)) < 1e-12
    var_c = pi @ (c * c) - (pi @ c) ** 2
    rho1 = (pi @ (c * (m @ c)) - (pi @ c) ** 2) / var_c if var_c > 0 else float('nan')
    return pi, c, pbar, mean, cov, var_rand, big_a, big_c, rho1


def binom_le(k, n, s):
    s = np.clip(s, 1e-300, 1 - 1e-16)
    terms = [np.exp(lgamma(n + 1) - lgamma(j + 1) - lgamma(n - j + 1) + j * np.log(s)
                    + (n - j) * np.log1p(-s)) for j in range(k + 1)]
    return np.sum(terms, axis=0)


def rates(pi, pbar, mean, cov, days, with_e2):
    n = T * days
    mu_x, mu_y = days * mean
    vx, vy, cxy = days * cov[0, 0], days * cov[1, 1], days * cov[0, 1]
    sd_rand = sqrt(4.0 / n * np.sum(pi * pbar * (1 - pbar)))
    sd_true = sqrt(vy) / n
    z = np.linspace(-9, 9, 36001)
    w = np.exp(-z * z / 2)
    w /= w.sum()
    t = (mu_y + z * sqrt(vy)) / n
    q = binom_le(MAX_EXCEED, REDRAWS, 1 - Phi(t / sd_rand))
    out = {'sd_ratio': sd_true / sd_rand, 'plain_E1': float(w @ q),
           'jack_E1': 1 - t_cdf(T_CRIT[days] - (mu_y / n) / sd_true, days - 1)}
    if with_e2:
        rho = cxy / sqrt(vx * vy)
        mu_x_given = mu_x + rho * sqrt(vx) * z
        p_elig_given = Phi((0.5 - mu_x_given) / (sqrt(vx) * sqrt(1 - rho * rho)))
        p_elig = float(w @ p_elig_given)
        out.update({'rho_XY': rho, 'p_elig': p_elig, 'plain_E2': float(w @ (q * p_elig_given)) / p_elig})
    return out


def main():
    print('R-011 pre-registration approximation (normal, linearized; not a result).')
    print(f"{'world':>10} {'d':>4} {'D':>3} | {'Delta(pi)':>9} {'rho1(c)':>7} {'A':>8} {'4C':>8} "
          f"{'var_rand':>8} | {'sd ratio':>8} {'plain E1':>8} {'jack E1':>8} | {'rho(X,Y)':>8} "
          f"{'Pr(elig)':>8} {'plain E2':>8}")
    for name, d, (b, a), other in WORLDS:
        pi, c, pbar, mean, cov, var_rand, big_a, big_c, rho1 = day_moments(b, a, other)
        for row in list(b) + list(a):
            assert abs(row.sum() - 1) < 1e-12 and row.min() >= 0
        for days in DAYS:
            r = rates(pi, pbar, mean, cov, days, with_e2=(other is not None and d > 0))
            tail = (f"{r['rho_XY']:+8.3f} {r['p_elig']:8.3f} {r['plain_E2']:8.4f}" if 'plain_E2' in r
                    else '     n/a      n/a      n/a')
            print(f"{name:>10} {d:4.1f} {days:3d} | {pi @ c:+9.4f} {rho1:+7.3f} {big_a:+8.4f} {4 * big_c:+8.4f} "
                  f"{var_rand:8.4f} | {r['sd_ratio']:8.4f} {r['plain_E1']:8.4f} {r['jack_E1']:8.4f} | {tail}")
    print('Delta(pi): long-run contrast. rho1(c): lag-1 autocorrelation of the contrast under pi (> 0: persists).')
    print('A, 4C: per-day occupancy and noise parts of Var_day(Y) - var_rand (closed form = path enumeration).')
    print('plain E1: R-008/R-010 test, unconditional rejection rate (power in split+). jack E1: day-cluster')
    print('jackknife t-test if the day sums were normal. plain E2: rate among persons with Delta_F(w_hat) <= 0.')
    b, a = split(0.5)
    m = (a + b) / 2
    c = a[:, F] - b[:, F]
    assert np.allclose(m @ c, c / 2) and np.allclose(stationary(m), 1 / 3)
    print('split: M c = c / 2 (lambda = +1/2) and pi = (1/3, 1/3, 1/3) for every d; 4C = 0 exactly (two-outcome')
    print('rows with pbar = 1/2), so Var_day(Y) - var_rand = A = (49/12) d^2 and var_rand = 10/3.')


if __name__ == '__main__':
    main()
