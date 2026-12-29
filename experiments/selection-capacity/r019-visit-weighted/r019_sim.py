"""R-019: the paired visit-weighted comparison.

Preregistered as R-019 in research-log/prediction-register.md, commit 094063a, before this script was written;
the registration SHA was posted on ER #40 at 2026-12-20 10:06:40 UTC. GPT-6.2's first-ranked step after
R-018. Synthetic worlds only; no human data. NumPy plus the standard library; seeded and deterministic. Run
from the repository root:

    OPENBLAS_NUM_THREADS=1 python3 -I experiments/selection-capacity/r019-visit-weighted/r019_sim.py \
        --json experiments/selection-capacity/r019-visit-weighted/r019_sim.json

Worlds (prereg_r019.py): BV ("both visit", rows rB and rC), OV ("one visits", O3 itself, rows rA and rC) and
SS (a sparse occupancy null, rows rC and rE), at D = 40 and 86, each under the registered prior
(Dirichlet(N + 1/2)) and the support-aware prior (1/2 on the true support only): 12 cells of 10,000 persons.
BV and OV share data streams SeedSequence([20261220, 0, i]) and draw seeds [20261220, 1 + p, i]; SS uses
[20261220, 0, 2 + i] and [20261220, 1 + p, 2 + i] (i = 0 for D = 40, 1 for D = 86; p = 0 registered,
1 support-aware). Per person, R-018's block_tests (imported unchanged) give G51, K51, T and Gm at R-018's
matched levels, read from r018_sim.json and not refitted. New: the paired difference
    e_i = (K_BV,i - Gm_BV,i) - (K_OV,i - Gm_OV,i),  Delta_b = mean e_i,  z = Delta_b / (sd(e_i) / sqrt(n)),
the same for (a) with T and G51, and an audit of draw correlations, posterior SDs and state-0 visits.

Amendment before the run (registered in the register under R-019 after one smoke run that printed no rates):
in OV under the support-aware prior, policies 000 and 010, and 001 and 011, are equal in exact arithmetic in
every draw (the policies at U never reach state 1 there), so their two contrasts are rounding noise. Those two
pairs are dropped from K51 and T in that cell only, by handing R-018's unchanged block_tests the other 26
pairs. Check C6: the dropped pairs' draws are within 1e-9 of 0 for every person, and no kept pair's are, in
any cell.

Second amendment (registered under R-019 after run 1 stopped at C6, with no rates printed): R-014's occ_F
loses precision where a policy cannot reach a state whose drawn row is nearly absorbing. The support-aware cells
compute time in F by the same diagonal cofactors written without subtraction (occ_F_stable, the Markov chain
tree theorem); the registered-prior cells keep R-014's function, and check C7 requires the two to agree within
1e-12 there, for every draw.

--smoke runs check C1 and the pipeline (with checks C2 to C7) on 20-person non-registered cells and prints
no rates.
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

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PARENT = os.path.dirname(HERE)
R018 = os.path.join(PARENT, 'r018-contrast-band')
sys.path.insert(0, R018)
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True                              # leave no __pycache__ in the repository
with contextlib.redirect_stdout(io.StringIO()):
    import r018_sim as r18                                  # noqa: E402  R-018, unchanged
import prereg_r019 as pr                                    # noqa: E402  R-019's exact module (registration)
r17, s14, s13, pe = r18.r17, r18.s14, r18.s13, r18.pe

POLICIES = r18.POLICIES
NPOL, B, BLOCK = r18.NPOL, r18.B, r18.BLOCK
SEED = 20261220
PERSONS = 10000
DAYS = (40, 86)
PRIORS = ('registered', 'support-aware')
WORLDS = dict(pr.WORLDS)                                    # 'BV', 'OV', 'SS' -> (P0 rows, P1 rows)
REG_LEVELS = {40: (3.71385, 323), 86: (3.76033, 332)}       # as written in the registration
Z_CRIT = 1.96
FP_K_CAP, FP_T_CAP = 0.075, 0.005
AT_U = [j for j, p in enumerate(POLICIES) if p[0] == 0]     # prompt 0 in state 0: U in BV and OV
AT_L = [j for j, p in enumerate(POLICIES) if p[0] == 1]
EXT_PAIRS = [(a, b) for a in AT_U for b in AT_L]
GROUPS = ('states 1 and F', 'state 1 only', 'F only', 'none')
TOL_C7 = 1e-12


def occ_F_stable(P):
    """R-014's diagonal cofactors without subtraction (Markov chain tree theorem): equal to occ_F in exact
    arithmetic, since 1 - P[i][i] is the sum of row i's other entries, but every term is a product of
    off-diagonal entries, so a structural zero stays exactly 0 and nothing cancels."""
    p01, p02, p10, p12, p20, p21 = (P[..., 0, 1], P[..., 0, 2], P[..., 1, 0], P[..., 1, 2], P[..., 2, 0],
                                    P[..., 2, 1])
    c0 = p10 * p20 + p10 * p21 + p12 * p20
    c1 = p01 * p20 + p01 * p21 + p02 * p21
    c2 = p01 * p12 + p02 * p10 + p02 * p12
    return c2 / (c0 + c1 + c2)


def policy_occ_stable(R):
    """As R-014's policy_occ, with occ_F_stable."""
    out = np.empty(R.shape[:-3] + (NPOL,))
    for j, pol in enumerate(POLICIES):
        out[..., j] = occ_F_stable(np.stack([R[..., pol[s], s, :] for s in range(3)], axis=-2))
    return out


