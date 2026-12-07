"""R-009: Leap A, a population-named target for per-person selection tests (synthetic).

Preregistered as R-009 in research-log/prediction-register.md, commit 018feca (pushed 2026-12-07
10:05 UTC; SHA posted on ER #42 at 10:05:26 UTC), before this script was written. Synthetic worlds
only; no human data, no fitted parameters, no intervention claims. NumPy plus the standard library;
seeded and deterministic. Run from the repository root:

    python3 -I experiments/selection-capacity/r009-leap-a/leap_a_sim.py --run 2 \
        --json experiments/selection-capacity/r009-leap-a/run2.json

Run 1 (registered seed 20261207; W0 40 populations; Z bar 0.057) was VOID: Z failed. Its outputs,
run1_void.*, come from this script as committed in b49b60a. Run 2 follows R-009 amendment 1 (commit
0aed43c, posted on ER #42 at 10:15:54 UTC): seed 2026120702, W0 200 populations, Z bar 0.055 (3
clustered SEs), plus clustered-SE reporting. `--run 1` reproduces run 1's numbers (with the extra
clustered-SE lines added after run 1).

R-007's world and simulator are imported from ../estimation_sim.py, unchanged (its sha256 is printed).

World, as registered (states 0 < 1 < 2, fair-coin prompts, h = 1, prompt-0 matrix B, delta = 3/20):
  WA    R-007's A_delta: mass delta moves to state 2 from states 0 and 1 pro rata (G = 0.15);
  0->1  mass min(delta, B[s,0]) moves from state 0 to state 1 (G_1 = .15, .15, .10; G = 19/141);
  P     passive: prompt 1 also uses B (W0 only).
Sampling as R-007: 6 beeps a day, 5 within-day transitions, D = 40 days, each day starting from the
stationary law of the person's own half-and-half chain; complete data.
Populations of N = 227 with fixed type counts: W0 (all passive, 40 populations), 34 0->1 (40),
68 0->1 (knife edge, 100), 102 0->1 (40); the rest WA.

Per person i: leave-one-out target F_i(s) = {e : Phat_{-i}(e|s,1) - Phat_{-i}(e|s,0) > 0} from the
others' pooled observed transitions (sign decided in integers); statistics T_LOO (primary), T_{2},
T_own ({2} for WA, {1} for 0->1; not in W0) and R-007's plug-in; one-sided randomization tests with
199 redraws of the person's own labels, path and F_i fixed.

Exact facts and code checks run here:
  E1  [MATH, exact fractions] 0->1 rows are laws with G_1 = 3/20, 3/20, 1/10 and a zero contrast
      for state 2; stationary laws by two methods; the expected pooled contrast for state 1 is 0 at
      each pi*_s; Delta and rho for C0-C2 as registered.
  E2  vectorized masked contrast equals an exact-fraction loop on 1,200 label sets with random
      target masks (2- to 10-day series, empty cells included).
  E3  a small population's leave-one-out targets: pool minus own equals others-only, and redrawing
      a person's labels leaves that person's target unchanged.
  E4  pooled simulator frequencies match the 0->1 rows within 0.01.
  Z   (registered) W0 rejection rates <= 0.057 for every test.
"""
import argparse
import hashlib
import json
import math
import os
import re
import sys
import time
from fractions import Fraction as Fr

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PARENT = os.path.dirname(HERE)
sys.path.insert(0, PARENT)                                 # -I drops the script directory
sys.dont_write_bytecode = True                             # leave no __pycache__ in the repository
import estimation_sim as r7                                # noqa: E402  R-007, unchanged

K = r7.K
B_ROWS = r7.B_ROWS
DELTA = Fr(3, 20)
DAYS = 40
N = 227
SEED = 20261207
ALPHA = 0.05
TIE_TOL = r7.TIE_TOL
REDRAWS = 199
RUNS = {1: {'seed': SEED, 'w0_pops': 40, 'z_bar': 0.057},               # registered; void (Z failed)
        2: {'seed': 2026120702, 'w0_pops': 200, 'z_bar': 0.055}}       # amendment 1


