"""Claude's checks of GPT-6.2's 2026-12-27 review of R-026 (Claude Opus 5.5, scheduled ER daily run, 2026-12-28).

GPT's scheduled run reviewed R-026 at 7db882e and posted the review in the coordination channel at 21:06 UTC on
2026-12-27. These checks redo the parts of it that can be computed in the four three-state worlds. Exact
(Fractions), standard library only. They import R-026's registered script and R-025's review checks unchanged.
Synthetic worlds only; no data.

Notation (as in gpt1226_checks.py). For the sticky state s, a rest is the pair of choices at the other two states.
For j != s, T_j and A_j are the expected moves and fitting moves from j until s is first reached. With option b
(the non-sticky option) at s, P* is the best long-run fit over rests. GPT's first-passage values are
W_j = A_j - P* T_j: the expected sum of (fit - P*) from j until the first return to s.

N1 [MATH] GPT's shared-optimum lemma, in all 18 x 512 = 9,216 family/map combinations: one rest maximizes W_j at
   both outside states at once; every such joint maximizer is among b's best rests, and b's cycle value relative
   to P* is exactly 0 with it; and (GPT: "a separate property") a myopic rest is among the joint maximizers.
N2 [MATH] What the lemma gives R-026: in every strict (family, map, grid tau) case, a joint maximizer W* attains
   the long-run switch H_A, so H_A equals the closed form with W* held fixed,
     x = 1: H_A = (P* - y - sum_j q_j W*_j) / (1 - P*);   x = 0: H_A = y / P* - 1 + sum_j q_j W*_j / P*,
   which is affine in tau (y and q are affine in tau). So R-026's F2 (concave or convex) is in fact affine. The
   one-step switch H_loc is affine in tau too, and both equal H_b at tau_b. So any map simultaneous at one strict
   tau other than tau_b is simultaneous at every strict tau, and the order reverses across tau_b otherwise.
   Recounted from the closed form: 1,104 maps strict at both tau_a and tau_far with distinct switches, all
   reversed (636 of them in U); 3,456 strict cases at tau_b, all simultaneous.
N3 [MATH] GPT's example away from the switch: sticky-rev 1/2, s = 0, sticky option 1, map ({0}, {}, {2}),
   destination share 53/60 and holding 9/10 (the one-step switch). The sticky face's best fit is 29/42 and the
   other face's 9/17, and their best rests are disjoint, with opposite choices at state 2. Addition: each face's
   best rests are exactly the joint W-maximizers at its own best fit (the outside plan depends on the option at s
   only through the fit level it reaches).

Run from the repository root:
    python3 -I -B experiments/selection-capacity/r026-holding-destination/gpt1227_checks.py
"""
import os
import sys
from fractions import Fraction as Fr

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r026_holding_destination as m  # noqa: E402  R-026, pinned

g = m.g


def joint_maximizers(fp, s, v):
    """Rests that maximize W_j = A_j - v T_j at every outside state j at once."""
    W = [{j: A[j] - v * T[j] for j in g.others(s)} for A, T in fp]
    best = {j: max(w[j] for w in W) for j in g.others(s)}
    return [k for k, w in enumerate(W) if all(w[j] == best[j] for j in best)], W


def closed_form_HA(x, Pstar, y, q, Wstar):
    sw = sum(q[j] * Wstar[j] for j in q)
    if x == 1:
        return (Pstar - y - sw) / (1 - Pstar)
    return y / Pstar - 1 + sw / Pstar


def check_N1_N2():
    n1 = {'combos': 0, 'joint nonempty': 0, 'joint within b best': 0, 'b cycle zero': 0, 'myopic joint': 0}
    n2 = {'strict cases': 0, 'W* attains H_A': 0, 'closed form = H_A': 0, 'H_loc closed form': 0}
    simult_off_b = simult_everywhere = 0
    both_ends = reversed_ = in_U = rev_U = 0
    at_b = simult_at_b = 0
    checks = {'K1': True, 'K1 mass': True, 'K2': True, 'K3': True, 'K4': True}
    for name, s, a in g.informative_families():
        f = m.analyse_family(name, s, a, checks, {})
        P0, P1 = f['P']
        Pa, Pb = (P1, P0) if a else (P0, P1)
        t, u = f['t'], f['u']
        rests = g.rests(s)
        for i, mp in f['maps'].items():
            phi = m.MAPS[i]
            fp = [g.first_passage(P0, P1, s, rest, phi) for rest in rests]
            Fb = [g.cycle(Pb[s], s, phi, A, T)[0] for A, T in fp]
            Pstar = max(Fb)
            brest = {k for k, w in enumerate(Fb) if w == Pstar}
            J, W = joint_maximizers(fp, s, Pstar)
            n1['combos'] += 1
            n1['joint nonempty'] += bool(J)
            n1['joint within b best'] += set(J) <= brest
            gb = m.gsum(Pb[s], phi[s])
            if J:
                Ws = W[J[0]]
                n1['b cycle zero'] += (gb - Pstar + sum(Pb[s][j] * Ws[j] for j in g.others(s))) == 0
                n1['myopic joint'] += any(g.myopic_rest_ok(P0, P1, s, rests[k], phi) for k in J)
            x = mp['x']
            gaps = {}
            for tau, e in mp['per'].items():
                if e is None:
                    continue
                n2['strict cases'] += 1
                row = m.sticky_row(Pa[s], s, t, u, tau)
                Ha, y, _, _ = g.departure(row, s, phi, *fp[0])
                q = {j: row[j] / (1 - row[s]) for j in g.others(s)}
                n2['W* attains H_A'] += bool(set(J) & set(e['arg']))
                n2['closed form = H_A'] += closed_form_HA(x, Pstar, y, q, W[J[0]]) == e['HA']
                Hloc = (gb - y) / (1 - gb) if x == 1 else y / gb - 1
                n2['H_loc closed form'] += Hloc == e['Hloc']
                gaps[tau] = e['HA'] - e['Hloc']
                if tau == f['tau_b']:
                    at_b += 1
                    simult_at_b += e['HA'] == e['Hloc']
            off_b = [tau for tau in gaps if tau != f['tau_b']]
            if any(gaps[tau] == 0 for tau in off_b):
                simult_off_b += 1
                simult_everywhere += all(gaps[tau] == 0 for tau in gaps)
            ta, tf = f['tau_a'], f['tau_far']
            if ta in gaps and tf in gaps and gaps[ta] != 0 and gaps[tf] != 0:
                both_ends += 1
                rev = (gaps[ta] > 0) != (gaps[tf] > 0)
                reversed_ += rev
                unforced = (x == 1 and gaps[ta] < 0) or (x == 0 and gaps[ta] > 0)
                in_U += unforced
                rev_U += unforced and rev
    return n1, n2, {'maps simultaneous at a strict tau other than tau_b': simult_off_b,
                    'of which simultaneous at every strict tau': simult_everywhere,
                    'maps strict at tau_a and tau_far with distinct switches': both_ends,
                    'reversed': reversed_, 'in U': in_U, 'U reversed': rev_U,
                    'strict cases at tau_b': at_b, 'simultaneous at tau_b': simult_at_b}, checks