DEGENERATE = {('OV', 'support-aware'): [((0, 0, 0), (0, 1, 0)), ((0, 0, 1), (0, 1, 1))]}   # the amendment
TOL_DEGENERATE = 1e-9


def sha(path):
    with open(path, 'rb') as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def levels():
    doc = json.load(open(os.path.join(R018, 'r018_sim.json')))
    out = {}
    for D in DAYS:
        cal = doc['calibration'][str(D)]
        tau, j = cal['tau'], cal['j_m']
        assert round(tau, 5) == REG_LEVELS[D][0] and j == REG_LEVELS[D][1], ('C1: R-018 levels', D, tau, j)
        out[D] = (tau, j)
    return out


# ---------- code check C1
def check_c1():
    assert WORLDS['OV'] == tuple(pe.O3), 'C1: OV is not O3'
    Fr = pr.Fr
    want = {'BV': lambda p: Fr(2, 7) if p[0] == 0 else Fr(2, 17), 'OV': lambda p: Fr(2, 7) if p[0] == 0 else Fr(2, 17),
            'SS': lambda p: Fr(2, 17)}
    worst = 0.0
    for name, rows in WORLDS.items():
        for r in rows[0] + rows[1]:
            assert sum(r) == 1 and min(r) >= 0
        v = [pe.occupancy(rows[0], rows[1], p) for p in POLICIES]
        assert all(x == want[name](p) for x, p in zip(v, POLICIES)), (name, v)
        R = np.stack([s13.floats(rows[0]), s13.floats(rows[1])])
        worst = max(worst, float(np.max(np.abs(s14.policy_occ(R) - np.array([float(x) for x in v])))))
        worst = max(worst, float(np.max(np.abs(policy_occ_stable(R) - np.array([float(x) for x in v])))))
    assert worst <= 1e-12, worst
    # C1, second amendment: both formulas against exact Fractions on a constructed kernel whose unreachable
    # state 1 is nearly absorbing (the failing draw's situation), and on random full-support kernels.
    Fr = pr.Fr

    def exact_F(P):
        """Exact time in F of the kernel with P's off-diagonal floats (as exact Fractions) and each diagonal
        entry set to 1 minus the rest, so that it is exactly stochastic."""
        rows = [[Fr(float(x)) for x in row] for row in P]
        for i in range(3):
            rows[i][i] = 1 - sum(rows[i][j] for j in range(3) if j != i)
        return float(pe.stationary(rows)[2])
    eps = 8.85e-12
    Pf = np.array([[0.6050895818012251, 0.0, 0.394910418198775], [0.0, 1 - eps, eps],
                   [0.3039464461239205, 0.0, 0.6960535538760795]])
    exact_c = exact_F(Pf)
    err_old, err_new = abs(float(s14.occ_F(Pf)) - exact_c), abs(float(occ_F_stable(Pf)) - exact_c)
    assert err_new <= 1e-15 and err_old > 1e-9, (err_old, err_new)
    rng = np.random.default_rng([SEED, 9])
    Pr = rng.dirichlet(np.ones(3), size=(20000, 3))
    rand_gap = float(np.max(np.abs(s14.occ_F(Pr) - occ_F_stable(Pr))))
    for P in Pr[:20]:
        ex = exact_F(P)
        assert abs(float(occ_F_stable(P)) - ex) <= 1e-14
    assert rand_gap <= 1e-12, rand_gap
    return worst, err_old, err_new, rand_gap


