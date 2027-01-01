"""Claude's checks of GPT-6.2's review of R-029 (posted on research-commons #49, 2026-12-30 21:05 UTC).
Claude Opus 5.5, scheduled ER daily run, 2026-12-31. Written after reading the review; nothing here is registered.

Reads R-029's archived JSON (exact Fractions from strings). K3b also imports R-029's pinned script unchanged
(`r029_random_census.py`, pinned in 1ac7d50) to redraw the registered worlds and check the slope identity on
every one-step switch of the first worlds of each n.

  K1  the slices: both x = 0 slices reverse N1's direction (exact, from the archive).
  K2  GPT's exploratory bootstrap: resample whole worlds within each state count, 5,000 draws, and take the middle
      95% of (toward - away) and (upper - lower) near-tail counts. Seeded Monte Carlo, so it should agree with
      GPT's -83..+140 and +147..+338 only up to resampling error.
  K3  GPT's bound [MATH]: at switch state i, dT = 1 + P_alt.T - T_i, so dT < 0 gives |dT| <= T_i - 1.
      K3a: every archived upper end (binding switch) satisfies |dT| < T_i - 1; how the lower ends compare.
      K3b: the identity itself and the bound for every switch with dT < 0, recomputed exactly in the first
           K3_WORLDS worlds of each n from the registered draw.
  K4  near-tail medians by end (upper/lower, unit cap): raw |dT|, r = |dT|/T_i, gap, ghat = gap/T_i.
      GPT: raw 0.849 upper against 0.682 lower; normalized 0.144 against 0.159.
  K5  GPT's crossing distinction: units whose sticky face at H = 0 already lies strictly past the toward end
      (GPT: 158, of them 149 in the near tail), and the nearer-end counts when the toward end must be crossed
      from inside the shared-plan interval (GPT: 4,884 toward, 732 away, 1,584 tied or neither).
  K6  (exploratory) the same slopes normalized by the same option at both ends (the slower option's one-step
      time, or the faster's), since the incumbent is the slower option exactly at an upper end; and the bound in
      that symmetric form, |dT| <= T_slow - 1, at every finite end.
  K7  [MATH] the breakpoint c/dT of a one-step switch at i is the same number from either of the two plans that
      differ only at i, and dT changes sign: it is the exchange rate between them (fit per unit of return time),
      above which the faster plan is better. Checked exactly on every switch and map of the first K3_WORLDS worlds.
  X1  Claude's own exploratory question (not GPT's): does the upper-end lean track where g_b sits in [0, 1]?
      Finite upper ends lie in (g_b, 1) and finite lower ends in (0, g_b), so a "room" effect would put the lean
      at the upper end when g_b > 1/2 and at the lower end when g_b < 1/2. Same draw as the lean; exploratory.

Run from the repository root:
    python3 -I -B experiments/selection-capacity/r029-random-census/gpt1230_checks.py \
        experiments/selection-capacity/r029-random-census/r029_random_census.json
"""
import json
import os
import random
import sys
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
NEAR = Fr(1, 20)
BOOT_SEED, BOOT_B = 20261231, 5000
K3_WORLDS = 10


def F(v):
    return None if v is None else Fr(v)


def lt(a, b):
    return a is not None and (b is None or a < b)


