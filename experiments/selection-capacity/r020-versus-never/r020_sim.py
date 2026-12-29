"""R-020: controlled against passive, a one-sided band against never prompting (Leap B of ER #46).

Preregistered as R-020 in research-log/prediction-register.md, commit 2b654cf, before this script was written;
the registration SHA was posted on ER #40 at 2026-12-21 10:07:46 UTC. Synthetic worlds only; no human data.
NumPy plus the standard library; seeded and deterministic. Run from the repository root:

    OPENBLAS_NUM_THREADS=1 python3 -I experiments/selection-capacity/r020-versus-never/r020_sim.py \
        --json experiments/selection-capacity/r020-versus-never/r020_sim.json

Target: H = U - v_000 = max(0, max_pi (v_pi - v_000)), how far the best way of prompting lifts the long-run
time in F above never prompting (policy 000). The test V, per person, from R-014's posterior (Dirichlet(N + 1/2)
rows, B = 1,000 joint draws): the 7 contrasts d_b,pi = v_b,pi - v_b,000; m_b = min over pi of draw b's rank
within contrast pi (1 = smallest); at level j, k = the j-th smallest m_b and l_pi = contrast pi's k-th smallest
draw. V shows H > 0 when max l_pi > 0; lower bound for H max(0, max l); certified set {pi: l_pi > 0}.
  V_m  level j_V,D: the largest j at which V shows H > 0 for no more calibration persons than K51 shows a
       choice, on R-018's own calibration persons (the all-tied null, D = 40 and 86, 20,000 each), regenerated
       from R-018's streams SeedSequence([20261219, 3]).spawn(3) and ([20261219, 4]).spawn(3), entries 1 and 2;
  V51  j = 51 (at least 950 draws inside), reported only.
Also from the same draws: R-018's block_tests, imported unchanged, at R-018's matched levels (G51, K51, T, Gm),
and "K51 against never" (H > 0 read from K51's own band), reported only. Scoring: R-018's six worlds at
D = 40 and 86, 12 cells of 10,000 persons, streams SeedSequence(20261221).spawn(12) (world order, D inner),
draws SeedSequence([20261221, 1]).spawn(12). Comparison (c): V_m (H > 0) against K51 (a choice), exact McNemar.

--smoke runs check C1 and the pipeline (checks C3, C4 and C6, and R-018's own checks) on 20-person
non-registered cells with arbitrary levels, and prints no rates.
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
R018 = os.path.join(PARENT, 'r018-contrast-band')
R019 = os.path.join(PARENT, 'r019-visit-weighted')
sys.path.insert(0, R018)
sys.path.insert(0, R019)
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True                              # leave no __pycache__ in the repository
with contextlib.redirect_stdout(io.StringIO()):
    import r018_sim as r18                                  # noqa: E402  R-018, unchanged
    import r019_sim as r19                                  # noqa: E402  R-019, unchanged (occ_F_stable)
    import prereg_r020 as pr                                # noqa: E402  R-020's exact module (registration)
r17, s14, s13, pe = r18.r17, r18.s14, r18.s13, r18.pe

POLICIES = r18.POLICIES
NPOL, B, BLOCK = r18.NPOL, r18.B, r18.BLOCK
assert POLICIES[0] == (0, 0, 0) and NPOL == 8
SEED = 20261221
PERSONS, CAL_PERSONS = 10000, 20000
DAYS = (40, 86)
CAL_INDEX = {40: 1, 86: 2}                                  # entries of R-018's calibration streams
WORLDS = r18.WORLDS
CELLS = [(w, D) for w in WORLDS for D in DAYS]              # 12 scoring cells, registered order
NULLS = r18.NULLS
REG_LEVELS = {40: (3.71385, 323), 86: (3.76033, 332)}       # R-018's tau_D and j_D, as written in the registration
R018_CAL = {40: (27, 917), 86: (22, 993)}                   # R-018's G51 and K51 calibration counts
J_NOM = 51
P_SIG, Z_CRIT = 0.05, 1.96
CAP = 0.075
TOL_C6 = 1e-12


def sha(path):
    with open(path, 'rb') as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def exact_v(rows):
    """Exact values of the 8 policies; the 7 contrasts against 000 as floats; H as float."""
    v = [pe.occupancy(rows[0], rows[1], pol) for pol in POLICIES]
    con = [v[j] - v[0] for j in range(1, NPOL)]
    H = max(Fr(0), max(con))
    return v, np.array([float(c) for c in con]), float(H)


def wilson(k, n):
    return s14.wilson(int(k), int(n))


def mcnemar(b, c):
    return r18.mcnemar(b, c)


# ---------- code check C1
def check_c1():
    worst = 0.0
    for name, dlab, rows in WORLDS:
        v, con, H = exact_v(rows)
        tv, _, _, tH, _ = pr.world_table(rows)
        assert [tv[p] for p in POLICIES] == v and float(tH) == H, ('C1: prereg table', name)
        R = np.stack([s13.floats(rows[0]), s13.floats(rows[1])])
        occ = s14.policy_occ(R)
        worst = max(worst, float(np.max(np.abs((occ[1:] - occ[0]) - con))))
    assert worst <= 1e-12, worst
    doc = json.load(open(os.path.join(R018, 'r018_sim.json')))
    lv = {}
    for D in DAYS:
        cal = doc['calibration'][str(D)]
        assert round(cal['tau'], 5) == REG_LEVELS[D][0] and cal['j_m'] == REG_LEVELS[D][1], ('C1: R-018 levels', D)
        assert (cal['G51_count'], cal['K51_count']) == R018_CAL[D], ('C1: R-018 counts', D)
        lv[D] = (cal['tau'], cal['j_m'])
    return worst, lv


# ---------- the band against never prompting, for one block of persons
def versus_never(occ, levels):
    """occ (n, B, 8). Returns per-person j*, the sorted contrast draws, and for each level j the lower bounds."""
    n = occ.shape[0]
    ar = np.arange(n)
    d = occ[..., 1:] - occ[..., :1]                                         # (n, B, 7): v_pi - v_000
    order = np.argsort(d, axis=1)
    rank = np.empty_like(order)
    np.put_along_axis(rank, order, np.arange(1, B + 1)[None, :, None], axis=1)
    srt = np.take_along_axis(d, order, axis=1)
    m = rank.min(axis=-1)                                                   # (n, B) one-sided min rank
    ms = np.sort(m, axis=1)
    z = (d <= 0).sum(axis=1).min(axis=-1)                                   # (n,)
    jstar = (m <= z[:, None]).sum(axis=1) + 1
    out = {'jstar': jstar, 'srt': srt}
    for j in levels:
        k = ms[:, j - 1]
        assert np.all((k >= 1) & (k < B)), 'C3: k out of range'
        lo = srt[ar, k - 1, :]                                              # (n, 7)
        lo_next = srt[ar, k, :]                                             # the next narrower band
        inside = np.sum(np.all(d >= lo[:, None, :], axis=-1), axis=1)
        inside_next = np.sum(np.all(d >= lo_next[:, None, :], axis=-1), axis=1)
        assert np.all(inside >= B + 1 - j) and np.all(inside_next < B + 1 - j), 'C3: V band counts'
        show = lo.max(axis=-1) > 0
        assert np.array_equal(show, jstar <= j), 'C3: V closed form'
        out[j] = lo
    return out


def run_cell(N, rows, rng, levels_rs, j_levels, null_world, block=BLOCK):
    """levels_rs: (tau, j_m) for R-018's block_tests, or (None, None) in calibration. j_levels: V levels."""
    persons = N.shape[0]
    vc28 = r18.exact(rows)[3]
    _, con, H = exact_v(rows)
    tau, j_m = levels_rs
    keys = ['jstar_V', 'jstar_G', 'jstar_K', 'Tstat', 'show_K51', 'k_K51']
    if tau is not None:
        keys += ['show_G51', 'show_T', 'show_Gm', 'show_Kn']
        for j in j_levels:
            keys += [f'show_V{j}', f'wrong_V{j}', f'cov_V{j}', f'lb_V{j}', f'ncert_V{j}']
    acc = {key: [] for key in keys}
    c6 = 0.0
    for b0 in range(0, persons, block):
        sl = slice(b0, min(b0 + block, persons))
        R = s14.draws(rng, N[sl] + 0.5, B)
        assert float(np.max(np.abs(R.sum(axis=-1) - 1))) <= 1e-12
        occ = s14.policy_occ(R)
        c6 = max(c6, float(np.max(np.abs(occ - r19.policy_occ_stable(R)))))
        res, _ = r18.block_tests(occ, vc28, tau, j_m, null_world, check_j2=(b0 == 0))
        vn = versus_never(occ, j_levels)
        n = occ.shape[0]
        ar = np.arange(n)
        acc['jstar_V'].append(vn['jstar'])
        acc['jstar_G'].append(res['jstar_G'])
        acc['jstar_K'].append(res['jstar_K'])
        acc['Tstat'].append(res['Tstat'])
        acc['show_K51'].append(res['show_K51'])
        acc['k_K51'].append(res['k'])
        if tau is not None:
            for e in ('G51', 'T', 'Gm'):
                acc['show_' + e].append(res['show_' + e])
            # K51 against never: some contrast v_pi - v_000 whose K51 interval lies wholly above 0, i.e. whose
            # k-th smallest draw is above 0 (K51's interval for v_000 - v_pi is then wholly below 0).
            acc['show_Kn'].append(np.any(vn['srt'][ar, res['k'] - 1, :] > 0, axis=-1))
            for j in j_levels:
                lo = vn[j]
                cert = lo > 0
                acc[f'show_V{j}'].append(cert.any(axis=-1))
                acc[f'wrong_V{j}'].append(np.any(cert & (con <= 0), axis=-1))
                acc[f'cov_V{j}'].append(np.all(lo <= con, axis=-1))
                acc[f'lb_V{j}'].append(np.maximum(0.0, lo.max(axis=-1)))
                acc[f'ncert_V{j}'].append(cert.sum(axis=-1))
                if null_world:                                              # C4
                    assert np.array_equal(cert.any(axis=-1), ~np.all(lo <= con, axis=-1)), 'C4: V'
    assert c6 <= TOL_C6, ('C6', c6)
    return {key: np.concatenate(v) for key, v in acc.items()}, c6


