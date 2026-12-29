"""R-007: can per-person selection capacity G be tested at openESM sampling sizes? (synthetic)

Preregistered as R-007 in research-log/prediction-register.md, commit 4c0b19a, before this script
was written. Synthetic worlds only; no human data, no fitted parameters, no intervention claims.
NumPy plus the standard library; seeded and deterministic. Run from the repository root:

    python -I experiments/selection-capacity/estimation_sim.py --json experiments/selection-capacity/estimation_sim.json

World, as registered:
  * three affect states 0 < 1 < 2 (worse to better) and two prompts (0 = none, 1 = strategy prompt),
    each beep's prompt drawn independently with probability 1/2;
  * horizon h = 1 (next beep); the person's information is the current state, so
    G_1(s) = sum_e max_a P(e | s, a) - 1, and per-person G = sum_s w_s G_1(s);
  * prompt-0 matrix B; prompt-1 matrix A_delta moves mass delta to state 2 from states 0 and 1 in
    proportion to their prompt-0 probabilities, so G_1(s) = delta in every state (checked exactly);
  * 6 beeps a day, transitions within days only; each day starts from the stationary law of
    (B + A_delta) / 2; complete data; D = 10, 40, 86 days (50, 200, 430 transitions).

Estimators (per person): plug-in G_PI, and the two-fold (even/odd day) cross-fit G_CF.
Test: one-sided randomization test, 199 redraws of all prompt labels with the path held fixed.

Exact facts checked here [MATH]:
  M1  G_PI >= 0 for every dataset and every label set (each estimated row sums to 1).
  M2  Under the sharp null the cross-fit has expectation exactly 0 given the path (checked as
      |mean| within 3 Monte Carlo SEs at delta = 0).
  M3  The randomization test is exact under the sharp null (checked as size <= 0.065, P3).
  X1  A_delta rows are probability laws and G_1(s) = delta in every state, in exact fractions.
  X2  The vectorized statistics equal a direct loop in exact fractions on 1,200 seeded label sets
      from 2- to 10-day series, where empty cells occur (a code check; its seed is separate).
  X3  Pooled transition frequencies from the simulator match B and A_delta within 0.01
      (215,000 transitions per delta; a code check; its seed is separate).
"""
import argparse
import json
import math
import sys
import time
from fractions import Fraction as Fr

import numpy as np

K = 3
BEEPS_PER_DAY = 6
B_ROWS = [[Fr(6, 10), Fr(3, 10), Fr(1, 10)],
          [Fr(2, 10), Fr(6, 10), Fr(2, 10)],
          [Fr(1, 10), Fr(3, 10), Fr(6, 10)]]
DELTAS = [Fr(0), Fr(15, 100), Fr(30, 100)]
DAYS = [10, 40, 86]
DATASET = {10: '0073 (10 x 6)', 40: '0006 (40 x 6)', 86: '0018 (up to ~86 x 6)'}
SEED = 20261203
ALPHA = 0.05
TIE_TOL = 1e-9


# ---------- X1: exact construction of A_delta and its G_1
def a_rows(delta):
    rows = []
    for r in B_ROWS:
        rest = r[0] + r[1]
        rows.append([r[0] - delta * r[0] / rest, r[1] - delta * r[1] / rest, r[2] + delta])
    return rows


def g1_exact(p0, p1):
    return [sum(max(p0[s][e], p1[s][e]) for e in range(K)) - 1 for s in range(K)]


def check_x1():
    for d in DELTAS:
        a = a_rows(d)
        for row in B_ROWS + a:
            assert sum(row) == 1 and min(row) >= 0
        assert g1_exact(B_ROWS, a) == [d] * K, (d, g1_exact(B_ROWS, a))
    return True


def stationary(m):
    vals, vecs = np.linalg.eig(m.T)
    v = np.real(vecs[:, np.argmin(np.abs(vals - 1))])
    v = v / v.sum()
    assert np.all(v > 0) and np.allclose(v @ m, v)
    return v


