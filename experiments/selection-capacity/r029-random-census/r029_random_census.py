"""R-029: the larger census (random four- and five-state worlds). Do the close breakpoints of the plan elsewhere
still lie toward x, and are they carried by near ties or by steep differences in return time?

Registered in research-log/prediction-register.md (R-029, Claude Opus 5.5, scheduled ER daily run, 2026-12-30)
at 302928f, before this script was written; the registration SHA was posted on ER #40 at 10:12:23 UTC.

Exact arithmetic (fractions.Fraction), standard library only, no data of any kind. Synthetic worlds only.
Self-contained: the n-state forms of R-025's first passage and cycle fit, R-028's pairwise intervals (as a check),
and the one-step advantages of the checks of GPT's review of R-028 (gpt1229_checks.py).

A unit is (world, held state s, option b at s, fit map); a = 1 - b is the sticky option. For each unit: g_b and
Opt_b; the shared-plan interval [P_lo, P_hi] (the union of I_k over Opt_b, I_k from one-step advantages);
delta_x and delta_o (R-028's unit cap); delta_o^act (GPT's actual-holding cap, from g_A(0)); and the binding
one-step switch at each finite end (gap = -adv(g_b), |dT|, T_i). Checks C1-C4 and forced checks F1-F5.

Run from the repository root:
    python3 -I -B experiments/selection-capacity/r029-random-census/r029_random_census.py \
        --json experiments/selection-capacity/r029-random-census/r029_random_census.json
--smoke draws two worlds per n from seed 1 (not the registered seed) and prints only the checks.
"""
import argparse
import hashlib
import json
import random
import sys
from fractions import Fraction as Fr
from itertools import product

SEED = 20261230
NS = (4, 5)
N_WORLDS = 100
N_MAPS = 4
NEAR = Fr(1, 20)
TAILS = (Fr(1, 100), Fr(1, 50), Fr(1, 20))
EPS = Fr(1, 10 ** 6)
GRID = (Fr(0), Fr(1, 4), Fr(1, 2), Fr(1), Fr(2), Fr(4), Fr(8), Fr(16))
C2_WORLDS, C3_WORLDS = 10, 20
MIN_TAIL = 30


# ---------------------------------------------------------------- worlds
def draw_world(rng, n, log):
    rows = []
    for _opt in (0, 1):
        R = []
        for _u in range(n):
            wts = [rng.randint(1, 9) for _ in range(n)]
            log.extend(wts)
            tot = sum(wts)
            R.append([Fr(v, tot) for v in wts])
        rows.append(R)
    maps = []
    for _ in range(N_MAPS):
        phi = []
        for _u in range(n):
            bits = [rng.getrandbits(1) for _ in range(n)]
            log.extend(bits)
            phi.append(frozenset(k for k, b in enumerate(bits) if b))
        maps.append(tuple(phi))
    return rows, maps


def solve(M, rhs):
    """Solve M X = B exactly for the columns of B (Gauss-Jordan); raises ZeroDivisionError if singular."""
    k = len(M)
    aug = [list(M[i]) + [b[i] for b in rhs] for i in range(k)]
    for col in range(k):
        piv = next((r for r in range(col, k) if aug[r][col] != 0), None)
        if piv is None:
            raise ZeroDivisionError('singular')
        aug[col], aug[piv] = aug[piv], aug[col]
        pv = aug[col][col]
        aug[col] = [v / pv for v in aug[col]]
        for r in range(k):
            if r != col and aug[r][col] != 0:
                f = aug[r][col]
                aug[r] = [p - f * q for p, q in zip(aug[r], aug[col])]
    return [[aug[i][k + c] for i in range(k)] for c in range(len(rhs))]


def fitmass(row, fit):
    return sum((row[k] for k in fit), Fr(0))


