"""R-032: the sparse census. In random sparse worlds (two destinations per row) that pass a proper-return filter, how
often does the everywhere-best plan JM(g_b) differ from the best plans for the held state's row (Opt_row), how often
is an end of its shared-plan interval spurious (strictly nearer g_b than the row's own end, because it comes from a
choice the return paths never reach), and does R-031's winner effect hold on the switches the return paths reach?

Registered in research-log/prediction-register.md (R-032, Claude Opus 5.5, scheduled ER daily run, 2027-01-02) at
a413994, before this script was written; the registration SHA was posted on ER #40 at 10:09:14 UTC.

Exact arithmetic (fractions.Fraction), standard library only, no data of any kind. Synthetic worlds only.
It imports R-029's pinned script (experiments/selection-capacity/r029-random-census/r029_random_census.py, 1ac7d50)
unchanged, for the exact solver, first passage, the cycle fit, one-step advantages, one-step intervals, the union of
intervals and JM.

Run from the repository root:
    python3 -I -B experiments/selection-capacity/r032-sparse-census/r032_sparse_census.py \
        --json experiments/selection-capacity/r032-sparse-census/r032_sparse_census.json
--smoke draws two worlds per n from seed 1 (not the registered seed) and prints only the checks.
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

SEED = 20270102
BOOT_SEED, BOOT_B = 102, 5000
BOOT_LO, BOOT_HI = 124, 4874          # the 125th and 4,875th sorted values (0-based indices)
NS = (4, 5)
N_WORLDS = 100
N_MAPS = 4
NEAR = Fr(1, 20)
TAILS = (Fr(1, 100), Fr(1, 50), Fr(1, 20))
MEASURES = ('delta', 'D_F', 'D_S')


def draw_sparse(rng, n, log):
    rows = []
    for _opt in (0, 1):
        Rr = []
        for _u in range(n):
            sup = rng.sample(range(n), 2)
            wts = [rng.randint(1, 9) for _ in sup]
            log.extend(sup)
            log.extend(wts)
            tot = sum(wts)
            row = [Fr(0)] * n
            for v, w in zip(sup, wts):
                row[v] += Fr(w, tot)
            Rr.append(row)
        rows.append(Rr)
    maps = []
    for _ in range(N_MAPS):
        phi = []
        for _u in range(n):
            bits = [rng.getrandbits(1) for _ in range(n)]
            log.extend(bits)
            phi.append(frozenset(k for k, b in enumerate(bits) if b))
        maps.append(tuple(phi))
    return rows, maps


def reaches_s(rows, n, s, rest):
    """Graph check: under this rest, can every outside state reach s along the chosen rows' destinations?"""
    O = [u for u in range(n) if u != s]
    can = {s}
    grew = True
    while grew:
        grew = False
        for u in O:
            if u not in can and any(rows[rest[u]][u][v] > 0 for v in can):
                can.add(u)
                grew = True
    return all(u in can for u in O)


def reached_set(rows, n, s, row, rest):
    """Outside states visited with positive probability after leaving s by `row`, before the first return."""
    seen = set()
    stack = [v for v in range(n) if v != s and row[v] > 0]
    while stack:
        u = stack.pop()
        if u in seen:
            continue
        seen.add(u)
        stack.extend(v for v in range(n) if v != s and rows[rest[u]][u][v] > 0 and v not in seen)
    return seen


def row_interval(num, den, k):
    """J_k = {P : num_k - P den_k >= num_k' - P den_k' for every k'}, exactly; None means unbounded."""
    lo = hi = None
    for k2 in range(len(num)):
        if k2 == k:
            continue
        dn_, dd = num[k] - num[k2], den[k] - den[k2]
        if dd > 0:
            hi = dn_ / dd if hi is None else min(hi, dn_ / dd)
        elif dd < 0:
            lo = dn_ / dd if lo is None else max(lo, dn_ / dd)
        elif dn_ < 0:
            return 'empty'
    if lo is not None and hi is not None and lo > hi:
        return 'empty'
    return lo, hi


def capped(lo, hi):
    """The unit cap: an end at or beyond 0 (lower) or 1 (upper) is infinite (None)."""
    return (None if lo is None or lo <= 0 else lo), (None if hi is None or hi >= 1 else hi)


