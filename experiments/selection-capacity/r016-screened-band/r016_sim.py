"""R-016: a lower band over a screened set of plausible maximizers, for the top of a person's capacity.

Preregistered as R-016 in research-log/prediction-register.md, commit 419a9af, before this script was
written; the registration SHA was posted on ER #40 at 2026-12-17 10:09:28 UTC. GPT-6.2's first-ranked
follow-up to R-015. Synthetic worlds only; no human data. NumPy plus the standard library; seeded and
deterministic. Run from the repository root:

    python3 -I experiments/selection-capacity/r016-screened-band/r016_sim.py \
        --json experiments/selection-capacity/r016-screened-band/r016_sim.json

Fresh data: R-015's six worlds x D = 20, 40, 86 (18 cells, 10,000 persons), simulated by R-015's own
simulate() on streams SeedSequence(20261217).spawn(18). Per person, R-014's posterior: Dirichlet(N + 1/2)
rows, B = 1,000 joint draws, each draw's long-run time in F for the 8 policies (R-015's script imported
unchanged, and through it R-014's and R-013's). Intervals for U = max over policies, all from the same draws;
M2-M4 share the full upper projection (max over the 8 policies of each one's 0.975 quantile):
  M0  R-014's: 0.025 / 0.975 quantiles of each draw's max (the width reference);
  M2  R-015's: lower = max over all 8 of each policy's k-th smallest draw, k = 26th smallest of min rank;
  M3  naive screen: S3 = policies that are the max in >= 10 of 1,000 draws; k3 = 26th smallest of the
      min rank over S3; lower = max over S3 of each policy's k3-th smallest draw;
  M4  two-step screen: S4 = policies that are the max in >= 3 of 1,000 draws (nominal screening error
      0.005); k4 = 21st smallest of the min rank over S4 (band level 0.02); lower = max over S4.
O3 is reported only, under the registered prior and R-014's oracle prior (draws SeedSequence([20261217, 2])).

--smoke runs check C1 and the pipeline (with checks C3 and C4) on one 20-person non-registered cell per
world, and prints no rates.
"""
import argparse
import contextlib
import hashlib
import io
import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PARENT = os.path.dirname(HERE)
R015 = os.path.join(PARENT, 'r015-max-aware-interval')
sys.path.insert(0, R015)
sys.dont_write_bytecode = True                              # leave no __pycache__ in the repository
with contextlib.redirect_stdout(io.StringIO()):
    import r015_sim as r15                                  # noqa: E402  R-015, unchanged
s14, s13 = r15.s14, r15.s13

NPOL = r15.NPOL
SEED = 20261217
PERSONS = 10000
B = r15.B
BLOCK = 250
CELLS = r15.CELLS                                           # R-015's 18 cells, registered order
DAYS = r15.DAYS
MIN3, POS3 = 10, 25         # M3: the max in >= 10 of 1,000 draws (1%); 26th smallest min rank
MIN4, POS4 = 3, 20          # M4: the max in >= 3 of 1,000 draws; 21st smallest min rank (level 0.02)
CAL, LOWER_TAIL, WIDTH_CAP = 0.925, 0.0375, 1.15
METHODS = ('M0', 'M2', 'M3', 'M4')
EXACT_TIE = ('split', 'sticky-rev', 'R007-rev')


def sha(path):
    with open(path, 'rb') as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def screened(srt, rank, mask, pos):
    """Lower band over the policies in mask (n, 8): -> lower (n,), k (n,), per-policy bounds (n, 8)."""
    n = rank.shape[0]
    m = np.where(mask[:, None, :], rank, B + 1).min(axis=-1)                      # (n, B)
    k = np.sort(m, axis=1)[:, pos]
    lk = srt[np.arange(n), k - 1, :]                                               # k-th smallest
    return np.where(mask, lk, -np.inf).max(axis=-1), k, lk


def band_count(occ, bounds, mask):
    """Draws in which every policy in mask is at or above its bound, per person."""
    ok = (occ >= bounds[:, None, :]) | ~mask[:, None, :]
    return np.sum(np.all(ok, axis=-1), axis=1)


