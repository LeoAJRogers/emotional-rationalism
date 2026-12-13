"""R-012 pre-registration approximation (not a result). Claude daily run, 2026-12-13.

Committed with the R-012 register entry, before the simulation script exists. NumPy plus the
standard library. The world calculations are deterministic; the generic tool check at the end uses
its own seed and touches none of the registered worlds. Run from the repository root:

    python3 -I experiments/selection-capacity/r012-small-budget/prereg_approx.py

Question. GPT-6.2's 12-12 review of R-011 called the delete-one-day jackknife "a reasonable primary
comparison for these independently reset days and the tested budgets" (D = 40, 86) and suggested a
null-centred, studentized bootstrap over whole days "as a sensitivity check for skew or smaller
samples". R-011 listed small D as a next step. R-012 asks how both day-based tests behave at
D = 10 and D = 20 in R-011's worlds.

[MATH, linearized] If T_F were the mean of day sums, T = sum_j Y_j / n with n = 5D, then
T_(-j) - mean = -(Y_j - Ybar) / (5 (D - 1)), so SE_J = s_Y / (5 sqrt(D)) and T / SE_J is exactly the
one-sample t-statistic sqrt(D) Ybar / s_Y of the day sums. Its t_{D-1} reference is exact for normal
day sums. To first order its error is then set by the skewness g of one day's sum (Edgeworth
expansion of the studentized mean, Hall 1992):
    P(t >= t_crit) ~ alpha - g (2 z^2 + 1) phi(z) / (6 sqrt(D)),   z = z_{0.95},
so a negative skew makes the upper-tail test run hot. The studentized bootstrap removes this
D^(-1/2) term (second-order accuracy), leaving O(1/D); no number is computed for it here.

This script (1) computes g and the excess kurtosis of the linearized day sum Y = sum c(x_t) + 2U
exactly, from all one-day paths (R-011's enumeration); (2) evaluates the formula at D = 10, 20 and,
as a retrodiction, at R-011's D = 40, 86 against R-011's recorded jackknife rates; (3) gives R-011's
normal approximation for the plain test and for power at D = 10, 20; and (4) checks the formula on a
generic skewed law by direct simulation of the one-sample t-test. The ratio statistic's
nonlinearity, empty state-prompt cells and O(1/D) terms are ignored; those are what the simulation
is for.
"""
import contextlib
import io
import json
import os
import sys
from math import exp, pi as PI, sqrt

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
R011 = os.path.join(os.path.dirname(HERE), 'r011-long-run')
sys.path.insert(0, R011)
sys.dont_write_bytecode = True
with contextlib.redirect_stdout(io.StringIO()):
    import prereg_approx as pa                       # R-011's registered approximation, unchanged

F = 2
Z = 1.6448536269514722
FAC = (2 * Z * Z + 1) * exp(-Z * Z / 2) / sqrt(2 * PI)                # 0.6612
T_CRIT_SMALL = {10: 1.8331129326536335, 20: 1.729132811521367}       # t_{0.95, D-1}
for D, q in T_CRIT_SMALL.items():
    assert abs(pa.t_cdf(q, D - 1) - 0.95) < 1e-9, (D, pa.t_cdf(q, D - 1))
pa.T_CRIT.update(T_CRIT_SMALL)


def edgeworth(g, days):
    return 0.05 - g * FAC / (6 * sqrt(days))


def day_sum_shape(b, a):
    p = np.stack([b, a])
    m = (a + b) / 2
    pi = pa.stationary(m)
    c = a[:, F] - b[:, F]
    prob = pi[pa.X1] * np.prod(0.5 * p[pa.LAB, pa.FROM, pa.NXT], axis=1)
    y = c[pa.FROM].sum(axis=1) + 2 * ((2 * pa.LAB - 1) * ((pa.NXT == F) - p[pa.LAB, pa.FROM, F])).sum(axis=1)
    mu = prob @ y
    v = prob @ (y - mu) ** 2
    return mu, v, (prob @ (y - mu) ** 3) / v ** 1.5, (prob @ (y - mu) ** 4) / v ** 2 - 3


