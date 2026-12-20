"""Reviewer checks of leap_a_sim.py's code path (non-registered seeds 2026120811-2026120813 only).

1. World constants: L.ROWS / L.START against rows and stationary laws rebuilt here in exact fractions.
2. Edge cases of target_mask and contrast_from_rows: exact ties, empty pooled arm, person-level empty cells.
3. An independent re-implementation of run_population's per-person pipeline: per-person counts by a Python
   loop, leave-one-out pools summed over the others directly (never pool minus own), targets decided with
   Fractions, label-set counts by bincount (not R-007's matmul), statistics and p-values written afresh.
   It replays the same RNG stream and compares every person's target, observed T_LOO (also in exact
   fractions) and all four rejection decisions with L.run_population.
4. Leak test: replacing person i's own data by fresh data (path and labels) leaves the code's F_i unchanged,
   while the full-pool target is free to move.
Seeds: 2026120811 (knife edge), 2026120812 (W0), 2026120813 (pi = 0.45), 2026120814 (leak test).
Usage (from this folder): python3 -I code_path_checks.py
"""
import os
import sys
from fractions import Fraction as Fr

import numpy as np

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))  # in the repository: r009-leap-a/
import leap_a_sim as L                                       # noqa: E402
r7 = L.r7
K, N, DAYS, R = 3, 227, 40, 199

# ---------- 1. world constants
B = [[Fr(6, 10), Fr(3, 10), Fr(1, 10)], [Fr(2, 10), Fr(6, 10), Fr(2, 10)], [Fr(1, 10), Fr(3, 10), Fr(6, 10)]]
d = Fr(3, 20)
WA = [[r[0] - d * r[0] / (r[0] + r[1]), r[1] - d * r[1] / (r[0] + r[1]), r[2] + d] for r in B]
D01 = [[r[0] - min(d, r[0]), r[1] + min(d, r[0]), r[2]] for r in B]


def stat_power(P1, it=4000):                                 # power iteration in floats, a third method
    M = (np.array(B, float) + np.array(P1, float)) / 2
    v = np.ones(K) / K
    for _ in range(it):
        v = v @ M
    return v


for t, rows in (('P', B), ('A', WA), ('D', D01)):
    assert np.array_equal(L.ROWS[t], np.array(rows, float)), t
    assert np.allclose(L.START[t], stat_power(rows), atol=1e-14, rtol=0), (t, L.START[t], stat_power(rows))
assert np.array_equal(L.P0, np.array(B, float))
print('1. ROWS and START match rows rebuilt here and power-iteration stationary laws (atol 1e-14).')

# ---------- 2. edge cases
c = np.zeros((2, K, K), dtype=np.int64)
c[0, 0] = [2, 2, 0]; c[1, 0] = [1, 1, 0]                     # origin 0: identical proportions -> empty target
c[0, 1] = [3, 1, 2]; c[1, 1] = [6, 1, 5]                     # origin 1: 3/6 vs 6/12 tie; 1/6 > 1/12? no; 2/6 < 5/12
c[0, 2] = [0, 0, 0]; c[1, 2] = [5, 0, 1]                     # origin 2: empty prompt-0 arm -> empty target
m = L.target_mask(c)
assert m.tolist() == [[0, 0, 0], [0, 0, 1], [0, 0, 0]], m
c2 = c.copy(); c2[0, 0] = [1000001, 999999, 0]; c2[1, 0] = [1, 1, 0]   # 1/2 > 999999/2000000 strictly for e=1
assert L.target_mask(c2)[0].tolist() == [0, 1, 0]
# person with no prompt-1 transition from origin 2: origin 2 must contribute 0 whatever the target
s_from = np.array([0, 0, 1, 1, 2, 2, 0, 1]); e_to = np.array([1, 2, 1, 2, 2, 0, 0, 1]); a = np.array([1, 0, 1, 0, 0, 0, 1, 1])
onehot, w = L.person_arrays(s_from, e_to)
full_mask = np.ones((K, K)); only2 = np.zeros((K, K)); only2[:, 2] = 1
v_full = L.masked_contrast(a[None].astype(float), onehot, w, full_mask)[0]
v_2 = L.masked_contrast(a[None].astype(float), onehot, w, only2)[0]
# by hand, F = {2}: origin 0: prompt1 {1,0} -> 0/2, prompt0 {2} -> 1/1: -1; origin 1: p1 {1,1} 0/2, p0 {2} 1/1: -1;
# origin 2 has no prompt-1 transition -> 0. Weights 3/8, 3/8, 2/8.
assert abs(v_2 - (3 / 8 * -1 + 3 / 8 * -1)) < 1e-15 and abs(v_full) < 1e-15, (v_2, v_full)
assert (1 + 9) / 200 <= 0.05 and not (1 + 10) / 200 <= 0.05
print('2. strict ">" in integers (ties excluded), empty pooled arm -> empty set, empty person cell -> 0,'
      ' empty target -> 0, and p <= 0.05 iff at most 9 of 199 redraws reach T_obs: all as registered.')


# ---------- 3. independent re-implementation, replaying the RNG stream
def counts_loop(s_from, a, e_to):
    out = np.zeros((2, K, K), dtype=np.int64)
    for s, x, e in zip(s_from.tolist(), a.tolist(), e_to.tolist()):
        out[x, s, e] += 1
    return out


def target_frac(cnt):
    F = [[] for _ in range(K)]
    for s in range(K):
        n0, n1 = int(cnt[0, s].sum()), int(cnt[1, s].sum())
        if n0 and n1:
            F[s] = [e for e in range(K) if Fr(int(cnt[1, s, e]), n1) > Fr(int(cnt[0, s, e]), n0)]
    return F


def name(F):
    return ','.join('{' + ','.join(str(e) for e in f) + '}' for f in F)