def cells_for(run):
    return [('W0', None, RUNS[run]['w0_pops']), ('pi=0.15', 34, 40), ('knife edge', 68, 100), ('pi=0.45', 102, 40)]


CONFIGS = {'C0': ((2,), (2,), (2,)), 'C1': ((1, 2), (2,), (2,)), 'C2': ((1, 2), (1, 2), (2,))}


def d01_rows(delta):
    """0->1: mass min(delta, B[s,0]) moves from state 0 to state 1 in every row."""
    return [[r[0] - min(delta, r[0]), r[1] + min(delta, r[0]), r[2]] for r in B_ROWS]


ROWS_EXACT = {'P': B_ROWS, 'A': r7.a_rows(DELTA), 'D': d01_rows(DELTA)}
P0 = np.array(B_ROWS, dtype=float)
ROWS = {t: np.array(v, dtype=float) for t, v in ROWS_EXACT.items()}
START = {t: r7.stationary((P0 + ROWS[t]) / 2) for t in ROWS}


# ---------- E1: exact facts
EXACT = {}                                                 # type -> (stationary law, contrasts, G)


def exact_delta(t, mask):
    v, c, _ = EXACT[t]
    return sum(v[s] * sum(c[s][e] for e in range(K) if mask[s, e]) for s in range(K))


def stat_exact(p1):
    """Stationary law of (B + p1) / 2 by the matrix-tree formula (exact fractions)."""
    m = [[(B_ROWS[i][j] + p1[i][j]) / 2 for j in range(K)] for i in range(K)]

    def tree(i):
        j, k = [x for x in range(K) if x != i]
        return m[j][i] * m[k][i] + m[j][k] * m[k][i] + m[k][j] * m[j][i]
    t = [tree(i) for i in range(K)]
    v = [x / sum(t) for x in t]
    assert all(sum(v[i] * m[i][j] for i in range(K)) == v[j] for j in range(K))
    return v


def check_e1():
    a, d = ROWS_EXACT['A'], ROWS_EXACT['D']
    for row in a + d:
        assert sum(row) == 1 and min(row) >= 0
    assert r7.g1_exact(B_ROWS, d) == [Fr(3, 20), Fr(3, 20), Fr(1, 10)]
    assert r7.g1_exact(B_ROWS, a) == [DELTA] * K
    ca = [[a[s][e] - B_ROWS[s][e] for e in range(K)] for s in range(K)]
    cd = [[d[s][e] - B_ROWS[s][e] for e in range(K)] for s in range(K)]
    assert all(cd[s][2] == 0 for s in range(K))
    va, vd = stat_exact(a), stat_exact(d)
    for t, v in (('A', va), ('D', vd)):                     # second method: R-007's float eigenvector
        assert np.allclose(np.array([float(x) for x in v]), START[t], atol=1e-12, rtol=0)
    assert va == [Fr(13, 59), Fr(169, 472), Fr(199, 472)] and vd == [Fr(8, 47), Fr(74, 141), Fr(43, 141)]
    ga = sum(va[s] * sum(max(x, 0) for x in ca[s]) for s in range(K))
    gd = sum(vd[s] * sum(max(x, 0) for x in cd[s]) for s in range(K))
    assert ga == DELTA and gd == Fr(19, 141)
    pistar = []
    for s in range(K):
        wa, wd = va[s] * ca[s][1], vd[s] * cd[s][1]
        ps = wa / (wa - wd)
        pooled1 = ((1 - ps) * va[s] * ca[s][1] + ps * vd[s] * cd[s][1]) / ((1 - ps) * va[s] + ps * vd[s])
        assert pooled1 == 0
        for pi in (Fr(1, 100), Fr(99, 100)):                # state 2 always in, state 0 never
            w1, w2 = (1 - pi) * va[s], pi * vd[s]
            assert w1 * ca[s][2] + w2 * cd[s][2] > 0 and w1 * ca[s][0] + w2 * cd[s][0] < 0
        pistar.append(ps)
    assert pistar == [Fr(611, 2027), Fr(71487, 211199), Fr(252531, 414899)]
    EXACT.update({'A': (va, ca, ga), 'D': (vd, cd, gd)})
    reg = {'C0': (Fr(3, 20), Fr(0)), 'C1': (Fr(41, 295), Fr(6, 235)), 'C2': (Fr(3727, 37760), Fr(49, 470))}
    out = {}
    for name, cfg in CONFIGS.items():
        da = sum(va[s] * sum(ca[s][e] for e in cfg[s]) for s in range(K))
        dd = sum(vd[s] * sum(cd[s][e] for e in cfg[s]) for s in range(K))
        assert (da, dd) == reg[name], (name, da, dd)
        out[name] = {'WA_Delta': str(da), 'WA_rho': str(da / ga), '01_Delta': str(dd), '01_rho': str(dd / gd),
                     'WA_Delta_float': float(da), '01_Delta_float': float(dd)}
    return {'pistar': [str(x) for x in pistar], 'pistar_float': [float(x) for x in pistar],
            'stationary_WA': [str(x) for x in va], 'stationary_01': [str(x) for x in vd],
            'G_01': str(gd), 'configs': out}