def occupancy_set(rows, phi, s, rests, fp, V, gb):
    """GPT's criterion: rests whose option at every reached state attains the Bellman maximum at P = g_b."""
    n = len(phi)
    O = [u for u in range(n) if u != s]
    Wstar = {v: max(A[v] - gb * T[v] for A, T in fp) for v in O}

    def q(x, a):
        return R.fitmass(rows[a][x], phi[x]) - gb + sum(rows[a][x][v] * Wstar[v] for v in O)
    best = {x: max(q(x, 0), q(x, 1)) for x in O}
    return {k for k, rest in enumerate(rests) if all(q(x, rest[x]) == best[x] for x in V[k])}


def control_o3():
    """C2: the sparse world of R-027's review (O3): s = 0; state 2 is never reached from the departures."""
    h = Fr(1, 2)
    P0 = [[h, h, Fr(0)], [h, h, Fr(0)], [Fr(1), Fr(0), Fr(0)]]
    P1 = [[h, h, Fr(0)], [h, h, Fr(0)], [h, Fr(0), h]]
    rows, phi, s, n = [P0, P1], (frozenset({0}), frozenset({1}), frozenset({2})), 0, 3
    O = [1, 2]
    rests = [dict(zip(O, c)) for c in product((0, 1), repeat=2)]
    fp = [R.first_passage(rows, phi, s, rest) for rest in rests]
    rb = rows[0][s]
    num = [R.fitmass(rb, phi[s]) + sum(rb[j] * A[j] for j in O) for A, _T in fp]
    den = [1 + sum(rb[j] * T[j] for j in O) for _A, T in fp]
    Fk = [p / q for p, q in zip(num, den)]
    gb = max(Fk)
    opt = {k for k, v in enumerate(Fk) if v == gb}
    jm = R.jm(fp, gb)
    V = [reached_set(rows, n, s, rb, rest) for rest in rests]
    Z = occupancy_set(rows, phi, s, rests, fp, V, gb)
    ok = (gb == h and opt == {0, 1, 2, 3} and jm == {k for k, r in enumerate(rests) if r[2] == 1} and Z == opt
          and all(v == {1} for v in V) and all(reaches_s(rows, n, s, rest) for rest in rests))
    return ok, {'g_b': str(gb), 'opt_row': sorted(opt), 'JM': sorted(jm), 'Z': sorted(Z),
                'rests': [dict(r) for r in rests]}


