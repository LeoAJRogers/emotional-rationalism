"""R-026: holding and destination varied independently (is the one-step lag set by where the held option leads,
or by the long run's re-planning?).

Registered in research-log/prediction-register.md (R-026, Claude Opus 5.5, scheduled ER daily run, 2026-12-27)
at 3958b32, before this script was written; the registration SHA was posted on ER #40 at 10:15:38 UTC.

Exact arithmetic (fractions.Fraction), standard library only, no data of any kind. Synthetic worlds only.
Imports R-021's, R-022's and R-025's registered scripts, and R-025's review checks gpt1226_checks.py, unchanged.

The family W_{s,a}(lam, tau): the sticky option a's row at s becomes h_a e_s + (1 - h_a)[tau e_t + (1 - tau) e_u]
(h_a its registered holding; t the state the two options trade mass with, u the third), then mixed with staying
by lam as in R-025. Option b and every other row are unchanged. tau = tau_a is R-025's family. Switch points come
from the excursion form (gpt1226_checks.switches); K1-K4 check them against R-021's solver and R-022's local
function.

Run from the repository root:
    python3 -I -B experiments/selection-capacity/r026-holding-destination/r026_holding_destination.py \
        --json experiments/selection-capacity/r026-holding-destination/r026_holding_destination.json
"""
import argparse
import json
import os
import sys
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
for _d in ('r021-fit-direction', 'r022-standardized-fit', 'r023-trap-threshold', 'r024-other-world-stickiness',
           'r025-active-holding'):
    sys.path.insert(0, os.path.join(BASE, _d))
import r021_fit_direction as r  # noqa: E402  R-021, unchanged
import r022_standardized_fit as z  # noqa: E402  R-022, unchanged
import r025_active_holding as v  # noqa: E402  R-025, unchanged
import gpt1226_checks as g  # noqa: E402  R-025's review checks, unchanged

S, POL, MAPS = r.STATES, r.POLICIES, list(r.ALL_MAPS)
WORLD = dict(r.WORLDS[:6])
TAU_GRID = [Fr(k, 10) for k in range(11)]
DIRS = ('amplifying', 'counter', 'simultaneous')


def lever(P0, P1, s):
    """Option 0 = option 1 + d (e_s - e_t): returns (d, t, u)."""
    d = P0[s][s] - P1[s][s]
    tt = [k for k in g.others(s) if P0[s][k] != P1[s][k]]
    assert d > 0 and len(tt) == 1 and P0[s][tt[0]] - P1[s][tt[0]] == -d
    t = tt[0]
    u = next(k for k in g.others(s) if k != t)
    return d, t, u


def tau_of(row, s, t):
    return row[t] / (1 - row[s])


def sticky_row(row0, s, t, u, tau, h=None):
    h = row0[s] if h is None else h
    row = [Fr(0)] * len(S)
    row[s], row[t], row[u] = h, (1 - h) * tau, (1 - h) * (1 - tau)
    return row


def world_with(P0, P1, s, a, row):
    rows = [[list(x) for x in P0], [list(x) for x in P1]]
    rows[a][s] = row
    return rows[0], rows[1]


def direction(HA, Hloc):
    return 'amplifying' if HA < Hloc else ('counter' if HA > Hloc else 'simultaneous')


def gsum(row, phi_s):
    return sum((row[k] for k in phi_s), Fr(0))