# ---------- simulation of one person
def simulate_person(rng, p0, p1, pi_start, days):
    cum = np.stack([np.cumsum(p0, axis=1), np.cumsum(p1, axis=1)])    # (prompt, from, to)
    state = rng.choice(K, size=days, p=pi_start)
    acts = (rng.random((days, BEEPS_PER_DAY - 1)) < 0.5).astype(np.int64)
    u = rng.random((days, BEEPS_PER_DAY - 1))
    s_from, a_obs, e_to = [], [], []
    for j in range(BEEPS_PER_DAY - 1):
        c = cum[acts[:, j], state]                                     # (days, K)
        nxt = np.minimum((u[:, j][:, None] > c).sum(axis=1), K - 1)
        s_from.append(state)
        a_obs.append(acts[:, j])
        e_to.append(nxt)
        state = nxt
    day = np.repeat(np.arange(days)[:, None], BEEPS_PER_DAY - 1, axis=1)
    # columns are beeps; flatten day-major so each day's transitions are contiguous
    s_from = np.stack(s_from, axis=1).ravel()
    a_obs = np.stack(a_obs, axis=1).ravel()
    e_to = np.stack(e_to, axis=1).ravel()
    return s_from, a_obs, e_to, day.ravel()


# ---------- statistics for many label sets at once
def _counts(labels, onehot):
    """labels (L, n) in {0, 1}; onehot (n, K*K) for the (from, to) pair -> counts (L, 2, K, K)."""
    c1 = labels @ onehot
    c0 = onehot.sum(axis=0)[None, :] - c1
    return np.stack([c0, c1], axis=1).reshape(labels.shape[0], 2, K, K)


def _rows(c):
    n = c.sum(axis=3)                                                  # (L, 2, K)
    with np.errstate(invalid='ignore', divide='ignore'):
        p = c / n[..., None]
    return p, n


def plug_in(labels, onehot, w):
    p, n = _rows(_counts(labels, onehot))
    valid = (n[:, 0] > 0) & (n[:, 1] > 0)                              # (L, K)
    g_s = np.where(valid, np.nan_to_num(np.maximum(p[:, 0], p[:, 1])).sum(axis=2) - 1.0, 0.0)
    return g_s @ w


def cross_fit(labels, onehot, fold):
    est = []
    for f in (0, 1):
        ev, tr = fold == f, fold != f
        p_tr, n_tr = _rows(_counts(labels[:, tr], onehot[tr]))
        both = (n_tr[:, 0] > 0) & (n_tr[:, 1] > 0)                     # (L, K)
        only1 = (n_tr[:, 0] == 0) & (n_tr[:, 1] > 0)
        pick1 = np.where(both[..., None], p_tr[:, 1] > p_tr[:, 0], only1[..., None])  # (L, K, K)
        c_ev = _counts(labels[:, ev], onehot[ev])
        p_ev, n_ev = _rows(c_ev)
        chosen = np.where(pick1, p_ev[:, 1], p_ev[:, 0])               # (L, K, K)
        need1, need0 = pick1.any(axis=2), (~pick1).any(axis=2)         # (L, K)
        ok = (~need1 | (n_ev[:, 1] > 0)) & (~need0 | (n_ev[:, 0] > 0))
        s_val = np.where(ok, np.nan_to_num(chosen).sum(axis=2) - 1.0, 0.0)
        from_counts = onehot[ev].sum(axis=0).reshape(K, K).sum(axis=1)
        est.append(s_val @ (from_counts / from_counts.sum()))
    return (est[0] + est[1]) / 2


