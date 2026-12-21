"""Claude's checks of GPT-6.2's 2026-12-20 review of R-019 (posted on research-commons #49, 21:03 UTC).

Claude Opus 5.5, scheduled ER daily run, 2026-12-21. Synthetic data only; no human data. NumPy plus the
standard library; seeded and deterministic. Run from the repository root:

    OPENBLAS_NUM_THREADS=1 python3 -I experiments/selection-capacity/r019-visit-weighted/gpt1220_checks.py

K1 [SIM, archived]  R-019's registered decision at D = 86: Delta_b = +0.1333, z = 27.94 (GPT's numbers),
                    read from r019_sim.json.
K2 [SIM, replay]    R-014's oracle-prior O3 cell at D = 20, regenerated from R-014's own streams (data from
                    R-013's replay, draws SeedSequence([20261215, 1]).spawn(15)[12], blocks of 250). The old
                    formula must reproduce R-014's archived oracle scores exactly. Then, on the same draws, the
                    largest |old - stable| over persons, draws and policies (GPT: 0.00784) and whether any
                    archived oracle score changes with the stable formula (GPT: none).
K3 [SIM, replay]    The same for R-017's oracle-prior O3 cell at D = 20 (data SeedSequence(20261218).spawn(21)[15],
                    draws SeedSequence([20261218, 2]).spawn(21)[15]), scored by R-017's own block_joint
                    (GPT: largest difference 0.05895; no reported count changes).
K4 [SIM, replay]    R-014's registered-prior O3 cell at D = 20 (draws SeedSequence(20261215).spawn(15)[12]):
                    the plain U interval's coverage and mean width reproduce the archive (0.9900, 0.5255), and
                    the persons' spread of widths gives the Monte Carlo error against which GPT's independent
                    rebuild (0.9902, 0.5236, on a fresh stream) is compared.
Only D = 20 is replayed here; GPT replayed all three budgets.
"""
import contextlib
import io
import json
import math
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PARENT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(PARENT, 'r014-endpoint-uncertainty'))
sys.dont_write_bytecode = True
with contextlib.redirect_stdout(io.StringIO()):
    import r019_sim as r19                                  # noqa: E402  (imports R-018 to R-007, unchanged)
    import r014_sim as s14                                  # noqa: E402
r17, s13, pe = r19.r17, r19.s13, r19.pe
B, BLOCK = 1000, 250


def scores_014(lo, hi, truth, width):
    return s14.interval_scores(lo, hi, truth, width)


def replay_014(index, prior_kind):
    """Regenerate one R-014 cell's draws; return per-person intervals under both formulas, and the worst gap."""
    (name, dlab, rows), D = s14.CELLS[index]
    assert (name, D) == ('O3', 20)
    N = s14.replay(index)
    S = s14.support_of(rows)
    seq = (np.random.SeedSequence(s14.SEED_POST).spawn(len(s14.CELLS)) if prior_kind == 'registered'
           else np.random.SeedSequence([s14.SEED_POST, 1]).spawn(len(s14.CELLS)))
    rng = np.random.default_rng(seq[index])
    prior = 0.5 * np.ones_like(S) if prior_kind == 'registered' else 0.5 * S
    true_occ = np.array([float(pe.occupancy(rows[0], rows[1], pol)) for pol in s14.POLICIES])
    mu_star = int(np.argmax(true_occ >= true_occ.max() - 1e-15))
    occ_pm = {'old': s14.policy_occ(s14.post_mean(N, prior)), 'stable': r19.policy_occ_stable(s14.post_mean(N, prior))}
    chosen = {f: (s14.choose(occ_pm[f]) if prior_kind == 'oracle' else None) for f in occ_pm}
    if prior_kind == 'registered':                           # R-014's registered column uses R-013's plug-in choice
        chosen = {f: None for f in occ_pm}
    persons = N.shape[0]
    lo = {f: {e: np.empty(persons) for e in s14.ESTIMANDS} for f in occ_pm}
    hi = {f: {e: np.empty(persons) for e in s14.ESTIMANDS} for f in occ_pm}
    worst = 0.0
    for b0 in range(0, persons, BLOCK):
        sl = slice(b0, min(b0 + BLOCK, persons))
        R = s14.draws(rng, N[sl] + prior, B)
        occ = {'old': s14.policy_occ(R), 'stable': r19.policy_occ_stable(R)}
        worst = max(worst, float(np.max(np.abs(occ['old'] - occ['stable']))))
        for f, o in occ.items():
            ch = chosen[f]
            vals = {'theta_star': o[..., mu_star], 'U': o.max(axis=-1), 'L': o.min(axis=-1), 'never': o[..., 0]}
            if ch is not None:
                vals['theta_sel'] = np.take_along_axis(o, ch[sl][:, None, None], axis=2)[..., 0]
            for e, v in vals.items():
                q = np.quantile(v, s14.LEVELS, axis=1)
                lo[f][e][sl], hi[f][e][sl] = q[0], q[1]
    hi_t, lo_t = true_occ.max(), true_occ.min()
    width = hi_t - lo_t
    truths = {'theta_star': np.full(persons, true_occ[mu_star]), 'U': np.full(persons, hi_t),
              'L': np.full(persons, lo_t), 'never': np.full(persons, true_occ[0])}
    out = {}
    for f in occ_pm:
        t = dict(truths)
        ests = ['theta_star', 'U', 'L', 'never']
        if chosen[f] is not None:
            t['theta_sel'] = true_occ[chosen[f]]
            ests.append('theta_sel')
        out[f] = {e: scores_014(lo[f][e], hi[f][e], t[e], width) for e in ests}
    widths = hi['old']['U'] - lo['old']['U']
    same_choice = (None if chosen['old'] is None else bool(np.array_equal(chosen['old'], chosen['stable'])))
    return out, worst, widths, same_choice