def calibrate(seq_data, seq_draws, persons=CAL_PERSONS, block=BLOCK, check=True):
    name, dlab, rows = r18.NULL_WORLD
    cal, c6 = {}, 0.0
    for D in DAYS:
        i = CAL_INDEX[D]
        N = r17.simulate(rows, D, seq_data[i], persons=persons)
        res, c6c = run_cell(N, rows, np.random.default_rng(seq_draws[i]), (None, None), (), True, block=block)
        c6 = max(c6, c6c)
        n_g = int(np.sum(res['jstar_G'] <= J_NOM))
        n_k = int(np.sum(res['jstar_K'] <= J_NOM))
        tdesc = np.sort(res['Tstat'])[::-1]
        tau = float(tdesc[n_g])
        cnt_g = np.searchsorted(np.sort(res['jstar_G']), np.arange(1, B + 1), side='right')
        j_m = int(np.nonzero(cnt_g <= n_k)[0][-1] + 1)
        cnt_v = np.searchsorted(np.sort(res['jstar_V']), np.arange(1, B + 1), side='right')   # #{j*_V <= j}
        ok = np.nonzero(cnt_v <= n_k)[0]
        assert ok.size and np.array_equal(ok, np.arange(ok.size)), 'no matched V level'
        j_v = int(ok[-1] + 1)
        cal[D] = {'persons': persons, 'G51_count': n_g, 'K51_count': n_k, 'tau': tau, 'j_m': j_m, 'j_V': j_v,
                  'V_count_at_j_V': int(cnt_v[j_v - 1]), 'V_count_at_51': int(cnt_v[J_NOM - 1])}
        if check:                                                           # C2
            assert (n_g, n_k) == R018_CAL[D], ('C2: calibration counts', D, n_g, n_k)
    return cal, c6


