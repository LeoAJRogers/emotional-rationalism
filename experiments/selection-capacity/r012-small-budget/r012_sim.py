"""R-012: the day-cluster jackknife t-test and a studentized day bootstrap at small budgets.

Preregistered as R-012 in research-log/prediction-register.md, commit 7640021, before this script
was written; the registration SHA was posted on ER #40 at 2026-12-13 10:10:17 UTC. Synthetic worlds
only; no human data. NumPy plus the standard library; seeded and deterministic. Run from the
repository root:

    python3 -I experiments/selection-capacity/r012-small-budget/r012_sim.py \
        --json experiments/selection-capacity/r012-small-budget/r012_sim.json

R-011's script (r011_sim.py) is imported unchanged, and through it R-007's simulator and R-008's
statistic; their sha256 values are printed. Worlds, sampling, the plain test and the jackknife are
R-011's. New here: D = 10 and 20, and the bootstrap.

Bootstrap (per person, B = 199): draw D days with replacement; T*_b = T_F of the drawn days' summed
counts (R-008's rule: a state where either prompt is absent contributes 0); SE*_b = delete-one-day
jackknife SE over the D drawn days (a day drawn twice is deleted once per copy);
t*_b = (T*_b - T_F) / SE*_b, or +inf if SE*_b <= 1e-12; p = (1 + #{t*_b >= T_F/SE_J - 1e-9}) / 200;
reject iff SE_J > 1e-12 and p <= 0.05. Within a person the cell's stream gives the path, then the
plain test's redraws, then the bootstrap's draws. Cells run in two processes; each has its own
stream from SeedSequence(20261213).spawn(14), so the results do not depend on the split.

EXPLORATORY, NOT REGISTERED: 'boot_drop_E1' uses the same draws but drops resamples with SE* <= 1e-12
instead of counting them as t* = +inf: p = (1 + #{valid t*_b >= t_obs - 1e-9}) / (1 + #valid). It was
added after the disclosed smoke run (seed 1, 40 persons per cell) showed many such resamples in
sticky reversing at D = 10. It does not enter any prediction or the decision.
"""
import argparse
import contextlib
import hashlib
import io
import json
import math
import multiprocessing as mp
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PARENT = os.path.dirname(HERE)
R011 = os.path.join(PARENT, 'r011-long-run')
sys.path.insert(0, PARENT)
sys.path.insert(0, R011)
sys.dont_write_bytecode = True                             # leave no __pycache__ in the repository
import r011_sim as r11                                     # noqa: E402  R-011, unchanged
import importlib.util                                      # noqa: E402

# R-012's prereg_approx.py shares its module name with R-011's (already imported by r011_sim), so it
# is loaded under its own name; inside it, "import prereg_approx" then resolves to R-011's, as intended.
_spec = importlib.util.spec_from_file_location('prereg_approx_r012', os.path.join(HERE, 'prereg_approx.py'))
pa12 = importlib.util.module_from_spec(_spec)
with contextlib.redirect_stdout(io.StringIO()):
    _spec.loader.exec_module(pa12)                         # R-012's registered approximation
assert pa12.pa is r11.pa
r7, r8 = r11.r7, r11.r8

K, F = 3, 2
SEED = 20261213
PERSONS, REDRAWS, BOOT, ALPHA, TIE_TOL = 20000, 199, 199, 0.05, r7.TIE_TOL
DAYS = (10, 20)
T_CRIT = {10: 1.8331129326536335, 20: 1.729132811521367}
Z_BAR = ALPHA + 3 * math.sqrt(ALPHA * (1 - ALPHA) / PERSONS)             # 0.0546
CELLS = [(w, D) for w in r11.WORLDS for D in DAYS]                        # 14 cells, R-011's order


def sha(path):
    with open(path, 'rb') as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def boot_draws(per_day, idx):
    """per_day (D, 2, K, 2); idx (B, D) day indices -> T*_b (B,), SE*_b (B,)."""
    boot, days = idx.shape
    sel = per_day[idx]                                       # (B, D, 2, K, 2)
    tot = sel.sum(axis=1)                                    # (B, 2, K, 2)
    t_star = r11.tf_counts(tot)
    loo = r11.tf_counts((tot[:, None] - sel).reshape(-1, 2, K, 2)).reshape(boot, days)
    se_star = np.sqrt((days - 1) / days * ((loo - loo.mean(axis=1, keepdims=True)) ** 2).sum(axis=1))
    return t_star, se_star


