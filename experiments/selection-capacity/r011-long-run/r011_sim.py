"""R-011: plain target test vs a day-cluster jackknife t-test for the long-run directional reading.

Preregistered as R-011 in research-log/prediction-register.md, commit 23a702f, before this script
was written; the registration SHA was posted on ER #40 at 2026-12-12 10:14:45 UTC. Synthetic worlds
only; no human data. NumPy plus the standard library; seeded and deterministic. Run from the
repository root:

    python3 -I experiments/selection-capacity/r011-long-run/r011_sim.py \
        --json experiments/selection-capacity/r011-long-run/r011_sim.json

R-007's simulator (estimation_sim.py) and R-008's statistic (target_contrast_sim.target_contrast)
are imported unchanged; their sha256 values are printed. The registered pre-run approximation is
recomputed by importing this folder's prereg_approx.py (its sha256 is printed too).

Per person: T_F; the plain one-sided randomization test (199 i.i.d. fair redraws, path fixed,
p = (1 + #{T_b >= T_obs - 1e-9}) / 200, reject at p <= 0.05); and the day-cluster jackknife
t-test (T_(-j) recomputed without day j by the same rule; SE_J = sqrt((D-1)/D sum (T_(-j) - mean)^2);
reject iff SE_J > 0 and T_F >= t_{0.95, D-1} SE_J). E1: unconditional rejection rate. E2 (plain
test): rejection rate among persons with Delta_F(w_hat) <= 0; at d = 0 everyone is eligible and E2
is E1. Numerically, "SE_J > 0" is implemented as SE_J > 1e-12.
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
from fractions import Fraction as Fr

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PARENT = os.path.dirname(HERE)
sys.path.insert(0, PARENT)                                 # -I drops the script directory
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True                             # leave no __pycache__ in the repository
import estimation_sim as r7                                # noqa: E402  R-007, unchanged
import target_contrast_sim as r8                           # noqa: E402  R-008, unchanged
with contextlib.redirect_stdout(io.StringIO()):
    import prereg_approx as pa                             # noqa: E402  registered approximation (R-011)

K, F = 3, 2
SEED = 20261212
PERSONS, REDRAWS, ALPHA, TIE_TOL = 20000, 199, 0.05, r7.TIE_TOL
DAYS = (40, 86)
T_CRIT = pa.T_CRIT
Z_BAR = ALPHA + 3 * math.sqrt(ALPHA * (1 - ALPHA) / PERSONS)             # 0.0546
H = Fr(1, 2)


def split_rows(d, d1=None):
    d1 = d if d1 is None else d1
    b = [[H + d / 2, Fr(0), H - d / 2], [Fr(0), H - d1 / 2, H + d1 / 2], [H, H, Fr(0)]]
    a = [[H - d / 2, Fr(0), H + d / 2], [Fr(0), H + d1 / 2, H - d1 / 2], [H, H, Fr(0)]]
    return b, a


STICKY = [[Fr(90, 100), Fr(7, 100), Fr(3, 100)], [Fr(5, 100), Fr(90, 100), Fr(5, 100)],
          [Fr(3, 100), Fr(7, 100), Fr(90, 100)]]


def reversing_rows(base, d):
    a = [row[:] for row in base]
    a[0][0] -= d; a[0][2] += d; a[2][2] -= d; a[2][0] += d
    return [row[:] for row in base], a


# registered order: (world, d label, rows, E2 'other' state or None, long-run contrast); D inner
WORLDS = [('split', '0', split_rows(Fr(0)), 1, Fr(0)),
          ('split', '1/2', split_rows(Fr(1, 2)), 1, Fr(0)),
          ('split', '7/10', split_rows(Fr(7, 10)), 1, Fr(0)),
          ('split+', '1/2,1/5', split_rows(Fr(1, 2), Fr(1, 5)), None, Fr(1, 10)),
          ('sticky-rev', '0', reversing_rows(STICKY, Fr(0)), 2, Fr(0)),
          ('sticky-rev', '1/2', reversing_rows(STICKY, Fr(1, 2)), 2, Fr(0)),
          ('R007-rev', '3/5', reversing_rows(r7.B_ROWS, Fr(3, 5)), 2, Fr(0))]
CELLS = [(w, D) for w in WORLDS for D in DAYS]                            # 14 cells
APPROX_WORLD = {('split', '0'): 0, ('split', '1/2'): 1, ('split', '7/10'): 2, ('split+', '1/2,1/5'): 3,
                ('sticky-rev', '0'): 4, ('sticky-rev', '1/2'): 5, ('R007-rev', '3/5'): 6}


def sha(path):
    with open(path, 'rb') as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def wilson(k, n, z=1.959964):
    if n == 0:
        return [float('nan'), float('nan')]
    p = k / n
    den = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return [max(0.0, centre - half), min(1.0, centre + half)]


def exact_stationary(m):
    n = len(m)
    rows = [[m[j][i] - (1 if i == j else 0) for j in range(n)] for i in range(n - 1)] + [[Fr(1)] * n]
    aug = [r[:] + [v] for r, v in zip(rows, [Fr(0)] * (n - 1) + [Fr(1)])]
    for c in range(n):
        p = next(i for i in range(c, n) if aug[i][c] != 0)
        aug[c], aug[p] = aug[p], aug[c]
        aug[c] = [x / aug[c][c] for x in aug[c]]
        for i in range(n):
            if i != c and aug[i][c] != 0:
                aug[i] = [x - aug[i][c] * y for x, y in zip(aug[i], aug[c])]
    return [aug[i][n] for i in range(n)]


# ---------- R1 [MATH, exact fractions]
def check_r1():
    out = {}
    for name, dlab, (b, a), other, delta in WORLDS:
        for row in b + a:
            assert sum(row) == 1 and min(row) >= 0, (name, dlab)
        c = [a[s][F] - b[s][F] for s in range(K)]
        m = [[(b[i][j] + a[i][j]) / 2 for j in range(K)] for i in range(K)]
        pi = exact_stationary(m)
        assert all(sum(pi[i] * m[i][j] for i in range(K)) == pi[j] for j in range(K))
        assert sum(p * x for p, x in zip(pi, c)) == delta, (name, dlab)
        mc = [sum(m[i][j] * c[j] for j in range(K)) for i in range(K)]
        rec = {'pi': [str(x) for x in pi], 'c': [str(x) for x in c], 'Delta_F_pi': str(delta)}
        if name.startswith('split'):
            assert pi == [Fr(1, 3)] * 3
            d = Fr(dlab.split(',')[0])
            d1 = Fr(dlab.split(',')[1]) if ',' in dlab else d
            assert c == [d, -d1, 0]
            if name == 'split':
                assert mc == [x / 2 for x in c]
                rec['lambda'] = '1/2'
            # the noise part 4C is exactly 0: every lag's cross term vanishes
            g = c[:]
            for k in range(1, 5):
                val = sum(pi[s] * H * (2 * lab - 1) * sum(
                    (b, a)[lab][s][e] * ((1 if e == F else 0) - (b, a)[lab][s][F]) * g[e] for e in range(K))
                          for s in range(K) for lab in (0, 1))
                assert val == 0, (name, dlab, k)
                g = [sum(m[i][j] * g[j] for j in range(K)) for i in range(K)]
            rec['4C'] = '0'
        else:
            d = Fr(dlab)
            lam = b[0][0] - b[0][2] - d
            assert c == [d, 0, -d] and mc == [lam * x for x in c]
            rec['lambda'] = str(lam)
        out[f'{name} d={dlab}'] = rec
    return out


# ---------- the statistic from day-level counts, and the jackknife
def tf_counts(c):
    """c (L, 2, K, 2) counts [label, from, hit] -> T_F (L,), R-008's rule (empty cell -> 0)."""
    n = c.sum(axis=3)                                       # (L, 2, K)
    hit = c[..., 1]
    valid = (n[:, 0] > 0) & (n[:, 1] > 0)
    safe = np.where(n > 0, n, 1)
    diff = np.where(valid, hit[:, 1] / safe[:, 1] - hit[:, 0] / safe[:, 0], 0.0)
    w = n.sum(axis=1) / n.sum(axis=(1, 2))[:, None]
    return (diff * w).sum(axis=1)


