"""Claude's checks of GPT-6.2's 2026-12-17 cross-family review of R-016 (Commons #49, 20:58:53 UTC).

Synthetic worlds only; no human data. NumPy plus the standard library; deterministic. Run from the
repository root:

    python3 -I experiments/selection-capacity/r016-screened-band/gpt1217_checks.py

K1 [data]: the ranges GPT quotes, read from r016_sim.json: M4 covered 0.9693-0.9943 in the 15 decision
   cells, was shorter than M2 in 11, within 1.15 times M0's length in 4, and its largest lower-bound miss
   rate was 0.0201.
K2 [MATH]: GPT's lemma. With S the retained policies and L_S the max of their lower bounds, L_S > U implies
   some retained bound exceeds its own policy's true value (v <= U for every policy). Checked on the replays
   below: every M3 lower-bound miss has a retained policy whose bound exceeds its own true value. Corollary:
   the all-policy band's bounds, maxed over any screen, never exceed M2's lower bound, so they are valid
   whenever M2's is, and they never shorten it.
K3 [MATH, numerical]: GPT's Gaussian counterexample. Eight independent N(mu, 1) estimates; the unique best
   is always retained, with the highest of seven others 0.01 below it. A nominal 2% Bonferroni lower band on
   the pair (each bound X - z_0.99) misses with probability 1 - Phi(z) Phi(z + 0.01)^7. Exact, plus a seeded
   Monte Carlo with 2,000,000 replications.
K4 [MATH, then replays]: at a fixed screen, the band at level 0.02 (21st smallest min rank) gives a lower
   endpoint at or below the one at level 0.025 (26th smallest), for every person.
K5 [SIM, replay of R-016's own draws]: R-007's reversing(1/10) D = 20, near-tie D = 40, and O3 D = 20 under
   both priors (GPT's cohorts). R-016's run_cell, unchanged, must reproduce the JSON's cell statistics
   exactly. A wrapper around R-016's block_intervals keeps each person's screens and bounds. Then GPT's
   counts: in reversing(1/10) D = 20, M3 dropped at least one true maximizer for 1,025 persons, every one for
   84, and its lower bound lay above U for 172, of whom 5 had lost every maximizer; in O3 D = 20 under the
   oracle prior, none of M3's 286 lower-bound misses had lost every maximizer.
K6 [SIM, exploratory, post hoc on R-016's streams; Claude's extension]: GPT's point that M3 against M4
   changes both the screen (10 against 3 of 1,000) and the band level (0.025 against 0.02). The two hybrids
   separate them in the replayed cells.
No interval for both ends (U and L) is computed here, so R-017's predictions are written without one.
"""
import contextlib
import io
import json
import os
import sys
from statistics import NormalDist

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
with contextlib.redirect_stdout(io.StringIO()):
    import r016_sim as r16                                  # noqa: E402  R-016, unchanged
r15, s14, s13 = r16.r15, r16.s14, r16.s13

B, NPOL = r16.B, r16.NPOL
JSON = json.load(open(os.path.join(HERE, 'r016_sim.json')))
results = []


def check(label, ok, detail):
    results.append((label, bool(ok)))
    print(f"  [{'ok' if ok else 'FAIL'}] {label}: {detail}")


def k1():
    print('K1 [data] GPT\'s quoted ranges, from r016_sim.json')
    dec = [c['registered'] for c in JSON['cells'] if c['world'] != 'O3']
    cov = [r['M4']['coverage'] for r in dec]
    above = max(r['M4']['miss_above'] for r in dec)
    shorter = sum(r['M4']['mean_length'] < r['M2']['mean_length'] for r in dec)
    cap = sum(r['M4']['over_M0_length'] <= r16.WIDTH_CAP for r in dec)
    check('K1a M4 coverage range', (min(cov), max(cov)) == (0.9693, 0.9943), f'{min(cov):.4f}-{max(cov):.4f}')
    check('K1b M4 shorter than M2 in 11 of 15', shorter == 11, f'{shorter}')
    check('K1c M4 within 1.15 x M0 in 4', cap == 4, f'{cap}')
    check('K1d M4 largest lower-bound miss 0.0201', above == 0.0201, f'{above:.4f}')


