"""R-030: the upper-end lean on a fresh draw. Is the plan elsewhere more fragile to a small upward revision of a
held state's worth than to a small downward one? Is that a property of the exchange rates near the optimum, and does
it survive an optimum below 1/2?

Registered in research-log/prediction-register.md (R-030, Claude Opus 5.5, scheduled ER daily run, 2026-12-31) at
63bfe4d, before this script was written; the registration SHA was posted on ER #40 at 10:10:40 UTC.

Exact arithmetic (fractions.Fraction), standard library only, no data of any kind. Synthetic worlds only.
It imports R-029's pinned script (experiments/selection-capacity/r029-random-census/r029_random_census.py, pinned in
1ac7d50, reviewed by GPT-6.2 on 2026-12-30) for the shared functions: the world draw (family A), exact solves, first
passage, the cycle fit, one-step advantages, one-step intervals, their union and the joint maximizers.

A unit is (family, world, held state s, option b at s, fit map). For each unit: g_b, Opt_b, the shared-plan interval
[P_lo, P_hi] (unit cap), the ends by level (delta_up, delta_dn), the binding one-step switch at each finite end, and
the exchange rates rho_i = c/dT of every switch of each best rest. Checks C1-C3 and forced checks F1-F4.

Run from the repository root:
    python3 -I -B experiments/selection-capacity/r030-upper-lean/r030_upper_lean.py \
        --json experiments/selection-capacity/r030-upper-lean/r030_upper_lean.json
--smoke draws two worlds per n and family from seed 1 (not the registered seed) and prints only the checks.
"""
import argparse
import hashlib
import json
import os
import random
import sys
from fractions import Fraction as Fr
from itertools import product

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'r029-random-census'))
import r029_random_census as R  # noqa: E402  (pinned, unchanged)

SEED = 20261231
BOOT_SEED, BOOT_B = 1231, 5000
BOOT_LO, BOOT_HI = 124, 4874          # the 125th and 4,875th sorted values (0-based indices)
NS = (4, 5)
N_WORLDS = 100
N_MAPS = 4
NEAR = Fr(1, 20)
TAILS = (Fr(1, 100), Fr(1, 50), Fr(1, 20))
EPS = Fr(1, 10 ** 6)
CHK_WORLDS = 10
FAMILIES = ('A', 'B')


def draw_world_B(rng, n, log):
    """Family B: R-029's rows; each destination fits with chance exactly 1/4."""
    rows = []
    for _opt in (0, 1):
        Rw = []
        for _u in range(n):
            wts = [rng.randint(1, 9) for _ in range(n)]
            log.extend(wts)
            tot = sum(wts)
            Rw.append([Fr(v, tot) for v in wts])
        rows.append(Rw)
    maps = []
    for _ in range(N_MAPS):
        phi = []
        for _u in range(n):
            bits = [int(rng.getrandbits(2) == 0) for _ in range(n)]
            log.extend(bits)
            phi.append(frozenset(k for k, b in enumerate(bits) if b))
        maps.append(tuple(phi))
    return rows, maps