def analyse_family(name, s, a, checks, forced):
    P0, P1 = WORLD[name]
    b = 1 - a
    Pa, Pb = (P1, P0) if a else (P0, P1)
    d, t, u = lever(P0, P1, s)
    tau_a, tau_b = tau_of(Pa[s], s, t), tau_of(Pb[s], s, t)
    tau_far = Fr(0) if tau_a > tau_b else Fr(1)
    taus = sorted(set(TAU_GRID) | {tau_a, tau_b})
    ha, hb = Pa[s][s], Pb[s][s]
    Ha, Hb = ha / (1 - ha), hb / (1 - hb)
    RESTS = g.rests(s)
    # K1 (and positive mass): the excursion formulas against R-021's solver, every grid tau, policy and map
    fp = {}
    for i, phi in enumerate(MAPS):
        fp[i] = [g.first_passage(P0, P1, s, rest, phi) for rest in RESTS]
    for tau in taus:
        row = sticky_row(Pa[s], s, t, u, tau)
        Q0, Q1 = world_with(P0, P1, s, a, row)
        det = z.world_points(Q0, Q1)
        checks['K1 mass'] &= all(det[p][0][w] > 0 for p in POL for w in S)
        for i, phi in enumerate(MAPS):
            for k, rest in enumerate(RESTS):
                A, T = fp[i][k]
                for at_s, rw in ((a, row), (b, Pb[s])):
                    p = g.policy(s, at_s, rest)
                    F, m = g.cycle(rw, s, phi, A, T)
                    checks['K1'] &= F == r.phi_value(det[p][1], phi) and m == det[p][0][s]
    maps = {}
    for i, phi in enumerate(MAPS):
        x = Fr(int(s in phi[s]))
        gb = gsum(Pb[s], phi[s])
        Fb = [g.cycle(Pb[s], s, phi, A, T)[0] for A, T in fp[i]]
        Pstar = max(Fb)
        brest = [k for k, w in enumerate(Fb) if w == Pstar]
        per = {}
        for tau in taus:
            row = sticky_row(Pa[s], s, t, u, tau)
            ga = gsum(row, phi[s])
            cs = g.case_of(ga, gb, x)
            # K3: R-022's local function on the modified rows
            Q0, Q1 = world_with(P0, P1, s, a, row)
            _, _, _, _, open_z, best_z, _ = z.local(Q0, Q1, phi)
            want_open = ga != gb
            checks['K3'] &= (s in open_z) == want_open
            if want_open:
                checks['K3'] &= best_z[s] == (a if ga > gb else b)
                checks['K3'] &= (cs == 'strict') == ((x == 1 and best_z[s] == b) or (x == 0 and best_z[s] == a))
            if cs != 'strict':
                per[tau] = None
                continue
            EL, ya = [], None
            for A, T in fp[i]:
                Ha_, ya, E, L = g.departure(row, s, phi, A, T)
                assert Ha_ == Ha
                EL.append((E, L))
            Hloc, HA, arg = g.switches(x, gb, Pstar, Ha, ya, EL)
            pair = []
            for k, (E, L) in enumerate(EL):
                _, HAp, _ = g.switches(x, gb, Fb[k], Ha, ya, [(E, L)])
                pair.append(direction(HAp, Hloc))
            per[tau] = {'Hloc': Hloc, 'HA': HA, 'dirn': direction(HA, Hloc), 'arg': arg, 'pair': pair,
                        'replan': not set(arg) & set(brest)}
        maps[i] = {'x': int(x), 'phi_s': phi[s], 'per': per}
    return {'world': name, 's': s, 'a': a, 't': t, 'u': u, 'd': d, 'tau_a': tau_a, 'tau_b': tau_b,
            'tau_far': tau_far, 'taus': taus, 'Ha': Ha, 'Hb': Hb, 'maps': maps, 'P': (P0, P1)}


def k_of(H, Ha):
    return (H + 1) / (Ha + 1)


def band_ratio(e, Ha):
    lo = max(Ha, min(e['HA'], e['Hloc']))
    hi = max(e['HA'], e['Hloc'])
    return (hi + 1) / (lo + 1)


def k4(fam, checks):
    """K4: brute force with R-021's solver inside and above the band, at tau_a and tau_far."""
    name, s, a = fam['world'], fam['s'], fam['a']
    P0, P1 = fam['P']
    b = 1 - a
    Pa, Pb = (P1, P0) if a else (P0, P1)
    n = 0
    for tau in (fam['tau_a'], fam['tau_far']):
        for i, mp in fam['maps'].items():
            e = mp['per'][tau]
            if e is None or e['dirn'] == 'simultaneous':
                continue
            phi = MAPS[i]
            lo = max(fam['Ha'], min(e['HA'], e['Hloc']))
            hi = max(e['HA'], e['Hloc'])
            for H, inside in (((lo + hi) / 2, True), (hi + 1, False)):
                h = H / (H + 1)
                row = sticky_row(Pa[s], s, fam['t'], fam['u'], tau, h)
                Q0, Q1 = world_with(P0, P1, s, a, row)
                det = z.world_points(Q0, Q1)
                vals = {p: r.phi_value(det[p][1], phi) for p in POL}
                A = r.argmax(vals)
                faceA = v.face(A, s, a)
                ga, gb = gsum(row, phi[s]), gsum(Pb[s], phi[s])
                if ga == gb:
                    checks['K4'] = False
                    continue
                myo = 'sticky' if ga > gb else 'other'
                if inside:
                    amp = (mp['x'] == 1 and faceA == 'sticky') or (mp['x'] == 0 and faceA == 'other')
                    checks['K4'] &= faceA != 'both' and faceA != myo
                    checks['K4'] &= ('amplifying' if amp else 'counter') == e['dirn']
                else:
                    checks['K4'] &= faceA == myo
                n += 1
    return n


