"""R-008: does a target named in advance make per-person selection capacity testable? (synthetic)

Preregistered as R-008 in research-log/prediction-register.md, commit b78003e, before this script
was written. Synthetic worlds only; no human data, no fitted parameters, no intervention claims.
NumPy plus the standard library; seeded and deterministic. Run from the repository root:

    python -I experiments/selection-capacity/target_contrast_sim.py --json experiments/selection-capacity/target_contrast_sim.json

R-007's world and simulator are imported from estimation_sim.py, unchanged (its sha256 is printed).

Worlds, as registered (three states 0 < 1 < 2, two prompts, h = 1, prompt-0 matrix B):
  W0  prompt 1 also uses B, so G = 0;
  WA  R-007's A_delta at delta = 0.15: mass moves to state 2 (the model holds; G = 0.15);
  WC  "calming": mass delta = 0.15 moves to state 1 from states 0 and 2 in proportion to their
      prompt-0 probabilities (G = 0.15; the named target F = {2} is wrong here).
Sampling as R-007: 6 beeps a day, within-day transitions, D = 10, 40, 86 days.

Statistics, per person (w_s = share of the person's transitions that start in s):
  T_F   target contrast sum_s w_s [P(2 | s, 1) - P(2 | s, 0)], F = {2}; a state where either prompt
        was never observed contributes 0;
  G_PI  R-007's plug-in, on the same persons and the same redraws.
Tests: randomization, 199 redraws of all prompt labels with the path fixed; one-sided T_F (primary),
two-sided T_F, and the one-sided plug-in.

Exact facts and code checks run here:
  Y1  [MATH] WC's rows are laws with G_1(s) = delta; in WA the F = {2} contrast equals delta = G_1(s)
      in every state, and in WC it is -3/140, -3/40, -9/70 (exact fractions).
  Y2  [MATH] N1 on random worlds in exact fractions: with two prompts G_1 = max_F |P(F) - Q(F)|
      (2,000 pairs); with three prompts every target range is <= G_1 (1,000 triples; strict cases
      counted), plus an exact strict example.
  Y3  code: vectorized T_F equals a direct exact-fraction loop on 1,200 label sets from 2- to
      10-day series (empty cells occur), and swapping every label negates T_F (N2's symmetry).
  Y4  code: pooled simulator frequencies match WC's rows within 0.01.
  Z1, Z2 (registered code checks) are evaluated on the W0 cells.
"""
import argparse
import hashlib
import json
import math
import os
import sys
import time
from fractions import Fraction as Fr
from itertools import combinations

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)                                   # -I drops the script directory
sys.dont_write_bytecode = True                             # leave no __pycache__ in the repository
import estimation_sim as r7                                # noqa: E402  R-007, unchanged

K = r7.K
B_ROWS = r7.B_ROWS
DAYS = r7.DAYS
DATASET = r7.DATASET
SEED = 20261205
ALPHA = 0.05
TIE_TOL = r7.TIE_TOL
DELTA = Fr(15, 100)
TARGET = 2


def c_rows(delta):
    """WC: mass delta moves to state 1 from states 0 and 2, in proportion to prompt-0 probabilities."""
    rows = []
    for r in B_ROWS:
        rest = r[0] + r[2]
        rows.append([r[0] - delta * r[0] / rest, r[1] + delta, r[2] - delta * r[2] / rest])
    return rows


WORLDS = [('W0', Fr(0), r7.a_rows), ('WA', DELTA, r7.a_rows), ('WC', DELTA, c_rows)]


# ---------- Y1: exact facts about the three worlds
def check_y1():
    assert r7.check_x1()
    b = B_ROWS
    a, c = r7.a_rows(DELTA), c_rows(DELTA)
    for row in a + c:
        assert sum(row) == 1 and min(row) >= 0
    assert r7.a_rows(Fr(0)) == b
    assert r7.g1_exact(b, a) == [DELTA] * K and r7.g1_exact(b, c) == [DELTA] * K
    contrast_a = [a[s][TARGET] - b[s][TARGET] for s in range(K)]
    contrast_c = [c[s][TARGET] - b[s][TARGET] for s in range(K)]
    assert contrast_a == [DELTA] * K
    assert contrast_c == [Fr(-3, 140), Fr(-3, 40), Fr(-9, 70)], contrast_c
    best_c = [c[s][1] - b[s][1] for s in range(K)]           # the right target in WC is {1}
    assert best_c == [DELTA] * K
    return {'WA_contrast_F2': [str(x) for x in contrast_a],
            'WC_contrast_F2': [str(x) for x in contrast_c],
            'WC_contrast_F1': [str(x) for x in best_c]}