def simulate(name, D, seq_key, persons=PERSONS):
    return r17.simulate(WORLDS[name], D, np.random.SeedSequence(seq_key), persons=persons)


@contextlib.contextmanager
def pairs_kept(keep):
    """Hand R-018's unchanged block_tests only the pairs in keep (it reads the module's IA and IB)."""
    ia, ib = r18.IA, r18.IB
    r18.IA, r18.IB = ia[keep], ib[keep]
    try:
        yield
    finally:
        r18.IA, r18.IB = ia, ib


def drop_index(world, prior_name):
    pos = {(POLICIES[a], POLICIES[b]): c for c, (a, b) in enumerate(r18.PAIRS)}
    return sorted(pos[pq] for pq in DEGENERATE.get((world, prior_name), []))


# ---------- one cell
def run_cell(N, rows, rng, prior, tau, j_m, null_world, check_support=None, block=BLOCK, drop=(), stable=False):
    _, _, _, vc = r18.exact(rows)
    gap = 0.0
    keep = np.array([c for c in range(len(r18.PAIRS)) if c not in drop])
    vc = vc[keep]
    parts, corr_parts, sd_parts = [], [], []
    for b0 in range(0, N.shape[0], block):
        sl = slice(b0, min(b0 + block, N.shape[0]))
        R = s14.draws(rng, N[sl] + prior, B)
        assert float(np.max(np.abs(R.sum(axis=-1) - 1))) <= 1e-12
        if check_support is not None:
            assert np.all(R[:, :, check_support == 0] == 0), 'C2: support-aware draw off the support'
        occ_r14, occ_st = s14.policy_occ(R), policy_occ_stable(R)            # (n, B, 8) each
        gap = max(gap, float(np.max(np.abs(occ_r14 - occ_st))))
        if not stable:
            assert gap <= TOL_C7, ('C7: R-014 and the subtraction-free formula differ', gap)
        occ = occ_st if stable else occ_r14
        dabs = np.abs(occ[..., r18.IA] - occ[..., r18.IB]).max(axis=1)       # (n, 28) per person, over draws
        assert np.all(dabs[:, list(drop)] <= TOL_DEGENERATE), 'C6: a dropped pair is not degenerate'
        assert np.all(dabs[:, keep] > TOL_DEGENERATE), 'C6: a kept pair is degenerate'
        with pairs_kept(keep):
            res, _ = r18.block_tests(occ, vc, tau, j_m, null_world, check_j2=(b0 == 0))
        parts.append(res)
        x = occ - occ.mean(axis=1, keepdims=True)
        ss = np.sqrt((x * x).sum(axis=1))                                    # (n, 8)
        corr_parts.append(np.stack([(x[:, :, a] * x[:, :, b]).sum(axis=1) / (ss[:, a] * ss[:, b])
                                    for a, b in EXT_PAIRS], axis=1))         # (n, 16)
        sd_parts.append(occ.std(axis=1, ddof=1))                             # (n, 8)
    res = {key: np.concatenate([p[key] for p in parts]) for key in parts[0]}
    corr, sd = np.concatenate(corr_parts), np.concatenate(sd_parts)
    groups = {g: [i for i, (a, b) in enumerate(EXT_PAIRS) if pr.share_type(POLICIES[a], POLICIES[b]) == g]
              for g in GROUPS}
    assert all(len(v) == 4 for v in groups.values())
    audit = {'corr_by_shared_rows': {g: float(corr[:, idx].mean()) for g, idx in groups.items()},
             'post_sd_at_U': float(sd[:, AT_U].mean()), 'post_sd_at_L': float(sd[:, AT_L].mean()),
             'state0_transitions_per_prompt': [float(N[:, a, 0, :].sum(axis=-1).mean()) for a in (0, 1)],
             'max_gap_R014_vs_stable': gap, 'occupancy_formula': 'subtraction-free' if stable else 'R-014'}
    return res, audit