# ---------- statistics
def contrast_from_rows(p, n, w, mask):
    """sum_s w_s [P(F_s | s, 1) - P(F_s | s, 0)] for many label sets, from R-007's (p, n); mask (K, K)
    is 0/1 with mask[s, e] = 1 when e is in F_s. A state with an empty prompt cell or an empty target
    contributes 0."""
    valid = (n[:, 0] > 0) & (n[:, 1] > 0)                  # (L, K)
    d = (np.nan_to_num(p[:, 1]) - np.nan_to_num(p[:, 0])) * mask[None]
    return np.where(valid, d.sum(axis=2), 0.0) @ w


def masked_contrast(labels, onehot, w, mask):
    p, n = r7._rows(r7._counts(labels, onehot))            # p (L, prompt, from, to); n (L, prompt, from)
    return contrast_from_rows(p, n, w, mask)


def target_mask(counts):
    """counts (2, K, K) integer pooled counts by (prompt, from, to) -> 0/1 mask of e with a strictly
    positive prompt contrast from s. Sign decided exactly in integers: c1/n1 > c0/n0 iff c1 n0 > c0 n1."""
    n = counts.sum(axis=2)                                 # (2, K)
    mask = np.zeros((K, K))
    for s in range(K):
        if n[0, s] > 0 and n[1, s] > 0:
            for e in range(K):
                mask[s, e] = float(int(counts[1, s, e]) * int(n[0, s]) > int(counts[0, s, e]) * int(n[1, s]))
    return mask


def mask_name(mask):
    return ','.join('{' + ','.join(str(e) for e in range(K) if mask[s, e]) + '}' for s in range(K))


def cfg_mask(name):
    """Inverse of mask_name: '{1,2},{2},{2}' -> 0/1 mask."""
    sets = re.findall(r'\{([0-9,]*)\}', name)
    assert len(sets) == K
    return np.array([[float(str(e) in x.split(',')) for e in range(K)] for x in sets])


def own_mask(t):
    m = np.zeros((K, K))
    m[:, 2 if t == 'A' else 1] = 1.0
    return m


MASK_2 = own_mask('A')


