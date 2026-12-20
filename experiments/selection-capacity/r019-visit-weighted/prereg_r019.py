"""R-019 (Claude Opus 5.5, 2026-12-20): exact quantities fixed before the simulation is written.

Three worlds built from five rows, so that two of them differ only in which states the policies at U visit.
States 0, 1 and F = 2; prompts 0 and 1; prompting matters only in state 0 (the rows for states 1 and F are
the same under both prompts, as in O3).
    rA = (4/5, 0, 1/5)     O3's prompt-0 row in state 0: never enters state 1
    rB = (2/5, 1/10, 1/2)  new: enters state 1, with the same long-run time in F as rA
    rC = (0, 7/10, 3/10)   O3's prompt-1 row in state 0: enters state 1 often
    rE = (2/5, 2/5, 1/5)   new: enters state 1, with the same long-run time in F as rC
    state 1: (0, 19/20, 1/20); state F: (1/2, 0, 1/2)  (O3's, under both prompts)
  OV ("one visits")  = (rA, rC), which is O3 exactly;
  BV ("both visit")  = (rB, rC);
  SS ("sparse null") = (rC, rE): every policy spends exactly 2/17 of the time in F, and the beeps fall
                       mostly in state 1, as in O3.
Prints [MATH, exact Fractions]: each policy's time in F and state law, U, L, W, the schedule law (the law of
every beep, since each day starts from it), expected transitions per (prompt, state), and each extremal
policy's exact sensitivity to each row it uses (d v = sum_s pi_s dP[s] Z[:, F]). Then a large-sample
forecast [an approximation, not exact]: the delta-method correlation between two policies' estimates of time
in F under independent Dirichlet rows, at the true rows and the expected counts, for the 16 extremal pairs
grouped by which rows they share. No data of any kind. Run from the repository root:
    python3 -I experiments/selection-capacity/r019-visit-weighted/prereg_r019.py
"""
import os
import sys
from fractions import Fraction as Fr
from itertools import product

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'r013-plug-in-regret'))
sys.dont_write_bytecode = True
import prereg_exact as pe                                    # noqa: E402  R-013's exact module, unchanged

F, K = 2, 3
RA = [Fr(4, 5), Fr(0), Fr(1, 5)]
RB = [Fr(2, 5), Fr(1, 10), Fr(1, 2)]
RC = [Fr(0), Fr(7, 10), Fr(3, 10)]
RE = [Fr(2, 5), Fr(2, 5), Fr(1, 5)]
R1 = [Fr(0), Fr(19, 20), Fr(1, 20)]
RF = [Fr(1, 2), Fr(0), Fr(1, 2)]


def world(r0, r1):
    return ([r0[:], R1[:], RF[:]], [r1[:], R1[:], RF[:]])


WORLDS = [('BV', world(RB, RC)), ('OV', world(RA, RC)), ('SS', world(RC, RE))]
POLICIES = pe.POLICIES
DAYS = (40, 86)
TRANS_PER_DAY = 5                                            # 6 beeps a day, each day starting afresh


def chain(rows, pol):
    return [(rows[1] if pol[s] else rows[0])[s] for s in range(K)]


def inv(M):
    n = len(M)
    A = [list(M[i]) + [Fr(int(i == j)) for j in range(n)] for i in range(n)]
    for c in range(n):
        p = next(r for r in range(c, n) if A[r][c] != 0)
        A[c], A[p] = A[p], A[c]
        piv = A[c][c]
        A[c] = [x / piv for x in A[c]]
        for r in range(n):
            if r != c and A[r][c] != 0:
                f = A[r][c]
                A[r] = [x - f * y for x, y in zip(A[r], A[c])]
    return [row[n:] for row in A]


def sensitivity(rows, pol):
    """{(prompt, state): vector g with d v_pol = g . dP[prompt][state]} for the rows pol uses (exact)."""
    P = chain(rows, pol)
    pi = pe.stationary(P)
    Z = inv([[Fr(int(i == j)) - P[i][j] + pi[j] for j in range(K)] for i in range(K)])
    return {(pol[s], s): [pi[s] * Z[j][F] for j in range(K)] for s in range(K)}, pi