def boot_test(t_full, se_full, t_star, se_star):
    """Registered rule (SE* = 0 -> t* = +inf), and the exploratory drop-degenerate variant."""
    ok = se_star > 1e-12
    piv = np.where(ok, (t_star - t_full) / np.where(ok, se_star, 1.0), np.inf)
    if not se_full > 1e-12:
        return False, False, int((~ok).sum())
    t_obs = t_full / se_full
    p = (1 + np.sum(piv >= t_obs - TIE_TOL)) / (len(t_star) + 1)
    n_ok = int(ok.sum())
    p_drop = (1 + np.sum(piv[ok] >= t_obs - TIE_TOL)) / (n_ok + 1)
    return bool(p <= ALPHA), bool(n_ok > 0 and p_drop <= ALPHA), int((~ok).sum())


def check_b(persons=30):
    """B1: vectorized bootstrap = direct loop with R-011's jackknife; B2: identity resample."""
    rng = np.random.default_rng(SEED + 3)                   # separate from the registered streams
    worst1 = worst2 = 0.0
    for i in range(persons):
        name, dlab, (b, a), other, delta = r11.WORLDS[i % len(r11.WORLDS)]
        days = DAYS[i % 2]
        p0, p1 = r11.floats(b), r11.floats(a)
        s_from, a_obs, e_to, day = r7.simulate_person(rng, p0, p1, r7.stationary((p0 + p1) / 2), days)
        per_day = r11.day_counts(s_from, a_obs, e_to, day, days)
        idx = rng.integers(0, days, size=(BOOT, days))
        t_star, se_star = boot_draws(per_day, idx)
        for bb in range(BOOT):
            tb, _, seb = r11.jackknife(per_day[idx[bb]])
            worst1 = max(worst1, abs(tb - t_star[bb]), abs(seb - se_star[bb]))
        t_full, _, se_full = r11.jackknife(per_day)
        t_id, se_id = boot_draws(per_day, np.arange(days)[None, :])
        worst2 = max(worst2, abs(t_id[0] - t_full), abs(se_id[0] - se_full))
    assert worst1 < 1e-12 and worst2 < 1e-12, (worst1, worst2)
    return {'B1_persons': persons, 'B1_resamples_each': BOOT, 'B1_largest_difference': worst1,
            'B2_persons': persons, 'B2_largest_difference': worst2}


