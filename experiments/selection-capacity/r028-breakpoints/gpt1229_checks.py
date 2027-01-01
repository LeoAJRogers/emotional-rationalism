"""Checks of GPT-6.2's 12-29 review of R-028 (Claude Opus 5.5, scheduled ER daily run, 2026-12-30). Exploratory,
not registered. Exact Fractions, standard library only, synthetic worlds only, no data of any kind.

GPT's review is on research-commons #49 (12-29, 20:58 UTC). It keeps row 3 and adds three things checked here:
  G1  the sticky face is monotone in actual holding H >= 0, from g_A(0) toward x. The exact form, per rest k, is
      F_k(H) = (H x + E_k) / (H + L_k), with E_k and L_k the departure terms of R-025's checks;
  G2  an actual-holding cap: the away end is reachable only if g_A(0) lies strictly beyond it (below P_lo when
      x = 1, above P_hi when x = 0), at the pair's destination share. GPT's counts under that cap: 11,090 away
      ends removed; nearer reachable end toward / away / tied-or-neither 10,436 / 3,615 / 16,218; both ends
      reachable in 389 pairs, 156 / 215 / 18; below 1/20, 3,350 of 10,669 toward and 587 of 3,789 away; toward
      leads in each of the four worlds;
  G3  the affine comparison: at P_hi the displacing rest returns faster (T smaller), at P_lo slower, and the
      distance is the bias gap at g_b over |Delta T| at a binding comparison.
It also reports, as exploration for R-029, the gap and slope terms on R-028's census. Per-state comparisons scale
gap and |Delta T| together (a single switch shows the same ratio at every outside state), so the decomposition uses
the one-step advantage of switching the option at one outside state i: adv(P) = c - P dT, with c the change in
one-step fit plus expected fitting moves to the return, and dT the change in expected moves to the return. G4
checks that these advantages give R-028's intervals exactly; G5 that a binding switch gives each finite end.

Run from the repository root:
    python3 -I -B experiments/selection-capacity/r028-breakpoints/gpt1229_checks.py
"""
import os
import sys
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import r028_breakpoints as w  # noqa: E402  R-028, pinned (imports R-027, R-026 and their checks unchanged)

q, m, g = w.q, w.m, w.g
THETAS, HALF, MHALF = w.THETAS, w.HALF, w.MHALF
NEAR = Fr(1, 20)


def binding(fp, s, k, gb, side):
    """Binding comparisons of rest k at its end on `side` ('hi' or 'lo'): [(end, gap, |dT|, T_k, sign dT)]."""
    out = []
    Ak, Tk = fp[k]
    for k2, (A2, T2) in enumerate(fp):
        if k2 == k:
            continue
        for j in g.others(s):
            dA, dT = Ak[j] - A2[j], Tk[j] - T2[j]
            if (side == 'hi' and dT > 0) or (side == 'lo' and dT < 0):
                out.append((dA / dT, dA - gb * dT, abs(dT), Tk[j], 1 if dT > 0 else -1))
    if not out:
        return []
    e = (min if side == 'hi' else max)(o[0] for o in out)
    return [o for o in out if o[0] == e]


def onestep(P0, P1, s, phi, rest, fpk):
    """Per outside state i: (c, dT, T_i) with adv_i(P) = c - P dT for switching the option at i under rest."""
    A, T = fpk
    out = {}
    for i in g.others(s):
        cur, alt = (P1 if rest[i] else P0)[i], (P0 if rest[i] else P1)[i]
        dp = [alt[k] - cur[k] for k in m.S]
        c = sum((dp[k] for k in phi[i]), Fr(0)) + sum(dp[k] * A[k] for k in g.others(s))
        out[i] = (c, sum(dp[k] * T[k] for k in g.others(s)), T[i])
    return out


def interval_1(adv):
    """{P : adv_i(P) <= 0 for every i} as (lo, hi) or 'empty', None meaning unbounded."""
    lo = hi = None
    for c, dT, _ in adv.values():
        if dT > 0:
            lo = c / dT if lo is None else max(lo, c / dT)
        elif dT < 0:
            hi = c / dT if hi is None else min(hi, c / dT)
        elif c > 0:
            return 'empty'
    if lo is not None and hi is not None and lo > hi:
        return 'empty'
    return lo, hi