def block_intervals(occ, true_max):
    """occ (n, B, 8) posterior draws; true_max (8,) bool -> intervals, diagnostics, check results."""
    n, nb, npol = occ.shape
    assert nb == B and npol == NPOL
    ar = np.arange(n)
    q = np.quantile(occ.max(axis=-1), (0.025, 0.975), axis=1)
    up = np.quantile(occ, 0.975, axis=1).max(axis=-1)
    order = np.argsort(occ, axis=1)
    rank = np.empty_like(order)
    np.put_along_axis(rank, order, np.arange(1, B + 1)[None, :, None], axis=1)   # 1 = smallest, per policy
    srt = np.take_along_axis(occ, order, axis=1)
    allm = np.ones((n, NPOL), dtype=bool)
    lo2, k2, lk2 = screened(srt, rank, allm, POS3)
    amax = occ.argmax(axis=-1)
    nmax = np.stack([np.sum(amax == j, axis=1) for j in range(NPOL)], axis=1)     # (n, 8)
    s3, s4 = nmax >= MIN3, nmax >= MIN4
    lo3, k3, lk3 = screened(srt, rank, s3, POS3)
    lo4, k4, lk4 = screened(srt, rank, s4, POS4)
    out = {'M0': (q[0], q[1]), 'M2': (lo2, up), 'M3': (lo3, up), 'M4': (lo4, up)}
    # ---- check C3, computed from values, not ranks
    c3 = True
    for mask, k, lk, need in ((allm, k2, lk2, B - POS3), (s3, k3, lk3, B - POS3), (s4, k4, lk4, B - POS4)):
        nxt = srt[ar, np.minimum(k, B - 1), :]
        c3 &= bool(np.all(band_count(occ, lk, mask) >= need) and np.all(band_count(occ, nxt, mask) < need))
    c3 &= bool(np.all((k2 >= 4) & (k2 <= 26)))
    # ---- check C4
    binding = np.argmax(lk2, axis=-1)                                              # policy setting M2's lower
    c4 = bool(np.all(k3 >= k2) and np.all(~s3 | s4)
              and np.all((~s3[ar, binding]) | (lo3 >= lo2)))
    diag = {'k2': k2, 'k3': k3, 'k4': k4, 'size3': s3.sum(axis=1), 'size4': s4.sum(axis=1),
            'drop3': np.any(~s3[:, true_max], axis=1), 'drop4': np.any(~s4[:, true_max], axis=1)}
    Ud = occ.max(axis=-1)
    for e, (a, b) in out.items():
        diag['content_' + e] = np.mean((Ud >= a[:, None]) & (Ud <= b[:, None]), axis=1)
    return out, diag, c3, c4


