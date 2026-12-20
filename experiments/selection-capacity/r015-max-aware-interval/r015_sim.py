"""R-015: an interval for the top of a person's selection capacity that accounts for the max.

Preregistered as R-015 in research-log/prediction-register.md, commit 18f5997, before this script was
written; the registration SHA was posted on ER #40 at 2026-12-16 10:07:21 UTC. GPT-6.2's first-ranked
follow-up to R-014. Synthetic worlds only; no human data. NumPy plus the standard library; seeded and
deterministic. Run from the repository root:

    python3 -I experiments/selection-capacity/r015-max-aware-interval/r015_sim.py \
        --json experiments/selection-capacity/r015-max-aware-interval/r015_sim.json

Fresh data: six worlds x D = 20, 40, 86 (18 cells, 10,000 persons), simulated as in R-013, streams
SeedSequence(20261216).spawn(18). Per person, R-014's posterior: Dirichlet(N + 1/2) rows, B = 1,000 joint
draws, each draw's long-run time in F for the 8 policies (R-014's script imported unchanged). Intervals
for U = max over policies, all from the same draws:
  M0  R-014's: 0.025 / 0.975 quantiles of each draw's max;
  M1  GPT's Bonferroni projection: max over policies of the 0.025/8 quantiles / of the 0.975 quantiles;
  M2  simultaneous projection: M1's upper bound; lower = max over policies of each policy's k-th smallest
      draw, k = the 26th smallest over draws of min over policies of the draw's rank (1 = smallest).
For the chosen policy (reported separately): S0 its own 0.025 / 0.975 quantiles; S2 its row of the
two-sided band holding for all 8 policies in at least 950 draws (k' = 51st smallest of
min over policies of min(rank, 1001 - rank); from the k'-th smallest to the k'-th largest draw).
O3 is reported only, under the registered prior and R-014's oracle prior (draws SeedSequence([20261216, 2])).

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
R014 = os.path.join(PARENT, 'r014-endpoint-uncertainty')
sys.path.insert(0, R014)
sys.dont_write_bytecode = True                              # leave no __pycache__ in the repository
with contextlib.redirect_stdout(io.StringIO()):
    import r014_sim as s14                                  # noqa: E402  R-014, unchanged
s13, pe, r7 = s14.s13, s14.pe, s14.r7
r11 = s13.r11

K, F = s13.K, s13.F
POLICIES = s13.POLICIES
NPOL = len(POLICIES)
SEED = 20261216
PERSONS = 10000
DAYS = (20, 40, 86)
B = 1000
BLOCK = 250
LEVELS = (0.025, 0.975)
CAL, CONS = 0.925, 0.975
K_POS = 25          # 0-indexed position of the 26th smallest min-rank: at least 975 draws at or above
K2_POS = 50         # 0-indexed position of the 51st smallest two-sided min-rank: at least 950 draws inside
WIDTH_CAP = 1.15


def near_tie_rows():
    """R-007's reversing(1/10) with prompt 1 in state 1 moving 1/20 of the stay chance to F."""
    b, a = r11.reversing_rows(r7.B_ROWS, Fr(1, 10))
    a = [row[:] for row in a]
    a[1][1] -= Fr(1, 20)
    a[1][2] += Fr(1, 20)
    return b, a


WORLDS = [s13.WORLDS[0], s13.WORLDS[1], s13.WORLDS[2], s13.WORLDS[3],
          ('near-tie', '1/20', near_tie_rows()), s13.WORLDS[4]]
assert [w[0] for w in WORLDS] == ['split', 'sticky-rev', 'R007-rev', 'R007-rev', 'near-tie', 'O3']
CELLS = [(w, D) for w in WORLDS for D in DAYS]              # 18 cells, registered order
DECISION = [i for i, ((name, _, _), _) in enumerate(CELLS) if name != 'O3']
METHODS_U = ('M0', 'M1', 'M2')
METHODS_SEL = ('S0', 'S2')


def sha(path):
    with open(path, 'rb') as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def true_values(rows):
    return np.array([float(pe.occupancy(rows[0], rows[1], pol)) for pol in POLICIES])


