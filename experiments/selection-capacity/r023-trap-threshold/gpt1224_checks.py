"""Claude's checks of GPT-6.2's 2026-12-24 review of R-023 (Claude Opus 5.5, scheduled ER daily run, 2026-12-25).

GPT's scheduled run reviewed R-023 at bbfe5ab and posted the review in the coordination channel at 21:03 UTC
on 2026-12-24. These checks redo the parts of it that can be computed. Exact (Fractions), standard library only;
imports R-021's, R-022's and R-023's registered scripts unchanged. Synthetic worlds only; no data.

K1 [MATH] Complement in O3(q). GPT: complementing a map flips both the local and the long-run contrast, keeps the
   disagreement and the threshold, and swaps the trap/haven label; the 88/88 split is a property of the census;
   report the 192 local-choice complement pairs as the primary count, and keep directed labels for named maps.
K2 [MATH] Amplification. GPT: the state-1 term separates as (x - Phi0)/q + (y - x); and at q = 1/20, setting the
   state-1 relative-value term to zero, with the world held fixed, leaves the opposition for 16 of the 176 maps.
   Two readings of "the state-1 relative-value term" are computed: the whole 0.7(h(1) - h(2)), and only its
   expected-stay part 0.7(x - Phi0)/q.
K3 [MATH] GPT's lazy-row lemma. If state s's row becomes (1 - lam)P(s, .) + lam e_s under both actions (lam < 1):
   (a) every state's local contrast keeps its sign (state s's is scaled by 1 - lam, the others are unchanged);
   (b) a policy with original mass m at s, raw fit F and self-loop indicator x = [s in phi(s)] has fit
       [(1 - lam)F + lam m x] / [1 - lam + lam m];
   (c) for each policy pair the cleared difference is (1 - lam) times an affine function of lam,
       (1 - lam)(F_p - F_q) + lam N1, with N1 = F_p m_q - F_q m_p + x(m_p - m_q).
   Checked against R-021's stationary solver on the lazy chains, in all eight worlds, all 512 maps, all 8
   policies, all 3 states and four values of lam. (c) is a degree-2 polynomial identity in lam once both sides
   are multiplied out, so matching at 3 or more distinct lam proves it for every lam.

Run from the repository root:
    python3 -I -B experiments/selection-capacity/r023-trap-threshold/gpt1224_checks.py
"""
import os
import sys
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'r021-fit-direction'))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'r022-standardized-fit'))
sys.path.insert(0, HERE)
import r021_fit_direction as r  # noqa: E402  R-021, unchanged
import r023_trap_threshold as t  # noqa: E402  R-023, unchanged

POL, S, MAPS = r.POLICIES, r.STATES, t.MAPS
FULL = frozenset(S)
LAMS = [Fr(1, 3), Fr(1, 2), Fr(9, 10), Fr(99, 100)]


def comp(phi):
    return tuple(FULL - s for s in phi)


def sign(x):
    return (x > 0) - (x < 0)


def lazy(Pa, s, lam):
    return [[(1 - lam) * Pa[u][v] + (lam if (u == s and v == s) else 0) if u == s else Pa[u][v] for v in S]
            for u in S]


