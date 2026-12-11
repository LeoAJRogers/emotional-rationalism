"""R-010: directional error of the one-sided target test under mixed-sign effects (synthetic).

Preregistered as R-010 in research-log/prediction-register.md, commit 3dc0a60, before this script
was written; the registration SHA was posted on ER #40 at 2026-12-11 10:09:26 UTC. Synthetic worlds
only; no human data. NumPy plus the standard library; seeded and deterministic. Run from the
repository root:

    python3 -I experiments/selection-capacity/r010-directional/r010_sim.py \
        --json experiments/selection-capacity/r010-directional/r010_sim.json

R-007's simulator (estimation_sim.py) and R-008's statistic (target_contrast_sim.target_contrast)
are imported unchanged; their sha256 values are printed. The registered pre-run approximations are
recomputed by importing prereg_approx.py (its sha256 is printed too).

Worlds, as registered: "reversing" prompts. Prompt 0 uses a reflection-symmetric base B (R-007's,
or the sticky base); prompt 1 moves mass d from state 0 to state 2 in row 0 and from state 2 to
state 0 in row 2. F = {2}; c = (+d, 0, -d); the long-run contrast Delta_F(pi) is exactly 0.
Sampling as R-007: 6 beeps a day, 5 within-day transitions, each day from pi, complete data.

Per person: T_F and its one-sided randomization test (199 i.i.d. fair redraws, path fixed,
p = (1 + #{T_b >= T_obs - 1e-9}) / 200, reject at p <= 0.05). E1: the unconditional rejection rate.
E2: eligible iff n_0 <= n_2 (integer counts; ties eligible), the rejection rate among eligible.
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
    import prereg_approx as pa                             # noqa: E402  registered approximation

K, F = 3, 2
SEED = 20261211
PERSONS, REDRAWS, ALPHA, TIE_TOL = 20000, 199, 0.05, r7.TIE_TOL
DAYS = (40, 86)
BASES = {'R007': r7.B_ROWS,
         'sticky': [[Fr(90, 100), Fr(7, 100), Fr(3, 100)],
                    [Fr(5, 100), Fr(90, 100), Fr(5, 100)],
                    [Fr(3, 100), Fr(7, 100), Fr(90, 100)]]}
DS = {'R007': [Fr(0), Fr(1, 10), Fr(3, 10), Fr(1, 2), Fr(3, 5)],
      'sticky': [Fr(0), Fr(1, 10), Fr(3, 10), Fr(1, 2)]}
CELLS = [(b, d, D) for b in BASES for d in DS[b] for D in DAYS]          # registered order (18)
Z_BAR = ALPHA + 3 * math.sqrt(ALPHA * (1 - ALPHA) / PERSONS)             # 0.0546


def sha(path):
    with open(path, 'rb') as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def reversing(base, d):
    a = [row[:] for row in base]
    a[0][0] -= d; a[0][2] += d; a[2][2] -= d; a[2][0] += d
    return a


def wilson(k, n, z=1.959964):
    """Unrounded Wilson interval (decisions use this; R-007's helper rounds to 4 places)."""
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
    for name, base in BASES.items():
        for d in DS[name]:
            a = reversing(base, d)
            for row in base + a:
                assert sum(row) == 1 and min(row) >= 0, (name, d)
            c = [a[s][F] - base[s][F] for s in range(K)]
            assert c == [d, 0, -d]
            mix = [[(base[i][j] + a[i][j]) / 2 for j in range(K)] for i in range(K)]
            pi = exact_stationary(mix)
            assert all(sum(pi[i] * mix[i][j] for i in range(K)) == pi[j] for j in range(K))
            assert pi[0] == pi[2] and sum(p * x for p, x in zip(pi, c)) == 0
            lam = base[0][0] - base[0][2] - d
            assert lam == mix[0][0] - mix[0][2]
            out[f'{name} d={d}'] = {'pi': [str(x) for x in pi], 'lambda': str(lam)}
    lam_sign = {k: (Fr(v['lambda']) > 0) - (Fr(v['lambda']) < 0) for k, v in out.items() if '=0' not in k}
    assert lam_sign == {'R007 d=1/10': 1, 'R007 d=3/10': 1, 'R007 d=1/2': 0, 'R007 d=3/5': -1,
                        'sticky d=1/10': 1, 'sticky d=3/10': 1, 'sticky d=1/2': 1}, lam_sign
    return out


# ---------- R2: the simulator draws the reversing rows
def check_r2(persons=500, days=86):
    rng = np.random.default_rng(SEED + 1)                  # separate from the registered streams
    worst = {}
    for name, d in (('R007', Fr(3, 5)), ('sticky', Fr(1, 2))):
        p0 = np.array(BASES[name], dtype=float)
        p1 = np.array(reversing(BASES[name], d), dtype=float)
        counts = np.zeros((2, K, K))
        for _ in range(persons):
            s, a, e, _ = r7.simulate_person(rng, p0, p1, r7.stationary((p0 + p1) / 2), days)
            np.add.at(counts, (a, s, e), 1)
        freq = counts / counts.sum(axis=2, keepdims=True)
        worst[f'{name} d={d}'] = float(np.abs(freq - np.stack([p0, p1])).max())
        assert worst[f'{name} d={d}'] < 0.01, worst
    return {'transitions_per_world': persons * days * (r7.BEEPS_PER_DAY - 1), 'largest_difference': worst}


def run_cell(rng, name, d, days, persons, redraws):
    p0 = np.array(BASES[name], dtype=float)
    p1 = np.array(reversing(BASES[name], d), dtype=float)
    pi_start = r7.stationary((p0 + p1) / 2)
    dd = float(d)
    tf, dw, rej, elig, tie, empty = (np.zeros(persons) for _ in range(6))
    for i in range(persons):
        s_from, a_obs, e_to, _ = r7.simulate_person(rng, p0, p1, pi_start, days)
        n = s_from.size
        onehot = np.zeros((n, K * K))
        onehot[np.arange(n), s_from * K + e_to] = 1.0
        cnt = np.bincount(s_from, minlength=K)
        w = cnt / n
        labels = np.vstack([a_obs[None, :],
                            (rng.random((redraws, n)) < 0.5).astype(np.int64)]).astype(float)
        t = r8.target_contrast(labels, onehot, w)
        tf[i] = t[0]
        rej[i] = (1 + np.sum(t[1:] >= t[0] - TIE_TOL)) / (redraws + 1) <= ALPHA
        dw[i] = dd * (int(cnt[0]) - int(cnt[2])) / n
        elig[i] = cnt[0] <= cnt[2]
        tie[i] = cnt[0] == cnt[2]
        seen = {(int(x), int(y)) for x, y in zip(s_from, a_obs)}
        empty[i] = any((s, x) not in seen for s in (0, 2) for x in (0, 1))
    rej, elig, tie = rej.astype(bool), elig.astype(bool), tie.astype(bool)

    def rate(mask):
        k, m = int(rej[mask].sum()), int(mask.sum())
        return {'rejections': k, 'persons': m, 'rate': (k / m) if m else None, 'wilson95': wilson(k, m)}
    gap = tf[elig] - dw[elig]
    return {
        'base': name, 'd': str(d), 'days': days, 'transitions_per_person': days * (r7.BEEPS_PER_DAY - 1),
        'persons': persons, 'redraws': redraws, 'start_law': [round(float(v), 6) for v in pi_start],
        'E1': rate(np.ones(persons, bool)), 'E2': rate(elig), 'ties': rate(tie),
        'eligible_share': float(elig.mean()), 'tie_share': float(tie.mean()),
        'persons_with_empty_cell_in_0_or_2': int(empty.sum()),
        'mean_T_F': float(tf.mean()), 'sd_T_F': float(tf.std(ddof=1)),
        'mean_Delta_w': float(dw.mean()),
        'eligible_mean_T_minus_Delta_w': float(gap.mean()) if gap.size else None,
        'eligible_se_T_minus_Delta_w': float(gap.std(ddof=1) / math.sqrt(gap.size)) if gap.size > 1 else None,
    }


def approximations(name, d, days):
    b, a = pa.worlds(pa.BASES[name], float(d))
    pi, c, pbar, mean, cov, _ = pa.day_moments(b, a)
    r = pa.rates(pi, pbar, mean, cov, days)
    out = {'lin_E1': r['e1'], 'sketch_E1': pa.sketch_1210(b, a, days) if d > 0 else None,
           'lin_E2': r['e2'] if d > 0 else None, 'lin_p_elig': r['p_elig'] if d > 0 else None,
           'lin_shift': pa.selection_shift(r, float(d), days) if d > 0 else None}
    return out


def evaluate(cells):
    c = {(r['base'], r['d'], r['days']): r for r in cells}
    nonnull = [r for r in cells if r['d'] != '0']
    out = {}
    out['Z_null_rate_le_%.4f_all' % Z_BAR] = all(r['E1']['rate'] <= Z_BAR for r in cells if r['d'] == '0')
    out['P1_sticky_d0.3_d0.5_E1_upper_lt_0.05'] = all(
        c[('sticky', d, D)]['E1']['wilson95'][1] < 0.05 for d in ('3/10', '1/2') for D in DAYS)
    k = sum(c[('R007', '3/5', D)]['E1']['rejections'] for D in DAYS)
    m = sum(c[('R007', '3/5', D)]['E1']['persons'] for D in DAYS)
    out['P2_R007_d0.6_pooled_E1_gt_0.050'] = k / m > 0.050
    out['P2_pooled_rate'] = round(k / m, 5)
    out['P2_pooled_wilson95'] = [round(x, 5) for x in wilson(k, m)]
    disc = [r for r in nonnull if (r['base'], r['d']) in
            {('sticky', '1/10'), ('sticky', '3/10'), ('sticky', '1/2'), ('R007', '3/5')}]
    closer = sum(abs(r['E1']['rate'] - r['approx']['lin_E1']) < abs(r['E1']['rate'] - r['approx']['sketch_E1'])
                 for r in disc)
    out['P3_linearization_closer_in_ge_7_of_8'] = closer >= 7
    out['P3_closer_count'] = f'{closer}/{len(disc)}'
    out['P4a_E2_le_0.05_all'] = all(r['E2']['rate'] <= 0.05 for r in nonnull)
    out['P4b_E2_within_0.01_of_linearization_all'] = all(
        abs(r['E2']['rate'] - r['approx']['lin_E2']) <= 0.01 for r in nonnull)
    out['P5_eligible_share_0.50_to_0.53_all'] = all(0.50 <= r['eligible_share'] <= 0.53 for r in nonnull)

    def material(x):
        return x['wilson95'][0] > 0.05 and x['rate'] > 0.06
    infl_e1 = [f"{r['base']} d={r['d']} D={r['days']}" for r in nonnull if material(r['E1'])]
    infl_e2 = [f"{r['base']} d={r['d']} D={r['days']}" for r in nonnull if material(r['E2'])]
    out['P6_no_material_inflation'] = not infl_e1 and not infl_e2
    out['materially_inflated_E1'] = infl_e1
    out['materially_inflated_E2'] = infl_e2
    for key in list(out):
        if isinstance(out[key], (bool, np.bool_)):
            out[key] = bool(out[key])
    if not out['Z_null_rate_le_%.4f_all' % Z_BAR]:
        decision = 'void: Z failed; the run stays void (registered clause)'
    elif infl_e2:
        decision = ("row 3: the plain test doesn't support a realized-share directional reading; "
                    "the rule stays 'rejects no effect at all'")
    elif infl_e1:
        decision = ('row 2: the realized-share reading is supported; a long-run directional reading '
                    'needs a corrected test, registered separately')
    else:
        decision = ("row 1: in this family a one-sided rejection supports 'Delta_F > 0' at error <= about "
                    "alpha for both estimands; say 'on balance toward F' only with the estimand named")
        if out['P2_R007_d0.6_pooled_E1_gt_0.050']:
            decision += '; the long-run reading drifts above alpha when the contrast alternates (lambda < 0)'
    out['decision'] = decision
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--persons', type=int, default=PERSONS)
    ap.add_argument('--redraws', type=int, default=REDRAWS)
    ap.add_argument('--seed', type=int, default=SEED, help='registered: 20261211')
    ap.add_argument('--json', default=None)
    args = ap.parse_args()
    t0 = time.time()
    hashes = {'estimation_sim.py': sha(os.path.join(PARENT, 'estimation_sim.py')),
              'target_contrast_sim.py': sha(os.path.join(PARENT, 'target_contrast_sim.py')),
              'prereg_approx.py': sha(os.path.join(HERE, 'prereg_approx.py'))}
    r1, r2, y3 = check_r1(), check_r2(), r8.check_y3()
    streams = np.random.SeedSequence(args.seed).spawn(len(CELLS))
    cells = []
    for (name, d, days), st in zip(CELLS, streams):
        r = run_cell(np.random.default_rng(st), name, d, days, args.persons, args.redraws)
        r['approx'] = approximations(name, d, days)
        cells.append(r)
    ev = evaluate(cells)
    print('R-010 directional-error simulation (synthetic only).')
    for k, v in hashes.items():
        print(f'  sha256 {k}: {v}')
    print('R1 exact: every reversing row is a law; c = (d, 0, -d); pi_0 = pi_2 and Delta_F(pi) = 0 in all '
          f'{len(r1)} worlds; lambda signs as registered (R007 d=3/5 is the only lambda < 0).')
    print(f"R2: simulator frequencies match the R007 d=3/5 and sticky d=1/2 rows "
          f"({r2['transitions_per_world']} transitions each); largest differences "
          + ', '.join(f'{k} {v:.4f}' for k, v in r2['largest_difference'].items()) + '.')
    print(f"R-008 Y3 rerun: vectorized T_F equals the exact loop on {y3['label_sets']} label sets "
          f"(largest difference {y3['largest_difference']:.1e}).")
    print(f'persons per cell = {args.persons}, redraws = {args.redraws}, seed = {args.seed}, Z bar = {Z_BAR:.4f}')
    hdr = (f"{'base':>6} {'d':>4} {'D':>3} | {'E1 rate [95%]':>24} {'lin':>6} {'12-10':>6} | "
           f"{'elig':>6} {'ties':>5} {'E2 rate [95%]':>24} {'lin':>6} | {'tie rate':>8} | "
           f"{'shift':>8} {'lin':>8} | {'empty':>5}")
    print(hdr)
    print('-' * len(hdr))
    for r in cells:
        ap_ = r['approx']
        e1, e2, ti = r['E1'], r['E2'], r['ties']
        f = lambda x: f"{x['rate']:.4f} [{x['wilson95'][0]:.4f}, {x['wilson95'][1]:.4f}]"
        sk = f"{ap_['sketch_E1']:6.3f}" if ap_['sketch_E1'] is not None else '   n/a'
        l2 = f"{ap_['lin_E2']:6.3f}" if ap_['lin_E2'] is not None else '   n/a'
        sh = f"{r['eligible_mean_T_minus_Delta_w']:+8.4f}" if r['d'] != '0' else '     n/a'
        lsh = f"{ap_['lin_shift']:+8.4f}" if ap_['lin_shift'] is not None else '     n/a'
        print(f"{r['base']:>6} {float(Fr(r['d'])):4.1f} {r['days']:3d} | {f(e1):>24} {ap_['lin_E1']:6.3f} {sk} | "
              f"{r['eligible_share']:6.3f} {r['tie_share']:5.3f} {f(e2):>24} {l2} | {ti['rate']:8.4f} | "
              f"{sh} {lsh} | {r['persons_with_empty_cell_in_0_or_2']:5d}")
    print('E1: unconditional rate (every person has Delta_F(pi) = 0). E2: rate among n_0 <= n_2 (ties included).')
    print('lin: the 12-11 linearization; 12-10: the 12-10 sketch. shift: mean T_F - Delta_F(w_hat) among eligible.')
    print('Checks and predictions (as registered):')
    for k, v in ev.items():
        print(f'  {k}: {v}')
    if args.json:
        with open(args.json, 'w') as fh:
            json.dump({'entry': 'R-010', 'seed': args.seed, 'python': sys.version.split()[0],
                       'numpy': np.__version__, 'sha256': hashes,
                       'checks': {'R1': r1, 'R2': r2, 'R008_Y3_rerun': y3},
                       'cells': cells, 'evaluation': ev}, fh, indent=1)
            fh.write('\n')
    print(f'elapsed {time.time() - t0:.1f} s', file=sys.stderr)


if __name__ == '__main__':
    main()
