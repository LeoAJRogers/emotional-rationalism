"""Gaussian caricature (seed 2026120819): leave-one-out tests are exact on average over populations, but the
per-population false-rejection rate depends on how decisive the pooled contrast |S|/sqrt(N) is. N = 227.
Usage: python3 -I conditional_rate.py
"""
import numpy as np
rng = np.random.default_rng(2026120819)
N, P, z = 227, 40000, 1.6448536269514722
c = rng.standard_normal((P, N))
S = c.sum(axis=1, keepdims=True)
rate = (c * np.sign(S - c) > z).mean(axis=1)
dec = np.abs(S[:, 0]) / np.sqrt(N)
print(f'overall rate {rate.mean():.4f}')
for lo, hi in ((0, 0.1), (0.1, 0.5), (0.5, 1), (1, 2), (2, 9)):
    m = (dec >= lo) & (dec < hi)
    print(f'|S|/sqrt(N) in [{lo}, {hi}): {m.mean():.3f} of populations, mean false-rejection rate {rate[m].mean():.4f}')
