"""R-028: fit-level breakpoints of the plan elsewhere (is the plan more fragile toward the pure-hold level x?).

Registered in research-log/prediction-register.md (R-028, Claude Opus 5.5, scheduled ER daily run, 2026-12-29)
at 84bf7b5, before this script was written; the registration SHA was posted on ER #40 at 10:07:25 UTC.

Exact arithmetic (fractions.Fraction), standard library only, no data of any kind. Synthetic worlds only.
Imports R-027's pinned script unchanged (and through it R-026's pinned script and R-026's review checks).

For each family and map: W_j^k(P) = A_j^k - P T_j^k; I_k = {P : rest k maximizes every W_j at once}, a closed
interval from the pairwise inequalities; the shared-plan interval [P_lo, P_hi] is the union of I_k over option b's
best rests. delta_x is the distance from g_b to its end on x's side, delta_o to the other end; a distance is
infinite (None) when that end is at or beyond 1 (upper) or at or below 0 (lower). Over R-027's cases and holding
values the script checks E1-E5 and C1-C4 and tallies the registered P4-pair comparisons.

Run from the repository root:
    python3 -I -B experiments/selection-capacity/r028-breakpoints/r028_breakpoints.py \
        --json experiments/selection-capacity/r028-breakpoints/r028_breakpoints.json
--smoke runs the control family only and prints only the checks (used once before pinning).
"""
import argparse
import json
import os
import sys
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(BASE, 'r027-replanning'))
import r027_replanning as q  # noqa: E402  R-027, pinned (imports R-026's script and review checks)

m, n = q.m, q.n
g = m.g
THETAS = q.THETAS
HALF, MHALF = Fr(1, 2), Fr(-1, 2)
EPS = Fr(1, 10 ** 6)
R027_REPLAN = {Fr(-1): 584, Fr(-1, 2): 534, Fr(0): 0, Fr(1, 2): 1468, Fr(1): 2234, Fr(2): 3376}


def interval(fp, s, k):
    """I_k as (lo, hi), None meaning unbounded, or 'empty'."""
    lo = hi = None
    Ak, Tk = fp[k]
    for k2, (A2, T2) in enumerate(fp):
        if k2 == k:
            continue
        for j in g.others(s):
            dA, dT = Ak[j] - A2[j], Tk[j] - T2[j]      # need dA - P dT >= 0
            if dT > 0:
                b = dA / dT                            # P <= b
                hi = b if hi is None else min(hi, b)
            elif dT < 0:
                b = dA / dT                            # P >= b
                lo = b if lo is None else max(lo, b)
            elif dA < 0:
                return 'empty'
    if lo is not None and hi is not None and lo > hi:
        return 'empty'
    return lo, hi


def inside(P, iv):
    if iv == 'empty':
        return False
    lo, hi = iv
    return (lo is None or P >= lo) and (hi is None or P <= hi)


def union(ivs):
    """Union of intervals that share a point: (min lo, max hi), None meaning unbounded."""
    ivs = [iv for iv in ivs if iv != 'empty']
    lo = None if any(iv[0] is None for iv in ivs) else min(iv[0] for iv in ivs)
    hi = None if any(iv[1] is None for iv in ivs) else max(iv[1] for iv in ivs)
    return lo, hi


def outside(P, lo, hi):
    return (lo is not None and P < lo) or (hi is not None and P > hi)


def deltas(x, gb, lo, hi):
    """(delta_x, delta_o): None when that end can't be reached (at or beyond 1, at or below 0, or unbounded)."""
    up = None if hi is None or hi >= 1 else hi - gb
    down = None if lo is None or lo <= 0 else gb - lo
    return (up, down) if x == 1 else (down, up)


def exceeds(d, delta):
    """d > delta, with None meaning an infinite delta."""
    return delta is not None and d > delta


def lt(a, b):
    """a < b with None meaning infinity."""
    if a is None:
        return False
    return b is None or a < b


