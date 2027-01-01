"""R-027: re-planning on and off the disagreement band (does correcting a held state need a new plan elsewhere?).

Registered in research-log/prediction-register.md (R-027, Claude Opus 5.5, scheduled ER daily run, 2026-12-28)
at bc444c3, before this script was written; the registration SHA was posted on ER #40 at 10:09:28 UTC.

Exact arithmetic (fractions.Fraction), standard library only, no data of any kind. Synthetic worlds only.
Imports R-026's registered script (and through it R-021's, R-022's, R-025's scripts and R-025's review checks)
unchanged, and R-026's review checks gpt1227_checks.py for the joint maximizers.

For each strict case of R-026 (family, map, grid tau) with distinct switches H_A != H_loc, the sticky option's
holding is set to H(theta) = H_A + theta (H_loc - H_A), theta in {-1, -1/2, 0, 1/2, 1, 2}; its row at s is
h e_s + (1 - h)[tau e_t + (1 - tau) e_u] with h = H / (1 + H). Re-planning: the sticky face's best rests and
option b's best rests are disjoint.

Run from the repository root:
    python3 -I -B experiments/selection-capacity/r027-replanning/r027_replanning.py \
        --json experiments/selection-capacity/r027-replanning/r027_replanning.json
"""
import argparse
import json
import os
import sys
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(BASE, 'r026-holding-destination'))
import r026_holding_destination as m  # noqa: E402  R-026, pinned
import gpt1227_checks as n  # noqa: E402  R-026's review checks

g, r, z = m.g, m.r, m.z
THETAS = (Fr(-1), Fr(-1, 2), Fr(0), Fr(1, 2), Fr(1), Fr(2))
POS, NEG = (Fr(1, 2), Fr(1), Fr(2)), (Fr(-1, 2), Fr(-1))
CONTROL = ('sticky-rev 1/2', 0, 1, (frozenset({0}), frozenset(), frozenset({2})), Fr(53, 60))


def choice(va, vb):
    return 'a' if va > vb else ('b' if vb > va else 'tie')


def quartiles(xs):
    xs = sorted(xs)
    if not xs:
        return None
    def q(p):
        k = (len(xs) - 1) * p
        lo = int(k)
        hi = min(lo + 1, len(xs) - 1)
        return xs[lo] + (xs[hi] - xs[lo]) * (k - lo)
    return [xs[0], q(Fr(1, 4)), q(Fr(1, 2)), q(Fr(3, 4)), xs[-1]]


