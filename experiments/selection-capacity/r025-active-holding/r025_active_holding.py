"""R-025: active holding (which judgment reacts first when one option holds the person longer?).

Registered in research-log/prediction-register.md (R-025, Claude Opus 5.5, scheduled ER daily run, 2026-12-26)
at 51dd955, before this script was written; the registration SHA was posted on ER #40 at 10:12:46 UTC.

Exact arithmetic (fractions.Fraction), standard library only, no data of any kind. Synthetic worlds only.
Imports R-021's, R-022's, R-023's and R-024's registered scripts unchanged, and reads R-022's archived JSON.

The family W_{s,a}(lam), lam in [0, 1): world W with state s's row under option a only replaced by
(1 - lam) P_a(s, .) + lam e_s; option b = 1 - a is unchanged at s. Per face (GPT's lemma on each policy's chain):
Phi_lam(p) = [(1 - lam) F_p + lam m_p x] / [1 - lam + lam m_p] if p[s] = a (the sticky face), else F_p; the mass
at s is m_p / [m_p + (1 - lam)(1 - m_p)] on the sticky face and m_p on the other. At s, option a's local fitting
chance becomes (1 - lam) g_a(s) + lam x. C2 and C3 check these against R-021's solver and R-022's local function.

Run from the repository root:
    python3 -I -B experiments/selection-capacity/r025-active-holding/r025_active_holding.py \
        --json experiments/selection-capacity/r025-active-holding/r025_active_holding.json
"""
import argparse
import json
import os
import sys
from fractions import Fraction as Fr
from itertools import product

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
for _d in ('r021-fit-direction', 'r022-standardized-fit', 'r023-trap-threshold', 'r024-other-world-stickiness'):
    sys.path.insert(0, os.path.join(BASE, _d))
import r021_fit_direction as r  # noqa: E402  R-021, unchanged
import r022_standardized_fit as z  # noqa: E402  R-022, unchanged
import r023_trap_threshold as t  # noqa: E402  R-023, unchanged
import r024_other_world_stickiness as w  # noqa: E402  R-024, unchanged

J22 = json.load(open(os.path.join(BASE, 'r022-standardized-fit', 'r022_standardized_fit.json')))
POL, LAB, S = r.POLICIES, r.LABEL, r.STATES
MAPS = list(r.ALL_MAPS)
IDX = {phi: i for i, phi in enumerate(MAPS)}
GRID = w.GRID
FIVE = r.WORLDS[:5]
O3W = r.WORLDS[5]
REVERSING = ('sticky-rev 1/2', 'R007-rev 3/10', 'R007-rev 1/10')
FOUR = REVERSING + ('near-tie 1/20',)
NAMED = (('phi_step', r.PHI_STEP), ('phi_noworse', r.PHI_NOWORSE))
CLASSES = w.CLASSES
CASES = ('strict', 'tied', 'never-open', 'x1 sticky myopic', 'x0 other myopic')


def informative(name, s):
    return (name in REVERSING and s in (0, 2)) or name == 'near-tie 1/20'


def forced_zero(name, s):
    return name == 'split 7/10' or (name in REVERSING and s == 1)


def active_rows(P0, P1, s, a, lam):
    rows = [P0, P1]
    rows[a] = w.lazy(rows[a], s, lam)
    return rows[0], rows[1]


def phi_l(Fp, mp, x, lam, sticky):
    return w.fit(Fp, mp, x, lam) if sticky else Fp


def mass_l(mp, lam, sticky):
    return mp / (mp + (1 - lam) * (1 - mp)) if sticky else mp


def local_at(g, s, a, x, lam):
    gl = [list(g[0]), list(g[1])]
    gl[a][s] = (1 - lam) * g[a][s] + lam * x
    open_ = [u for u in S if gl[0][u] != gl[1][u]]
    best = {u: (1 if gl[1][u] > gl[0][u] else 0) for u in open_}
    M = {p for p in POL if all(p[u] == best[u] for u in open_)}
    return open_, best, M, gl


def face(P, s, a):
    fs = {p[s] == a for p in P}
    return 'sticky' if fs == {True} else ('other' if fs == {False} else 'both')