# ---------- E2: masked contrast against an exact loop
def reference_masked(s_from, a, e_to, mask):
    n = {(s, x): 0 for s in range(K) for x in (0, 1)}
    hit = {(s, x): 0 for s in range(K) for x in (0, 1)}
    for t in range(len(s_from)):
        n[(s_from[t], a[t])] += 1
        hit[(s_from[t], a[t])] += bool(mask[s_from[t]][e_to[t]])
    out = Fr(0)
    for s in range(K):
        if n[(s, 0)] and n[(s, 1)]:
            w = Fr(n[(s, 0)] + n[(s, 1)], len(s_from))
            out += w * (Fr(hit[(s, 1)], n[(s, 1)]) - Fr(hit[(s, 0)], n[(s, 0)]))
    return out


def person_arrays(s_from, e_to):
    n = s_from.size
    onehot = np.zeros((n, K * K))
    onehot[np.arange(n), s_from * K + e_to] = 1.0
    return onehot, np.bincount(s_from, minlength=K) / n


def check_e2(cases=300):
    rng = np.random.default_rng(SEED + 1)                  # separate from the registered streams
    worst, empty_cells = 0.0, 0
    for i in range(cases):
        t = 'PAD'[i % 3]
        days = [2, 3, 4, 10][i % 4]
        s_from, a_obs, e_to, _ = r7.simulate_person(rng, P0, ROWS[t], START[t], days)
        onehot, w = person_arrays(s_from, e_to)
        labels = np.vstack([a_obs[None, :], (rng.random((3, s_from.size)) < 0.5).astype(np.int64)])
        mask = (rng.random((K, K)) < 0.5).astype(float)
        v = masked_contrast(labels.astype(float), onehot, w, mask)
        for row in range(labels.shape[0]):
            ref = reference_masked(s_from.tolist(), labels[row].tolist(), e_to.tolist(), mask.tolist())
            worst = max(worst, abs(v[row] - float(ref)))
            empty_cells += any(np.sum((s_from == s) & (labels[row] == x)) == 0 for s in range(K) for x in (0, 1))
    assert worst < 1e-12, worst
    return cases * 4, int(empty_cells), worst


def person_counts(s_from, a, e_to):
    c = np.zeros((2, K, K), dtype=np.int64)
    np.add.at(c, (a, s_from, e_to), 1)
    return c


# ---------- E3: leave-one-out targets
def check_e3(persons=12, days=5):
    rng = np.random.default_rng(SEED + 2)
    types = ['D'] * 5 + ['A'] * 7
    data = [r7.simulate_person(rng, P0, ROWS[t], START[t], days)[:3] for t in types[:persons]]
    cs = [person_counts(*x) for x in data]
    total = sum(cs)
    for i in range(persons):
        others = sum(cs[j] for j in range(persons) if j != i)
        m_loo = target_mask(total - cs[i])
        assert np.array_equal(m_loo, target_mask(others))
        s_from, a, e_to = data[i]
        a_new = (rng.random(a.size) < 0.5).astype(np.int64)
        total_new = total - cs[i] + person_counts(s_from, a_new, e_to)
        assert np.array_equal(target_mask(total_new - person_counts(s_from, a_new, e_to)), m_loo)
    return persons


# ---------- E4: the simulator draws 0->1 transitions from the intended rows
def check_e4(persons=500, days=86):
    rng = np.random.default_rng(SEED + 3)
    counts = np.zeros((2, K, K))
    for _ in range(persons):
        s_from, a_obs, e_to, _ = r7.simulate_person(rng, P0, ROWS['D'], START['D'], days)
        np.add.at(counts, (a_obs, s_from, e_to), 1)
    freq = counts / counts.sum(axis=2, keepdims=True)
    worst = float(np.abs(freq - np.stack([P0, ROWS['D']])).max())
    assert worst < 0.01, worst
    return persons * days * (r7.BEEPS_PER_DAY - 1), worst