# ---------- Y2: N1 on random worlds, exact
SUBSETS = [F for r in range(K + 1) for F in combinations(range(K), r)]


def _law(rng):
    while True:
        v = rng.integers(0, 13, size=K)
        if v.sum() > 0:
            return [Fr(int(x), int(v.sum())) for x in v]


def _g1(laws):
    return sum(max(p[e] for p in laws) for e in range(K)) - 1


def check_y2(pairs=2000, triples=1000):
    rng = np.random.default_rng(SEED + 1)                  # separate from the registered streams
    for _ in range(pairs):
        p, q = _law(rng), _law(rng)
        tv = max(abs(sum(p[e] for e in F) - sum(q[e] for e in F)) for F in SUBSETS)
        assert _g1([p, q]) == tv
    strict = 0
    for _ in range(triples):
        laws = [_law(rng) for _ in range(3)]
        g = _g1(laws)
        widest = max(max(sum(p[e] for e in F) for p in laws) - min(sum(p[e] for e in F) for p in laws)
                     for F in SUBSETS)
        assert widest <= g
        strict += widest < g
    det = [[Fr(int(e == a)) for e in range(K)] for a in range(K)]   # each prompt reaches one state
    det_widest = max(max(sum(p[e] for e in F) for p in det) - min(sum(p[e] for e in F) for p in det)
                     for F in SUBSETS)
    assert _g1(det) == 2 and det_widest == 1
    return {'pairs_equal': pairs, 'triples_bounded': triples, 'triples_strict': int(strict),
            'deterministic_example': {'G1': 2, 'widest_target_range': 1}}


# ---------- the target contrast for many label sets at once
def target_contrast(labels, onehot, w):
    p, n = r7._rows(r7._counts(labels, onehot))            # p (L, prompt, from, to); n (L, prompt, from)
    valid = (n[:, 0] > 0) & (n[:, 1] > 0)                  # (L, K)
    d = np.where(valid, np.nan_to_num(p[:, 1, :, TARGET]) - np.nan_to_num(p[:, 0, :, TARGET]), 0.0)
    return d @ w


# ---------- Y3: vectorized T_F against an exact loop, and label-swap antisymmetry
def reference_tf(s_from, a, e_to):
    n = {(s, x): 0 for s in range(K) for x in (0, 1)}
    hit = {(s, x): 0 for s in range(K) for x in (0, 1)}
    for t in range(len(s_from)):
        n[(s_from[t], a[t])] += 1
        hit[(s_from[t], a[t])] += e_to[t] == TARGET
    tf = Fr(0)
    for s in range(K):
        if n[(s, 0)] and n[(s, 1)]:
            w = Fr(sum(1 for x in s_from if x == s), len(s_from))
            tf += w * (Fr(hit[(s, 1)], n[(s, 1)]) - Fr(hit[(s, 0)], n[(s, 0)]))
    return tf


