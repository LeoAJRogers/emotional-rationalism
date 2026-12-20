"""Independent re-implementation (from the register text) of the R-007/R-008 worlds and statistics.

Usage: python3 -I indep.py <path-to-experiments/selection-capacity> [persons]
Part A: spec-based loop statistics vs the repo's vectorized functions on random persons/labels.
Part B: independent replication of selected cells (own simulator, own seeds, TV-form plug-in).
Part C: exploratory worlds: WD (no effect on F={2}, G>0) and WM (half A, half C).
"""
import math
import sys
from fractions import Fraction as Fr

import numpy as np

K = 3
B = np.array([[.6, .3, .1], [.2, .6, .2], [.1, .3, .6]])


def rows_A(d):   # mass d to state 2 from 0,1 in proportion
    P = B.copy()
    for s in range(K):
        r = B[s, 0] + B[s, 1]
        P[s] = [B[s, 0] - d * B[s, 0] / r, B[s, 1] - d * B[s, 1] / r, B[s, 2] + d]
    return P


def rows_C(d):   # mass d to state 1 from 0,2 in proportion
    P = B.copy()
    for s in range(K):
        r = B[s, 0] + B[s, 2]
        P[s] = [B[s, 0] - d * B[s, 0] / r, B[s, 1] + d, B[s, 2] - d * B[s, 2] / r]
    return P


def rows_D(d):   # mass min(d, b0) from state 0 to state 1; P(2|s) unchanged
    P = B.copy()
    for s in range(K):
        m = min(d, B[s, 0])
        P[s] = [B[s, 0] - m, B[s, 1] + m, B[s, 2]]
    return P


def stat_law(M):
    x = np.ones(K) / K
    for _ in range(5000):
        x = x @ M
    return x / x.sum()


def g1(P0, P1):
    return np.clip(P1 - P0, 0, None).sum(axis=1)


def simulate(rng, P0, P1, days):
    pi = stat_law((P0 + P1) / 2)
    s_from, a, e_to, day = [], [], [], []
    for d in range(days):
        s = rng.choice(K, p=pi)
        for j in range(5):
            act = int(rng.random() < 0.5)
            P = P1 if act else P0
            nxt = rng.choice(K, p=P[s])
            s_from.append(s); a.append(act); e_to.append(nxt); day.append(d)
            s = nxt
    return np.array(s_from), np.array(a), np.array(e_to), np.array(day)


# ---- spec-based loop statistics (register text)
def counts(s_from, lab, e_to, idx):
    n = np.zeros((2, K)); c = np.zeros((2, K, K))
    for t in idx:
        n[lab[t], s_from[t]] += 1; c[lab[t], s_from[t], e_to[t]] += 1
    return n, c


def spec_pi(s_from, lab, e_to):
    idx = range(len(s_from)); n, c = counts(s_from, lab, e_to, idx)
    w = np.bincount(s_from, minlength=K) / len(s_from); g = 0.0
    for s in range(K):
        if n[0, s] and n[1, s]:
            p0, p1 = c[0, s] / n[0, s], c[1, s] / n[1, s]
            g += w[s] * np.clip(p1 - p0, 0, None).sum()       # TV form
    return g


def spec_tf(s_from, lab, e_to, F=2):
    idx = range(len(s_from)); n, c = counts(s_from, lab, e_to, idx)
    w = np.bincount(s_from, minlength=K) / len(s_from); t = 0.0
    for s in range(K):
        if n[0, s] and n[1, s]:
            t += w[s] * (c[1, s, F] / n[1, s] - c[0, s, F] / n[0, s])
    return t


def spec_cf(s_from, lab, e_to, day):
    fold = day % 2; out = []
    for f in (0, 1):
        ev = [t for t in range(len(s_from)) if fold[t] == f]
        tr = [t for t in range(len(s_from)) if fold[t] != f]
        ntr, ctr = counts(s_from, lab, e_to, tr); nev, cev = counts(s_from, lab, e_to, ev)
        wev = np.bincount(s_from[ev], minlength=K) / len(ev); g = 0.0
        for s in range(K):
            if ntr[0, s] and ntr[1, s]:
                pick = [1 if ctr[1, s, e] / ntr[1, s] > ctr[0, s, e] / ntr[0, s] else 0 for e in range(K)]
            elif ntr[1, s]:
                pick = [1] * K
            elif ntr[0, s]:
                pick = [0] * K
            else:
                pick = [0] * K            # unspecified in the register; any constant pick gives 0
            if all(nev[x, s] > 0 for x in set(pick)):
                g += wev[s] * (sum(cev[pick[e], s, e] / nev[pick[e], s] for e in range(K)) - 1)
        out.append(g)
    return (out[0] + out[1]) / 2