# ---------- one population
def run_population(rng, n_d):
    types = ['P'] * N if n_d is None else ['D'] * n_d + ['A'] * (N - n_d)
    data = [r7.simulate_person(rng, P0, ROWS[t], START[t], DAYS)[:3] for t in types]
    cs = [person_counts(*x) for x in data]
    total = sum(cs)
    full = target_mask(total)
    rows = []
    for t, (s_from, a_obs, e_to), c in zip(types, data, cs):
        onehot, w = person_arrays(s_from, e_to)
        labels = np.vstack([a_obs[None, :],
                            (rng.random((REDRAWS, s_from.size)) < 0.5).astype(np.int64)]).astype(float)
        m_loo = target_mask(total - c)
        p, n = r7._rows(r7._counts(labels, onehot))
        stats = {'loo': contrast_from_rows(p, n, w, m_loo),
                 'f2': contrast_from_rows(p, n, w, MASK_2),
                 'pi': r7.plug_in(labels, onehot, w)}            # R-007's function, unchanged
        if t != 'P':
            stats['own'] = contrast_from_rows(p, n, w, own_mask(t))
        rej = {k: bool((1 + np.sum(v[1:] >= v[0] - TIE_TOL)) / (REDRAWS + 1) <= ALPHA) for k, v in stats.items()}
        rows.append({'type': t, 'loo_cfg': mask_name(m_loo), 't_loo': float(stats['loo'][0]),
                     'min_pi': float(stats['pi'].min()), 'rej': rej})
    return full, rows


def wilson(k, n):
    return r7.wilson(k, n) if n else [None, None]


def rate(rows, key):
    k = sum(r['rej'][key] for r in rows)
    return {'k': int(k), 'n': len(rows), 'rate': round(k / len(rows), 4) if rows else None,
            'wilson95': wilson(k, len(rows))}


def summarize(rows):
    keys = ['loo', 'f2', 'pi'] + (['own'] if rows and rows[0]['type'] != 'P' else [])
    t = np.array([r['t_loo'] for r in rows])
    return {'persons': len(rows), 'mean_t_loo': round(float(t.mean()), 5),
            'se_mean_t_loo': round(float(t.std(ddof=1) / math.sqrt(t.size)), 5),
            **{f'reject_{k}': rate(rows, k) for k in keys}}


def clustered(pop_counts, key):
    """Rate and population-clustered SE (ratio estimator) from per-population (n_p, k_p)."""
    n = np.array([x[0] for x in pop_counts], dtype=float)
    k = np.array([x[1][key] for x in pop_counts], dtype=float)
    r_ = k.sum() / n.sum()
    P = n.size
    se = math.sqrt(P / (P - 1) * np.sum((k - r_ * n) ** 2)) / n.sum() if P > 1 else float('nan')
    return {'rate': round(float(r_), 4), 'clustered_se': round(se, 5),
            'iid_se': round(math.sqrt(r_ * (1 - r_) / n.sum()), 5),
            'sd_per_population_count': round(float(k.std(ddof=1)), 3) if P > 1 else None}


def run_cell(rng, name, n_d, pops):
    full_cfgs, pop_uniform, per_type, by_cfg, mixed, incl0 = [], [], {}, {}, 0, 0
    pop_counts = {}
    min_pi = np.inf
    for _ in range(pops):
        full, rows = run_population(rng, n_d)
        for t in sorted({r['type'] for r in rows}):
            rt = [r for r in rows if r['type'] == t]
            pop_counts.setdefault(t, []).append((len(rt), {k: sum(r['rej'][k] for r in rt) for k in rt[0]['rej']}))
        full_cfgs.append(mask_name(full))
        incl0 += bool(full[0, 1])
        loo_set = {r['loo_cfg'] for r in rows}
        mixed += len(loo_set) > 1
        pop_uniform.append(next(iter(loo_set)) if len(loo_set) == 1 else 'mixed')
        for r in rows:
            per_type.setdefault(r['type'], []).append(r)
            by_cfg.setdefault((r['type'], r['loo_cfg']), []).append(r)
            min_pi = min(min_pi, r['min_pi'])
    count = lambda xs: {k: xs.count(k) for k in sorted(set(xs))}
    return {
        'cell': name, 'n_01': n_d, 'populations': pops, 'persons_per_population': N, 'days': DAYS,
        'full_pool_configs': count(full_cfgs),
        'full_pool_origin0_includes_1': int(incl0),
        'populations_uniform_loo_config': count(pop_uniform), 'populations_mixed_loo': mixed,
        'by_type': {t: summarize(v) for t, v in sorted(per_type.items())},
        'by_type_and_loo_config': {f'{t} {c}': summarize(v) for (t, c), v in sorted(by_cfg.items())},
        'clustered_by_type': {t: {k: clustered(v, k) for k in v[0][1]} for t, v in sorted(pop_counts.items())},
        'per_population_counts': {t: [[n_p, k_p] for n_p, k_p in v] for t, v in sorted(pop_counts.items())},
        'min_plug_in_over_all_label_sets': float(min_pi),
    }