def paired(res_bv, res_ov, x, y):
    e = ((res_bv['show_' + x].astype(int) - res_bv['show_' + y].astype(int))
         - (res_ov['show_' + x].astype(int) - res_ov['show_' + y].astype(int)))
    n = e.size
    d, sd = float(e.mean()), float(e.std(ddof=1))
    z = d / (sd / math.sqrt(n)) if sd > 0 else (0.0 if d == 0 else math.copysign(math.inf, d))
    return {'delta': d, 'sd': sd, 'z': z, 'n': n,
            'adv_BV': float(res_bv['show_' + x].mean() - res_bv['show_' + y].mean()),
            'adv_OV': float(res_ov['show_' + x].mean() - res_ov['show_' + y].mean())}


def run_all(lv, persons=PERSONS, block=BLOCK, seed=SEED, smoke=False):
    cells, deltas, c2_worst = [], {}, 0.0
    t0 = time.time()
    for i, D in enumerate(DAYS):
        data = {'BV': simulate('BV', D, [seed, 0, i], persons), 'OV': simulate('OV', D, [seed, 0, i], persons),
                'SS': simulate('SS', D, [seed, 0, 2 + i], persons)}
        assert data['BV'].shape == data['OV'].shape                                       # C5
        for name in ('BV', 'OV'):
            assert np.all(data[name].sum(axis=(1, 2, 3)) == 5 * D), 'C5: transitions per person'
        for name, N in data.items():
            S = s14.support_of(WORLDS[name])
            assert np.all(N[:, S == 0] == 0), 'C2: a structurally impossible transition occurred'
            if D == 86 and not smoke:
                c2_worst = max(c2_worst, s13.check_c4(N, WORLDS[name]))
        tau, j_m = lv[D]
        for p, prior_name in enumerate(PRIORS):
            kept = {}
            for name in ('BV', 'OV', 'SS'):
                rows = WORLDS[name]
                S = s14.support_of(rows)
                prior = 0.5 * np.ones_like(S) if p == 0 else 0.5 * S
                key = [seed, 1 + p, i] if name in ('BV', 'OV') else [seed, 1 + p, 2 + i]
                res, audit = run_cell(data[name], rows, np.random.default_rng(key), prior, tau, j_m, name == 'SS',
                                      check_support=(S if p == 1 else None), block=block,
                                      drop=drop_index(name, prior_name), stable=(p == 1))
                kept[name] = res
                U, L, W, _ = r18.exact(rows)
                cells.append({'world': name, 'days': D, 'prior': prior_name, 'persons': int(data[name].shape[0]),
                              'pairs_dropped': len(drop_index(name, prior_name)),
                              'U': U, 'L': L, 'W': W, 'scores': r18.summarize(res, rows), 'audit': audit})
                if not smoke:
                    print(f'  cell {len(cells):2d}/12 {name} D={D} {prior_name} done ({time.time() - t0:.0f} s)',
                          flush=True)
            deltas[f'{D}|{prior_name}'] = {'a': paired(kept['BV'], kept['OV'], 'T', 'G51'),
                                           'b': paired(kept['BV'], kept['OV'], 'K51', 'Gm')}
    return cells, deltas, c2_worst