def run(smoke=False):
    rng = random.Random(1 if smoke else SEED)
    nw = 2 if smoke else N_WORLDS
    C = {'C1': True, 'C2': True, 'C3': False}
    F = {'F1 symmetric': True, 'F2 ends are rates': True, 'F3 T_fast >= 1': True, 'F4 Opt_b = JM': True}
    nc = {'C2': 0, 'F1': 0, 'F2': 0, 'F3': 0, 'F4': 0}
    units, logs = [], {}
    for fam in FAMILIES:
        log = []
        draw = R.draw_world if fam == 'A' else draw_world_B
        for n in NS:
            for wi in range(nw):
                rows, maps = draw(rng, n, log)
                for s in range(n):
                    O = [u for u in range(n) if u != s]
                    combos = list(product((0, 1), repeat=n - 1))
                    rests = [dict(zip(O, c)) for c in combos]
                    index = {c: k for k, c in enumerate(combos)}
                    for mi, phi in enumerate(maps):
                        x = int(s in phi[s])
                        fp = []
                        for rest in rests:
                            A, T = R.first_passage(rows, phi, s, rest)
                            C['C1'] &= all(T[j] >= 1 and 0 <= A[j] <= T[j] for j in O)
                            fp.append((A, T))
                        advs = [R.onestep(rows, phi, s, rests[k], *fp[k]) for k in range(len(rests))]
                        ivs = [R.interval_1(ad) for ad in advs]
                        for ad in advs:          # F3 at every switch of every rest
                            for _i, _c, dT, Ti in ad:
                                nc['F3'] += 1
                                F['F3 T_fast >= 1'] &= min(Ti, Ti + dT) >= 1
                        if wi < CHK_WORLDS:      # F1: the same breakpoint from either rest of the pair
                            for k, c0 in enumerate(combos):
                                for pos, (i, c, dT, _Ti) in enumerate(advs[k]):
                                    c2_ = list(c0)
                                    c2_[O.index(i)] = 1 - c2_[O.index(i)]
                                    k2 = index[tuple(c2_)]
                                    (cc, dd), = [(e[1], e[2]) for e in advs[k2] if e[0] == i]
                                    nc['F1'] += 1
                                    if dT == 0:
                                        F['F1 symmetric'] &= dd == 0 and (c > 0) == (cc < 0) and (c == 0) == (cc == 0)
                                    else:
                                        F['F1 symmetric'] &= dd != 0 and (dT > 0) == (dd < 0) and c / dT == cc / dd
                        for b in (0, 1):
                            rb = rows[b][s]
                            Fb = [R.cycle(rb, s, phi, A, T) for A, T in fp]
                            gb = max(Fb)
                            optb = {k for k, v in enumerate(Fb) if v == gb}
                            nc['F4'] += 1
                            F['F4 Opt_b = JM'] &= optb == R.jm(fp, gb)
                            # F2 and the exchange-rate density over the best rests' switches
                            dens = {str(w): [0, 0] for w in TAILS}
                            zero_rate = 0
                            for k in optb:
                                lo_k = hi_k = None
                                for _i, c, dT, _Ti in advs[k]:
                                    if dT == 0:
                                        continue
                                    rho = c / dT
                                    nc['F2'] += 1
                                    if dT < 0:
                                        F['F2 ends are rates'] &= rho >= gb
                                        hi_k = rho if hi_k is None else min(hi_k, rho)
                                    else:
                                        F['F2 ends are rates'] &= rho <= gb
                                        lo_k = rho if lo_k is None else max(lo_k, rho)
                                    off = rho - gb
                                    zero_rate += off == 0
                                    for w in TAILS:
                                        if 0 < off < w:
                                            dens[str(w)][0] += 1
                                        elif -w < off < 0:
                                            dens[str(w)][1] += 1
                                F['F2 ends are rates'] &= ivs[k] != 'empty' and ivs[k] == (lo_k, hi_k)
                            if wi < CHK_WORLDS:  # C2: brute force at the best rests
                                for k in optb:
                                    pts = [gb]
                                    if ivs[k] != 'empty':
                                        for e in ivs[k]:
                                            if e is not None:
                                                pts += [e, e - EPS, e + EPS]
                                    for P in pts:
                                        nc['C2'] += 1
                                        C['C2'] &= (k in R.jm(fp, P)) == R.inside(P, ivs[k])
                            lo, hi = R.union(ivs[k] for k in optb)
                            d_up = None if hi is None or hi >= 1 else hi - gb
                            d_dn = None if lo is None or lo <= 0 else gb - lo
                            ends = {}
                            for side, e_, d_ in (('up', hi, d_up), ('dn', lo, d_dn)):
                                if d_ is None:
                                    ends[side] = None
                                    continue
                                one = []
                                for k in optb:
                                    if (ivs[k][1] if side == 'up' else ivs[k][0]) != e_:
                                        continue
                                    for _i, c, dT, Ti in advs[k]:
                                        if ((side == 'up' and dT < 0) or (side == 'dn' and dT > 0)) and c / dT == e_:
                                            one.append((gb * dT - c, abs(dT), Ti))
                                ends[side] = min(one, key=lambda o: (o[1], o[2]))
                            units.append({'fam': fam, 'n': n, 'world': wi, 's': s, 'b': b, 'map': mi, 'x': x,
                                          'g_b': gb, 'P_lo': lo, 'P_hi': hi, 'd_up': d_up, 'd_dn': d_dn,
                                          'end_up': ends['up'], 'end_dn': ends['dn'], 'n_opt_b': len(optb),
                                          'dens': dens, 'zero_rate': zero_rate})
        logs[fam] = hashlib.sha256(','.join(map(str, log)).encode()).hexdigest()
    C['C3'] = smoke or all(sum(u['fam'] == f and u['n'] == n for u in units) == (3200 if n == 4 else 4000)
                           for f in FAMILIES for n in NS)
    return {'C': C, 'F': F, 'nc': nc, 'units': units, 'draw_sha': logs}


def near(v, lim=NEAR):
    return v is not None and v < lim


def median(xs):
    return R.median(xs)


def fl(v):
    return 'none' if v is None else f'{float(v):.4f}'


def toward_away(u, lim=NEAR):
    # the toward-x end is the upper one when x = 1
    t, a = (u['d_up'], u['d_dn']) if u['x'] == 1 else (u['d_dn'], u['d_up'])
    return near(t, lim), near(a, lim)


