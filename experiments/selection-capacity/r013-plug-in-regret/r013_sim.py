"""R-013: per-person plug-in policy regret (the first step of #44's Leap 1).

Preregistered as R-013 in research-log/prediction-register.md, commit e510e52, before this script was
written; the registration SHA was posted on ER #40 at 2026-12-14 10:06:39 UTC. Synthetic worlds only;
no human data. NumPy plus the standard library; seeded and deterministic. Run from the repository root:

    python3 -I experiments/selection-capacity/r013-plug-in-regret/r013_sim.py \
        --json experiments/selection-capacity/r013-plug-in-regret/r013_sim.json

R-007's simulator (via R-011's script) and R-011's script are imported unchanged; their sha256 values
are printed. This folder's prereg_exact.py supplies the exact occupancy tables (also printed by sha256).

Per person: counts N_a[s][s'] over all D days; smoothed rows (N + 1/2) / (N_a[s][.] + 3/2); for each of
the 8 deterministic policies the stationary law of the estimated kernel; the plug-in policy maximizes
the estimated occupancy of F, ties (1e-12) to the first policy in prereg_exact.POLICIES. Comparators:
data-greedy (prompt in s iff Phat_1[s][F] > Phat_0[s][F] + 1e-12), the on-balance rule (always if
T_F > 1e-12, else never; T_F by R-011's tf_counts), never, always. Scores under the true rows: absolute
regret r and relative regret rho = r / (max - min occupancy).

--smoke runs the code checks and one 20-person cell per world on seed 1, and prints no rates.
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
R011 = os.path.join(PARENT, 'r011-long-run')
sys.path.insert(0, PARENT)
sys.path.insert(0, R011)
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True                             # leave no __pycache__ in the repository
import r011_sim as r11                                     # noqa: E402  R-011, unchanged
with contextlib.redirect_stdout(io.StringIO()):
    import prereg_exact as pe                              # noqa: E402  R-013's exact pre-run quantities
r7, r8 = r11.r7, r11.r8

K, F = 3, 2
SEED = 20261214
PERSONS = 10000
DAYS = (20, 40, 86)
TIE = 1e-12
POLICIES = pe.POLICIES                                     # 000, 001, 010, 100, 011, 101, 110, 111
POL_INDEX = {p: j for j, p in enumerate(POLICIES)}
NEVER, ALWAYS = POL_INDEX[(0, 0, 0)], POL_INDEX[(1, 1, 1)]

# the five worlds, rebuilt from R-011's constructions and checked against prereg_exact's copies
WORLDS = [('split', '7/10', r11.split_rows(Fr(7, 10))),
          ('sticky-rev', '1/2', r11.reversing_rows(r11.STICKY, Fr(1, 2))),
          ('R007-rev', '3/10', r11.reversing_rows(r7.B_ROWS, Fr(3, 10))),
          ('R007-rev', '1/10', r11.reversing_rows(r7.B_ROWS, Fr(1, 10))),
          ('O3', '-', pe.O3)]
for (n1, d1, rows1), (n2, d2, rows2) in zip(WORLDS, pe.WORLDS):
    assert (n1, d1) == (n2, d2) and rows1 == rows2, (n1, d1)
CELLS = [(w, D) for w in WORLDS for D in DAYS]             # 15 cells, registered order


def sha(path):
    with open(path, 'rb') as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def floats(rows):
    return np.array([[float(x) for x in r] for r in rows])


def stationary_batch(kern):
    """kern (L, K, K) row-stochastic -> stationary laws (L, K): solve pi (P - I) = 0 with sum(pi) = 1."""
    L = kern.shape[0]
    A = np.transpose(kern, (0, 2, 1)) - np.eye(K)[None]
    A[:, K - 1, :] = 1.0
    b = np.zeros((L, K, 1))
    b[:, K - 1, 0] = 1.0
    return np.linalg.solve(A, b)[..., 0]


def counts(s_from, a_obs, e_to, person, persons):
    idx = ((person * 2 + a_obs) * K + s_from) * K + e_to
    return np.bincount(idx, minlength=persons * 2 * K * K).reshape(persons, 2, K, K).astype(float)


def smoothed(N):
    return (N + 0.5) / (N.sum(axis=3, keepdims=True) + 1.5)


def plug_in(N):
    """N (L, 2, K, K) -> estimated occupancies (L, 8), chosen policy index (L,), greedy index, rows."""
    P = smoothed(N)
    occ = np.empty((N.shape[0], len(POLICIES)))
    for j, pol in enumerate(POLICIES):
        kern = np.stack([P[:, pol[s], s, :] for s in range(K)], axis=1)
        occ[:, j] = stationary_batch(kern)[:, F]
    chosen = np.argmax(occ >= occ.max(axis=1, keepdims=True) - TIE, axis=1)
    gbits = (P[:, 1, :, F] > P[:, 0, :, F] + TIE).astype(int)                     # (L, K)
    lookup = np.array([POL_INDEX[tuple(int(x) for x in np.binary_repr(m, K))] for m in range(2 ** K)])
    greedy = lookup[gbits[:, 0] * 4 + gbits[:, 1] * 2 + gbits[:, 2]]
    return occ, chosen, greedy, P


def tf_from_counts(N):
    hit = N[..., F]
    c = np.stack([N.sum(axis=3) - hit, hit], axis=-1)                           # (L, 2, K, 2)
    return r11.tf_counts(c)


def exact_table(rows):
    b, a = rows
    return np.array([float(pe.occupancy(b, a, pol)) for pol in POLICIES]), pe.table(b, a)


# ---------- code checks
def check_c1():
    worst = 0.0
    for name, dlab, rows in WORLDS:
        p0, p1 = floats(rows[0]), floats(rows[1])
        num = np.array([stationary_batch(np.stack([(p1 if pol[s] else p0)[s] for s in range(K)])[None])[0, F]
                        for pol in POLICIES])
        ex, _ = exact_table(rows)
        worst = max(worst, float(np.max(np.abs(num - ex))))
    assert worst <= 1e-12, worst
    return worst


def check_c2_c3(persons=300, days=20):
    worst_occ, worst_tf, near_ties, mismatched = 0.0, 0.0, 0, 0
    for wi, (name, dlab, rows) in enumerate(WORLDS):
        rng = np.random.default_rng([SEED, 2, wi])
        p0, p1 = floats(rows[0]), floats(rows[1])
        pi_start = r7.stationary((p0 + p1) / 2)
        s_from, a_obs, e_to, day = r7.simulate_person(rng, p0, p1, pi_start, persons * days)
        person = day // days
        N = counts(s_from, a_obs, e_to, person, persons)
        occ, chosen, _, _ = plug_in(N)
        tf = tf_from_counts(N)
        per = 5 * days
        for i in range(persons):
            Ni = N[i].astype(int)
            P = [[[(Fr(int(Ni[a, s, t])) + Fr(1, 2)) / (Fr(int(Ni[a, s].sum())) + Fr(3, 2)) for t in range(K)]
                  for s in range(K)] for a in range(2)]
            ex = [pe.occupancy(P[0], P[1], pol) for pol in POLICIES]
            worst_occ = max(worst_occ, max(abs(float(e) - o) for e, o in zip(ex, occ[i])))
            top = sorted(ex, reverse=True)
            ex_choice = next(j for j, e in enumerate(ex) if e == top[0])
            if top[0] - top[1] <= Fr(1, 10 ** 9) and top[0] != top[1]:
                near_ties += 1
            elif ex_choice != chosen[i]:
                mismatched += 1
            sl = slice(i * per, (i + 1) * per)
            n = per
            onehot = np.zeros((n, K * K))
            onehot[np.arange(n), s_from[sl] * K + e_to[sl]] = 1.0
            w = np.bincount(s_from[sl], minlength=K) / n
            t = r8.target_contrast(a_obs[sl][None, :].astype(float), onehot, w)[0]
            worst_tf = max(worst_tf, abs(t - tf[i]))
    assert worst_occ <= 1e-9 and mismatched == 0, (worst_occ, mismatched)
    assert worst_tf <= 1e-12, worst_tf
    return worst_occ, worst_tf, near_ties


def check_c4(N, rows):
    p = np.stack([floats(rows[0]), floats(rows[1])])                            # (2, K, K)
    tot = N.sum(axis=0)                                                         # (2, K, K)
    n_as = tot.sum(axis=2, keepdims=True)
    exp = n_as * p
    with np.errstate(invalid='ignore', divide='ignore'):
        z = np.where(exp >= 100, (tot - exp) / np.sqrt(np.maximum(n_as * p * (1 - p), 1e-300)), 0.0)
    structural = (p == 0)
    assert np.all(tot[structural] == 0), 'a structurally impossible transition occurred'
    return float(np.max(np.abs(z)))


# ---------- one cell
def summarize(r, rho):
    return {'mean_rho': float(rho.mean()),
            'mean_rho_ci95': [float(rho.mean() - 1.959964 * rho.std(ddof=1) / math.sqrt(rho.size)),
                              float(rho.mean() + 1.959964 * rho.std(ddof=1) / math.sqrt(rho.size))],
            'share_rho_gt_0.1': float(np.mean(rho > 0.1)),
            'share_any_loss': float(np.mean(r > 1e-12)),
            'mean_r': float(r.mean()), 'median_r': float(np.median(r)),
            'p90_r': float(np.quantile(r, 0.9))}


def run_cell(rng, world, days, persons):
    name, dlab, rows = world
    p0, p1 = floats(rows[0]), floats(rows[1])
    pi_start = r7.stationary((p0 + p1) / 2)
    s_from, a_obs, e_to, day = r7.simulate_person(rng, p0, p1, pi_start, persons * days)
    N = counts(s_from, a_obs, e_to, day // days, persons)
    occ_hat, chosen, greedy, _ = plug_in(N)
    tf = tf_from_counts(N)
    true_occ, _ = exact_table(rows)
    hi, lo = true_occ.max(), true_occ.min()
    width = hi - lo
    rules = {'plug_in': chosen, 'greedy': greedy,
             'on_balance': np.where(tf > TIE, ALWAYS, NEVER),
             'never': np.full(persons, NEVER), 'always': np.full(persons, ALWAYS)}
    out = {'world': name, 'd': dlab, 'days': days, 'persons': persons,
           'interval': [float(lo), float(hi)], 'width': float(width), 'rules': {}}
    for key, pol in rules.items():
        r = hi - true_occ[pol]
        out['rules'][key] = summarize(r, r / width)
    out['plug_in_policy_counts'] = {''.join(map(str, p)): int(np.sum(chosen == j)) for j, p in enumerate(POLICIES)}
    out['greedy_policy_counts'] = {''.join(map(str, p)): int(np.sum(greedy == j)) for j, p in enumerate(POLICIES)}
    mx, mn = occ_hat.max(axis=1), occ_hat.min(axis=1)
    out['upper_end'] = {'mean_est': float(mx.mean()), 'bias': float(mx.mean() - hi),
                        'rmse': float(np.sqrt(np.mean((mx - hi) ** 2)))}
    out['lower_end'] = {'mean_est': float(mn.mean()), 'bias': float(mn.mean() - lo),
                        'rmse': float(np.sqrt(np.mean((mn - lo) ** 2)))}
    out['share_T_F_positive'] = float(np.mean(tf > TIE))
    out['min_transitions_from_a_state_prompt'] = int(N.sum(axis=3).min())
    out['share_with_an_unobserved_state_prompt'] = float(np.mean((N.sum(axis=3) == 0).any(axis=(1, 2))))
    if days == 86:
        out['C4_max_abs_z'] = check_c4(N, rows)
    return out


def evaluate(cells):
    def m(world, d, D, rule='plug_in', key='mean_rho'):
        c = next(c for c in cells if c['world'] == world and c['d'] == d and c['days'] == D)
        return c['rules'][rule][key]

    def ue(world, d, D):
        return next(c for c in cells if c['world'] == world and c['d'] == d and c['days'] == D)['upper_end']['bias']
    big = [('split', '7/10'), ('sticky-rev', '1/2')]
    preds = {
        'P1': all(m(w, d, D) <= 0.02 for w, d in big for D in DAYS),
        'P2': m('R007-rev', '3/10', 20) <= 0.10 and m('R007-rev', '3/10', 86) <= 0.02,
        'P3': (m('R007-rev', '1/10', 20) > 0.10 and m('R007-rev', '1/10', 86) <= 0.10
               and all(m('R007-rev', '1/10', D, key='mean_r') <= 0.02 for D in DAYS)),
        'P4': all(m('O3', '-', D) < m('O3', '-', D, rule='greedy') for D in DAYS),
        'P5': m('O3', '-', 20) > 0.10 and m('O3', '-', 86) <= 0.10,
        'P6': m('O3', '-', 20, 'greedy') < m('O3', '-', 40, 'greedy') < m('O3', '-', 86, 'greedy'),
        'P7': ue('R007-rev', '1/10', 20) > 0,
    }
    worlds = [(w[0], w[1]) for w in WORLDS]
    ok = {D: all(m(w, d, D) <= 0.10 for w, d in worlds) for D in DAYS}
    row = 1 if ok[20] else 2 if ok[40] else 3 if ok[86] else 4
    failing = {D: [f'{w} {d}' for w, d in worlds if m(w, d, D) > 0.10] for D in DAYS}
    return {'predictions': preds, 'row': row, 'all_worlds_ok_at': ok, 'worlds_over_0.1': failing}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--json')
    ap.add_argument('--persons', type=int, default=PERSONS)
    ap.add_argument('--smoke', action='store_true')
    args = ap.parse_args()
    t0 = time.time()
    print('R-013: per-person plug-in policy regret. Synthetic worlds only; no human data.')
    print(f'python {sys.version.split()[0]}, numpy {np.__version__}')
    hashes = {'r011_sim.py': sha(os.path.join(R011, 'r011_sim.py')),
              'estimation_sim.py': sha(os.path.join(PARENT, 'estimation_sim.py')),
              'prereg_exact.py': sha(os.path.join(HERE, 'prereg_exact.py'))}
    for k, v in hashes.items():
        print(f'  sha256 {k}: {v}')
    c1 = check_c1()
    c2, c3, near = check_c2_c3()
    print(f'C1 exact vs float occupancies, all worlds and policies: max |diff| = {c1:.2e}')
    print(f'C2 batched plug-in vs exact fractions, 300 persons x 5 worlds at D = 20: max |diff| = {c2:.2e}, '
          f'chosen policy identical (near-ties within 1e-9: {near})')
    print(f'C3 T_F from counts vs R-008 target_contrast on the path: max |diff| = {c3:.2e}')
    if args.smoke:
        rng = np.random.default_rng(1)
        for w in WORLDS:
            out = run_cell(rng, w, 20, 20)
            assert set(out['rules']) == {'plug_in', 'greedy', 'on_balance', 'never', 'always'}
        print('smoke: one 20-person cell per world ran; no rates printed')
        return
    seqs = np.random.SeedSequence(SEED).spawn(len(CELLS))
    cells = []
    for (world, D), ss in zip(CELLS, seqs):
        cells.append(run_cell(np.random.default_rng(ss), world, D, args.persons))
    c4 = max(c['C4_max_abs_z'] for c in cells if 'C4_max_abs_z' in c)
    assert c4 <= 5, c4
    print(f'C4 pooled transition frequencies at D = 86 vs true rows: max |z| = {c4:.2f} (bound 5); '
          'no structurally impossible transition occurred')
    print(f'\nResults ({args.persons} persons per cell). rho = share of the selection-capacity interval lost.')
    hdr = (f"{'world':>15} {'D':>3} {'width':>6} | {'plug-in rho':>11} {'95% CI':>15} {'>0.1':>6} {'loss':>6} "
           f"{'mean r':>7} {'med r':>6} {'p90 r':>6} | {'greedy':>6} {'on-bal':>6} | {'upper bias':>10} {'rmse':>6}")
    print(hdr)
    for c in cells:
        p, g, e = c['rules']['plug_in'], c['rules']['greedy'], c['rules']['on_balance']
        print(f"{c['world'] + ' ' + c['d']:>15} {c['days']:>3} {c['width']:6.3f} | {p['mean_rho']:11.4f} "
              f"[{p['mean_rho_ci95'][0]:.4f},{p['mean_rho_ci95'][1]:.4f}] {p['share_rho_gt_0.1']:6.3f} "
              f"{p['share_any_loss']:6.3f} {p['mean_r']:7.4f} {p['median_r']:6.3f} {p['p90_r']:6.3f} | "
              f"{g['mean_rho']:6.3f} {e['mean_rho']:6.3f} | {c['upper_end']['bias']:+10.4f} {c['upper_end']['rmse']:6.4f}")
    print('\nPlug-in policy counts (000 001 010 100 011 101 110 111):')
    for c in cells:
        print(f"  {c['world'] + ' ' + c['d']:>15} D={c['days']:>2}: "
              f"{' '.join(str(c['plug_in_policy_counts'][''.join(map(str, p))]) for p in POLICIES)}"
              f"   lower-end bias {c['lower_end']['bias']:+.4f}; T_F > 0 in {c['share_T_F_positive']:.3f}; "
              f"persons with an unobserved state-prompt cell {c['share_with_an_unobserved_state_prompt']:.3f}")
    ev = evaluate(cells)
    print('\nPredictions: ' + ', '.join(f"{k} {'held' if v else 'failed'}" for k, v in ev['predictions'].items()))
    print(f"Decision: row {ev['row']}. Worlds with plug-in mean rho > 0.10: "
          + '; '.join(f"D={D}: {', '.join(v) if v else 'none'}" for D, v in ev['worlds_over_0.1'].items()))
    print(f'Elapsed {time.time() - t0:.1f} s')
    if args.json:
        doc = {'entry': 'R-013', 'seed': SEED, 'python': sys.version.split()[0], 'numpy': np.__version__,
               'sha256': hashes, 'checks': {'C1': c1, 'C2': c2, 'C2_near_ties': near, 'C3': c3, 'C4_max_abs_z': c4},
               'cells': cells, 'evaluation': {k: (v if k != 'all_worlds_ok_at' else {str(a): b for a, b in v.items()})
                                              for k, v in ev.items()}}
        doc['evaluation']['worlds_over_0.1'] = {str(a): b for a, b in ev['worlds_over_0.1'].items()}
        with open(args.json, 'w') as fh:
            json.dump(doc, fh, indent=1, sort_keys=False)
            fh.write('\n')


if __name__ == '__main__':
    main()
