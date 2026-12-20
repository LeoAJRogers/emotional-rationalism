"""Post-run investigation of the failed Z check (W0 T_LOO 524/9080 = 0.0577 > 0.057), on NON-registered
seeds. Question: is the leave-one-out test anti-conservative under the global null, or was 0.0577 chance?
Per W0 population: T_LOO with the person's own leave-one-out target; T_FULL with the full-pool target
(includes the person's own data, so it is NOT expected to be exact); T_IND with a target taken from an
independent W0 population (exact by construction). Same redraws for all three.
Usage: python3 -I z_investigation.py SEED POPS
"""
import sys
import os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.dont_write_bytecode = True
import leap_a_sim as L                                     # noqa: E402
r7 = L.r7

seed, pops = int(sys.argv[1]), int(sys.argv[2])
rng = np.random.default_rng(seed)


def pop_data():
    data = [r7.simulate_person(rng, L.P0, L.ROWS['P'], L.START['P'], L.DAYS)[:3] for _ in range(L.N)]
    cs = [L.person_counts(*x) for x in data]
    return data, cs, sum(cs)


k = {'loo': [], 'full': [], 'ind': []}
for _ in range(pops):
    data, cs, total = pop_data()
    _, _, total_ind = pop_data()
    m_full, m_ind = L.target_mask(total), L.target_mask(total_ind)
    kk = {x: 0 for x in k}
    for (s_from, a_obs, e_to), c in zip(data, cs):
        onehot, w = L.person_arrays(s_from, e_to)
        labels = np.vstack([a_obs[None, :], (rng.random((L.REDRAWS, s_from.size)) < 0.5).astype(np.int64)]).astype(float)
        p, n = r7._rows(r7._counts(labels, onehot))
        for name, m in (('loo', L.target_mask(total - c)), ('full', m_full), ('ind', m_ind)):
            v = L.contrast_from_rows(p, n, w, m)
            kk[name] += bool((1 + np.sum(v[1:] >= v[0] - L.TIE_TOL)) / (L.REDRAWS + 1) <= L.ALPHA)
    for x in k:
        k[x].append(kk[x])
n = pops * L.N
for x, v in k.items():
    v = np.array(v)
    rate = v.sum() / n
    se_iid = np.sqrt(0.05 * 0.95 / n)
    se_cl = v.std(ddof=1) / L.N / np.sqrt(pops)              # SE from between-population spread
    print(f'{x:5s}: {v.sum()}/{n} = {rate:.4f}  (z vs 0.05 iid {(rate - 0.05) / se_iid:+.2f}; '
          f'clustered SE {se_cl:.4f}, iid SE {se_iid:.4f}); per-population counts SD {v.std(ddof=1):.2f} '
          f'(binomial SD {np.sqrt(L.N * 0.05 * 0.95):.2f})')
