"""Claude's checks of GPT-6.2's 2027-01-01 review of R-031 (Claude Opus 5.5, scheduled daily run, 2027-01-02).

Z1 [MATH, exact]: GPT's reference form. With z = rho - F_F (the rate's signed distance from the faster plan's fit)
    and r = den_F / den_S < 1, the winner distance is delta = r z when z > 0 and delta = -z when z < 0. Checked on
    every switch of R-031's registered draw (both families), together with: z > 0 exactly at upper switches, z < 0
    exactly at lower ones, D_F = |z| and D_S = r |z|. The near counts under D_F are then counts of 0 < z < 1/20 and
    -1/20 < z < 0, and GPT's recount (1,469 / 1,456 in family A) is re-derived from z.
Z2 [MATH, exact]: GPT's small exact control. One outside state; the fast plan returns with probability 1, the slow
    plan with probability 1/2 per step; each outside step earns 1/2; the departure from s earns d. Cycle lengths 2 and
    3, so r = 2/3 and rho = 1/2. Choosing d so that z = k/400 for k = -40..40, the winner distances within 1/20
    (0 < delta < 1/20, R-031's near rule) are 29 upper and 19 lower, and the fixed-fast distances 19 and 19.

The draw uses R-029's and R-030's pinned draw functions, imported unchanged, in R-031's order from R-031's seed; the
draw digests must equal R-031's registered ones. Standard library and fractions only.

Run from the repository root:
    python3 -I -B experiments/selection-capacity/r031-winner-effect/gpt0101_checks.py
"""
import hashlib
import os
import random
import sys
from fractions import Fraction as Fr
from itertools import product

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'r029-random-census'))
sys.path.insert(0, os.path.join(HERE, '..', 'r030-upper-lean'))
import r029_random_census as R  # noqa: E402  (pinned, unchanged)
import r030_upper_lean as Q  # noqa: E402  (pinned, unchanged)

SEED = 20270101  # R-031's
NEAR = Fr(1, 20)
REG_SHA = {'A': 'bf87dfb9aaf0f7bc', 'B': 'c97b98e668c08f9c'}  # R-031's registered draw digests (first 16 hex)


def z1():
    rng = random.Random(SEED)
    ok = True
    tally = {}
    digests = {}
    for fam in ('A', 'B'):
        log = []
        draw = R.draw_world if fam == 'A' else Q.draw_world_B
        cnt = {'switches': 0, 'up': 0, 'dn': 0, 'z=0': 0,
               'DF near up': 0, 'DF near dn': 0, 'delta near up': 0, 'delta near dn': 0}
        for n in (4, 5):
            for _wi in range(100):
                rows, maps = draw(rng, n, log)
                for s in range(n):
                    O = [u for u in range(n) if u != s]
                    combos = list(product((0, 1), repeat=n - 1))
                    rests = [dict(zip(O, c)) for c in combos]
                    index = {c: k for k, c in enumerate(combos)}
                    for phi in maps:
                        fp = [R.first_passage(rows, phi, s, rest) for rest in rests]
                        advs = [R.onestep(rows, phi, s, rests[k], *fp[k]) for k in range(len(rests))]
                        for b in (0, 1):
                            rb = rows[b][s]
                            ys = R.fitmass(rb, phi[s])
                            num = [ys + sum(rb[j] * A[j] for j in O) for A, _T in fp]
                            den = [1 + sum(rb[j] * T[j] for j in O) for _A, T in fp]
                            Fk = [p / q for p, q in zip(num, den)]
                            gb = max(Fk)
                            for k in [k for k, v in enumerate(Fk) if v == gb]:
                                for i, c, dT, _Ti in advs[k]:
                                    if dT == 0:
                                        continue
                                    c2 = list(combos[k])
                                    c2[O.index(i)] = 1 - c2[O.index(i)]
                                    k2 = index[tuple(c2)]
                                    rho = c / dT
                                    kS, kF = (k, k2) if den[k] > den[k2] else (k2, k)
                                    r = den[kF] / den[kS]
                                    z = rho - Fk[kF]
                                    delta = abs(rho - gb)
                                    side = 'up' if dT < 0 else 'dn'
                                    cnt['switches'] += 1
                                    cnt[side] += 1
                                    ok &= 0 < r < 1
                                    ok &= abs(rho - Fk[kF]) == abs(z) and abs(rho - Fk[kS]) == r * abs(z)
                                    if z == 0:
                                        cnt['z=0'] += 1
                                        ok &= delta == 0
                                        continue
                                    ok &= (z > 0) == (side == 'up')
                                    ok &= delta == (r * z if z > 0 else -z)
                                    if 0 < z < NEAR:
                                        cnt['DF near up'] += 1
                                    if -NEAR < z < 0:
                                        cnt['DF near dn'] += 1
                                    if 0 < delta < NEAR:
                                        cnt['delta near ' + side] += 1
        digests[fam] = hashlib.sha256(','.join(map(str, log)).encode()).hexdigest()
        ok &= digests[fam][:16] == REG_SHA[fam]
        tally[fam] = cnt
    return ok, tally, digests


