"""R-014: per-person uncertainty for selection-capacity endpoints (GPT-6.2's first-ranked follow-up).

Preregistered as R-014 in research-log/prediction-register.md, commit 0853914, before this script was
written; the registration SHA was posted on ER #40 at 2026-12-15 10:05:33 UTC. Synthetic worlds only;
no human data. NumPy plus the standard library; seeded and deterministic. Run from the repository root:

    python3 -I experiments/selection-capacity/r014-endpoint-uncertainty/r014_sim.py \
        --json experiments/selection-capacity/r014-endpoint-uncertainty/r014_sim.json

Data: R-013's 15 cells, replayed from R-013's registered streams (R-013's script is imported unchanged;
its sha256 is printed). Per person: an independent Dirichlet(N_a[s][.] + 1/2) posterior for each of the
six rows, B = 1,000 draws (standard_gamma, normalized), and for every draw the long-run time in F of all
8 policies, by the closed form pi_i proportional to the i-th diagonal cofactor of I - P. Equal-tailed 95%
intervals (numpy quantile, linear) for: theta* (the fixed first-best policy), theta_sel (R-013's chosen
policy, held fixed), U (max over policies), L (min), and the never-prompt value (reported only).
Oracle sensitivity: the prior's 1/2 only on moves possible in truth, the chosen policy re-chosen from
that posterior's mean; it differs from the main analysis only where a true row has a zero (split, O3),
so it is computed there only.

--smoke runs the code checks C1 and C2 and the pipeline on one 20-person non-registered cell per world,
and prints no rates.
"""
import argparse
import contextlib
import hashlib
import io
import json
import math
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PARENT = os.path.dirname(HERE)
R013 = os.path.join(PARENT, 'r013-plug-in-regret')
sys.path.insert(0, R013)
sys.dont_write_bytecode = True                              # leave no __pycache__ in the repository
with contextlib.redirect_stdout(io.StringIO()):
    import r013_sim as s13                                  # noqa: E402  R-013, unchanged
pe, r7 = s13.pe, s13.r7

K, F = s13.K, s13.F
POLICIES = s13.POLICIES
CELLS = s13.CELLS                                          # R-013's 15 cells, registered order
SEED_POST = 20261215
B = 1000
BLOCK = 250
LEVELS = (0.025, 0.975)
CAL = 0.925
TIE = s13.TIE
FIRST_BEST = {}                                             # mu*: first best policy in the registered order
for name, dlab, rows in s13.WORLDS:
    ex = [pe.occupancy(rows[0], rows[1], pol) for pol in POLICIES]
    FIRST_BEST[(name, dlab)] = next(j for j, e in enumerate(ex) if e == max(ex))
ESTIMANDS = ('theta_star', 'theta_sel', 'U', 'L', 'never')


def sha(path):
    with open(path, 'rb') as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def occ_F(P):
    """P (..., K, K) row-stochastic with a unique stationary law -> its mass on F, via diagonal cofactors."""
    c0 = (1 - P[..., 1, 1]) * (1 - P[..., 2, 2]) - P[..., 1, 2] * P[..., 2, 1]
    c1 = (1 - P[..., 0, 0]) * (1 - P[..., 2, 2]) - P[..., 0, 2] * P[..., 2, 0]
    c2 = (1 - P[..., 0, 0]) * (1 - P[..., 1, 1]) - P[..., 0, 1] * P[..., 1, 0]
    return c2 / (c0 + c1 + c2)


def policy_occ(R):
    """R (..., 2, K, K) rows by (prompt, from, to) -> (..., 8) long-run time in F of each policy."""
    out = np.empty(R.shape[:-3] + (len(POLICIES),))
    for j, pol in enumerate(POLICIES):
        kern = np.stack([R[..., pol[s], s, :] for s in range(K)], axis=-2)
        out[..., j] = occ_F(kern)
    return out


def choose(occ):
    return np.argmax(occ >= occ.max(axis=-1, keepdims=True) - TIE, axis=-1)


def support_of(rows):
    return np.stack([s13.floats(rows[0]) > 0, s13.floats(rows[1]) > 0]).astype(float)   # (2, K, K)


def post_mean(N, prior):
    a = N + prior
    return a / a.sum(axis=3, keepdims=True)


def wilson(k, n, z=1.959964):
    p = k / n
    c = (p + z * z / (2 * n)) / (1 + z * z / n)
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return [c - h, c + h]


