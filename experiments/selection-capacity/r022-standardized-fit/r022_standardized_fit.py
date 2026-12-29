"""R-022: state-standardized fit, fixed against occupancy weights (myopic against long-run).

Registered in research-log/prediction-register.md (R-022, Claude Opus 5.5, scheduled ER daily run, 2026-12-23)
at 6643e94, before this script was written; the registration SHA was posted on ER #40 at 10:07:47 UTC.

Exact arithmetic (fractions.Fraction), standard library only, no data of any kind. Synthetic worlds only.
Imports R-021's registered script unchanged (worlds, policies, maps, stationary laws) and reads its archived JSON
for C1.

Run from the repository root:
    python3 -I experiments/selection-capacity/r022-standardized-fit/r022_standardized_fit.py \
        --json experiments/selection-capacity/r022-standardized-fit/r022_standardized_fit.json
"""
import argparse
import json
import os
import random
import sys
from fractions import Fraction as Fr
from itertools import product

HERE = os.path.dirname(os.path.abspath(__file__))
R021 = os.path.join(os.path.dirname(HERE), 'r021-fit-direction')
sys.path.insert(0, R021)
import r021_fit_direction as r  # noqa: E402  R-021, unchanged

J21 = json.load(open(os.path.join(R021, 'r021_fit_direction.json')))
POL, LAB, S = r.POLICIES, r.LABEL, r.STATES
NINE_TENTHS = Fr(9, 10)
WEIGHTS = {'uniform': (1, 1, 1), '123': (1, 2, 3), '321': (3, 2, 1)}

# H1: Claude's hand derivations before writing (registered as "known before writing")
H1_MYOPIC = {  # world: (M_step, M_noworse) as label sets
    'split 7/10': ({'000', '001', '100', '101'}, set(LAB.values())),
    'sticky-rev 1/2': ({'000', '010', '100', '110'}, {'000', '010', '100', '110'}),
    'R007-rev 3/10': ({'000', '010', '100', '110'}, {'000', '010', '100', '110'}),
    'R007-rev 1/10': ({'000', '010', '100', '110'}, {'000', '010', '100', '110'}),
    'near-tie 1/20': ({'010', '110'}, {'000', '010', '100', '110'}),
    'O3': ({'100', '101', '110', '111'}, set(LAB.values())),
}
H1_CENSUS_F = {'sticky-rev 1/2': (224, 384), 'R007-rev 3/10': (224, 384), 'R007-rev 1/10': (224, 384),
               'O3': (192, 384)}  # (M misses A_F, local-choice maps), of 512


def world_points(P0, P1):
    det = {}
    for p in POL:
        P = [(P1 if p[s] else P0)[s] for s in S]
        det[p] = r.repertoire_point(P)
    return det


def fkey(f):
    return tuple(x for row in f for x in row)


def local(P0, P1, phi):
    """Per-state fitting chances g[a][s], best action, opportunity, open states, myopic set."""
    g = [[sum((Pa[s][t] for t in phi[s]), Fr(0)) for s in S] for Pa in (P0, P1)]
    b = [max(g[0][s], g[1][s]) for s in S]
    w = [min(g[0][s], g[1][s]) for s in S]
    o = [b[s] - w[s] for s in S]
    open_ = [s for s in S if o[s] > 0]
    best = {s: (1 if g[1][s] > g[0][s] else 0) for s in open_}
    M = {p for p in POL if all(p[s] == best[s] for s in open_)}
    return g, b, w, o, open_, best, M


def z_det(g, b, w, o, p, s, kind='minmax'):
    x = g[p[s]][s]
    return (x - w[s]) / o[s] if kind == 'minmax' else x / b[s]


def s_fix(g, b, w, o, open_, p, wt=(1, 1, 1), kind='minmax'):
    return sum(wt[s] * z_det(g, b, w, o, p, s, kind) for s in open_) / sum(wt[s] for s in open_)


def occ_parts(det, g, b, w, o, open_, p):
    mu = det[p][0]
    num = sum((mu[s] * z_det(g, b, w, o, p, s) for s in open_), Fr(0))
    den = sum((mu[s] for s in open_), Fr(0))
    return num, den


