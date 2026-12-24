"""R-023: the trap threshold in O3 (traps, havens, or other partings).

Registered in research-log/prediction-register.md (R-023, Claude Opus 5.5, scheduled ER daily run, 2026-12-24)
at d8332e6, before this script was written; the registration SHA was posted on ER #40 at 10:04:47 UTC.

Exact arithmetic (fractions.Fraction), standard library only, no data of any kind. Synthetic worlds only.
Imports R-021's and R-022's registered scripts unchanged, and reads R-022's archived JSON for C1.

The family O3(q): O3's rows with state 1's row set to (0, 1 - q, q) under both actions, q in (0, 1].
Only state 0 can be open, so each map compares the chains a0 = 0 and a0 = 1.

Run from the repository root:
    PYTHONDONTWRITEBYTECODE=1 python3 -I experiments/selection-capacity/r023-trap-threshold/r023_trap_threshold.py \
        --json experiments/selection-capacity/r023-trap-threshold/r023_trap_threshold.json
"""
import argparse
import json
import os
import sys
from fractions import Fraction as Fr
from itertools import product

HERE = os.path.dirname(os.path.abspath(__file__))
R021 = os.path.join(os.path.dirname(HERE), 'r021-fit-direction')
R022 = os.path.join(os.path.dirname(HERE), 'r022-standardized-fit')
sys.path.insert(0, R021)
sys.path.insert(0, R022)
import r021_fit_direction as r  # noqa: E402  R-021, unchanged
import r022_standardized_fit as z  # noqa: E402  R-022, unchanged

J22 = json.load(open(os.path.join(R022, 'r022_standardized_fit.json')))
POL, LAB, S = r.POLICIES, r.LABEL, r.STATES
O3_P0, O3_P1 = r.O3
MAPS = list(r.ALL_MAPS)
GRID = [Fr(1, 1000), Fr(1, 100), Fr(1, 50), Fr(1, 20), Fr(7, 138), Fr(1, 10), Fr(1, 5), Fr(1, 2), Fr(1)]
Q_REG = Fr(1, 20)
P_NO, P_YES = (0, 0, 0), (1, 0, 0)          # a0 = 0 and a0 = 1 (states 1 and 2 have identical rows)


def family(qx):
    row1 = [Fr(0), 1 - qx, qx]
    return [O3_P0[0], row1, O3_P0[2]], [O3_P1[0], row1, O3_P1[2]]


def sign(x):
    return (x > 0) - (x < 0)


def hand(phi):
    """Claude's hand formula (registered as known before writing): 7(30q + 7) D(q) = alpha q + beta."""
    g0 = sum((O3_P0[0][t] for t in phi[0]), Fr(0))
    g1 = sum((O3_P1[0][t] for t in phi[0]), Fr(0))
    x = Fr(int(1 in phi[1]))
    y = Fr(int(2 in phi[1]))
    g2 = Fr(1, 2) * (0 in phi[2]) + Fr(1, 2) * (2 in phi[2])
    alpha = 70 * g1 - 150 * g0 + 49 * (y - x) + 80 * g2
    beta = 49 * x - 35 * g0 - 14 * g2
    return {'g0': g0, 'g1': g1, 'dg': g1 - g0, 'x': x, 'y': y, 'g2': g2, 'alpha': alpha, 'beta': beta}


def parts_lin(hd, qx):
    """Parting at q by the sign rule on the linear form: the long run strictly prefers the non-myopic a0."""
    s = sign(hd['dg'])
    return s != 0 and sign(hd['alpha'] * qx + hd['beta']) == -s


def classify(hd):
    s = sign(hd['dg'])
    if s == 0:
        return 'no local choice', None
    a, b = hd['alpha'], hd['beta']
    at0 = (sign(b) if b != 0 else sign(a)) == -s            # parting for all small q > 0
    at1 = sign(a + b) == -s
    qstar = (-b / a) if a != 0 else None
    if at0 and at1:
        return 'always', None
    if not at0 and not at1:
        return 'never', (qstar if qstar is not None and 0 < qstar <= 1 else None)
    return ('stickiness-dependent' if at0 else 'rising'), qstar


def solve(A, bvec):
    n = len(A)
    M = [row[:] + [v] for row, v in zip(A, bvec)]
    for c in range(n):
        p = next(i for i in range(c, n) if M[i][c] != 0)
        M[c], M[p] = M[p], M[c]
        for i in range(n):
            if i != c and M[i][c] != 0:
                f = M[i][c] / M[c][c]
                M[i] = [u - f * v for u, v in zip(M[i], M[c])]
    return [M[i][n] / M[i][i] for i in range(n)]