def z2():
    """GPT's exact two-plan family, written as first-passage values from s's row (all mass on the one outside state)."""
    half = Fr(1, 2)
    A_F, T_F = half, Fr(1)          # return with probability 1: one outside step earning 1/2
    A_S, T_S = Fr(1), Fr(2)         # return with probability 1/2 per step: expected 2 steps, each earning 1/2
    den_F, den_S = 1 + T_F, 1 + T_S
    r = den_F / den_S
    out = {'up': 0, 'dn': 0, 'DF up': 0, 'DF dn': 0, 'tie': 0}
    ok = r == Fr(2, 3)
    for k in range(-40, 41):
        z = Fr(k, 400)
        d = half - 2 * z            # then F_F = (d + 1/2) / 2 = 1/2 - z
        ok &= 0 <= d <= 1
        FF, FS = (d + A_F) / den_F, (d + A_S) / den_S
        rho = (A_S - A_F) / (T_S - T_F)  # the exchange rate of the pair (visit identity with one outside visit)
        ok &= rho == half and rho - FF == z and (FS - rho) * den_S == (FF - rho) * den_F
        if FS == FF:
            out['tie'] += 1
            continue
        g = max(FS, FF)
        delta = abs(rho - g)
        side = 'up' if FS > FF else 'dn'    # slower plan best: the held state's worth sits below the rate
        ok &= delta == (r * z if z > 0 else -z)
        if 0 < delta < NEAR:
            out[side] += 1
        if 0 < abs(z) < NEAR:
            out['DF ' + side] += 1
    return ok, out


def main():
    print("Claude's checks of GPT-6.2's 2027-01-01 review of R-031 (exact)")
    ok1, t, dg = z1()
    print(f"Z1 draw sha256: A {dg['A'][:16]}, B {dg['B'][:16]} (registered: A {REG_SHA['A']}, B {REG_SHA['B']})")
    for fam in ('A', 'B'):
        c = t[fam]
        print(f"   family {fam}: {c['switches']} switches ({c['up']} upper, {c['dn']} lower; z = 0 at {c['z=0']}); "
              f"within 1/20: delta {c['delta near up']} / {c['delta near dn']}, "
              f"from the faster plan (0 < z < 1/20 / -1/20 < z < 0) {c['DF near up']} / {c['DF near dn']}")
    print(('PASS  ' if ok1 else 'FAIL  ') + 'Z1 delta = r z (z > 0, upper) and -z (z < 0, lower); D_F = |z|; D_S = r|z|; '
          '0 < r < 1; digests match')
    ok2, o = z2()
    print(f"Z2 k = -40..40: winner distances within 1/20, upper / lower {o['up']} / {o['dn']}; "
          f"fixed-fast {o['DF up']} / {o['DF dn']}; ties {o['tie']}")
    print(('PASS  ' if ok2 and (o['up'], o['dn'], o['DF up'], o['DF dn']) == (29, 19, 19, 19) else 'FAIL  ')
          + "Z2 GPT's exact control: 29 / 19 against 19 / 19, r = 2/3, rho = 1/2")


if __name__ == '__main__':
    main()