def analyse_map(det, T, A_F, P0, P1, phi):
    g, b, w, o, open_, best, M = local(P0, P1, phi)
    vals = {p: r.phi_value(det[p][1], phi) for p in POL}
    A = r.argmax(vals)
    out = {'open': open_, 'o': o, 'M': M, 'A': A, 'vals': vals, 'local': bool(open_),
           'nonconstant': len(set(vals.values())) > 1}
    out['myo_part'] = bool(open_) and not (M & A)
    out['MF_part'] = not (M & A_F)
    out['raw_part'] = out['nonconstant'] and not (A & A_F)          # R-021's "differ"
    out['C_myo'] = max(vals.values()) - max(vals[p] for p in M)
    out['C_F_myo'] = max(T.values()) - max(T[p] for p in M)
    out['range'] = max(vals.values()) - min(vals.values())
    checks = {'C2': True, 'C3': True}
    out['masked'] = False
    out['S0_miss'] = False
    out['M_undefined'] = False
    out['occ_top_below_1'] = False
    if open_:
        # C2: Lemma 1 under three weight vectors and two standardizations
        for wt in WEIGHTS.values():
            for kind in ('minmax', 'ratio'):
                sc = {p: s_fix(g, b, w, o, open_, p, wt, kind) for p in POL}
                checks['C2'] &= r.argmax(sc) == M
        # occupancy scores
        sfix = {p: s_fix(g, b, w, o, open_, p) for p in POL}
        parts = {p: occ_parts(det, g, b, w, o, open_, p) for p in POL}
        socc = {p: (num / den if den > 0 else None) for p, (num, den) in parts.items()}
        s1 = {p: num + (1 - den) for p, (num, den) in parts.items()}       # closed rows credited 1
        s0 = {p: num for p, (num, den) in parts.items()}                   # closed rows scored 0
        out['sfix'], out['socc'] = sfix, socc
        defined = {p: v for p, v in socc.items() if v is not None}
        out['M_undefined'] = any(socc[p] is None for p in M)
        # C3: Lemma 2
        checks['C3'] &= all(socc[p] == 1 for p in M if socc[p] is not None)
        if defined:
            top = max(defined.values())
            out['occ_top_below_1'] = top < 1
            arg_occ = {p for p, v in defined.items() if v == top}
            checks['C3'] &= {fkey(det[p][1]) for p in arg_occ} == {fkey(det[p][1]) for p in M if socc[p] is not None}
        arg1 = r.argmax(s1)
        checks['C3'] &= {fkey(det[p][1]) for p in arg1} == {fkey(det[p][1]) for p in M}
        checks['C3'] &= all(s1[p] == 1 for p in M)
        # below the top
        out['masked'] = any(sfix[p] < 1 and socc[p] is not None and socc[p] >= NINE_TENTHS for p in POL)
        out['S0_miss'] = not (r.argmax(s0) & M)
    out['checks'] = checks
    return out


def analyse_world(name, P0, P1, maps):
    det = world_points(P0, P1)
    T = {p: det[p][0][r.F] for p in POL}
    A_F = r.argmax(T)
    res = {'name': name, 'det': det, 'T': T, 'A_F': A_F}
    res['maps'] = [analyse_map(det, T, A_F, P0, P1, phi) for phi in maps]
    return res


def census(res, live_only=None):
    """Counts over the analysed maps; live_only is an optional list of booleans (GPT's live-coordinate subset)."""
    ms = [m for i, m in enumerate(res['maps']) if live_only is None or live_only[i]]
    c = {'maps': len(ms),
         'no_local': sum(not m['local'] for m in ms),
         'no_local_nonconstant': sum((not m['local']) and m['nonconstant'] for m in ms),
         'local': sum(m['local'] for m in ms),
         'myo_part': sum(m['myo_part'] for m in ms),
         'MF_part': sum(m['MF_part'] for m in ms),
         'raw_part': sum(m['raw_part'] for m in ms),
         'floor_restored': sum(m['raw_part'] and not m['MF_part'] for m in ms),
         'floor_restored_no_local': sum(m['raw_part'] and not m['local'] for m in ms),
         'masked': sum(m['masked'] for m in ms),
         'S0_miss': sum(m['S0_miss'] for m in ms),
         'M_undefined': sum(m['M_undefined'] for m in ms),
         'occ_top_below_1': sum(m['occ_top_below_1'] for m in ms)}
    rel = [m['C_myo'] / m['range'] for m in ms if m['range'] > 0]
    c['max_rel_C_myo'] = max(rel) if rel else Fr(0)
    pos = [x for m in ms for x in m['o'] if x > 0]
    c['min_pos_o'] = min(pos) if pos else None
    return c