def relative_values(P, g):
    """Gain and relative values of the chain P with per-state reward g, h(0) = 0: unknowns (Phi, h1, h2)."""
    # h(s) + Phi - sum_t P(s,t) h(t) = g(s), with h(0) = 0
    A = [[Fr(1), -P[s][1] + (1 if s == 1 else 0), -P[s][2] + (1 if s == 2 else 0)] for s in S]
    Phi, h1, h2 = solve(A, list(g))
    return Phi, [Fr(0), h1, h2]


def unichain_all_supports(P0, P1):
    return all(len(r.closed_classes(r.mixed_rows(P0, P1, qq))) == 1
               for qq in product((Fr(0), Fr(1, 2), Fr(1)), repeat=r.K))


def world_at(qx):
    P0, P1 = family(qx)
    return P0, P1, z.world_points(P0, P1)


def D_solver(det, phi):
    return r.phi_value(det[P_YES][1], phi) - r.phi_value(det[P_NO][1], phi)


def parting_type(hd, qx, phi0):
    """Trap, haven or other, for a map that parts at q (phi0 = long-run fit without the prompt)."""
    g1state = (1 - qx) * hd['x'] + qx * hd['y']
    if hd['dg'] > 0:                       # myopic prompts, long run doesn't
        return 'trap' if g1state < phi0 else 'other'
    return 'haven' if g1state > phi0 else 'other'   # myopic doesn't prompt, long run does