def day_counts(s_from, a_obs, e_to, day, days):
    idx = ((day * 2 + a_obs) * K + s_from) * 2 + (e_to == F)
    return np.bincount(idx, minlength=days * 2 * K * 2).reshape(days, 2, K, 2).astype(float)


def jackknife(per_day):
    days = per_day.shape[0]
    total = per_day.sum(axis=0)
    t_full = tf_counts(total[None])[0]
    t_loo = tf_counts(total[None] - per_day)
    se = math.sqrt((days - 1) / days * float(np.sum((t_loo - t_loo.mean()) ** 2)))
    return t_full, t_loo, se


def floats(rows):
    return np.array([[float(x) for x in r] for r in rows])


def check_j(persons_j1=300, persons_j2=50):
    rng = np.random.default_rng(SEED + 2)                  # separate from the registered streams
    worst1 = worst2 = 0.0
    for i in range(persons_j1):
        name, dlab, (b, a), other, delta = WORLDS[i % len(WORLDS)]
        days = (3, 10, 40)[i % 3]
        p0, p1 = floats(b), floats(a)
        s_from, a_obs, e_to, day = r7.simulate_person(rng, p0, p1, r7.stationary((p0 + p1) / 2), days)
        n = s_from.size
        onehot = np.zeros((n, K * K)); onehot[np.arange(n), s_from * K + e_to] = 1.0
        w = np.bincount(s_from, minlength=K) / n
        ref = r8.target_contrast(a_obs[None, :].astype(float), onehot, w)[0]
        t_full, t_loo, _ = jackknife(day_counts(s_from, a_obs, e_to, day, days))
        worst1 = max(worst1, abs(t_full - ref))
        if i < persons_j2:
            for j in range(days):
                keep = day != j
                s2, a2, e2 = s_from[keep], a_obs[keep], e_to[keep]
                oh = np.zeros((s2.size, K * K)); oh[np.arange(s2.size), s2 * K + e2] = 1.0
                w2 = np.bincount(s2, minlength=K) / s2.size
                worst2 = max(worst2, abs(t_loo[j] - r8.target_contrast(a2[None, :].astype(float), oh, w2)[0]))
    assert worst1 < 1e-12 and worst2 < 1e-12, (worst1, worst2)
    return {'J1_persons': persons_j1, 'J1_largest_difference': worst1,
            'J2_persons': persons_j2, 'J2_largest_difference': worst2}