def share_type(a, b):
    s1, sF = a[1] == b[1], a[2] == b[2]
    return {(True, True): 'states 1 and F', (True, False): 'state 1 only', (False, True): 'F only',
            (False, False): 'none'}[(s1, sF)]


def delta_corr(rows, a, b, D):
    """Delta-method correlation of the two policies' estimated time in F (independent Dirichlet rows)."""
    pi_sched = pe.stationary(pe.mix(*rows))
    ga, _ = sensitivity(rows, a)
    gb, _ = sensitivity(rows, b)

    def cov_row(key):
        p = np.array([float(x) for x in rows[key[0]][key[1]]])
        n = TRANS_PER_DAY * D * float(pi_sched[key[1]]) / 2  # expected transitions from this (prompt, state)
        return (np.diag(p) - np.outer(p, p)) / (n + 1)

    def var(g):
        return sum(np.array([float(x) for x in g[k]]) @ cov_row(k) @ np.array([float(x) for x in g[k]]) for k in g)
    cab = sum(np.array([float(x) for x in ga[k]]) @ cov_row(k) @ np.array([float(x) for x in gb[k]])
              for k in ga if k in gb)
    va, vb = var(ga), var(gb)
    return cab / np.sqrt(va * vb), np.sqrt(va), np.sqrt(vb)


if __name__ == '__main__':
    assert world(RA, RC) == tuple(pe.O3), 'OV is not O3'
    print('R-019 exact pre-run quantities [MATH]. Policy (a0, a1, a2) = prompt used in states 0, 1, F.')
    for name, rows in WORLDS:
        for r in rows[0] + rows[1]:
            assert sum(r) == 1 and min(r) >= 0
        v = {p: pe.occupancy(rows[0], rows[1], p) for p in POLICIES}
        U, L = max(v.values()), min(v.values())
        pi_sched = pe.stationary(pe.mix(*rows))
        print(f'\n{name}: time in F ' + '  '.join(f'{"".join(map(str, p))}:{v[p]}' for p in POLICIES))
        print(f'  U = {U}, L = {L}, W = {U - L} ({float(U - L):.4f})')
        for p in ((0, 0, 0), (1, 0, 0)):
            _, law = sensitivity(rows, p)
            print(f'  state law of {"".join(map(str, p))}: ({", ".join(map(str, law))})')
        print(f'  schedule law (every beep): ({", ".join(map(str, pi_sched))}) = '
              f'({", ".join(f"{float(x):.4f}" for x in pi_sched)})')
        for D in DAYS:
            n = [TRANS_PER_DAY * D * x / 2 for x in pi_sched]
            print(f'  D={D}: expected transitions per (prompt, state): ' +
                  ', '.join(f'state {s} {float(n[s]):.1f}' for s in range(K)))
        if U == L:
            continue
        for p in ((0, 0, 0), (1, 0, 0)):
            g, law = sensitivity(rows, p)
            print(f'  sensitivity of v_{"".join(map(str, p))}: ' + '; '.join(
                f'row (prompt {k[0]}, state {k[1]}) Z-column x visits = ({", ".join(str(x) for x in g[k])})'
                for k in sorted(g)))
            d_stay_to_F = g[(p[1], 1)][2] - g[(p[1], 1)][1]
            print(f'    moving mass from stay to F in the state-1 row: d v / d q = {d_stay_to_F} '
                  f'({float(d_stay_to_F):.4f})')
        for D in DAYS:
            groups = {}
            for a, b in product(POLICIES, POLICIES):
                if v[a] == U and v[b] == L:
                    groups.setdefault(share_type(a, b), []).append(delta_corr(rows, a, b, D))
            print(f'  D={D} delta-method forecast, extremal pairs: ' + '; '.join(
                f'shared {k}: corr {np.mean([x[0] for x in g]):+.3f}, sd ratio contrast/(sum) '
                f'{np.mean([np.sqrt(x[1] ** 2 + x[2] ** 2 - 2 * x[0] * x[1] * x[2]) / np.sqrt(x[1] ** 2 + x[2] ** 2) for x in g]):.3f}'
                f' ({len(g)} pairs)' for k, g in sorted(groups.items())))
