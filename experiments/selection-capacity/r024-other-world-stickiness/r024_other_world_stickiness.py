"""R-024: stickiness in the other five worlds (does amplification part local and long-run fit outside O3?).

Registered in research-log/prediction-register.md (R-024, Claude Opus 5.5, scheduled ER daily run, 2026-12-25)
at 0deaa2e, before this script was written; the registration SHA was posted on ER #40 at 10:08:02 UTC.

Exact arithmetic (fractions.Fraction), standard library only, no data of any kind. Synthetic worlds only.
Imports R-021's, R-022's and R-023's registered scripts unchanged, and reads R-022's and R-023's archived JSON.

The family W_s(lam), lam in [0, 1): world W's rows, with state s's row under both actions replaced by
(1 - lam) P_a(s, .) + lam e_s. GPT-6.2's lemma (checked in the R-023 review, gpt1224_checks.py K3): open states
and myopic sets don't change, and Phi_lam(p) = [(1 - lam) F_p + lam m_p x] / [1 - lam + lam m_p], where F_p is
the registered world's fit, m_p its mass at s and x = [s in phi(s)]. C2 checks the formula against R-021's solver.

Run from the repository root:
    python3 -I -B experiments/selection-capacity/r024-other-world-stickiness/r024_other_world_stickiness.py \
        --json experiments/selection-capacity/r024-other-world-stickiness/r024_other_world_stickiness.json
"""
import argparse
import json
import os
import sys
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
for _d in ('r021-fit-direction', 'r022-standardized-fit', 'r023-trap-threshold'):
    sys.path.insert(0, os.path.join(BASE, _d))
import r021_fit_direction as r  # noqa: E402  R-021, unchanged
import r022_standardized_fit as z  # noqa: E402  R-022, unchanged
import r023_trap_threshold as t  # noqa: E402  R-023, unchanged

J22 = json.load(open(os.path.join(BASE, 'r022-standardized-fit', 'r022_standardized_fit.json')))
J23 = json.load(open(os.path.join(BASE, 'r023-trap-threshold', 'r023_trap_threshold.json')))
POL, LAB, S = r.POLICIES, r.LABEL, r.STATES
MAPS = list(r.ALL_MAPS)
IDX = {phi: i for i, phi in enumerate(MAPS)}
FULL = frozenset(S)
GRID = [Fr(0), Fr(1, 2), Fr(3, 4), Fr(9, 10), Fr(19, 20), Fr(99, 100), Fr(999, 1000)]
FIVE = r.WORLDS[:5]
O3W = r.WORLDS[5]
FORCED_M1 = {'sticky-rev 1/2': Fr(7, 17), 'R007-rev 3/10': Fr(3, 7), 'R007-rev 1/10': Fr(3, 7)}
NAMED = (('phi_step', r.PHI_STEP), ('phi_noworse', r.PHI_NOWORSE))
CLASSES = ('never', 'onset', 'window', 'throughout', 'other')


def lazy(Pa, s, lam):
    """State s's row mixed with staying: (1 - lam) P(s, .) + lam e_s; other rows unchanged."""
    return [[((1 - lam) * Pa[u][v] + (lam if v == s else 0)) if u == s else Pa[u][v] for v in S] for u in S]


def comp(phi):
    return tuple(FULL - a for a in phi)


def fit(F, m, x, lam):
    return ((1 - lam) * F + lam * m * x) / (1 - lam + lam * m)


def crossings(F, m, x):
    """Every pair's crossing in (0, 1): the sign numerator (1 - lam) dF + lam N1 changes sign there."""
    out = set()
    for i, p in enumerate(POL):
        for q in POL[i + 1:]:
            dF = F[p] - F[q]
            N1 = F[p] * m[q] - F[q] * m[p] + x * (m[p] - m[q])
            if dF != 0 and N1 != 0 and (dF > 0) != (N1 > 0):
                lc = dF / (dF - N1)
                assert 0 < lc < 1
                out.add((lc, p, q))
    return out


def evaluate(F, m, x, lam, M):
    vals = {p: fit(F[p], m[p], x, lam) for p in POL}
    A = r.argmax(vals)
    bm = max(vals[p] for p in M)
    Mstar = {p for p in M if vals[p] == bm}
    return (not (A & M)), A, Mstar


def direction(A, Mstar, m):
    if min(m[p] for p in A) > max(m[p] for p in Mstar):
        return 'seek'
    if max(m[p] for p in A) < min(m[p] for p in Mstar):
        return 'avoid'
    return 'level'