def run_cell(args):
    cell_index, persons, redraws, boot, seed = args
    (name, dlab, (b, a), other, delta), days = CELLS[cell_index]
    rng = np.random.default_rng(np.random.SeedSequence(seed).spawn(len(CELLS))[cell_index])
    p0, p1 = r11.floats(b), r11.floats(a)
    pi_start = r7.stationary((p0 + p1) / 2)
    tf, rej_p, rej_j, rej_b, rej_bd, se_j, empty = (np.zeros(persons) for _ in range(7))
    se_star_zero = 0
    for i in range(persons):
        s_from, a_obs, e_to, day = r7.simulate_person(rng, p0, p1, pi_start, days)
        n = s_from.size
        onehot = np.zeros((n, K * K))
        onehot[np.arange(n), s_from * K + e_to] = 1.0
        w = np.bincount(s_from, minlength=K) / n
        labels = np.vstack([a_obs[None, :],
                            (rng.random((redraws, n)) < 0.5).astype(np.int64)]).astype(float)
        t = r8.target_contrast(labels, onehot, w)
        tf[i] = t[0]
        rej_p[i] = (1 + np.sum(t[1:] >= t[0] - TIE_TOL)) / (redraws + 1) <= ALPHA
        per_day = r11.day_counts(s_from, a_obs, e_to, day, days)
        t_full, _, se = r11.jackknife(per_day)
        assert abs(t_full - t[0]) < 1e-12
        se_j[i] = se
        rej_j[i] = se > 1e-12 and t_full >= T_CRIT[days] * se
        empty[i] = bool((per_day.sum(axis=(0, 3)) == 0).any())
        t_star, se_star = boot_draws(per_day, rng.integers(0, days, size=(boot, days)))
        rej_b[i], rej_bd[i], z = boot_test(t_full, se, t_star, se_star)
        se_star_zero += z
    rej_p, rej_j, rej_b, rej_bd = rej_p.astype(bool), rej_j.astype(bool), rej_b.astype(bool), rej_bd.astype(bool)

    def rate(rej):
        k = int(rej.sum())
        return {'rejections': k, 'persons': persons, 'rate': k / persons, 'wilson95': r11.wilson(k, persons)}
    return {
        'world': name, 'd': dlab, 'days': days, 'transitions_per_person': days * (r7.BEEPS_PER_DAY - 1),
        'persons': persons, 'redraws': redraws, 'bootstrap_resamples': boot, 'Delta_F_pi': str(delta),
        'start_law': [round(float(v), 6) for v in pi_start],
        'plain_E1': rate(rej_p), 'jack_E1': rate(rej_j), 'boot_E1': rate(rej_b),
        'boot_drop_E1_exploratory': rate(rej_bd),
        'sd_T_F': float(tf.std(ddof=1)), 'mean_T_F': float(tf.mean()), 'mean_SE_jack': float(se_j.mean()),
        'persons_with_empty_state_prompt_cell': int(empty.sum()),
        'persons_with_SE_jack_zero': int(np.sum(se_j <= 1e-12)), 'resamples_with_SE_star_zero': int(se_star_zero),
    }


def approximations():
    """The registered formula values: Edgeworth for the jackknife; split+ power; plain (R-011's form)."""
    out = {}
    for (name, d, (b, a), other), w in zip(pa12.pa.WORLDS, r11.WORLDS):
        _, _, g, _ = pa12.day_sum_shape(b, a)
        pi, c, pbar, mean, cov, *_ = pa12.pa.day_moments(b, a, other)
        for days in DAYS:
            r = pa12.pa.rates(pi, pbar, mean, cov, days, with_e2=False)
            jack = r['jack_E1'] if name == 'split+' else pa12.edgeworth(g, days)
            out[(w[0], w[1], days)] = {'skew_day_sum': float(g), 'jack_E1': float(jack), 'plain_E1': float(r['plain_E1'])}
    return out