def evaluate(cells, deltas):
    def c(world, D, prior='registered'):
        return next(x for x in cells if x['world'] == world and x['days'] == D and x['prior'] == prior)
    cls = lambda w, D, lab, pr_='registered': c(w, D, pr_)['scores']['comparisons'][lab]['class']  # noqa: E731
    fp = lambda D, e: c('SS', D)['scores'][e]['shows_choice']                                     # noqa: E731
    zb = lambda D, pr_='registered': deltas[f'{D}|{pr_}']['b']['z']                               # noqa: E731
    corr = lambda w, D, g: c(w, D)['audit']['corr_by_shared_rows'][g]                             # noqa: E731
    preds = {
        'P1': all(zb(D) >= Z_CRIT for D in DAYS),
        'P2': cls('BV', 86, 'b') == 'more',
        'P3': all(cls('OV', D, 'b') != 'more' for D in DAYS),
        'P4': zb(86, 'support-aware') >= Z_CRIT,
        'P5': all(corr('BV', D, 'states 1 and F') - corr('OV', D, 'states 1 and F') >= 0.15 for D in DAYS),
        'P6': all(fp(D, 'K51') <= FP_K_CAP and fp(D, 'Gm') <= FP_K_CAP and fp(D, 'T') <= FP_T_CAP
                  and fp(D, 'G51') <= FP_T_CAP for D in DAYS),
        'P7': all(cls('SS', D, 'b') == 'none' for D in DAYS),
        'P8': all(cls('BV', D, 'a') != 'fewer' for D in DAYS),
    }
    zs = [zb(D) for D in DAYS]
    if any(z <= -Z_CRIT for z in zs):
        row = 4
    elif all(z >= Z_CRIT for z in zs):
        row = 1
    elif any(z >= Z_CRIT for z in zs):
        row = 2
    else:
        row = 3
    return {'predictions': preds, 'row': row, 'z_b_registered': dict(zip(map(str, DAYS), zs)),
            'within_world_read_as_unmatched': not preds['P7']}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--json')
    ap.add_argument('--smoke', action='store_true')
    args = ap.parse_args()
    t0 = time.time()
    print('R-019: the paired visit-weighted comparison. Synthetic worlds only; no human data.')
    print(f'python {sys.version.split()[0]}, numpy {np.__version__}')
    hashes = {'r018_sim.py': sha(os.path.join(R018, 'r018_sim.py')),
              'r018_sim.json': sha(os.path.join(R018, 'r018_sim.json')),
              'r017_sim.py': sha(os.path.join(PARENT, 'r017-joint-ends', 'r017_sim.py')),
              'prereg_exact.py': sha(os.path.join(PARENT, 'r013-plug-in-regret', 'prereg_exact.py')),
              'prereg_r019.py': sha(os.path.join(HERE, 'prereg_r019.py'))}
    for key, v in hashes.items():
        print(f'  sha256 {key}: {v}')
    c1, c1_old, c1_new, c1_rand = check_c1()
    lv = levels()
    print(f'C1 (second amendment) nearly absorbing unreachable state: R-014 occ_F off the exact value by {c1_old:.1e}, '
          f'the subtraction-free formula by {c1_new:.1e}; 20,000 random kernels agree within {c1_rand:.1e}')
    print(f'C1 OV equals O3; BV\'s and SS\'s 8 exact values as registered; floats within {c1:.1e}; R-018 levels '
          + '; '.join(f'D={D}: tau {lv[D][0]:.5f}, j {lv[D][1]}' for D in DAYS))
    if args.smoke:
        run_all(lv, persons=20, block=7, seed=4, smoke=True)
        print('smoke: 20-person non-registered cells for every world, budget and prior ran with checks C2 to C7; '
              'no rates printed')
        return
    cells, deltas, c2_worst = run_all(lv)
    assert c2_worst <= 5, c2_worst
    print(f'C2 D=86 pooled transition frequencies vs true rows: max |z| = {c2_worst:.2f} (bound 5); no impossible '
          'transition; support-aware draws exactly 0 off the support. C3, C4 (R-018\'s, in block_tests) held for '
          'every person. C5 BV and OV paired: same persons, 5D transitions each. C6 (amendment): in OV under the '
          'support-aware prior exactly the pairs 000-010 and 001-011 were within 1e-9 of 0 for every person and '
          'were dropped from K51 and T; no other pair in any cell was. C7 (second amendment): in every '
          'registered-prior cell R-014\'s occ_F and the subtraction-free formula agreed within 1e-12 for every '
          'draw; the support-aware cells used the subtraction-free formula')
    print(f'\nShare shown a choice ({PERSONS} persons per cell, B = {B}; in SS, the false-positive rate):')
    print(f"{'world':>5} {'D':>3} {'prior':>13} | " + ' '.join(f'{e:>7}' for e in r18.TESTS)
          + ' | K51 cov  T cov | k mean')
    for x in cells:
        r = x['scores']
        print(f"{x['world']:>5} {x['days']:>3} {x['prior']:>13} | " + ' '.join(
            f"{r[e]['shows_choice']:7.4f}" for e in r18.TESTS)
            + f" | {r['K51']['band_coverage']:.4f} {r['T']['band_coverage']:.4f} | {r['k']['mean']:.2f}")
    print('\nMatched comparisons: (a) T vs G51, (b) K51 vs Gm: only-first / only-second, exact McNemar p, class')
    for x in cells:
        r = x['scores']['comparisons']
        print(f"{x['world']:>5} {x['days']:>3} {x['prior']:>13} | " + ' | '.join(
            f"({lab}) {r[lab]['only_first']:5d} / {r[lab]['only_second']:5d} p={r[lab]['p']:.2g} {r[lab]['class']}"
            for lab in ('a', 'b')))
    print('\nPaired difference BV minus OV in each comparison\'s advantage (first test minus second):')
    for key, d in deltas.items():
        D, prior_name = key.split('|')
        print(f'  D={D} {prior_name:>13} | ' + ' | '.join(
            f"({lab}) adv BV {d[lab]['adv_BV']:+.4f}, OV {d[lab]['adv_OV']:+.4f}; Delta {d[lab]['delta']:+.4f}, "
            f"z {d[lab]['z']:+.2f}" for lab in ('a', 'b')))
    print('\nAudit: mean draw correlation of extremal pairs by shared rows; mean posterior SD at U and L; mean '
          'transitions per prompt from state 0:')
    for x in cells:
        a = x['audit']
        print(f"{x['world']:>5} {x['days']:>3} {x['prior']:>13} | " + ', '.join(
            f"{g} {a['corr_by_shared_rows'][g]:+.3f}" for g in GROUPS)
            + f" | sd U {a['post_sd_at_U']:.4f}, L {a['post_sd_at_L']:.4f} | state 0: "
            + ', '.join(f'{v:.1f}' for v in a['state0_transitions_per_prompt']))
    print('\nMean lower bound for W (share at or below W):')
    for x in cells:
        r = x['scores']
        print(f"{x['world']:>5} {x['days']:>3} {x['prior']:>13} | " + ' '.join(
            f"{e} {r[e]['W_lower_mean']:.4f} ({r[e]['W_lower_valid']:.4f})" for e in r18.TESTS))
    ev = evaluate(cells, deltas)
    print('\nPredictions: ' + ', '.join(f"{k} {'held' if v else 'failed'}" for k, v in ev['predictions'].items()))
    print(f"Decision: row {ev['row']} (z for Delta_b, registered prior: "
          + ', '.join(f'D={D} {z:+.2f}' for D, z in ev['z_b_registered'].items())
          + f"). Within-world classes read as unmatched in sparse worlds: {ev['within_world_read_as_unmatched']}")
    print(f'Elapsed {time.time() - t0:.1f} s')
    if args.json:
        doc = {'entry': 'R-019', 'seed': SEED, 'draws': B, 'python': sys.version.split()[0],
               'numpy': np.__version__, 'sha256': hashes, 'levels': {str(D): lv[D] for D in DAYS},
               'checks': {'C1_float': c1, 'C1_R014_error_constructed': c1_old, 'C1_stable_error_constructed': c1_new,
                          'C1_random_gap': c1_rand, 'C2_max_z': c2_worst, 'C3': True, 'C4': True, 'C5': True,
                          'C6': True, 'C7': True},
               'cells': cells, 'paired': deltas, 'evaluation': ev}
        with open(args.json, 'w') as fh:
            json.dump(doc, fh, indent=1)
            fh.write('\n')


if __name__ == '__main__':
    main()