def two_prop_z(x1, n1, x2, n2):
    p = (x1 + x2) / (n1 + n2)
    if p in (0.0, 1.0):
        return 0.0
    return (x1 / n1 - x2 / n2) / math.sqrt(p * (1 - p) * (1 / n1 + 1 / n2))


def summarize(res, rows, j_v):
    _, con, H = exact_v(rows)
    n = res['show_K51'].size
    out = {'H': H, 'persons': int(n)}
    for e, key in (('V_m', f'show_V{j_v}'), ('V51', f'show_V{J_NOM}'), ('K51_vs_never', 'show_Kn'),
                   ('K51', 'show_K51'), ('G51', 'show_G51'), ('T', 'show_T'), ('Gm', 'show_Gm')):
        x = res[key]
        out[e] = {'share': float(x.mean()), 'count': int(x.sum()), 'wilson95': wilson(x.sum(), n)}
    for lab, j in (('V_m', j_v), ('V51', J_NOM)):
        out[lab].update({'coverage_7': float(res[f'cov_V{j}'].mean()), 'wrong_cert': float(res[f'wrong_V{j}'].mean()),
                         'lb_mean': float(res[f'lb_V{j}'].mean()), 'lb_valid': float(np.mean(res[f'lb_V{j}'] <= H)),
                         'cert_size_mean': float(res[f'ncert_V{j}'].mean())})
    sv, sk = res[f'show_V{j_v}'], res['show_K51']
    b, c = int(np.sum(sv & ~sk)), int(np.sum(~sv & sk))
    p = mcnemar(b, c)
    cls = 'more' if (b > c and p < P_SIG) else ('fewer' if (c > b and p < P_SIG) else 'none')
    out['comparison_c'] = {'only_V_m': b, 'only_K51': c, 'p': p, 'class': cls}
    out['V_m_given_K51'] = float(sv[sk].mean()) if sk.any() else None
    out['K51_k_mean'] = float(res['k_K51'].mean())
    return out