def evaluate(cells):
    c = {(r['world'], r['d'], r['days']): r for r in cells}
    zero = [r for r in cells if r['Delta_F_pi'] == '0']                    # 12 cells
    nulls = [r for r in cells if r['d'] == '0']                            # 4 cells

    def material(x):
        return x['wilson95'][0] > 0.05 and x['rate'] > 0.06

    def band(x):
        return 0.040 <= x['rate'] <= 0.060
    out = {}
    out['Z_plain_null_rate_le_%.4f_all' % Z_BAR] = all(r['plain_E1']['rate'] <= Z_BAR for r in nulls)
    r7c = [c[('R007-rev', '3/5', D)]['jack_E1']['rate'] for D in DAYS]
    out['P1_R007_jack_above_0.05_both_and_D10_gt_D20'] = r7c[0] > 0.05 and r7c[1] > 0.05 and r7c[0] > r7c[1]
    skewed = [c[(w, d, D)] for w, d in (('sticky-rev', '1/2'), ('R007-rev', '3/5')) for D in DAYS]
    out['P2_jack_within_0.01_of_formula_skewed_4_of_4'] = all(
        abs(r['jack_E1']['rate'] - r['approx']['jack_E1']) <= 0.01 for r in skewed)
    sym = [c[(w, d, D)] for w, d in (('split', '0'), ('split', '1/2'), ('split', '7/10'), ('sticky-rev', '0'))
           for D in DAYS]
    out['P3_jack_in_band_symmetric_8_of_8'] = all(band(r['jack_E1']) for r in sym)
    out['P4_boot_in_band_all_12'] = all(band(r['boot_E1']) for r in zero)
    sk10 = [c[(w, d, 10)] for w, d in (('sticky-rev', '1/2'), ('R007-rev', '3/5'))]
    out['P5_boot_closer_to_0.05_than_jack_skewed_D10'] = all(
        abs(r['boot_E1']['rate'] - 0.05) < abs(r['jack_E1']['rate'] - 0.05) for r in sk10)
    sp = [c[('split', d, D)] for d in ('1/2', '7/10') for D in DAYS]
    out['P6_plain_within_0.01_of_lin_split_4_of_4'] = all(
        abs(r['plain_E1']['rate'] - r['approx']['plain_E1']) <= 0.01 for r in sp)
    pw = [c[('split+', '1/2,1/5', D)] for D in DAYS]
    out['P7a_jack_power_within_0.05_of_lin'] = all(abs(r['jack_E1']['rate'] - r['approx']['jack_E1']) <= 0.05 for r in pw)
    out['P7b_boot_power_ge_jack_minus_0.05'] = all(r['boot_E1']['rate'] >= r['jack_E1']['rate'] - 0.05 for r in pw)
    for D in DAYS:
        six = [r for r in zero if r['days'] == D]
        assert len(six) == 6
        j_hot = [f"{r['world']} d={r['d']}" for r in six if material(r['jack_E1'])]
        j_off = [f"{r['world']} d={r['d']}" for r in six if not band(r['jack_E1'])]
        b_off = [f"{r['world']} d={r['d']}" for r in six if not band(r['boot_E1'])]
        b_hot = [f"{r['world']} d={r['d']}" for r in six if material(r['boot_E1'])]
        if not j_off:
            row = ('row 1: the jackknife keeps the long-run directional error near 5% at this budget; the '
                   'bootstrap is a sensitivity check')
        elif j_hot and not b_off:
            row = ('row 2: the jackknife runs hot at this budget; long-run directional claims for one person '
                   'use the bootstrap')
        elif j_hot:
            row = ('row 3: neither test is shown calibrated at this budget; long-run directional claims for '
                   'one person need more days or another method')
        else:
            row = ('row 4: the jackknife is off the band without being hot'
                   + ('; the bootstrap is in the band in all six and is preferred at this budget' if not b_off
                      else '; the bootstrap is also off the band somewhere'))
        out[f'D={D}'] = {'jack_range': [round(min(r['jack_E1']['rate'] for r in six), 4),
                                        round(max(r['jack_E1']['rate'] for r in six), 4)],
                         'boot_range': [round(min(r['boot_E1']['rate'] for r in six), 4),
                                        round(max(r['boot_E1']['rate'] for r in six), 4)],
                         'jack_materially_inflated': j_hot, 'jack_outside_band': j_off,
                         'boot_materially_inflated': b_hot, 'boot_outside_band': b_off, 'row': row}
    for key in list(out):
        if isinstance(out[key], (bool, np.bool_)):
            out[key] = bool(out[key])
    if not out['Z_plain_null_rate_le_%.4f_all' % Z_BAR]:
        out['decision'] = 'void: Z failed; the run stays void (registered clause)'
    else:
        out['decision'] = {f'D={D}': out[f'D={D}']['row'] for D in DAYS}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--persons', type=int, default=PERSONS)
    ap.add_argument('--redraws', type=int, default=REDRAWS)
    ap.add_argument('--boot', type=int, default=BOOT)
    ap.add_argument('--seed', type=int, default=SEED, help='registered: 20261213')
    ap.add_argument('--procs', type=int, default=2)
    ap.add_argument('--json', default=None)
    args = ap.parse_args()
    t0 = time.time()
    hashes = {'r011_sim.py': sha(os.path.join(R011, 'r011_sim.py')),
              'estimation_sim.py': sha(os.path.join(PARENT, 'estimation_sim.py')),
              'target_contrast_sim.py': sha(os.path.join(PARENT, 'target_contrast_sim.py')),
              'r011 prereg_approx.py': sha(os.path.join(R011, 'prereg_approx.py')),
              'r012 prereg_approx.py': sha(os.path.join(HERE, 'prereg_approx.py'))}
    r1, j, r2, y3, bchk = r11.check_r1(), r11.check_j(), r11.check_r2(), r8.check_y3(), check_b()
    jobs = [(i, args.persons, args.redraws, args.boot, args.seed) for i in range(len(CELLS))]
    with mp.get_context('fork').Pool(args.procs) as pool:
        cells = pool.map(run_cell, jobs, chunksize=1)
    approx = approximations()
    for r in cells:
        r['approx'] = approx[(r['world'], r['d'], r['days'])]
    ev = evaluate(cells)
    print('R-012 small-budget simulation: jackknife t-test and studentized day bootstrap (synthetic only).')
    for k, v in hashes.items():
        print(f'  sha256 {k}: {v}')
    print(f'R1 exact (R-011, rerun): rows, c, pi, Delta_F(pi), M c and 4C as registered in all {len(r1)} worlds.')
    print(f"J1/J2 (R-011, rerun): largest differences {j['J1_largest_difference']:.1e} and {j['J2_largest_difference']:.1e}. "
          f"R2: {r2['largest_difference']:.4f}. R-008 Y3: {y3['largest_difference']:.1e}.")
    print(f"B1: vectorized bootstrap = direct loop on {bchk['B1_persons']} persons x {bchk['B1_resamples_each']} resamples "
          f"(largest difference {bchk['B1_largest_difference']:.1e}). B2: identity resample gives T_F and SE_J "
          f"(largest difference {bchk['B2_largest_difference']:.1e}).")
    print(f'persons per cell = {args.persons}, redraws = {args.redraws}, bootstrap resamples = {args.boot}, '
          f'seed = {args.seed}, Z bar = {Z_BAR:.4f}')
    f = lambda x: f"{x['rate']:.4f} [{x['wilson95'][0]:.4f}, {x['wilson95'][1]:.4f}]"
    hdr = (f"{'world':>10} {'d':>7} {'D':>3} | {'plain E1 [95%]':>24} {'lin':>6} | {'jack E1 [95%]':>24} {'formula':>7} | "
           f"{'boot E1 [95%]':>24} | {'drop*':>6} | {'sd T_F':>7} {'SE_J':>7} {'mean T_F':>8} {'empty':>5} {'SE*=0':>6} {'SE_J=0':>6}")
    print(hdr)
    print('-' * len(hdr))
    for r in cells:
        a = r['approx']
        print(f"{r['world']:>10} {r['d']:>7} {r['days']:3d} | {f(r['plain_E1']):>24} {a['plain_E1']:6.3f} | "
              f"{f(r['jack_E1']):>24} {a['jack_E1']:7.4f} | {f(r['boot_E1']):>24} | "
              f"{r['boot_drop_E1_exploratory']['rate']:6.4f} | {r['sd_T_F']:7.4f} "
              f"{r['mean_SE_jack']:7.4f} {r['mean_T_F']:+8.4f} {r['persons_with_empty_state_prompt_cell']:5d} "
              f"{r['resamples_with_SE_star_zero']:6d} {r['persons_with_SE_jack_zero']:6d}")
    print('E1: unconditional rejection rate (power in split+, Delta_F(pi) = 0.1). lin: R-011\'s normal approximation for')
    print('the plain test. formula: the registered Edgeworth value (split+: normal-t power). empty: persons with a')
    print('state-prompt cell never observed. SE*=0: bootstrap resamples with SE* <= 1e-12 (counted as t* = +inf).')
    print('SE_J=0: persons with SE_J <= 1e-12 (no day-based test can reject). drop*: EXPLORATORY, NOT REGISTERED:')
    print('the bootstrap with degenerate resamples dropped (added after the smoke run; not in the decision).')
    print('Checks and predictions (as registered):')
    for k, v in ev.items():
        print(f'  {k}: {v}')
    if args.json:
        with open(args.json, 'w') as fh:
            json.dump({'entry': 'R-012', 'seed': args.seed, 'python': sys.version.split()[0],
                       'numpy': np.__version__, 'sha256': hashes,
                       'checks': {'R1': r1, 'J': j, 'R2': r2, 'R008_Y3_rerun': y3, 'B': bchk},
                       'cells': cells, 'evaluation': ev}, fh, indent=1)
            fh.write('\n')
    print(f'elapsed {time.time() - t0:.1f} s', file=sys.stderr)


if __name__ == '__main__':
    main()