def check_r2(persons=500, days=86):
    rng = np.random.default_rng(SEED + 1)
    b, a = split_rows(Fr(7, 10))
    p0, p1 = floats(b), floats(a)
    counts = np.zeros((2, K, K))
    for _ in range(persons):
        s, x, e, _ = r7.simulate_person(rng, p0, p1, r7.stationary((p0 + p1) / 2), days)
        np.add.at(counts, (x, s, e), 1)
    freq = counts / counts.sum(axis=2, keepdims=True)
    worst = float(np.abs(freq - np.stack([p0, p1])).max())
    assert worst < 0.01, worst
    return {'transitions': persons * days * (r7.BEEPS_PER_DAY - 1), 'largest_difference': worst}


def run_cell(rng, world, days, persons, redraws):
    name, dlab, (b, a), other, delta = world
    p0, p1 = floats(b), floats(a)
    pi_start = r7.stationary((p0 + p1) / 2)
    tf, rej_p, rej_j, se_j, sd_r, elig = (np.zeros(persons) for _ in range(6))
    boundary_null = (dlab == '0')
    for i in range(persons):
        s_from, a_obs, e_to, day = r7.simulate_person(rng, p0, p1, pi_start, days)
        n = s_from.size
        onehot = np.zeros((n, K * K))
        onehot[np.arange(n), s_from * K + e_to] = 1.0
        cnt = np.bincount(s_from, minlength=K)
        w = cnt / n
        labels = np.vstack([a_obs[None, :],
                            (rng.random((redraws, n)) < 0.5).astype(np.int64)]).astype(float)
        t = r8.target_contrast(labels, onehot, w)
        tf[i] = t[0]
        rej_p[i] = (1 + np.sum(t[1:] >= t[0] - TIE_TOL)) / (redraws + 1) <= ALPHA
        sd_r[i] = t[1:].std(ddof=1)
        t_full, _, se = jackknife(day_counts(s_from, a_obs, e_to, day, days))
        assert abs(t_full - t[0]) < 1e-12
        se_j[i] = se
        rej_j[i] = se > 1e-12 and t_full >= T_CRIT[days] * se
        if other is not None:
            elig[i] = True if boundary_null else cnt[0] <= cnt[other]
    rej_p, rej_j, elig = rej_p.astype(bool), rej_j.astype(bool), elig.astype(bool)

    def rate(rej, mask):
        k, m = int(rej[mask].sum()), int(mask.sum())
        return {'rejections': k, 'persons': m, 'rate': (k / m) if m else None, 'wilson95': wilson(k, m)}
    everyone = np.ones(persons, bool)
    return {
        'world': name, 'd': dlab, 'days': days, 'transitions_per_person': days * (r7.BEEPS_PER_DAY - 1),
        'persons': persons, 'redraws': redraws, 'Delta_F_pi': str(delta),
        'start_law': [round(float(v), 6) for v in pi_start],
        'plain_E1': rate(rej_p, everyone), 'jack_E1': rate(rej_j, everyone),
        'plain_E2': rate(rej_p, elig) if other is not None else None,
        'eligible_share': float(elig.mean()) if other is not None else None,
        'sd_T_F': float(tf.std(ddof=1)), 'mean_T_F': float(tf.mean()),
        'mean_SE_jack': float(se_j.mean()), 'mean_sd_randomization': float(sd_r.mean()),
        'persons_with_SE_jack_zero': int(np.sum(se_j <= 1e-12)),
    }