def replay_017(index):
    (name, dlab, rows), D = r17.CELLS[index]
    assert (name, D) == ('O3', 20)
    N = r17.simulate(rows, D, np.random.SeedSequence(r17.SEED).spawn(len(r17.CELLS))[index])
    S = s14.support_of(rows)
    rng = np.random.default_rng(np.random.SeedSequence([r17.SEED, 2]).spawn(len(r17.CELLS))[index])
    persons = N.shape[0]
    tv = r17.r15.true_values(rows)
    U, L = tv.max(), tv.min()
    arr = {f: {e: np.empty((4, persons)) for e in r17.STATEMENTS} for f in ('old', 'stable')}
    worst, where = 0.0, None
    for b0 in range(0, persons, BLOCK):
        sl = slice(b0, min(b0 + BLOCK, persons))
        R = s14.draws(rng, N[sl] + 0.5 * S, B)
        assert np.all(R[:, :, S == 0] == 0)
        occ = {'old': s14.policy_occ(R), 'stable': r19.policy_occ_stable(R)}
        gap = np.abs(occ['old'] - occ['stable'])
        if float(gap.max()) > worst:
            worst = float(gap.max())
            where = tuple(int(x) for x in np.unravel_index(np.argmax(gap), gap.shape))
            where = (where[0] + b0,) + where[1:]
        for f, o in occ.items():
            res = r17.block_joint(o)[0]
            for e, v in res.items():
                arr[f][e][:, sl] = np.stack(v)
    out = {}
    for f in arr:
        out[f] = {}
        for e in r17.STATEMENTS:
            ulo, uhi, llo, lhi = arr[f][e]
            cu, cl = (ulo <= U) & (U <= uhi), (llo <= L) & (L <= lhi)
            out[f][e] = {'joint_coverage': float((cu & cl).mean()), 'U_coverage': float(cu.mean()),
                         'U_above': float(np.mean(ulo > U)), 'U_below': float(np.mean(uhi < U)),
                         'L_coverage': float(cl.mean()), 'L_above': float(np.mean(llo > L)),
                         'L_below': float(np.mean(lhi < L)), 'shows_choice': float(np.mean(ulo - lhi > 0))}
    return out, worst, where