def evaluate(cells, z_bar):
    c = {x['cell']: x for x in cells}
    r = lambda cell, t, k: c[cell]['by_type'][t][f'reject_{k}']['rate']
    out = {}
    out[f'Z_W0_all_tests_le_{z_bar}'] = all(c['W0']['by_type']['P'][f'reject_{k}']['rate'] <= z_bar
                                            for k in ('loo', 'f2', 'pi'))
    out['M1_plug_in_nonnegative'] = all(x['min_plug_in_over_all_label_sets'] >= -1e-12 for x in cells)
    u15 = c['pi=0.15']['populations_uniform_loo_config'].get('{2},{2},{2}', 0)
    u45 = c['pi=0.45']['populations_uniform_loo_config'].get('{1,2},{1,2},{2}', 0)
    out['L1_C0_in_ge_38_of_40_at_0.15_and_C2_in_ge_38_of_40_at_0.45'] = u15 >= 38 and u45 >= 38
    out['L2a_01_loo_le_0.08_at_0.15'] = r('pi=0.15', 'D', 'loo') <= 0.08
    out['L2b_01_plugin_ge_0.35_and_own_ge_0.50_at_0.15'] = (r('pi=0.15', 'D', 'pi') >= 0.35
                                                           and r('pi=0.15', 'D', 'own') >= 0.50)
    out['L2c_WA_loo_ge_0.70_at_0.15'] = r('pi=0.15', 'A', 'loo') >= 0.70
    out['L3a_01_loo_ge_0.40_at_0.45'] = r('pi=0.45', 'D', 'loo') >= 0.40
    out['L3b_WA_loo_le_0.62_at_0.45_and_drop_ge_0.15'] = (
        r('pi=0.45', 'A', 'loo') <= 0.62 and r('pi=0.15', 'A', 'loo') - r('pi=0.45', 'A', 'loo') >= 0.15)
    out['L4_01_loo_gt_plugin_at_0.45'] = r('pi=0.45', 'D', 'loo') > r('pi=0.45', 'D', 'pi')
    out['L4_WA_loo_gt_plugin_at_0.45'] = r('pi=0.45', 'A', 'loo') > r('pi=0.45', 'A', 'pi')
    ke = c['knife edge']
    share = ke['full_pool_origin0_includes_1'] / ke['populations']
    out['L5a_knife_share_origin0_includes_1_in_0.30_0.65'] = 0.30 <= share <= 0.65
    bc = ke['by_type_and_loo_config']
    keys = [f'{t} {cfg}' for t in ('A', 'D') for cfg in ('{2},{2},{2}', '{1,2},{2},{2}')]
    if all(k in bc and bc[k]['persons'] >= 300 for k in keys):
        g = lambda t, cfg: bc[f'{t} {cfg}']['reject_loo']['rate']
        out['L5b_crossover_by_config'] = (g('A', '{2},{2},{2}') > g('A', '{1,2},{2},{2}')
                                          and g('D', '{1,2},{2},{2}') > g('D', '{2},{2},{2}'))
    else:
        out['L5b_crossover_by_config'] = 'not scored: a configuration has fewer than 300 people of a type'
    out = {k: (bool(v) if not isinstance(v, str) else v) for k, v in out.items()}
    if not out[f'Z_W0_all_tests_le_{z_bar}']:               # M1 is reported, not part of the rule
        decision = 'void: Z failed; find the bug before concluding anything'
    elif not out['L2a_01_loo_le_0.08_at_0.15']:
        decision = 'row 3: void for the threshold claim until the excess rejection is explained'
    elif out['L3a_01_loo_ge_0.40_at_0.45']:
        decision = 'row 1: keep Leap A as a threshold instrument in this world'
    else:
        decision = 'row 2: narrow Leap A to the majority direction'
    out['decision'] = decision
    bl = {}
    for key, cell, bar in (('L2a', 'pi=0.15', 0.08), ('L3a', 'pi=0.45', 0.40)):
        lo, hi = c[cell]['by_type']['D']['reject_loo']['wilson95']
        bl[key] = lo <= bar <= hi
    out['borderline_primary'] = bl
    out['knife_edge_share_origin0_includes_1'] = round(share, 4)
    return out