# ---------- code check C1
def check_c1():
    c1r, c1e = s14.check_c1()                               # R-014's C1, rerun
    rows = WORLDS[4][2]
    R = np.stack([s13.floats(rows[0]), s13.floats(rows[1])])
    worst = float(np.max(np.abs(s14.policy_occ(R) - true_values(rows))))
    assert worst <= 1e-12, worst
    return c1r, c1e, worst


# ---------- intervals for one block of persons
def block_intervals(occ, chosen):
    """occ (n, B, 8) posterior draws of the 8 values; chosen (n,) -> dict of (lo, hi), k, k2, check stats."""
    n, nb, npol = occ.shape
    assert nb == B and npol == NPOL
    ar = np.arange(n)
    out = {}
    q = np.quantile(occ.max(axis=-1), LEVELS, axis=1)
    out['M0'] = (q[0], q[1])
    m1_lo = np.quantile(occ, 0.025 / NPOL, axis=1).max(axis=-1)
    up = np.quantile(occ, 0.975, axis=1).max(axis=-1)
    out['M1'] = (m1_lo, up)
    order = np.argsort(occ, axis=1)
    rank = np.empty_like(order)
    np.put_along_axis(rank, order, np.arange(1, B + 1)[None, :, None], axis=1)   # 1 = smallest, per policy
    srt = np.take_along_axis(occ, order, axis=1)                                 # (n, B, 8) ascending
    m = rank.min(axis=-1)                                                        # (n, B)
    k = np.sort(m, axis=1)[:, K_POS]                                             # (n,)
    lower_k = srt[ar, k - 1, :]                                                  # (n, 8): k-th smallest
    out['M2'] = (lower_k.max(axis=-1), up)
    sel = chosen[:, None, None]
    q = np.quantile(np.take_along_axis(occ, sel, axis=2)[..., 0], LEVELS, axis=1)
    out['S0'] = (q[0], q[1])
    m2 = np.minimum(rank, B + 1 - rank).min(axis=-1)
    k2 = np.sort(m2, axis=1)[:, K2_POS]
    lo2, hi2 = srt[ar, k2 - 1, :], srt[ar, B - k2, :]                            # k'-th smallest, k'-th largest
    out['S2'] = (lo2[ar, chosen], hi2[ar, chosen])
    # ---- check C3, computed from values, not ranks
    all_ge = lambda lb: np.sum(np.all(occ >= lb[:, None, :], axis=-1), axis=1)  # noqa: E731
    nxt = srt[ar, np.minimum(k, B - 1), :]                                       # (k+1)-th smallest
    inside = np.sum(np.all((occ >= lo2[:, None, :]) & (occ <= hi2[:, None, :]), axis=-1), axis=1)
    lo3, hi3 = srt[ar, np.minimum(k2, B - 1), :], srt[ar, np.maximum(B - k2 - 1, 0), :]
    inside_next = np.sum(np.all((occ >= lo3[:, None, :]) & (occ <= hi3[:, None, :]), axis=-1), axis=1)
    c3 = bool(np.all((k >= 4) & (k <= 26)) and np.all(all_ge(lower_k) >= 975) and np.all(all_ge(nxt) < 975)
              and np.all(inside >= 950) and np.all(inside_next < 950))
    # ---- check C4
    tol = 1e-15
    c4 = bool(np.all(out['M1'][0] <= out['M0'][0] + tol) and np.all(out['M1'][1] <= out['M0'][1] + tol)
              and np.array_equal(out['M2'][1], out['M1'][1])
              and np.all((k < 5) | (out['M2'][0] >= out['M1'][0] - tol)))
    return out, k, k2, c3, c4