def first_passage(rows, phi, s, rest):
    """(A, T) as dicts over outside states: expected fitting moves and moves until s is first reached."""
    O = [u for u in range(len(phi)) if u != s]
    R = {u: rows[rest[u]][u] for u in O}
    M = [[(1 if u == v else 0) - R[u][v] for v in O] for u in O]
    T, A = solve(M, [[Fr(1)] * len(O), [fitmass(R[u], phi[u]) for u in O]])
    return dict(zip(O, A)), dict(zip(O, T))


def cycle(row, s, phi, A, T):
    den = 1 + sum(row[j] * T[j] for j in T)
    return (fitmass(row, phi[s]) + sum(row[j] * A[j] for j in A)) / den


def stationary_fit(P, phi):
    """Long-run fit of the chain P from its stationary distribution (exact); returns (fit, pi)."""
    k = len(P)
    M = [[(1 if i == j else 0) - P[j][i] for j in range(k)] for i in range(k)]
    M[-1] = [Fr(1)] * k
    b = [Fr(0)] * (k - 1) + [Fr(1)]
    pi = solve(M, [b])[0]
    return sum(pi[u] * fitmass(P[u], phi[u]) for u in range(k)), pi


def onestep(rows, phi, s, rest, A, T):
    """Per outside state i: (i, c, dT, T_i) with adv_i(P) = c - P dT for switching the option at i."""
    out = []
    n = len(phi)
    for i in A:
        cur, alt = rows[rest[i]][i], rows[1 - rest[i]][i]
        dp = [alt[k] - cur[k] for k in range(n)]
        c = sum((dp[k] for k in phi[i]), Fr(0)) + sum(dp[j] * A[j] for j in A)
        out.append((i, c, sum(dp[j] * T[j] for j in A), T[i]))
    return out


def interval_1(adv):
    lo = hi = None
    for _i, c, dT, _Ti in adv:
        if dT > 0:
            lo = c / dT if lo is None else max(lo, c / dT)
        elif dT < 0:
            hi = c / dT if hi is None else min(hi, c / dT)
        elif c > 0:
            return 'empty'
    if lo is not None and hi is not None and lo > hi:
        return 'empty'
    return lo, hi


def interval_pair(fp, k):
    """R-028's pairwise construction of I_k, with the sign of dT at each binding comparison."""
    lo = hi = None
    Ak, Tk = fp[k]
    for k2, (A2, T2) in enumerate(fp):
        if k2 == k:
            continue
        for j in Ak:
            dA, dT = Ak[j] - A2[j], Tk[j] - T2[j]
            if dT > 0:
                hi = dA / dT if hi is None else min(hi, dA / dT)
            elif dT < 0:
                lo = dA / dT if lo is None else max(lo, dA / dT)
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
    ivs = [iv for iv in ivs if iv != 'empty']
    lo = None if any(iv[0] is None for iv in ivs) else min(iv[0] for iv in ivs)
    hi = None if any(iv[1] is None for iv in ivs) else max(iv[1] for iv in ivs)
    return lo, hi


def jm(fp, P):
    W = [{j: A[j] - P * T[j] for j in A} for A, T in fp]
    best = {j: max(w[j] for w in W) for j in W[0]}
    return {k for k, w in enumerate(W) if all(w[j] == best[j] for j in best)}


def deltas(x, gb, lo, hi):
    up = None if hi is None or hi >= 1 else hi - gb
    down = None if lo is None or lo <= 0 else gb - lo
    return (up, down) if x == 1 else (down, up)


def lt(a, b):
    return a is not None and (b is None or a < b)


