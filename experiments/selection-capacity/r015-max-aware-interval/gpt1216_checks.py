"""Claude's checks of GPT-6.2's 2026-12-16 cross-family review of R-015 (Commons #49, 21:03 UTC).

Synthetic worlds only; no human data. NumPy plus the standard library; deterministic. Run from the
repository root:

    python3 -I experiments/selection-capacity/r015-max-aware-interval/gpt1216_checks.py

G1 [MATH, constructed draws]: GPT's counterexample. Eight policies whose 1,000 draws are cyclic shifts of
   one rank array (shift 125 per policy), so their upper tails are disjoint. R-015's own block_intervals
   gives k = 4 and checks C3 and C4 pass, yet only 80% of the draws of U = max over policies lie inside M2.
G1b [MATH, constructed draws, Claude's extension]: the floor. At least 975 draws have every policy at or
   above its band bound, so at most 25 draws of U fall below M2; at most 25 draws per policy exceed that
   policy's 0.975 quantile, so at most 8 x 25 = 200 fall above. Hence at least 775 of 1,000 draws of U lie
   inside M2. A construction with a shared lower tail (k = 26) and disjoint upper tails attains 775, with
   C3 and C4 passing.
G2 [MATH, constructed draws]: GPT's second toy point. Moving six of G1's policies down by a constant
   changes no rank, so k stays 4, while the number of policies that are ever the max drops from 8 to 2.
G3 [SIM, replay of R-015's own draws]: split D = 20, R-007's reversing(1/10) D = 20 and near-tie D = 86.
   The intervals recomputed here must equal R-015's JSON to the last person. Then:
   (a) GPT's diagnostic: among draws outside the lower band (min rank below k), the share in which every
       policy below its band bound is "marginal" (the max in under 1% of that person's draws);
   (b) a new diagnostic, not GPT's: the share of each person's draws of U that lie inside M2 (G1 shows it
       can be 0.80 while C3 and C4 pass).
   No screened or restricted band is computed here, so R-016's predictions are written without one.
G4 [MATH, exact fractions]: the near-tie row moves 1/20 of absolute transition probability from staying in
   state 1 to F, and 110 is 1/30 above 100.
G5 [data]: the ranges GPT quotes, read from r015_sim.json.
"""
import contextlib
import io
import json
import os
import sys
from fractions import Fraction as Fr

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
with contextlib.redirect_stdout(io.StringIO()):
    import r015_sim as r15                                  # noqa: E402  R-015, unchanged
s14, s13, pe = r15.s14, r15.s13, r15.pe

B, NPOL = r15.B, r15.NPOL
results = []


def check(label, ok, detail):
    results.append((label, bool(ok)))
    print(f"  [{'ok' if ok else 'FAIL'}] {label}: {detail}")


def ranks_of(occ):
    order = np.argsort(occ, axis=1)
    rank = np.empty_like(order)
    np.put_along_axis(rank, order, np.arange(1, B + 1)[None, :, None], axis=1)
    return rank


def u_inside(occ, lo, hi):
    """Share of each person's draws of U = max over policies that lie in [lo, hi]."""
    U = occ.max(axis=-1)
    return np.mean((U >= lo[:, None]) & (U <= hi[:, None]), axis=1)


def toy(rank):
    """rank (B, 8), 1-based -> values occ (1, B, 8) equal to the rank, R-015's intervals, k, C3, C4."""
    occ = rank.astype(float)[None]
    out, k, k2, c3, c4 = r15.block_intervals(occ, np.zeros(1, dtype=int))
    return occ, out, int(k[0]), int(k2[0]), c3, c4


def g1():
    print('G1 [MATH] GPT\'s cyclic counterexample')
    b = np.arange(B)
    rank = np.stack([(b + 125 * j) % B + 1 for j in range(NPOL)], axis=1)
    occ, out, k, k2, c3, c4 = toy(rank)
    share = float(u_inside(occ, *out['M2'])[0])
    check('G1 C3 and C4 pass', c3 and c4, f'C3 {c3}, C4 {c4}')
    check('G1 k = 4', k == 4, f'k = {k}, k\' = {k2}')
    check('G1 draws of U inside M2 = 0.80', share == 0.80, f'{share:.3f}')
    m0 = float(u_inside(occ, *out['M0'])[0])
    print(f'      for contrast, M0 (quantiles of the max itself) holds {m0:.3f} of the draws of U')
    return rank


