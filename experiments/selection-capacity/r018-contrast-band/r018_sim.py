"""R-018: contrasts against the endpoint gap, at matched false-positive rates.

Preregistered as R-018 in research-log/prediction-register.md, commit bd5422a, before this script was
written; the registration SHA was posted on ER #40 at 2026-12-19 10:10:30 UTC. GPT-6.2's first-ranked step
after R-017. Synthetic worlds only; no human data. NumPy plus the standard library; seeded and
deterministic. Run from the repository root:

    python3 -I experiments/selection-capacity/r018-contrast-band/r018_sim.py \
        --json experiments/selection-capacity/r018-contrast-band/r018_sim.json

Calibration first: the all-tied null (R-007's reversing(0)) at D = 20, 40, 86, 20,000 persons each, on
streams SeedSequence([20261219, 3]).spawn(3), draws SeedSequence([20261219, 4]).spawn(3). They set, per D,
  tau_D  so that T shows a choice for exactly as many calibration persons as G51 (R-017's J2) does;
  j_D    the largest rectangle level j at which G shows a choice for no more calibration persons than K51.
Then 18 scoring cells (10,000 persons): R-007's reversing(3/10) and (1/10), near-tie, O3, the all-tied null
and a new dynamics null (every policy spends exactly 1/3 of the time in F), at D = 20, 40, 86, on streams
SeedSequence(20261219).spawn(18), draws SeedSequence([20261219, 1]).spawn(18). Per person, R-014's posterior
(Dirichlet(N + 1/2) rows, B = 1,000 joint draws; R-017's script imported unchanged) and four choice tests:
  G51  R-017's J2: k' = 51st smallest two-sided min rank over policies; shows when max l > min u;
  K51  joint-draw contrast band over the 28 differences: k = 51st smallest two-sided min rank over the
       differences; shows when some difference's interval excludes 0;
  T    max_c |mean_c| / sd_c over the differences' draws; shows when T > tau_D;
  Gm   the rectangle gap at level j_D (k' = the j_D-th smallest two-sided min rank over policies).
Matched comparisons: (a) T against G51; (b) K51 against Gm; exact two-sided McNemar on discordant persons.

--smoke runs check C1 and the pipeline (with checks C3 and C4) on one 20-person non-registered cell per
world, with arbitrary tau and j, and prints no rates.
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
from itertools import combinations

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PARENT = os.path.dirname(HERE)
R017 = os.path.join(PARENT, 'r017-joint-ends')
sys.path.insert(0, R017)
sys.dont_write_bytecode = True                              # leave no __pycache__ in the repository
with contextlib.redirect_stdout(io.StringIO()):
    import r017_sim as r17                                  # noqa: E402  R-017, unchanged
r16, r15, s14, s13 = r17.r16, r17.r15, r17.s14, r17.s13
r7, r11, pe = r17.r7, r17.r11, r17.pe

NPOL = r17.NPOL
POLICIES = r17.POLICIES
B = r17.B
BLOCK = 250
SEED = 20261219
PERSONS, CAL_PERSONS = 10000, 20000
DAYS = r17.DAYS
J_NOM = 51                   # the 51st smallest two-sided min rank: at least 950 draws inside
P_SIG = 0.05
FP_K_CAP, FP_T_CAP = 0.075, 0.005

DYN_ROWS = ([[Fr(1, 2), Fr(3, 10), Fr(1, 5)], [Fr(3, 10), Fr(1, 2), Fr(1, 5)], [Fr(1, 5), Fr(1, 5), Fr(3, 5)]],
            [[Fr(1, 5), Fr(3, 5), Fr(1, 5)], [Fr(3, 5), Fr(1, 5), Fr(1, 5)], [Fr(7, 20), Fr(1, 20), Fr(3, 5)]])
W17 = {(w[0], w[1]): w for w in r17.WORLDS}
WORLDS = [W17[('R007-rev', '3/10')], W17[('R007-rev', '1/10')], W17[('near-tie', '1/20')], W17[('O3', '-')],
          W17[('null', '0')], ('dyn-null', '1/3', DYN_ROWS)]
CELLS = [(w, D) for w in WORLDS for D in DAYS]              # 18 scoring cells, registered order
NULL_WORLD = W17[('null', '0')]
NULLS = ('null', 'dyn-null')
PAIRS = list(combinations(range(NPOL), 2))                  # 28 unordered pairs, earlier minus later
IA = np.array([a for a, _ in PAIRS])
IB = np.array([b for _, b in PAIRS])
TESTS = ('G51', 'K51', 'T', 'Gm')


def sha(path):
    with open(path, 'rb') as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def exact(rows):
    """Exact values (Fractions) of the 8 policies, then exact U, L, W and the 28 contrasts as floats."""
    v = [pe.occupancy(rows[0], rows[1], pol) for pol in POLICIES]
    U, L = max(v), min(v)
    return float(U), float(L), float(U - L), np.array([float(v[a] - v[b]) for a, b in PAIRS])


def mcnemar(b, c):
    """Exact two-sided McNemar p from the discordant counts b and c."""
    n = b + c
    if n == 0:
        return 1.0
    tail = sum(math.comb(n, i) for i in range(min(b, c) + 1))
    return min(1.0, 2 * tail / 2 ** n)


def wilson(k, n):
    return s14.wilson(int(k), int(n))


# ---------- code check C1
def check_c1():
    c1 = r17.check_c1()                                     # R-017's C1, rerun (R-015's C1 within it)
    v = [pe.occupancy(DYN_ROWS[0], DYN_ROWS[1], pol) for pol in POLICIES]
    assert all(x == Fr(1, 3) for x in v), v
    for row in DYN_ROWS[0] + DYN_ROWS[1]:
        assert sum(row) == 1 and min(row) > 0
    R = np.stack([s13.floats(DYN_ROWS[0]), s13.floats(DYN_ROWS[1])])
    worst_dyn = float(np.max(np.abs(s14.policy_occ(R) - 1 / 3)))
    assert worst_dyn <= 1e-12, worst_dyn
    assert len(PAIRS) == 28 and len(set(PAIRS)) == 28 and all(a < b for a, b in PAIRS)
    occ = np.random.default_rng([5, 0]).random((3, 7, NPOL))
    assert np.array_equal(occ[..., IA] - occ[..., IB], -(occ[..., IB] - occ[..., IA]))
    return c1, worst_dyn


# ---------- the four tests for one block of persons
def ranks_sorted(x):
    order = np.argsort(x, axis=1)
    rank = np.empty_like(order)
    np.put_along_axis(rank, order, np.arange(1, B + 1)[None, :, None], axis=1)  # 1 = smallest, per column
    return rank, np.take_along_axis(x, order, axis=1)


def block_tests(occ, vc, tau, j_m, null_world, check_j2=False):
    """occ (n, B, 8) draws; vc (28,) true contrasts; tau, j_m matched levels (None in calibration)."""
    n, nb, npol = occ.shape
    assert nb == B and npol == NPOL
    ar = np.arange(n)
    out = {}
    # ----- G family: the all-policy rectangle at level j
    rank8, srt8 = ranks_sorted(occ)
    m2 = np.minimum(rank8, B + 1 - rank8).min(axis=-1)                       # (n, B)
    m2s = np.sort(m2, axis=1)
    kk = np.arange(1, B // 2 + 1)
    showk = srt8[:, kk - 1, :].max(axis=-1) > srt8[:, B - kk, :].min(axis=-1)  # (n, 500), monotone in k'
    assert np.all(np.diff(showk.astype(np.int8), axis=1) >= 0)
    kstar = np.where(showk.any(axis=1), showk.argmax(axis=1) + 1, B + 1)
    jstar_g = (m2 < kstar[:, None]).sum(axis=1) + 1
    out['jstar_G'] = jstar_g

    def g_at(j):
        kj = m2s[:, j - 1]
        lg, ug = srt8[ar, kj - 1, :], srt8[ar, B - kj, :]
        show = lg.max(axis=-1) > ug.min(axis=-1)
        assert np.array_equal(show, jstar_g <= j), 'C3: G closed form'
        return show, np.maximum(0.0, lg.max(axis=-1) - ug.min(axis=-1)), lg, ug

    out['show_G51'], out['wl_G51'], lg51, ug51 = g_at(J_NOM)
    c3_j2 = None
    if check_j2:                                                              # C3: G51 equals R-017's J2
        j2 = r17.block_joint(occ)[0]['J2']
        c3_j2 = all(np.array_equal(a, b) for a, b in zip(
            j2, (lg51.max(axis=-1), ug51.max(axis=-1), lg51.min(axis=-1), ug51.min(axis=-1))))
        assert c3_j2, 'C3: G51 differs from R-017\'s J2'
    if j_m is not None:
        out['show_Gm'], out['wl_Gm'], _, _ = g_at(j_m)
    # ----- K family: the joint-draw band over the 28 differences
    d = occ[..., IA] - occ[..., IB]                                           # (n, B, 28)
    rankd, srtd = ranks_sorted(d)
    md = np.minimum(rankd, B + 1 - rankd).min(axis=-1)                       # (n, B)
    mds = np.sort(md, axis=1)
    k = mds[:, J_NOM - 1]
    assert np.all((k >= 1) & (k <= 26)), 'C3: k out of range'
    lo, up = srtd[ar, k - 1, :], srtd[ar, B - k, :]                          # (n, 28)
    lo2, up2 = srtd[ar, k, :], srtd[ar, B - k - 1, :]                        # the next narrower band
    inside = lambda a, b: np.sum(np.all((d >= a[:, None, :]) & (d <= b[:, None, :]), axis=-1), axis=1)  # noqa: E731
    assert np.all(inside(lo, up) >= 950) and np.all(inside(lo2, up2) < 950), 'C3: K51 band counts'
    show_k = np.any((lo > 0) | (up < 0), axis=-1)
    z = np.minimum((d <= 0).sum(axis=1), (d >= 0).sum(axis=1)).min(axis=-1)
    jstar_k = (md <= z[:, None]).sum(axis=1) + 1
    assert np.array_equal(show_k, jstar_k <= J_NOM), 'C3: K closed form'
    out['jstar_K'], out['k'] = jstar_k, k
    out['show_K51'] = show_k
    out['wl_K51'] = np.maximum(0.0, np.maximum(lo.max(axis=-1), (-up).max(axis=-1)))
    out['cov_K51'] = np.all((lo <= vc) & (vc <= up), axis=-1)
    # ----- T: studentized differences
    mean, sd = d.mean(axis=1), d.std(axis=1, ddof=1)
    out['Tstat'] = (np.abs(mean) / sd).max(axis=-1)
    if tau is not None:
        out['show_T'] = out['Tstat'] > tau
        out['wl_T'] = np.maximum(0.0, (np.abs(mean) - tau * sd).max(axis=-1))
        out['cov_T'] = np.all(np.abs(mean - vc) / sd <= tau, axis=-1)       # same arithmetic as T when vc = 0
    if null_world:                                                            # C4
        assert np.array_equal(out['show_K51'], ~out['cov_K51']), 'C4: K51'
        if tau is not None:
            assert np.array_equal(out['show_T'], ~out['cov_T']), 'C4: T'
    return out, c3_j2


def run_people(N, rows, rng, prior, tau, j_m, null_world, block=BLOCK):
    persons = N.shape[0]
    _, _, _, vc = exact(rows)
    parts = []
    for b0 in range(0, persons, block):
        sl = slice(b0, min(b0 + block, persons))
        R = s14.draws(rng, N[sl] + prior, B)
        assert float(np.max(np.abs(R.sum(axis=-1) - 1))) <= 1e-12
        res, _ = block_tests(s14.policy_occ(R), vc, tau, j_m, null_world, check_j2=(b0 == 0))
        parts.append(res)
    return {key: np.concatenate([p[key] for p in parts]) for key in parts[0]}


def summarize(res, rows):
    U, L, W, _ = exact(rows)
    n = res['show_G51'].size
    out = {}
    for e in TESTS:
        show, wl = res['show_' + e], res['wl_' + e]
        out[e] = {'shows_choice': float(show.mean()), 'shows_wilson95': wilson(show.sum(), n),
                  'W_lower_mean': float(wl.mean()), 'W_lower_valid': float(np.mean(wl <= W))}
        if e in ('K51', 'T'):
            out[e]['band_coverage'] = float(res['cov_' + e].mean())
    comps = {}
    for lab, (x, y) in (('a', ('T', 'G51')), ('b', ('K51', 'Gm'))):
        sx, sy = res['show_' + x], res['show_' + y]
        b, c = int(np.sum(sx & ~sy)), int(np.sum(~sx & sy))
        p = mcnemar(b, c)
        cls = 'more' if (b > c and p < P_SIG) else ('fewer' if (c > b and p < P_SIG) else 'none')
        comps[lab] = {'first': x, 'second': y, 'only_first': b, 'only_second': c, 'p': p, 'class': cls}
    out['comparisons'] = comps
    out['k'] = {'mean': float(res['k'].mean()), 'min': int(res['k'].min()), 'max': int(res['k'].max())}
    return out


def calibrate(seq_data, seq_draws, persons=CAL_PERSONS, block=BLOCK):
    name, dlab, rows = NULL_WORLD
    S = s14.support_of(rows)
    cal = {}
    for i, D in enumerate(DAYS):
        N = r17.simulate(rows, D, seq_data[i], persons=persons)
        res = run_people(N, rows, np.random.default_rng(seq_draws[i]), 0.5 * np.ones_like(S), None, None, True,
                         block=block)
        n_g = int(np.sum(res['jstar_G'] <= J_NOM))
        n_k = int(np.sum(res['jstar_K'] <= J_NOM))
        tdesc = np.sort(res['Tstat'])[::-1]
        tau = float(tdesc[n_g])
        assert int(np.sum(res['Tstat'] > tau)) == n_g
        cnt = np.searchsorted(np.sort(res['jstar_G']), np.arange(1, B + 1), side='right')  # #{j* <= j}
        ok = np.nonzero(cnt <= n_k)[0]                      # cnt is nondecreasing, so this is 1..j_D
        assert ok.size and np.array_equal(ok, np.arange(ok.size)), 'no matched rectangle level'
        j_m = int(ok[-1] + 1)
        cal[D] = {'persons': persons, 'G51_count': n_g, 'K51_count': n_k, 'tau': tau, 'j_m': j_m,
                  'Gm_count': int(cnt[j_m - 1]), 'k_mean': float(res['k'].mean())}
    return cal


def evaluate(cells):
    def c(world, d, D):
        return next(x for x in cells if x['world'] == world and x['d'] == d and x['days'] == D)['scores']
    rev3, rev1, nt, o3 = ('R007-rev', '3/10'), ('R007-rev', '1/10'), ('near-tie', '1/20'), ('O3', '-')
    null, dyn = ('null', '0'), ('dyn-null', '1/3')
    fp = lambda w, D, e: c(*w, D)[e]['shows_choice']                   # noqa: E731
    cls = lambda w, D, lab: c(*w, D)['comparisons'][lab]['class']      # noqa: E731
    dec = [(w, D) for w in (rev3, rev1, nt, o3) for D in DAYS]
    nonnull = dec
    preds = {
        'P1': all(fp(null, D, 'K51') <= FP_K_CAP for D in DAYS),
        'P2': all(fp(dyn, D, 'K51') <= FP_K_CAP for D in DAYS),
        'P3': all(fp(w, D, 'T') <= FP_T_CAP for w in (null, dyn) for D in DAYS),
        'P4': all(cls(o3, D, 'a') == 'more' for D in (40, 86)),
        'P5': all(cls(rev3, D, 'a') == 'more' for D in (40, 86)),
        'P6': all(cls(nt, D, 'a') != 'more' for D in DAYS),
        'P7': all(cls(o3, D, 'b') == 'more' for D in (40, 86)),
        'P8': all(cls(nt, D, 'b') != 'more' for D in DAYS),
        'P9': all(c(*w, D)[e]['W_lower_valid'] >= 0.95 for w, D in nonnull for e in ('G51', 'K51', 'T')),
        'P10': all(fp(null, D, 'G51') <= FP_T_CAP for D in DAYS),
    }

    def row_of(labs):
        classes = [cls(w, D, lab) for w, D in dec for lab in labs]
        more, fewer = 'more' in classes, 'fewer' in classes
        return 1 if (more and not fewer) else 2 if (more and fewer) else 3 if fewer else 4
    lab = lambda w, D: f'{w[0]} {w[1]} D={D}'                           # noqa: E731
    classes = {f'{lab(w, D)} ({x})': cls(w, D, x) for w, D in dec for x in ('a', 'b')}
    row = 5 if not preds['P3'] else row_of(('a', 'b'))
    return {'predictions': preds, 'row': row, 'row_rows1to4_from_a_and_b': row_of(('a', 'b')),
            'row_from_b_alone': row_of(('b',)), 'classes': classes,
            'T_fp_over_cap_cells': [lab(w, D) for w in (null, dyn) for D in DAYS if fp(w, D, 'T') > FP_T_CAP]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--json')
    ap.add_argument('--smoke', action='store_true')
    args = ap.parse_args()
    t0 = time.time()
    print('R-018: contrasts against the endpoint gap at matched false-positive rates. Synthetic worlds only; '
          'no human data.')
    print(f'python {sys.version.split()[0]}, numpy {np.__version__}')
    hashes = {'r017_sim.py': sha(os.path.join(R017, 'r017_sim.py')),
              'r016_sim.py': sha(os.path.join(PARENT, 'r016-screened-band', 'r016_sim.py')),
              'r015_sim.py': sha(os.path.join(PARENT, 'r015-max-aware-interval', 'r015_sim.py')),
              'r014_sim.py': sha(os.path.join(PARENT, 'r014-endpoint-uncertainty', 'r014_sim.py')),
              'r013_sim.py': sha(os.path.join(PARENT, 'r013-plug-in-regret', 'r013_sim.py')),
              'prereg_exact.py': sha(os.path.join(PARENT, 'r013-plug-in-regret', 'prereg_exact.py')),
              'r011_sim.py': sha(os.path.join(PARENT, 'r011-long-run', 'r011_sim.py')),
              'estimation_sim.py': sha(os.path.join(PARENT, 'estimation_sim.py'))}
    for key, v in hashes.items():
        print(f'  sha256 {key}: {v}')
    (c1r, c1e, c1n, c1z), c1d = check_c1()
    print(f'C1 R-017 C1 rerun: {c1r:.2e}, {c1e:.2e}, {c1n:.2e}, null {c1z:.2e}; dynamics null: all 8 exact values '
          f'1/3, floats within {c1d:.2e}; 28 pairs, antisymmetric differences')
    if args.smoke:
        for wi, (name, dlab, rows) in enumerate(WORLDS):
            N = r17.simulate(rows, 20, np.random.SeedSequence([4, wi]), persons=20)
            S = s14.support_of(rows)
            res = run_people(N, rows, np.random.default_rng([4, 10 + wi]), 0.5 * np.ones_like(S), 3.0, 100,
                             name in NULLS, block=7)
            summarize(res, rows)
        calibrate(np.random.SeedSequence([4, 30]).spawn(3), np.random.SeedSequence([4, 31]).spawn(3), persons=20,
                  block=7)
        print('smoke: one 20-person non-registered cell per world, and a 20-person calibration pass, ran with '
              'checks C3 and C4; no rates printed')
        return
    cal = calibrate(np.random.SeedSequence([SEED, 3]).spawn(3), np.random.SeedSequence([SEED, 4]).spawn(3))
    print(f'calibration done ({time.time() - t0:.0f} s)', flush=True)
    for D in DAYS:
        x = cal[D]
        print(f"  D={D:2d}: of {x['persons']} all-tied-null persons, G51 showed a choice for {x['G51_count']}, K51 for "
              f"{x['K51_count']}; tau_D = {x['tau']:.4f}; j_D = {x['j_m']} (Gm {x['Gm_count']}); mean k {x['k_mean']:.2f}")
    seq_data = np.random.SeedSequence(SEED).spawn(len(CELLS))
    seq_main = np.random.SeedSequence([SEED, 1]).spawn(len(CELLS))
    cells, c2_worst = [], 0.0
    for i, ((name, dlab, rows), D) in enumerate(CELLS):
        N = r17.simulate(rows, D, seq_data[i])
        S = s14.support_of(rows)
        assert np.all(N[:, S == 0] == 0), 'a structurally impossible transition occurred'
        if D == 86:
            c2_worst = max(c2_worst, s13.check_c4(N, rows))
        res = run_people(N, rows, np.random.default_rng(seq_main[i]), 0.5 * np.ones_like(S), cal[D]['tau'],
                         cal[D]['j_m'], name in NULLS)
        U, L, W, _ = exact(rows)
        cells.append({'world': name, 'd': dlab, 'days': D, 'persons': int(N.shape[0]), 'U': U, 'L': L, 'W': W,
                      'scores': summarize(res, rows)})
        print(f'  cell {i + 1:2d}/18 {name} {dlab} D={D} done ({time.time() - t0:.0f} s)', flush=True)
    assert c2_worst <= 5, c2_worst
    print(f'C2 D=86 pooled transition frequencies vs true rows: max |z| = {c2_worst:.2f} (bound 5); '
          'no impossible transition in any cell')
    print('C3 K51 band counts and maximality, 1 <= k <= 26, and the closed forms for G and K held for every person; '
          'G51 equals R-017\'s J2 in the first block of every cell. C4 in both nulls, K51 and T showed a choice '
          'exactly when their bands missed, for every person')
    print(f'\nResults ({PERSONS} persons per cell, B = {B}). Share shown a choice (in a null world, the '
          'false-positive rate):')
    print(f"{'world':>16} {'D':>3} {'W':>6} | " + ' '.join(f'{e:>7}' for e in TESTS))
    for x in cells:
        r = x['scores']
        print(f"{x['world'] + ' ' + x['d']:>16} {x['days']:>3} {x['W']:6.4f} | "
              + ' '.join(f"{r[e]['shows_choice']:7.4f}" for e in TESTS))
    print('\nMatched comparisons: (a) T vs G51, (b) K51 vs Gm: only-first / only-second, exact McNemar p, class')
    for x in cells:
        r = x['scores']['comparisons']
        print(f"{x['world'] + ' ' + x['d']:>16} {x['days']:>3} | " + ' | '.join(
            f"({lab}) {r[lab]['only_first']:5d} / {r[lab]['only_second']:5d} p={r[lab]['p']:.2g} {r[lab]['class']}"
            for lab in ('a', 'b')))
    print('\nMean lower bound for W (share at or below W):')
    for x in cells:
        r = x['scores']
        print(f"{x['world'] + ' ' + x['d']:>16} {x['days']:>3} | " + ' '.join(
            f"{e} {r[e]['W_lower_mean']:.4f} ({r[e]['W_lower_valid']:.4f})" for e in TESTS))
    print('\nBand coverage of all 56 ordered contrasts (K51, T); K51\'s k (mean [min, max]):')
    for x in cells:
        r = x['scores']
        print(f"{x['world'] + ' ' + x['d']:>16} {x['days']:>3} | K51 {r['K51']['band_coverage']:.4f}  "
              f"T {r['T']['band_coverage']:.4f} | k {r['k']['mean']:.2f} [{r['k']['min']},{r['k']['max']}]")
    ev = evaluate(cells)
    print('\nPredictions: ' + ', '.join(f"{k} {'held' if v else 'failed'}" for k, v in ev['predictions'].items()))
    print(f"Decision: row {ev['row']} (rows 1-4 from (a) and (b): {ev['row_rows1to4_from_a_and_b']}; from (b) alone: "
          f"{ev['row_from_b_alone']}). T over the {FP_T_CAP} cap: {', '.join(ev['T_fp_over_cap_cells']) or 'none'}")
    print('Classes: ' + '; '.join(f'{k} {v}' for k, v in ev['classes'].items()))
    print(f'Elapsed {time.time() - t0:.1f} s')
    if args.json:
        doc = {'entry': 'R-018', 'seed': SEED, 'draws': B, 'python': sys.version.split()[0],
               'numpy': np.__version__, 'sha256': hashes,
               'checks': {'C1_random': c1r, 'C1_exact': c1e, 'C1_near_tie': c1n, 'C1_null': c1z,
                          'C1_dynamics_null': c1d, 'C2_max_z': c2_worst, 'C3': True, 'C4': True},
               'calibration': {str(D): cal[D] for D in DAYS}, 'cells': cells, 'evaluation': ev}
        with open(args.json, 'w') as fh:
            json.dump(doc, fh, indent=1)
            fh.write('\n')


if __name__ == '__main__':
    main()