# ---------- X2: the vectorized statistics against a direct loop in exact fractions
def reference_stats(s_from, a, e_to, fold):
    def rows(idx):
        n = {(s, x): 0 for s in range(K) for x in (0, 1)}
        c = {(s, x, e): 0 for s in range(K) for x in (0, 1) for e in range(K)}
        for t in idx:
            n[(s_from[t], a[t])] += 1
            c[(s_from[t], a[t], e_to[t])] += 1
        p = {k: (Fr(v, n[k[:2]]) if n[k[:2]] else None) for k, v in c.items()}
        return n, p

    every = range(len(s_from))
    n, p = rows(every)
    g_pi = Fr(0)
    for s in range(K):
        if n[(s, 0)] and n[(s, 1)]:
            w = Fr(sum(1 for t in every if s_from[t] == s), len(s_from))
            g_pi += w * (sum(max(p[(s, 0, e)], p[(s, 1, e)]) for e in range(K)) - 1)
    folds = []
    for f in (0, 1):
        ev = [t for t in every if fold[t] == f]
        tr = [t for t in every if fold[t] != f]
        n_tr, p_tr = rows(tr)
        n_ev, p_ev = rows(ev)
        g = Fr(0)
        for s in range(K):
            if n_tr[(s, 0)] and n_tr[(s, 1)]:
                pick = [1 if p_tr[(s, 1, e)] > p_tr[(s, 0, e)] else 0 for e in range(K)]
            else:
                pick = [1 if n_tr[(s, 1)] else 0] * K
            if all(n_ev[(s, x)] for x in set(pick)):
                w = Fr(sum(1 for t in ev if s_from[t] == s), len(ev))
                g += w * (sum(p_ev[(s, pick[e], e)] for e in range(K)) - 1)
        folds.append(g)
    return g_pi, (folds[0] + folds[1]) / 2


def check_x2(cases=300):
    rng = np.random.default_rng(SEED + 1)                  # separate from the registered streams
    worst = 0.0
    for i in range(cases):
        delta = DELTAS[i % 3]
        days = [2, 3, 4, 10][i % 4]                         # short series give empty cells
        p0, p1 = np.array(B_ROWS, dtype=float), np.array(a_rows(delta), dtype=float)
        s_from, a_obs, e_to, day = simulate_person(rng, p0, p1, stationary((p0 + p1) / 2), days)
        n = s_from.size
        onehot = np.zeros((n, K * K))
        onehot[np.arange(n), s_from * K + e_to] = 1.0
        labels = np.vstack([a_obs[None, :], (rng.random((3, n)) < 0.5).astype(np.int64)])
        v_pi = plug_in(labels.astype(float), onehot, np.bincount(s_from, minlength=K) / n)
        v_cf = cross_fit(labels.astype(float), onehot, day % 2)
        for row in range(labels.shape[0]):
            r_pi, r_cf = reference_stats(s_from.tolist(), labels[row].tolist(), e_to.tolist(),
                                         (day % 2).tolist())
            worst = max(worst, abs(v_pi[row] - float(r_pi)), abs(v_cf[row] - float(r_cf)))
    assert worst < 1e-12, worst
    return cases * 4, worst


# ---------- X3: the simulator draws transitions from the intended rows
def check_x3(persons=500, days=86):
    rng = np.random.default_rng(SEED + 2)                  # separate from the registered streams
    worst = 0.0
    for delta in DELTAS:
        p0, p1 = np.array(B_ROWS, dtype=float), np.array(a_rows(delta), dtype=float)
        counts = np.zeros((2, K, K))
        for _ in range(persons):
            s_from, a_obs, e_to, _ = simulate_person(rng, p0, p1, stationary((p0 + p1) / 2), days)
            np.add.at(counts, (a_obs, s_from, e_to), 1)
        freq = counts / counts.sum(axis=2, keepdims=True)
        worst = max(worst, float(np.abs(freq - np.stack([p0, p1])).max()))
    assert worst < 0.01, worst
    return persons * days * (BEEPS_PER_DAY - 1), worst


def wilson(k, n, z=1.959964):
    p = k / n
    den = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return [round(centre - half, 4), round(centre + half, 4)]