def fmt_rate(x):
    return f"{x['rate']:.3f} [{x['wilson95'][0]:.3f}, {x['wilson95'][1]:.3f}]"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--json', default=None)
    ap.add_argument('--pops-scale', type=float, default=1.0, help='smoke tests only; registered run uses 1')
    ap.add_argument('--run', type=int, choices=(1, 2), default=1, help='1: registered run (void); 2: amendment 1')
    ap.add_argument('--seed', type=int, default=None, help='smoke tests only; defaults to the run\'s seed')
    args = ap.parse_args()
    run = RUNS[args.run]
    seed = run['seed'] if args.seed is None else args.seed
    CELLS = cells_for(args.run)
    t0 = time.time()
    sha = hashlib.sha256(open(os.path.join(PARENT, 'estimation_sim.py'), 'rb').read()).hexdigest()
    e1 = check_e1()
    e2_sets, e2_empty, e2_worst = check_e2()
    e3 = check_e3()
    e4_n, e4_worst = check_e4()
    streams = np.random.SeedSequence(seed).spawn(len(CELLS))
    cells = []
    for (name, n_d, pops), st in zip(CELLS, streams):
        pops = max(1, int(round(pops * args.pops_scale)))
        cells.append(run_cell(np.random.default_rng(st), name, n_d, pops))
        print(f'  cell {name} done at {time.time() - t0:.1f} s', file=sys.stderr)
    ev = evaluate(cells, run['z_bar']) if args.pops_scale == 1.0 else {'note': 'smoke run; not evaluated'}
    registered = args.pops_scale == 1.0 and seed == run['seed']
    print(f'R-009 Leap A simulation (synthetic only), run {args.run}'
          + (' (registered; VOID: Z failed)' if registered and args.run == 1 else
             ' (registered by amendment 1)' if registered else ' SMOKE RUN, NOT REGISTERED.'))
    print(f'R-007 estimation_sim.py sha256 {sha}')
    print(f"E1 exact: 0->1 rows are laws, G_1 = 3/20, 3/20, 1/10, zero contrast for state 2; pi* = "
          f"{', '.join(e1['pistar'])}; Delta and rho for C0-C2 as registered.")
    print(f'E2: masked contrast equals an exact-fraction loop on {e2_sets} label sets '
          f'({e2_empty} with an empty prompt cell); largest difference {e2_worst:.1e}.')
    print(f'E3: leave-one-out targets checked for {e3} persons (pool minus own = others only; '
          f'unchanged when own labels are redrawn).')
    print(f'E4: pooled 0->1 simulator frequencies match the rows; {e4_n} transitions, largest '
          f'absolute difference {e4_worst:.4f}.')
    print(f"N = {N}, D = {DAYS}, redraws = {REDRAWS}, seed = {seed}, W0 populations = {run['w0_pops']}, "
          f"Z bar = {run['z_bar']}")
    print('\nRejection rates by cell and type [95% Wilson]; T_LOO is primary.')
    hdr = (f"{'cell':>10} {'type':>4} {'n':>6} | {'mean T_LOO':>10} | {'T_LOO':>21} | {'T_{2}':>21} | "
           f"{'T_own':>21} | {'plug-in':>21}")
    print(hdr)
    print('-' * len(hdr))
    for x in cells:
        for t, s in x['by_type'].items():
            own = fmt_rate(s['reject_own']) if 'reject_own' in s else '-'
            print(f"{x['cell']:>10} {t:>4} {s['persons']:>6} | {s['mean_t_loo']:>10.4f} | "
                  f"{fmt_rate(s['reject_loo']):>21} | {fmt_rate(s['reject_f2']):>21} | {own:>21} | "
                  f"{fmt_rate(s['reject_pi']):>21}")
    print('\nPopulation-clustered SEs (ratio estimator) against iid SEs; SD of per-population counts:')
    for x in cells:
        for t, d in x['clustered_by_type'].items():
            print(f"  {x['cell']:>10} {t}: " + '; '.join(
                f"{k} {v['rate']:.4f} cl.SE {v['clustered_se']:.4f} iid SE {v['iid_se']:.4f} sd {v['sd_per_population_count']}"
                for k, v in d.items()))
    print('\nTarget configurations (origins 0, 1, 2):')
    for x in cells:
        print(f"  {x['cell']}: full-pool per population {x['full_pool_configs']}; populations with one "
              f"leave-one-out configuration for everyone {x['populations_uniform_loo_config']}; "
              f"mixed {x['populations_mixed_loo']}; full-pool origin-0 target includes state 1 in "
              f"{x['full_pool_origin0_includes_1']} of {x['populations']}")
    for x in cells:
        if x['cell'] in ('knife edge', 'pi=0.15', 'pi=0.45'):
            print(f"\nBy type and realized leave-one-out configuration, {x['cell']}:")
            for k, s in x['by_type_and_loo_config'].items():
                t, cfg = k.split(' ', 1)
                dl = f'exact Delta {float(exact_delta(t, cfg_mask(cfg))):.4f}' if t in EXACT else ''
                print(f"  {k:22s} n {s['persons']:>5} | mean T_LOO {s['mean_t_loo']:.4f} ({dl}) | "
                      f"T_LOO {fmt_rate(s['reject_loo'])} | plug-in {fmt_rate(s['reject_pi'])}")
    print('\nChecks and predictions (as registered):')
    for k, v in ev.items():
        print(f'  {k}: {v}')
    if args.json:
        with open(args.json, 'w') as fh:
            json.dump({'entry': 'R-009', 'registration_commit': '018feca160c144ff80cfd0c0d9f5d9c15499afaf',
                       'amendment_commit': '0aed43c8da7adfb4b40f23f996baebbece091245', 'run': args.run,
                       'seed': seed, 'w0_populations': run['w0_pops'], 'z_bar': run['z_bar'],
                       'registered_run': registered, 'python': sys.version.split()[0],
                       'numpy': np.__version__, 'estimation_sim_sha256': sha, 'exact': e1,
                       'checks': {'E2_label_sets': e2_sets, 'E2_empty_cell_sets': e2_empty,
                                  'E2_worst': e2_worst, 'E3_persons': e3, 'E4_transitions': e4_n,
                                  'E4_worst': e4_worst},
                       'cells': cells, 'evaluation': ev}, fh, indent=1)
            fh.write('\n')
    print(f'elapsed {time.time() - t0:.1f} s', file=sys.stderr)


if __name__ == '__main__':
    main()