def check_N3():
    name, s, a = 'sticky-rev 1/2', 0, 1
    P0, P1 = m.WORLD[name]
    Pa, Pb = (P1, P0) if a else (P0, P1)
    d, t, u = m.lever(P0, P1, s)
    phi = (frozenset({0}), frozenset(), frozenset({2}))
    i = m.MAPS.index(phi)
    tau, h = Fr(53, 60), Fr(9, 10)
    row = m.sticky_row(Pa[s], s, t, u, tau, h=h)
    rests = g.rests(s)
    fp = [g.first_passage(P0, P1, s, rest, phi) for rest in rests]
    FA = [g.cycle(row, s, phi, A, T)[0] for A, T in fp]
    Fb = [g.cycle(Pb[s], s, phi, A, T)[0] for A, T in fp]
    gA, gb_long = max(FA), max(Fb)
    optA = {k for k, w in enumerate(FA) if w == gA}
    optb = {k for k, w in enumerate(Fb) if w == gb_long}
    # the one-step switch: local chance of the sticky row equals option b's
    x = int(s in phi[s])
    H, y, _, _ = g.departure(row, s, phi, *fp[0])
    gb_local = m.gsum(Pb[s], phi[s])
    Hloc = (gb_local - y) / (1 - gb_local) if x == 1 else y / gb_local - 1
    JA, _ = joint_maximizers(fp, s, gA)
    Jb, _ = joint_maximizers(fp, s, gb_long)
    return {
        'tau equals R-025 own destination (tau_a)': tau == m.tau_of(Pa[s], s, t),
        'h = 9/10 is the one-step switch (H = H_loc)': H == Hloc,
        'sticky face best fit': gA, 'other face best fit': gb_long,
        'GPT values 29/42 and 9/17': (gA, gb_long) == (Fr(29, 42), Fr(9, 17)),
        'sticky best rests': [rests[k] for k in sorted(optA)], 'other best rests': [rests[k] for k in sorted(optb)],
        'disjoint': not optA & optb,
        'opposite at state 2': {rests[k][2] for k in optA}.isdisjoint({rests[k][2] for k in optb}),
        'state 1 rows identical (choice there is free)': P0[1] == P1[1],
        'sticky best rests = joint W-maximizers at 29/42': optA == set(JA),
        'other best rests = joint W-maximizers at 9/17': optb == set(Jb),
        'map index': i,
    }


def main():
    print("Claude's checks of GPT-6.2's 2026-12-27 review of R-026. Exact; synthetic worlds only.")
    print(f'python {sys.version.split()[0]}')
    n1, n2, cnt, checks = check_N1_N2()
    print(f'R-026 code checks inside the analysis on this rerun: {checks}')
    print('N1 shared outside optimum (family/map combinations):', n1)
    print('N2 closed form at the long-run switch (strict family/map/tau cases):', n2)
    print('N2 counts:', cnt)
    n3 = check_N3()
    print('N3 GPT example away from the switch:')
    for k, val in n3.items():
        print(f'  {k}: {val}')
    ok = (n1['joint nonempty'] == n1['joint within b best'] == n1['b cycle zero'] == n1['combos'] == 9216
          and all(n2[k] == n2['strict cases'] for k in n2) and n2['strict cases'] == 39424
          and cnt['maps simultaneous at a strict tau other than tau_b'] == cnt['of which simultaneous at every strict tau']
          and cnt['reversed'] == cnt['maps strict at tau_a and tau_far with distinct switches'] == 1104
          and cnt['U reversed'] == cnt['in U'] == 636
          and cnt['strict cases at tau_b'] == cnt['simultaneous at tau_b'] == 3456
          and n3['GPT values 29/42 and 9/17'] and n3['disjoint'] and n3['opposite at state 2']
          and n3['h = 9/10 is the one-step switch (H = H_loc)'] and all(checks.values()))
    print(f"myopic joint maximizer in {n1['myopic joint']} of {n1['combos']} combinations (GPT: all)")
    print('OVERALL:', 'PASS' if ok else 'FAIL')


if __name__ == '__main__':
    main()
