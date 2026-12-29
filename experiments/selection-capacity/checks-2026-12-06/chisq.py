"""Is 'not testable' a property of the world or of the sum-of-maxima statistic?
Same persons and redraws as R-007's registered cells; adds a state-stratified Pearson chi-square
statistic (direction-free, no target named) to the same randomization test.
Usage: python3 -I chisq.py <path-to-experiments/selection-capacity>"""
import sys

import numpy as np

sys.path.insert(0, sys.argv[1]); sys.dont_write_bytecode = True
import estimation_sim as r7          # noqa: E402

K = 3


def chisq(labels, onehot):
    c = r7._counts(labels, onehot)                      # (L, 2, K, K)
    col = c.sum(axis=1)                                 # (L, K from, K to) -- path-fixed
    n_a = c.sum(axis=3)                                 # (L, 2, K)
    n_s = n_a.sum(axis=1)                               # (L, K)
    with np.errstate(invalid='ignore', divide='ignore'):
        E = n_a[..., None] * col[:, None] / n_s[:, None, :, None]
        x = np.where(E > 0, (c - E) ** 2 / E, 0.0)
    return np.nan_to_num(x).sum(axis=(1, 2, 3))


streams = np.random.SeedSequence(r7.SEED).spawn(9)
for idx, delta, days in [(2, r7.DELTAS[0], 86), (4, r7.DELTAS[1], 40), (5, r7.DELTAS[1], 86)]:
    rng = np.random.default_rng(streams[idx])
    p0, p1 = np.array(r7.B_ROWS, float), np.array(r7.a_rows(delta), float)
    pi = r7.stationary((p0 + p1) / 2)
    rej = np.zeros(2); P = 2000
    for _ in range(P):
        s_from, a_obs, e_to, day = r7.simulate_person(rng, p0, p1, pi, days)
        n = s_from.size
        oh = np.zeros((n, K * K)); oh[np.arange(n), s_from * K + e_to] = 1.0
        w = np.bincount(s_from, minlength=K) / n
        lab = np.vstack([a_obs[None], (rng.random((199, n)) < 0.5).astype(np.int64)]).astype(float)
        for j, t in enumerate((r7.plug_in(lab, oh, w), chisq(lab, oh))):
            rej[j] += (1 + np.sum(t[1:] >= t[0] - 1e-9)) / 200 <= 0.05
    print(f'delta={float(delta):.2f} D={days}: plug-in {rej[0] / P:.4f} {r7.wilson(int(rej[0]), P)} | '
          f'stratified chi-square {rej[1] / P:.4f} {r7.wilson(int(rej[1]), P)}', flush=True)