def run_cell(N, rows, chosen, rng, prior, block=BLOCK, check_support=None):
    persons = N.shape[0]
    lo = {e: np.empty(persons) for e in METHODS_U + METHODS_SEL}
    hi = {e: np.empty(persons) for e in METHODS_U + METHODS_SEL}
    ks, k2s = np.empty(persons, dtype=int), np.empty(persons, dtype=int)
    c3_all, c4_all = True, True
    for b0 in range(0, persons, block):
        sl = slice(b0, min(b0 + block, persons))
        R = s14.draws(rng, N[sl] + prior, B)
        assert float(np.max(np.abs(R.sum(axis=-1) - 1))) <= 1e-12
        if check_support is not None:
            assert np.all(R[:, :, check_support == 0] == 0), 'oracle draw off the support'
        occ = s14.policy_occ(R)
        res, k, k2, c3, c4 = block_intervals(occ, chosen[sl])
        for e, (a, b) in res.items():
            lo[e][sl], hi[e][sl] = a, b
        ks[sl], k2s[sl] = k, k2
        c3_all &= c3
        c4_all &= c4
    assert c3_all, 'C3 failed'
    assert c4_all, 'C4 failed'
    tv = true_values(rows)
    U, width = tv.max(), tv.max() - tv.min()
    out = {}
    for e in METHODS_U:
        out[e] = s14.interval_scores(lo[e], hi[e], np.full(persons, U), width)
    for e in METHODS_SEL:
        out[e] = s14.interval_scores(lo[e], hi[e], tv[chosen], width)
    cov = {e: (lo[e] <= U) & (U <= hi[e]) for e in METHODS_U}
    above = {e: lo[e] > U for e in METHODS_U}
    below = {e: hi[e] < U for e in METHODS_U}
    out['paired_M0_to_M2'] = {
        'M0_above_M2_covers': int(np.sum(above['M0'] & cov['M2'])),
        'M0_above_M2_above': int(np.sum(above['M0'] & above['M2'])),
        'M0_covers_M2_below': int(np.sum(cov['M0'] & below['M2'])),
        'M0_covers_M2_above': int(np.sum(cov['M0'] & above['M2'])),
        'M0_below_M2_covers': int(np.sum(below['M0'] & cov['M2'])),
        'M0_below_M2_below': int(np.sum(below['M0'] & below['M2']))}
    out['M2_k'] = {'mean': float(ks.mean()), 'min': int(ks.min()), 'max': int(ks.max()),
                   'share_at_4': float(np.mean(ks == 4))}
    out['S2_k'] = {'mean': float(k2s.mean()), 'min': int(k2s.min()), 'max': int(k2s.max())}
    out['M2_over_M0_length'] = out['M2']['mean_length'] / out['M0']['mean_length']
    out['M1_over_M0_length'] = out['M1']['mean_length'] / out['M0']['mean_length']
    return out