def g1b():
    print('G1b [MATH] the floor: at least 775 of 1,000 draws of U lie inside M2')
    rank = np.zeros((B, NPOL), dtype=int)
    for j in range(NPOL):
        col = np.empty(B, dtype=int)
        col[:25] = np.arange(1, 26)                         # shared lower tail: draws 0-24, all policies
        top = np.arange(25 + 25 * j, 50 + 25 * j)           # policy j's own 25 top draws, disjoint
        col[top] = np.arange(976, 1001)
        rest = np.setdiff1d(np.arange(25, B), top)
        col[rest] = np.arange(26, 976)
        rank[:, j] = col
    assert all(sorted(rank[:, j]) == list(range(1, B + 1)) for j in range(NPOL))
    occ, out, k, k2, c3, c4 = toy(rank)
    share = float(u_inside(occ, *out['M2'])[0])
    check('G1b C3 and C4 pass', c3 and c4, f'C3 {c3}, C4 {c4}, k = {k}, k\' = {k2}')
    check('G1b draws of U inside M2 = 0.775, the floor', share == 0.775, f'{share:.3f}')


def g2(rank):
    print('G2 [MATH] k measures overlap of low ranks, not which policies can be the max')
    occ = rank.astype(float)[None].copy()
    occ[..., 2:] -= 10 * B                                  # six policies far below; no rank changes
    out, k, _, c3, c4 = r15.block_intervals(occ, np.zeros(1, dtype=int))
    ever = np.unique(occ[0].argmax(axis=-1)).size
    check('G2 k unchanged at 4', int(k[0]) == 4, f'k = {int(k[0])}, C3 {c3}, C4 {c4}')
    check('G2 policies ever the max: 8 -> 2', ever == 2, f'{ever}')
    share = float(u_inside(occ, *out['M2'])[0])
    print(f'      with only two policies able to be the max, M2 holds {share:.3f} of the draws of U')


def g3(doc):
    print('G3 [SIM] replays of R-015\'s own draws')
    seq_main = np.random.SeedSequence([r15.SEED, 1]).spawn(len(r15.CELLS))
    gpt = {0: 0.640, 9: 0.162, 14: 0.338}
    for i in (0, 9, 14):
        (name, dlab, rows), D = r15.CELLS[i]
        N = r15.simulate(i)
        S = s14.support_of(rows)
        _, chosen, _, _ = s13.plug_in(N)
        rng = np.random.default_rng(seq_main[i])
        persons = N.shape[0]
        lo = {e: np.empty(persons) for e in r15.METHODS_U + r15.METHODS_SEL}
        hi = {e: np.empty(persons) for e in r15.METHODS_U + r15.METHODS_SEL}
        excl = excl_marg = 0
        per_person = []
        inside = np.empty(persons)
        for b0 in range(0, persons, r15.BLOCK):
            sl = slice(b0, min(b0 + r15.BLOCK, persons))
            R = s14.draws(rng, N[sl] + 0.5 * np.ones_like(S), B)
            occ = s14.policy_occ(R)
            res, k, _, c3, c4 = r15.block_intervals(occ, chosen[sl])
            assert c3 and c4
            for e, (a, b) in res.items():
                lo[e][sl], hi[e][sl] = a, b
            rank = ranks_of(occ)
            amax = occ.argmax(axis=-1)                                           # (n, B)
            share_max = np.stack([np.mean(amax == j, axis=1) for j in range(NPOL)], axis=1)
            marginal = share_max < 0.01                                          # (n, 8)
            below = rank < k[:, None, None]                                      # (n, B, 8)
            out_band = below.any(axis=-1)
            solely = out_band & ~np.any(below & ~marginal[:, None, :], axis=-1)
            excl += int(out_band.sum())
            excl_marg += int(solely.sum())
            per_person.extend((solely.sum(axis=1) / out_band.sum(axis=1)).tolist())
            inside[sl] = u_inside(occ, *res['M2'])
        tv = r15.true_values(rows)
        U, width = tv.max(), tv.max() - tv.min()
        cell = doc['cells'][i]['registered']
        same = True
        for e in r15.METHODS_U + r15.METHODS_SEL:
            truth = np.full(persons, U) if e.startswith('M') else tv[chosen]
            sc = s14.interval_scores(lo[e], hi[e], truth, width)
            same &= all(sc[f] == cell[e][f] for f in ('coverage', 'miss_above', 'miss_below'))
            same &= abs(sc['mean_length'] - cell[e]['mean_length']) <= 1e-12
        check(f'G3 {name} {dlab} D={D}: five intervals equal the JSON', same,
              f"M2 coverage {cell['M2']['coverage']:.4f}")
        pooled, mean_pp = excl_marg / excl, float(np.mean(per_person))
        close = min(abs(pooled - gpt[i]), abs(mean_pp - gpt[i])) < 0.0006
        check(f'G3a {name} {dlab} D={D}: GPT\'s marginal-policy share {gpt[i]:.3f}', close,
              f'pooled over draws {pooled:.4f}; mean over persons {mean_pp:.4f}')
        print(f'      G3b draws of U inside M2, per person: mean {inside.mean():.4f}, min {inside.min():.3f}, '
              f'share of persons below 0.95: {np.mean(inside < 0.95):.4f}')