def ltype(dirn, x):
    if dirn == 'seek' and x == 1:
        return 'haven'
    if dirn == 'avoid' and x == 0:
        return 'trap'
    return 'other'


def median(xs):
    return t.median(xs)


def analyse_family(name, P0, P1, s, checks, extra):
    det = z.world_points(P0, P1)
    m = {p: det[p][0][s] for p in POL}
    if name != O3W[0]:
        checks['C6'] &= all(det[p][0][u] > 0 for p in POL for u in S)
    if name in FORCED_M1 and s == 1:
        checks['C5'] &= all(m[p] == FORCED_M1[name] for p in POL)
    lazies = {lam: (lazy(P0, s, lam), lazy(P1, s, lam)) for lam in GRID}
    checks['C1'] &= lazies[Fr(0)] == (P0, P1)
    for lam in GRID:
        checks['C6'] &= t.unichain_all_supports(*lazies[lam])
    lazy_pts = {lam: z.world_points(*lazies[lam]) for lam in GRID if lam > 0}
    stays = [1 / (1 - Pa[s][s]) for Pa in (P0, P1)]
    maps = {}
    all_bps = set()
    for i, phi in enumerate(MAPS):
        g, b, w, o, open_, best, M = z.local(P0, P1, phi)
        if not open_:
            continue
        for lam in GRID:                                   # C3: open states and myopic set unchanged
            _, _, _, _, open_l, best_l, M_l = z.local(*lazies[lam], phi)
            checks['C3'] &= (open_l, best_l, M_l) == (open_, best, M)
        x = Fr(int(s in phi[s]))
        F = {p: r.phi_value(det[p][1], phi) for p in POL}
        for lam, pts in lazy_pts.items():                  # C2: GPT's formula against the solver
            for p in POL:
                checks['C2'] &= r.phi_value(pts[p][1], phi) == fit(F[p], m[p], x, lam)
        cr = crossings(F, m, x)
        for lc, p, q in cr:                                # C4: crossing pairs tie exactly
            checks['C4'] &= fit(F[p], m[p], x, lc) == fit(F[q], m[q], x, lc)
        bps = sorted({c[0] for c in cr})
        all_bps.update(bps)
        ends = [Fr(0)] + bps + [Fr(1)]
        segs = [('pt', Fr(0), evaluate(F, m, x, Fr(0), M)[0])]
        last_eval = None
        for j in range(len(ends) - 1):
            a, bb = ends[j], ends[j + 1]
            r1 = evaluate(F, m, x, (2 * a + bb) / 3, M)
            r2 = evaluate(F, m, x, (a + 2 * bb) / 3, M)
            checks['C4'] &= r1[0] == r2[0]
            segs.append(('iv', a, r1[0]))
            if j == len(ends) - 2:
                last_eval = r1
            else:
                segs.append(('pt', bb, evaluate(F, m, x, bb, M)[0]))
        stat = [sg[2] for sg in segs]
        last = stat[-1]
        lstar = closed = None
        if not any(stat):
            cls = 'never'
        elif all(stat):
            cls = 'throughout'
        elif last:
            j = max(k for k in range(len(segs)) if not stat[k]) + 1
            if any(stat[:j]):
                cls = 'other'
            else:
                cls, lstar, closed = 'onset', segs[j][1], segs[j][0] == 'pt'
        else:
            cls = 'window'
        dirn = ty = None
        if last:
            _, A, Mstar = last_eval
            dirn = direction(A, Mstar, m)
            ty = ltype(dirn, x)
        grid = {}
        for lam in GRID:
            pr, A, Mstar = evaluate(F, m, x, lam, M)
            grid[lam] = (pr, direction(A, Mstar, m) if pr else None)
            # extra: the grid status agrees with the segment holding lam
            if lam == 0 or lam in bps:
                k = 0 if lam == 0 else 2 * (bps.index(lam) + 1)
            else:
                k = 2 * sum(1 for bp in bps if bp < lam) + 1
            extra['grid status = segment status'] &= stat[k] == pr
        maps[i] = {'x': x, 'cls': cls, 'lstar': lstar, 'closed': closed, 'last': last, 'dir': dirn, 'type': ty,
                   'grid': grid, 'n_cross': len(bps), 'parts0': stat[0],
                   'parts_pos': any(stat[1:])}
    return {'world': name, 's': s, 'm': m, 'stays': stays, 'maps': maps, 'n_bps': len(all_bps),
            'P0': P0, 'P1': P1}