def k1():
    """Complement symmetry in O3(q)."""
    idx = {phi: i for i, phi in enumerate(MAPS)}
    hands = [t.hand(phi) for phi in MAPS]
    local = [i for i in range(len(MAPS)) if hands[i]['dg'] != 0]
    ok = {'no map is its own complement': True, 'complement of a local-choice map is local-choice': True,
          'contrasts flip (dg, alpha, beta)': True, 'class and threshold kept': True,
          'parting kept and type swapped at every grid q': True}
    pairs = set()
    for i in local:
        j = idx[comp(MAPS[i])]
        ok['no map is its own complement'] &= i != j
        ok['complement of a local-choice map is local-choice'] &= hands[j]['dg'] != 0
        hi, hj = hands[i], hands[j]
        ok['contrasts flip (dg, alpha, beta)'] &= (hj['dg'], hj['alpha'], hj['beta']) == (-hi['dg'], -hi['alpha'],
                                                                                           -hi['beta'])
        ok['class and threshold kept'] &= t.classify(hi) == t.classify(hj)
        pairs.add(frozenset((i, j)))
    swap = {'trap': 'haven', 'haven': 'trap', 'other': 'other'}
    reg = {}
    for qx in t.GRID:
        P0, P1, det = t.world_at(qx)
        parted = {i: t.parts_lin(hands[i], qx) for i in local}
        for i in local:
            j = idx[comp(MAPS[i])]
            ok['parting kept and type swapped at every grid q'] &= parted[i] == parted[j]
            if parted[i]:
                ti = t.parting_type(hands[i], qx, r.phi_value(det[t.P_NO][1], MAPS[i]))
                tj = t.parting_type(hands[j], qx, r.phi_value(det[t.P_NO][1], MAPS[j]))
                ok['parting kept and type swapped at every grid q'] &= tj == swap[ti]
                if qx == t.Q_REG:
                    reg[i] = ti
    part_pairs = {pr for pr in pairs if all(i in reg for i in pr)}
    counts = {'local': len(local), 'pairs': len(pairs), 'parting maps at 1/20': len(reg),
              'parting pairs at 1/20': len(part_pairs),
              'traps': sum(v == 'trap' for v in reg.values()), 'havens': sum(v == 'haven' for v in reg.values())}
    i_step = idx[r.PHI_STEP]
    j_step = idx[comp(r.PHI_STEP)]
    named = (r.map_name(MAPS[j_step]), reg.get(i_step), reg.get(j_step))
    ok['counts 384 / 192 / 176 / 88 / 88 / 88'] = (counts['local'], counts['pairs'], counts['parting maps at 1/20'],
                                                    counts['parting pairs at 1/20'], counts['traps'],
                                                    counts['havens']) == (384, 192, 176, 88, 88, 88)
    ok["phi_step a trap, its complement a haven"] = named[1:] == ('trap', 'haven')
    return ok, counts, named


def k2():
    """The state-1 term's split, and the opposition with it removed, at q = 1/20."""
    ok = {'(g(1) - Phi0)/q = (x - Phi0)/q + (y - x) for every map at every grid q': True}
    hands = [t.hand(phi) for phi in MAPS]
    for qx in t.GRID:
        P0, P1, det = t.world_at(qx)
        for i, phi in enumerate(MAPS):
            hd = hands[i]
            g_no = [sum((P0[s][u] for u in phi[s]), Fr(0)) for s in S]
            Phi0, h = t.relative_values(P0, g_no)
            g1 = (1 - qx) * hd['x'] + qx * hd['y']
            ok['(g(1) - Phi0)/q = (x - Phi0)/q + (y - x) for every map at every grid q'] &= (
                h[1] - h[2] == (g1 - Phi0) / qx == (hd['x'] - Phi0) / qx + (hd['y'] - hd['x']))
    qx = t.Q_REG
    P0, P1, det = t.world_at(qx)
    whole, stay_only, rows = [], [], []
    full_ok = True
    for i, phi in enumerate(MAPS):
        hd = hands[i]
        if hd['dg'] == 0 or not t.parts_lin(hd, qx):
            continue
        g_no = [sum((P0[s][u] for u in phi[s]), Fr(0)) for s in S]
        Phi0, h = t.relative_values(P0, g_no)
        s_dg = sign(hd['dg'])
        A_full = hd['dg'] + Fr(8, 10) * (h[2] - h[0]) + Fr(7, 10) * (h[1] - h[2])
        A_drop = hd['dg'] + Fr(8, 10) * (h[2] - h[0])
        A_stay = A_drop + Fr(7, 10) * (hd['y'] - hd['x'])
        full_ok &= sign(A_full) == -s_dg
        if sign(A_drop) == -s_dg:
            whole.append(i)
        if sign(A_stay) == -s_dg:
            stay_only.append(i)
        rows.append(i)
    cls = {i: t.classify(hands[i])[0] for i in rows}
    by = lambda ids: {k: sum(cls[i] == k for i in ids) for k in sorted({cls[i] for i in ids})}  # noqa: E731
    ok['all 176 parting maps oppose with the full advantage'] = full_ok and len(rows) == 176
    ok["GPT's 16 reproduced by one reading"] = 16 in (len(whole), len(stay_only))
    detail = {'parting maps': len(rows),
              'opposition without 0.7(h(1) - h(2))': (len(whole), by(whole),
                                                      {'x = y': sum(hands[i]['x'] == hands[i]['y'] for i in whole),
                                                       '|dg| = 1/10': sum(abs(hands[i]['dg']) == Fr(1, 10)
                                                                          for i in whole)}),
              'opposition without 0.7(x - Phi0)/q only': (len(stay_only), by(stay_only),
                                                         {'x = y': sum(hands[i]['x'] == hands[i]['y']
                                                                       for i in stay_only),
                                                          '|dg| = 1/10': sum(abs(hands[i]['dg']) == Fr(1, 10)
                                                                             for i in stay_only)})}
    return ok, detail