def run_cell(N, rows, rng, prior, block=BLOCK, check_support=None):
    persons = N.shape[0]
    tv = r15.true_values(rows)
    U, width = tv.max(), tv.max() - tv.min()
    true_max = tv >= U - 1e-12
    lo = {e: np.empty(persons) for e in METHODS}
    hi = {e: np.empty(persons) for e in METHODS}
    diag = {}
    c3_all, c4_all = True, True
    for b0 in range(0, persons, block):
        sl = slice(b0, min(b0 + block, persons))
        R = s14.draws(rng, N[sl] + prior, B)
        assert float(np.max(np.abs(R.sum(axis=-1) - 1))) <= 1e-12
        if check_support is not None:
            assert np.all(R[:, :, check_support == 0] == 0), 'oracle draw off the support'
        res, d, c3, c4 = block_intervals(s14.policy_occ(R), true_max)
        for e, (a, b) in res.items():
            lo[e][sl], hi[e][sl] = a, b
        for key, v in d.items():
            diag.setdefault(key, []).append(v)
        c3_all &= c3
        c4_all &= c4
    assert c3_all, 'C3 failed'
    assert c4_all, 'C4 failed'
    assert np.array_equal(hi['M2'], hi['M3']) and np.array_equal(hi['M2'], hi['M4']), 'C4 failed (upper)'
    diag = {key: np.concatenate(v) for key, v in diag.items()}
    out = {}
    for e in METHODS:
        sc = s14.interval_scores(lo[e], hi[e], np.full(persons, U), width)
        sc['over_M0_length'] = float(np.mean(hi[e] - lo[e]) / np.mean(hi['M0'] - lo['M0']))
        c = diag['content_' + e]
        sc['posterior_content_mean'] = float(c.mean())
        sc['posterior_content_below_095'] = float(np.mean(c < 0.95))
        out[e] = sc
    for e, kk, size, drop in (('M2', 'k2', None, None), ('M3', 'k3', 'size3', 'drop3'), ('M4', 'k4', 'size4', 'drop4')):
        out[e]['k'] = {'mean': float(diag[kk].mean()), 'min': int(diag[kk].min()), 'max': int(diag[kk].max())}
        if size:
            out[e]['screen_size_mean'] = float(diag[size].mean())
            out[e]['screen_size_share_le2'] = float(np.mean(diag[size] <= 2))
            out[e]['screen_drops_true_max'] = float(diag[drop].mean())
    for e in ('M3', 'M4'):
        out[e]['share_shorter_than_M2'] = float(np.mean(lo[e] > lo['M2']))
        out[e]['share_longer_than_M2'] = float(np.mean(lo[e] < lo['M2']))
    out['true_maximizers'] = [int(j) for j in np.flatnonzero(true_max)]
    return out


def evaluate(cells):
    def c(world, d, D, col='registered'):
        return next(x for x in cells if x['world'] == world and x['d'] == d and x['days'] == D)[col]

    dec = [(x['world'], x['d'], x['days']) for x in cells if x['world'] != 'O3']
    assert len(dec) == 15
    calib = lambda m, key: c(*key)[m]['coverage'] >= CAL and c(*key)[m]['miss_above'] <= LOWER_TAIL  # noqa: E731
    shorter = lambda a, b, key: c(*key)[a]['mean_length'] < c(*key)[b]['mean_length']                  # noqa: E731
    ratio = lambda m, key: c(*key)[m]['over_M0_length']                                                 # noqa: E731
    exact = [key for key in dec if key[0] in EXACT_TIE]
    assert len(exact) == 12
    preds = {
        'P1': all(calib('M2', k) for k in dec) and all(ratio('M2', k) > WIDTH_CAP for k in dec),
        'P2': all(shorter('M3', 'M2', k) for k in dec),
        'P3': all(calib('M3', k) for k in dec),
        'P4': any(c(*k)['M3']['screen_drops_true_max'] > 0.005 for k in exact),
        'P5': all(c(*k)['M4']['screen_drops_true_max'] <= 0.0075 for k in dec),
        'P6a': all(shorter('M4', 'M2', ('split', '7/10', D)) for D in DAYS),
        'P6b': not shorter('M4', 'M2', ('R007-rev', '1/10', 20)),
        'P7': any(ratio('M4', k) <= WIDTH_CAP for k in dec),
    }
    m4_uncal = [f'{w} {d} D={D}' for w, d, D in dec if not calib('M4', (w, d, D))]
    m4_shorter = [f'{w} {d} D={D}' for w, d, D in dec if shorter('M4', 'M2', (w, d, D))]
    m4_over_cap = [f'{w} {d} D={D}' for w, d, D in dec if ratio('M4', (w, d, D)) > WIDTH_CAP]
    if m4_uncal:
        row = 4
    elif not m4_over_cap:
        row = 1
    elif len(m4_shorter) >= 8:
        row = 2
    else:
        row = 3
    return {'predictions': preds, 'row': row, 'M4_uncalibrated_cells': m4_uncal,
            'M4_shorter_than_M2_cells': m4_shorter, 'M4_over_cap_cells': m4_over_cap}