def sign(v):
    return (v > 0) - (v < 0)


def crossing(e0, e1):
    """Zero in (0, 1) of the affine numerator (1 - lam) e0 + lam e1, if its end values have strictly opposite signs."""
    if e0 != 0 and e1 != 0 and (e0 > 0) != (e1 > 0):
        return e0 / (e0 - e1)
    return None


class MapCase:
    def __init__(self, F, m, x, g, s, a):
        self.F, self.m, self.x, self.g, self.s, self.a = F, m, x, g, s, a
        self.sticky = {p: p[s] == a for p in POL}

    def vals(self, lam):
        return {p: phi_l(self.F[p], self.m[p], self.x, lam, self.sticky[p]) for p in POL}

    def evaluate(self, lam, masses=False):
        open_, best, M, _ = local_at(self.g, self.s, self.a, self.x, lam)
        v = self.vals(lam)
        A = r.argmax(v)
        out = {'open': bool(open_), 'faceA': face(A, self.s, self.a)}
        if not open_:
            out.update(part=False, self=False, dirn=None, A=A, Mstar=None)
            return out
        bm = max(v[p] for p in M)
        Mstar = {p for p in M if v[p] == bm}
        part = not (A & M)
        fA, fM = out['faceA'], face(Mstar, self.s, self.a)
        slf = part and 'both' not in (fA, fM) and fA != fM
        dirn = None
        if slf:
            amp = (self.x == 1 and fA == 'sticky') or (self.x == 0 and fA == 'other')
            dirn = 'amplifying' if amp else 'counter'
        out.update(part=part, self=slf, dirn=dirn, A=A, Mstar=Mstar, faceM=fM)
        if masses and part:
            ms = {p: mass_l(self.m[p], lam, self.sticky[p]) for p in POL}
            out['dir_mass'] = w.direction(A, Mstar, ms)
        return out

    def breakpoints(self, ties):
        x, F, m, st = self.x, self.F, self.m, self.sticky
        bps = {}
        ga, gb = self.g[self.a][self.s], self.g[1 - self.a][self.s]
        lloc = crossing(ga - gb, x - gb)
        if lloc is not None:
            bps.setdefault(lloc, []).append(('loc', None, None))
        for i, p in enumerate(POL):
            for q in POL[i + 1:]:
                if st[p] and st[q]:
                    dF = F[p] - F[q]
                    N1 = F[p] * m[q] - F[q] * m[p] + x * (m[p] - m[q])
                    lc = crossing(dF, N1)
                elif st[p] != st[q]:
                    pp, qq = (p, q) if st[p] else (q, p)
                    lc = crossing(F[pp] - F[qq], m[pp] * (x - F[qq]))
                else:
                    lc = None
                if lc is not None:
                    bps.setdefault(lc, []).append(('pair', p, q))
        # C4: every breakpoint is an exact tie
        for lc, why in bps.items():
            for kind, p, q in why:
                if kind == 'loc':
                    ties['C4'] &= (1 - lc) * ga + lc * x == gb
                else:
                    ties['C4'] &= phi_l(F[p], m[p], x, lc, st[p]) == phi_l(F[q], m[q], x, lc, st[q])
        return sorted(bps), lloc


def case_of(g, s, a, x):
    ga, gb = g[a][s], g[1 - a][s]
    if ga == gb:
        return 'never-open' if ga == x else 'tied'
    if x == 1:
        return 'strict' if gb > ga else 'x1 sticky myopic'
    return 'strict' if ga > gb else 'x0 other myopic'


def classify(stat):
    """R-024's classes, on the list of segment statuses (point at 0, then interval, point, ..., last interval)."""
    last = stat[-1]
    if not any(stat):
        return 'never', None
    if all(stat):
        return 'throughout', None
    if last:
        j = max(k for k in range(len(stat)) if not stat[k]) + 1
        return ('other', None) if any(stat[:j]) else ('onset', j)
    return 'window', None


