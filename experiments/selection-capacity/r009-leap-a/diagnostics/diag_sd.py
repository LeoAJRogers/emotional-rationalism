# Pre-run diagnostic on a NON-registered seed (2): is the SD of the pooled origin-0 contrast for
# state 1 at pi = 0.15 close to the normal approximation's 0.0092? Data generation only; no tests.
import sys, numpy as np
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__))))
sys.dont_write_bytecode = True
import leap_a_sim as L
r7 = L.r7
rng = np.random.default_rng(2)
vals = []
for pop in range(200):
    types = ['D'] * 34 + ['A'] * (L.N - 34)
    total = sum(L.person_counts(*r7.simulate_person(rng, L.P0, L.ROWS[t], L.START[t], L.DAYS)[:3]) for t in types)
    p = total / total.sum(axis=2)[..., None]
    vals.append(p[1, 0, 1] - p[0, 0, 1])
v = np.array(vals)
print(f'200 populations: mean {v.mean():+.4f} (approx -0.0259), SD {v.std(ddof=1):.4f} (approx 0.0092), '
      f'max {v.max():+.4f}, share > -0.003: {np.mean(v > -0.003):.3f}')