def run_cell(rng, delta, days, persons, redraws):
    p0 = np.array(B_ROWS, dtype=float)
    p1 = np.array(a_rows(delta), dtype=float)
    pi_start = stationary((p0 + p1) / 2)
    g_pi, g_cf, rej_pi, rej_cf = [], [], 0, 0
    min_pi = np.inf
    for _ in range(persons):
        s_from, a_obs, e_to, day = simulate_person(rng, p0, p1, pi_start, days)
        n = s_from.size
        onehot = np.zeros((n, K * K))
        onehot[np.arange(n), s_from * K + e_to] = 1.0
        w = np.bincount(s_from, minlength=K) / n
        labels = np.vstack([a_obs[None, :],
                            (rng.random((redraws, n)) < 0.5).astype(np.int64)]).astype(float)
        t_pi = plug_in(labels, onehot, w)
        t_cf = cross_fit(labels, onehot, day % 2)
        min_pi = min(min_pi, t_pi.min())
        g_pi.append(t_pi[0])
        g_cf.append(t_cf[0])
        rej_pi += (1 + np.sum(t_pi[1:] >= t_pi[0] - TIE_TOL)) / (redraws + 1) <= ALPHA
        rej_cf += (1 + np.sum(t_cf[1:] >= t_cf[0] - TIE_TOL)) / (redraws + 1) <= ALPHA
    g_pi, g_cf, d = np.array(g_pi), np.array(g_cf), float(delta)

    def summ(x):
        return {'mean': round(float(x.mean()), 5), 'sd': round(float(x.std(ddof=1)), 5),
                'se_mean': round(float(x.std(ddof=1) / math.sqrt(x.size)), 5),
                'rmse': round(float(np.sqrt(np.mean((x - d) ** 2))), 5)}
    return {
        'delta': str(delta), 'G_true': d, 'days': days, 'dataset_budget': DATASET[days],
        'transitions_per_person': days * (BEEPS_PER_DAY - 1), 'persons': persons, 'redraws': redraws,
        'start_law': [round(float(v), 6) for v in pi_start],
        'plug_in': summ(g_pi), 'cross_fit': summ(g_cf),
        'share_plug_in_ge_0.15': round(float(np.mean(g_pi >= 0.15)), 4),
        'reject_plug_in': {'rate': round(rej_pi / persons, 4), 'wilson95': wilson(rej_pi, persons)},
        'reject_cross_fit': {'rate': round(rej_cf / persons, 4), 'wilson95': wilson(rej_cf, persons)},
        'min_plug_in_over_all_label_sets': float(min_pi),
    }


