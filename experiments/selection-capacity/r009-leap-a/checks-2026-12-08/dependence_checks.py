"""Reviewer check of the W0 dependence explanation (non-registered seeds 2026120815-2026120818 only).

A. Gaussian caricature of the leave-one-out sign rule: c_i ~ N(0,1) iid, F_i = sign(sum_{j != i} c_j),
   T_i = c_i F_i, reject when T_i > z_0.95 (exact, since T_i | F_i ~ N(0,1)). If "each person's data pull
   the others' targets" is the whole story, this should give a design effect near 2 at N = 227 and pairs
   whose chance contrasts point opposite ways should never reject together. The mechanism also implies
   that the design effect grows with N (roughly 1 + c sqrt(N)), which the register does not say.
B. The real W0 model at N = 57 and N = 908 (the registered N is 227), T_LOO and the fixed-target T_{2}
   as a control, to see whether the design effect scales with N as the caricature suggests.
Usage (from this folder): python3 -I dependence_checks.py
"""
import math
import os
import sys
import time

import numpy as np

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))  # in the repository: r009-leap-a/
import leap_a_sim as L                                       # noqa: E402
r7 = L.r7
Z95 = 1.6448536269514722

# ---------- A. Gaussian caricature
rng = np.random.default_rng(2026120815)
print('A. Gaussian caricature (1-D leave-one-out sign target), 20,000 populations each:')
for n in (57, 227, 908):
    P = 20000 if n < 908 else 8000
    c = rng.standard_normal((P, n))
    S = c.sum(axis=1, keepdims=True)
    rej = c * np.sign(S - c) > Z95
    k = rej.sum(axis=1)
    r = k.mean() / n
    deff = k.var(ddof=1) / (n * r * (1 - r))
    same = np.sign(c[:, 0]) == np.sign(c[:, 1])
    both = rej[:, 0] & rej[:, 1]
    print(f'   N = {n:4d} ({P} pops): rate {r:.4f}; design effect {deff:.2f}; '
          f'P(both of a pair reject) same-sign {both[same].mean():.5f}, opposite-sign {both[~same].mean():.5f}; '
          f'independence would give {r * r:.5f} overall vs observed {both.mean():.5f}')

# ---------- B. the real W0 model at other N (same functions as run_population, own loop)
def w0_counts(rng, n, pops):
    out = []
    for _ in range(pops):
        data = [r7.simulate_person(rng, L.P0, L.ROWS['P'], L.START['P'], L.DAYS)[:3] for _ in range(n)]
        cs = [L.person_counts(*x) for x in data]
        total = sum(cs)
        kk = {'loo': 0, 'f2': 0}
        for (s_from, a_obs, e_to), c in zip(data, cs):
            onehot, w = L.person_arrays(s_from, e_to)
            labels = np.vstack([a_obs[None, :], (rng.random((L.REDRAWS, s_from.size)) < 0.5).astype(np.int64)]).astype(float)
            p, nn = r7._rows(r7._counts(labels, onehot))
            for key, m in (('loo', L.target_mask(total - c)), ('f2', L.MASK_2)):
                v = L.contrast_from_rows(p, nn, w, m)
                kk[key] += bool((1 + np.sum(v[1:] >= v[0] - L.TIE_TOL)) / (L.REDRAWS + 1) <= L.ALPHA)
        out.append(kk)
    return out


print('B. Real W0 model (D = 40, 199 redraws), design effect = var(per-population count) / binomial var:')
for n, pops, seed in ((57, 400, 2026120816), (908, 80, 2026120817)):
    t0 = time.time()
    res = w0_counts(np.random.default_rng(seed), n, pops)
    for key in ('loo', 'f2'):
        k = np.array([x[key] for x in res], float)
        r = k.sum() / (n * pops)
        deff = k.var(ddof=1) / (n * r * (1 - r))
        rel = math.sqrt(2 / (pops - 1))                    # rough relative SE of a variance estimate
        print(f'   N = {n:4d}, {pops} pops, seed {seed}: {key:4s} rate {r:.4f} (iid SE {math.sqrt(r * (1 - r) / (n * pops)):.4f});'
              f' design effect {deff:.2f} (+/- {deff * rel:.2f})')
    print(f'      ({time.time() - t0:.0f} s)')
print('   Registered N = 227 for comparison: seed 12 T_LOO 1.99, run 2 T_LOO 2.24 (binomial at the observed rate).')