def summarise(fam):
    ms = fam['maps']
    out = {'local': len(ms)}
    out['T_grid'] = {lam: sum(v['grid'][lam][0] for v in ms.values()) for lam in GRID}
    out['T_limit'] = sum(v['last'] for v in ms.values())
    out['classes'] = {c: sum(v['cls'] == c for v in ms.values()) for c in CLASSES}
    ks = [1 / (1 - v['lstar']) for v in ms.values() if v['cls'] == 'onset']
    out['k_star'] = (min(ks), median(ks), max(ks)) if ks else None
    out['k_star_list'] = ks
    out['onset_at_0'] = sum(v['cls'] == 'onset' and v['lstar'] == 0 for v in ms.values())
    out['onset_closed'] = sum(v['cls'] == 'onset' and v['closed'] for v in ms.values())
    out['types'] = {ty: sum(v['type'] == ty for v in ms.values()) for ty in ('trap', 'haven', 'other')}
    out['type_detail'] = {}
    for v in ms.values():
        if v['last']:
            key = f"{v['dir']}, x = {v['x']}"
            out['type_detail'][key] = out['type_detail'].get(key, 0) + 1
    pairs = {frozenset((i, IDX[comp(MAPS[i])])) for i in ms}
    assert all(len(pr) == 2 and all(j in ms for j in pr) for pr in pairs)

    def pair_counts(key):
        c = {'both': 0, 'neither': 0, 'split': 0}
        for pr in pairs:
            n = sum(key(ms[j]) for j in pr)
            c['both' if n == 2 else ('neither' if n == 0 else 'split')] += 1
        return c
    out['pairs'] = len(pairs)
    out['pairs_limit'] = pair_counts(lambda v: v['last'])
    out['pairs_grid'] = {lam: pair_counts(lambda v, lam=lam: v['grid'][lam][0]) for lam in GRID}
    out['dirs_grid'] = {}
    for lam in GRID:
        d = {}
        for v in ms.values():
            if v['grid'][lam][0]:
                key = f"{v['grid'][lam][1]}, x = {v['x']}"
                d[key] = d.get(key, 0) + 1
        out['dirs_grid'][lam] = d
    return out