def main():
    print('R-012 pre-registration approximation (linearized; not a result).')
    print(f'Edgeworth factor (2 z^2 + 1) phi(z) = {FAC:.4f}; shift = -{FAC / 6:.4f} g / sqrt(D).')
    rec = json.load(open(os.path.join(R011, 'r011_sim.json')))
    obs = {(r['world'], r['d'], r['days']): r['jack_E1']['rate'] for r in rec['cells']}
    dlab = {('split', 0.0): '0', ('split', 0.5): '1/2', ('split', 0.7): '7/10', ('split+', 0.5): '1/2,1/5',
            ('sticky-rev', 0.0): '0', ('sticky-rev', 0.5): '1/2', ('R007-rev', 0.6): '3/5'}
    print(f"{'world':>10} {'d':>4} | {'mean Y':>7} {'var Y':>7} {'skew g':>7} {'ex.kurt':>7} | "
          f"{'jack D=10':>9} {'jack D=20':>9} | {'plain D=10':>10} {'plain D=20':>10} | "
          f"{'retro D=40':>10} {'R-011':>7} {'retro D=86':>10} {'R-011':>7}")
    for name, d, (b, a), other in pa.WORLDS:
        mu, v, g, k = day_sum_shape(b, a)
        pi, c, pbar, mean, cov, *_ = pa.day_moments(b, a, other)
        r10, r20 = (pa.rates(pi, pbar, mean, cov, D, with_e2=False) for D in (10, 20))
        if name == 'split+':
            j10, j20 = f"{r10['jack_E1']:9.3f}", f"{r20['jack_E1']:9.3f}"     # power, normal t (R-011's form)
        else:
            j10, j20 = f'{edgeworth(g, 10):9.4f}', f'{edgeworth(g, 20):9.4f}'
        lab = dlab[(name, round(d, 1))]
        retro = (f"{edgeworth(g, 40):10.4f} {obs[(name, lab, 40)]:7.4f} {edgeworth(g, 86):10.4f} "
                 f"{obs[(name, lab, 86)]:7.4f}" if name != 'split+' else '       n/a     n/a        n/a     n/a')
        print(f"{name:>10} {d:4.1f} | {mu:+7.4f} {v:7.4f} {g:+7.4f} {k:+7.3f} | {j10} {j20} | "
              f"{r10['plain_E1']:10.4f} {r20['plain_E1']:10.4f} | {retro}")
    print('jack: the formula above (split+: power, normal day sums, as in R-011). plain: R-011\'s normal')
    print('approximation with the 199-redraw rule. retro: the formula at R-011\'s budgets, against R-011\'s')
    print('recorded jackknife rates (already public).')
    # split worlds are symmetric: swap home states 0 <-> 1 and the prompt labels; then Y -> -Y
    for name, d, (b, a), other in pa.WORLDS[:3]:
        perm = [1, 0, 2]
        b2, a2 = a[np.ix_(perm, perm)], b[np.ix_(perm, perm)]
        assert np.allclose(b2, b) and np.allclose(a2, a), name
    print('split worlds: invariant under (swap states 0 and 1, swap prompts), which maps Y to -Y, so g = 0.')
    # tool check on a generic law (not a registered world): negated centred Gamma(k), skew -2/sqrt(k)
    rng = np.random.default_rng(20261213)
    tc = T_CRIT_SMALL
    print('Tool check, generic law (one-sample t-test, 200,000 replicates each):')
    for k in (25.0, 6.25):
        g = -2 / sqrt(k)
        for n in (10, 20):
            x = -(rng.gamma(k, 1.0, size=(200000, n)) - k)
            t = x.mean(axis=1) / (x.std(axis=1, ddof=1) / sqrt(n))
            print(f'  skew {g:+.2f}, n = {n}: simulated {np.mean(t >= tc[n]):.4f}, formula {edgeworth(g, n):.4f}')


if __name__ == '__main__':
    main()