# ---------- code checks
def check_c1():
    rng = np.random.default_rng([SEED_POST, 9])
    P = rng.dirichlet(np.ones(K), size=(20000, K))
    worst_rand = float(np.max(np.abs(occ_F(P) - s13.stationary_batch(P)[:, F])))
    worst_exact = 0.0
    for name, dlab, rows in s13.WORLDS:
        R = np.stack([s13.floats(rows[0]), s13.floats(rows[1])])
        ex = np.array([float(pe.occupancy(rows[0], rows[1], pol)) for pol in POLICIES])
        worst_exact = max(worst_exact, float(np.max(np.abs(policy_occ(R) - ex))))
    assert worst_rand <= 1e-12 and worst_exact <= 1e-12, (worst_rand, worst_exact)
    return worst_rand, worst_exact


def draws(rng, alpha, n_draws):
    """alpha (n, 2, K, K) -> normalized Dirichlet draws (n, n_draws, 2, K, K); zero alpha gives exact 0."""
    G = rng.standard_gamma(np.broadcast_to(alpha[:, None], (alpha.shape[0], n_draws) + alpha.shape[1:]))
    return G / G.sum(axis=-1, keepdims=True)


def check_c2(persons=200, days=20, n_draws=4000):
    name, dlab, rows = s13.WORLDS[4]                       # O3
    assert name == 'O3'
    rng = np.random.default_rng([SEED_POST, 2])
    p0, p1 = s13.floats(rows[0]), s13.floats(rows[1])
    s_from, a_obs, e_to, day = r7.simulate_person(rng, p0, p1, r7.stationary((p0 + p1) / 2), persons * days)
    N = s13.counts(s_from, a_obs, e_to, day // days, persons)
    S = support_of(rows)
    assert np.all(N[:, S == 0] == 0)
    worst_z, worst_sum = 0.0, 0.0
    for prior, seed in ((0.5 * np.ones_like(S), 3), (0.5 * S, 4)):
        alpha = N + prior
        R = draws(np.random.default_rng([SEED_POST, seed]), alpha, n_draws)
        worst_sum = max(worst_sum, float(np.max(np.abs(R.sum(axis=-1) - 1))))
        if np.any(prior == 0):
            assert np.all(R[:, :, S == 0] == 0), 'oracle draw off the support'
        a0 = alpha.sum(axis=3, keepdims=True)
        m = alpha / a0
        var = alpha * (a0 - alpha) / (a0 ** 2 * (a0 + 1))
        on = alpha > 0
        z = np.abs(R.mean(axis=1) - m)[on] / np.sqrt(var[on] / n_draws)
        worst_z = max(worst_z, float(z.max()))
    assert worst_z <= 5 and worst_sum <= 1e-12, (worst_z, worst_sum)
    return worst_z, worst_sum


# ---------- one cell
def interval_scores(lo, hi, truth, width):
    cov = (lo <= truth) & (truth <= hi)
    n = cov.size
    return {'coverage': float(cov.mean()), 'coverage_wilson95': wilson(int(cov.sum()), n),
            'miss_above': float(np.mean(lo > truth)), 'miss_below': float(np.mean(hi < truth)),
            'mean_length': float(np.mean(hi - lo)), 'mean_length_over_width': float(np.mean(hi - lo) / width)}


def posterior_intervals(rng, N, prior, chosen, mu_star, n_draws=B, block=BLOCK, check_support=None):
    """Return {estimand: (lo, hi)} arrays over persons, and the worst row-sum error."""
    persons = N.shape[0]
    lo = {e: np.empty(persons) for e in ESTIMANDS}
    hi = {e: np.empty(persons) for e in ESTIMANDS}
    worst_sum = 0.0
    for b0 in range(0, persons, block):
        sl = slice(b0, min(b0 + block, persons))
        R = draws(rng, N[sl] + prior, n_draws)
        worst_sum = max(worst_sum, float(np.max(np.abs(R.sum(axis=-1) - 1))))
        if check_support is not None:
            assert np.all(R[:, :, check_support == 0] == 0), 'oracle draw off the support'
        occ = policy_occ(R)                                 # (n, n_draws, 8)
        vals = {'theta_star': occ[..., mu_star],
                'theta_sel': np.take_along_axis(occ, chosen[sl][:, None, None], axis=2)[..., 0],
                'U': occ.max(axis=-1), 'L': occ.min(axis=-1), 'never': occ[..., 0]}
        for e, v in vals.items():
            q = np.quantile(v, LEVELS, axis=1)
            lo[e][sl], hi[e][sl] = q[0], q[1]
    return lo, hi, worst_sum


def replay(index, persons=s13.PERSONS):
    (name, dlab, rows), D = CELLS[index]
    rng = np.random.default_rng(np.random.SeedSequence(s13.SEED).spawn(len(CELLS))[index])
    p0, p1 = s13.floats(rows[0]), s13.floats(rows[1])
    s_from, a_obs, e_to, day = r7.simulate_person(rng, p0, p1, r7.stationary((p0 + p1) / 2), persons * D)
    return s13.counts(s_from, a_obs, e_to, day // D, persons)


def score_cell(N, rows, chosen, rng_main, rng_oracle, n_draws=B, block=BLOCK):
    true_occ = np.array([float(pe.occupancy(rows[0], rows[1], pol)) for pol in POLICIES])
    hi_t, lo_t = true_occ.max(), true_occ.min()
    width = hi_t - lo_t
    S = support_of(rows)
    assert np.all(N[:, S == 0] == 0), 'a structurally impossible transition occurred'
    out = {'interval': [float(lo_t), float(hi_t)], 'width': float(width)}

    def truths(ch):
        return {'theta_star': np.full(N.shape[0], true_occ[mu_star]), 'theta_sel': true_occ[ch],
                'U': np.full(N.shape[0], hi_t), 'L': np.full(N.shape[0], lo_t),
                'never': np.full(N.shape[0], true_occ[0])}
    mu_star = int(np.argmax(true_occ >= true_occ.max() - 1e-15))
    lo, hi, ws = posterior_intervals(rng_main, N, 0.5 * np.ones_like(S), chosen, mu_star, n_draws, block)
    t = truths(chosen)
    out['registered'] = {e: interval_scores(lo[e], hi[e], t[e], width) for e in ESTIMANDS}
    jc = (lo['U'] <= hi_t) & (hi_t <= hi['U']) & (lo['L'] <= lo_t) & (lo_t <= hi['L'])
    out['registered']['joint_U_L_coverage'] = float(jc.mean())
    out['row_sum_err'] = ws
    if np.any(S == 0):
        occ_or = policy_occ(post_mean(N, 0.5 * S))
        ch_or = choose(occ_or)
        lo, hi, ws2 = posterior_intervals(rng_oracle, N, 0.5 * S, ch_or, mu_star, n_draws, block, check_support=S)
        t = truths(ch_or)
        out['oracle'] = {e: interval_scores(lo[e], hi[e], t[e], width) for e in ESTIMANDS}
        jc = (lo['U'] <= hi_t) & (hi_t <= hi['U']) & (lo['L'] <= lo_t) & (lo_t <= hi['L'])
        out['oracle']['joint_U_L_coverage'] = float(jc.mean())
        out['oracle']['plug_in_mean_rho'] = float(np.mean((hi_t - true_occ[ch_or]) / width))
        out['row_sum_err'] = max(ws, ws2)
    return out, mu_star


def evaluate(cells):
    def c(world, d, D, col='registered'):
        return next(x for x in cells if x['world'] == world and x['d'] == d and x['days'] == D)[col]

    def cov(world, d, D, e, col='registered'):
        return c(world, d, D, col)[e]['coverage']
    noz = [('sticky-rev', '1/2'), ('R007-rev', '3/10'), ('R007-rev', '1/10')]
    p1_worlds = [('split', '7/10')] + noz
    o3_20 = c('O3', '-', 20)['theta_star']
    l_under = [(x['world'], x['d'], x['days']) for x in cells if x['registered']['L']['coverage'] < CAL]
    preds = {
        'P1': all(cov(w, d, D, 'theta_star') >= CAL for w, d in p1_worlds for D in s13.DAYS),
        'P2a': cov('O3', '-', 20, 'theta_star') < CAL,
        'P2b': o3_20['miss_below'] > o3_20['miss_above'],
        'P2c': cov('O3', '-', 86, 'theta_star') < CAL,
        'P3': all(cov('O3', '-', D, 'theta_star', 'oracle') >= CAL for D in s13.DAYS),
        'P4a': cov('R007-rev', '1/10', 20, 'U') < CAL,
        'P4b': c('R007-rev', '1/10', 20)['U']['miss_above'] > c('R007-rev', '1/10', 20)['U']['miss_below'],
        'P5': all(cov(w, d, 20, 'theta_sel') <= cov(w, d, 20, 'theta_star') for w, d in noz),
        'P6a': c('R007-rev', '1/10', 20)['U']['mean_length'] > 2 / 21,
        'P6b': c('R007-rev', '1/10', 86)['U']['mean_length'] > 2 / 21,
        'P7': (None if not l_under else
               all(c(w, d, D)['L']['miss_below'] > c(w, d, D)['L']['miss_above'] for w, d, D in l_under)),
    }
    worlds = [(w[0], w[1]) for w in s13.WORLDS]

    def ok(w, d, D):
        return cov(w, d, D, 'U') >= CAL and cov(w, d, D, 'theta_sel') >= CAL
    fail = {D: [f'{w} {d}' for w, d in worlds if not ok(w, d, D)] for D in s13.DAYS}
    if not fail[20]:
        row = 1
    elif not fail[86]:
        row = 2
    else:
        failing = [(w, d) for w, d in worlds if not ok(w, d, 86)]
        row = 3 if any(cov(w, d, 86, 'theta_star') >= CAL for w, d in failing) else 4
    return {'predictions': preds, 'row': row, 'worlds_failing_U_or_theta_sel': {str(D): v for D, v in fail.items()},
            'L_undercover_cells': [f'{w} {d} D={D}' for w, d, D in l_under]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--json')
    ap.add_argument('--smoke', action='store_true')
    args = ap.parse_args()
    t0 = time.time()
    print('R-014: per-person uncertainty for selection-capacity endpoints. Synthetic worlds only; no human data.')
    print(f'python {sys.version.split()[0]}, numpy {np.__version__}')
    hashes = {'r013_sim.py': sha(os.path.join(R013, 'r013_sim.py')),
              'r013_sim.json': sha(os.path.join(R013, 'r013_sim.json')),
              'r011_sim.py': sha(os.path.join(PARENT, 'r011-long-run', 'r011_sim.py')),
              'estimation_sim.py': sha(os.path.join(PARENT, 'estimation_sim.py'))}
    for k, v in hashes.items():
        print(f'  sha256 {k}: {v}')
    c1r, c1e = check_c1()
    c2z, c2s = check_c2()
    print(f'C1 closed-form time in F vs stationary_batch on 20,000 random kernels: max |diff| = {c1r:.2e}; '
          f'vs exact fractions, 5 worlds x 8 policies: {c1e:.2e}')
    print(f'C2 posterior draws, O3 D=20, 200 persons x 4,000 draws, both priors: max |z| of draw means = {c2z:.2f} '
          f'(bound 5); max row-sum error {c2s:.1e}; oracle draws exactly 0 off the support')
    if args.smoke:
        for wi, (name, dlab, rows) in enumerate(s13.WORLDS):
            rng = np.random.default_rng([1, wi])
            p0, p1 = s13.floats(rows[0]), s13.floats(rows[1])
            s_from, a_obs, e_to, day = r7.simulate_person(rng, p0, p1, r7.stationary((p0 + p1) / 2), 20 * 20)
            N = s13.counts(s_from, a_obs, e_to, day // 20, 20)
            _, chosen, _, _ = s13.plug_in(N)
            out, _ = score_cell(N, rows, chosen, np.random.default_rng([1, 10 + wi]),
                                np.random.default_rng([1, 20 + wi]), n_draws=50, block=7)
            assert set(out['registered']) == set(ESTIMANDS) | {'joint_U_L_coverage'}
        print('smoke: one 20-person non-registered cell per world ran; no rates printed')
        return
    with open(os.path.join(R013, 'r013_sim.json')) as fh:
        j13 = json.load(fh)['cells']
    seq_main = np.random.SeedSequence(SEED_POST).spawn(len(CELLS))
    seq_or = np.random.SeedSequence([SEED_POST, 1]).spawn(len(CELLS))
    cells, c0_worst, c3_worst = [], 0.0, 0.0
    for i, ((name, dlab, rows), D) in enumerate(CELLS):
        N = replay(i)
        occ_hat, chosen, greedy, _ = s13.plug_in(N)
        ref = j13[i]
        assert (ref['world'], ref['d'], ref['days']) == (name, dlab, D)
        pc = {''.join(map(str, p)): int(np.sum(chosen == j)) for j, p in enumerate(POLICIES)}
        gc = {''.join(map(str, p)): int(np.sum(greedy == j)) for j, p in enumerate(POLICIES)}
        true_occ = np.array([float(pe.occupancy(rows[0], rows[1], pol)) for pol in POLICIES])
        rho = float(np.mean((true_occ.max() - true_occ[chosen]) / (true_occ.max() - true_occ.min())))
        assert pc == ref['plug_in_policy_counts'] and gc == ref['greedy_policy_counts'], (name, dlab, D)
        c0_worst = max(c0_worst, abs(rho - ref['rules']['plug_in']['mean_rho']))
        assert c0_worst <= 1e-12, c0_worst
        c3_worst = max(c3_worst, float(np.max(np.abs(policy_occ(post_mean(N, 0.5)) - occ_hat))))
        assert c3_worst <= 1e-12, c3_worst
        out, mu_star = score_cell(N, rows, chosen, np.random.default_rng(seq_main[i]),
                                  np.random.default_rng(seq_or[i]))
        assert mu_star == FIRST_BEST[(name, dlab)]
        cells.append({'world': name, 'd': dlab, 'days': D, 'persons': int(N.shape[0]),
                      'mu_star': ''.join(map(str, POLICIES[mu_star])), **out})
    print(f'C0 R-013 data reproduced in all 15 cells: policy counts equal; max |mean rho diff| = {c0_worst:.1e}')
    print(f'C3 closed form at the posterior-mean rows vs R-013 plug-in occupancies: max |diff| = {c3_worst:.1e}')
    print(f'\nResults ({s13.PERSONS} persons per cell, B = {B} draws; equal-tailed 95% posterior intervals).')
    print('Coverage, registered prior (miss above / below in brackets); length is the mean interval length / width.')
    print(f"{'world':>15} {'D':>3} | {'theta*':>19} {'theta_sel':>19} {'U':>19} {'L':>19} {'never':>6} {'U&L':>6} "
          f"| {'len U/w':>7} {'len sel/w':>9}")
    for c in cells:
        r = c['registered']

        def f(e):
            return f"{r[e]['coverage']:.3f} ({r[e]['miss_above']:.3f}/{r[e]['miss_below']:.3f})"
        print(f"{c['world'] + ' ' + c['d']:>15} {c['days']:>3} | {f('theta_star'):>19} {f('theta_sel'):>19} "
              f"{f('U'):>19} {f('L'):>19} {r['never']['coverage']:6.3f} {r['joint_U_L_coverage']:6.3f} | "
              f"{r['U']['mean_length_over_width']:7.3f} {r['theta_sel']['mean_length_over_width']:9.3f}")
    print('\nOracle sensitivity (prior only on the true support; split and O3):')
    for c in cells:
        if 'oracle' in c:
            o = c['oracle']
            print(f"{c['world'] + ' ' + c['d']:>15} {c['days']:>3} | theta* {o['theta_star']['coverage']:.3f} "
                  f"({o['theta_star']['miss_above']:.3f}/{o['theta_star']['miss_below']:.3f})  "
                  f"theta_sel {o['theta_sel']['coverage']:.3f}  U {o['U']['coverage']:.3f}  L {o['L']['coverage']:.3f}  "
                  f"U&L {o['joint_U_L_coverage']:.3f} | oracle plug-in mean rho {o['plug_in_mean_rho']:.4f}")
    ev = evaluate(cells)
    print('\nPredictions: ' + ', '.join(f"{k} {'n/a' if v is None else 'held' if v else 'failed'}"
                                      for k, v in ev['predictions'].items()))
    print(f"Decision: row {ev['row']}. Worlds where U or theta_sel undercovers (< {CAL}): "
          + '; '.join(f"D={D}: {', '.join(v) if v else 'none'}" for D, v in ev['worlds_failing_U_or_theta_sel'].items()))
    print(f"Cells where L undercovers: {', '.join(ev['L_undercover_cells']) or 'none'}")
    print(f'Elapsed {time.time() - t0:.1f} s')
    if args.json:
        doc = {'entry': 'R-014', 'seed_posterior': SEED_POST, 'draws': B, 'python': sys.version.split()[0],
               'numpy': np.__version__, 'sha256': hashes,
               'checks': {'C0_max_rho_diff': c0_worst, 'C1_random': c1r, 'C1_exact': c1e, 'C2_max_z': c2z,
                          'C2_row_sum': c2s, 'C3': c3_worst}, 'cells': cells, 'evaluation': ev}
        with open(args.json, 'w') as fh:
            json.dump(doc, fh, indent=1)
            fh.write('\n')


if __name__ == '__main__':
    main()