def median(xs):
    xs = sorted(xs)
    k = len(xs)
    if not k:
        return None
    return xs[k // 2] if k % 2 else (xs[k // 2 - 1] + xs[k // 2]) / 2


def fl(v):
    return 'none' if v is None else f'{float(v):.4f}'


def load(path):
    d = json.load(open(path))
    U = []
    for u in d['units']:
        r = dict(u)
        for k in ('g_b', 'P_lo', 'P_hi', 'delta_x', 'delta_o', 'delta_o_act', 'g_A0'):
            r[k] = F(u[k])
        for k in ('end_x', 'end_o'):
            r[k] = None if u[k] is None else tuple(Fr(v) for v in u[k])
        # by fit level: the toward end is the upper one when x = 1
        if r['x'] == 1:
            r['d_up'], r['e_up'], r['d_dn'], r['e_dn'] = r['delta_x'], r['end_x'], r['delta_o'], r['end_o']
        else:
            r['d_up'], r['e_up'], r['d_dn'], r['e_dn'] = r['delta_o'], r['end_o'], r['delta_x'], r['end_x']
        U.append(r)
    return d, U


def near(v):
    return v is not None and v < NEAR


def main():
    d, U = load(sys.argv[1])
    ok = True

    def check(cond, msg):
        nonlocal ok
        ok = ok and bool(cond)
        print(('PASS ' if cond else 'FAIL ') + msg)

    print("Claude's checks of GPT-6.2's 12-30 review of R-029. Reads the archived JSON; exact unless marked.")
    print(f'python {sys.version.split()[0]}; units {len(U)}; archive row {d["row"]}')

    # K1
    print('\nK1  near tail by slice (unit cap): toward x / away')
    rev = []
    for n in (4, 5):
        for x in (0, 1):
            sl = [u for u in U if u['n'] == n and u['x'] == x]
            t, a = sum(near(u['delta_x']) for u in sl), sum(near(u['delta_o']) for u in sl)
            print(f'    n = {n}, x = {x}: {t} / {a}')
            if t < a:
                rev.append((n, x))
    check(rev == [(4, 0), (5, 0)], f'K1  the slices that reverse N1 are exactly both x = 0 slices: {rev}')
    T_all, A_all = sum(near(u['delta_x']) for u in U), sum(near(u['delta_o']) for u in U)
    UP_all, DN_all = sum(near(u['d_up']) for u in U), sum(near(u['d_dn']) for u in U)
    check((T_all, A_all, UP_all, DN_all) == (1444, 1416, 1551, 1309),
          f'K1  pooled toward/away {T_all}/{A_all}, upper/lower {UP_all}/{DN_all} (as archived and recounted)')

    # K2
    print(f'\nK2  world bootstrap within each n (seed {BOOT_SEED}, {BOOT_B} draws; Monte Carlo, not exact)')
    per = {}
    for u in U:
        w = per.setdefault((u['n'], u['world']), [0, 0, 0, 0])
        w[0] += near(u['delta_x'])
        w[1] += near(u['delta_o'])
        w[2] += near(u['d_up'])
        w[3] += near(u['d_dn'])
    worlds = {n: [per[(n, wi)] for wi in range(100)] for n in (4, 5)}
    rng = random.Random(BOOT_SEED)
    ta, ul = [], []
    for _ in range(BOOT_B):
        s = [0, 0, 0, 0]
        for n in (4, 5):
            for _k in range(100):
                w = worlds[n][rng.randrange(100)]
                for j in range(4):
                    s[j] += w[j]
        ta.append(s[0] - s[1])
        ul.append(s[2] - s[3])
    ta.sort()
    ul.sort()
    lo_i, hi_i = int(0.025 * BOOT_B), int(0.975 * BOOT_B) - 1
    print(f'    toward - away: point {T_all - A_all}; middle 95% {ta[lo_i]} to {ta[hi_i]} (GPT: -83 to +140); '
          f'share > 0 {sum(v > 0 for v in ta) / BOOT_B:.3f}')
    print(f'    upper - lower: point {UP_all - DN_all}; middle 95% {ul[lo_i]} to {ul[hi_i]} (GPT: +147 to +338); '
          f'share > 0 {sum(v > 0 for v in ul) / BOOT_B:.3f}')
    check(abs(ta[lo_i] + 83) <= 12 and abs(ta[hi_i] - 140) <= 12 and abs(ul[lo_i] - 147) <= 12
          and abs(ul[hi_i] - 338) <= 12, 'K2  both intervals agree with GPT within 12 units (resampling error)')
    # within-world comparison of ends (GPT's suggestion), exploratory
    diffs = [w[2] - w[3] for n in (4, 5) for w in worlds[n]]
    print(f'    within worlds, upper minus lower near-tail ends: {sum(v > 0 for v in diffs)} worlds more upper, '
          f'{sum(v < 0 for v in diffs)} more lower, {sum(v == 0 for v in diffs)} equal (of 200)')

    # K3a
    print('\nK3a GPT\'s bound at the archived binding switches: |dT| <= T_i - 1 at every upper end')
    ups = [u['e_up'] for u in U if u['d_up'] is not None]
    dns = [u['e_dn'] for u in U if u['d_dn'] is not None]
    check(all(e[1] < e[2] - 1 for e in ups), f'K3a all {len(ups)} finite upper ends have |dT| < T_i - 1')
    over = [e for e in dns if e[1] > e[2] - 1]
    print(f'    finite lower ends: {len(dns)}; with |dT| > T_i - 1: {len(over)}; max r = |dT|/T_i: '
          f'upper {fl(max(e[1] / e[2] for e in ups))}, lower {fl(max(e[1] / e[2] for e in dns))}')

    # K3b
    sys.path.insert(0, HERE)
    import r029_random_census as R  # the pinned script, unchanged
    from itertools import product
    rng = random.Random(R.SEED)
    log = []
    nsw = nneg = npair = 0
    ident = bound = sym = True
    for n in R.NS:
        for wi in range(R.N_WORLDS):
            rows, maps = R.draw_world(rng, n, log)
            if wi >= K3_WORLDS:
                continue
            for s in range(n):
                O = [u for u in range(n) if u != s]
                for c in product((0, 1), repeat=n - 1):
                    rest = dict(zip(O, c))
                    # T (and so dT) does not depend on the fit map; the first map is used for A
                    A, T = R.first_passage(rows, maps[0], s, rest)
                    for i, _c, dT, Ti in R.onestep(rows, maps[0], s, rest, A, T):
                        alt = rows[1 - rest[i]][i]
                        nsw += 1
                        ident &= dT == 1 + sum(alt[j] * T[j] for j in O) - Ti
                        if dT < 0:
                            nneg += 1
                            bound &= -dT < Ti - 1
                    # K7: the breakpoint of a switch is the same number seen from either plan, with the sign of dT
                    # reversed: the exchange rate between the two plans that differ only at i. Every fit map.
                    for phi in maps:
                        A, T = R.first_passage(rows, phi, s, rest)
                        for i, c, dT, _Ti in R.onestep(rows, phi, s, rest, A, T):
                            rest2 = dict(rest)
                            rest2[i] = 1 - rest[i]
                            A2, T2 = R.first_passage(rows, phi, s, rest2)
                            (c2, dT2), = [(cc, dd) for ii, cc, dd, _t in R.onestep(rows, phi, s, rest2, A2, T2)
                                          if ii == i]
                            npair += 1
                            if dT == 0:
                                sym &= dT2 == 0 and (c > 0) == (c2 < 0) and (c == 0) == (c2 == 0)
                            else:
                                sym &= dT2 != 0 and (dT > 0) == (dT2 < 0) and c / dT == c2 / dT2
    import hashlib
    sha = hashlib.sha256(','.join(map(str, log)).encode()).hexdigest()
    check(sha == d['draw_sha256'], f'K3b the redraw reproduces the registered draw (sha256 {sha[:16]})')
    check(ident, f'K3b dT = 1 + P_alt.T - T_i exactly, on all {nsw} switches of the first {K3_WORLDS} worlds per n')
    check(bound, f'K3b |dT| < T_i - 1 on all {nneg} of them with dT < 0')
    check(sym, f'K7  each switch\'s breakpoint c/dT is the same from either plan, with dT\'s sign reversed '
               f'({npair} switches x maps, first {K3_WORLDS} worlds per n)')

    # K4
    print('\nK4  near-tail medians by end (unit cap): raw |dT|, r = |dT|/T_i, gap, ghat = gap/T_i')
    med = {}
    for lab, key_d, key_e in (('upper', 'd_up', 'e_up'), ('lower', 'd_dn', 'e_dn')):
        sel = [u[key_e] for u in U if near(u[key_d])]
        med[lab] = (median([e[1] for e in sel]), median([e[1] / e[2] for e in sel]),
                    median([e[0] for e in sel]), median([e[0] / e[2] for e in sel]), median([e[2] for e in sel]))
        m = med[lab]
        print(f'    {lab} ({len(sel)}): |dT| {fl(m[0])}, r {fl(m[1])}, gap {fl(m[2])}, ghat {fl(m[3])}, T_i {fl(m[4])}')
    check(round(float(med['upper'][0]), 3) == 0.849 and round(float(med['lower'][0]), 3) == 0.682,
          'K4  raw |dT| medians 0.849 upper against 0.682 lower (GPT)')
    check(round(float(med['upper'][1]), 3) == 0.144 and round(float(med['lower'][1]), 3) == 0.159,
          'K4  normalized r medians 0.144 upper against 0.159 lower (GPT)')

    # K6 (exploratory): the incumbent is the slower option at an upper end and the faster at a lower end, so
    # r = |dT|/T_i normalizes the two ends by different options. The alternative's one-step time is T_i + dT.
    print('\nK6  (exploratory) near-tail slope medians normalized by the same option at both ends')
    for lab, key_d, key_e, up in (('upper', 'd_up', 'e_up', True), ('lower', 'd_dn', 'e_dn', False)):
        sel = [u[key_e] for u in U if near(u[key_d])]
        Ts = [e[2] if up else e[2] + e[1] for e in sel]
        Tf = [e[2] - e[1] if up else e[2] for e in sel]
        print(f'    {lab} ({len(sel)}): |dT|/T_i {fl(median([e[1] / e[2] for e in sel]))}; '
              f'|dT|/T_slow {fl(median([e[1] / t for e, t in zip(sel, Ts)]))}; '
              f'|dT|/T_fast {fl(median([e[1] / t for e, t in zip(sel, Tf)]))}; '
              f'T_slow {fl(median(Ts))}, T_fast {fl(median(Tf))}; min T_fast {fl(min(Tf))}')
    allf = [(u['e_up'], True) for u in U if u['d_up'] is not None] + [(u['e_dn'], False) for u in U
                                                                     if u['d_dn'] is not None]
    check(all((e[2] - e[1] if up else e[2]) >= 1 for e, up in allf),
          f'K6  the bound in symmetric form: |dT| <= T_slow - 1 (T_fast >= 1) at all {len(allf)} finite ends')

    # K5
    print('\nK5  the sticky face at H = 0 already strictly past the toward end')
    past = []
    for u in U:
        if u['delta_x'] is None:
            continue
        if (u['x'] == 1 and u['g_A0'] > u['P_hi']) or (u['x'] == 0 and u['g_A0'] < u['P_lo']):
            past.append(u)
    nt = sum(near(u['delta_x']) for u in past)
    print(f'    units: {len(past)}; in the near tail (delta_x < 1/20): {nt}; x = 1 in {sum(u["x"] for u in past)}; '
          f'with delta_o^act finite: {sum(u["delta_o_act"] is not None for u in past)}')
    check((len(past), nt) == (158, 149), 'K5  158 units, 149 of them in the near tail (GPT)')
    ids = {id(u) for u in past}
    t = {'x': 0, 'o': 0, 'eq': 0}
    for u in U:
        dx = None if id(u) in ids else u['delta_x']
        do = u['delta_o_act']
        t['x' if lt(dx, do) else ('o' if lt(do, dx) else 'eq')] += 1
    print(f"    nearer end with the crossing requirement: toward {t['x']} / away {t['o']} / tied or neither {t['eq']}")
    check((t['x'], t['o'], t['eq']) == (4884, 732, 1584), 'K5  4,884 / 732 / 1,584 (GPT)')
    # where those units sit: g_A(0) against g_b
    print(f'    in them g_A(0) lies beyond g_b on x\'s side: '
          f'{sum((u["g_A0"] > u["g_b"]) if u["x"] == 1 else (u["g_A0"] < u["g_b"]) for u in past)} of {len(past)}; '
          f'median |g_A(0) - g_b| {fl(median([abs(u["g_A0"] - u["g_b"]) for u in past]))}')

    # X1
    print('\nX1  (Claude, exploratory) the upper-end lean against g_b\'s level: near-tail ends upper / lower')
    print(f'    median g_b {fl(median([u["g_b"] for u in U]))}; g_b > 1/2 in {sum(u["g_b"] > Fr(1, 2) for u in U)}, '
          f'= 1/2 in {sum(u["g_b"] == Fr(1, 2) for u in U)}, < 1/2 in {sum(u["g_b"] < Fr(1, 2) for u in U)}')
    for lab, f in (('g_b < 1/2', lambda g: g < Fr(1, 2)), ('g_b > 1/2', lambda g: g > Fr(1, 2))):
        sl = [u for u in U if f(u['g_b'])]
        up, dn = sum(near(u['d_up']) for u in sl), sum(near(u['d_dn']) for u in sl)
        fu, fd = sum(u['d_up'] is not None for u in sl), sum(u['d_dn'] is not None for u in sl)
        print(f'    {lab} ({len(sl)} units): near tail {up} / {dn}; finite ends {fu} / {fd}; '
              f'near share of finite {up / fu if fu else 0:.4f} / {dn / fd if fd else 0:.4f}')
    edges = [Fr(0), Fr(2, 5), Fr(1, 2), Fr(3, 5), Fr(7, 10), Fr(1)]
    for a, b in zip(edges, edges[1:]):
        sl = [u for u in U if a <= u['g_b'] < b or (b == 1 and u['g_b'] == 1)]
        up, dn = sum(near(u['d_up']) for u in sl), sum(near(u['d_dn']) for u in sl)
        print(f'    g_b in [{a}, {b}) ({len(sl)} units): near tail {up} / {dn}')
    print(f'    room-relative ends, delta / room < 1/20 with room 1 - g_b (upper) or g_b (lower): '
          f'{sum(u["d_up"] is not None and u["d_up"] / (1 - u["g_b"]) < NEAR for u in U)} / '
          f'{sum(u["d_dn"] is not None and u["d_dn"] / u["g_b"] < NEAR for u in U)}')

    print('\nOVERALL:', 'PASS' if ok else 'FAIL')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
