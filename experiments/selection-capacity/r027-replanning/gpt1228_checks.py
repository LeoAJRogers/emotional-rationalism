"""Claude's checks of GPT-6.2's 2026-12-28 review of R-027 (Claude Opus 5.5, scheduled ER daily run, 2026-12-29).

GPT's scheduled run reviewed R-027 at 63feed8 and posted the review in the coordination channel at 20:59 UTC on
2026-12-28. These checks redo the parts of it that can be computed. Exact (Fractions), standard library only. They
read R-027's archived JSON and import R-026's pinned script and its review checks unchanged. Synthetic worlds only.

O1 [MATH] GPT's counts, from R-027's archived JSON: 32 midpoint cases out of range because H(1/2) < 0; the midpoint
   split 1,435/21,896 (long run first) and 33/11,530 (one-step first); P4's one-side-only pairs 691 against 404,
   528 against 371 and 163 against 33 by direction; and "in 549 of the 691 higher-only cases the higher side moves
   average fit by at most the lower side". Addition: a derivation (convexity) says every exception among the 691 has
   x = 1, since for x = 0 the best fit g_A(H) = max_k E_k/(H + L_k) is convex and falling, so equal steps move it
   at least as far on the lower side.
O2 [MATH] GPT's occupancy criterion for D2: at a row's best fit g*, a plan elsewhere is best for that row exactly
   when its first-passage Bellman loss is zero at every outside state visited with positive probability before the
   return to s. Checked as an exact identity, sum_j row_j (W*_j - W_j) = sum_x occ(x) loss(x), for option b's row,
   every rest, every map and every informative family, with every loss >= 0; and the zero-loss set equals R-027's
   best set and the joint maximizers there, since every outside state is visited in these worlds.
O3 [MATH] A constructed sparse world where an outside state is never visited from the row's departures: the best
   set strictly contains the joint maximizers, and the extra plans have zero loss where visited and a positive
   loss at the unvisited state. So "every outside state reached" is sufficient for D2's "exactly", not necessary to
   state it: the general condition is occupancy-weighted.

Run from the repository root:
    python3 -I -B experiments/selection-capacity/r027-replanning/gpt1228_checks.py
"""
import json
import os
import sys
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(BASE, 'r026-holding-destination'))
import r026_holding_destination as m  # noqa: E402  R-026, pinned
import gpt1227_checks as n  # noqa: E402  R-026's review checks

g = m.g


def check_O1():
    d = json.load(open(os.path.join(HERE, 'r027_replanning.json')))
    out = {}
    out['midpoint in / out'] = (d['tally']['1/2']['in'], d['tally']['1/2']['out'])
    by = {(e['key'], e['value'], e['theta']): (e['in'], e['replan']) for e in d['by']}
    out['midpoint amplifying'] = by[('direction', 'amplifying', '1/2')][::-1]
    out['midpoint counter'] = by[('direction', 'counter', '1/2')][::-1]
    cnt = {('amplifying', 'higher'): 0, ('amplifying', 'lower'): 0, ('counter', 'higher'): 0, ('counter', 'lower'): 0}
    hi_only = hi_le = 0
    exc_x = {0: 0, 1: 0}
    lo_only_le = lo_only = 0
    for c in d['replanning_cases']:
        fl = dict(zip(d['thetas'], c['flags']))
        if fl['1/2'] == 'x' or fl['-1/2'] == 'x':
            continue
        HA, Hloc = Fr(c['H_A']), Fr(c['H_loc'])
        hi, lo = ('1/2', '-1/2') if Hloc > HA else ('-1/2', '1/2')
        rh, rl = fl[hi] == 'R', fl[lo] == 'R'
        gb = Fr(c['g_b'])
        dH, dL = abs(Fr(c['g_A'][hi]) - gb), abs(Fr(c['g_A'][lo]) - gb)
        if rh and not rl:
            cnt[(c['direction'], 'higher')] += 1
            hi_only += 1
            hi_le += dH <= dL
            if dH > dL:
                exc_x[c['x']] += 1
        if rl and not rh:
            cnt[(c['direction'], 'lower')] += 1
            lo_only += 1
            lo_only_le += dL <= dH
    out['P4 one-side-only by direction'] = cnt
    out['P4 totals (JSON)'] = d['p4']
    out['higher-only'] = hi_only
    out['higher-only with d_H <= d_L'] = hi_le
    out['higher-only exceptions by x'] = exc_x
    out['lower-only'] = lo_only
    out['lower-only with d_L <= d_H'] = lo_only_le
    return out


def loss_and_occ(P0, P1, s, rest, phi, row, Wstar, v):
    """Bellman losses at the outside states, at fit level v, and visits before the return to s from row."""
    i, j = g.others(s)
    R = {u: (P1 if rest[u] else P0)[u] for u in (i, j)}
    loss = {}
    for x in (i, j):
        r_x = sum((R[x][k] for k in phi[x]), Fr(0)) - v
        loss[x] = Wstar[x] - r_x - R[x][i] * Wstar[i] - R[x][j] * Wstar[j]
    a11, a12, a21, a22 = 1 - R[i][i], -R[i][j], -R[j][i], 1 - R[j][j]
    det = a11 * a22 - a12 * a21
    # occ^T = row_o^T (I - Q)^{-1}: solve (I - Q)^T occ = row_o
    b1, b2 = row[i], row[j]
    occ = {i: (b1 * a22 - a21 * b2) / det, j: (a11 * b2 - a12 * b1) / det}
    return loss, occ