def run(smoke=False):
    rng = random.Random(1 if smoke else SEED)
    nw = 2 if smoke else N_WORLDS
    C = {'C1 graph filter = algebra': True, 'C2 O3 control': None, 'C3 census drawn': False, 'C4 cycle = R.cycle': True}
    K = {'K1 Opt_row = Z': True, 'K2 JM in Opt_row': True, 'K2 interval nesting': True,
         'K3 unreached switches row-neutral': True, 'K3 reached: M > 0, G1': True, 'K3 reached: G2 mediant': True,
         'K3 reached: G2 between': True, 'K3 reached: G3 delta from the winner': True}
    C['C2 O3 control'], o3 = control_o3()
    log = []
    held = {n: {'pass': 0, 'fail': 0} for n in NS}
    units, worlds = [], {}
    for n in NS:
        for wi in range(nw):
            rows, maps = draw_sparse(rng, n, log)
            acc = {'units': 0, 'd2fail': 0, 'spur': 0,
                   'reached': {m: {str(w): [0, 0] for w in TAILS} for m in MEASURES},
                   'unreached': {str(w): [0, 0] for w in TAILS}}
            for s in range(n):
                O = [u for u in range(n) if u != s]
                combos = list(product((0, 1), repeat=n - 1))
                rests = [dict(zip(O, c)) for c in combos]
                index = {c: k for k, c in enumerate(combos)}
                ok_s = all(reaches_s(rows, n, s, rest) for rest in rests)
                # C1: the graph filter agrees with the algebra (K4): all systems nonsingular iff the filter passes
                sing = False
                for rest in rests:
                    try:
                        R.first_passage(rows, maps[0], s, rest)
                    except ZeroDivisionError:
                        sing = True
                C['C1 graph filter = algebra'] &= (ok_s == (not sing))
                if not ok_s:
                    held[n]['fail'] += 1
                    continue
                held[n]['pass'] += 1
                Vs = {b: [reached_set(rows, n, s, rows[b][s], rest) for rest in rests] for b in (0, 1)}
                for mi, phi in enumerate(maps):
                    fp = []
                    for rest in rests:
                        A, T = R.first_passage(rows, phi, s, rest)
                        C['C1 graph filter = algebra'] &= all(T[j] >= 1 and 0 <= A[j] <= T[j] for j in O)
                        fp.append((A, T))
                    advs = [R.onestep(rows, phi, s, rests[k], *fp[k]) for k in range(len(rests))]
                    for b in (0, 1):
                        rb = rows[b][s]
                        V = Vs[b]
                        ys = R.fitmass(rb, phi[s])
                        num = [ys + sum(rb[j] * A[j] for j in O) for A, _T in fp]
                        den = [1 + sum(rb[j] * T[j] for j in O) for _A, T in fp]
                        Fk = [p / q for p, q in zip(num, den)]
                        C['C4 cycle = R.cycle'] &= all(Fk[k] == R.cycle(rb, s, phi, *fp[k]) for k in range(len(fp)))
                        gb = max(Fk)
                        opt = {k for k, v in enumerate(Fk) if v == gb}
                        jm = R.jm(fp, gb)
                        Z = occupancy_set(rows, phi, s, rests, fp, V, gb)
                        K['K1 Opt_row = Z'] &= Z == opt
                        K['K2 JM in Opt_row'] &= bool(jm) and jm <= opt
                        # the two intervals, raw and capped
                        elo, ehi = R.union(R.interval_1(advs[k]) for k in jm)
                        Js = [row_interval(num, den, k) for k in opt]
                        qlo, qhi = R.union(Js)
                        K['K2 interval nesting'] &= (all(J != 'empty' and R.inside(gb, J) for J in Js)
                                                     and (qlo is None or (elo is not None and elo >= qlo))
                                                     and (qhi is None or (ehi is not None and ehi <= qhi)))
                        celo, cehi = capped(elo, ehi)
                        cqlo, cqhi = capped(qlo, qhi)
                        spur = {'up': cehi is not None and (cqhi is None or cehi < cqhi),
                                'dn': celo is not None and (cqlo is None or celo > cqlo)}
                        # switches of the everywhere-best rests
                        uc = {'reached': {m: {str(w): [0, 0] for w in TAILS} for m in MEASURES},
                              'unreached': {str(w): [0, 0] for w in TAILS}}
                        rates = {'up': set(), 'dn': set()}
                        nsw = {'reached': 0, 'unreached': 0}
                        for k in jm:
                            for i, c, dT, _Ti in advs[k]:
                                if dT == 0:
                                    continue
                                c2 = list(combos[k])
                                c2[O.index(i)] = 1 - c2[O.index(i)]
                                k2 = index[tuple(c2)]
                                rho = c / dT
                                side = 'up' if dT < 0 else 'dn'
                                si = 0 if side == 'up' else 1
                                delta = abs(rho - gb)
                                if i not in V[k]:
                                    nsw['unreached'] += 1
                                    K['K3 unreached switches row-neutral'] &= num[k2] == num[k] and den[k2] == den[k]
                                    for w in TAILS:
                                        if 0 < delta < w:
                                            uc['unreached'][str(w)][si] += 1
                                    continue
                                nsw['reached'] += 1
                                rates[side].add(rho)
                                dnum, dden = num[k2] - num[k], den[k2] - den[k]
                                Mv = dden / dT
                                K['K3 reached: M > 0, G1'] &= Mv > 0 and dnum == c * Mv
                                kS, kF = (k, k2) if den[k] > den[k2] else (k2, k)
                                FS, FF = Fk[kS], Fk[kF]
                                K['K3 reached: G2 mediant'] &= (FS - rho) * den[kS] == (FF - rho) * den[kF]
                                K['K3 reached: G2 between'] &= min(FF, rho) <= FS <= max(FF, rho)
                                d = {'delta': delta, 'D_F': abs(rho - FF), 'D_S': abs(rho - FS)}
                                K['K3 reached: G3 delta from the winner'] &= (
                                    (kS == k and d['delta'] == d['D_S']) if side == 'up'
                                    else (kF == k and d['delta'] == d['D_F']))
                                for m in MEASURES:
                                    for w in TAILS:
                                        if 0 < d[m] < w:
                                            uc['reached'][m][str(w)][si] += 1
                        kmin = min(jm)
                        u = {'n': n, 'world': wi, 's': s, 'b': b, 'map': mi, 'g_b': str(gb),
                             'n_opt_row': len(opt), 'n_jm': len(jm), 'all_reached': len(V[kmin]) == n - 1,
                             'every_ends': [R.fs(celo), R.fs(cehi)], 'row_ends': [R.fs(cqlo), R.fs(cqhi)],
                             'spurious': spur, 'switches': nsw, 'counts': uc,
                             'row_end_is_reached_rate': {'up': None if cqhi is None else cqhi in rates['up'],
                                                         'dn': None if cqlo is None else cqlo in rates['dn']}}
                        units.append(u)
                        acc['units'] += 1
                        acc['d2fail'] += opt != jm
                        acc['spur'] += spur['up'] or spur['dn']
                        for m in MEASURES:
                            for w in TAILS:
                                for j in (0, 1):
                                    acc['reached'][m][str(w)][j] += uc['reached'][m][str(w)][j]
                        for w in TAILS:
                            for j in (0, 1):
                                acc['unreached'][str(w)][j] += uc['unreached'][str(w)][j]
            worlds[(n, wi)] = acc
    C['C3 census drawn'] = len(worlds) == len(NS) * nw
    draw_sha = hashlib.sha256(','.join(map(str, log)).encode()).hexdigest()
    return {'C': C, 'K': K, 'units': units, 'worlds': worlds, 'held': held, 'o3': o3, 'draw_sha': draw_sha, 'nw': nw}