def median(xs):
    xs = sorted(xs)
    if not xs:
        return None
    k = len(xs)
    return xs[k // 2] if k % 2 else (xs[k // 2 - 1] + xs[k // 2]) / 2


def fs(v):
    return None if v is None else str(v)


# ---------------------------------------------------------------- the census
def run(smoke=False):
    rng = random.Random(1 if smoke else SEED)
    nw = 2 if smoke else N_WORLDS
    C = {'C1': True, 'C2': True, 'C3': True, 'C4': False}
    F = {'F1': True, 'F2': True, 'F3 form': True, 'F3 monotone': True, 'F4 pairwise = one-step': True,
         'F4 pairwise signs': True, 'F4 distance': True, 'F5': True}
    nc = {'C2': 0, 'C3': 0, 'F4': 0, 'F1': 0, 'F2': 0}
    units, log = [], []
    replan = {'toward': 0, 'away': 0, 'grid rows': 0}
    multi_opt = 0
    for n in NS:
        for wi in range(nw):
            rows, maps = draw_world(rng, n, log)
            for s in range(n):
                O = [u for u in range(n) if u != s]
                rests = [dict(zip(O, c)) for c in product((0, 1), repeat=n - 1)]
                for mi, phi in enumerate(maps):
                    x = int(s in phi[s])
                    fp = []
                    for rest in rests:
                        try:
                            A, T = first_passage(rows, phi, s, rest)
                        except ZeroDivisionError:
                            C['C1'] = False
                            raise
                        C['C1'] &= all(T[j] >= 1 and 0 <= A[j] <= T[j] for j in O)
                        fp.append((A, T))
                    advs = [onestep(rows, phi, s, rests[k], *fp[k]) for k in range(len(rests))]
                    ivs = [interval_1(ad) for ad in advs]
                    if wi < C3_WORLDS:
                        # F4: one-step intervals against R-028's pairwise construction
                        for k in range(len(rests)):
                            nc['F4'] += 1
                            F['F4 pairwise = one-step'] &= interval_pair(fp, k) == ivs[k]
                    for b in (0, 1):
                        a = 1 - b
                        rb = rows[b][s]
                        Fb = [cycle(rb, s, phi, A, T) for A, T in fp]
                        gb = max(Fb)
                        optb = {k for k, v in enumerate(Fb) if v == gb}
                        multi_opt += len(optb) > 1
                        nc['F1'] += 1
                        F['F1'] &= optb == jm(fp, gb)
                        if wi < C2_WORLDS:
                            for k, rest in enumerate(rests):
                                Pfull = [rb if u == s else rows[rest[u]][u] for u in range(n)]
                                fit, pi = stationary_fit(Pfull, phi)
                                nc['C2'] += 1
                                A, T = fp[k]
                                C['C2'] &= fit == Fb[k] and pi[s] == 1 / (1 + sum(rb[j] * T[j] for j in O))
                        if wi < C3_WORLDS:
                            for k in range(len(rests)):
                                pts = [gb]
                                if ivs[k] != 'empty':
                                    for e in ivs[k]:
                                        if e is not None:
                                            pts += [e, e - EPS, e + EPS]
                                for P in pts:
                                    nc['C3'] += 1
                                    C['C3'] &= (k in jm(fp, P)) == inside(P, ivs[k])
                        lo, hi = union(ivs[k] for k in optb)
                        dx, do = deltas(x, gb, lo, hi)
                        # the sticky option: departures q, terms E_k and L_k, and the grid
                        ra = rows[a][s]
                        ha = ra[s]
                        Ha = ha / (1 - ha)
                        q = [Fr(0) if k == s else ra[k] / (1 - ha) for k in range(n)]
                        EL = [(fitmass(q, phi[s]) + sum(q[j] * A[j] for j in O), 1 + sum(q[j] * T[j] for j in O))
                              for A, T in fp]
                        gA0 = max(E / L for E, L in EL)
                        side_x_lo = x == 0          # the end on x's side is P_lo when x = 0
                        reach_o = (lo is not None and gA0 < lo) if x == 1 else (hi is not None and gA0 > hi)
                        do_act = do if reach_o else None
                        prev = None
                        for H in sorted(set(GRID) | {Ha}):
                            h = H / (1 + H)
                            row = [h if k == s else (1 - h) * q[k] for k in range(n)]
                            FA = [cycle(row, s, phi, A, T) for A, T in fp]
                            F['F3 form'] &= all(FA[k] == (H * x + E) / (H + L) for k, (E, L) in enumerate(EL))
                            gA = max(FA)
                            optA = {k for k, v in enumerate(FA) if v == gA}
                            nc['F1'] += 1
                            F['F1'] &= optA == jm(fp, gA)
                            if prev is not None:
                                F['F3 monotone'] &= (gA >= prev) if x == 1 else (gA <= prev)
                            prev = gA
                            F['F3 monotone'] &= (gA0 <= gA) if x == 1 else (gA <= gA0)
                            rp = not (optA & optb)
                            below, above = lo is not None and gA < lo, hi is not None and gA > hi
                            nc['F2'] += 1
                            F['F2'] &= rp == (below or above)
                            replan['grid rows'] += 1
                            if rp:
                                toward = below if side_x_lo else above
                                replan['toward' if toward else 'away'] += 1
                                if not toward:
                                    F['F5'] &= do_act is not None
                        # binding one-step switches at the finite ends
                        ends = {}
                        for side, e_ in (('hi', hi), ('lo', lo)):
                            if e_ is None:
                                continue
                            one = []
                            for k in optb:
                                if (ivs[k][1] if side == 'hi' else ivs[k][0]) != e_:
                                    continue
                                for _i, c, dT, Ti in advs[k]:
                                    if ((side == 'hi' and dT < 0) or (side == 'lo' and dT > 0)) and c / dT == e_:
                                        one.append((gb * dT - c, abs(dT), Ti))
                                # the displacers just past the end: no slower from every outside state and
                                # strictly faster from some at P_hi (reversed at P_lo), since W ties at the end
                                Tk = fp[k][1]
                                J = jm(fp, e_ + EPS if side == 'hi' else e_ - EPS)
                                F['F4 pairwise signs'] &= bool(J) and not (J & optb)
                                for k2 in J:
                                    T2 = fp[k2][1]
                                    if side == 'hi':
                                        F['F4 pairwise signs'] &= (all(T2[j] <= Tk[j] for j in O)
                                                                   and any(T2[j] < Tk[j] for j in O))
                                    else:
                                        F['F4 pairwise signs'] &= (all(T2[j] >= Tk[j] for j in O)
                                                                   and any(T2[j] > Tk[j] for j in O))
                            F['F4 distance'] &= bool(one) and all(o[0] >= 0 and o[0] / o[1] == abs(e_ - gb)
                                                                  for o in one)
                            ends[side] = min(one, key=lambda o: (o[1], o[2]))
                        sx, so = ('lo', 'hi') if side_x_lo else ('hi', 'lo')
                        units.append({'n': n, 'world': wi, 's': s, 'b': b, 'map': mi, 'x': x,
                                      'g_b': gb, 'P_lo': lo, 'P_hi': hi, 'delta_x': dx, 'delta_o': do,
                                      'delta_o_act': do_act, 'g_A0': gA0, 'n_opt_b': len(optb),
                                      'end_x': ends.get(sx) if dx is not None else None,
                                      'end_o': ends.get(so) if do is not None else None})
    C['C4'] = smoke or (sum(u['n'] == 4 for u in units) == 3200 and sum(u['n'] == 5 for u in units) == 4000)
    draw_sha = hashlib.sha256(','.join(map(str, log)).encode()).hexdigest()
    return {'C': C, 'F': F, 'nc': nc, 'units': units, 'replan': replan, 'multi_opt': multi_opt, 'draw_sha': draw_sha}


# ---------------------------------------------------------------- tallies
def nearer(units, key_o):
    t = {'x': 0, 'o': 0, 'eq': 0}
    for u in units:
        dx, do = u['delta_x'], u[key_o]
        t['x' if lt(dx, do) else ('o' if lt(do, dx) else 'eq')] += 1
    return t


def reach(units, key_o):
    t = {'both': 0, 'x only': 0, 'o only': 0, 'neither': 0}
    for u in units:
        fx, fo = u['delta_x'] is not None, u[key_o] is not None
        t[('both' if fo else 'x only') if fx else ('o only' if fo else 'neither')] += 1
    return t


def tail(units, key, lim):
    return sum(1 for u in units if u[key] is not None and u[key] < lim)


def decomp(units, key_d, key_e, lim=None):
    sel = [u[key_e] for u in units if u[key_d] is not None and (lim is None or u[key_d] < lim)]
    if not sel:
        return {'n': 0}
    return {'n': len(sel), 'gap': median([e[0] for e in sel]), 'dT': median([e[1] for e in sel]),
            'ghat': median([e[0] / e[2] for e in sel]), 'r': median([e[1] / e[2] for e in sel]),
            'zero gaps': sum(e[0] == 0 for e in sel)}


def fl(v):
    return 'none' if v is None else f'{float(v):.4f}'


def show_dec(d):
    if d['n'] == 0:
        return 'n = 0'
    return (f"n = {d['n']}: gap {fl(d['gap'])}, |dT| {fl(d['dT'])}, ghat {fl(d['ghat'])}, r {fl(d['r'])}, "
            f"zero gaps {d['zero gaps']}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--json')
    ap.add_argument('--smoke', action='store_true')
    args = ap.parse_args()
    res = run(smoke=args.smoke)
    print('R-029: the larger census (random 4- and 5-state worlds). Exact (Fractions); synthetic worlds only; no data.')
    print(f'python {sys.version.split()[0]}')
    print(f"Code checks: {res['C']} (C2 on {res['nc']['C2']} rests, C3 on {res['nc']['C3']} interval evaluations)")
    print(f"Forced-outcome checks: {res['F']} (F1 on {res['nc']['F1']} rows, F2 on {res['nc']['F2']}, "
          f"F4 on {res['nc']['F4']} rests)")
    if args.smoke:
        print('SMOKE (seed 1, two worlds per n; checks only; C4 not meaningful here)')
        return
    U = res['units']
    slices = {'all': U}
    for n in NS:
        for x in (0, 1):
            slices[f'n = {n}, x = {x}'] = [u for u in U if u['n'] == n and u['x'] == x]
    print(f"Units {len(U)}; x = 1 in {sum(u['x'] for u in U)}; |Opt_b| > 1 in {res['multi_opt']}; "
          f"draw sha256 {res['draw_sha'][:16]}")
    print(f"Re-planning on the grid: {res['replan']['toward']} across the end toward x, {res['replan']['away']} "
          f"across the end away, of {res['replan']['grid rows']} grid rows")
    print('\nNear tail (finite delta < 1/20): toward x / away (unit cap) / away (actual-holding cap)')
    for k, sl in slices.items():
        print(f"  {k} ({len(sl)} units): {tail(sl, 'delta_x', NEAR)} / {tail(sl, 'delta_o', NEAR)} / "
              f"{tail(sl, 'delta_o_act', NEAR)}")
    for lim in TAILS:
        print(f"  all, below {lim}: {tail(U, 'delta_x', lim)} / {tail(U, 'delta_o', lim)} / "
              f"{tail(U, 'delta_o_act', lim)}")
    for cap, key in (('unit cap', 'delta_o'), ('actual-holding cap', 'delta_o_act')):
        print(f'\nNearer end, {cap}: toward x / away / equal or neither')
        for k, sl in slices.items():
            t = nearer(sl, key)
            print(f"  {k}: {t['x']} / {t['o']} / {t['eq']}")
        print(f'  reachable ends, {cap}: {reach(U, key)}')
    mx = median([u['delta_x'] for u in U if u['delta_x'] is not None])
    mo = median([u['delta_o'] for u in U if u['delta_o'] is not None])
    ma = median([u['delta_o_act'] for u in U if u['delta_o_act'] is not None])
    print(f'\nMedian finite delta_x {fl(mx)}, delta_o {fl(mo)}, delta_o^act {fl(ma)}')
    print('\nOne-step split at the binding switch (medians): gap = -adv(g_b), |dT|, ghat = gap/T_i, r = |dT|/T_i')
    dec = {}
    for lab, kd, ke in (('toward', 'delta_x', 'end_x'), ('away, unit cap', 'delta_o', 'end_o'),
                        ('away, actual-holding cap', 'delta_o_act', 'end_o')):
        for sub, lim in (('all finite', None), ('near tail', NEAR)):
            d = decomp(U, kd, ke, lim)
            dec[(lab, sub)] = d
            print(f'  {lab}, {sub}: {show_dec(d)}')
    # predictions
    N1 = tail(U, 'delta_x', NEAR) > tail(U, 'delta_o', NEAR)
    N2 = all(tail(sl, 'delta_x', NEAR) > tail(sl, 'delta_o', NEAR) for k, sl in slices.items() if k != 'all')
    t3, t4 = nearer(U, 'delta_o'), nearer(U, 'delta_o_act')
    N3 = t3['o'] > (t3['x'] + t3['o']) / 2
    N4 = t4['x'] > (t4['x'] + t4['o']) / 2
    dtx, dto = dec[('toward', 'near tail')], dec[('away, unit cap', 'near tail')]
    evaluable = dtx['n'] >= MIN_TAIL and dto['n'] >= MIN_TAIL
    M1 = (dtx['ghat'] < dto['ghat']) if evaluable else None
    M2 = (dtx['dT'] > dto['dT']) if evaluable else None
    P = {'N1': N1, 'N2': N2, 'N3': N3, 'N4': N4, 'M1': M1, 'M2': M2}
    row = 1 if N1 and N2 else (2 if N1 else 3)
    print('\nPredictions: ' + ', '.join(f"{k} {'not evaluable' if v is None else ('held' if v else 'failed')}"
                                        for k, v in P.items()))
    print(f'Decision: row {row}')
    print('OVERALL code checks:', 'PASS' if all(res['C'].values()) else 'FAIL')
    print('Forced outcomes as derived:', 'ALL HOLD' if all(res['F'].values()) else 'NOT ALL')
    if args.json:
        def ue(u):
            d = {k: (fs(v) if isinstance(v, Fr) or v is None else v) for k, v in u.items()
                 if k not in ('end_x', 'end_o')}
            for k in ('end_x', 'end_o'):
                d[k] = None if u[k] is None else [str(v) for v in u[k]]
            return d
        out = {'entry': 'R-029', 'python': sys.version.split()[0], 'seed': SEED, 'draw_sha256': res['draw_sha'],
               'code_checks': res['C'], 'forced': res['F'], 'check_counts': res['nc'], 'replan': res['replan'],
               'multi_opt_b': res['multi_opt'], 'predictions': P, 'row': row,
               'tails': {k: {str(lim): [tail(sl, 'delta_x', lim), tail(sl, 'delta_o', lim),
                                        tail(sl, 'delta_o_act', lim)] for lim in TAILS} for k, sl in slices.items()},
               'nearer_unit': {k: nearer(sl, 'delta_o') for k, sl in slices.items()},
               'nearer_actual': {k: nearer(sl, 'delta_o_act') for k, sl in slices.items()},
               'reach_unit': reach(U, 'delta_o'), 'reach_actual': reach(U, 'delta_o_act'),
               'medians': {'delta_x': fs(mx), 'delta_o': fs(mo), 'delta_o_act': fs(ma)},
               'split': {f'{a} | {b}': {k: (fs(v) if isinstance(v, Fr) else v) for k, v in d.items()}
                         for (a, b), d in dec.items()},
               'units': [ue(u) for u in U]}
        with open(args.json, 'w') as fh:
            json.dump(out, fh, indent=0, sort_keys=True)
            fh.write('\n')


if __name__ == '__main__':
    main()