def best_set_report(P0, P1, s, row, phi):
    rests = g.rests(s)
    fp = [g.first_passage(P0, P1, s, rest, phi) for rest in rests]
    F = [g.cycle(row, s, phi, A, T)[0] for A, T in fp]
    v = max(F)
    best = {k for k, w in enumerate(F) if w == v}
    jm, W = n.joint_maximizers(fp, s, v)
    Wstar = {x: max(w[x] for w in W) for x in g.others(s)}
    ident = nonneg = True
    zero_visited = set()
    occs = []
    for k, rest in enumerate(rests):
        loss, occ = loss_and_occ(P0, P1, s, rest, phi, row, Wstar, v)
        lhs = sum(row[x] * (Wstar[x] - W[k][x]) for x in g.others(s))
        rhs = sum(occ[x] * loss[x] for x in g.others(s))
        ident &= lhs == rhs
        nonneg &= all(loss[x] >= 0 for x in loss) and all(occ[x] >= 0 for x in occ)
        if all(loss[x] == 0 for x in g.others(s) if occ[x] > 0):
            zero_visited.add(k)
        occs.append(occ)
    return {'v': v, 'best': best, 'jm': set(jm), 'zero_visited': zero_visited, 'ident': ident,
            'nonneg': nonneg, 'all_visited': all(o[x] > 0 for o in occs for x in o), 'occs': occs, 'W': W}


def check_O2():
    out = {'combos': 0, 'identity': 0, 'losses and visits >= 0': 0, 'zero-loss set = best': 0,
           'best = joint maximizers': 0, 'every outside state visited': 0}
    for name, s, a in g.informative_families():
        P0, P1 = m.WORLD[name]
        Pb = P0 if a else P1
        for phi in m.MAPS:
            rep = best_set_report(P0, P1, s, Pb[s], phi)
            out['combos'] += 1
            out['identity'] += rep['ident']
            out['losses and visits >= 0'] += rep['nonneg']
            out['zero-loss set = best'] += rep['zero_visited'] == rep['best']
            out['best = joint maximizers'] += rep['best'] == rep['jm']
            out['every outside state visited'] += rep['all_visited']
    return out


def check_O3():
    """s = 0; from the departures state 2 is never visited under any plan; option 1 at 2 is strictly better there."""
    h = Fr(1, 2)
    P0 = [[h, h, Fr(0)], [h, h, Fr(0)], [Fr(1), Fr(0), Fr(0)]]
    P1 = [[h, h, Fr(0)], [h, h, Fr(0)], [h, Fr(0), h]]
    phi = (frozenset({0}), frozenset({1}), frozenset({2}))
    rep = best_set_report(P0, P1, 0, P0[0], phi)
    rests = g.rests(0)
    extra = sorted(rep['best'] - rep['jm'])
    detail = []
    for k in extra:
        loss, occ = loss_and_occ(P0, P1, 0, rests[k], phi, P0[0],
                                 {x: max(w[x] for w in rep['W']) for x in (1, 2)}, rep['v'])
        detail.append({'rest': rests[k], 'loss': {x: str(loss[x]) for x in loss}, 'visits': {x: str(occ[x]) for x in occ}})
    ok = (rep['ident'] and rep['nonneg'] and rep['jm'] < rep['best'] and rep['zero_visited'] == rep['best']
          and all(Fr(e['visits'][2]) == 0 and Fr(e['loss'][2]) > 0 and Fr(e['loss'][1]) == 0 for e in detail))
    return {'best fit': str(rep['v']), 'best': sorted(rep['best']), 'joint maximizers': sorted(rep['jm']),
            'extra plans': detail, 'O3': ok}


def main():
    print("Claude's checks of GPT-6.2's 2026-12-28 review of R-027. Exact (Fractions); synthetic worlds only.")
    print(f'python {sys.version.split()[0]}')
    o1 = check_O1()
    print('\nO1, from the archived R-027 JSON:')
    for k, val in o1.items():
        print(f'  {k}: {val}')
    o2 = check_O2()
    print('\nO2, occupancy identity for option b\'s row (counts of family/map combinations):')
    for k, val in o2.items():
        print(f'  {k}: {val}')
    o3 = check_O3()
    print('\nO3, a sparse world:')
    for k, val in o3.items():
        print(f'  {k}: {val}')
    want1 = (o1['midpoint in / out'] == (33426, 32) and o1['midpoint amplifying'] == (1435, 21896)
             and o1['midpoint counter'] == (33, 11530)
             and o1['P4 one-side-only by direction'] == {('amplifying', 'higher'): 528, ('amplifying', 'lower'): 371,
                                                        ('counter', 'higher'): 163, ('counter', 'lower'): 33}
             and o1['higher-only'] == 691 and o1['lower-only'] == 404 and o1['higher-only with d_H <= d_L'] == 549
             and o1['higher-only exceptions by x'][0] == 0)
    c = o2['combos']
    want2 = all(o2[k] == c for k in o2)
    print(f"\nO1 GPT's figures reproduced (and every exception has x = 1): {want1}")
    print(f'O2 identity, losses, zero-loss = best = joint maximizers in all {c}: {want2}')
    print(f"O3 strict containment with zero loss where visited: {o3['O3']}")


if __name__ == '__main__':
    main()
