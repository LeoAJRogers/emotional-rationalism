"""R-017: a joint statement for both ends of a person's capacity, U and L.

Preregistered as R-017 in research-log/prediction-register.md, commit e5c4f2c, before this script was
written; the registration SHA was posted on ER #40 at 2026-12-18 10:09:20 UTC. GPT-6.2's first-ranked step
after R-016. Synthetic worlds only; no human data. NumPy plus the standard library; seeded and
deterministic. Run from the repository root:

    python3 -I experiments/selection-capacity/r017-joint-ends/r017_sim.py \
        --json experiments/selection-capacity/r017-joint-ends/r017_sim.json

Fresh data: R-015's six worlds plus a null world (R-007's reversing(0): prompting changes nothing; all 8
policies spend 2/7 of the time in F), each at D = 20, 40, 86 (21 cells, 10,000 persons), on streams
SeedSequence(20261218).spawn(21). Per person, R-014's posterior: Dirichlet(N + 1/2) rows, B = 1,000 joint
draws, each draw's long-run time in F for the 8 policies (R-016's script imported unchanged, and through it
R-015's, R-014's and R-013's). Joint statements for (U, L) = (max, min over policies), from the same draws:
  J0  R-014's plain pair: 0.025 / 0.975 quantiles of each draw's max, and of each draw's min;
  J1  separate projections: U by R-015's M2; L by its mirror (upper = min over policies of each one's
      kb-th largest draw, kb = 26th smallest over draws of min_pi (1001 - rank); lower = min over policies
      of each one's 0.025 quantile);
  J2  GPT's all-policy simultaneous rectangle (R-015's S2 band, k' = 51st smallest over draws of
      min_pi min(rank, 1001 - rank)), projected: U in [max l, max u], L in [min l, min u];
  J3  a Bonferroni rectangle: each policy's 0.05/16 and 1 - 0.05/16 quantiles, projected the same way.
For each, W = U - L lies in [max(0, lower U - upper L), upper U - lower L]; it "shows a choice" when
lower U - upper L > 0. W0 (reported only): 0.025 / 0.975 quantiles of each draw's max - min.
O3 is reported only, under the registered prior and R-014's oracle prior (draws SeedSequence([20261218, 2])).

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
from fractions import Fraction as Fr

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PARENT = os.path.dirname(HERE)
R016 = os.path.join(PARENT, 'r016-screened-band')
sys.path.insert(0, R016)
sys.dont_write_bytecode = True                              # leave no __pycache__ in the repository
with contextlib.redirect_stdout(io.StringIO()):
    import r016_sim as r16                                  # noqa: E402  R-016, unchanged
r15, s14, s13 = r16.r15, r16.s14, r16.s13
r7, r11, pe = r15.r7, r15.r11, r15.pe

NPOL = r16.NPOL
POLICIES = r15.POLICIES
SEED = 20261218
PERSONS = 10000
B = r16.B
BLOCK = 250
DAYS = r15.DAYS
LEVELS = (0.025, 0.975)
K_POS = 25                  # 26th smallest one-sided min rank: at least 975 draws on the band's side
K2_POS = 50                 # 51st smallest two-sided min rank: at least 950 draws inside the rectangle
BONF = 0.05 / 16
CAL, WIDTH_CAP = 0.925, 1.15
STATEMENTS = ('J0', 'J1', 'J2', 'J3')

WORLDS = list(r15.WORLDS) + [('null', '0', r11.reversing_rows(r7.B_ROWS, Fr(0)))]
CELLS = [(w, D) for w in WORLDS for D in DAYS]              # 21 cells, registered order
assert [(w[0], w[1], D) for w, D in CELLS[:18]] == [(w[0], w[1], D) for w, D in r15.CELLS]
EXCLUDED = ('O3', 'null')                                   # left out of the decision rule


def sha(path):
    with open(path, 'rb') as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def simulate(rows, D, seq, persons=PERSONS):
    """R-015's simulate(), for any rows: fair-coin prompts, 6 beeps a day, each day starting from pi."""
    rng = np.random.default_rng(seq)
    p0, p1 = s13.floats(rows[0]), s13.floats(rows[1])
    s_from, a_obs, e_to, day = r7.simulate_person(rng, p0, p1, r7.stationary((p0 + p1) / 2), persons * D)
    return s13.counts(s_from, a_obs, e_to, day // D, persons)


# ---------- code check C1
def check_c1():
    c1r, c1e, c1n = r15.check_c1()                          # R-015's C1, rerun
    rows = WORLDS[-1][2]
    exact = [pe.occupancy(rows[0], rows[1], pol) for pol in POLICIES]
    assert all(v == Fr(2, 7) for v in exact), exact
    R = np.stack([s13.floats(rows[0]), s13.floats(rows[1])])
    worst_null = float(np.max(np.abs(s14.policy_occ(R) - 2 / 7)))
    assert worst_null <= 1e-12, worst_null
    seq = np.random.SeedSequence([3, 0])
    same = np.array_equal(simulate(CELLS[0][0][2], CELLS[0][1], seq, persons=50),
                          r15.simulate(0, persons=50, seed_seq=np.random.SeedSequence([3, 0])))
    assert same, 'simulate() differs from R-015\'s'
    return c1r, c1e, c1n, worst_null


# ---------- joint statements for one block of persons
def block_joint(occ):
    """occ (n, B, 8) posterior draws -> {statement: (U lo, U hi, L lo, L hi)}, W0, k, kb, k2, C3, C4."""
    n, nb, npol = occ.shape
    assert nb == B and npol == NPOL
    ar = np.arange(n)
    mx, mn = occ.max(axis=-1), occ.min(axis=-1)
    qU = np.quantile(mx, LEVELS, axis=1)
    qL = np.quantile(mn, LEVELS, axis=1)
    qW = np.quantile(mx - mn, LEVELS, axis=1)
    out = {'J0': (qU[0], qU[1], qL[0], qL[1])}
    order = np.argsort(occ, axis=1)
    rank = np.empty_like(order)
    np.put_along_axis(rank, order, np.arange(1, B + 1)[None, :, None], axis=1)   # 1 = smallest, per policy
    srt = np.take_along_axis(occ, order, axis=1)                                 # (n, B, 8) ascending
    # J1: R-015's M2 for U, and its mirror for L
    up_u = np.quantile(occ, 0.975, axis=1).max(axis=-1)
    lo_l = np.quantile(occ, 0.025, axis=1).min(axis=-1)
    k = np.sort(rank.min(axis=-1), axis=1)[:, K_POS]
    lk = srt[ar, k - 1, :]                                                       # k-th smallest
    kb = np.sort((B + 1 - rank).min(axis=-1), axis=1)[:, K_POS]
    uk = srt[ar, B - kb, :]                                                      # kb-th largest
    out['J1'] = (lk.max(axis=-1), up_u, lo_l, uk.min(axis=-1))
    # J2: the all-policy simultaneous rectangle (R-015's S2 band), projected through max and min
    k2 = np.sort(np.minimum(rank, B + 1 - rank).min(axis=-1), axis=1)[:, K2_POS]
    l2, u2 = srt[ar, k2 - 1, :], srt[ar, B - k2, :]
    out['J2'] = (l2.max(axis=-1), u2.max(axis=-1), l2.min(axis=-1), u2.min(axis=-1))
    # J3: Bonferroni rectangle
    qb = np.quantile(occ, (BONF, 1 - BONF), axis=1)                              # (2, n, 8)
    out['J3'] = (qb[0].max(axis=-1), qb[1].max(axis=-1), qb[0].min(axis=-1), qb[1].min(axis=-1))
    # ---- check C3, computed from values, not ranks
    ge = lambda b: np.sum(np.all(occ >= b[:, None, :], axis=-1), axis=1)        # noqa: E731
    le = lambda b: np.sum(np.all(occ <= b[:, None, :], axis=-1), axis=1)        # noqa: E731
    inside = lambda a, b: np.sum(np.all((occ >= a[:, None, :]) & (occ <= b[:, None, :]), axis=-1), axis=1)  # noqa: E731
    c3 = all(bool(np.all((x >= 4) & (x <= 26))) for x in (k, kb, k2))
    c3 &= bool(np.all(ge(lk) >= 975) and np.all(ge(srt[ar, np.minimum(k, B - 1), :]) < 975))
    c3 &= bool(np.all(le(uk) >= 975) and np.all(le(srt[ar, np.maximum(B - kb - 1, 0), :]) < 975))
    c3 &= bool(np.all(inside(l2, u2) >= 950)
               and np.all(inside(srt[ar, np.minimum(k2, B - 1), :], srt[ar, np.maximum(B - k2 - 1, 0), :]) < 950))
    # ---- check C4
    lo_m2, _, _ = r16.screened(srt, rank, np.ones((n, NPOL), dtype=bool), r16.POS3)   # R-016's own M2 lower
    c4 = bool(np.array_equal(lo_m2, out['J1'][0])
              and np.array_equal(np.quantile(occ, 0.975, axis=1).max(axis=-1), out['J1'][1]))
    for a, b, c, d in out.values():
        c4 &= bool(np.all(a <= b) and np.all(c <= d) and np.all(np.maximum(0.0, a - d) <= b - c))
    return out, (qW[0], qW[1]), k, kb, k2, c3, c4


def stats(x):
    return {'mean': float(x.mean()), 'min': int(x.min()), 'max': int(x.max())}


def run_cell(N, rows, rng, prior, block=BLOCK, check_support=None):
    persons = N.shape[0]
    tv = r15.true_values(rows)
    U, L = tv.max(), tv.min()
    W = U - L
    arr = {e: np.empty((4, persons)) for e in STATEMENTS}
    w0 = np.empty((2, persons))
    ks = {key: np.empty(persons, dtype=int) for key in ('k', 'kb', 'k2')}
    c3_all, c4_all = True, True
    for b0 in range(0, persons, block):
        sl = slice(b0, min(b0 + block, persons))
        R = s14.draws(rng, N[sl] + prior, B)
        assert float(np.max(np.abs(R.sum(axis=-1) - 1))) <= 1e-12
        if check_support is not None:
            assert np.all(R[:, :, check_support == 0] == 0), 'oracle draw off the support'
        res, qw, k, kb, k2, c3, c4 = block_joint(s14.policy_occ(R))
        for e, v in res.items():
            arr[e][:, sl] = np.stack(v)
        w0[:, sl] = np.stack(qw)
        ks['k'][sl], ks['kb'][sl], ks['k2'][sl] = k, kb, k2
        c3_all &= c3
        c4_all &= c4
    assert c3_all, 'C3 failed'
    assert c4_all, 'C4 failed'
    out = {}
    for e in STATEMENTS:
        ulo, uhi, llo, lhi = arr[e]
        cu, cl = (ulo <= U) & (U <= uhi), (llo <= L) & (L <= lhi)
        wlo, whi = np.maximum(0.0, ulo - lhi), uhi - llo
        joint = cu & cl
        out[e] = {
            'joint_coverage': float(joint.mean()), 'joint_wilson95': s14.wilson(int(joint.sum()), persons),
            'U_coverage': float(cu.mean()), 'U_above': float(np.mean(ulo > U)), 'U_below': float(np.mean(uhi < U)),
            'L_coverage': float(cl.mean()), 'L_above': float(np.mean(llo > L)), 'L_below': float(np.mean(lhi < L)),
            'U_length': float(np.mean(uhi - ulo)), 'L_length': float(np.mean(lhi - llo)),
            'W_coverage': float(np.mean((wlo <= W) & (W <= whi))),
            'shows_choice': float(np.mean(ulo - lhi > 0)), 'W_lower_mean': float(wlo.mean())}
        out[e]['sum_length'] = out[e]['U_length'] + out[e]['L_length']
    for e in STATEMENTS:
        for key in ('U_length', 'L_length', 'sum_length'):
            out[e][key.replace('length', 'over_J0')] = out[e][key] / out['J0'][key]
        out[e]['sum_over_J1'] = out[e]['sum_length'] / out['J1']['sum_length']
    out['W0'] = {'W_coverage': float(np.mean((w0[0] <= W) & (W <= w0[1]))),
                 'shows_choice': float(np.mean(w0[0] > 0)), 'mean_length': float(np.mean(w0[1] - w0[0]))}
    out['J1']['k'], out['J1']['kb'], out['J2']['k2'] = stats(ks['k']), stats(ks['kb']), stats(ks['k2'])
    return out


def evaluate(cells):
    def c(world, d, D, col='registered'):
        return next(x for x in cells if x['world'] == world and x['d'] == d and x['days'] == D)[col]

    dec = [(x['world'], x['d'], x['days']) for x in cells if x['world'] not in EXCLUDED]
    assert len(dec) == 15
    joint = lambda e, key: c(*key)[e]['joint_coverage']     # noqa: E731
    rev, null, split = ('R007-rev', '1/10'), ('null', '0'), ('split', '7/10')
    preds = {
        'P1': all(joint('J0', (*rev, D)) < CAL for D in DAYS),
        'P2': all(joint('J2', k) >= CAL for k in dec),
        'P3': all(joint('J1', k) >= CAL for k in dec),
        'P4': all(c(*k)['J2']['sum_over_J1'] <= WIDTH_CAP for k in dec),
        'P5a': all(joint('J2', (*null, D)) >= CAL for D in DAYS),
        'P5b': all(joint('J0', (*null, D)) < 0.8 for D in DAYS),
        'P6a': all(c(*null, D)['J2']['shows_choice'] <= 0.025 for D in DAYS),
        'P6b': c(*null, 20)['J0']['shows_choice'] > 0.025,
        'P7a': all(c(*split, D)['J2']['shows_choice'] >= 0.9 for D in DAYS),
        'P7b': all(c(*rev, D)['J2']['shows_choice'] < 0.05 for D in DAYS),
    }
    lab = lambda key: f'{key[0]} {key[1]} D={key[2]}'     # noqa: E731
    j2_fail = [lab(k) for k in dec if joint('J2', k) < CAL]
    j3_fail = [lab(k) for k in dec if joint('J3', k) < CAL]
    wide = [lab(k) for k in dec if c(*k)['J2']['sum_over_J1'] > WIDTH_CAP]
    if j3_fail:
        row = 4
    elif j2_fail:
        row = 3
    elif wide:
        row = 2
    else:
        row = 1
    return {'predictions': preds, 'row': row, 'J2_uncalibrated_cells': j2_fail, 'J3_uncalibrated_cells': j3_fail,
            'J2_over_cap_vs_J1_cells': wide}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--json')
    ap.add_argument('--smoke', action='store_true')
    args = ap.parse_args()
    t0 = time.time()
    print('R-017: a joint statement for both ends of a person\'s capacity. Synthetic worlds only; no human data.')
    print(f'python {sys.version.split()[0]}, numpy {np.__version__}')
    hashes = {'r016_sim.py': sha(os.path.join(R016, 'r016_sim.py')),
              'r015_sim.py': sha(os.path.join(PARENT, 'r015-max-aware-interval', 'r015_sim.py')),
              'r014_sim.py': sha(os.path.join(PARENT, 'r014-endpoint-uncertainty', 'r014_sim.py')),
              'r013_sim.py': sha(os.path.join(PARENT, 'r013-plug-in-regret', 'r013_sim.py')),
              'prereg_exact.py': sha(os.path.join(PARENT, 'r013-plug-in-regret', 'prereg_exact.py')),
              'r011_sim.py': sha(os.path.join(PARENT, 'r011-long-run', 'r011_sim.py')),
              'estimation_sim.py': sha(os.path.join(PARENT, 'estimation_sim.py'))}
    for key, v in hashes.items():
        print(f'  sha256 {key}: {v}')
    c1r, c1e, c1n, c1z = check_c1()
    print(f'C1 R-015 C1 rerun: {c1r:.2e} (random kernels), {c1e:.2e} (exact, five worlds), {c1n:.2e} (near-tie); '
          f'null world: all 8 exact values 2/7, floats within {c1z:.2e}; simulate() equals R-015\'s')
    if args.smoke:
        for wi, (name, dlab, rows) in enumerate(WORLDS):
            N = simulate(rows, 20, np.random.SeedSequence([2, wi]), persons=20)
            S = s14.support_of(rows)
            out = run_cell(N, rows, np.random.default_rng([2, 10 + wi]), 0.5 * np.ones_like(S), block=7)
            assert set(STATEMENTS) <= set(out)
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
        N = simulate(rows, D, seq_data[i])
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
        print(f'  cell {i + 1:2d}/21 {name} {dlab} D={D} done ({time.time() - t0:.0f} s)', flush=True)
    assert c2_worst <= 5, c2_worst
    print(f'C2 D=86 pooled transition frequencies vs true rows: max |z| = {c2_worst:.2f} (bound 5); '
          'no impossible transition in any cell')
    print('C3 band counts and maximality held for every person in every cell (J1 both sides, J2); '
          'C4 J1 equals R-016\'s M2 for U, and every bound ordering held, for every person')
    rows_out = [(c, col) for c in cells for col in ('registered', 'oracle') if col in c]
    lab = lambda c, col: c['world'] + ' ' + c['d'] + (' oracle' if col == 'oracle' else '')  # noqa: E731
    print(f'\nResults ({PERSONS} persons per cell, B = {B} draws). Joint coverage of (U, L); W0 covers W:')
    print(f"{'world':>15} {'D':>3} | " + ' '.join(f'{e:>6}' for e in STATEMENTS) + f" | {'W0':>6}")
    for c, col in rows_out:
        r = c[col]
        print(f"{lab(c, col):>15} {c['days']:>3} | " + ' '.join(f"{r[e]['joint_coverage']:6.4f}" for e in STATEMENTS)
              + f" | {r['W0']['W_coverage']:6.4f}")
    print('\nEach end: coverage (wholly above / wholly below), for U then L:')
    for c, col in rows_out:
        r = c[col]
        print(f"{lab(c, col):>15} {c['days']:>3} | " + ' | '.join(
            f"{e} U {r[e]['U_coverage']:.3f} ({r[e]['U_above']:.3f}/{r[e]['U_below']:.3f}) "
            f"L {r[e]['L_coverage']:.3f} ({r[e]['L_above']:.3f}/{r[e]['L_below']:.3f})" for e in STATEMENTS))
    print('\nMean absolute length of U\'s and L\'s intervals; summed length over J0\'s and over J1\'s:')
    for c, col in rows_out:
        r = c[col]
        print(f"{lab(c, col):>15} {c['days']:>3} | " + ' | '.join(
            f"{e} {r[e]['U_length']:.4f} {r[e]['L_length']:.4f} x{r[e]['sum_over_J0']:.3f} /J1 {r[e]['sum_over_J1']:.3f}"
            for e in STATEMENTS))
    print('\nShows a choice (lower U - upper L > 0): share of persons; J2 mean W lower bound; W0 always does:')
    for c, col in rows_out:
        r = c[col]
        print(f"{lab(c, col):>15} {c['days']:>3} W={c['width']:.4f} | "
              + ' '.join(f"{e} {r[e]['shows_choice']:.4f}" for e in STATEMENTS)
              + f" | J2 W lower {r['J2']['W_lower_mean']:.4f} | W0 {r['W0']['shows_choice']:.4f} "
                f"(W cov J2 {r['J2']['W_coverage']:.4f})")
    print('\nOrder statistics: J1 k and kb, J2 k\' (mean [min, max]):')
    for c, col in rows_out:
        r = c[col]
        print(f"{lab(c, col):>15} {c['days']:>3} | " + ' '.join(
            f"{nm} {r[e][key]['mean']:.2f} [{r[e][key]['min']},{r[e][key]['max']}]"
            for nm, e, key in (('k', 'J1', 'k'), ('kb', 'J1', 'kb'), ("k'", 'J2', 'k2'))))
    ev = evaluate(cells)
    print('\nPredictions: ' + ', '.join(f"{k} {'held' if v else 'failed'}" for k, v in ev['predictions'].items()))
    print(f"Decision: row {ev['row']}. J2 not calibrated: {', '.join(ev['J2_uncalibrated_cells']) or 'none'}; "
          f"J3 not calibrated: {', '.join(ev['J3_uncalibrated_cells']) or 'none'}; "
          f"J2 over {WIDTH_CAP} x J1's summed length: {', '.join(ev['J2_over_cap_vs_J1_cells']) or 'none'}")
    print(f'Elapsed {time.time() - t0:.1f} s')
    if args.json:
        doc = {'entry': 'R-017', 'seed': SEED, 'draws': B, 'python': sys.version.split()[0],
               'numpy': np.__version__, 'sha256': hashes,
               'checks': {'C1_random': c1r, 'C1_exact': c1e, 'C1_near_tie': c1n, 'C1_null': c1z,
                          'C2_max_z': c2_worst, 'C3': True, 'C4': True},
               'cells': cells, 'evaluation': ev}
        with open(args.json, 'w') as fh:
            json.dump(doc, fh, indent=1)
            fh.write('\n')


if __name__ == '__main__':
    main()