def analyse_family(name, P0, P1, det, s, a, checks, forced):
    m = {p: det[p][0][s] for p in POL}
    lazies = {lam: active_rows(P0, P1, s, a, lam) for lam in GRID}
    checks['C1'] &= lazies[Fr(0)] == (P0, P1)
    for lam in GRID:
        checks['C5'] &= t.unichain_all_supports(*lazies[lam])
    lazy_pts = {lam: z.world_points(*lazies[lam]) for lam in GRID if lam > 0}
    for lam, pts in lazy_pts.items():                       # C2 (masses)
        for p in POL:
            checks['C2'] &= pts[p][0][s] == mass_l(m[p], lam, p[s] == a)
    maps = {}
    n_open0 = 0
    for i, phi in enumerate(MAPS):
        g, b, wl, o, open0, best0, M0 = z.local(P0, P1, phi)
        x = Fr(int(s in phi[s]))
        F = {p: r.phi_value(det[p][1], phi) for p in POL}
        for lam, pts in lazy_pts.items():                   # C2 (fit, every map)
            for p in POL:
                checks['C2'] &= r.phi_value(pts[p][1], phi) == phi_l(F[p], m[p], x, lam, p[s] == a)
        for lam in GRID:                                    # C3
            _, _, _, _, open_z, best_z, M_z = z.local(*lazies[lam], phi)
            open_l, best_l, M_l, _ = local_at(g, s, a, x, lam)
            checks['C3'] &= (open_z, best_z, M_z) == (open_l, best_l, M_l)
        n_open0 += bool(open0)
        mc = MapCase(F, m, x, g, s, a)
        bps, lloc = mc.breakpoints(checks)
        ends = [Fr(0)] + bps + [Fr(1)]
        segs = [('pt', Fr(0), mc.evaluate(Fr(0)))]
        for j in range(len(ends) - 1):
            lo, hi = ends[j], ends[j + 1]
            e1 = mc.evaluate((2 * lo + hi) / 3)
            e2 = mc.evaluate((lo + 2 * hi) / 3)
            checks['C4'] &= all(e1[k] == e2[k] for k in ('part', 'self', 'dirn', 'faceA'))
            segs.append(('iv', lo, e1, hi))
            if j < len(ends) - 2:
                segs.append(('pt', hi, mc.evaluate(hi)))
        ever_open = any(sg[2]['open'] for sg in segs)
        if not ever_open:
            continue
        stat = [sg[2]['part'] for sg in segs]
        cls, j = classify(stat)
        lstar = closed = None
        if cls == 'onset':
            lstar, closed = segs[j][1], segs[j][0] == 'pt'
        ivs = [sg for sg in segs if sg[0] == 'iv']
        # A's face along the intervals, and lam_A
        faces = [sg[2]['faceA'] for sg in ivs]
        n_face_changes = sum(1 for u, v in zip(faces, faces[1:]) if u != v)
        lam_A = None
        k = len(faces) - 1
        while k > 0 and faces[k - 1] == faces[-1]:
            k -= 1
        if k > 0:
            lam_A = ivs[k][1]
        elif segs[0][2]['faceA'] != faces[0]:
            lam_A = Fr(0)
        self_ivs = [(sg[1], sg[3], sg[2]['dirn']) for sg in ivs if sg[2]['self']]
        last = ivs[-1][2]
        ltype = ldir = None
        lself = False
        if last['part']:
            A, Mstar = last['A'], last['Mstar']
            lself = last['self']
            if x == 0 and all(p[s] != a for p in A | Mstar):
                ltype = 'restriction'
            else:
                key = {p: (int(p[s] == a), m[p]) for p in POL}
                if min(key[p] for p in A) > max(key[p] for p in Mstar):
                    ldir = 'seek'
                elif max(key[p] for p in A) < min(key[p] for p in Mstar):
                    ldir = 'avoid'
                else:
                    ldir = 'level'
                ltype = 'haven' if (ldir == 'seek' and x == 1) else ('trap' if (ldir == 'avoid' and x == 0) else 'other')
        grid = {}
        for lam in GRID:
            e = mc.evaluate(lam, masses=True)
            grid[lam] = (e['part'], e['self'], e['dirn'], e.get('dir_mass'))
        cs = case_of(g, s, a, x)
        maps[i] = {'x': x, 'case': cs, 'cls': cls, 'lstar': lstar, 'closed': closed, 'open0': bool(open0),
                   'parts0': stat[0], 'ever': any(stat[1:]), 'last': last['part'], 'ltype': ltype, 'ldir': ldir,
                   'lself': lself, 'self_ivs': self_ivs, 'lam_loc': lloc, 'lam_A': lam_A,
                   'n_face_changes': n_face_changes, 'faces': faces, 'grid': grid, 'n_bps': len(bps),
                   'point_only': any(stat[1:]) and not any(sg[2]['part'] for sg in ivs)}
        # F2: the one-state lemma at grid lam, where s's options share their exits
        if forced_zero(name, s):
            for lam in GRID:
                open_l, best_l, M_l, _ = local_at(g, s, a, x, lam)
                if s not in open_l:
                    continue
                v = mc.vals(lam)
                for p in POL:
                    q = tuple(best_l[s] if u == s else p[u] for u in S)
                    forced['F2 one-state lemma'] &= v[q] >= v[p]
    return {'world': name, 's': s, 'a': a, 'm': m, 'maps': maps, 'n_open0': n_open0}