def approximations(world, days):
    name, dlab, _, other, _ = world
    _, d, (b, a), oth = pa.WORLDS[APPROX_WORLD[(name, dlab)]]
    pi, c, pbar, mean, cov, *_ = pa.day_moments(b, a, oth)
    r = pa.rates(pi, pbar, mean, cov, days, with_e2=(oth is not None and d > 0))
    return {'plain_E1': r['plain_E1'], 'jack_E1': r['jack_E1'], 'plain_E2': r.get('plain_E2')}


def evaluate(cells):
    c = {(r['world'], r['d'], r['days']): r for r in cells}
    zero = [r for r in cells if r['Delta_F_pi'] == '0']                    # 12 cells
    split_nn = [c[('split', d, D)] for d in ('1/2', '7/10') for D in DAYS]
    nulls = [r for r in cells if r['d'] == '0']

    def material(x):
        return x['wilson95'][0] > 0.05 and x['rate'] > 0.06
    out = {}
    out['Z_plain_null_rate_le_%.4f_all' % Z_BAR] = all(r['plain_E1']['rate'] <= Z_BAR for r in nulls)
    out['P1_plain_materially_inflated_split_4_of_4'] = all(material(r['plain_E1']) for r in split_nn)
    out['P1_count'] = f"{sum(material(r['plain_E1']) for r in split_nn)}/4"
    out['P2_plain_within_0.01_of_lin_split_4_of_4'] = all(
        abs(r['plain_E1']['rate'] - r['approx']['plain_E1']) <= 0.01 for r in split_nn)
    out['P3_jack_in_0.040_0.060_all_12'] = all(0.040 <= r['jack_E1']['rate'] <= 0.060 for r in zero)
    out['P3_jack_range'] = [round(min(r['jack_E1']['rate'] for r in zero), 4),
                            round(max(r['jack_E1']['rate'] for r in zero), 4)]
    out['P4_jack_not_materially_inflated_all_12'] = not any(material(r['jack_E1']) for r in zero)
    out['P5_plain_E2_le_0.02_split'] = all(r['plain_E2']['rate'] <= 0.02 for r in split_nn)
    pw = [c[('split+', '1/2,1/5', D)] for D in DAYS]
    out['P6a_jack_power_ge_plain_minus_0.08'] = all(
        r['jack_E1']['rate'] >= r['plain_E1']['rate'] - 0.08 for r in pw)
    out['P6b_power_within_0.05_of_lin_4_of_4'] = all(
        abs(r[k]['rate'] - r['approx'][k]) <= 0.05 for r in pw for k in ('plain_E1', 'jack_E1'))
    out['materially_inflated_plain'] = [f"{r['world']} d={r['d']} D={r['days']}" for r in zero
                                        if material(r['plain_E1'])]
    out['materially_inflated_jack'] = [f"{r['world']} d={r['d']} D={r['days']}" for r in zero
                                       if material(r['jack_E1'])]
    out['jack_below_0.040'] = [f"{r['world']} d={r['d']} D={r['days']}" for r in zero
                               if r['jack_E1']['rate'] < 0.040]
    for key in list(out):
        if isinstance(out[key], (bool, np.bool_)):
            out[key] = bool(out[key])
    split_inflated = any(material(r['plain_E1']) for r in split_nn)
    if not out['Z_plain_null_rate_le_%.4f_all' % Z_BAR]:
        decision = 'void: Z failed; the run stays void (registered clause)'
    elif not split_inflated:
        decision = ('row 4: no split cell is materially inflated for the plain test; the diagnostic failed '
                    'for this world, and K1-K2 need revisiting')
    elif out['materially_inflated_jack']:
        decision = ("row 2: the jackknife isn't a fix at these budgets; the long-run directional reading "
                    "stays unsupported outside R-010's family")
    elif out['jack_below_0.040']:
        decision = ('row 3: the jackknife is valid but conservative in some cells; a long-run reading may '
                    'use it, with the power cost stated')
    else:
        decision = ('row 1: a persistent contrast does not make the plain long-run reading safe (lambda >= 0 '
                    'is not a permission; counterexample); in these worlds and budgets the day-cluster '
                    'jackknife t-test is calibrated for the long-run reading on both sides of persistence; '
                    'the plain test keeps its own-share reading where E2 is not inflated')
    out['decision'] = decision
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--persons', type=int, default=PERSONS)
    ap.add_argument('--redraws', type=int, default=REDRAWS)
    ap.add_argument('--seed', type=int, default=SEED, help='registered: 20261212')
    ap.add_argument('--json', default=None)
    args = ap.parse_args()
    t0 = time.time()
    hashes = {'estimation_sim.py': sha(os.path.join(PARENT, 'estimation_sim.py')),
              'target_contrast_sim.py': sha(os.path.join(PARENT, 'target_contrast_sim.py')),
              'prereg_approx.py': sha(os.path.join(HERE, 'prereg_approx.py'))}
    r1, j, r2, y3 = check_r1(), check_j(), check_r2(), r8.check_y3()
    streams = np.random.SeedSequence(args.seed).spawn(len(CELLS))
    cells = []
    for (world, days), st in zip(CELLS, streams):
        r = run_cell(np.random.default_rng(st), world, days, args.persons, args.redraws)
        r['approx'] = approximations(world, days)
        cells.append(r)
    ev = evaluate(cells)
    print('R-011 long-run directional test simulation (synthetic only).')
    for k, v in hashes.items():
        print(f'  sha256 {k}: {v}')
    print(f'R1 exact: rows are laws; c, pi and Delta_F(pi) as registered in all {len(r1)} worlds; split: '
          'M c = c/2 and 4C = 0; reversing: M c = lambda c.')
    print(f"J1: count-based T_F equals R-008's target_contrast on {j['J1_persons']} persons "
          f"(largest difference {j['J1_largest_difference']:.1e}). J2: the vectorized jackknife equals a "
          f"direct loop on {j['J2_persons']} persons (largest difference {j['J2_largest_difference']:.1e}).")
    print(f"R2: simulator frequencies match the split(0.7) rows ({r2['transitions']} transitions); largest "
          f"difference {r2['largest_difference']:.4f}.")
    print(f"R-008 Y3 rerun: vectorized T_F equals the exact loop on {y3['label_sets']} label sets "
          f"(largest difference {y3['largest_difference']:.1e}).")
    print(f'persons per cell = {args.persons}, redraws = {args.redraws}, seed = {args.seed}, Z bar = {Z_BAR:.4f}')
    f = lambda x: f"{x['rate']:.4f} [{x['wilson95'][0]:.4f}, {x['wilson95'][1]:.4f}]"
    hdr = (f"{'world':>10} {'d':>7} {'D':>3} | {'plain E1 [95%]':>24} {'lin':>6} | {'jack E1 [95%]':>24} "
           f"{'lin':>6} | {'plain E2 [95%]':>24} {'lin':>6} | {'sd T_F':>7} {'SE_J':>7} {'sd_rand':>7}")
    print(hdr)
    print('-' * len(hdr))
    for r in cells:
        ap_ = r['approx']
        e2 = f(r['plain_E2']) if r['plain_E2'] is not None else 'n/a'
        l2 = f"{ap_['plain_E2']:6.3f}" if ap_['plain_E2'] is not None else '   n/a'
        print(f"{r['world']:>10} {r['d']:>7} {r['days']:3d} | {f(r['plain_E1']):>24} {ap_['plain_E1']:6.3f} | "
              f"{f(r['jack_E1']):>24} {ap_['jack_E1']:6.3f} | {e2:>24} {l2} | {r['sd_T_F']:7.4f} "
              f"{r['mean_SE_jack']:7.4f} {r['mean_sd_randomization']:7.4f}")
    print('E1: unconditional rejection rate (power in split+, where Delta_F(pi) = 0.1). E2: plain test among')
    print('persons with Delta_F(w_hat) <= 0 (everyone at d = 0). sd T_F: across persons; SE_J: mean jackknife SE;')
    print('sd_rand: mean SD of the 199 redraws. lin: the registered linearization.')
    print('Checks and predictions (as registered):')
    for k, v in ev.items():
        print(f'  {k}: {v}')
    if args.json:
        with open(args.json, 'w') as fh:
            json.dump({'entry': 'R-011', 'seed': args.seed, 'python': sys.version.split()[0],
                       'numpy': np.__version__, 'sha256': hashes,
                       'checks': {'R1': r1, 'J': j, 'R2': r2, 'R008_Y3_rerun': y3},
                       'cells': cells, 'evaluation': ev}, fh, indent=1)
            fh.write('\n')
    print(f'elapsed {time.time() - t0:.1f} s', file=sys.stderr)


if __name__ == '__main__':
    main()