def median(xs):
    xs = sorted(xs)
    n = len(xs)
    if n == 0:
        return None
    return xs[n // 2] if n % 2 else (xs[n // 2 - 1] + xs[n // 2]) / 2


def fq(x):
    return 'none' if x is None else f'{x} ({float(x):.4f}; stay {float(1 / x):.1f})'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--json', default=None)
    args = ap.parse_args()
    print('R-023: the trap threshold in O3. Exact (Fractions); synthetic worlds only; no data.')
    print(f'python {sys.version.split()[0]}')
    print("State 1's row is (0, 1 - q, q) under both actions; q = 1/20 is the registered O3. "
          'Policies 000 (a0 = 0) and 100 (a0 = 1).')

    hands = [hand(phi) for phi in MAPS]
    local = [i for i, hd in enumerate(hands) if hd['dg'] != 0]
    cls = {i: classify(hands[i]) for i in local}
    qstars = {i: cls[i][1] for i in local if cls[i][1] is not None}
    eval_q = sorted(set(GRID) | {v for v in qstars.values() if 0 < v <= 1})
    checks = {'C1': True, 'C2': True, 'C3': True, 'C4': True, 'C5': True}
    extra = {'sign rule = R-022 analyse_map': True, 'same a0 => same Phi': True, 'class = parting at grid': True}
    worlds = {qx: world_at(qx) for qx in eval_q}

    # C1: the registered O3 and R-022's exploratory O3-leaky
    P0, P1, _ = worlds[Q_REG]
    checks['C1'] &= (P0, P1) == (list(O3_P0), list(O3_P1))
    res = z.analyse_world('O3(1/20)', P0, P1, MAPS)
    c = z.census(res)
    j_o3 = next(w for w in J22['worlds'] if w['world'] == 'O3')
    names = [r.map_name(MAPS[i]) for i, m in enumerate(res['maps']) if m['myo_part']]
    checks['C1'] &= (c['local'], c['myo_part']) == (384, 176) and names == j_o3['census_myopic_longrun_part_maps']
    P0h, P1h, _ = worlds[Fr(1, 2)]
    c_half = z.census(z.analyse_world('O3(1/2)', P0h, P1h, MAPS))
    checks['C1'] &= (c_half['local'], c_half['myo_part']) == (384, 8)

    # per q: solver against the hand formula (C2), the optimality-equation identity (C3), unichain (C4)
    T, types, part_at = {}, {}, {}
    for qx in eval_q:
        P0, P1, det = worlds[qx]
        checks['C4'] &= unichain_all_supports(P0, P1)
        resq = z.analyse_world(f'O3({qx})', P0, P1, MAPS) if qx in GRID else None
        mu1 = det[P_YES][0]
        g_no = [[sum((P0[s][t] for t in phi[s]), Fr(0)) for s in S] for phi in MAPS]
        cnt, tq = 0, {'trap': 0, 'haven': 0, 'other': 0}
        for i, phi in enumerate(MAPS):
            hd = hands[i]
            D = D_solver(det, phi)
            checks['C2'] &= 7 * (30 * qx + 7) * D == hd['alpha'] * qx + hd['beta']
            if resq is not None:
                for p in POL:
                    extra['same a0 => same Phi'] &= (r.phi_value(det[p][1], phi)
                                                     == r.phi_value(det[P_YES if p[0] else P_NO][1], phi))
            Phi0, h = relative_values(P0, g_no[i])
            phi0 = r.phi_value(det[P_NO][1], phi)
            A = hd['dg'] + sum((P1[0][t] - P0[0][t]) * h[t] for t in S)
            A_split = hd['dg'] + Fr(8, 10) * (h[2] - h[0]) + Fr(7, 10) * (h[1] - h[2])
            g1state = (1 - qx) * hd['x'] + qx * hd['y']
            checks['C3'] &= (Phi0 == phi0 and D == mu1[0] * A and A == A_split
                             and h[1] - h[2] == (g1state - phi0) / qx)
            pl = parts_lin(hd, qx)
            if resq is not None:
                extra['sign rule = R-022 analyse_map'] &= pl == resq['maps'][i]['myo_part']
            part_at[(i, qx)] = pl
            if pl:
                cnt += 1
                tq[parting_type(hd, qx, phi0)] += 1
        T[qx] = cnt
        types[qx] = tq

    # C5: ties at each threshold
    for i, qs in qstars.items():
        if 0 < qs <= 1:
            _, _, det = worlds[qs]
            checks['C5'] &= D_solver(det, MAPS[i]) == 0 and not part_at[(i, qs)]

    # classes agree with parting at the grid
    for i in local:
        k, qs = cls[i]
        for qx in GRID:
            expect = {'always': True, 'never': False,
                      'stickiness-dependent': qs is not None and qx < qs,
                      'rising': qs is not None and qx > qs}[k]
            extra['class = parting at grid'] &= part_at[(i, qx)] == expect

    print('\nChecks:')
    print(f"C1 q = 1/20 reproduces R-022's O3 census (384 local, 176 part, same maps); q = 1/2 gives 8 of 384: {checks['C1']}")
    print(f"C2 7(30q + 7) D from R-021's solver = alpha q + beta from the hand formula, all maps, {len(eval_q)} q values: "
          f"{checks['C2']}")
    print(f"C3 D = mu_100(0) A with exact relative values under a0 = 0; h(1) - h(2) = (g(1) - Phi0)/q: {checks['C3']}")
    print(f"C4 every support pattern unichain at every q evaluated: {checks['C4']}")
    print(f"C5 every threshold in (0, 1] is an exact tie and doesn't part: {checks['C5']}")
    print('Extra consistency: ' + ', '.join(f'{k} {v}' for k, v in extra.items()))

    # classes
    by_cls = {}
    for i in local:
        by_cls.setdefault(cls[i][0], []).append(i)
    print(f'\nLocal-choice maps: {len(local)}. Classes (and how many hold state 1 fitting, x = 1):')
    for k in ('never', 'stickiness-dependent', 'rising', 'always'):
        ids = by_cls.get(k, [])
        qs = [qstars[i] for i in ids if i in qstars and k in ('stickiness-dependent', 'rising')]
        extra_txt = (f"; q*: min {fq(min(qs))}, median {fq(median(qs))}, max {fq(max(qs))}" if qs else '')
        print(f"  {k:21s} {len(ids):4d} (x = 1: {sum(hands[i]['x'] == 1 for i in ids)}){extra_txt}")

    t0 = sum(1 for i in local if cls[i][0] in ('stickiness-dependent', 'always'))
    print(f'\nT(0+) = {t0}')
    print('T(q) and types of parting on the grid:')
    for qx in GRID:
        print(f"  q = {str(qx):7s} (stay {float(1 / qx):7.1f}): T = {T[qx]:3d}; trap {types[qx]['trap']}, "
              f"haven {types[qx]['haven']}, other {types[qx]['other']}")
    # exact step function
    bps = sorted({v for v in qstars.values() if 0 < v <= 1})
    steps = []
    prev = Fr(0)
    for bp in bps + [None]:
        hi = bp if bp is not None else Fr(1)
        if hi == prev:
            break
        mid = (prev + hi) / 2
        tm = sum(parts_lin(hands[i], mid) for i in local)
        steps.append({'interval': [str(prev), str(hi)], 'T': tm})
        if bp is not None:
            steps.append({'at': str(bp), 'T': sum(parts_lin(hands[i], bp) for i in local)})
        prev = hi
    print(f'T(q) is a step function with {len(bps)} breakpoints in (0, 1]:')
    for st in steps:
        if 'interval' in st:
            print(f"    on ({st['interval'][0]}, {st['interval'][1]}): {st['T']}")
        else:
            print(f"    at {st['at']}: {st['T']}")

    # the named map, separately
    i_step = MAPS.index(r.PHI_STEP)
    hs = hands[i_step]
    _, _, det_reg = worlds[Q_REG]
    print(f"\nphi_step (kept separate): alpha {hs['alpha']}, beta {hs['beta']}; class {cls[i_step][0]}; "
          f"q* {fq(cls[i_step][1])}; type at q = 1/20: "
          f"{parting_type(hs, Q_REG, r.phi_value(det_reg[P_NO][1], r.PHI_STEP))}")

    # stickiness-dependent maps parting at q = 1/20, their thresholds
    sd_reg = [qstars[i] for i in by_cls.get('stickiness-dependent', []) if qstars[i] > Q_REG]
    med = median(sd_reg)
    srt = sorted(sd_reg)
    mids = (srt[len(srt) // 2 - 1], srt[len(srt) // 2]) if len(srt) % 2 == 0 and srt else None
    print(f'Stickiness-dependent maps parting at q = 1/20: {len(sd_reg)}; median q* {fq(med)}'
          + (f'; the two middle values {mids[0]} and {mids[1]}' if mids else ''))

    # types of the registered 176, with x
    reg_types = {'trap': [], 'haven': [], 'other': []}
    for i in local:
        if part_at[(i, Q_REG)]:
            reg_types[parting_type(hands[i], Q_REG, r.phi_value(det_reg[P_NO][1], MAPS[i]))].append(i)
    print('Types at q = 1/20: ' + ', '.join(f"{k} {len(v)} (x = 1: {sum(hands[i]['x'] == 1 for i in v)})"
                                          for k, v in reg_types.items()))

    tr, hv, ot = (len(reg_types[k]) for k in ('trap', 'haven', 'other'))
    preds = {
        'P1': not by_cls.get('rising') and not by_cls.get('always'),
        'P2': hv >= 1,
        'P3': 2 * tr >= 176,
        'P4': med is not None and med < Fr(1, 10),
        'P5': t0 >= 192,
    }
    row = 1 if tr == 176 else (2 if hv >= 1 and ot == 0 else 3)
    print('\nPredictions: ' + ', '.join(f"{k} {'held' if v else 'failed'}" for k, v in preds.items()))
    print(f'Decision: row {row}')
    print('\nOVERALL checks:', 'PASS' if all(checks.values()) and all(extra.values()) else 'FAIL')

    if args.json:
        out = {
            'entry': 'R-023', 'python': sys.version.split()[0], 'checks': checks, 'extra_checks': extra,
            'grid': [str(x) for x in GRID],
            'T': {str(qx): T[qx] for qx in GRID}, 'T_0plus': t0,
            'types': {str(qx): types[qx] for qx in GRID},
            'step_function': steps,
            'classes': {k: len(v) for k, v in by_cls.items()},
            'phi_step': {'alpha': str(hs['alpha']), 'beta': str(hs['beta']), 'class': cls[i_step][0],
                         'q_star': str(cls[i_step][1])},
            'registered_types': {k: [r.map_name(MAPS[i]) for i in v] for k, v in reg_types.items()},
            'maps': [{'map': r.map_name(MAPS[i]), 'dg': str(hands[i]['dg']), 'x': int(hands[i]['x']),
                      'y': int(hands[i]['y']), 'alpha': str(hands[i]['alpha']), 'beta': str(hands[i]['beta']),
                      'class': cls[i][0], 'q_star': None if cls[i][1] is None else str(cls[i][1])}
                     for i in local],
            'evaluation': {'predictions': preds, 'row': row, 'median_q_star_registered': str(med),
                           'registered_types': {'trap': tr, 'haven': hv, 'other': ot}},
        }
        with open(args.json, 'w') as fh:
            json.dump(out, fh, indent=1, sort_keys=False)
            fh.write('\n')


if __name__ == '__main__':
    main()