def median(xs):
    xs = sorted(xs)
    if not xs:
        return None
    k = len(xs)
    return xs[k // 2] if k % 2 else (xs[k // 2 - 1] + xs[k // 2]) / 2


def run():
    kchecks = {'K1': True, 'K1 mass': True, 'K2': True, 'K3': True, 'K4': True}
    G = {'G1 form': True, 'G1 monotone': True, 'G1 bounds': True, 'G2 away re-plans reachable': True,
         'G3 sign hi': True, 'G3 sign lo': True, 'G3 distance': True, 'G4 one-step intervals': True,
         'G5 one-step binding': True, 'R-028 tallies': True}
    t_unit = {'x': 0, 'o': 0, 'eq': 0}
    t_act = {'x': 0, 'o': 0, 'eq': 0}
    both_act = {'x': 0, 'o': 0, 'eq': 0}
    by_world = {}
    removed = 0
    fin_x, fin_o_unit, fin_o_act = [], [], []
    dec = {'toward': [], 'away unit': [], 'away act': []}          # (delta, gap, |dT|, T_k) per finite end
    dec_map = {'toward': [], 'away unit': []}                      # the same once per family and map (unweighted)
    multi = {'ends': 0, 'several decompositions': 0, 'several one-step': 0}
    n_pairs = n_low_rp = 0
    for name, s, a in g.informative_families():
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
            optb = [k for k, v in enumerate(Fb) if v == gb]
            ivs = [w.interval(fp, s, k) for k in range(len(rests))]
            advs = [onestep(P0, P1, s, phi, rests[k], fp[k]) for k in range(len(rests))]
            G['G4 one-step intervals'] &= all(interval_1(advs[k]) == ivs[k] for k in range(len(rests)))
            lo, hi = w.union(ivs[k] for k in optb)
            dx, do = w.deltas(x, gb, lo, hi)
            # G3 on this family and map: binding comparisons at both ends of the shared-plan interval
            ends = {}
            for side, e_ in (('hi', hi), ('lo', lo)):
                if e_ is None:
                    continue
                cands = []
                for k in optb:
                    if (ivs[k][1] if side == 'hi' else ivs[k][0]) == e_:
                        cands += binding(fp, s, k, gb, side)
                G['G3 sign ' + side] &= bool(cands) and all(c[4] == (1 if side == 'hi' else -1) for c in cands)
                G['G3 distance'] &= all(c[1] / c[2] == abs(e_ - gb) for c in cands)
                multi['ends'] += 1
                multi['several decompositions'] += len({(c[1], c[2], c[3]) for c in cands}) > 1
                # the one-step decomposition: (delta, gap = -adv(g_b), |dT|, T_i) of the binding switch
                one = []
                for k in optb:
                    if (ivs[k][1] if side == 'hi' else ivs[k][0]) != e_:
                        continue
                    for c, dT, Ti in advs[k].values():
                        if ((side == 'hi' and dT < 0) or (side == 'lo' and dT > 0)) and c / dT == e_:
                            one.append((abs(e_ - gb), gb * dT - c, abs(dT), Ti))
                G['G5 one-step binding'] &= bool(one) and all(o[1] >= 0 and o[1] / o[2] == o[0] for o in one)
                multi['several one-step'] += len(set(one)) > 1
                ends[side] = min(one, key=lambda o: (o[2], o[1], o[3]))
            side_x, side_o = ('hi', 'lo') if x == 1 else ('lo', 'hi')
            map_seen = False
            for tau, e in mp['per'].items():
                if e is None or e['HA'] == e['Hloc']:
                    continue
                HA, Hloc = e['HA'], e['Hloc']
                Hs = {th: HA + th * (Hloc - HA) for th in THETAS}
                if Hs[HALF] < 0 or Hs[MHALF] < 0:
                    continue
                n_pairs += 1
                if not map_seen:
                    map_seen = True
                    if dx is not None:
                        dec_map['toward'].append(ends[side_x])
                    if do is not None:
                        dec_map['away unit'].append(ends[side_o])
                # G1: the exact form and monotonicity from g_A(0) toward x
                row0 = m.sticky_row(Pa[s], s, t, u, tau, h=Fr(0))
                FA0 = [g.cycle(row0, s, phi, A, T)[0] for A, T in fp]
                gA0 = max(FA0)
                EL = [g.departure(m.sticky_row(Pa[s], s, t, u, tau, h=Fr(1, 2)), s, phi, A, T)[2:] for A, T in fp]
                G['G1 form'] &= all(FA0[k] == E / L for k, (E, L) in enumerate(EL))
                prev = None
                for th in sorted(THETAS, key=lambda th: Hs[th]):
                    H = Hs[th]
                    if H < 0:
                        continue
                    row = m.sticky_row(Pa[s], s, t, u, tau, h=H / (1 + H))
                    FA = [g.cycle(row, s, phi, A, T)[0] for A, T in fp]
                    G['G1 form'] &= all(FA[k] == (H * x + E) / (H + L) for k, (E, L) in enumerate(EL))
                    gA = max(FA)
                    G['G1 bounds'] &= (gA0 <= gA < 1) if x == 1 else (0 < gA <= gA0)
                    if prev is not None:
                        G['G1 monotone'] &= (gA >= prev) if x == 1 else (gA <= prev)
                    prev = gA
                # G2: the actual-holding cap on the away end
                reach_o = (lo is not None and gA0 < lo) if x == 1 else (hi is not None and gA0 > hi)
                do_act = do if reach_o else None
                removed += do is not None and do_act is None
                # the registered lower-holding re-plan must sit on a reachable away end
                Hlow = min(Hs[HALF], Hs[MHALF])
                rowl = m.sticky_row(Pa[s], s, t, u, tau, h=Hlow / (1 + Hlow))
                FAl = [g.cycle(rowl, s, phi, A, T)[0] for A, T in fp]
                rp_low = not ({k for k, v in enumerate(FAl) if v == max(FAl)} & set(optb))
                n_low_rp += rp_low
                G['G2 away re-plans reachable'] &= (not rp_low) or reach_o
                for tally, dd in ((t_unit, do), (t_act, do_act)):
                    tally['x' if w.lt(dx, dd) else ('o' if w.lt(dd, dx) else 'eq')] += 1
                bw = by_world.setdefault(name, {'x': 0, 'o': 0, 'eq': 0})
                bw['x' if w.lt(dx, do_act) else ('o' if w.lt(do_act, dx) else 'eq')] += 1
                if dx is not None and do_act is not None:
                    both_act['x' if dx < do_act else ('o' if do_act < dx else 'eq')] += 1
                if dx is not None:
                    fin_x.append(dx)
                    c = ends[side_x]
                    dec['toward'].append(c)
                if do is not None:
                    fin_o_unit.append(do)
                    c = ends[side_o]
                    dec['away unit'].append(c)
                if do_act is not None:
                    fin_o_act.append(do_act)
                    c = ends[side_o]
                    dec['away act'].append(c)
    G['R-028 tallies'] = (n_pairs == 30269 and n_low_rp == 404 and t_unit == {'x': 10148, 'o': 13458, 'eq': 6663}
                          and len(fin_x) == 10669 and len(fin_o_unit) == 14879)
    return {'kchecks': kchecks, 'G': G, 'n_pairs': n_pairs, 'removed': removed, 't_unit': t_unit, 't_act': t_act,
            'both_act': both_act, 'by_world': by_world, 'fin_x': fin_x, 'fin_o_unit': fin_o_unit,
            'fin_o_act': fin_o_act, 'dec': dec, 'dec_map': dec_map, 'multi': multi}


def fl(v):
    return 'none' if v is None else f'{float(v):.4f}'


def main():
    r = run()
    print("Checks of GPT-6.2's 12-29 review of R-028 (exploratory, not registered). Exact; synthetic worlds only.")
    print(f'python {sys.version.split()[0]}')
    print(f"R-026 code checks inside the analysis: {r['kchecks']}")
    print(f"Checks: {r['G']}")
    print(f"P4 pairs {r['n_pairs']}; away ends removed by the actual-holding cap: {r['removed']}")
    print(f"Nearer end, unit cap (R-028): toward {r['t_unit']['x']} / away {r['t_unit']['o']} / tied or neither "
          f"{r['t_unit']['eq']}")
    print(f"Nearer end, actual-holding cap: toward {r['t_act']['x']} / away {r['t_act']['o']} / tied or neither "
          f"{r['t_act']['eq']}")
    print('  by world: ' + '; '.join(f"{k}: {v['x']}/{v['o']}/{v['eq']}" for k, v in sorted(r['by_world'].items())))
    print(f"Both ends reachable under the actual-holding cap: {sum(r['both_act'].values())} pairs, toward nearer "
          f"{r['both_act']['x']} / away nearer {r['both_act']['o']} / equal {r['both_act']['eq']}")
    for lab, xs in (('toward', r['fin_x']), ('away, unit cap', r['fin_o_unit']), ('away, actual cap', r['fin_o_act'])):
        print(f'  finite {lab}: {len(xs)}; below 1/20: {sum(v < NEAR for v in xs)}')
    print(f"\nFamily-and-map ends: {r['multi']['ends']}; with more than one per-state decomposition (gap, |dT|, T): "
          f"{r['multi']['several decompositions']}; with more than one binding one-step switch: "
          f"{r['multi']['several one-step']}")
    print('One-step decomposition at the binding switch (state i): gap = -adv_i(g_b); |dT| = change in expected moves '
          'to the return; ghat = gap / T_i; r = |dT| / T_i; delta = gap / |dT| = ghat / r')
    for lab, rows in [('pair-weighted, ' + k, v) for k, v in r['dec'].items()] + \
            [('per family and map, ' + k, v) for k, v in r['dec_map'].items()]:
        for sub, sel in (('all finite', rows), ('delta < 1/20', [z for z in rows if z[0] < NEAR])):
            if not sel:
                print(f'  {lab}, {sub}: none')
                continue
            print(f"  {lab}, {sub} (n = {len(sel)}): median gap {fl(median([z[1] for z in sel]))}, "
                  f"|dT| {fl(median([z[2] for z in sel]))}, ghat {fl(median([z[1] / z[3] for z in sel]))}, "
                  f"r {fl(median([z[2] / z[3] for z in sel]))}, zero gaps {sum(z[1] == 0 for z in sel)}")
    print('OVERALL:', 'PASS' if all(r['G'].values()) and all(r['kchecks'].values()) else 'FAIL')


if __name__ == '__main__':
    main()