def median(xs):
    xs = sorted(xs)
    k = len(xs)
    if not k:
        return None
    return xs[k // 2] if k % 2 else (xs[k // 2 - 1] + xs[k // 2]) / 2


def tallies(res):
    nw, W, U = res['nw'], res['worlds'], res['units']
    keys = [(n, wi) for n in NS for wi in range(nw)]
    tot = {'units': sum(W[k]['units'] for k in keys), 'd2fail': sum(W[k]['d2fail'] for k in keys),
           'spur': sum(W[k]['spur'] for k in keys)}
    counts = {m: {str(w): {'up': sum(W[k]['reached'][m][str(w)][0] for k in keys),
                           'dn': sum(W[k]['reached'][m][str(w)][1] for k in keys)} for w in TAILS} for m in MEASURES}
    unr = {str(w): {'up': sum(W[k]['unreached'][str(w)][0] for k in keys),
                    'dn': sum(W[k]['unreached'][str(w)][1] for k in keys)} for w in TAILS}
    rng = random.Random(BOOT_SEED)
    diffs = {('reached', m, str(w)): {k: W[k]['reached'][m][str(w)][0] - W[k]['reached'][m][str(w)][1] for k in keys}
             for m in MEASURES for w in TAILS}
    diffs.update({('unreached', 'delta', str(w)): {k: W[k]['unreached'][str(w)][0] - W[k]['unreached'][str(w)][1]
                                                   for k in keys} for w in TAILS})
    stats = {key: [] for key in diffs}
    shares = {'d2fail': [], 'spur': []}
    for _ in range(BOOT_B):
        pick = [(n, rng.randrange(nw)) for n in NS for _k in range(nw)]
        for key, dv in diffs.items():
            stats[key].append(sum(dv[p] for p in pick))
        nu = sum(W[p]['units'] for p in pick)
        for sk in shares:
            shares[sk].append(Fr(sum(W[p][sk] for p in pick), nu) if nu else Fr(0))
    boot = {}
    for key, v in stats.items():
        v.sort()
        lo_i, hi_i = (BOOT_LO, BOOT_HI) if len(v) == BOOT_B else (0, len(v) - 1)
        boot[key] = [v[lo_i], v[hi_i]]
    for sk, v in shares.items():
        v.sort()
        lo_i, hi_i = (BOOT_LO, BOOT_HI) if len(v) == BOOT_B else (0, len(v) - 1)
        boot[('share', sk)] = [v[lo_i], v[hi_i]]
    spur_side = {sd: sum(u['spurious'][sd] for u in U) for sd in ('up', 'dn')}
    fin_every = {sd: sum(u['every_ends'][j] is not None for u in U) for j, sd in ((1, 'up'), (0, 'dn'))}
    row_end_rate = {sd: [sum(u['row_end_is_reached_rate'][sd] is True for u in U),
                         sum(u['row_end_is_reached_rate'][sd] is not None for u in U)] for sd in ('up', 'dn')}
    near_all = {sd: counts['delta'][str(NEAR)][sd] + unr[str(NEAR)][sd] for sd in ('up', 'dn')}
    by_n = {n: {'units': sum(W[(n, wi)]['units'] for wi in range(nw)),
                'd2fail': sum(W[(n, wi)]['d2fail'] for wi in range(nw)),
                'spur': sum(W[(n, wi)]['spur'] for wi in range(nw))} for n in NS}
    within = {m: {'more up': 0, 'more dn': 0, 'equal': 0, 'none': 0} for m in MEASURES}
    for k in keys:
        for m in MEASURES:
            up, dn = W[k]['reached'][m][str(NEAR)]
            within[m]['none' if up == dn == 0 else ('more up' if up > dn else ('more dn' if dn > up else 'equal'))] += 1
    return {'totals': tot, 'by_n': by_n, 'reached': counts, 'unreached_delta': unr, 'boot': boot,
            'spurious_by_side': spur_side, 'finite_every_ends': fin_every, 'row_end_is_reached_rate': row_end_rate,
            'near_all_delta': near_all, 'within_worlds_reached': within,
            'median n_opt_row': median([u['n_opt_row'] for u in U]),
            'median n_jm': median([u['n_jm'] for u in U]),
            'n_jm > 1': sum(u['n_jm'] > 1 for u in U), 'all reached': sum(u['all_reached'] for u in U),
            'g_b = 0': sum(Fr(u['g_b']) == 0 for u in U), 'median g_b': median([Fr(u['g_b']) for u in U]),
            'switches': {t: sum(u['switches'][t] for u in U) for t in ('reached', 'unreached')}}


def decide(t):
    tot, w = t['totals'], str(NEAR)
    r1 = tot['units'] > 0 and Fr(tot['d2fail'], tot['units']) > Fr(1, 4)
    r2 = tot['units'] > 0 and Fr(tot['spur'], tot['units']) > Fr(1, 20)
    r3a = t['reached']['delta'][w]['up'] > t['reached']['delta'][w]['dn']
    b = t['boot'][('reached', 'D_F', w)]
    r3b = b[0] <= 0 <= b[1]
    row = 3 if not r1 else (1 if r2 else 2)
    return {'R1': r1, 'R2': r2, 'R3a': r3a, 'R3b': r3b}, row


def f4(v):
    return 'inf' if v is None else f'{float(v):.4f}'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--json')
    ap.add_argument('--smoke', action='store_true')
    args = ap.parse_args()
    res = run(smoke=args.smoke)
    print('R-032: the sparse census' + ('  [SMOKE: seed 1]' if args.smoke else ''))
    print(f"draw sha256: {res['draw_sha'][:16]}; held states passing / failing the filter: "
          + '; '.join(f"n = {n}: {res['held'][n]['pass']} / {res['held'][n]['fail']}" for n in NS))
    for k, v in list(res['C'].items()) + list(res['K'].items()):
        print(('PASS  ' if v else 'FAIL  ') + k)
    if args.smoke:
        return
    t = tallies(res)
    preds, row = decide(t)
    tot = t['totals']
    w = str(NEAR)
    print(f"\nUnits: {tot['units']} (" + ', '.join(f"n = {n}: {t['by_n'][n]['units']}" for n in NS) + ')')
    print(f"  median g_b {f4(t['median g_b'])}; g_b = 0 in {t['g_b = 0']}; median |Opt_row| {t['median n_opt_row']}, "
          f"median |JM| {t['median n_jm']}, |JM| > 1 in {t['n_jm > 1']}; every outside state reached in {t['all reached']}")
    bd, bs = t['boot'][('share', 'd2fail')], t['boot'][('share', 'spur')]
    print(f"  D2 fails (Opt_row != JM): {tot['d2fail']} of {tot['units']} = {f4(Fr(tot['d2fail'], tot['units']))} "
          f"[bootstrap {f4(bd[0])} to {f4(bd[1])}]; by n: " + ', '.join(
              f"{n}: {t['by_n'][n]['d2fail']}/{t['by_n'][n]['units']}" for n in NS))
    print(f"  a spurious end: {tot['spur']} of {tot['units']} = {f4(Fr(tot['spur'], tot['units']))} "
          f"[bootstrap {f4(bs[0])} to {f4(bs[1])}]; by n: " + ', '.join(
              f"{n}: {t['by_n'][n]['spur']}/{t['by_n'][n]['units']}" for n in NS))
    print(f"  spurious by side: upper {t['spurious_by_side']['up']} of {t['finite_every_ends']['up']} finite everywhere "
          f"ends, lower {t['spurious_by_side']['dn']} of {t['finite_every_ends']['dn']}")
    re = t['row_end_is_reached_rate']
    print(f"  finite row ends equal to a reached switch's rate: upper {re['up'][0]} of {re['up'][1]}, "
          f"lower {re['dn'][0]} of {re['dn'][1]}")
    print(f"  switches of the everywhere-best rests: {t['switches']['reached']} reached, "
          f"{t['switches']['unreached']} unreached")
    na, un = t['near_all_delta'], t['unreached_delta'][w]
    print(f"  near switches (delta < 1/20), all: upper {na['up']}, lower {na['dn']}; unreached among them: "
          f"upper {un['up']}, lower {un['dn']}")
    print('  reached switches, upper / lower [bootstrap middle 95% of upper - lower]:')
    for tl in TAILS:
        print(f'    within {str(tl):>5}: ' + ';  '.join(
            f"{m} {t['reached'][m][str(tl)]['up']} / {t['reached'][m][str(tl)]['dn']} "
            f"[{t['boot'][('reached', m, str(tl))][0]:+d}, {t['boot'][('reached', m, str(tl))][1]:+d}]"
            for m in MEASURES))
    for tl in TAILS:
        b = t['boot'][('unreached', 'delta', str(tl))]
        print(f"    unreached within {str(tl):>5}: delta {t['unreached_delta'][str(tl)]['up']} / "
              f"{t['unreached_delta'][str(tl)]['dn']} [{b[0]:+d}, {b[1]:+d}]")
    print('  within worlds, reached at 1/20 (more upper / more lower / equal / none): ' + ';  '.join(
        f"{m} {t['within_worlds_reached'][m]['more up']} / {t['within_worlds_reached'][m]['more dn']} / "
        f"{t['within_worlds_reached'][m]['equal']} / {t['within_worlds_reached'][m]['none']}" for m in MEASURES))
    print(f"  O3 control: {res['o3']['g_b']}; Opt_row {res['o3']['opt_row']}, JM {res['o3']['JM']}, Z {res['o3']['Z']}")
    print('\nPredictions:')
    for k, v in preds.items():
        print(f"  {k}: {'held' if v else 'failed'}")
    print(f'Decision: row {row}')
    if args.json:
        def tj(v):
            if isinstance(v, Fr):
                return str(v)
            if isinstance(v, dict):
                return {(k if isinstance(k, str) else '|'.join(map(str, k)) if isinstance(k, tuple) else str(k)): tj(x)
                        for k, x in v.items()}
            if isinstance(v, (list, tuple)):
                return [tj(x) for x in v]
            return v
        out = {'entry': 'R-032', 'seed': SEED, 'boot_seed': BOOT_SEED, 'python': sys.version.split()[0],
               'draw_sha256': res['draw_sha'], 'held': tj(res['held']), 'code_checks': res['C'], 'forced': res['K'],
               'o3': res['o3'], 'tallies': tj(t), 'predictions': preds, 'row': row,
               'worlds': {f'{n}|{wi}': tj(v) for (n, wi), v in res['worlds'].items()}, 'units': res['units']}
        with open(args.json, 'w') as fh:
            json.dump(out, fh, indent=0, sort_keys=True)


if __name__ == '__main__':
    main()