def median(xs):
    return g.median(xs) if xs else None


def fk(x):
    return 'none' if x is None else f'{x} ({float(x):.4f})'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--json', default=None)
    args = ap.parse_args()
    print('R-026: holding and destination varied independently. Exact (Fractions); synthetic worlds only; no data.')
    print(f'python {sys.version.split()[0]}')
    print("The sticky option's row at s becomes h_a e_s + (1 - h_a)[tau e_t + (1 - tau) e_u]; tau grid: "
          + ', '.join(str(q) for q in TAU_GRID) + ", plus each family's tau_a and tau_b.")

    checks = {'K1': True, 'K1 mass': True, 'K2': True, 'K3': True, 'K4': True}
    forced = {'F1 alignment: every strict map simultaneous at H_b': True,
              'F2 H_A concave (x = 1) / convex (x = 0) on the grid': True,
              'F3 pair comparisons reverse across tau_b': True,
              'F4 forced flips at tau_far': True,
              'F5 strict at both ends = pure-destination maps, with H_loc = H_b': True}
    fams = [analyse_family(name, s, a, checks, forced) for name, s, a in g.informative_families()]

    # K2: the control reproduces gpt1226_checks' L1 table
    l1 = {(rw['world'], rw['s'], rw['a'], rw['map']): rw for rw in g.strict_switch_table()}
    seen = 0
    for f in fams:
        for i, mp in f['maps'].items():
            e = mp['per'][f['tau_a']]
            key = (f['world'], f['s'], f['a'], r.map_name(MAPS[i]))
            if e is None:
                checks['K2'] &= key not in l1
                continue
            rw = l1.get(key)
            checks['K2'] &= rw is not None and rw['kloc'] == k_of(e['Hloc'], f['Ha']) and \
                rw['kA'] == k_of(e['HA'], f['Ha']) and rw['dirn'] == e['dirn']
            seen += 1
    checks['K2'] &= seen == len(l1)
    n_k4 = sum(k4(f, checks) for f in fams)

    # forced-outcome checks
    for f in fams:
        tb, tf, ta = f['tau_b'], f['tau_far'], f['tau_a']
        for i, mp in f['maps'].items():
            per = mp['per']
            if per[tb] is not None:
                e = per[tb]
                forced['F1 alignment: every strict map simultaneous at H_b'] &= e['HA'] == e['Hloc'] == f['Hb']
            if all(per[q] is not None for q in TAU_GRID):
                hs = [per[q]['HA'] for q in TAU_GRID]
                sec = [hs[j - 1] - 2 * hs[j] + hs[j + 1] for j in range(1, len(hs) - 1)]
                forced['F2 H_A concave (x = 1) / convex (x = 0) on the grid'] &= all(
                    (w <= 0) if mp['x'] == 1 else (w >= 0) for w in sec)
            if per[ta] is not None:
                # F3: with one rest fixed for both options, the order reverses across tau_b (strict points only)
                for k in range(len(per[ta]['pair'])):
                    left = {per[q]['pair'][k] for q in f['taus'] if q < tb and per[q] is not None}
                    right = {per[q]['pair'][k] for q in f['taus'] if q > tb and per[q] is not None}
                    ok = (left | right) == {'simultaneous'} or (
                        len(left) <= 1 and len(right) <= 1 and 'simultaneous' not in left | right
                        and (not left or not right or left != right))
                    forced['F3 pair comparisons reverse across tau_b'] &= ok
            both = per[ta] is not None and per[tf] is not None
            pure = (mp['x'] == 1 and mp['phi_s'] == frozenset({f['s']})) or (
                mp['x'] == 0 and mp['phi_s'] == frozenset({f['t'], f['u']}))
            forced['F5 strict at both ends = pure-destination maps, with H_loc = H_b'] &= both == (
                pure and per[ta] is not None)
            if both:
                forced['F5 strict at both ends = pure-destination maps, with H_loc = H_b'] &= all(
                    per[q]['Hloc'] == f['Hb'] for q in f['taus'] if per[q] is not None)
                d0, d1 = per[ta]['dirn'], per[tf]['dirn']
                if d1 != 'simultaneous':
                    if mp['x'] == 1 and d0 == 'counter':
                        forced['F4 forced flips at tau_far'] &= d1 == 'amplifying'
                    if mp['x'] == 0 and d0 == 'amplifying':
                        forced['F4 forced flips at tau_far'] &= d1 == 'counter'

    print('\nCode checks:')
    print(f"K1 excursion formulas = R-021 solver (F and m), every grid tau, policy and map: {checks['K1']}; "
          f"positive mass everywhere: {checks['K1 mass']}")
    print(f"K2 the control (tau_a) reproduces gpt1226_checks' L1 table ({seen} strict maps): {checks['K2']}")
    print(f"K3 R-022's local function on the modified rows agrees, every grid tau: {checks['K3']}")
    print(f"K4 brute force inside and above the band at tau_a and tau_far ({n_k4} evaluations): {checks['K4']}")
    print("Forced-outcome checks (a failure is a finding against the registration's derivations):")
    for k, w in forced.items():
        print(f'  {k}: {w}')

    # the test set U and the decision
    U = []
    forced_rows = []
    simult_far = 0
    for f in fams:
        ta, tf = f['tau_a'], f['tau_far']
        for i, mp in f['maps'].items():
            e0, e1 = mp['per'][ta], mp['per'][tf]
            if e0 is None or e1 is None or e0['dirn'] == 'simultaneous':
                continue
            if e1['dirn'] == 'simultaneous':
                simult_far += 1
                continue
            unforced = (mp['x'] == 1 and e0['dirn'] == 'amplifying') or (mp['x'] == 0 and e0['dirn'] == 'counter')
            near = [mp['per'][q]['dirn'] for q in TAU_GRID if min(f['tau_b'], ta) < q < max(f['tau_b'], ta)
                    and mp['per'][q] is not None]
            item = {'world': f['world'], 's': f['s'], 'a': f['a'], 'map': r.map_name(MAPS[i]), 'x': mp['x'],
                    'dir_a': e0['dirn'], 'dir_far': e1['dirn'], 'flip': e0['dirn'] != e1['dirn'],
                    'near_steady': all(dd == e0['dirn'] for dd in near), 'n_near': len(near),
                    'replan_far': e1['replan'], 'band_a': band_ratio(e0, f['Ha']), 'band_far': band_ratio(e1, f['Ha']),
                    'dirs': {str(q): (mp['per'][q]['dirn'] if mp['per'][q] else None) for q in f['taus']}}
            (U if unforced else forced_rows).append(item)
    flips = sum(it['flip'] for it in U)
    non = len(U) - flips
    by_x = {x: (sum(it['flip'] for it in U if it['x'] == x), sum(not it['flip'] for it in U if it['x'] == x))
            for x in (1, 0)}
    preds = {
        'P1': len(U) > 0 and flips >= 2 * non,
        'P2': all(fx + nx > 0 and fx >= nx for fx, nx in by_x.values()),
        'P3': non >= 1,
        'P4': len(U) > 0 and all(it['near_steady'] for it in U),
    }
    row = 1 if (U and flips >= 2 * non) else (2 if (U and non >= 2 * flips) else 3)

    print('\nPer family (world, s, a): t, u, tau_a, tau_b, tau_far; strict maps by direction at tau_a / tau_b / tau_far')
    for f in fams:
        def cnt(q):
            es = [mp['per'][q] for mp in f['maps'].values() if mp['per'][q] is not None]
            return '/'.join(str(sum(e['dirn'] == dd for e in es)) for dd in DIRS)
        print(f"  {f['world']}, s = {f['s']}, a = {f['a']}: t = {f['t']}, u = {f['u']}; tau_a {f['tau_a']}, tau_b "
              f"{f['tau_b']}, tau_far {f['tau_far']}; amp/counter/simult at tau_a {cnt(f['tau_a'])}, tau_b "
              f"{cnt(f['tau_b'])}, tau_far {cnt(f['tau_far'])}")
    print('\nPooled strict maps by direction (amplifying / counter / simultaneous) at each grid tau, all 18 families:')
    for q in TAU_GRID:
        es = [mp['per'][q] for f in fams for mp in f['maps'].values() if mp['per'][q] is not None]
        print(f'  tau = {q}: ' + ' / '.join(str(sum(e['dirn'] == dd for e in es)) for dd in DIRS)
              + f' ({len(es)} strict)')
    for lab_, key in (('tau_a (control)', 'tau_a'), ('tau_b (alignment)', 'tau_b'), ('tau_far', 'tau_far')):
        es = [mp['per'][f[key]] for f in fams for mp in f['maps'].values() if mp['per'][f[key]] is not None]
        print(f'  at {lab_}: ' + ' / '.join(str(sum(e['dirn'] == dd for e in es)) for dd in DIRS)
              + f' ({len(es)} strict)')

    print(f'\nStrict at both tau_a and tau_far with distinct switches: {len(U) + len(forced_rows)} maps '
          f'(simultaneous at tau_far, left out: {simult_far})')
    fx = sum(it['flip'] for it in forced_rows)
    print(f'  forced maps (x = 1 counter, or x = 0 amplifying, at tau_a): {len(forced_rows)}; flipped {fx}')
    print(f'  U (x = 1 amplifying, or x = 0 counter, at tau_a): {len(U)}; flips {flips}, non-flips {non}')
    print('  U by x: ' + '; '.join(f'x = {x}: flips {a_}, non-flips {b_}' for x, (a_, b_) in by_x.items()))
    by_world = {}
    for it in U:
        w_ = by_world.setdefault(it['world'], [0, 0])
        w_[0 if it['flip'] else 1] += 1
    print('  U by world (flips, non-flips): ' + '; '.join(f'{k}: {a_}, {b_}' for k, (a_, b_) in by_world.items()))
    nf = [it for it in U if not it['flip']]
    print(f"  U's non-flips where the sticky face's best rest at tau_far differs from b's: "
          f"{sum(it['replan_far'] for it in nf)} of {len(nf)}")
    print(f"  U near side (grid tau strictly between tau_b and tau_a): steady {sum(it['near_steady'] for it in U)} "
          f"of {len(U)}; maps with no near grid point {sum(it['n_near'] == 0 for it in U)}")
    all_both = U + forced_rows
    print(f"  median band (later switch over earlier, as stay multipliers, from the registered stay): at tau_a "
          f"{fk(median([it['band_a'] for it in all_both]))}, at tau_far {fk(median([it['band_far'] for it in all_both]))}")

    print('\nPredictions: ' + ', '.join(f"{k} {'held' if w else 'failed'}" for k, w in preds.items()))
    print(f'Decision: row {row}')
    print('\nOVERALL code checks:', 'PASS' if all(checks.values()) else 'FAIL')
    print('Forced outcomes as derived:', 'ALL HOLD' if all(forced.values()) else 'SOME FAIL')

    if args.json:
        def famjson(f):
            out = {'world': f['world'], 's': f['s'], 'a': f['a'], 't': f['t'], 'u': f['u'], 'd': str(f['d']),
                   'tau_a': str(f['tau_a']), 'tau_b': str(f['tau_b']), 'tau_far': str(f['tau_far']),
                   'H_a': str(f['Ha']), 'H_b': str(f['Hb']), 'counts': {}}
            for q in f['taus']:
                es = [mp['per'][q] for mp in f['maps'].values() if mp['per'][q] is not None]
                out['counts'][str(q)] = {dd: sum(e['dirn'] == dd for e in es) for dd in DIRS}
            return out

        def itemjson(it):
            o = dict(it)
            o['band_a'], o['band_far'] = str(it['band_a']), str(it['band_far'])
            return o
        out = {'entry': 'R-026', 'python': sys.version.split()[0], 'checks': checks, 'forced_outcomes': forced,
               'tau_grid': [str(q) for q in TAU_GRID], 'families': [famjson(f) for f in fams],
               'U': [itemjson(it) for it in U], 'forced_maps': [itemjson(it) for it in forced_rows],
               'simultaneous_at_far': simult_far,
               'evaluation': {'flips': flips, 'non_flips': non, 'by_x': {str(x): list(w) for x, w in by_x.items()},
                              'predictions': preds, 'row': row}}
        with open(args.json, 'w') as fh:
            json.dump(out, fh, indent=1, sort_keys=False)
            fh.write('\n')


if __name__ == '__main__':
    main()