def labelset_counts(labels, s_from, e_to):
    Lr, n = labels.shape
    idx = labels * (K * K) + s_from[None] * K + e_to[None] + (np.arange(Lr) * 2 * K * K)[:, None]
    return np.bincount(idx.ravel(), minlength=Lr * 2 * K * K).reshape(Lr, 2, K, K)


def stats_indep(cnt, w, F):
    n = cnt.sum(axis=3).astype(float)                      # (L, 2, K)
    ok = (n[:, 0] > 0) & (n[:, 1] > 0)
    with np.errstate(invalid='ignore', divide='ignore'):
        p = np.where(n[..., None] > 0, cnt / n[..., None], 0.0)
    T = np.zeros(cnt.shape[0])
    for s in range(K):
        if F[s]:
            T += w[s] * np.where(ok[:, s], sum(p[:, 1, s, e] - p[:, 0, s, e] for e in F[s]), 0.0)
    return T


def plug_indep(cnt, w):
    n = cnt.sum(axis=3).astype(float)
    ok = (n[:, 0] > 0) & (n[:, 1] > 0)
    with np.errstate(invalid='ignore', divide='ignore'):
        p = np.where(n[..., None] > 0, cnt / n[..., None], 0.0)
    g = np.maximum(p[:, 0], p[:, 1]).sum(axis=2) - 1.0      # (L, K)
    return (np.where(ok, g, 0.0) * w[None]).sum(axis=1)


def t_obs_exact(s_from, a, e_to, F):
    nn = {(s, x): 0 for s in range(K) for x in (0, 1)}
    hit = {(s, x): 0 for s in range(K) for x in (0, 1)}
    for s, x, e in zip(s_from.tolist(), a.tolist(), e_to.tolist()):
        nn[(s, x)] += 1
        hit[(s, x)] += e in F[s]
    tot = Fr(0)
    for s in range(K):
        if nn[(s, 0)] and nn[(s, 1)] and F[s]:
            tot += Fr(nn[(s, 0)] + nn[(s, 1)], len(s_from)) * (Fr(hit[(s, 1)], nn[(s, 1)]) - Fr(hit[(s, 0)], nn[(s, 0)]))
    return tot


def reject(v):
    return bool((1 + np.sum(v[1:] >= v[0] - 1e-9)) / 200 <= 0.05)


def replay(seed, n_d):
    full, rows = L.run_population(np.random.default_rng(seed), n_d)
    rng = np.random.default_rng(seed)
    types = ['P'] * N if n_d is None else ['D'] * n_d + ['A'] * (N - n_d)
    data = [r7.simulate_person(rng, L.P0, L.ROWS[t], L.START[t], DAYS)[:3] for t in types]
    cs = [counts_loop(*x) for x in data]
    mism, worst, worst_exact, nrej = 0, 0.0, 0.0, {}
    for i, (t, (s_from, a, e_to)) in enumerate(zip(types, data)):
        others = np.zeros((2, K, K), dtype=np.int64)
        for j in range(N):
            if j != i:
                others += cs[j]
        F = target_frac(others)
        labels = np.vstack([a[None], (rng.random((R, s_from.size)) < 0.5).astype(np.int64)])
        cnt = labelset_counts(labels, s_from, e_to)
        w = np.bincount(s_from, minlength=K) / s_from.size
        st = {'loo': stats_indep(cnt, w, F), 'f2': stats_indep(cnt, w, [[2]] * K), 'pi': plug_indep(cnt, w)}
        if t != 'P':
            st['own'] = stats_indep(cnt, w, [[2] if t == 'A' else [1]] * K)
        rej = {k: reject(v) for k, v in st.items()}
        r = rows[i]
        ok = r['type'] == t and r['loo_cfg'] == name(F) and r['rej'] == rej
        worst = max(worst, abs(r['t_loo'] - st['loo'][0]))
        worst_exact = max(worst_exact, abs(r['t_loo'] - float(t_obs_exact(s_from, a, e_to, F))))
        mism += not ok
        for k, v in rej.items():
            nrej[k] = nrej.get(k, 0) + v
    cfgs = sorted({r['loo_cfg'] for r in rows})
    print(f'3. seed {seed}, n_01 = {n_d}: {N} persons, {mism} mismatches in target/type/rejections; '
          f'|T_LOO obs| diff vs re-implementation {worst:.1e}, vs exact fractions {worst_exact:.1e}; '
          f'LOO configs {cfgs}; rejections {nrej}')
    assert mism == 0 and worst < 1e-12 and worst_exact < 1e-12
    return data, cs, types


data, cs, types = replay(2026120811, 68)                     # knife edge: mixed LOO targets are possible
replay(2026120812, None)                                     # W0
replay(2026120813, 102)                                      # pi = 0.45

# ---------- 4. leak test: fresh own data, same F_i
rng = np.random.default_rng(2026120814)
total = sum(cs)
changed_full = 0
for i in range(0, N, 7):
    m_loo = L.target_mask(total - cs[i])
    for _ in range(3):
        x = r7.simulate_person(rng, L.P0, L.ROWS[types[i]], L.START[types[i]], DAYS)[:3]
        if _ == 2:                                           # an extreme own dataset: every prompt-1 move goes to state 1
            x = (x[0], np.ones_like(x[1]), np.ones_like(x[2]))
        c_new = L.person_counts(*x)
        new_total = total - cs[i] + c_new
        assert np.array_equal(L.target_mask(new_total - c_new), m_loo)
        changed_full += not np.array_equal(L.target_mask(new_total), L.target_mask(total))
print(f'4. F_i unchanged for 33 persons x 3 replacement datasets (incl. an extreme one); the full-pool target'
      f' changed in {changed_full} of 99 replacements, so own data would have moved a non-LOO target.')