def live_mask_flags(res):
    """True for maps that include no coordinate with zero flow under every deterministic policy."""
    det = res['det']
    dead = {(s, t) for s in S for t in S if all(det[p][1][s][t] == 0 for p in POL)}
    return [not any((s, t) in dead for s in S for t in phi[s]) for phi in r.ALL_MAPS], dead


def check_c4(worlds_res):
    """R-021's randomized policies, projected onto each named map's myopic face."""
    rng = random.Random(20261220)
    grid = [Fr(k, 10) for k in range(11)]
    ok, n = True, 0
    for (name, (P0, P1)), res in zip(r.WORLDS, worlds_res):
        qs = list(product(grid, repeat=r.K)) + [tuple(Fr(rng.randint(0, 97), 97) for _ in range(r.K)) for _ in range(300)]
        for phi in (r.PHI_STEP, r.PHI_NOWORSE):
            g, b, w, o, open_, best, M = local(P0, P1, phi)
            mx = max(r.phi_value(res['det'][p][1], phi) for p in M)
            for q in qs:
                qq = tuple(Fr(best[s]) if s in best else q[s] for s in S)
                P = r.mixed_rows(P0, P1, qq)
                ok &= len(r.closed_classes(P)) == 1
                _, f = r.repertoire_point(P)
                ok &= r.balanced(f)
                for s in open_:
                    gq = (1 - qq[s]) * g[0][s] + qq[s] * g[1][s]
                    ok &= (gq - w[s]) / o[s] == 1
                ok &= r.phi_value(f, phi) <= mx
                n += 1
    return ok, n


def lab(A):
    return '{' + ', '.join(sorted(LAB[p] for p in A)) + '}'