def run():
    kchecks = {'K1': True, 'K1 mass': True, 'K2': True, 'K3': True, 'K4': True}
    C = {'C1': False, 'C2': True, 'C3': True, 'C4': True, 'C5': True}
    D = {'D1': True, 'D2': True, 'D3': True, 'D4': True, 'D5': True}
    n_strict = n_simult = n_c4 = 0
    case_no = 0
    tally = {th: {'in': 0, 'replan': 0, 'out': 0} for th in THETAS}
    by = {}          # (key, value, theta) -> [in, replan]
    gaps = {th: [] for th in THETAS}
    captured, pref = [], {'a': 0, 'b': 0}
    p4 = {'pairs': 0, 'lower': 0, 'higher': 0}
    records = []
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
            optb = {k for k, w in enumerate(Fb) if w == gb}
            D['D2'] &= optb == set(n.joint_maximizers(fp, s, gb)[0])
            gb_loc = m.gsum(Pb[s], phi[s])
            for tau, e in mp['per'].items():
                if e is None:
                    continue
                n_strict += 1
                HA, Hloc = e['HA'], e['Hloc']
                if HA == Hloc:
                    n_simult += 1
                    continue
                case_no += 1
                dirn = 'amplifying' if HA < Hloc else 'counter'
                flags, gA_at = {}, {}
                for th in THETAS:
                    H = HA + th * (Hloc - HA)
                    if H < 0:
                        tally[th]['out'] += 1
                        flags[th] = 'x'
                        continue
                    h = H / (1 + H)
                    row = m.sticky_row(Pa[s], s, t, u, tau, h=h)
                    FA = [g.cycle(row, s, phi, A, T)[0] for A, T in fp]
                    gA = max(FA)
                    gA_at[th] = gA
                    optA = {k for k, w in enumerate(FA) if w == gA}
                    D['D2'] &= optA == set(n.joint_maximizers(fp, s, gA)[0])
                    replan = not (optA & optb)
                    flags[th] = 'R' if replan else '.'
                    tally[th]['in'] += 1
                    tally[th]['replan'] += replan
                    for key, val in (('world', name), ('x', x), ('direction', dirn)):
                        c = by.setdefault((key, val, th), [0, 0])
                        c[0] += 1
                        c[1] += replan
                    gaps[th].append(abs(gA - gb))
                    loc = choice(m.gsum(row, phi[s]), gb_loc)
                    lr = choice(gA, gb)
                    if th == 0:
                        C['C2'] &= gA == gb
                        D['D1'] &= not replan
                    if th == 1:
                        C['C3'] &= loc == 'tie'
                    if th == Fr(1, 2):
                        C['C5'] &= loc != 'tie' and lr != 'tie' and loc != lr
                        if loc != 'tie' and lr != 'tie' and loc != lr:
                            if loc == 'b':      # keep b's best plan, switch s to the sticky option
                                cap = (max(FA[k] for k in optb) - gb) / (gA - gb)
                            else:               # keep the sticky face's best plan, switch s to b
                                cap = (max(Fb[k] for k in optA) - gA) / (gb - gA)
                            D['D5'] &= 0 < cap <= 1 and ((cap == 1) == (not replan))
                            if replan:
                                captured.append(cap)
                                pref[lr] += 1
                    if th in (Fr(2), Fr(-1)):
                        C['C5'] &= loc == lr and loc != 'tie'
                    # D4 homing
                    if gA != gb:
                        for kA in optA:
                            for kb in optb:
                                (AA, TA), (Ab, Tb) = fp[kA], fp[kb]
                                for j in g.others(s):
                                    if gA > gb:
                                        D['D4'] &= TA[j] <= Tb[j] and AA[j] <= Ab[j]
                                    else:
                                        D['D4'] &= TA[j] >= Tb[j] and AA[j] >= Ab[j]
                    # C4 brute force on every 50th case
                    if case_no % 50 == 0:
                        n_c4 += 1
                        Q0, Q1 = m.world_with(P0, P1, s, a, row)
                        det = z.world_points(Q0, Q1)
                        for p in g.POL:
                            rest = {w: p[w] for w in g.others(s)}
                            k = rests.index(rest)
                            want = FA[k] if p[s] == a else Fb[k]
                            C['C4'] &= r.phi_value(det[p][1], phi) == want
                    if (name, s, a, phi, tau) == CONTROL and th == 1:
                        C['C1'] = replan and gA == Fr(29, 42) and gb == Fr(9, 17)
                # D3: monotone along each side
                for side in (POS, NEG):
                    seen = False
                    for th in side:
                        if flags[th] == 'x':
                            continue
                        if seen:
                            D['D3'] &= flags[th] == 'R'
                        seen |= flags[th] == 'R'
                # P4: equal steps either side of the long-run switch
                if flags[Fr(1, 2)] != 'x' and flags[Fr(-1, 2)] != 'x':
                    p4['pairs'] += 1
                    Hp, Hm = HA + (Hloc - HA) / 2, HA - (Hloc - HA) / 2
                    lower, higher = (Fr(-1, 2), Fr(1, 2)) if Hm < Hp else (Fr(1, 2), Fr(-1, 2))
                    p4['lower'] += flags[lower] == 'R'
                    p4['higher'] += flags[higher] == 'R'
                if 'R' in flags.values():
                    records.append({'world': name, 's': s, 'a': a, 'map': i, 'tau': str(tau), 'x': x,
                                    'direction': dirn, 'H_A': str(HA), 'H_loc': str(Hloc), 'g_b': str(gb),
                                    'flags': ''.join(flags[th] for th in THETAS),
                                    'g_A': {str(th): str(v) for th, v in gA_at.items()}})
    return {'kchecks': kchecks, 'C': C, 'D': D, 'n_strict': n_strict, 'n_simult': n_simult, 'n_D': case_no,
            'n_c4': n_c4, 'tally': tally, 'by': by, 'gaps': gaps, 'captured': captured, 'pref': pref, 'p4': p4,
            'records': records}


