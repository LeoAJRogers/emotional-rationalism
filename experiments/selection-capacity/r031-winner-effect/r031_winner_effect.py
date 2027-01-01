"""R-031: is the upper crowding of exchange rates a winner effect? Each rate rho of a one-step switch from a best
rest k* to the rest k' that differs only at state i is measured three ways: from the optimum (delta = |rho - g_b|,
R-030's), from the faster plan of the pair's fit (D_F) and from the slower plan's fit (D_S). G1-G3 (derived before
the run from GPT-6.2's visit identity) say delta = D_S at every upper switch and delta = D_F at every lower one.

Registered in research-log/prediction-register.md (R-031, Claude Opus 5.5, scheduled ER daily run, 2027-01-01) at
a70985c, before this script was written; the registration SHA was posted on ER #40 at 10:08:53 UTC.

Exact arithmetic (fractions.Fraction), standard library only, no data of any kind. Synthetic worlds only.
It imports R-029's pinned script (experiments/selection-capacity/r029-random-census/r029_random_census.py, 1ac7d50)
and R-030's (experiments/selection-capacity/r030-upper-lean/r030_upper_lean.py, 8d7f1bc), both unchanged, for the
draw functions, exact solves, first passage, the cycle fit, one-step advantages and intervals. C2 runs R-030's own
run() on this draw with only its seed changed.

Run from the repository root:
    python3 -I -B experiments/selection-capacity/r031-winner-effect/r031_winner_effect.py \
        --json experiments/selection-capacity/r031-winner-effect/r031_winner_effect.json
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
sys.path.insert(0, os.path.join(HERE, '..', 'r030-upper-lean'))
import r029_random_census as R  # noqa: E402  (pinned, unchanged)
import r030_upper_lean as Q  # noqa: E402  (pinned, unchanged)

SEED = 20270101
BOOT_SEED, BOOT_B = 101, 5000
BOOT_LO, BOOT_HI = 124, 4874          # the 125th and 4,875th sorted values (0-based indices)
NS = (4, 5)
N_WORLDS = 100
NEAR = Fr(1, 20)
TAILS = (Fr(1, 100), Fr(1, 50), Fr(1, 20))
CHK_WORLDS = 10
FAMILIES = ('A', 'B')
MEASURES = ('delta', 'D_F', 'D_S')


def visits(rows, s, rest, i):
    n = len(rows[0])
    O = [u for u in range(n) if u != s]
    M = [[(1 if u == v else 0) - rows[rest[u]][u][v] for v in O] for u in O]
    N, = R.solve(M, [[Fr(1) if u == i else Fr(0) for u in O]])
    return dict(zip(O, N))


def run(smoke=False):
    rng = random.Random(1 if smoke else SEED)
    nw = 2 if smoke else N_WORLDS
    C = {'C1': True, 'C2': None, 'C3': False}
    G = {'G1 cycle visit identity': True, 'G1 M = sum r N': True, 'G2 mediant': True, 'G2 between': True,
         'G3 delta from the winner': True, 'G4 count inequalities': True, 'cycle = R.cycle': True}
    nc = {'switches': 0, 'G1 solves': 0}
    units, logs, worlds = [], {}, {}
    for fam in FAMILIES:
        log = []
        draw = R.draw_world if fam == 'A' else Q.draw_world_B
        for n in NS:
            for wi in range(nw):
                rows, maps = draw(rng, n, log)
                wc = {m: {str(w): [0, 0] for w in TAILS} for m in MEASURES}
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
                        for b in (0, 1):
                            rb = rows[b][s]
                            ys = R.fitmass(rb, phi[s])
                            num = [ys + sum(rb[j] * A[j] for j in O) for A, _T in fp]
                            den = [1 + sum(rb[j] * T[j] for j in O) for _A, T in fp]
                            Fk = [p / q for p, q in zip(num, den)]
                            G['cycle = R.cycle'] &= all(Fk[k] == R.cycle(rb, s, phi, *fp[k]) for k in range(len(fp)))
                            gb = max(Fk)
                            optb = {k for k, v in enumerate(Fk) if v == gb}
                            uc = {m: {str(w): [0, 0] for w in TAILS} for m in MEASURES}
                            sw = {}
                            ratio = {'up': [], 'dn': []}
                            for k in optb:
                                for i, c, dT, _Ti in advs[k]:
                                    if dT == 0:
                                        continue
                                    c2 = list(combos[k])
                                    c2[O.index(i)] = 1 - c2[O.index(i)]
                                    k2 = index[tuple(c2)]
                                    rho = c / dT
                                    dnum, dden = num[k2] - num[k], den[k2] - den[k]
                                    Mv = dden / dT
                                    G['G1 cycle visit identity'] &= Mv > 0 and dnum == c * Mv
                                    if wi < CHK_WORLDS:
                                        N = visits(rows, s, rests[k2], i)
                                        nc['G1 solves'] += 1
                                        G['G1 M = sum r N'] &= Mv == sum(rb[j] * N[j] for j in O)
                                    kS, kF = (k, k2) if den[k] > den[k2] else (k2, k)
                                    FS, FF = Fk[kS], Fk[kF]
                                    G['G2 mediant'] &= (FS - rho) * den[kS] == (FF - rho) * den[kF]
                                    G['G2 between'] &= min(FF, rho) <= FS <= max(FF, rho)
                                    d = {'delta': abs(rho - gb), 'D_F': abs(rho - FF), 'D_S': abs(rho - FS)}
                                    side = 'up' if dT < 0 else 'dn'
                                    G['G3 delta from the winner'] &= ((kS == k and d['delta'] == d['D_S'])
                                                                     if side == 'up' else
                                                                     (kF == k and d['delta'] == d['D_F']))
                                    nc['switches'] += 1
                                    si = 0 if side == 'up' else 1
                                    for m in MEASURES:
                                        for w in TAILS:
                                            if 0 < d[m] < w:
                                                uc[m][str(w)][si] += 1
                                                wc[m][str(w)][si] += 1
                                    if 0 < d['delta'] < NEAR:
                                        ratio[side].append(den[kF] / den[kS])
                                    sw[(k, i)] = (d, den[kF] / den[kS])
                            lo, hi = R.union(ivs[k] for k in optb)
                            ends = {}
                            for side, e_ in (('up', hi), ('dn', lo)):
                                dd = None if e_ is None else (e_ - gb if side == 'up' else gb - e_)
                                if dd is None or (side == 'up' and e_ >= 1) or (side == 'dn' and e_ <= 0):
                                    ends[side] = None
                                    continue
                                one = []
                                for k in optb:
                                    if (ivs[k][1] if side == 'up' else ivs[k][0]) != e_:
                                        continue
                                    for i, c, dT, Ti in advs[k]:
                                        if ((side == 'up' and dT < 0) or (side == 'dn' and dT > 0)) and c / dT == e_:
                                            one.append((abs(dT), Ti, k, i))
                                _a, _t, k, i = min(one, key=lambda o: (o[0], o[1]))
                                dmeas, rr = sw[(k, i)]
                                ends[side] = {m: str(v) for m, v in dmeas.items()}
                                ends[side]['r'] = str(rr)
                            units.append({'fam': fam, 'n': n, 'world': wi, 's': s, 'b': b, 'map': mi, 'x': x,
                                          'g_b': str(gb), 'P_lo': R.fs(lo), 'P_hi': R.fs(hi), 'n_opt_b': len(optb),
                                          'counts': uc, 'ends': ends,
                                          'ratio': {sd: [str(v) for v in vs] for sd, vs in ratio.items()}})
                worlds[(fam, n, wi)] = wc
        logs[fam] = hashlib.sha256(','.join(map(str, log)).encode()).hexdigest()
    C['C3'] = smoke or all(sum(u['fam'] == f and u['n'] == n for u in units) == (3200 if n == 4 else 4000)
                           for f in FAMILIES for n in NS)
    # G4 on the pooled counts of each family and tail
    for fam in FAMILIES:
        for w in TAILS:
            t = {m: [sum(worlds[(fam, n, wi)][m][str(w)][j] for n in NS for wi in range(nw)) for j in (0, 1)]
                 for m in MEASURES}
            G['G4 count inequalities'] &= (t['D_F'][0] <= t['delta'][0] and t['D_F'][1] == t['delta'][1]
                                           and t['D_S'][0] == t['delta'][0] and t['D_S'][1] >= t['delta'][1])
    return {'C': C, 'G': G, 'nc': nc, 'units': units, 'worlds': worlds, 'draw_sha': logs, 'nw': nw}


def check_c2(res, smoke):
    """C2: R-030's own run() on the same draw (only its seed changed) gives every unit's g_b, ends and densities."""
    Q.SEED = 1 if smoke else SEED
    ref = Q.run(smoke=smoke)
    mine = {(u['fam'], u['n'], u['world'], u['s'], u['b'], u['map']): u for u in res['units']}
    ok = ref['draw_sha'] == res['draw_sha'] and len(ref['units']) == len(mine)
    for u in ref['units']:
        v = mine.get((u['fam'], u['n'], u['world'], u['s'], u['b'], u['map']))
        ok &= v is not None and v['g_b'] == str(u['g_b']) and v['P_lo'] == R.fs(u['P_lo']) \
            and v['P_hi'] == R.fs(u['P_hi']) and all(v['counts']['delta'][str(w)] == u['dens'][str(w)] for w in TAILS)
    return ok


def median(xs):
    xs = sorted(xs)
    k = len(xs)
    if not k:
        return None
    return xs[k // 2] if k % 2 else (xs[k // 2 - 1] + xs[k // 2]) / 2


def fl(v):
    return None if v is None else float(v)


def tallies(res):
    nw = res['nw']
    W = res['worlds']
    out = {}
    rng = random.Random(BOOT_SEED)
    for fam in FAMILIES:
        T = {}
        for m in MEASURES:
            T[m] = {}
            for w in TAILS:
                up = sum(W[(fam, n, wi)][m][str(w)][0] for n in NS for wi in range(nw))
                dn = sum(W[(fam, n, wi)][m][str(w)][1] for n in NS for wi in range(nw))
                T[m][str(w)] = {'up': up, 'dn': dn}
        # paired world bootstrap: the same resampled worlds for every measure and tail
        stats = {(m, str(w)): [] for m in MEASURES for w in TAILS}
        diff = {(m, str(w)): {(n, wi): W[(fam, n, wi)][m][str(w)][0] - W[(fam, n, wi)][m][str(w)][1]
                              for n in NS for wi in range(nw)} for m in MEASURES for w in TAILS}
        for _ in range(BOOT_B):
            pick = [(n, rng.randrange(nw)) for n in NS for _k in range(nw)]
            for key, dv in diff.items():
                stats[key].append(sum(dv[p] for p in pick))
        for (m, w), v in stats.items():
            v.sort()
            lo_i, hi_i = (BOOT_LO, BOOT_HI) if len(v) == BOOT_B else (0, len(v) - 1)
            T[m][w]['boot'] = [v[lo_i], v[hi_i]]
        U = [u for u in res['units'] if u['fam'] == fam]
        # slices (n x x) at 1/20
        sl = {}
        for n in NS:
            for x in (0, 1):
                S_ = [u for u in U if u['n'] == n and u['x'] == x]
                sl[f'n={n}, x={x}'] = {m: [sum(u['counts'][m][str(NEAR)][j] for u in S_) for j in (0, 1)]
                                       for m in MEASURES}
        within = {}
        for m in MEASURES:
            d = [W[(fam, n, wi)][m][str(NEAR)][0] - W[(fam, n, wi)][m][str(NEAR)][1] for n in NS for wi in range(nw)]
            within[m] = {'more up': sum(v > 0 for v in d), 'more dn': sum(v < 0 for v in d),
                         'equal': sum(v == 0 for v in d)}
        rat = {sd: median([Fr(v) for u in U for v in u['ratio'][sd]]) for sd in ('up', 'dn')}
        # R-030's binding ends of the near-tail ends (delta < 1/20), re-measured
        be = {}
        for m in MEASURES:
            be[m] = {}
            for side in ('up', 'dn'):
                vals = [Fr(u['ends'][side][m]) for u in U if u['ends'][side] is not None
                        and Fr(u['ends'][side]['delta']) < NEAR]
                be[m][side] = sum(0 < v < NEAR for v in vals)
        be_all = {m: {side: sum(1 for u in U if u['ends'][side] is not None and 0 < Fr(u['ends'][side][m]) < NEAR)
                      for side in ('up', 'dn')} for m in MEASURES}
        out[fam] = {'counts': T, 'slices': sl, 'within': within, 'median r = den_F/den_S near (delta)': rat,
                    'binding ends of the delta near tail, still near under m': be,
                    'binding ends near under m (all finite ends)': be_all,
                    'median g_b': median([Fr(u['g_b']) for u in U]),
                    'multi_opt_b': sum(u['n_opt_b'] > 1 for u in U)}
    return out


def decide(t):
    A = t['A']['counts']
    w = str(NEAR)
    q1 = A['delta'][w]['up'] > A['delta'][w]['dn']
    q2 = A['D_F'][w]['boot'][0] <= 0 <= A['D_F'][w]['boot'][1]
    q3 = A['D_S'][w]['boot'][0] <= 0 <= A['D_S'][w]['boot'][1]
    above = A['D_F'][w]['boot'][0] > 0 and A['D_S'][w]['boot'][0] > 0
    row = 4 if not q1 else (1 if (q2 and q3) else (2 if above else 3))
    return {'Q1': q1, 'Q2': q2, 'Q3': q3}, row


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--json')
    ap.add_argument('--smoke', action='store_true')
    args = ap.parse_args()
    res = run(smoke=args.smoke)
    res['C']['C2'] = check_c2(res, args.smoke)
    print('R-031: is the upper crowding of exchange rates a winner effect?' + ('  [SMOKE: seed 1]' if args.smoke else ''))
    print(f"draws sha256: A {res['draw_sha']['A'][:16]}, B {res['draw_sha']['B'][:16]}; switches {res['nc']['switches']}, "
          f"G1 solves {res['nc']['G1 solves']}")
    for k, v in list(res['C'].items()) + list(res['G'].items()):
        print(('PASS  ' if v else 'FAIL  ') + k)
    if args.smoke:
        return
    t = tallies(res)
    preds, row = decide(t)
    for fam in FAMILIES:
        T = t[fam]
        print(f"\n=== Family {fam}: median g_b {fl(T['median g_b']):.3f}; |Opt_b| > 1 in {T['multi_opt_b']} units")
        print('  near switches, upper / lower [bootstrap middle 95% of upper - lower]:')
        for w in TAILS:
            print(f'    within {str(w):>5}: ' + ';  '.join(
                f"{m} {T['counts'][m][str(w)]['up']} / {T['counts'][m][str(w)]['dn']} "
                f"[{T['counts'][m][str(w)]['boot'][0]:+d}, {T['counts'][m][str(w)]['boot'][1]:+d}]" for m in MEASURES))
        print('  slices at 1/20 (upper / lower):')
        for k, v in T['slices'].items():
            print(f'    {k}: ' + ';  '.join(f'{m} {v[m][0]} / {v[m][1]}' for m in MEASURES))
        print('  within worlds at 1/20 (more upper / more lower / equal): ' + ';  '.join(
            f"{m} {T['within'][m]['more up']} / {T['within'][m]['more dn']} / {T['within'][m]['equal']}"
            for m in MEASURES))
        r = T['median r = den_F/den_S near (delta)']
        print(f"  median den_F/den_S at near switches (delta < 1/20): upper {fl(r['up']):.4f}, lower {fl(r['dn']):.4f}")
        be = T['binding ends of the delta near tail, still near under m']
        ba = T['binding ends near under m (all finite ends)']
        print('  R-030\'s binding ends (U1 form), upper / lower: ' + ';  '.join(
            f"{m} {ba[m]['up']} / {ba[m]['dn']}" for m in MEASURES))
        print('    of the delta near-tail binding ends, still near under: ' + ';  '.join(
            f"{m} {be[m]['up']} / {be[m]['dn']}" for m in MEASURES))
    print('\nPredictions (family A, all switches, within 1/20):')
    for k, v in preds.items():
        print(f"  {k}: {'held' if v else 'failed'}")
    print(f'Decision: row {row}')
    if args.json:
        def tj(v):
            if isinstance(v, Fr):
                return str(v)
            if isinstance(v, dict):
                return {str(k): tj(x) for k, x in v.items()}
            if isinstance(v, (list, tuple)):
                return [tj(x) for x in v]
            return v
        out = {'entry': 'R-031', 'seed': SEED, 'boot_seed': BOOT_SEED, 'python': sys.version.split()[0],
               'draw_sha256': res['draw_sha'], 'code_checks': res['C'], 'forced': res['G'], 'check_counts': res['nc'],
               'families': tj(t), 'predictions': preds, 'row': row,
               'worlds': {f'{f}|{n}|{wi}': v for (f, n, wi), v in res['worlds'].items()},
               'units': res['units']}
        with open(args.json, 'w') as fh:
            json.dump(out, fh, indent=0, sort_keys=True)


if __name__ == '__main__':
    main()