def check_y3(cases=300):
    rng = np.random.default_rng(SEED + 2)                  # separate from the registered streams
    worst, worst_swap, empty = 0.0, 0.0, 0
    for i in range(cases):
        name, delta, rows_fn = WORLDS[i % 3]
        days = [2, 3, 4, 10][i % 4]
        p0, p1 = np.array(B_ROWS, dtype=float), np.array(rows_fn(delta), dtype=float)
        s_from, a_obs, e_to, _ = r7.simulate_person(rng, p0, p1, r7.stationary((p0 + p1) / 2), days)
        n = s_from.size
        onehot = np.zeros((n, K * K))
        onehot[np.arange(n), s_from * K + e_to] = 1.0
        w = np.bincount(s_from, minlength=K) / n
        labels = np.vstack([a_obs[None, :], (rng.random((3, n)) < 0.5).astype(np.int64)])
        v = target_contrast(labels.astype(float), onehot, w)
        v_swap = target_contrast((1 - labels).astype(float), onehot, w)
        for row in range(labels.shape[0]):
            ref = reference_tf(s_from.tolist(), labels[row].tolist(), e_to.tolist())
            worst = max(worst, abs(v[row] - float(ref)))
            cells = {(int(s), int(x)) for s, x in zip(s_from, labels[row])}
            empty += any((s, x) not in cells for s in range(K) for x in (0, 1))
        worst_swap = max(worst_swap, float(np.abs(v_swap + v).max()))
    assert worst < 1e-12, worst
    assert worst_swap <= 1e-15, worst_swap
    return {'label_sets': cases * 4, 'largest_difference': worst,
            'largest_swap_residual': worst_swap, 'label_sets_with_an_empty_cell': int(empty)}


# ---------- Y4: the simulator draws WC's rows
def check_y4(persons=500, days=86):
    rng = np.random.default_rng(SEED + 3)                  # separate from the registered streams
    p0, p1 = np.array(B_ROWS, dtype=float), np.array(c_rows(DELTA), dtype=float)
    counts = np.zeros((2, K, K))
    for _ in range(persons):
        s_from, a_obs, e_to, _ = r7.simulate_person(rng, p0, p1, r7.stationary((p0 + p1) / 2), days)
        np.add.at(counts, (a_obs, s_from, e_to), 1)
    freq = counts / counts.sum(axis=2, keepdims=True)
    worst = float(np.abs(freq - np.stack([p0, p1])).max())
    assert worst < 0.01, worst
    return {'transitions': persons * days * (r7.BEEPS_PER_DAY - 1), 'largest_difference': worst}


def expected_shares(pi_start, p_mix):
    """Expected share of within-day transitions that start in each state (descriptive)."""
    tot, x = np.zeros(K), pi_start.copy()
    for _ in range(r7.BEEPS_PER_DAY - 1):
        tot += x
        x = x @ p_mix
    return tot / tot.sum()


def run_cell(rng, world, delta, rows_fn, days, persons, redraws):
    p0 = np.array(B_ROWS, dtype=float)
    p1 = np.array(rows_fn(delta), dtype=float)
    pi_start = r7.stationary((p0 + p1) / 2)
    shares = expected_shares(pi_start, (p0 + p1) / 2)
    tf, gpi = [], []
    rej = {'tf_one': 0, 'tf_two': 0, 'pi_one': 0}
    for _ in range(persons):
        s_from, a_obs, e_to, _ = r7.simulate_person(rng, p0, p1, pi_start, days)
        n = s_from.size
        onehot = np.zeros((n, K * K))
        onehot[np.arange(n), s_from * K + e_to] = 1.0
        w = np.bincount(s_from, minlength=K) / n
        labels = np.vstack([a_obs[None, :],
                            (rng.random((redraws, n)) < 0.5).astype(np.int64)]).astype(float)
        t = target_contrast(labels, onehot, w)
        g = r7.plug_in(labels, onehot, w)
        tf.append(t[0])
        gpi.append(g[0])
        rej['tf_one'] += (1 + np.sum(t[1:] >= t[0] - TIE_TOL)) / (redraws + 1) <= ALPHA
        rej['tf_two'] += (1 + np.sum(np.abs(t[1:]) >= abs(t[0]) - TIE_TOL)) / (redraws + 1) <= ALPHA
        rej['pi_one'] += (1 + np.sum(g[1:] >= g[0] - TIE_TOL)) / (redraws + 1) <= ALPHA
    tf, gpi = np.array(tf), np.array(gpi)

    def summ(x):
        return {'mean': round(float(x.mean()), 5), 'sd': round(float(x.std(ddof=1)), 5),
                'se_mean': round(float(x.std(ddof=1) / math.sqrt(x.size)), 5)}

    def rate(k):
        return {'rate': round(int(rej[k]) / persons, 4), 'wilson95': r7.wilson(int(rej[k]), persons)}
    contrast = (p1 - p0)[:, TARGET]
    return {
        'world': world, 'G_true': float(delta), 'days': days, 'dataset_budget': DATASET[days],
        'transitions_per_person': days * (r7.BEEPS_PER_DAY - 1), 'persons': persons,
        'redraws': redraws, 'start_law': [round(float(v), 6) for v in pi_start],
        'expected_shares': [round(float(v), 6) for v in shares],
        'target_contrast_at_expected_shares': round(float(shares @ contrast), 6),
        'target_contrast': summ(tf), 'plug_in': summ(gpi),
        'reject_tf_one': rate('tf_one'), 'reject_tf_two': rate('tf_two'),
        'reject_plug_in': rate('pi_one'),
    }