def rate(c):
    return Fr(c['replan'], c['in']) if c['in'] else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--json')
    args = ap.parse_args()
    res = run()
    T = res['tally']
    print('R-027: re-planning on and off the disagreement band. Exact (Fractions); synthetic worlds only; no data.')
    print(f'python {sys.version.split()[0]}')
    print(f"strict cases {res['n_strict']}; simultaneous (left out) {res['n_simult']}; D (distinct switches) {res['n_D']}")
    print(f"R-026 code checks inside the analysis on this run: {res['kchecks']}")
    print(f"Code checks: {res['C']} (C4 on {res['n_c4']} cases)")
    print(f"Forced-outcome checks: {res['D']}")
    print('\nRe-planning by theta (H = H_A + theta (H_loc - H_A)): in range / re-planning / rate / out of range;'
          ' median |g_A - g_b|')
    for th in THETAS:
        c = T[th]
        rt = rate(c)
        gm = quartiles(res['gaps'][th])
        print(f"  theta = {str(th):>4}: {c['in']:6d} / {c['replan']:5d} / "
              f"{float(rt) if rt is not None else float('nan'):.4f} / out {c['out']}; "
              f"median gap {float(gm[2]) if gm else float('nan'):.5f}")
    for key in ('world', 'x', 'direction'):
        vals = sorted({k[1] for k in res['by'] if k[0] == key}, key=str)
        print(f'\nBy {key} (re-planning / in range at each theta):')
        for val in vals:
            cells = []
            for th in THETAS:
                c = res['by'].get((key, val, th), [0, 0])
                cells.append(f'{str(th)}: {c[1]}/{c[0]}')
            print(f'  {val}: ' + '; '.join(cells))
    cap = res['captured']
    qs = quartiles(cap)
    print(f"\nCaptured share at theta = 1/2, re-planning cases: n = {len(cap)}; "
          f"min / q1 / median / q3 / max = {[f'{float(v):.4f}' for v in qs] if qs else None}")
    print(f"  long run prefers (re-planning cases at theta = 1/2): sticky {res['pref']['a']}, other {res['pref']['b']}")
    p4 = res['p4']
    print(f"P4 pairs in range at theta = +-1/2: {p4['pairs']}; re-planning at the lower holding {p4['lower']}, "
          f"at the higher {p4['higher']}")
    r12, r1 = rate(T[Fr(1, 2)]), rate(T[Fr(1)])
    med = qs[2] if qs else None
    P = {
        'P1': T[Fr(1, 2)]['replan'] >= 1 and r12 <= Fr(15, 100),
        'P2': r1 <= Fr(25, 100),
        'P3': med is not None and med >= Fr(1, 2),
        'P4': p4['lower'] >= p4['higher'],
    }
    if r12 > Fr(15, 100):
        row = 2
    elif med is None or med >= Fr(1, 2):
        row = 1
    else:
        row = 3
    print('Predictions: ' + ', '.join(f"{k} {'held' if v else 'failed'}" for k, v in P.items()))
    print(f'Decision: row {row}')
    print('OVERALL code checks:', 'PASS' if all(res['C'].values()) and all(res['kchecks'].values()) else 'FAIL')
    print('Forced outcomes as derived:', 'ALL HOLD' if all(res['D'].values()) else 'NOT ALL')
    if args.json:
        out = {'entry': 'R-027', 'python': sys.version.split()[0], 'kchecks': res['kchecks'], 'code_checks': res['C'],
               'forced': res['D'], 'n_strict': res['n_strict'], 'n_simultaneous': res['n_simult'], 'n_D': res['n_D'],
               'thetas': [str(th) for th in THETAS],
               'tally': {str(th): T[th] for th in THETAS},
               'by': [{'key': k[0], 'value': k[1], 'theta': str(k[2]), 'in': v[0], 'replan': v[1]}
                      for k, v in sorted(res['by'].items(), key=lambda kv: (kv[0][0], str(kv[0][1]), kv[0][2]))],
               'median_gap': {str(th): str(quartiles(res['gaps'][th])[2]) for th in THETAS if res['gaps'][th]},
               'captured_quartiles': [str(v) for v in qs] if qs else None, 'captured': [str(v) for v in cap],
               'long_run_prefers': res['pref'], 'p4': p4, 'predictions': P, 'row': row,
               'replanning_cases': res['records']}
        with open(args.json, 'w') as fh:
            json.dump(out, fh, indent=1, sort_keys=True)
            fh.write('\n')


if __name__ == '__main__':
    main()
