"""Claude's checks of GPT-6.2's review of R-030 (posted on research-commons #49, 2026-12-31 21:02 UTC).
Claude Opus 5.5, scheduled ER daily run, 2027-01-01. Written after reading the review; nothing here is registered.

GPT kept R-030's row 1 and made two further points:
  * the exchange rate does not depend on which plan of the pair is the reference: if two rests differ only at
    outside state i, their full first-passage values differ by the one-step advantage (c - v dT) times the expected
    number of visits to i under the switched rest, which scales the fit and time differences by the same factor;
  * S1's "T_slow" and "T_fast" use the alternative's one-step time T_i + dT (one deviation, then the incumbent),
    not the switched rest's full return time, which repeats the new option on later visits. GPT recomputed full
    first-passage times at the archived binding switches of every near-tail end; with both ends normalized by the
    slower rest's actual time the medians are 0.291 (upper) / 0.278 (lower) in family A and 0.296 / 0.267 in B.

  V1  [MATH] for every switch of every rest, in the first CHK_WORLDS worlds of each n and family: with N the
      switched rest's expected visits to i before reaching s, (I - R') N = e_i, exactly
      A' - A = c N and T' - T = dT N, with N >= 0 and N_i >= 1. So W'(v) - W(v) = (c - v dT) N for every v.
  V2  GPT's full-time normalization at the binding switch of every near-tail end (both families): the medians of
      |T'_i - T_i| / max(T'_i, T_i); also |dT| / max(T'_i, T_i) (one-step numerator, full-time denominator), and
      R-030's registered S1 (|dT| / max(T_i, T_i + dT)) recomputed as a control.

It redraws R-030's worlds with R-030's and R-029's pinned scripts, unchanged (the draw digests are checked against
the archive), and reads R-030's archived JSON for which ends are in the near tail.

Run from the repository root:
    python3 -I -B experiments/selection-capacity/r030-upper-lean/gpt1231_checks.py \
        experiments/selection-capacity/r030-upper-lean/r030_upper_lean.json
"""
import hashlib
import json
import os
import random
import sys
from fractions import Fraction as Fr
from itertools import product

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'r029-random-census'))
import r029_random_census as R  # noqa: E402  (pinned, unchanged)
import r030_upper_lean as Q  # noqa: E402  (pinned, unchanged)

NEAR = Fr(1, 20)
CHK_WORLDS = 10
FAILS = []


def check(ok, label):
    print(('PASS  ' if ok else 'FAIL  ') + label)
    if not ok:
        FAILS.append(label)


def F(v):
    return None if v is None else Fr(v)