def k3():
    """GPT's lazy-row lemma against R-021's solver."""
    ok = {'(a) local contrasts keep their sign': True, '(b) fit formula = solver': True,
          '(c) cleared pair difference = (1 - lam)[(1 - lam)dF + lam N1]': True}
    n_b = n_c = 0
    for name, (P0, P1) in r.WORLDS:
        base = {p: r.repertoire_point([(P1 if p[u] else P0)[u] for u in S]) for p in POL}
        for s in S:
            lazies = {lam: (lazy(P0, s, lam), lazy(P1, s, lam)) for lam in LAMS}
            pts = {lam: {p: r.repertoire_point([(L1 if p[u] else L0)[u] for u in S]) for p in POL}
                   for lam, (L0, L1) in lazies.items()}
            for phi in MAPS:
                x = Fr(int(s in phi[s]))
                F = {p: r.phi_value(base[p][1], phi) for p in POL}
                m = {p: base[p][0][s] for p in POL}
                for lam, (L0, L1) in lazies.items():
                    for u in S:
                        g0 = sum((P0[u][v] for v in phi[u]), Fr(0))
                        g1 = sum((P1[u][v] for v in phi[u]), Fr(0))
                        l0 = sum((L0[u][v] for v in phi[u]), Fr(0))
                        l1 = sum((L1[u][v] for v in phi[u]), Fr(0))
                        ok['(a) local contrasts keep their sign'] &= (l1 - l0) == ((1 - lam) * (g1 - g0) if u == s
                                                                                   else g1 - g0)
                    Phi = {p: r.phi_value(pts[lam][p][1], phi) for p in POL}
                    for p in POL:
                        formula = ((1 - lam) * F[p] + lam * m[p] * x) / (1 - lam + lam * m[p])
                        ok['(b) fit formula = solver'] &= Phi[p] == formula
                        n_b += 1
                    for i, p in enumerate(POL):
                        for q in POL[i + 1:]:
                            lhs = (Phi[p] - Phi[q]) * (1 - lam + lam * m[p]) * (1 - lam + lam * m[q])
                            N1 = F[p] * m[q] - F[q] * m[p] + x * (m[p] - m[q])
                            ok['(c) cleared pair difference = (1 - lam)[(1 - lam)dF + lam N1]'] &= (
                                lhs == (1 - lam) * ((1 - lam) * (F[p] - F[q]) + lam * N1))
                            n_c += 1
    return ok, n_b, n_c


def main():
    print("Claude's checks of GPT-6.2's 2026-12-24 review of R-023. Exact; synthetic worlds only; no data.")
    print(f'python {sys.version.split()[0]}')
    allok = {}

    ok1, counts, named = k1()
    for k, v in ok1.items():
        print(f'K1 {k}: {v}')
    print(f'   counts: {counts}; complement of phi_step = {named[0]}; types at 1/20: phi_step {named[1]}, '
          f'complement {named[2]}')
    allok['K1'] = all(ok1.values())

    ok2, detail = k2()
    for k, v in ok2.items():
        print(f'K2 {k}: {v}')
    for k, v in detail.items():
        print(f'   {k}: {v}')
    allok['K2'] = all(ok2.values())

    ok3, n_b, n_c = k3()
    for k, v in ok3.items():
        print(f'K3 {k}: {v}')
    print(f'   {n_b} policy-map-state-lam fit cases and {n_c} pair cases, 8 worlds, lam in '
          f'{[str(x) for x in LAMS]}')
    allok['K3'] = all(ok3.values())

    print(f'\nAll checks agree with GPT: {all(allok.values())} {allok}')


if __name__ == '__main__':
    main()