def evaluate(cells):
    c = {(r['world'], r['days']): r for r in cells}

    def pw(world, D, k):
        return c[(world, D)][k]['rate']
    tests = ('reject_tf_one', 'reject_tf_two', 'reject_plug_in')
    out = {}
    out['Z1_size_le_0.065_all'] = all(pw('W0', D, k) <= 0.065 for D in DAYS for k in tests)
    out['Z2_tf_null_mean_within_3se_all'] = all(
        abs(c[('W0', D)]['target_contrast']['mean']) <= 3 * c[('W0', D)]['target_contrast']['se_mean']
        for D in DAYS)
    for D in DAYS:
        out[f'Q1_tf_one_power_ge_0.80_WA_D{D}'] = pw('WA', D, 'reject_tf_one') >= 0.80
    out['Q2_tf_one_beats_plug_in_by_0.10_WA_all'] = all(
        pw('WA', D, 'reject_tf_one') - pw('WA', D, 'reject_plug_in') >= 0.10 - 1e-12 for D in DAYS)
    out['Q3_tf_one_power_le_0.05_WC_all'] = all(pw('WC', D, 'reject_tf_one') <= 0.05 for D in DAYS)
    out['Q4_plug_in_WC_within_0.10_of_WA_all'] = all(
        abs(pw('WC', D, 'reject_plug_in') - pw('WA', D, 'reject_plug_in')) <= 0.10 + 1e-12
        for D in DAYS)
    out['Q5a_two_sided_0.05_to_0.15_below_one_sided_WA_D10_D40'] = all(
        0.05 - 1e-12 <= pw('WA', D, 'reject_tf_one') - pw('WA', D, 'reject_tf_two') <= 0.15 + 1e-12
        for D in (10, 40))
    out['Q5b_two_sided_below_plug_in_WC_D40_D86'] = all(
        pw('WC', D, 'reject_tf_two') < pw('WC', D, 'reject_plug_in') for D in (40, 86))
    first = next((D for D in DAYS if pw('WA', D, 'reject_tf_one') >= 0.80), None)
    if not (out['Z1_size_le_0.065_all'] and out['Z2_tf_null_mean_within_3se_all']):
        decision = 'void: Z1 or Z2 failed; find the bug before concluding anything'
    elif first == 10:
        decision = ("row 1: lift R-007's narrowing for target-specific capacity; testable per "
                    "person at 0073 sizes under the one-parameter model")
    elif first is not None:
        decision = (f"row 2: refine R-007's narrowing, don't reverse it; direction-free per-person G "
                    f"stays model-level, target-specific capacity is testable per person from "
                    f"D = {first} if the target is named before the data")
    else:
        decision = "row 3: R-007's narrowing stands; a named target does not rescue per-person tests"
    borderline = [D for D in DAYS
                  if c[('WA', D)]['reject_tf_one']['wilson95'][0] <= 0.80
                  <= c[('WA', D)]['reject_tf_one']['wilson95'][1]]
    out = {k: bool(v) for k, v in out.items()}
    out['decision'] = decision
    out['borderline_D_for_primary_power'] = borderline
    out['reporting_rule_applies'] = out['Q3_tf_one_power_le_0.05_WC_all']
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--persons', type=int, default=2000)
    ap.add_argument('--redraws', type=int, default=199)
    ap.add_argument('--json', default=None)
    args = ap.parse_args()
    t0 = time.time()
    with open(os.path.join(HERE, 'estimation_sim.py'), 'rb') as fh:
        r7_sha = hashlib.sha256(fh.read()).hexdigest()
    y1, y2, y3, y4 = check_y1(), check_y2(), check_y3(), check_y4()
    streams = np.random.SeedSequence(SEED).spawn(len(WORLDS) * len(DAYS))
    cells, i = [], 0
    for world, delta, rows_fn in WORLDS:
        for days in DAYS:
            cells.append(run_cell(np.random.default_rng(streams[i]), world, delta, rows_fn, days,
                                  args.persons, args.redraws))
            i += 1
    ev = evaluate(cells)
    print('R-008 target-contrast simulation (synthetic only). R-007 simulator estimation_sim.py '
          f'sha256 {r7_sha}.')
    print(f"Y1 exact: WC rows are laws with G_1(s) = 3/20; F = {{2}} contrast is 3/20 in every state "
          f"in WA and {', '.join(y1['WC_contrast_F2'])} in WC (best target {{1}}: 3/20).")
    print(f"Y2 exact: G_1 = max_F |P(F) - Q(F)| on {y2['pairs_equal']} random pairs; every target "
          f"range <= G_1 on {y2['triples_bounded']} random triples, strictly on "
          f"{y2['triples_strict']}; deterministic three-prompt example G_1 = 2, widest range = 1.")
    print(f"Y3: vectorized T_F equals an exact-fraction loop on {y3['label_sets']} label sets "
          f"({y3['label_sets_with_an_empty_cell']} with an empty cell); largest difference "
          f"{y3['largest_difference']:.1e}; label swap negates T_F (largest residual "
          f"{y3['largest_swap_residual']:.1e}).")
    print(f"Y4: pooled simulator frequencies match WC's rows; {y4['transitions']} transitions, "
          f"largest absolute difference {y4['largest_difference']:.4f}.")
    print(f'persons per cell = {args.persons}, redraws = {args.redraws}, seed = {SEED}')
    hdr = (f"{'world':>5} {'G':>4} {'D':>3} {'n':>4} | {'E[T_F]':>7} {'T_F mean':>8} {'T_F sd':>6} | "
           f"{'PI mean':>7} {'PI sd':>6} | {'T_F one-sided [95%]':>22} | "
           f"{'T_F two-sided [95%]':>22} | {'plug-in [95%]':>22}")
    print(hdr)
    print('-' * len(hdr))
    for r in cells:
        tfs, pis = r['target_contrast'], r['plug_in']
        cols = []
        for k in ('reject_tf_one', 'reject_tf_two', 'reject_plug_in'):
            x = r[k]
            cols.append(f"{x['rate']:>6.4f} [{x['wilson95'][0]:.4f}, {x['wilson95'][1]:.4f}]")
        print(f"{r['world']:>5} {r['G_true']:>4.2f} {r['days']:>3} {r['transitions_per_person']:>4} | "
              f"{r['target_contrast_at_expected_shares']:>7.4f} {tfs['mean']:>8.4f} {tfs['sd']:>6.4f} | "
              f"{pis['mean']:>7.4f} {pis['sd']:>6.4f} | " + ' | '.join(cols))
    print('E[T_F] is the F = {2} contrast at the expected start-state shares (descriptive).')
    print('Checks and predictions (as registered):')
    for k, v in ev.items():
        print(f'  {k}: {v}')
    if args.json:
        with open(args.json, 'w') as fh:
            json.dump({'entry': 'R-008', 'seed': SEED, 'python': sys.version.split()[0],
                       'numpy': np.__version__, 'r007_simulator_sha256': r7_sha,
                       'checks': {'Y1': y1, 'Y2': y2, 'Y3': y3, 'Y4': y4},
                       'cells': cells, 'evaluation': ev}, fh, indent=1)
            fh.write('\n')
    print(f'elapsed {time.time() - t0:.1f} s', file=sys.stderr)


if __name__ == '__main__':
    main()