def slopes(sel, up):
    """Medians at binding switches e = (gap, |dT|, T_i). Upper end: incumbent slower; lower: incumbent faster."""
    if not sel:
        return {'n': 0}
    Ts = [e[2] if up else e[2] + e[1] for e in sel]
    Tf = [e[2] - e[1] if up else e[2] for e in sel]
    return {'n': len(sel), 'gap': median([e[0] for e in sel]), 'dT': median([e[1] for e in sel]),
            'ghat': median([e[0] / e[2] for e in sel]), 'r_inc': median([e[1] / e[2] for e in sel]),
            'r_slow': median([e[1] / t for e, t in zip(sel, Ts)]),
            'r_fast': median([e[1] / t for e, t in zip(sel, Tf)])}


def show_sl(d):
    if d['n'] == 0:
        return 'n = 0'
    return (f"n = {d['n']}: gap {fl(d['gap'])}, |dT| {fl(d['dT'])}, ghat {fl(d['ghat'])}, |dT|/T_i {fl(d['r_inc'])}, "
            f"|dT|/T_slow {fl(d['r_slow'])}, |dT|/T_fast {fl(d['r_fast'])}")


def family_tallies(U):
    out = {}
    slices = {'all': U}
    for n in NS:
        for x in (0, 1):
            slices[f'n = {n}, x = {x}'] = [u for u in U if u['n'] == n and u['x'] == x]
    out['slices'] = {k: {'units': len(sl), 'up': sum(near(u['d_up']) for u in sl),
                         'dn': sum(near(u['d_dn']) for u in sl),
                         'toward': sum(toward_away(u)[0] for u in sl), 'away': sum(toward_away(u)[1] for u in sl)}
                     for k, sl in slices.items()}
    out['tails'] = {str(lim): [sum(near(u['d_up'], lim) for u in U), sum(near(u['d_dn'], lim) for u in U)]
                    for lim in TAILS}
    per = {}
    for u in U:
        w = per.setdefault((u['n'], u['world']), [0, 0, 0, 0])
        ta = toward_away(u)
        w[0] += near(u['d_up'])
        w[1] += near(u['d_dn'])
        w[2] += ta[0]
        w[3] += ta[1]
    worlds = {n: [per[k] for k in sorted(per) if k[0] == n] for n in NS}
    rng = random.Random(BOOT_SEED)
    ud, ta = [], []
    for _ in range(BOOT_B):
        s = [0, 0, 0, 0]
        for n in NS:
            W = worlds[n]
            for _k in range(len(W)):
                w = W[rng.randrange(len(W))]
                for j in range(4):
                    s[j] += w[j]
        ud.append(s[0] - s[1])
        ta.append(s[2] - s[3])
    ud.sort()
    ta.sort()
    out['boot'] = {'up - dn': [ud[BOOT_LO], ud[BOOT_HI]], 'toward - away': [ta[BOOT_LO], ta[BOOT_HI]]}
    allw = [w for n in NS for w in worlds[n]]
    out['within'] = {'more up': sum(w[0] > w[1] for w in allw), 'more dn': sum(w[0] < w[1] for w in allw),
                     'equal': sum(w[0] == w[1] for w in allw)}
    out['density'] = {str(w): [sum(u['dens'][str(w)][0] for u in U), sum(u['dens'][str(w)][1] for u in U)]
                      for w in TAILS}
    out['zero_rate'] = sum(u['zero_rate'] for u in U)
    out['slopes'] = {}
    for lab, kd, ke, up in (('upper', 'd_up', 'end_up', True), ('lower', 'd_dn', 'end_dn', False)):
        for sub, lim in (('near tail', NEAR), ('all finite', None)):
            sel = [u[ke] for u in U if u[kd] is not None and (lim is None or u[kd] < lim)]
            out['slopes'][f'{lab} | {sub}'] = slopes(sel, up)
    out['median_g_b'] = median([u['g_b'] for u in U])
    out['multi_opt_b'] = sum(u['n_opt_b'] > 1 for u in U)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--json')
    ap.add_argument('--smoke', action='store_true')
    args = ap.parse_args()
    res = run(smoke=args.smoke)
    print('R-030: the upper-end lean on a fresh draw. Exact (Fractions); synthetic worlds only; no data.')
    print(f'python {sys.version.split()[0]}')
    print(f"Code checks: {res['C']} (C2 on {res['nc']['C2']} evaluations)")
    print(f"Forced-outcome checks: {res['F']} (F1 on {res['nc']['F1']} switches, F2 on {res['nc']['F2']}, "
          f"F3 on {res['nc']['F3']}, F4 on {res['nc']['F4']} units)")
    if args.smoke:
        print('SMOKE (seed 1, two worlds per n and family; checks only; C3 not meaningful here)')
        return
    tal = {}
    for fam in FAMILIES:
        U = [u for u in res['units'] if u['fam'] == fam]
        t = tal[fam] = family_tallies(U)
        print(f"\n=== Family {fam}: {len(U)} units; x = 1 in {sum(u['x'] for u in U)}; |Opt_b| > 1 in "
              f"{t['multi_opt_b']}; median g_b {fl(t['median_g_b'])}; draw sha256 {res['draw_sha'][fam][:16]}")
        print('Near tail (delta < 1/20) by level: upper / lower; and toward x / away')
        for k, v in t['slices'].items():
            print(f"  {k} ({v['units']} units): {v['up']} / {v['dn']};  {v['toward']} / {v['away']}")
        for lim, (a, b) in t['tails'].items():
            print(f'  all, below {lim}: upper {a} / lower {b}')
        print(f"World bootstrap (seed {BOOT_SEED}, {BOOT_B} draws), middle 95%: upper - lower "
              f"{t['boot']['up - dn'][0]} to {t['boot']['up - dn'][1]}; toward - away "
              f"{t['boot']['toward - away'][0]} to {t['boot']['toward - away'][1]}")
        w = t['within']
        print(f"Within worlds: {w['more up']} more upper, {w['more dn']} more lower, {w['equal']} equal")
        print('Exchange rates of all best-rest switches within w of g_b: above / below')
        for lim, (a, b) in t['density'].items():
            print(f'  w = {lim}: {a} / {b}')
        print(f"  rates exactly at g_b: {t['zero_rate']}")
        print('Slopes at the binding switch (medians)')
        for k, d in t['slopes'].items():
            print(f'  {k}: {show_sl(d)}')
    A, B = tal['A'], tal['B']
    sl = A['slices']
    U1 = sl['all']['up'] > sl['all']['dn']
    U2 = A['boot']['up - dn'][0] > 0
    U3 = all(v['up'] > v['dn'] for k, v in sl.items() if k != 'all')
    W1 = A['within']['more up'] > A['within']['more dn']
    E1 = A['density'][str(NEAR)][0] > A['density'][str(NEAR)][1]
    su, sd = A['slopes']['upper | near tail'], A['slopes']['lower | near tail']
    S1 = su['r_slow'] > sd['r_slow']
    B1 = B['slices']['all']['up'] > B['slices']['all']['dn']
    design = B['median_g_b'] < Fr(1, 2)
    P = {'U1': U1, 'U2': U2, 'U3': U3, 'W1': W1, 'E1': E1, 'S1': S1, 'B1': B1}
    row = 1 if U1 and U2 else (2 if U1 else 3)
    print('\nPredictions (family A unless stated): ' + ', '.join(f"{k} {'held' if v else 'failed'}"
                                                              for k, v in P.items()))
    print(f"Design check, family B's median g_b below 1/2: {'yes' if design else 'no'}")
    print(f'Decision: row {row}')
    print('OVERALL code checks:', 'PASS' if all(res['C'].values()) else 'FAIL')
    print('Forced outcomes as derived:', 'ALL HOLD' if all(res['F'].values()) else 'NOT ALL')
    if args.json:
        def fs(v):
            return None if v is None else str(v)

        def ue(u):
            return {'fam': u['fam'], 'n': u['n'], 'world': u['world'], 's': u['s'], 'b': u['b'], 'map': u['map'],
                    'x': u['x'], 'g_b': fs(u['g_b']), 'P_lo': fs(u['P_lo']), 'P_hi': fs(u['P_hi']),
                    'end_up': None if u['end_up'] is None else [str(v) for v in u['end_up']],
                    'end_dn': None if u['end_dn'] is None else [str(v) for v in u['end_dn']],
                    'n_opt_b': u['n_opt_b'], 'dens': u['dens'], 'zero_rate': u['zero_rate']}

        def tj(t):
            o = dict(t)
            o['median_g_b'] = fs(t['median_g_b'])
            o['slopes'] = {k: {kk: (fs(vv) if isinstance(vv, Fr) else vv) for kk, vv in d.items()}
                           for k, d in t['slopes'].items()}
            return o
        out = {'entry': 'R-030', 'python': sys.version.split()[0], 'seed': SEED, 'boot_seed': BOOT_SEED,
               'draw_sha256': res['draw_sha'], 'code_checks': res['C'], 'forced': res['F'],
               'check_counts': res['nc'], 'predictions': P, 'design_check_B_median_below_half': design, 'row': row,
               'families': {f: tj(tal[f]) for f in FAMILIES}, 'units': [ue(u) for u in res['units']]}
        with open(args.json, 'w') as fh:
            json.dump(out, fh, indent=0, sort_keys=True)
            fh.write('\n')


if __name__ == '__main__':
    main()