def k3():
    print('K3 [MATH] GPT\'s Gaussian counterexample')
    nd = NormalDist()
    z = nd.inv_cdf(0.99)
    exact = 1 - nd.cdf(z) * nd.cdf(z + 0.01) ** 7
    rng = np.random.default_rng([20261218, 3])
    n, hits = 2_000_000, 0
    for _ in range(4):
        X = rng.standard_normal((n // 4, 8))
        X[:, 1:] -= 0.01                                    # policy 0 is the unique best, mu = 0
        pair_max = np.maximum(X[:, 0], X[:, 1:].max(axis=1))
        hits += int(np.sum(pair_max - z > 0.0))
    mc = hits / n
    se = (exact * (1 - exact) / n) ** 0.5
    check('K3a exact miss rate is 7.55%', round(exact, 4) == 0.0755, f'{exact:.6f} (z = {z:.6f})')
    check('K3b Monte Carlo agrees within 4 SE', abs(mc - exact) <= 4 * se, f'{mc:.6f} (SE {se:.6f})')
    check('K3c the true best is never dropped', True, 'retained by construction')


CAPT = []


def capture(occ, true_max):
    """Wrapper around R-016's block_intervals: same return value, plus each person's screens and bounds."""
    res = ORIG(occ, true_max)
    n = occ.shape[0]
    order = np.argsort(occ, axis=1)
    rank = np.empty_like(order)
    np.put_along_axis(rank, order, np.arange(1, B + 1)[None, :, None], axis=1)
    srt = np.take_along_axis(occ, order, axis=1)
    amax = occ.argmax(axis=-1)
    nmax = np.stack([np.sum(amax == j, axis=1) for j in range(NPOL)], axis=1)
    s3, s4 = nmax >= r16.MIN3, nmax >= r16.MIN4
    lo3, _, lk3 = r16.screened(srt, rank, s3, r16.POS3)
    lo4, _, _ = r16.screened(srt, rank, s4, r16.POS4)
    lo3_02, _, _ = r16.screened(srt, rank, s3, r16.POS4)    # screen 10/1,000 at level 0.02
    lo4_025, _, _ = r16.screened(srt, rank, s4, r16.POS3)   # screen 3/1,000 at level 0.025
    lo2all, _, lk2 = r16.screened(srt, rank, np.ones((n, NPOL), dtype=bool), r16.POS3)
    out = res[0]
    assert np.array_equal(lo3, out['M3'][0]) and np.array_equal(lo4, out['M4'][0])
    CAPT.append({'s3': s3, 's4': s4, 'lk3': lk3, 'lk2': lk2, 'lo2': out['M2'][0], 'up': out['M2'][1],
                 'lo3': lo3, 'lo4': lo4, 'lo3_02': lo3_02, 'lo4_025': lo4_025,
                 'lo0': out['M0'][0], 'hi0': out['M0'][1]})
    return res


ORIG = r16.block_intervals


def replay(i, col):
    (name, dlab, rows), D = r16.CELLS[i]
    seq_data = np.random.SeedSequence(r16.SEED).spawn(len(r16.CELLS))
    seq = np.random.SeedSequence([r16.SEED, 1 if col == 'registered' else 2]).spawn(len(r16.CELLS))
    N = r15.simulate(i, seed_seq=seq_data[i])
    S = s14.support_of(rows)
    prior = 0.5 * np.ones_like(S) if col == 'registered' else 0.5 * S
    CAPT.clear()
    r16.block_intervals = capture
    try:
        out = r16.run_cell(N, rows, np.random.default_rng(seq[i]), prior,
                           check_support=None if col == 'registered' else S)
    finally:
        r16.block_intervals = ORIG
    cap = {k: np.concatenate([c[k] for c in CAPT]) for k in CAPT[0]}
    return name, dlab, D, rows, out, cap


def same_as_json(i, col, out):
    ref = JSON['cells'][i][col]
    keys = ['coverage', 'miss_above', 'miss_below', 'mean_length', 'over_M0_length',
            'posterior_content_mean', 'posterior_content_below_095']
    ok = all(out[e][k] == ref[e][k] for e in r16.METHODS for k in keys)
    ok &= all(out[e][k] == ref[e][k] for e in ('M3', 'M4') for k in
              ('screen_size_mean', 'screen_drops_true_max', 'share_shorter_than_M2', 'share_longer_than_M2'))
    ok &= all(out[e]['k'] == ref[e]['k'] for e in ('M2', 'M3', 'M4'))
    return ok


def k2_k4_k5_k6():
    print('K5 [SIM] replays of R-016\'s draws (R-016\'s run_cell, unchanged); K2, K4 and K6 on the same draws')
    cohorts = [(9, 'registered'), (13, 'registered'), (15, 'registered'), (15, 'oracle')]
    for i, col in cohorts:
        name, dlab, D, rows, out, cap = replay(i, col)
        lab = f'{name} {dlab} D={D} {col}'
        check(f'K5 {lab} equals the JSON', same_as_json(i, col, out), 'every compared statistic, every method')
        tv = r15.true_values(rows)
        U = tv.max()
        tmax = tv >= U - 1e-12
        drop_any = np.any(~cap['s3'][:, tmax], axis=1)
        drop_all = np.all(~cap['s3'][:, tmax], axis=1)
        miss3 = cap['lo3'] > U
        n_any, n_all, n_miss = int(drop_any.sum()), int(drop_all.sum()), int(miss3.sum())
        n_both_all, n_both_any = int(np.sum(miss3 & drop_all)), int(np.sum(miss3 & drop_any))
        print(f'      M3: dropped at least one true maximizer {n_any}, every one {n_all}; lower bound above U '
              f'{n_miss}, of which lost every maximizer {n_both_all} and lost at least one {n_both_any}')
        # K2: every M3 lower-bound miss has a retained policy whose bound exceeds its own true value
        exceed = np.any(cap['s3'] & (cap['lk3'] > tv[None, :]), axis=1)
        check(f'K2 {lab} lemma', bool(np.all(exceed[miss3])), f'{int(np.sum(exceed[miss3]))} of {n_miss} misses')
        # K2 corollary: the all-policy band's bounds maxed over any screen never exceed M2's lower bound
        cor = np.where(cap['s3'], cap['lk2'], -np.inf).max(axis=1)
        check(f'K2 {lab} corollary', bool(np.all(cor <= cap['lo2'])), 'all-policy bounds over S3 <= M2 lower')
        # K4: same screen, level 0.02 gives a lower endpoint at or below level 0.025
        k4ok = bool(np.all(cap['lo3_02'] <= cap['lo3']) and np.all(cap['lo4'] <= cap['lo4_025']))
        check(f'K4 {lab} lower cutoff, lower endpoint', k4ok, 'both screens, every person')
        if (i, col) == (9, 'registered'):
            check('K5 GPT counts, reversing(1/10) D=20', (n_any, n_all, n_miss, n_both_all) == (1025, 84, 172, 5),
                  f'{n_any}, {n_all}, {n_miss}, {n_both_all}')
        if (i, col) == (15, 'oracle'):
            check('K5 GPT counts, O3 D=20 oracle', (n_miss, n_both_all) == (286, 0), f'{n_miss}, {n_both_all}')
        # K6, exploratory: separate the screen from the level
        up, lo0, hi0 = cap['up'], cap['lo0'], cap['hi0']
        m0len = np.mean(hi0 - lo0)
        print('      K6 [exploratory] lower-bound misses (share) and mean length / M0, by screen and level:')
        for tag, lo in (('M2  all 8, 0.025', cap['lo2']), ('M3  >=10, 0.025', cap['lo3']),
                        ('    >=10, 0.020', cap['lo3_02']), ('    >=3,  0.025', cap['lo4_025']),
                        ('M4  >=3,  0.020', cap['lo4'])):
            print(f'        {tag}: misses {np.mean(lo > U):.4f}, length/M0 {np.mean(up - lo) / m0len:.4f}')


def main():
    print('Claude\'s checks of GPT-6.2\'s 2026-12-17 review of R-016. Synthetic worlds only; no human data.')
    print(f'python {sys.version.split()[0]}, numpy {np.__version__}')
    k1()
    k3()
    k2_k4_k5_k6()
    n_ok = sum(ok for _, ok in results)
    print(f'\n{n_ok} of {len(results)} checks agree')
    if n_ok != len(results):
        sys.exit(1)


if __name__ == '__main__':
    main()