def fk(x):
    return 'none' if x is None else f'{float(x):.3f}'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--json', default=None)
    args = ap.parse_args()
    print('R-024: stickiness in the other five worlds. Exact (Fractions); synthetic worlds only; no data.')
    print(f'python {sys.version.split()[0]}')
    print("State s's row under both actions becomes (1 - lam)P(s, .) + lam e_s; each visit to s lasts "
          'k = 1/(1 - lam) times as long. Grid lam: ' + ', '.join(str(x) for x in GRID))

    checks = {f'C{k}': True for k in range(1, 7)}
    extra = {'grid status = segment status': True, 'local-choice cases = 5,952': True}
    fams = []
    for name, (P0, P1) in list(FIVE) + [O3W]:
        for s in S:
            fams.append(analyse_family(name, P0, P1, s, checks, extra))
    sums = [summarise(f) for f in fams]

    # C1: lam = 0 reproduces R-022's archive, every family
    for f, sm in zip(fams, sums):
        jw = next(w for w in J22['worlds'] if w['world'] == f['world'])
        names0 = sorted(r.map_name(MAPS[i]) for i, v in f['maps'].items() if v['parts0'])
        checks['C1'] &= sm['local'] == jw['census']['local'] and names0 == sorted(jw['census_myopic_longrun_part_maps'])
    # C5: forced zeros, and O3 at s = 1 is R-023's plateau
    j_o3 = sorted(next(w for w in J22['worlds'] if w['world'] == 'O3')['census_myopic_longrun_part_maps'])
    for f, sm in zip(fams, sums):
        if f['world'] in FORCED_M1 and f['s'] == 1:
            checks['C5'] &= sm['classes']['never'] == sm['local']
        if f['world'] == 'O3' and f['s'] == 1:
            thr = sorted(r.map_name(MAPS[i]) for i, v in f['maps'].items() if v['cls'] == 'throughout')
            checks['C5'] &= thr == j_o3 and sm['classes']['throughout'] + sm['classes']['never'] == sm['local']

    five = [(f, sm) for f, sm in zip(fams, sums) if f['world'] != 'O3']
    tot_local = sum(sm['local'] for _, sm in five)
    extra['local-choice cases = 5,952'] = tot_local == 5952

    print('\nChecks:')
    print(f"C1 lam = 0 reproduces R-022's census in every family (local-choice count, parting maps by name): "
          f"{checks['C1']}")
    print(f"C2 GPT's formula = R-021's solver on the mixed chains, every family, policy, local-choice map, grid lam > 0: "
          f"{checks['C2']}")
    print(f"C3 open states and myopic sets unchanged at every grid lam: {checks['C3']}")
    print(f"C4 every crossing is an exact tie; status agrees at two interior points of every interval: {checks['C4']}")
    print(f"C5 reversing worlds hold state 1 at 7/17 or 3/7 under every policy and its family never parts; "
          f"O3 at s = 1 parts R-023's 176 maps throughout: {checks['C5']}")
    print(f"C6 positive mass everywhere in the five worlds; all support patterns unichain at every grid lam: "
          f"{checks['C6']}")
    print('Extra consistency: ' + ', '.join(f'{k} {v}' for k, v in extra.items()))

    print('\nPer family (world, sticky state s). T = local-choice maps that part.')
    for f, sm in zip(fams, sums):
        if f['world'] == 'O3' and f['s'] == 0:
            print('\nO3, for reference only (not in predictions or the decision):')
        ks = sm['k_star']
        st = ', '.join(f'{float(x):.2f}' for x in f['stays'])
        print(f"\n{f['world']}, s = {f['s']}: local {sm['local']}; base stays in s (a = 0, 1): {st}; "
              f"{f['n_bps']} distinct crossings")
        print('  T at grid: ' + ', '.join(f"{lam}: {sm['T_grid'][lam]}" for lam in GRID) + f"; T(1-) = {sm['T_limit']}")
        print('  classes: ' + ', '.join(f"{c} {sm['classes'][c]}" for c in CLASSES if sm['classes'][c])
              + (f"; onset k*: min {fk(ks[0])}, median {fk(ks[1])}, max {fk(ks[2])}; at lam* = 0: {sm['onset_at_0']}"
                 if ks else ''))
        if sm['T_limit']:
            print(f"  limit types: trap {sm['types']['trap']}, haven {sm['types']['haven']}, other {sm['types']['other']}"
                  f"  ({', '.join(f'{k}: {v}' for k, v in sorted(sm['type_detail'].items()))})")
        print(f"  complement pairs {sm['pairs']}; in the limit: both {sm['pairs_limit']['both']}, "
              f"neither {sm['pairs_limit']['neither']}, split {sm['pairs_limit']['split']}")
        for key, phi in NAMED:
            i = IDX[phi]
            if i not in f['maps']:
                print(f'  {key}: no local choice')
                continue
            v = f['maps'][i]
            kk = (f"; k* {float(1 / (1 - v['lstar'])):.3f} (lam* {v['lstar']})" if v['cls'] == 'onset' else '')
            print(f"  {key}: class {v['cls']}{kk}; limit {v['type'] or 'no parting'}"
                  + (f" ({v['dir']}, x = {v['x']})" if v['last'] else ''))

    # pooled over the five worlds
    T_lim = sum(sm['T_limit'] for _, sm in five)
    types = {ty: sum(sm['types'][ty] for _, sm in five) for ty in ('trap', 'haven', 'other')}
    detail = {}
    for _, sm in five:
        for k, v in sm['type_detail'].items():
            detail[k] = detail.get(k, 0) + v
    cls_tot = {c: sum(sm['classes'][c] for _, sm in five) for c in CLASSES}
    ks_all = [k for _, sm in five for k in sm['k_star_list']]
    pairs_lim = {k: sum(sm['pairs_limit'][k] for _, sm in five) for k in ('both', 'neither', 'split')}
    pairs_grid = {lam: {k: sum(sm['pairs_grid'][lam][k] for _, sm in five) for k in ('both', 'neither', 'split')}
                  for lam in GRID}
    T_grid = {lam: sum(sm['T_grid'][lam] for _, sm in five) for lam in GRID}
    world_parts = {name: any(v['parts_pos'] for f, _ in five if f['world'] == name for v in f['maps'].values())
                   for name, _ in FIVE}
    share = Fr(T_lim, tot_local)
    tr_hv = types['trap'] + types['haven']
    med_k = median(ks_all) if ks_all else None
    print(f'\nPooled over the five worlds (15 families, {tot_local} local-choice cases):')
    print('  T at grid: ' + ', '.join(f'{lam}: {T_grid[lam]}' for lam in GRID) + f'; T(1-) = {T_lim} = {share} '
          f'({float(share):.4f})')
    print('  classes: ' + ', '.join(f'{c} {cls_tot[c]}' for c in CLASSES))
    if ks_all:
        print(f'  onset k*: min {fk(min(ks_all))}, median {fk(med_k)}, max {fk(max(ks_all))} '
              f'({len(ks_all)} onset maps; {sum(sm["onset_at_0"] for _, sm in five)} at lam* = 0)')
    print(f"  limit types: trap {types['trap']}, haven {types['haven']}, other {types['other']}; "
          + ', '.join(f'{k}: {v}' for k, v in sorted(detail.items())))
    print(f"  complement pairs in the limit: both {pairs_lim['both']}, neither {pairs_lim['neither']}, "
          f"split {pairs_lim['split']}")
    print('  pairs splitting at grid lam: ' + ', '.join(f"{lam}: {pairs_grid[lam]['split']}" for lam in GRID))
    print('  worlds where some state\'s stickiness parts a map at some lam > 0: '
          + ', '.join(f'{k} {v}' for k, v in world_parts.items()))

    # O3 at s = 1: limit types against R-023's registered types at q = 1/20
    f_o3 = next(f for f in fams if f['world'] == 'O3' and f['s'] == 1)
    reg = {n: ty for ty, names in J23['registered_types'].items() for n in names}
    agree = sum(1 for i, v in f_o3['maps'].items() if v['last'] and reg.get(r.map_name(MAPS[i])) == v['type'])
    n_lim = sum(v['last'] for v in f_o3['maps'].values())
    print(f"\nO3 at s = 1: limit types agree with R-023's types at q = 1/20 for {agree} of {n_lim} maps")

    preds = {
        'P1': all(world_parts.values()),
        'P2': share >= Fr(1, 5),
        'P3': T_lim >= 1 and 4 * tr_hv >= 3 * T_lim,
        'P4': pairs_lim['split'] >= 1,
        'P5': med_k is not None and med_k <= 5,
    }
    row = 3 if not preds['P1'] else (1 if preds['P3'] else 2)
    print('\nPredictions: ' + ', '.join(f"{k} {'held' if v else 'failed'}" for k, v in preds.items()))
    print(f'Decision: row {row}')
    print('\nOVERALL checks:', 'PASS' if all(checks.values()) and all(extra.values()) else 'FAIL')

    if args.json:
        def famjson(f, sm):
            return {
                'world': f['world'], 's': f['s'], 'local': sm['local'],
                'm': {LAB[p]: str(f['m'][p]) for p in POL}, 'base_stays': [str(x) for x in f['stays']],
                'distinct_crossings': f['n_bps'],
                'T_grid': {str(lam): sm['T_grid'][lam] for lam in GRID}, 'T_limit': sm['T_limit'],
                'classes': sm['classes'], 'onset_at_0': sm['onset_at_0'], 'onset_closed': sm['onset_closed'],
                'k_star': None if sm['k_star'] is None else [str(x) for x in sm['k_star']],
                'limit_types': sm['types'], 'limit_type_detail': sm['type_detail'],
                'pairs': sm['pairs'], 'pairs_limit': sm['pairs_limit'],
                'pairs_grid': {str(lam): sm['pairs_grid'][lam] for lam in GRID},
                'directions_grid': {str(lam): sm['dirs_grid'][lam] for lam in GRID},
                'parting_maps': [{'map': r.map_name(MAPS[i]), 'x': int(v['x']), 'class': v['cls'],
                                  'lambda_star': None if v['lstar'] is None else str(v['lstar']),
                                  'closed_at_lambda_star': v['closed'], 'limit': v['last'],
                                  'direction': v['dir'], 'type': v['type']}
                                 for i, v in sorted(f['maps'].items()) if v['cls'] != 'never'],
            }
        out = {
            'entry': 'R-024', 'python': sys.version.split()[0], 'checks': checks, 'extra_checks': extra,
            'grid': [str(x) for x in GRID],
            'families': [famjson(f, sm) for f, sm in zip(fams, sums)],
            'pooled_five': {'local': tot_local, 'T_grid': {str(lam): T_grid[lam] for lam in GRID}, 'T_limit': T_lim,
                            'share_limit': str(share), 'classes': cls_tot,
                            'k_star': None if not ks_all else [str(min(ks_all)), str(med_k), str(max(ks_all))],
                            'limit_types': types, 'limit_type_detail': detail, 'pairs_limit': pairs_lim,
                            'pairs_grid': {str(lam): pairs_grid[lam] for lam in GRID},
                            'world_parts': world_parts},
            'o3_s1_types_agree_with_r023': [agree, n_lim],
            'evaluation': {'predictions': preds, 'row': row},
        }
        with open(args.json, 'w') as fh:
            json.dump(out, fh, indent=1, sort_keys=False)
            fh.write('\n')


if __name__ == '__main__':
    main()