def evaluate(cells):
    def c(world, D):
        return next(x for x in cells if (x['world'], x['d']) == world and x['days'] == D)['scores']
    rev3, rev1, nt, o3 = ('R007-rev', '3/10'), ('R007-rev', '1/10'), ('near-tie', '1/20'), ('O3', '-')
    null, dyn = ('null', '0'), ('dyn-null', '1/3')
    cls = lambda w, D: c(w, D)['comparison_c']['class']                    # noqa: E731
    o3_vs_null = {}
    for D in DAYS:
        a, b = c(o3, D)['V_m'], c(null, D)['V_m']
        z = two_prop_z(a['count'], c(o3, D)['persons'], b['count'], c(null, D)['persons'])
        o3_vs_null[str(D)] = {'O3': a['share'], 'null': b['share'], 'z': z,
                              'exceeds': bool(z >= Z_CRIT or a['share'] > CAP)}
    nonnull = [(w, D) for w in (rev3, rev1, nt, o3) for D in DAYS]
    preds = {
        'P1a': cls(rev3, 40) == 'more',
        'P1b': cls(nt, 40) == 'more',
        'P2': not any(v['exceeds'] for v in o3_vs_null.values()),
        'P3': all(c(w, D)['V_m']['share'] <= CAP for w in (null, dyn) for D in DAYS),
        'P4': all(c(w, D)['V_m']['wrong_cert'] <= CAP and c(w, D)['V_m']['lb_valid'] >= 0.95 for w, D in nonnull),
        'P5': c(rev3, 86)['V_m']['share'] >= 0.75,
        'P6': c(o3, 86)['V_m_given_K51'] is not None and c(o3, 86)['V_m_given_K51'] <= CAP,
    }
    preds['P1'] = preds['P1a'] and preds['P1b']
    dec = [cls(rev3, 40), cls(nt, 40)]
    if not preds['P2']:
        row = 4
    elif dec.count('more') == 2:
        row = 1
    elif dec.count('more') == 1:
        row = 2
    elif dec.count('fewer') == 2:
        row = 3
    else:
        row = 5
    lab = lambda w, D: f'{w[0]} {w[1]} D={D}'                               # noqa: E731
    return {'predictions': preds, 'row': row, 'decision_classes': {'R007-rev 3/10 D=40': dec[0], 'near-tie 1/20 D=40': dec[1]},
            'O3_vs_null': o3_vs_null,
            'classes_c': {lab(w, D): cls(w, D) for w in (rev3, rev1, nt, o3, null, dyn) for D in DAYS}}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--json')
    ap.add_argument('--smoke', action='store_true')
    args = ap.parse_args()
    t0 = time.time()
    print('R-020: controlled against passive, a one-sided band against never prompting. Synthetic worlds only; '
          'no human data.')
    print(f'python {sys.version.split()[0]}, numpy {np.__version__}')
    hashes = {'r018_sim.json': sha(os.path.join(R018, 'r018_sim.json')),
              'r018_sim.py': sha(os.path.join(R018, 'r018_sim.py')),
              'r019_sim.py': sha(os.path.join(R019, 'r019_sim.py')),
              'prereg_r020.py': sha(os.path.join(HERE, 'prereg_r020.py')),
              'r017_sim.py': sha(os.path.join(PARENT, 'r017-joint-ends', 'r017_sim.py')),
              'r014_sim.py': sha(os.path.join(PARENT, 'r014-endpoint-uncertainty', 'r014_sim.py')),
              'r013_sim.py': sha(os.path.join(PARENT, 'r013-plug-in-regret', 'r013_sim.py')),
              'prereg_exact.py': sha(os.path.join(PARENT, 'r013-plug-in-regret', 'prereg_exact.py'))}
    for key, v in hashes.items():
        print(f'  sha256 {key}: {v}')
    c1, lv = check_c1()
    print(f'C1 the 7 exact contrasts against 000 match policy_occ at the true rows within {c1:.2e} in all six worlds; '
          f'R-018 levels read: ' + '; '.join(f'D={D}: tau {lv[D][0]:.5f}, j {lv[D][1]}' for D in DAYS))
    if args.smoke:
        calibrate(np.random.SeedSequence([5, 30]).spawn(3), np.random.SeedSequence([5, 31]).spawn(3), persons=20,
                  block=7, check=False)
        for wi, (name, dlab, rows) in enumerate(WORLDS):
            N = r17.simulate(rows, 40, np.random.SeedSequence([5, wi]), persons=20)
            res, _ = run_cell(N, rows, np.random.default_rng([5, 10 + wi]), (3.0, 100), (100, J_NOM), name in NULLS,
                              block=7)
            summarize(res, rows, 100)
        print('smoke: a 20-person calibration pass and one 20-person non-registered cell per world ran with checks '
              'C3, C4 and C6 and R-018\'s own checks; no rates printed')
        return
    cal, c6_cal = calibrate(np.random.SeedSequence([20261219, 3]).spawn(3),
                            np.random.SeedSequence([20261219, 4]).spawn(3))
    for D in DAYS:
        x = cal[D]
        assert x['tau'] == lv[D][0] and x['j_m'] == lv[D][1], ('C2: recomputed levels', D, x['tau'], x['j_m'])
    print(f'calibration done ({time.time() - t0:.0f} s). C2: R-018\'s calibration persons reproduced (G51 and K51 '
          f'counts, tau_D and j_D exactly)', flush=True)
    for D in DAYS:
        x = cal[D]
        print(f"  D={D}: of {x['persons']} all-tied-null persons, K51 showed a choice for {x['K51_count']} (G51 "
              f"{x['G51_count']}); j_V = {x['j_V']} (V shows H > 0 for {x['V_count_at_j_V']}); V51 would show it for "
              f"{x['V_count_at_51']}")
    seq_data = np.random.SeedSequence(SEED).spawn(len(CELLS))
    seq_draws = np.random.SeedSequence([SEED, 1]).spawn(len(CELLS))
    cells, c5, c6 = [], 0.0, c6_cal
    for i, ((name, dlab, rows), D) in enumerate(CELLS):
        N = r17.simulate(rows, D, seq_data[i])
        S = s14.support_of(rows)
        assert np.all(N[:, S == 0] == 0), 'C5: a structurally impossible transition occurred'
        if D == 86:
            c5 = max(c5, s13.check_c4(N, rows))
        j_v = cal[D]['j_V']
        res, c6c = run_cell(N, rows, np.random.default_rng(seq_draws[i]), lv[D], (j_v, J_NOM), name in NULLS)
        c6 = max(c6, c6c)
        U, L, W, _ = r18.exact(rows)
        cells.append({'world': name, 'd': dlab, 'days': D, 'U': U, 'L': L, 'W': W, 'j_V': j_v,
                      'scores': summarize(res, rows, j_v)})
        print(f'  cell {i + 1:2d}/12 {name} {dlab} D={D} done ({time.time() - t0:.0f} s)', flush=True)
    assert c5 <= 5, c5
    print(f'C3 V band counts and the closed form held for every person at both levels; R-018\'s checks inside '
          f'block_tests held. C4 in both nulls, V showed H > 0 exactly when its band missed. C5 no impossible '
          f'transition; D=86 pooled frequencies max |z| = {c5:.2f} (bound 5). C6 stable vs R-014 formula: max '
          f'{c6:.1e} (bound {TOL_C6})')
    print(f'\nResults ({PERSONS} persons per cell, B = {B}). Share shown H > 0 (V_m, V51, K51 against never) or a choice '
          '(K51); in a null world, the false-positive rate:')
    print(f"{'world':>16} {'D':>3} {'H':>6} {'W':>6} | {'V_m':>7} {'V51':>7} {'K51vN':>7} | {'K51':>7} {'G51':>7} "
          f"{'T':>7} {'Gm':>7}")
    for x in cells:
        r = x['scores']
        print(f"{x['world'] + ' ' + x['d']:>16} {x['days']:>3} {r['H']:6.4f} {x['W']:6.4f} | "
              + ' '.join(f"{r[e]['share']:7.4f}" for e in ('V_m', 'V51', 'K51_vs_never')) + ' | '
              + ' '.join(f"{r[e]['share']:7.4f}" for e in ('K51', 'G51', 'T', 'Gm')))
    print('\nV_m: coverage of all 7 contrasts, wrong certification, mean lower bound for H (share <= H), mean '
          'certified-set size; comparison (c) V_m vs K51: only-V_m / only-K51, exact McNemar p, class')
    for x in cells:
        r = x['scores']
        v, cc = r['V_m'], r['comparison_c']
        print(f"{x['world'] + ' ' + x['d']:>16} {x['days']:>3} | cov {v['coverage_7']:.4f} wrong {v['wrong_cert']:.4f} "
              f"lb {v['lb_mean']:.4f} ({v['lb_valid']:.4f}) size {v['cert_size_mean']:.3f} | (c) {cc['only_V_m']:5d} / "
              f"{cc['only_K51']:5d} p={cc['p']:.2g} {cc['class']}")
    ev = evaluate(cells)
    o3 = [x for x in cells if x['world'] == 'O3']
    print('\nO3: V_m against its null rate: ' + '; '.join(
        f"D={D}: {v['O3']:.4f} vs {v['null']:.4f}, z = {v['z']:+.2f}, exceeds: {v['exceeds']}"
        for D, v in ev['O3_vs_null'].items()))
    print('O3: V_m shows H > 0 among persons K51 shows a choice for: ' + '; '.join(
        f"D={x['days']}: {x['scores']['V_m_given_K51']:.4f} of {x['scores']['K51']['count']}" for x in o3))
    print('\nPredictions: ' + ', '.join(f"{k} {'held' if v else 'failed'}" for k, v in ev['predictions'].items()))
    print(f"Decision: row {ev['row']} (decision cells: {ev['decision_classes']})")
    print('Classes (c): ' + '; '.join(f'{k} {v}' for k, v in ev['classes_c'].items()))
    print(f'Elapsed {time.time() - t0:.1f} s')
    if args.json:
        doc = {'entry': 'R-020', 'seed': SEED, 'draws': B, 'python': sys.version.split()[0], 'numpy': np.__version__,
               'sha256': hashes, 'checks': {'C1': c1, 'C2': True, 'C3': True, 'C4': True, 'C5_max_z': c5, 'C6': c6},
               'calibration': {str(D): cal[D] for D in DAYS}, 'cells': cells, 'evaluation': ev}
        with open(args.json, 'w') as fh:
            json.dump(doc, fh, indent=1)
            fh.write('\n')


if __name__ == '__main__':
    main()