def simulate(i, persons=PERSONS, seed_seq=None):
    (name, dlab, rows), D = CELLS[i]
    seq = seed_seq if seed_seq is not None else np.random.SeedSequence(SEED).spawn(len(CELLS))[i]
    rng = np.random.default_rng(seq)
    p0, p1 = s13.floats(rows[0]), s13.floats(rows[1])
    s_from, a_obs, e_to, day = r7.simulate_person(rng, p0, p1, r7.stationary((p0 + p1) / 2), persons * D)
    return s13.counts(s_from, a_obs, e_to, day // D, persons)


def evaluate(cells):
    def c(world, d, D, col='registered'):
        return next(x for x in cells if x['world'] == world and x['d'] == d and x['days'] == D)[col]

    def cov(world, d, D, m, col='registered'):
        return c(world, d, D, col)[m]['coverage']
    rev = ('R007-rev', '1/10')
    hard = [rev, ('near-tie', '1/20')]
    dec = [(x['world'], x['d'], x['days']) for x in cells if x['world'] != 'O3']
    assert len(dec) == 15
    m2_hard = [cov(w, d, D, 'M2') for w, d in hard for D in DAYS]
    preds = {
        'P1': all(cov(*rev, D, 'M0') < CAL and c(*rev, D)['M0']['miss_above'] > c(*rev, D)['M0']['miss_below']
                  for D in (20, 40)),
        'P2a': cov('near-tie', '1/20', 20, 'M0') < CAL,
        'P2b': cov('near-tie', '1/20', 86, 'M0') > cov('near-tie', '1/20', 20, 'M0'),
        'P3': all(cov(*rev, D, 'M1') > CONS for D in DAYS),
        'P4': all(v >= CAL for v in m2_hard),
        'P5': sum(v <= CONS for v in m2_hard) >= 4,
        'P6a': all(c(w, d, D)['M2_over_M0_length'] <= WIDTH_CAP for w, d, D in dec),
        'P6b': c(*rev, 20)['M1_over_M0_length'] > WIDTH_CAP,
        'P7a': (cov('O3', '-', 20, 'M2') < CAL
                and c('O3', '-', 20)['M2']['miss_below'] > c('O3', '-', 20)['M2']['miss_above']),
        'P7b': cov('O3', '-', 20, 'M2', 'oracle') >= CAL,
        'P8a': all(cov(w, d, D, 'S2') >= CAL for w, d, D in dec),
        'P8b': cov(*rev, 20, 'S0') < CAL,
    }
    m2_fail = [f'{w} {d} D={D}' for w, d, D in dec if cov(w, d, D, 'M2') < CAL]
    m1_fail = [f'{w} {d} D={D}' for w, d, D in dec if cov(w, d, D, 'M1') < CAL]
    wide = [f'{w} {d} D={D}' for w, d, D in dec if c(w, d, D)['M2_over_M0_length'] > WIDTH_CAP]
    if m1_fail:
        row = 4
    elif m2_fail:
        row = 3
    elif wide:
        row = 2
    else:
        row = 1
    return {'predictions': preds, 'row': row, 'M2_undercover_cells': m2_fail, 'M1_undercover_cells': m1_fail,
            'M2_wider_than_cap_cells': wide}


def fmt(r):
    return f"{r['coverage']:.3f} ({r['miss_above']:.3f}/{r['miss_below']:.3f})"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--json')
    ap.add_argument('--smoke', action='store_true')
    args = ap.parse_args()
    t0 = time.time()
    print('R-015: an interval for the top of a person\'s capacity that accounts for the max. '
          'Synthetic worlds only; no human data.')
    print(f'python {sys.version.split()[0]}, numpy {np.__version__}')
    hashes = {'r014_sim.py': sha(os.path.join(R014, 'r014_sim.py')),
              'r013_sim.py': sha(os.path.join(PARENT, 'r013-plug-in-regret', 'r013_sim.py')),
              'prereg_exact.py': sha(os.path.join(PARENT, 'r013-plug-in-regret', 'prereg_exact.py')),
              'r011_sim.py': sha(os.path.join(PARENT, 'r011-long-run', 'r011_sim.py')),
              'estimation_sim.py': sha(os.path.join(PARENT, 'estimation_sim.py'))}
    for k, v in hashes.items():
        print(f'  sha256 {k}: {v}')
    c1r, c1e, c1n = check_c1()
    print(f'C1 R-014 C1 rerun: {c1r:.2e} (random kernels), {c1e:.2e} (exact, five worlds); '
          f'near-tie world, 8 policies vs exact fractions: {c1n:.2e}')
    if args.smoke:
        for wi, (name, dlab, rows) in enumerate(WORLDS):
            N = simulate(wi * 3, persons=20, seed_seq=np.random.SeedSequence([1, wi]))
            _, chosen, _, _ = s13.plug_in(N)
            S = s14.support_of(rows)
            out = run_cell(N, rows, chosen, np.random.default_rng([1, 10 + wi]), 0.5 * np.ones_like(S), block=7)
            assert set(METHODS_U + METHODS_SEL) <= set(out)
            if name == 'O3':
                ch_or = s14.choose(s14.policy_occ(s14.post_mean(N, 0.5 * S)))
                run_cell(N, rows, ch_or, np.random.default_rng([1, 20 + wi]), 0.5 * S, block=7, check_support=S)
        print('smoke: one 20-person non-registered cell per world ran (O3 under both priors), with checks C3 '
              'and C4; no rates printed')
        return
    seq_main = np.random.SeedSequence([SEED, 1]).spawn(len(CELLS))
    seq_or = np.random.SeedSequence([SEED, 2]).spawn(len(CELLS))
    cells, c2_worst = [], 0.0
    for i, ((name, dlab, rows), D) in enumerate(CELLS):
        N = simulate(i)
        S = s14.support_of(rows)
        assert np.all(N[:, S == 0] == 0), 'a structurally impossible transition occurred'
        if D == 86:
            c2_worst = max(c2_worst, s13.check_c4(N, rows))
        _, chosen, _, _ = s13.plug_in(N)
        tv = true_values(rows)
        cell = {'world': name, 'd': dlab, 'days': D, 'persons': int(N.shape[0]),
                'U': float(tv.max()), 'L': float(tv.min()), 'width': float(tv.max() - tv.min()),
                'registered': run_cell(N, rows, chosen, np.random.default_rng(seq_main[i]), 0.5 * np.ones_like(S))}
        if name == 'O3':
            ch_or = s14.choose(s14.policy_occ(s14.post_mean(N, 0.5 * S)))
            cell['oracle'] = run_cell(N, rows, ch_or, np.random.default_rng(seq_or[i]), 0.5 * S, check_support=S)
        cells.append(cell)
        print(f'  cell {i + 1:2d}/18 {name} {dlab} D={D} done ({time.time() - t0:.0f} s)', flush=True)
    assert c2_worst <= 5, c2_worst
    print(f'C2 D=86 pooled transition frequencies vs true rows: max |z| = {c2_worst:.2f} (bound 5); '
          'no impossible transition in any cell')
    print('C3 band properties held for every person in every cell; C4 bound orderings held for every person')
    print(f'\nResults ({PERSONS} persons per cell, B = {B} draws). U coverage (wholly above / wholly below), '
          'and mean length / capacity width:')
    print(f"{'world':>15} {'D':>3} | {'M0 registered':>19} {'M1 Bonferroni':>19} {'M2 simultaneous':>19} | "
          f"{'M0 len':>6} {'M1 len':>6} {'M2 len':>6} {'M2/M0':>5} | {'k mean [min,max]':>17}")
    for c in cells:
        for col in ('registered', 'oracle'):
            if col not in c:
                continue
            r = c[col]
            lab = c['world'] + ' ' + c['d'] + (' oracle' if col == 'oracle' else '')
            print(f"{lab:>15} {c['days']:>3} | {fmt(r['M0']):>19} {fmt(r['M1']):>19} {fmt(r['M2']):>19} | "
                  f"{r['M0']['mean_length_over_width']:6.2f} {r['M1']['mean_length_over_width']:6.2f} "
                  f"{r['M2']['mean_length_over_width']:6.2f} {r['M2_over_M0_length']:5.2f} | "
                  f"{r['M2_k']['mean']:5.1f} [{r['M2_k']['min']:2d},{r['M2_k']['max']:2d}]")
    print('\nChosen policy (reported separately): theta_sel coverage (wholly above / below), S0 and S2; S2 length / width')
    for c in cells:
        for col in ('registered', 'oracle'):
            if col not in c:
                continue
            r = c[col]
            lab = c['world'] + ' ' + c['d'] + (' oracle' if col == 'oracle' else '')
            print(f"{lab:>15} {c['days']:>3} | S0 {fmt(r['S0']):>19}  S2 {fmt(r['S2']):>19} | "
                  f"S0 len {r['S0']['mean_length_over_width']:5.2f}  S2 len {r['S2']['mean_length_over_width']:5.2f}")
    print('\nPaired moves M0 -> M2 (persons):')
    for c in cells:
        for col in ('registered', 'oracle'):
            if col in c:
                lab = c['world'] + ' ' + c['d'] + (' oracle' if col == 'oracle' else '')
                print(f"{lab:>15} {c['days']:>3} | " + ', '.join(f'{k} {v}' for k, v in c[col]['paired_M0_to_M2'].items()))
    ev = evaluate(cells)
    print('\nPredictions: ' + ', '.join(f"{k} {'held' if v else 'failed'}" for k, v in ev['predictions'].items()))
    print(f"Decision: row {ev['row']}. M2 below {CAL}: {', '.join(ev['M2_undercover_cells']) or 'none'}; "
          f"M1 below {CAL}: {', '.join(ev['M1_undercover_cells']) or 'none'}; "
          f"M2 longer than {WIDTH_CAP} x M0: {', '.join(ev['M2_wider_than_cap_cells']) or 'none'}")
    print(f'Elapsed {time.time() - t0:.1f} s')
    if args.json:
        doc = {'entry': 'R-015', 'seed': SEED, 'draws': B, 'python': sys.version.split()[0],
               'numpy': np.__version__, 'sha256': hashes,
               'checks': {'C1_random': c1r, 'C1_exact': c1e, 'C1_near_tie': c1n, 'C2_max_z': c2_worst,
                          'C3': True, 'C4': True},
               'cells': cells, 'evaluation': ev}
        with open(args.json, 'w') as fh:
            json.dump(doc, fh, indent=1)
            fh.write('\n')


if __name__ == '__main__':
    main()