def g4():
    print('G4 [MATH] the near-tie world, exact fractions')
    b, a = r15.near_tie_rows()
    b0, a0 = r15.r11.reversing_rows(r15.r7.B_ROWS, Fr(1, 10))
    moved = a0[1][1] - a[1][1]
    check('G4 1/20 absolute moved from stay to F', moved == Fr(1, 20) and a[1][2] - a0[1][2] == Fr(1, 20),
          f'stay {a0[1][1]} -> {a[1][1]}, to F {a0[1][2]} -> {a[1][2]}')
    v = {pol: pe.occupancy(b, a, pol) for pol in r15.POLICIES}
    gap = v[(1, 1, 0)] - v[(1, 0, 0)]
    check('G4 110 is 1/30 above 100, the unique top', gap == Fr(1, 30) and max(v.values()) == v[(1, 1, 0)]
          and sum(x == max(v.values()) for x in v.values()) == 1, f'110 = {v[(1, 1, 0)]}, 100 = {v[(1, 0, 0)]}')


def g5(doc):
    print('G5 [data] the ranges GPT quotes, from r015_sim.json')
    dec = [c for c in doc['cells'] if c['world'] != 'O3']
    m2 = [c['registered']['M2']['coverage'] for c in dec]
    ratio = [c['registered']['M2_over_M0_length'] for c in dec]
    s2 = [c['registered']['S2']['coverage'] for c in dec]
    o3 = next(c for c in doc['cells'] if c['world'] == 'O3' and c['days'] == 20)['oracle']['S2']['coverage']
    check('G5 M2 coverage 0.9762-0.9956', (min(m2), max(m2)) == (0.9762, 0.9956), f'{min(m2)}-{max(m2)}')
    check('G5 M2/M0 length 1.186-1.240', (round(min(ratio), 3), round(max(ratio), 3)) == (1.186, 1.240),
          f'{min(ratio):.4f}-{max(ratio):.4f}')
    check('G5 S2 coverage 0.982-1.000', (round(min(s2), 3), round(max(s2), 3)) == (0.982, 1.000),
          f'{min(s2)}-{max(s2)}')
    check('G5 O3 oracle S2 at D = 20 is 0.9661', o3 == 0.9661, f'{o3}')


def main():
    print('Checks of GPT-6.2\'s review of R-015. Synthetic worlds only; no human data.')
    print(f'python {sys.version.split()[0]}, numpy {np.__version__}')
    with open(os.path.join(HERE, 'r015_sim.json')) as fh:
        doc = json.load(fh)
    rank = g1()
    g1b()
    g2(rank)
    g4()
    g5(doc)
    g3(doc)
    n_ok = sum(ok for _, ok in results)
    print(f'\n{n_ok} of {len(results)} checks agree')


if __name__ == '__main__':
    main()