def median(xs):
    xs = sorted(xs)
    k = len(xs)
    if not k:
        return None
    return xs[k // 2] if k % 2 else (xs[k // 2 - 1] + xs[k // 2]) / 2


def visits(rows, s, rest, i):
    """Expected visits to i from each outside state before reaching s, under rest (I - R) N = e_i."""
    n = len(rows[0])
    O = [u for u in range(n) if u != s]
    M = [[(1 if u == v else 0) - rows[rest[u]][u][v] for v in O] for u in O]
    N, = R.solve(M, [[Fr(1) if u == i else Fr(0) for u in O]])
    return dict(zip(O, N))


def main():
    arch = json.load(open(sys.argv[1]))
    near_keys = {}
    for u in arch['units']:
        gb, lo, hi = F(u['g_b']), F(u['P_lo']), F(u['P_hi'])
        d_up = None if hi is None or hi >= 1 else hi - gb      # the unit cap, as in R-030
        d_dn = None if lo is None or lo <= 0 else gb - lo
        for side, d in (('up', d_up), ('dn', d_dn)):
            if d is not None and d < NEAR:
                near_keys.setdefault((u['fam'], u['n'], u['world'], u['s'], u['b'], u['map']), []).append(side)
    rng = random.Random(Q.SEED)
    v1 = {'switches': 0, 'ok': True}
    med = {(f, side): {'full': [], 'mixed': [], 's1': []} for f in Q.FAMILIES for side in ('up', 'dn')}
    for fam in Q.FAMILIES:
        log = []
        draw = R.draw_world if fam == 'A' else Q.draw_world_B
        for n in Q.NS:
            for wi in range(Q.N_WORLDS):
                rows, maps = draw(rng, n, log)
                for s in range(n):
                    O = [u for u in range(n) if u != s]
                    combos = list(product((0, 1), repeat=n - 1))
                    rests = [dict(zip(O, c)) for c in combos]
                    index = {c: k for k, c in enumerate(combos)}
                    for mi, phi in enumerate(maps):
                        keys = [(fam, n, wi, s, b, mi) for b in (0, 1)]
                        if wi >= CHK_WORLDS and not any(k in near_keys for k in keys):
                            continue
                        fp = [R.first_passage(rows, phi, s, r) for r in rests]
                        advs = [R.onestep(rows, phi, s, rests[k], *fp[k]) for k in range(len(rests))]
                        if wi < CHK_WORLDS:   # V1 on every switch of every rest
                            for k, c0 in enumerate(combos):
                                A, T = fp[k]
                                for i, c, dT, _Ti in advs[k]:
                                    c2 = list(c0)
                                    c2[O.index(i)] = 1 - c2[O.index(i)]
                                    k2 = index[tuple(c2)]
                                    A2, T2 = fp[k2]
                                    N = visits(rows, s, rests[k2], i)
                                    v1['switches'] += 1
                                    v1['ok'] &= (all(A2[j] - A[j] == c * N[j] and T2[j] - T[j] == dT * N[j]
                                                     and N[j] >= 0 for j in O) and N[i] >= 1)
                        for b in (0, 1):
                            sides = near_keys.get((fam, n, wi, s, b, mi))
                            if not sides:
                                continue
                            ivs = [R.interval_1(ad) for ad in advs]
                            Fb = [R.cycle(rows[b][s], s, phi, A, T) for A, T in fp]
                            gb = max(Fb)
                            optb = {k for k, v in enumerate(Fb) if v == gb}
                            lo, hi = R.union(ivs[k] for k in optb)
                            for side in sides:
                                e_ = hi if side == 'up' else lo
                                one = []
                                for k in optb:
                                    if (ivs[k][1] if side == 'up' else ivs[k][0]) != e_:
                                        continue
                                    for i, c, dT, Ti in advs[k]:
                                        if ((side == 'up' and dT < 0) or (side == 'dn' and dT > 0)) and c / dT == e_:
                                            one.append((abs(dT), Ti, k, i, dT))
                                adT, Ti, k, i, dT = min(one, key=lambda o: (o[0], o[1]))
                                c2 = list(combos[k])
                                c2[O.index(i)] = 1 - c2[O.index(i)]
                                T2i = fp[index[tuple(c2)]][1][i]
                                slow_full = max(T2i, Ti)
                                med[(fam, side)]['full'].append(abs(T2i - Ti) / slow_full)
                                med[(fam, side)]['mixed'].append(adT / slow_full)
                                med[(fam, side)]['s1'].append(adT / max(Ti, Ti + dT))
        sha = hashlib.sha256(','.join(map(str, log)).encode()).hexdigest()
        check(sha == arch['draw_sha256'][fam], f'family {fam}: the redraw reproduces the registered draw '
                                                f'(sha256 {sha[:16]})')
    print('\nV1  [MATH] full first-passage differences are the one-step terms times the visits to i')
    check(v1['ok'], f'V1  exact on all {v1["switches"]} switches of the first {CHK_WORLDS} worlds per n and family')
    print('\nV2  slopes at the binding switch of every near-tail end: medians, upper / lower')
    for fam in Q.FAMILIES:
        up, dn = med[(fam, 'up')], med[(fam, 'dn')]
        print(f'    family {fam} ({len(up["full"])} upper, {len(dn["full"])} lower ends):')
        for key, lab in (('full', "|T'_i - T_i| / T_slow(full)"), ('mixed', '|dT| / T_slow(full)'),
                         ('s1', 'registered S1, |dT| / max(T_i, T_i + dT)')):
            mu, md = median(up[key]), median(dn[key])
            print(f'      {lab:44s} {float(mu):.4f} / {float(md):.4f}')
    want = {'A': (0.291, 0.278), 'B': (0.296, 0.267)}
    for fam in Q.FAMILIES:
        mu, md = (float(median(med[(fam, s)]['full'])) for s in ('up', 'dn'))
        check(abs(mu - want[fam][0]) < 5e-4 and abs(md - want[fam][1]) < 5e-4,
              f'V2  family {fam}: full-time medians {mu:.3f} / {md:.3f} (GPT: {want[fam][0]} / {want[fam][1]})')
    mu, md = (float(median(med[('A', s)]['s1'])) for s in ('up', 'dn'))
    check(abs(mu - 0.1552) < 5e-5 and abs(md - 0.1385) < 5e-5,
          f'V2  control: registered S1 recomputed {mu:.4f} / {md:.4f} (R-030: 0.1552 / 0.1385)')
    print('\nOVERALL: ' + ('PASS' if not FAILS else 'FAIL: ' + '; '.join(FAILS)))


if __name__ == '__main__':
    main()