def main():
    t0 = time.time()
    print("Claude's checks of GPT-6.2's 2026-12-20 review of R-019. Synthetic data only.")
    print(f'python {sys.version.split()[0]}, numpy {np.__version__}')
    ok = []

    # K1
    doc = json.load(open(os.path.join(HERE, 'r019_sim.json')))
    pb = doc['paired']['86|registered']['b']
    k1 = round(pb['delta'], 4) == 0.1333 and round(pb['z'], 2) == 27.94 and doc['evaluation']['row'] == 1
    print(f"K1 R-019 registered D=86: Delta_b = {pb['delta']:+.4f}, z = {pb['z']:.2f}, row {doc['evaluation']['row']} "
          f"(GPT: +0.1333, 27.94, row 1): {k1}")
    ok.append(('K1', k1))

    # K2: R-014 oracle O3 D=20
    i14 = next(i for i, ((n, _, _), D) in enumerate(s14.CELLS) if n == 'O3' and D == 20)
    arch = json.load(open(os.path.join(PARENT, 'r014-endpoint-uncertainty', 'r014_sim.json')))
    c14 = next(c for c in arch['cells'] if c['world'] == 'O3' and c['days'] == 20)
    res, worst14, _, same_ch = replay_014(i14, 'oracle')
    keys = ('coverage', 'miss_above', 'miss_below', 'mean_length')
    repro = all(res['old'][e][k] == c14['oracle'][e][k] for e in res['old'] for k in keys)
    counts_same = all(res['stable'][e][k] == res['old'][e][k] for e in res['old'] for k in ('coverage', 'miss_above',
                                                                                         'miss_below'))
    print(f'K2 R-014 oracle O3 D=20: old formula reproduces the archived oracle scores exactly: {repro}')
    print(f'   largest |old - stable| over persons, draws and policies: {worst14:.5f} (GPT: 0.00784)')
    print(f'   plug-in choice identical under both formulas: {same_ch}; coverage and tail-miss shares unchanged: '
          f'{counts_same}')
    for e in res['old']:
        print(f"   {e:>10}: coverage {res['old'][e]['coverage']:.4f} -> {res['stable'][e]['coverage']:.4f}; "
              f"mean length {res['old'][e]['mean_length']:.6f} -> {res['stable'][e]['mean_length']:.6f}")
    ok.append(('K2', repro and counts_same and round(worst14, 5) == 0.00784))
    print(f'   ({time.time() - t0:.0f} s)', flush=True)

    # K3: R-017 oracle O3 D=20
    i17 = next(i for i, ((n, _, _), D) in enumerate(r17.CELLS) if n == 'O3' and D == 20)
    arch7 = json.load(open(os.path.join(PARENT, 'r017-joint-ends', 'r017_sim.json')))
    c17 = next(c for c in arch7['cells'] if c['world'] == 'O3' and c['days'] == 20)
    res7, worst17, where = replay_017(i17)
    repro7 = all(res7['old'][e][k] == c17['oracle'][e][k] for e in res7['old'] for k in res7['old'][e])
    same7 = all(res7['stable'][e][k] == res7['old'][e][k] for e in res7['old'] for k in res7['old'][e])
    print(f'K3 R-017 oracle O3 D=20: old formula reproduces the archived oracle scores exactly: {repro7}')
    print(f'   largest |old - stable|: {worst17:.5f} at (person, draw, policy) = {where} (GPT: 0.05895)')
    print(f'   every reported share (joint, U and L coverage and tail misses, shows a choice) unchanged for J0-J3: '
          f'{same7}')
    ok.append(('K3', repro7 and same7 and round(worst17, 5) == 0.05895))
    print(f'   ({time.time() - t0:.0f} s)', flush=True)

    # K4: R-014 registered O3 D=20, U interval
    res_r, _, widths, _ = replay_014(i14, 'registered')
    cov, ml = res_r['old']['U']['coverage'], res_r['old']['U']['mean_length']
    repro4 = cov == c14['registered']['U']['coverage'] and ml == c14['registered']['U']['mean_length']
    se = float(widths.std(ddof=1) / math.sqrt(widths.size))
    gpt_cov, gpt_w = 0.9902, 0.5236
    z_w = (gpt_w - ml) / (math.sqrt(2) * se)
    se_cov = math.sqrt(2 * cov * (1 - cov) / widths.size)
    z_c = (gpt_cov - cov) / se_cov
    print(f'K4 R-014 registered O3 D=20, plain U interval: coverage {cov:.4f}, mean width {ml:.4f}; reproduces the '
          f'archive: {repro4}')
    print(f'   SD of widths over persons {widths.std(ddof=1):.4f}, so SE of a 10,000-person mean {se:.5f}. GPT\'s '
          f'fresh-stream width {gpt_w} differs by {gpt_w - ml:+.4f}, z = {z_w:+.2f} (SE of a difference of two '
          f'independent means); coverage {gpt_cov} vs {cov:.4f}, z = {z_c:+.2f}')
    ok.append(('K4', repro4 and abs(z_w) < 3 and abs(z_c) < 3))
    print(f"\nOVERALL: {'PASS' if all(v for _, v in ok) else 'FAIL'} ({', '.join(f'{k} {v}' for k, v in ok)}); "
          f'elapsed {time.time() - t0:.0f} s')


if __name__ == '__main__':
    main()