def summarise(fam):
    ms = fam['maps']
    out = {'local': len(ms), 'local_at_0': fam['n_open0']}
    out['T_grid'] = {lam: sum(v['grid'][lam][0] for v in ms.values()) for lam in GRID}
    out['T_limit'] = sum(v['last'] for v in ms.values())
    out['ever'] = sum(v['ever'] for v in ms.values())
    out['classes'] = {c: sum(v['cls'] == c for v in ms.values()) for c in CLASSES}
    out['point_only'] = sum(v['point_only'] for v in ms.values())
    ks = [1 / (1 - v['lstar']) for v in ms.values() if v['cls'] == 'onset']
    out['k_star'] = (min(ks), t.median(ks), max(ks)) if ks else None
    out['k_star_list'] = ks
    out['onset_at_0'] = sum(v['cls'] == 'onset' and v['lstar'] == 0 for v in ms.values())
    out['cases'] = {c: sum(v['case'] == c for v in ms.values()) for c in CASES}
    out['self'] = {}
    for c in CASES:
        amp = sum(v['case'] == c and any(d == 'amplifying' for _, _, d in v['self_ivs']) for v in ms.values())
        cnt = sum(v['case'] == c and any(d == 'counter' for _, _, d in v['self_ivs']) for v in ms.values())
        out['self'][c] = {'amplifying': amp, 'counter': cnt}
    out['types'] = {ty: sum(v['ltype'] == ty for v in ms.values()) for ty in ('haven', 'trap', 'restriction', 'other')}
    out['type_detail'] = {}
    for v in ms.values():
        if v['last']:
            key = f"{v['ltype']}, x = {v['x']}" + (f", {v['ldir']}" if v['ldir'] else '')
            out['type_detail'][key] = out['type_detail'].get(key, 0) + 1
    out['limit_x1'] = sum(v['last'] and v['x'] == 1 for v in ms.values())
    out['limit_x1_haven'] = sum(v['last'] and v['x'] == 1 and v['ltype'] == 'haven' for v in ms.values())
    out['limit_x0'] = sum(v['last'] and v['x'] == 0 for v in ms.values())
    out['limit_self'] = sum(v['lself'] for v in ms.values())
    pairs = {frozenset((i, IDX[w.comp(MAPS[i])])) for i in ms}
    assert all(len(pr) == 2 and all(j in ms for j in pr) for pr in pairs)
    pc = {'both': 0, 'neither': 0, 'split': 0}
    for pr in pairs:
        n = sum(ms[j]['last'] for j in pr)
        pc['both' if n == 2 else ('neither' if n == 0 else 'split')] += 1
    out['pairs'] = len(pairs)
    out['pairs_limit'] = pc
    out['self_grid'] = {lam: {'amplifying': sum(v['grid'][lam][2] == 'amplifying' for v in ms.values()),
                              'counter': sum(v['grid'][lam][2] == 'counter' for v in ms.values())} for lam in GRID}
    # strict maps' switch points, as stay multipliers
    sw = []
    for v in ms.values():
        if v['case'] == 'strict' and v['self_ivs']:
            sw.append((1 / (1 - v['lam_loc']) if v['lam_loc'] is not None else None,
                       1 / (1 - v['lam_A']) if v['lam_A'] is not None else None, v['self_ivs'][0][2]))
    out['strict_switches'] = sw
    return out