def fmt(r):
    return f"{r['coverage']:.3f} ({r['miss_above']:.3f}/{r['miss_below']:.3f})"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--json')
    ap.add_argument('--smoke', action='store_true')
    args = ap.parse_args()
    t0 = time.time()
    print('R-016: a lower band over a screened set of plausible maximizers. Synthetic worlds only; no human data.')
    print(f'python {sys.version.split()[0]}, numpy {np.__version__}')
    hashes = {'r015_sim.py': sha(os.path.join(R015, 'r015_sim.py')),
              'r014_sim.py': sha(os.path.join(PARENT, 'r014-endpoint-uncertainty', 'r014_sim.py')),
              'r013_sim.py': sha(os.path.join(PARENT, 'r013-plug-in-regret', 'r013_sim.py')),
              'prereg_exact.py': sha(os.path.join(PARENT, 'r013-plug-in-regret', 'prereg_exact.py')),
              'r011_sim.py': sha(os.path.join(PARENT, 'r011-long-run', 'r011_sim.py')),
              'estimation_sim.py': sha(os.path.join(PARENT, 'estimation_sim.py'))}
    for k, v in hashes.items():
        print(f'  sha256 {k}: {v}')
    c1r, c1e, c1n = r15.check_c1()
    print(f'C1 R-015 C1 rerun: {c1r:.2e} (random kernels), {c1e:.2e} (exact, five worlds), {c1n:.2e} (near-tie)')
    if args.smoke:
        for wi, (name, dlab, rows) in enumerate(r15.WORLDS):
            N = r15.simulate(wi * 3, persons=20, seed_seq=np.random.SeedSequence([2, wi]))
            S = s14.support_of(rows)
            out = run_cell(N, rows, np.random.default_rng([2, 10 + wi]), 0.5 * np.ones_like(S), block=7)
            assert set(METHODS) <= set(out)
            if name == 'O3':
                run_cell(N, rows, np.random.default_rng([2, 20 + wi]), 0.5 * S, block=7, check_support=S)
        print('smoke: one 20-person non-registered cell per world ran (O3 under both priors), with checks C3 '
              'and C4; no rates printed')
        return
    seq_data = np.random.SeedSequence(SEED).spawn(len(CELLS))
    seq_main = np.random.SeedSequence([SEED, 1]).spawn(len(CELLS))
    seq_or = np.random.SeedSequence([SEED, 2]).spawn(len(CELLS))
    cells, c2_worst = [], 0.0
    for i, ((name, dlab, rows), D) in enumerate(CELLS):
        N = r15.simulate(i, seed_seq=seq_data[i])
        S = s14.support_of(rows)
        assert np.all(N[:, S == 0] == 0), 'a structurally impossible transition occurred'
        if D == 86:
            c2_worst = max(c2_worst, s13.check_c4(N, rows))
        tv = r15.true_values(rows)
        cell = {'world': name, 'd': dlab, 'days': D, 'persons': int(N.shape[0]),
                'U': float(tv.max()), 'L': float(tv.min()), 'width': float(tv.max() - tv.min()),
                'registered': run_cell(N, rows, np.random.default_rng(seq_main[i]), 0.5 * np.ones_like(S))}
        if name == 'O3':
            cell['oracle'] = run_cell(N, rows, np.random.default_rng(seq_or[i]), 0.5 * S, check_support=S)
        cells.append(cell)
        print(f'  cell {i + 1:2d}/18 {name} {dlab} D={D} done ({time.time() - t0:.0f} s)', flush=True)
    assert c2_worst <= 5, c2_worst
    print(f'C2 D=86 pooled transition frequencies vs true rows: max |z| = {c2_worst:.2f} (bound 5); '
          'no impossible transition in any cell')
    print('C3 band counts and maximality held for every person in every cell (M2, M3, M4); '
          'C4 orderings and the shared upper bound held for every person')
    print(f'\nResults ({PERSONS} persons per cell, B = {B} draws). U coverage (wholly above / wholly below):')
    print(f"{'world':>15} {'D':>3} | {'M0 plain max':>19} {'M2 full band':>19} {'M3 naive screen':>19} "
          f"{'M4 two-step':>19}")
    rows_out = [(c, col) for c in cells for col in ('registered', 'oracle') if col in c]
    lab = lambda c, col: c['world'] + ' ' + c['d'] + (' oracle' if col == 'oracle' else '')  # noqa: E731
    for c, col in rows_out:
        r = c[col]
        print(f"{lab(c, col):>15} {c['days']:>3} | " + ' '.join(f'{fmt(r[e]):>19}' for e in METHODS))
    print('\nLength: mean / capacity width, and over M0; share of persons shorter (longer) than M2:')
    print(f"{'world':>15} {'D':>3} | {'M0':>5} {'M2':>5} {'M3':>5} {'M4':>5} | {'M2/M0':>5} {'M3/M0':>5} "
          f"{'M4/M0':>5} | {'M3 vs M2':>13} {'M4 vs M2':>13}")
    for c, col in rows_out:
        r = c[col]
        print(f"{lab(c, col):>15} {c['days']:>3} | "
              + ' '.join(f"{r[e]['mean_length_over_width']:5.2f}" for e in METHODS) + ' | '
              + ' '.join(f"{r[e]['over_M0_length']:5.3f}" for e in ('M2', 'M3', 'M4')) + ' | '
              + ' '.join(f"{r[e]['share_shorter_than_M2']:.3f} ({r[e]['share_longer_than_M2']:.3f})"
                         for e in ('M3', 'M4')))
    print('\nScreens: mean size, share of size <= 2, share leaving out a true maximizer; k mean [min, max]:')
    for c, col in rows_out:
        r = c[col]
        print(f"{lab(c, col):>15} {c['days']:>3} | true max {r['true_maximizers']} | "
              + ' | '.join(f"{e} size {r[e]['screen_size_mean']:.2f} ({r[e]['screen_size_share_le2']:.3f}) "
                           f"drops {r[e]['screen_drops_true_max']:.4f}" for e in ('M3', 'M4')) + ' | '
              + ' '.join(f"k{e[1]} {r[e]['k']['mean']:5.1f} [{r[e]['k']['min']},{r[e]['k']['max']}]"
                         for e in ('M2', 'M3', 'M4')))
    print('\nPosterior content: mean share of U\'s draws inside, and share of persons below 0.95:')
    for c, col in rows_out:
        r = c[col]
        print(f"{lab(c, col):>15} {c['days']:>3} | " + ' '.join(
            f"{e} {r[e]['posterior_content_mean']:.3f} ({r[e]['posterior_content_below_095']:.3f})" for e in METHODS))
    ev = evaluate(cells)
    print('\nPredictions: ' + ', '.join(f"{k} {'held' if v else 'failed'}" for k, v in ev['predictions'].items()))
    print(f"Decision: row {ev['row']}. M4 not calibrated: {', '.join(ev['M4_uncalibrated_cells']) or 'none'}; "
          f"M4 shorter than M2 in {len(ev['M4_shorter_than_M2_cells'])} of 15: "
          f"{', '.join(ev['M4_shorter_than_M2_cells']) or 'none'}; "
          f"M4 over {WIDTH_CAP} x M0: {', '.join(ev['M4_over_cap_cells']) or 'none'}")
    print(f'Elapsed {time.time() - t0:.1f} s')
    if args.json:
        doc = {'entry': 'R-016', 'seed': SEED, 'draws': B, 'python': sys.version.split()[0],
               'numpy': np.__version__, 'sha256': hashes,
               'checks': {'C1_random': c1r, 'C1_exact': c1e, 'C1_near_tie': c1n, 'C2_max_z': c2_worst,
                          'C3': True, 'C4': True},
               'cells': cells, 'evaluation': ev}
        with open(args.json, 'w') as fh:
            json.dump(doc, fh, indent=1)
            fh.write('\n')


if __name__ == '__main__':
    main()