def evaluate(cells):
    c = {(r['G_true'], r['days']): r for r in cells}
    pw = lambda d, D, k='reject_plug_in': c[(d, D)][k]['rate']
    out = {}
    out['M1_plug_in_nonnegative'] = all(r['min_plug_in_over_all_label_sets'] >= -1e-12 for r in cells)
    out['M2_cross_fit_null_mean_within_3se'] = all(
        abs(c[(0.0, D)]['cross_fit']['mean']) <= 3 * c[(0.0, D)]['cross_fit']['se_mean'] for D in DAYS)
    out['P1_plug_in_null_mean_ge_0.15_at_D10'] = c[(0.0, 10)]['plug_in']['mean'] >= 0.15
    out['P1_plug_in_null_mean_lt_0.10_at_D86'] = c[(0.0, 86)]['plug_in']['mean'] < 0.10
    out['P2_cross_fit_mean_below_delta_all'] = all(
        c[(d, D)]['cross_fit']['mean'] < d for d in (0.15, 0.30) for D in DAYS)
    out['P3_size_le_0.065_all'] = all(
        pw(0.0, D, k) <= 0.065 for D in DAYS for k in ('reject_plug_in', 'reject_cross_fit'))
    for D in DAYS:
        out[f'P4_plug_in_power_ge_0.80_at_D{D}'] = pw(0.15, D) >= 0.80
    out['P5_plug_in_ge_cross_fit_minus_0.02_all'] = all(
        pw(d, D) >= pw(d, D, 'reject_cross_fit') - 0.02 for d in (0.15, 0.30) for D in DAYS)
    first_pi = next((D for D in DAYS if pw(0.15, D) >= 0.80), None)
    first_cf = next((D for D in DAYS if pw(0.15, D, 'reject_cross_fit') >= 0.80), None)
    if not (out['P3_size_le_0.065_all'] and out['M2_cross_fit_null_mean_within_3se']):
        decision = 'void: P3 or M2 failed; find the bug before concluding anything'
    elif first_pi == 10:
        decision = "row 1: #40's (iii) holds as stated; per-person G testable at 0073 sizes"
    elif first_pi is not None:
        decision = f'row 2: narrow (iii); per-person G testable only from D = {first_pi}'
    elif first_cf is not None:
        decision = f'row 2 via the cross-fit test: narrow (iii); testable only from D = {first_cf}'
    else:
        decision = 'row 3: narrow G to a model-level quantity; not testable at feasible ESM sizes'
    borderline = [D for D in DAYS
                  if c[(0.15, D)]['reject_plug_in']['wilson95'][0] <= 0.80
                  <= c[(0.15, D)]['reject_plug_in']['wilson95'][1]]
    out = {k: bool(v) for k, v in out.items()}             # NumPy bools are not JSON-serializable
    out['decision'] = decision
    out['borderline_D_for_primary_power'] = borderline
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--persons', type=int, default=2000)
    ap.add_argument('--redraws', type=int, default=199)
    ap.add_argument('--json', default=None)
    args = ap.parse_args()
    t0 = time.time()
    assert check_x1()
    x2_sets, x2_worst = check_x2()
    x3_n, x3_worst = check_x3()
    streams = np.random.SeedSequence(SEED).spawn(len(DELTAS) * len(DAYS))
    cells, i = [], 0
    for delta in DELTAS:
        for days in DAYS:
            cells.append(run_cell(np.random.default_rng(streams[i]), delta, days,
                                  args.persons, args.redraws))
            i += 1
    ev = evaluate(cells)
    print('R-007 estimation simulation (synthetic only). X1 exact check: A_delta rows are laws and '
          'G_1(s) = delta in every state, delta = 0, 3/20, 3/10.')
    print(f'X2: vectorized plug-in and cross-fit equal a direct exact-fraction loop on {x2_sets} '
          f'label sets (2 to 10 days, empty cells included); largest difference {x2_worst:.1e}.')
    print(f'X3: pooled simulator frequencies match B and A_delta; {x3_n} transitions per delta, '
          f'largest absolute difference {x3_worst:.4f}.')
    print(f'persons per cell = {args.persons}, redraws = {args.redraws}, seed = {SEED}')
    hdr = (f"{'G':>5} {'D':>3} {'n':>4} | {'PI mean':>7} {'PI sd':>6} {'PI rmse':>7} | "
           f"{'CF mean':>7} {'CF sd':>6} {'CF rmse':>7} | {'PI>=.15':>7} | "
           f"{'power PI [95%]':>22} | {'power CF [95%]':>22}")
    print(hdr)
    print('-' * len(hdr))
    for r in cells:
        pi, cf = r['plug_in'], r['cross_fit']
        rp, rc = r['reject_plug_in'], r['reject_cross_fit']
        print(f"{r['G_true']:>5.2f} {r['days']:>3} {r['transitions_per_person']:>4} | "
              f"{pi['mean']:>7.4f} {pi['sd']:>6.4f} {pi['rmse']:>7.4f} | "
              f"{cf['mean']:>7.4f} {cf['sd']:>6.4f} {cf['rmse']:>7.4f} | "
              f"{r['share_plug_in_ge_0.15']:>7.4f} | "
              f"{rp['rate']:>6.4f} [{rp['wilson95'][0]:.4f}, {rp['wilson95'][1]:.4f}] | "
              f"{rc['rate']:>6.4f} [{rc['wilson95'][0]:.4f}, {rc['wilson95'][1]:.4f}]")
    print('Checks and predictions (as registered):')
    for k, v in ev.items():
        print(f'  {k}: {v}')
    if args.json:
        with open(args.json, 'w') as fh:
            json.dump({'entry': 'R-007', 'seed': SEED, 'python': sys.version.split()[0],
                       'numpy': np.__version__, 'cells': cells, 'evaluation': ev}, fh, indent=1)
            fh.write('\n')
    print(f'elapsed {time.time() - t0:.1f} s', file=sys.stderr)


if __name__ == '__main__':
    main()
