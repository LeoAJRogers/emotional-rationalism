# Diagnostic on the NON-registered smoke seed (1): why was one pi=0.15 population mixed?
import sys, numpy as np
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__))))
sys.dont_write_bytecode = True
import leap_a_sim as L
r7 = L.r7
st = np.random.SeedSequence(1).spawn(4)[1]
rng = np.random.default_rng(st)
for pop in range(2):
    n_d = 34
    types = ['D'] * n_d + ['A'] * (L.N - n_d)
    data = [r7.simulate_person(rng, L.P0, L.ROWS[t], L.START[t], L.DAYS)[:3] for t in types]
    cs = [L.person_counts(*x) for x in data]
    total = sum(cs)
    n = total.sum(axis=2)
    p = total / n[..., None]
    print('pop', pop, 'n arms origin0', n[:, 0], 'contrast origin0', np.round(p[1, 0] - p[0, 0], 4),
          'origin1', np.round(p[1, 1] - p[0, 1], 4))
    loo = [L.mask_name(L.target_mask(total - c)) for c in cs]
    from collections import Counter
    print('   LOO configs', Counter(loo))
    # consume redraws exactly as run_population does, to stay in step for the next population
    for (s_from, a_obs, e_to) in data:
        rng.random((L.REDRAWS, s_from.size))