def part_a(r7, r8):
    rng = np.random.default_rng(777); worst = 0.0; m = 0
    for i in range(240):
        days = [2, 3, 4, 10, 40][i % 5]
        P1 = [rows_A(.15), rows_C(.15), B, rows_A(.3)][i % 4]
        s_from, a, e_to, day = simulate(rng, B, P1, days)
        n = s_from.size
        oh = np.zeros((n, K * K)); oh[np.arange(n), s_from * K + e_to] = 1
        w = np.bincount(s_from, minlength=K) / n
        labs = np.vstack([a[None], (rng.random((4, n)) < .5).astype(int)])
        vp = r7.plug_in(labs.astype(float), oh, w); vc = r7.cross_fit(labs.astype(float), oh, day % 2)
        vt = r8.target_contrast(labs.astype(float), oh, w)
        for l in range(labs.shape[0]):
            worst = max(worst, abs(vp[l] - spec_pi(s_from, labs[l], e_to)),
                        abs(vc[l] - spec_cf(s_from, labs[l], e_to, day)),
                        abs(vt[l] - spec_tf(s_from, labs[l], e_to)))
            m += 1
    print(f'A: repo plug-in/cross-fit/T_F vs spec loop on {m} label sets: max |diff| = {worst:.2e}')


# ---- fast vectorized statistics for power runs (TV-form plug-in, own code)
def stats(labels, s_from, e_to):
    n = s_from.size
    oh = np.zeros((n, K, K)); oh[np.arange(n), s_from, e_to] = 1
    c1 = np.einsum('ln,nse->lse', labels, oh); c0 = oh.sum(0)[None] - c1
    n1, n0 = c1.sum(2), c0.sum(2)
    ok = (n1 > 0) & (n0 > 0)
    with np.errstate(invalid='ignore', divide='ignore'):
        p1, p0 = c1 / n1[..., None], c0 / n0[..., None]
    w = np.bincount(s_from, minlength=K) / n
    tv = np.where(ok, np.clip(np.nan_to_num(p1) - np.nan_to_num(p0), 0, None).sum(2), 0) @ w
    tf = np.where(ok, np.nan_to_num(p1[..., 2]) - np.nan_to_num(p0[..., 2]), 0) @ w
    return tv, tf


def cell(rng, P1, days, persons=2000, R=199):
    rej = np.zeros(3); tfs = []; pis = []
    for _ in range(persons):
        s_from, a, e_to, _ = simulate(rng, B, P1, days)
        labels = np.vstack([a[None], (rng.random((R, a.size)) < .5)]).astype(float)
        tv, tf = stats(labels, s_from, e_to)
        tol = 1e-9
        rej[0] += (1 + np.sum(tf[1:] >= tf[0] - tol)) / (R + 1) <= .05
        rej[1] += (1 + np.sum(np.abs(tf[1:]) >= abs(tf[0]) - tol)) / (R + 1) <= .05
        rej[2] += (1 + np.sum(tv[1:] >= tv[0] - tol)) / (R + 1) <= .05
        tfs.append(tf[0]); pis.append(tv[0])
    return rej / persons, float(np.mean(tfs)), float(np.mean(pis))


def wil(p, n=2000, z=1.959964):
    den = 1 + z * z / n; c = (p + z * z / (2 * n)) / den
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return f'[{c - h:.3f}, {c + h:.3f}]'


def main():
    path = sys.argv[1]
    persons = int(sys.argv[2]) if len(sys.argv) > 2 else 2000
    sys.path.insert(0, path); sys.dont_write_bytecode = True
    import estimation_sim as r7
    import target_contrast_sim as r8
    part_a(r7, r8)
    # world facts
    for name, P1 in [('A', rows_A(.15)), ('C', rows_C(.15)), ('D', rows_D(.15))]:
        pi = stat_law((B + P1) / 2)
        print(f'world {name}: G1(s) = {np.round(g1(B, P1), 4)}, F2 contrast = {np.round((P1 - B)[:, 2], 4)}, '
              f'start law {np.round(pi, 4)}, E-contrast at start law = {pi @ (P1 - B)[:, 2]:.4f}, '
              f'G at start law = {pi @ g1(B, P1):.4f}')
    M = (rows_A(.15) + rows_C(.15)) / 2
    pi = stat_law((B + M) / 2)
    print(f'world M (half A, half C): G1(s) = {np.round(g1(B, M), 4)}, F2 contrast = {np.round((M - B)[:, 2], 4)}, '
          f'G = {pi @ g1(B, M):.4f}, Delta_F2 = {pi @ (M - B)[:, 2]:.4f}')
    rng = np.random.default_rng(424242)
    jobs = [('R-007 delta=.15 D=86 (plug-in)', rows_A(.15), 86),
            ('R-008 WA D=40', rows_A(.15), 40),
            ('R-008 WC D=86', rows_C(.15), 86),
            ('W0 D=10', B, 10),
            ('WD (F2 contrast 0, G>0) D=86', rows_D(.15), 86),
            ('WD D=40', rows_D(.15), 40),
            ('WM (half A half C) D=40', M, 40),
            ('WM D=86', M, 86)]
    print(f'B: own simulator, persons={persons}, 199 redraws; rates: T_F one-sided, T_F two-sided, plug-in')
    for name, P1, D in jobs:
        r, mtf, mpi = cell(rng, P1, D, persons)
        print(f'  {name:32s} T1 {r[0]:.4f} {wil(r[0], persons)}  T2 {r[1]:.4f} {wil(r[1], persons)}  '
              f'PI {r[2]:.4f} {wil(r[2], persons)}  mean T_F {mtf:+.4f} mean PI {mpi:.4f}', flush=True)


if __name__ == '__main__':
    main()