def median(xs):
    xs = sorted(xs)
    if not xs:
        return None
    k = len(xs)
    return xs[k // 2] if k % 2 else (xs[k // 2 - 1] + xs[k // 2]) / 2


def run(smoke=False):
    kchecks = {'K1': True, 'K1 mass': True, 'K2': True, 'K3': True, 'K4': True}
    C = {'C1': True, 'C2': True, 'C3': False, 'C4': False}
    E = {'E1': True, 'E2': True, 'E3': True, 'E4': True, 'E5': True}
    replan_ct = {th: 0 for th in THETAS}
    p4 = {'pairs': 0, 'lower': 0, 'higher': 0}
    cmp_ = {}                 # (key, value) -> [lt, gt, eq]
    reach = {'both': 0, 'x only': 0, 'o only': 0, 'neither': 0}
    fin_x, fin_o = [], []
    by_near = {}              # nearer side -> [pairs, replan higher, replan lower]
    mirrored = {'lower': 0, 'higher': 0}
    n_c2 = 0
    maps_out = []
    fams = list(g.informative_families())
    if smoke:
        fams = [f for f in fams if f[:3] == q.CONTROL[:3]]
    for name, s, a in fams:
        f = m.analyse_family(name, s, a, kchecks, {})
        P0, P1 = f['P']
        Pa, Pb = (P1, P0) if a else (P0, P1)
        t, u = f['t'], f['u']
        rests = g.rests(s)
        for i, mp in f['maps'].items():
            phi = m.MAPS[i]
            x = mp['x']
            fp = [g.first_passage(P0, P1, s, rest, phi) for rest in rests]
            Fb = [g.cycle(Pb[s], s, phi, A, T)[0] for A, T in fp]
            gb = max(Fb)
            optb = {k for k, w in enumerate(Fb) if w == gb}
            ivs = [interval(fp, s, k) for k in range(len(rests))]
            # C1
            C['C1'] &= optb == set(n.joint_maximizers(fp, s, gb)[0]) == {k for k in range(len(rests))
                                                                        if inside(gb, ivs[k])}
            # C2: brute force of each interval
            for k, iv in enumerate(ivs):
                pts = [gb]
                if iv != 'empty':
                    for e in iv:
                        if e is not None:
                            pts += [e, e - EPS, e + EPS]
                for P in pts:
                    n_c2 += 1
                    C['C2'] &= (k in n.joint_maximizers(fp, s, P)[0]) == inside(P, iv)
            lo, hi = union(ivs[k] for k in optb)
            dx, do = deltas(x, gb, lo, hi)
            mrec = {'world': name, 's': s, 'a': a, 'map': i, 'x': x, 'g_b': str(gb),
                    'P_lo': None if lo is None else str(lo), 'P_hi': None if hi is None else str(hi),
                    'delta_x': None if dx is None else str(dx), 'delta_o': None if do is None else str(do),
                    'pairs': 0, 'replan_higher': 0, 'replan_lower': 0}
            for tau, e in mp['per'].items():
                if e is None:
                    continue
                HA, Hloc = e['HA'], e['Hloc']
                if HA == Hloc:
                    continue
                dirn = 'amplifying' if HA < Hloc else 'counter'
                gA_at, opt_at, flag = {}, {}, {}
                for th in THETAS:
                    H = HA + th * (Hloc - HA)
                    if H < 0:
                        continue
                    h = H / (1 + H)
                    row = m.sticky_row(Pa[s], s, t, u, tau, h=h)
                    FA = [g.cycle(row, s, phi, A, T)[0] for A, T in fp]
                    gA = max(FA)
                    optA = {k for k, w in enumerate(FA) if w == gA}
                    rp = not (optA & optb)
                    gA_at[th], opt_at[th], flag[th] = gA, optA, rp
                    replan_ct[th] += rp
                    E['E1'] &= rp == outside(gA, lo, hi)
                    if th == 0:
                        E['E5'] &= union(ivs[k] for k in optA) == (lo, hi)
                    if (name, s, a, phi, tau) == q.CONTROL and th == 1:
                        C['C4'] = x == 1 and gA == Fr(29, 42) and gb == Fr(9, 17) and hi is not None and gA > hi
                # E2: monotone toward x in H
                order = sorted(gA_at, key=lambda th: HA + th * (Hloc - HA))
                for th1, th2 in zip(order, order[1:]):
                    E['E2'] &= (gA_at[th2] >= gA_at[th1]) if x == 1 else (gA_at[th2] <= gA_at[th1])
                if HALF not in gA_at or MHALF not in gA_at:
                    continue
                Hp, Hm = HA + (Hloc - HA) / 2, HA - (Hloc - HA) / 2
                thi, tlo = (HALF, MHALF) if Hp > Hm else (MHALF, HALF)
                dH, dL = abs(gA_at[thi] - gb), abs(gA_at[tlo] - gb)
                rh, rl = flag[thi], flag[tlo]
                p4['pairs'] += 1
                p4['higher'] += rh
                p4['lower'] += rl
                mrec['pairs'] += 1
                mrec['replan_higher'] += rh
                mrec['replan_lower'] += rl
                # E2 at the pair: sides and the breakpoint distances
                E['E2'] &= rh == exceeds(dH, dx) and rl == exceeds(dL, do)
                # E3
                if x == 0:
                    E['E3'] &= dH <= dL
                elif dH > dL:
                    E['E3'] &= not (opt_at[thi] & opt_at[Fr(0)] & opt_at[tlo])
                # E4
                if rh and not rl and dH <= dL:
                    E['E4'] &= lt(dx, do)
                if rl and not rh and dL <= dH:
                    E['E4'] &= lt(do, dx)
                # registered tallies
                c = 0 if lt(dx, do) else (1 if lt(do, dx) else 2)
                for key, val in (('all', 'all'), ('world', name), ('x', x), ('direction', dirn)):
                    cmp_.setdefault((key, val), [0, 0, 0])[c] += 1
                reach[('both' if do is not None else 'x only') if dx is not None
                      else ('o only' if do is not None else 'neither')] += 1
                if dx is not None:
                    fin_x.append(dx)
                if do is not None:
                    fin_o.append(do)
                near = ('toward x', 'away from x', 'equal')[c]
                bn = by_near.setdefault(near, [0, 0, 0])
                bn[0] += 1
                bn[1] += rh
                bn[2] += rl
                mirrored['higher'] += exceeds(dH, do)
                mirrored['lower'] += exceeds(dL, dx)
            if mrec['pairs']:
                maps_out.append(mrec)
    C['C3'] = (replan_ct == R027_REPLAN and p4 == {'pairs': 30269, 'lower': 404, 'higher': 691})
    return {'kchecks': kchecks, 'C': C, 'E': E, 'replan': replan_ct, 'p4': p4, 'cmp': cmp_, 'reach': reach,
            'fin_x': fin_x, 'fin_o': fin_o, 'by_near': by_near, 'mirrored': mirrored, 'n_c2': n_c2,
            'maps': maps_out}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--json')
    ap.add_argument('--smoke', action='store_true')
    args = ap.parse_args()
    res = run(smoke=args.smoke)
    print('R-028: fit-level breakpoints of the plan elsewhere. Exact (Fractions); synthetic worlds only; no data.')
    print(f'python {sys.version.split()[0]}')
    if args.smoke:
        print('SMOKE (control family only; checks only; C3 expects the full census and is not meaningful here)')
        print(f"kchecks {res['kchecks']}\nC {res['C']}\nE {res['E']}")
        return
    print(f"R-026 code checks inside the analysis on this run: {res['kchecks']}")
    print(f"Code checks: {res['C']} (C2 on {res['n_c2']} interval evaluations)")
    print(f"Forced-outcome checks: {res['E']}")
    print('Re-planning counts by theta (C3 against R-027): '
          + ', '.join(f'{str(th)}: {res["replan"][th]}' for th in THETAS))
    print(f"P4 pairs {res['p4']['pairs']}; re-planning at the lower holding {res['p4']['lower']}, "
          f"at the higher {res['p4']['higher']}")
    print('\nNearer breakpoint, P4 pairs: delta_x < delta_o / delta_x > delta_o / equal')
    keys = sorted(res['cmp'], key=lambda kv: (kv[0], str(kv[1])))
    for k in keys:
        a, b, c = res['cmp'][k]
        print(f'  {k[0]} = {k[1]}: {a} / {b} / {c}')
    print(f"\nReachable breakpoints (P4 pairs): {res['reach']}")
    mx, mo = median(res['fin_x']), median(res['fin_o'])
    print(f"Median finite delta_x {float(mx) if mx is not None else None} (n = {len(res['fin_x'])}); "
          f"median finite delta_o {float(mo) if mo is not None else None} (n = {len(res['fin_o'])})")
    print('Re-planning at theta = +-1/2 by nearer side: pairs / higher re-plans / lower re-plans')
    for near, (k, rh, rl) in sorted(res['by_near'].items()):
        print(f'  {near}: {k} / {rh} / {rl}')
    print(f"Mirrored (delta_x and delta_o exchanged): lower {res['mirrored']['lower']}, "
          f"higher {res['mirrored']['higher']}")
    maps = res['maps']
    mlt = sum(1 for r in maps if lt(None if r['delta_x'] is None else Fr(r['delta_x']),
                                    None if r['delta_o'] is None else Fr(r['delta_o'])))
    mgt = sum(1 for r in maps if lt(None if r['delta_o'] is None else Fr(r['delta_o']),
                                    None if r['delta_x'] is None else Fr(r['delta_x'])))
    print(f'By family and map (unweighted, {len(maps)} with a P4 pair): delta_x < delta_o {mlt}, '
          f'delta_x > delta_o {mgt}, equal {len(maps) - mlt - mgt}')
    al = res['cmp'][('all', 'all')]
    worlds = sorted(k[1] for k in res['cmp'] if k[0] == 'world')
    P = {'P1': al[0] > al[1], 'P2': all(res['cmp'][('world', w)][0] > res['cmp'][('world', w)][1] for w in worlds)}
    row = 1 if P['P1'] and P['P2'] else (2 if P['P1'] else 3)
    print('Predictions: ' + ', '.join(f"{k} {'held' if v else 'failed'}" for k, v in P.items()))
    print(f'Decision: row {row}')
    print('OVERALL code checks:', 'PASS' if all(res['C'].values()) and all(res['kchecks'].values()) else 'FAIL')
    print('Forced outcomes as derived:', 'ALL HOLD' if all(res['E'].values()) else 'NOT ALL')
    if args.json:
        out = {'entry': 'R-028', 'python': sys.version.split()[0], 'kchecks': res['kchecks'], 'code_checks': res['C'],
               'forced': res['E'], 'n_c2': res['n_c2'], 'replan': {str(th): v for th, v in res['replan'].items()},
               'p4': res['p4'],
               'nearer': [{'key': k[0], 'value': k[1], 'x_nearer': v[0], 'o_nearer': v[1], 'equal': v[2]}
                          for k, v in sorted(res['cmp'].items(), key=lambda kv: (kv[0][0], str(kv[0][1])))],
               'reach': res['reach'], 'median_finite_delta_x': None if mx is None else str(mx),
               'median_finite_delta_o': None if mo is None else str(mo),
               'n_finite_delta_x': len(res['fin_x']), 'n_finite_delta_o': len(res['fin_o']),
               'by_nearer_side': {k: {'pairs': v[0], 'replan_higher': v[1], 'replan_lower': v[2]}
                                  for k, v in res['by_near'].items()},
               'mirrored': res['mirrored'], 'predictions': P, 'row': row, 'maps': maps}
        with open(args.json, 'w') as fh:
            json.dump(out, fh, indent=1, sort_keys=True)
            fh.write('\n')


if __name__ == '__main__':
    main()