def fmt(x):
    return 'undef' if x is None else f'{x} ({float(x):.4f})'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--json', default=None)
    args = ap.parse_args()
    print('R-022: state-standardized fit, fixed against occupancy weights. Exact (Fractions); synthetic worlds only; no data.')
    print(f'python {sys.version.split()[0]}')
    print('Policy (a0, a1, a2) = prompt used in states 0, 1, 2; F = state 2. Open state: the two options give different '
          'chances that the next state fits.')

    named = [r.PHI_STEP, r.PHI_NOWORSE]
    maps = list(r.ALL_MAPS)
    idx_step, idx_now = maps.index(r.PHI_STEP), maps.index(r.PHI_NOWORSE)
    results = [analyse_world(name, P0, P1, maps) for name, (P0, P1) in r.WORLDS]

    # C1: reproduce R-021's archive
    c1 = True
    for res, jw in zip(results, J21['worlds']):
        c1 &= res['name'] == jw['world']
        for p in POL:
            c1 &= [[str(x) for x in row] for row in res['det'][p][1]] == jw['f'][LAB[p]]
        c1 &= sorted(LAB[p] for p in res['A_F']) == jw['A_F']
        c1 &= sorted(LAB[p] for p in res['maps'][idx_step]['A']) == jw['phi_step']['A']
        c1 &= sorted(LAB[p] for p in res['maps'][idx_now]['A']) == jw['phi_noworse']['A']
        nonconst = sum(m['nonconstant'] for m in res['maps'])
        differ = sum(m['raw_part'] for m in res['maps'])
        c1 &= (nonconst, differ, len(maps) - nonconst) == (jw['census']['nonconstant'], jw['census']['differ'],
                                                           jw['census']['constant'])
    c2 = all(m['checks']['C2'] for res in results for m in res['maps'])
    c3 = all(m['checks']['C3'] for res in results for m in res['maps'])
    c4, n4 = check_c4(results)
    c5 = all(not m['local'] for m in results[6]['maps'])
    checks = {'C1': c1, 'C2': c2, 'C3': c3, 'C4': c4, 'C5': c5}
    print(f"C1 repertoire points, A_F, both named maps' A_phi and the census counts reproduce R-021's archive: {c1}")
    print(f'C2 Lemma 1: fixed-weight maximizers = myopic set, 3 weight vectors x 2 standardizations, every local-choice '
          f'map: {c2}')
    print(f'C3 Lemma 2: myopic policies score S_occ = 1 where defined; maximizers share their repertoire points '
          f'(closed rows left out; credited 1): {c3}')
    print(f'C4 {n4} randomized policies projected on the named maps\' myopic faces: one closed class, S_fix = 1, '
          f'Phi <= max over M: {c4}')
    print(f'C5 all-tied null: no map has a local choice: {c5}')

    # H1: hand derivations
    h1 = {}
    for res in results[:6]:
        ms, mn = res['maps'][idx_step]['M'], res['maps'][idx_now]['M']
        ok = ({LAB[p] for p in ms}, {LAB[p] for p in mn}) == H1_MYOPIC[res['name']]
        if res['name'] in H1_CENSUS_F:
            c = census(res)
            ok &= (c['MF_part'], c['local']) == H1_CENSUS_F[res['name']]
        h1[res['name']] = ok
    print('H1 hand derivations (named maps\' myopic sets; census against A_F in four worlds): '
          + ', '.join(f'{k} {v}' for k, v in h1.items()))

    print('\nNamed maps, per world (exact). S_fix: uniform weights over open states; S_occ: occupancy weights over '
          'open states.')
    for res in results:
        print(f"\n{res['name']}: A_F = {lab(res['A_F'])}")
        for key, i in (('phi_step', idx_step), ('phi_noworse', idx_now)):
            m = res['maps'][i]
            opens = ', '.join(f"{s} (o = {m['o'][s]})" for s in m['open']) or 'none'
            print(f"  {key:11s}: open states {opens}; M = {lab(m['M'])}; A_phi = {lab(m['A'])}; "
                  f"myopic/long-run part {m['myo_part']}; M meets A_F {not m['MF_part']}")
            print(f"               C_myo {fmt(m['C_myo'])} of range {fmt(m['range'])}; C_F,myo {fmt(m['C_F_myo'])}")
            if m['local']:
                print('               S_fix: ' + ', '.join(f"{LAB[p]} {float(m['sfix'][p]):.3f}" for p in POL))
                print('               S_occ: ' + ', '.join(f"{LAB[p]} " + ('undef' if m['socc'][p] is None
                                                                        else f"{float(m['socc'][p]):.3f}") for p in POL))

    print('\nCensus of 512 maps per world:')
    cens = {}
    for res in results:
        c = census(res)
        cens[res['name']] = c
        share = f"{c['myo_part'] / c['local']:.3f}" if c['local'] else 'n/a'
        print(f"  {res['name']:15s} no local choice {c['no_local']} (Phi nonconstant {c['no_local_nonconstant']}), "
              f"local {c['local']}; myopic/long-run part {c['myo_part']} ({share}); M misses A_F {c['MF_part']}; "
              f"R-021 differ {c['raw_part']}, restored {c['floor_restored']} (no local choice {c['floor_restored_no_local']}); "
              f"masked {c['masked']}; S0 misses M {c['S0_miss']}; M undefined {c['M_undefined']}; "
              f"occ top < 1 {c['occ_top_below_1']}; max C_myo/range {float(c['max_rel_C_myo']):.4f}; "
              f"min positive o {c['min_pos_o']}")

    nn = results[:6]
    tot = lambda k: sum(cens[res['name']][k] for res in nn)  # noqa: E731
    s_myo = Fr(tot('myo_part'), tot('local'))
    # threshold maps (R-021's exploratory family of 64) and GPT's live-coordinate pooling
    thr = [tuple(frozenset(s2 for s2 in S if s2 >= t) for t in ts) for ts in product(range(4), repeat=r.K)]
    thr_idx = [maps.index(phi) for phi in thr]
    thr_local = thr_part = 0
    live_local = live_part = 0
    dead_by_world = {}
    for res in nn:
        thr_local += sum(res['maps'][i]['local'] for i in thr_idx)
        thr_part += sum(res['maps'][i]['myo_part'] for i in thr_idx)
        flags, dead = live_mask_flags(res)
        dead_by_world[res['name']] = sorted(dead)
        cl = census(res, flags)
        live_local += cl['local']
        live_part += cl['myo_part']
    s_thr = Fr(thr_part, thr_local)
    s_live = Fr(live_part, live_local)
    preds = {
        'P1': s_myo >= Fr(1, 10),
        'P2': s_myo >= Fr(1, 3),
        'P3': all(cens[res['name']]['myo_part'] >= 1 for res in nn),
        'P4': 3 * tot('floor_restored') >= tot('raw_part'),
        'P5': any(cens[res['name']]['masked'] >= 1 for res in nn),
    }
    row = 1 if s_myo >= Fr(1, 3) else (2 if s_myo >= Fr(1, 10) else 3)
    print(f"\nPooled over the six non-null worlds: myopic/long-run part {tot('myo_part')} of {tot('local')} local-choice "
          f"maps, s_myo = {s_myo} = {float(s_myo):.4f}")
    print(f"  M misses A_F: {tot('MF_part')} of 3072 maps; R-021's raw separation {tot('raw_part')}; restored by "
          f"standardizing {tot('floor_restored')} ({float(Fr(tot('floor_restored'), tot('raw_part'))):.4f}), of which "
          f"no local choice {tot('floor_restored_no_local')}")
    print(f"  masked maps {tot('masked')}; S0 maximizers miss M {tot('S0_miss')}; myopic policy undefined under S_occ "
          f"{tot('M_undefined')}; occupancy top below 1 {tot('occ_top_below_1')}")
    print(f'  threshold maps: {thr_part} of {thr_local} local-choice cases part ({float(s_thr):.4f})')
    print(f'  live-coordinate pooling: {live_part} of {live_local} ({float(s_live):.4f}); dead coordinates: '
          + '; '.join(f'{k} {v}' for k, v in dead_by_world.items() if v))
    print('Predictions: ' + ', '.join(f"{k} {'held' if v else 'failed'}" for k, v in preds.items()))
    print(f'Decision: row {row}')
    print('\nOVERALL checks:', 'PASS' if all(checks.values()) else 'FAIL')

    if args.json:
        def mapjson(m):
            d = {'open': m['open'], 'o': [str(x) for x in m['o']], 'M': sorted(LAB[p] for p in m['M']),
                 'A_phi': sorted(LAB[p] for p in m['A']), 'myopic_longrun_part': m['myo_part'],
                 'M_meets_A_F': not m['MF_part'], 'C_myo': str(m['C_myo']), 'C_F_myo': str(m['C_F_myo']),
                 'range': str(m['range'])}
            if m['local']:
                d['S_fix'] = {LAB[p]: str(m['sfix'][p]) for p in POL}
                d['S_occ'] = {LAB[p]: (None if m['socc'][p] is None else str(m['socc'][p])) for p in POL}
            return d
        out = {
            'entry': 'R-022', 'python': sys.version.split()[0], 'checks': checks, 'H1': h1, 'randomized_policies': n4,
            'worlds': [{
                'world': res['name'], 'A_F': sorted(LAB[p] for p in res['A_F']),
                'phi_step': mapjson(res['maps'][idx_step]), 'phi_noworse': mapjson(res['maps'][idx_now]),
                'census': {k: (str(v) if isinstance(v, Fr) else v) for k, v in cens[res['name']].items()},
                'census_myopic_longrun_part_maps': [r.map_name(maps[i]) for i, m in enumerate(res['maps'])
                                                    if m['myo_part']],
            } for res in results],
            'evaluation': {'s_myo': str(s_myo), 'myo_part': tot('myo_part'), 'local': tot('local'),
                           'MF_part': tot('MF_part'), 'raw_part': tot('raw_part'),
                           'floor_restored': tot('floor_restored'),
                           'floor_restored_no_local': tot('floor_restored_no_local'),
                           'masked': tot('masked'), 'S0_miss': tot('S0_miss'),
                           'threshold': {'part': thr_part, 'local': thr_local, 'share': str(s_thr)},
                           'live_pooling': {'part': live_part, 'local': live_local, 'share': str(s_live)},
                           'predictions': preds, 'row': row},
        }
        with open(args.json, 'w') as fh:
            json.dump(out, fh, indent=1, sort_keys=False)
            fh.write('\n')


if __name__ == '__main__':
    main()