def fk(v):
    return 'none' if v is None else f'{float(v):.3f}'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--json', default=None)
    args = ap.parse_args()
    print('R-025: active holding. Exact (Fractions); synthetic worlds only; no data.')
    print(f'python {sys.version.split()[0]}')
    print("State s's row under option a only becomes (1 - lam)P_a(s, .) + lam e_s; option b is unchanged. "
          'Grid lam: ' + ', '.join(str(v) for v in GRID))

    checks = {f'C{k}': True for k in range(1, 6)}
    forced = {'F1 split never parts': True, 'F2 reversing state 1 never parts': True, 'F2 one-state lemma': True,
              'F3 x = 0, other option myopic: never parts': True, 'F3 x = 1, sticky option myopic: no self parting': True,
              'F4 A switches face at most once': True, 'F4 strict maps: self partings exactly between the switches': True,
              'F4 tied maps: self partings all counter': True, 'F4 never-open, x = 1: self partings all amplifying': True,
              'F5 no limit self parting (four worlds)': True, 'F5 x = 0 limit partings are restriction (four worlds)': True,
              'F5 mirror families equal': True}
    fams = []
    for name, (P0, P1) in list(FIVE) + [O3W]:
        det = z.world_points(P0, P1)
        if name != O3W[0]:
            checks['C5'] &= all(det[p][0][u] > 0 for p in POL for u in S)
        for s in S:
            for a in (0, 1):
                fams.append(analyse_family(name, P0, P1, det, s, a, checks, forced))
    sums = [summarise(f) for f in fams]

    # C1: lam = 0 reproduces R-022's archive
    for f, sm in zip(fams, sums):
        jw = next(x for x in J22['worlds'] if x['world'] == f['world'])
        names0 = sorted(r.map_name(MAPS[i]) for i, v in f['maps'].items() if v['parts0'])
        checks['C1'] &= sm['local_at_0'] == jw['census']['local'] and names0 == sorted(jw['census_myopic_longrun_part_maps'])

    # forced-outcome checks
    for f, sm in zip(fams, sums):
        ms = f['maps']
        if f['world'] == 'split 7/10':
            forced['F1 split never parts'] &= sm['ever'] == 0 and not any(v['parts0'] for v in ms.values())
        if f['world'] in REVERSING and f['s'] == 1:
            forced['F2 reversing state 1 never parts'] &= sm['ever'] == 0
        if informative(f['world'], f['s']):
            for v in ms.values():
                if v['case'] == 'x0 other myopic':
                    forced['F3 x = 0, other option myopic: never parts'] &= not v['ever']
                if v['case'] == 'x1 sticky myopic':
                    forced['F3 x = 1, sticky option myopic: no self parting'] &= not v['self_ivs']
                forced['F4 A switches face at most once'] &= v['n_face_changes'] <= 1
                if v['case'] == 'strict':
                    lo, hi = sorted((v['lam_loc'], v['lam_A'])) if v['lam_A'] is not None else (None, None)
                    ok = lo is not None
                    if ok:
                        want = 'amplifying' if v['lam_A'] < v['lam_loc'] else 'counter'
                        ok = all((lo <= a_ and b_ <= hi and d == want) for a_, b_, d in v['self_ivs'])
                        # every interval between the switches is a self parting
                        ok &= bool(v['self_ivs']) == (lo != hi)
                        if v['self_ivs']:
                            ok &= v['self_ivs'][0][0] == lo and v['self_ivs'][-1][1] == hi
                            ok &= all(u[1] == nx[0] for u, nx in zip(v['self_ivs'], v['self_ivs'][1:]))
                    forced['F4 strict maps: self partings exactly between the switches'] &= ok
                if v['case'] == 'tied':
                    forced['F4 tied maps: self partings all counter'] &= all(d == 'counter' for _, _, d in v['self_ivs'])
                if v['case'] == 'never-open' and v['x'] == 1:
                    forced['F4 never-open, x = 1: self partings all amplifying'] &= all(
                        d == 'amplifying' for _, _, d in v['self_ivs'])
                if f['world'] in FOUR and v['last']:
                    forced['F5 no limit self parting (four worlds)'] &= not v['lself']
                    if v['x'] == 0:
                        forced['F5 x = 0 limit partings are restriction (four worlds)'] &= v['ltype'] == 'restriction'

    def fingerprint(sm):
        return (sm['local'], sm['T_limit'], sm['ever'], tuple(sorted(sm['classes'].items())),
                tuple(sm['T_grid'][lam] for lam in GRID), tuple(sorted(sm['types'].items())),
                tuple((c, sm['self'][c]['amplifying'], sm['self'][c]['counter']) for c in CASES))
    for name in REVERSING:
        for a in (0, 1):
            f0 = next(sm for f, sm in zip(fams, sums) if f['world'] == name and f['s'] == 0 and f['a'] == a)
            f2 = next(sm for f, sm in zip(fams, sums) if f['world'] == name and f['s'] == 2 and f['a'] == a)
            forced['F5 mirror families equal'] &= fingerprint(f0) == fingerprint(f2)

    print('\nCode checks:')
    print(f"C1 lam = 0 reproduces R-022's census in every family (local-choice count, parting maps by name): {checks['C1']}")
    print(f"C2 solver = per-face formulas (fit for every map, and mass at s), every policy, grid lam > 0: {checks['C2']}")
    print(f"C3 R-022's local function on the mixed rows = the script's open states and myopic set: {checks['C3']}")
    print(f"C4 every breakpoint is an exact tie; status, self, direction and A's face agree at two interior points: "
          f"{checks['C4']}")
    print(f"C5 positive mass in the five worlds; all support patterns unichain at every grid lam: {checks['C5']}")
    print('Forced-outcome checks (a failure is a finding against the registration\'s derivations):')
    for k, v in forced.items():
        print(f'  {k}: {v}')

    print('\nPer family (world, sticky state s, sticky option a). T = maps that part.')
    for f, sm in zip(fams, sums):
        if f['world'] == 'O3' and f['s'] == 0 and f['a'] == 0:
            print('\nO3, for reference only (not in predictions or the decision):')
        tag = 'informative' if informative(f['world'], f['s']) else ('forced zero' if forced_zero(f['world'], f['s'])
                                                                     else 'reference')
        ks = sm['k_star']
        print(f"\n{f['world']}, s = {f['s']}, a = {f['a']} ({tag}): local {sm['local']} (at lam = 0: {sm['local_at_0']}); "
              f"ever part {sm['ever']}; T(1-) = {sm['T_limit']}")
        print('  T at grid: ' + ', '.join(f"{lam}: {sm['T_grid'][lam]}" for lam in GRID))
        print('  classes: ' + ', '.join(f"{c} {sm['classes'][c]}" for c in CLASSES if sm['classes'][c])
              + (f"; onset k*: min {fk(ks[0])}, median {fk(ks[1])}, max {fk(ks[2])}; at lam* = 0: {sm['onset_at_0']}"
                 if ks else '') + (f"; point-only {sm['point_only']}" if sm['point_only'] else ''))
        print('  cases: ' + ', '.join(f"{c} {sm['cases'][c]}" for c in CASES if sm['cases'][c]))
        selfs = [f"{c}: amp {sm['self'][c]['amplifying']}, counter {sm['self'][c]['counter']}" for c in CASES
                 if sm['self'][c]['amplifying'] or sm['self'][c]['counter']]
        print('  self partings (maps): ' + ('; '.join(selfs) if selfs else 'none'))
        if sm['T_limit']:
            print('  limit types: ' + ', '.join(f"{k} {v}" for k, v in sm['types'].items() if v)
                  + f"  ({', '.join(f'{k}: {v}' for k, v in sorted(sm['type_detail'].items()))})"
                  + f"; pairs: both {sm['pairs_limit']['both']}, split {sm['pairs_limit']['split']} of {sm['pairs']}")
        for key, phi in NAMED:
            i = IDX[phi]
            if i not in f['maps']:
                print(f'  {key}: no local choice')
                continue
            v = f['maps'][i]
            sd = ', '.join(sorted({d for _, _, d in v['self_ivs']})) or 'none'
            print(f"  {key}: case {v['case']}; class {v['cls']}; self {sd}; limit {v['ltype'] or 'no parting'}")

    inf = [(f, sm) for f, sm in zip(fams, sums) if informative(f['world'], f['s'])]
    tot = lambda key: sum(sm[key] for _, sm in inf)  # noqa: E731
    s_amp = sum(sm['self']['strict']['amplifying'] for _, sm in inf)
    s_cnt = sum(sm['self']['strict']['counter'] for _, sm in inf)
    self_by_case = {c: {d: sum(sm['self'][c][d] for _, sm in inf) for d in ('amplifying', 'counter')} for c in CASES}
    cls_tot = {c: sum(sm['classes'][c] for _, sm in inf) for c in CLASSES}
    types = {ty: sum(sm['types'][ty] for _, sm in inf) for ty in ('haven', 'trap', 'restriction', 'other')}
    detail = {}
    for _, sm in inf:
        for k, v in sm['type_detail'].items():
            detail[k] = detail.get(k, 0) + v
    lx1, lx1h, lx0 = tot('limit_x1'), tot('limit_x1_haven'), tot('limit_x0')
    ever = tot('ever')
    by_world = {}
    for f, sm in inf:
        d = by_world.setdefault(f['world'], {'ever': 0, 'strict amp': 0, 'strict counter': 0, 'T(1-)': 0, 'local': 0})
        d['ever'] += sm['ever']
        d['strict amp'] += sm['self']['strict']['amplifying']
        d['strict counter'] += sm['self']['strict']['counter']
        d['T(1-)'] += sm['T_limit']
        d['local'] += sm['local']
    sw = [x for _, sm in inf for x in sm['strict_switches']]
    ks_all = [k for _, sm in inf for k in sm['k_star_list']]
    print(f"\nPooled over the 18 informative families ({tot('local')} local-choice cases):")
    print(f"  ever part {ever}; T(1-) {tot('T_limit')}; T at grid: "
          + ', '.join(f"{lam}: {sum(sm['T_grid'][lam] for _, sm in inf)}" for lam in GRID))
    print('  classes: ' + ', '.join(f'{c} {cls_tot[c]}' for c in CLASSES) + f"; point-only {tot('point_only')}")
    if ks_all:
        print(f'  onset k*: min {fk(min(ks_all))}, median {fk(t.median(ks_all))}, max {fk(max(ks_all))} ({len(ks_all)} onsets)')
    print('  self partings by case (maps): ' + '; '.join(
        f"{c}: amp {self_by_case[c]['amplifying']}, counter {self_by_case[c]['counter']}" for c in CASES))
    print(f'  strict maps: amplifying {s_amp}, counter {s_cnt}')
    if sw:
        amp_sw = [x for x in sw if x[2] == 'amplifying']
        cnt_sw = [x for x in sw if x[2] == 'counter']
        for lab_, xs in (('amplifying', amp_sw), ('counter', cnt_sw)):
            if xs:
                kl = [x[0] for x in xs if x[0] is not None]
                ka = [x[1] for x in xs if x[1] is not None]
                print(f'    {lab_}: median k_loc {fk(t.median(kl))}, median k_A {fk(t.median(ka))} ({len(xs)} maps; '
                      f'k_loc defined {len(kl)}, k_A defined {len(ka)})')
    print(f"  limit types: " + ', '.join(f'{k} {v}' for k, v in types.items()) + '; '
          + ', '.join(f'{k}: {v}' for k, v in sorted(detail.items())))
    print(f'  limit partings with x = 1: {lx1} (havens {lx1h}); with x = 0: {lx0}')
    print('  self partings at grid lam: ' + ', '.join(
        f"{lam}: amp {sum(sm['self_grid'][lam]['amplifying'] for _, sm in inf)}, counter "
        f"{sum(sm['self_grid'][lam]['counter'] for _, sm in inf)}" for lam in GRID))
    pl = {k: sum(sm['pairs_limit'][k] for _, sm in inf) for k in ('both', 'neither', 'split')}
    print(f"  complement pairs in the limit: both {pl['both']}, neither {pl['neither']}, split {pl['split']}")
    print('  per world: ' + '; '.join(f'{k}: ' + ', '.join(f'{kk} {vv}' for kk, vv in v.items())
                                     for k, v in by_world.items()))

    preds = {
        'P1': (s_amp + s_cnt) > 0 and s_amp >= s_cnt,
        'P2': lx1 >= 1 and 4 * lx1h >= 3 * lx1,
        'P3': lx0 >= 1,
        'P4': ever > 0 and 2 * cls_tot['window'] >= ever,
    }
    if s_amp + s_cnt > 0 and s_amp >= 2 * s_cnt:
        row = 1
    elif s_amp + s_cnt > 0 and s_cnt >= 2 * s_amp:
        row = 2
    else:
        row = 3
    print('\nPredictions: ' + ', '.join(f"{k} {'held' if v else 'failed'}" for k, v in preds.items()))
    print(f'Decision: row {row}')
    print('\nOVERALL code checks:', 'PASS' if all(checks.values()) else 'FAIL')
    print('Forced outcomes as derived:', 'ALL HOLD' if all(forced.values()) else 'SOME FAIL')

    if args.json:
        def famjson(f, sm):
            return {
                'world': f['world'], 's': f['s'], 'a': f['a'],
                'role': 'informative' if informative(f['world'], f['s']) else (
                    'forced zero' if forced_zero(f['world'], f['s']) else 'reference'),
                'local': sm['local'], 'local_at_0': sm['local_at_0'], 'm': {LAB[p]: str(f['m'][p]) for p in POL},
                'T_grid': {str(lam): sm['T_grid'][lam] for lam in GRID}, 'T_limit': sm['T_limit'], 'ever': sm['ever'],
                'classes': sm['classes'], 'point_only': sm['point_only'], 'onset_at_0': sm['onset_at_0'],
                'k_star': None if sm['k_star'] is None else [str(v) for v in sm['k_star']],
                'cases': sm['cases'], 'self': sm['self'], 'limit_types': sm['types'],
                'limit_type_detail': sm['type_detail'], 'pairs': sm['pairs'], 'pairs_limit': sm['pairs_limit'],
                'self_grid': {str(lam): sm['self_grid'][lam] for lam in GRID},
                'parting_maps': [{'map': r.map_name(MAPS[i]), 'x': int(v['x']), 'case': v['case'], 'class': v['cls'],
                                  'lambda_star': None if v['lstar'] is None else str(v['lstar']),
                                  'lambda_loc': None if v['lam_loc'] is None else str(v['lam_loc']),
                                  'lambda_A': None if v['lam_A'] is None else str(v['lam_A']),
                                  'self': [[str(a_), str(b_), d] for a_, b_, d in v['self_ivs']],
                                  'limit': v['last'], 'limit_type': v['ltype'], 'limit_direction': v['ldir']}
                                 for i, v in sorted(f['maps'].items()) if v['cls'] != 'never'],
            }
        out = {
            'entry': 'R-025', 'python': sys.version.split()[0], 'checks': checks, 'forced_outcomes': forced,
            'grid': [str(v) for v in GRID],
            'families': [famjson(f, sm) for f, sm in zip(fams, sums)],
            'pooled_informative': {
                'local': tot('local'), 'ever': ever, 'T_limit': tot('T_limit'), 'classes': cls_tot,
                'point_only': tot('point_only'),
                'k_star': None if not ks_all else [str(min(ks_all)), str(t.median(ks_all)), str(max(ks_all))],
                'self_by_case': self_by_case, 'strict': {'amplifying': s_amp, 'counter': s_cnt},
                'limit_types': types, 'limit_type_detail': detail,
                'limit_x1': lx1, 'limit_x1_haven': lx1h, 'limit_x0': lx0, 'pairs_limit': pl, 'by_world': by_world},
            'evaluation': {'predictions': preds, 'row': row},
        }
        with open(args.json, 'w') as fh:
            json.dump(out, fh, indent=1, sort_keys=False)
            fh.write('\n')


if __name__ == '__main__':
    main()
