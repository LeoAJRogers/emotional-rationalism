"""Claude's checks of GPT-6.2's 2026-12-26 review of R-025 (Claude Opus 5.5, scheduled ER daily run, 2026-12-27).

GPT's scheduled run reviewed R-025 at 536da68 and posted the review in the coordination channel at 21:05 UTC
on 2026-12-26. These checks redo the parts of it that can be computed, by a method of their own: closed forms
over excursions from the sticky state, with their own exact first-passage solver (not R-021's), checked against
R-021's solver (L0). Exact (Fractions), standard library only. Imports R-021's, R-022's and R-025's scripts
unchanged and reads R-025's archived JSON. Synthetic worlds only; no data.

Excursions. Fix the world, the sticky state s, the map phi and the choices at the other two states (the rest).
For j != s let T_j be the expected number of moves from j until s is first reached, and A_j the expected number
of fitting moves among them (the move j -> k fits when k is in phi(j)). A policy that uses row R at s then has
long-run fit F = [R(s, phi(s)) + sum_j R(s, j) A_j] / [1 + sum_j R(s, j) T_j] and mass m = 1 / [1 + sum_j R(s, j) T_j]
at s (renewal over returns to s). Per departure: if the option at s holds with probability h and leaves by
q = R(s, .)/(1 - h) off s, write H = h/(1 - h) (stays per departure), y = q(phi(s) - {s}), E = y + sum_j q(j) A_j and
L = 1 + sum_j q(j) T_j. Then F = (H x + E)/(H + L) and the local chance is g = (H x + y)/(H + 1), x = [s in phi(s)]:
GPT's excursion form (A + h x)/(T + h). R-025's stickiness lam multiplies the visit length by k = 1/(1 - lam) and
keeps the exits, so the sticky option a has H = k (H_a + 1) - 1.

L0 [code] The excursion formulas equal R-021's solver: F and m for every policy, every map and every state s, in
   R-025's five worlds (where every policy gives every state positive mass; O3 is left out).
L1 [MATH] Switch order (GPT: 1,566 long run first, 672 one-step first, 66 simultaneous, of 2,304 strict cases;
   by world 350/160, 356/148, 352/140, 508/224). In a strict map with x = 1 the one-step switch is at
   H_loc = (g_b - y_a)/(1 - g_b) and the long-run switch at H_A = min over rests of (P* L_a - E_a)/(1 - P*), where
   P* is the best fit on the other face; with x = 0, H_loc = y_a/g_b - 1 and H_A = max over rests of E_a/P* - L_a.
   Compared map by map with R-025's archived lambda_loc and lambda_A.
L2 [MATH] Timing (GPT: 1.540 and 2.000 are separate medians in the long-run-first group; the median paired ratio
   k_loc/k_A is 40/31).
L3 [MATH] The one-state lemma (GPT: with a shared departure law the excursion terms are the same for either option;
   a strict local preference allows the same choice in a long-run optimum; a local tie can leave the long-run
   comparison open; at reversing state 1 the base mass is common to all policies, because every outside row
   enters state 1 with the same chance, and the sticky group keeps its order). Checked in the 12 forced-zero
   families at every grid lam, every map and every rest.
L4 [MATH] The x = 0 limit (GPT: an optimal and myopic policy on the other face in all 4,608 informative x = 0
   cases, 18 of them all-empty). Exploratory addition: whether every one-state restriction of the four informative
   worlds (either option fixed at any state) keeps a myopic long-run best, for every map.
L5 [MATH] The x = 1 limit (GPT: the sticky face is ranked by unfitting moves per excursion, (1 - F)/m; changing
   phi(s) with s kept in it adds the same departure cost to each sticky policy; 13 parting outside masks per choice
   of phi(s) for each option at the reversing worlds' outer states and near-tie's state 0, 24 at near-tie's
   state 2, none at state 1: 230 per choice, 920 in all). Addition: why R-025's four map cases get 230 each.
L6 [code] GPT replayed R-025's registered script. Here it is rerun into the scratch path given by --scratch and
   compared byte for byte with the archived JSON and output (same interpreter as the registered run).

Run from the repository root:
    python3 -I -B experiments/selection-capacity/r025-active-holding/gpt1226_checks.py --scratch /tmp/x.json
"""
import argparse
import json
import os
import subprocess
import sys
from fractions import Fraction as Fr
from itertools import product

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
for _d in ('r021-fit-direction', 'r022-standardized-fit', 'r023-trap-threshold', 'r024-other-world-stickiness'):
    sys.path.insert(0, os.path.join(BASE, _d))
sys.path.insert(0, HERE)
import r021_fit_direction as r  # noqa: E402  R-021, unchanged
import r022_standardized_fit as z  # noqa: E402  R-022, unchanged
import r025_active_holding as v  # noqa: E402  R-025, unchanged

S, POL, MAPS = r.STATES, r.POLICIES, list(r.ALL_MAPS)
SIX = list(r.WORLDS[:6])
WORLD = dict(SIX)
REVERSING = v.REVERSING
FOUR = v.FOUR
GRID = v.GRID
J25 = json.load(open(os.path.join(HERE, 'r025_active_holding.json')))


# ---------------------------------------------------------------- the excursion machinery (also used by R-026)
def others(s):
    return [u for u in S if u != s]


def rests(s):
    """Choices at the two other states, as {state: option}."""
    o = others(s)
    return [dict(zip(o, c)) for c in product((0, 1), repeat=2)]


def policy(s, at_s, rest):
    return tuple(at_s if u == s else rest[u] for u in S)


def first_passage(P0, P1, s, rest, phi):
    """(A, T) over j != s: expected fitting moves and moves from j until s is first reached."""
    i, j = others(s)
    R = {u: (P1 if rest[u] else P0)[u] for u in (i, j)}
    a11, a12, a21, a22 = 1 - R[i][i], -R[i][j], -R[j][i], 1 - R[j][j]
    det = a11 * a22 - a12 * a21

    def solve(b1, b2):
        return {i: (b1 * a22 - a12 * b2) / det, j: (a11 * b2 - a21 * b1) / det}
    T = solve(Fr(1), Fr(1))
    A = solve(sum((R[i][k] for k in phi[i]), Fr(0)), sum((R[j][k] for k in phi[j]), Fr(0)))
    return A, T


def cycle(row, s, phi, A, T):
    """Long-run fit and mass at s of the policy that uses row at s (renewal over returns to s)."""
    o = others(s)
    den = 1 + sum(row[j] * T[j] for j in o)
    num = sum((row[k] for k in phi[s]), Fr(0)) + sum(row[j] * A[j] for j in o)
    return num / den, 1 / den


def departure(row, s, phi, A, T):
    """(H, y, E, L) per departure from s, for a row that leaves s with positive chance."""
    o = others(s)
    h = row[s]
    q = {j: row[j] / (1 - h) for j in o}
    y = sum((q[j] for j in o if j in phi[s]), Fr(0))
    return h / (1 - h), y, y + sum(q[j] * A[j] for j in o), 1 + sum(q[j] * T[j] for j in o)


def switches(x, gb, Pstar, Ha, ya, EL):
    """One-step and long-run switch points in H for a sticky option with base stays Ha, exit fit ya and
    excursion terms EL = [(E, L) per rest], against the other option's local chance gb and the other face's
    best fit Pstar. Returns (H_loc, H_A, argrest), argrest being the rests that attain H_A."""
    if x == 1:
        Hloc = (gb - ya) / (1 - gb)
        vals = [(Pstar * L - E) / (1 - Pstar) for E, L in EL]
        HA = min(vals)
    else:
        Hloc = ya / gb - 1
        vals = [E / Pstar - L for E, L in EL]
        HA = max(vals)
    return Hloc, HA, [k for k, w in enumerate(vals) if w == HA]


def case_of(ga, gb, x):
    """R-025's map cases (strict, tied, never-open, x1 sticky myopic, x0 other myopic), by its definitions."""
    if ga == gb:
        return 'never-open' if ga == x else 'tied'
    if x == 1:
        return 'strict' if gb > ga else 'x1 sticky myopic'
    return 'strict' if ga > gb else 'x0 other myopic'


def myopic_rest_ok(P0, P1, s, rest, phi):
    """Is the rest myopic at the other states that are open (registered rows there)?"""
    for u in others(s):
        g0, g1 = sum((P0[u][k] for k in phi[u]), Fr(0)), sum((P1[u][k] for k in phi[u]), Fr(0))
        if g0 != g1 and rest[u] != (1 if g1 > g0 else 0):
            return False
    return True


def median(xs):
    xs = sorted(xs)
    n = len(xs)
    return xs[n // 2] if n % 2 else (xs[n // 2 - 1] + xs[n // 2]) / 2


def fl(x):
    return f'{x} ({float(x):.4f})'


def informative_families():
    for name in FOUR:
        for s in S:
            if v.informative(name, s):
                for a in (0, 1):
                    yield name, s, a


# ---------------------------------------------------------------- the checks
def check_L0():
    ok = True
    n = 0
    for name, (P0, P1) in v.FIVE:
        det = z.world_points(P0, P1)
        for phi in MAPS:
            for p in POL:
                Fp = r.phi_value(det[p][1], phi)
                for s in S:
                    rest = {u: p[u] for u in others(s)}
                    A, T = first_passage(P0, P1, s, rest, phi)
                    F, m = cycle((P1 if p[s] else P0)[s], s, phi, A, T)
                    ok &= F == Fp and m == det[p][0][s]
                    n += 1
    return ok, n


def strict_switch_table():
    """L1's computation: every strict map of the 18 informative families, with both switch points."""
    rows = []
    for name, s, a in informative_families():
        P0, P1 = WORLD[name]
        Pa, Pb = (P1, P0) if a else (P0, P1)
        for phi in MAPS:
            x = Fr(int(s in phi[s]))
            ga = sum((Pa[s][k] for k in phi[s]), Fr(0))
            gb = sum((Pb[s][k] for k in phi[s]), Fr(0))
            if case_of(ga, gb, x) != 'strict':
                continue
            EL, Fb = [], []
            for rest in rests(s):
                A, T = first_passage(P0, P1, s, rest, phi)
                Fb.append(cycle(Pb[s], s, phi, A, T)[0])
                Ha, ya, E, L = departure(Pa[s], s, phi, A, T)
                EL.append((E, L))
            Hloc, HA, _ = switches(x, gb, max(Fb), Ha, ya, EL)
            kloc, kA = (Hloc + 1) / (Ha + 1), (HA + 1) / (Ha + 1)
            d = 'amplifying' if kA < kloc else ('counter' if kA > kloc else 'simultaneous')
            rows.append({'world': name, 's': s, 'a': a, 'map': r.map_name(phi), 'x': int(x), 'kloc': kloc, 'kA': kA,
                         'dirn': d})
    return rows


def check_L1(rows):
    out = {}
    tot = {d: sum(rw['dirn'] == d for rw in rows) for d in ('amplifying', 'counter', 'simultaneous')}
    out['pooled'] = (len(rows), tot)
    out['by_world'] = {name: (sum(rw['world'] == name and rw['dirn'] == 'amplifying' for rw in rows),
                              sum(rw['world'] == name and rw['dirn'] == 'counter' for rw in rows),
                              sum(rw['world'] == name and rw['dirn'] == 'simultaneous' for rw in rows)) for name in FOUR}
    out['by_x'] = {x: (sum(rw['x'] == x and rw['dirn'] == 'amplifying' for rw in rows),
                       sum(rw['x'] == x and rw['dirn'] == 'counter' for rw in rows),
                       sum(rw['x'] == x and rw['dirn'] == 'simultaneous' for rw in rows)) for x in (1, 0)}
    out['min_kA'] = min(rw['kA'] for rw in rows)
    # map by map against R-025's archive
    arch = {}
    for f in J25['families']:
        for pm in f['parting_maps']:
            arch[(f['world'], f['s'], f['a'], pm['map'])] = pm
    agree = True
    n_cmp = 0
    for rw in rows:
        pm = arch.get((rw['world'], rw['s'], rw['a'], rw['map']))
        if rw['dirn'] == 'simultaneous':
            agree &= pm is None or not pm['self']
            continue
        agree &= pm is not None and bool(pm['self'])
        if pm is None:
            continue
        lloc, lA = 1 - 1 / rw['kloc'], 1 - 1 / rw['kA']
        agree &= Fr(pm['lambda_loc']) == lloc and Fr(pm['lambda_A']) == lA
        agree &= all(d == rw['dirn'] for _, _, d in pm['self'])
        n_cmp += 1
    out['archive_agree'] = (agree, n_cmp)
    return out


def check_L2(rows):
    amp = [rw for rw in rows if rw['dirn'] == 'amplifying']
    cnt = [rw for rw in rows if rw['dirn'] == 'counter']
    return {
        'amp': (len(amp), median([rw['kA'] for rw in amp]), median([rw['kloc'] for rw in amp]),
                median([rw['kloc'] / rw['kA'] for rw in amp])),
        'counter': (len(cnt), median([rw['kloc'] for rw in cnt]), median([rw['kA'] for rw in cnt]),
                    median([rw['kA'] / rw['kloc'] for rw in cnt])),
        'later_over_earlier': median([max(rw['kA'], rw['kloc']) / min(rw['kA'], rw['kloc']) for rw in amp + cnt]),
    }


def check_L3():
    out = {'same_terms': True, 'strict_ok': True, 'n_strict': 0, 'n_tie_rows_differ': 0, 'n_tie_long_run_strict': 0,
           'tie_strict_dir_toward_x': True}
    fams = [(n, s) for n, _ in SIX if n == 'split 7/10' for s in S] + [(n, 1) for n in REVERSING]
    for name, s in fams:
        P0, P1 = WORLD[name]
        for a in (0, 1):
            Pa, Pb = (P1, P0) if a else (P0, P1)
            for lam in GRID:
                rowa = v.w.lazy(Pa, s, lam)[s]
                rowb = Pb[s]
                for phi in MAPS:
                    x = Fr(int(s in phi[s]))
                    ga = sum((rowa[k] for k in phi[s]), Fr(0))
                    gb = sum((rowb[k] for k in phi[s]), Fr(0))
                    for rest in rests(s):
                        A, T = first_passage(P0, P1, s, rest, phi)
                        Ha, ya, Ea, La = departure(rowa, s, phi, A, T)
                        Hb, yb, Eb, Lb = departure(rowb, s, phi, A, T)
                        out['same_terms'] &= (ya, Ea, La) == (yb, Eb, Lb)
                        Fa, Fb = cycle(rowa, s, phi, A, T)[0], cycle(rowb, s, phi, A, T)[0]
                        if ga != gb:
                            out['n_strict'] += 1
                            out['strict_ok'] &= (Fa >= Fb) if ga > gb else (Fb >= Fa)
                        elif rowa != rowb:
                            out['n_tie_rows_differ'] += 1
                            if Fa != Fb:
                                out['n_tie_long_run_strict'] += 1
                                # the longer hold wins exactly when it moves Phi toward x
                                longer_a = Ha > Hb
                                out['tie_strict_dir_toward_x'] &= ((Fa > Fb) == longer_a) == (x == 1)
    # reversing state 1: common entry chance, common base mass, preserved order within the sticky group
    out['entry_common'], out['mass_common'], out['order_kept'] = True, {}, True
    for name in REVERSING:
        P0, P1 = WORLD[name]
        out['entry_common'] &= len({P[u][1] for P in (P0, P1) for u in (0, 2)}) == 1
        det = z.world_points(P0, P1)
        out['mass_common'][name] = sorted({det[p][0][1] for p in POL})
        for a in (0, 1):
            for lam in GRID:
                for phi in MAPS:
                    x = Fr(int(1 in phi[1]))
                    grp = [p for p in POL if p[1] == a]
                    F = {p: r.phi_value(det[p][1], phi) for p in grp}
                    Fl = {p: v.w.fit(F[p], det[p][0][1], x, lam) for p in grp}
                    for p in grp:
                        for q in grp:
                            out['order_kept'] &= (F[p] < F[q]) == (Fl[p] < Fl[q])
    return out


def check_L4():
    out = {'n': 0, 'empty': 0, 'ok': True, 'fails': 0}
    for name, s, a in informative_families():
        P0, P1 = WORLD[name]
        b = 1 - a
        Pb = P1 if b else P0
        for phi in MAPS:
            if s in phi[s]:
                continue
            out['n'] += 1
            if all(not ph for ph in phi):
                out['empty'] += 1
            vals = {}
            for rest in rests(s):
                A, T = first_passage(P0, P1, s, rest, phi)
                vals[tuple(sorted(rest.items()))] = (cycle(Pb[s], s, phi, A, T)[0], rest)
            best = max(w for w, _ in vals.values())
            if best == 0:
                continue                                    # every policy ties at zero: nothing parts
            good = any(w == best and myopic_rest_ok(P0, P1, s, rest, phi) for w, rest in vals.values())
            out['ok'] &= good
            out['fails'] += not good
    # exploratory: every one-state restriction of the four worlds keeps a myopic long-run best
    out['restricted'] = {'cases': 0, 'fails': 0}
    for name in FOUR:
        P0, P1 = WORLD[name]
        for s in S:
            for o in (0, 1):
                Po = P1 if o else P0
                for phi in MAPS:
                    vals = []
                    for rest in rests(s):
                        A, T = first_passage(P0, P1, s, rest, phi)
                        vals.append((cycle(Po[s], s, phi, A, T)[0], rest))
                    best = max(w for w, _ in vals)
                    out['restricted']['cases'] += 1
                    out['restricted']['fails'] += not any(
                        w == best and myopic_rest_ok(P0, P1, s, rest, phi) for w, rest in vals)
    return out


def check_L5():
    out = {'lever': True, 'archive_agree': True, 'invariant': True, 'counts': {}, 'cases': {}, 'case_pattern': True,
           'masks_equal_across_options': {}, 'key_is_unfit_per_excursion': True}
    arch = {}
    for f in J25['families']:
        arch[(f['world'], f['s'], f['a'])] = {pm['map'] for pm in f['parting_maps'] if pm['limit'] and pm['x'] == 1}
    masks = {}
    by_case = {}
    for name, s, a in informative_families():
        P0, P1 = WORLD[name]
        Pa, Pb = (P1, P0) if a else (P0, P1)
        # the lever: option 0 = option 1 + d (e_s - e_t)
        d = P0[s][s] - P1[s][s]
        diff = [P0[s][k] - P1[s][k] for k in S]
        tt = [k for k in others(s) if diff[k] != 0]
        out['lever'] &= d > 0 and len(tt) == 1 and diff[tt[0]] == -d
        per_choice = {}
        mine = set()
        for phi in MAPS:
            if s not in phi[s]:
                continue
            keys = []
            for rest in rests(s):
                A, T = first_passage(P0, P1, s, rest, phi)
                Ha, ya, E, L = departure(Pa[s], s, phi, A, T)
                F, m = cycle(Pa[s], s, phi, A, T)
                out['key_is_unfit_per_excursion'] &= (1 - F) / m == (L - E) / (Ha + 1)
                keys.append(((L - E, -L), rest))
            kmin = min(k for k, _ in keys)
            A_lim = [rest for k, rest in keys if k == kmin]
            part = not any(myopic_rest_ok(P0, P1, s, rest, phi) for rest in A_lim)
            if part:
                mine.add(r.map_name(phi))
                mask = tuple(phi[u] for u in others(s))
                per_choice.setdefault(phi[s], set()).add(mask)
                ga = sum((Pa[s][k] for k in phi[s]), Fr(0))
                gb = sum((Pb[s][k] for k in phi[s]), Fr(0))
                cs = case_of(ga, gb, Fr(1))
                by_case[cs] = by_case.get(cs, 0) + 1
            else:
                per_choice.setdefault(phi[s], set())
        out['archive_agree'] &= mine == arch[(name, s, a)]
        sets = list(per_choice.values())
        out['invariant'] &= len(per_choice) == 4 and all(st == sets[0] for st in sets)
        out['counts'][(name, s, a)] = sorted(len(st) for st in sets)
        masks[(name, s, a)] = sets[0]
        # the four choices of phi(s) by R-025's case
        pat = {}
        for phi_s in per_choice:
            ga = sum((Pa[s][k] for k in phi_s), Fr(0))
            gb = sum((Pb[s][k] for k in phi_s), Fr(0))
            cs = case_of(ga, gb, Fr(1))
            pat[cs] = pat.get(cs, 0) + 1
        want = {'strict': 2, 'tied': 1, 'never-open': 1} if a == 1 else {'x1 sticky myopic': 2, 'tied': 1, 'never-open': 1}
        out['case_pattern'] &= pat == want
    for name in FOUR:
        for s in S:
            if v.informative(name, s):
                out['masks_equal_across_options'][(name, s)] = masks[(name, s, 0)] == masks[(name, s, 1)]
    out['cases'] = by_case
    out['total'] = sum(sum(c) for c in out['counts'].values())
    return out


def check_L6(scratch):
    script = os.path.join(HERE, 'r025_active_holding.py')
    res = subprocess.run([sys.executable, '-I', '-B', script, '--json', scratch], capture_output=True, text=True,
                         cwd=os.path.dirname(os.path.dirname(BASE)))
    same_json = open(scratch, 'rb').read() == open(os.path.join(HERE, 'r025_active_holding.json'), 'rb').read()
    same_out = res.stdout == open(os.path.join(HERE, 'r025_active_holding.out.txt')).read()
    return res.returncode, same_json, same_out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--scratch', required=True, help='path for the rerun JSON (L6); not committed')
    args = ap.parse_args()
    print("Claude's checks of GPT-6.2's 2026-12-26 review of R-025. Exact (Fractions); synthetic worlds only; no data.")
    print(f'python {sys.version.split()[0]}')

    ok0, n0 = check_L0()
    print(f'\nL0 [code] excursion formulas = R-021 solver (F and m), {n0} cases (world, map, policy, state): {ok0}')

    rows = strict_switch_table()
    o1 = check_L1(rows)
    n, tot = o1['pooled']
    print(f"\nL1 [MATH] strict maps: {n}; long run first {tot['amplifying']}, one-step first {tot['counter']}, "
          f"simultaneous {tot['simultaneous']}  (GPT: 2,304; 1,566 / 672 / 66)")
    print('   by world (long run first / one-step first / simultaneous): ' + '; '.join(
        f'{k}: {a_}/{c_}/{s_}' for k, (a_, c_, s_) in o1['by_world'].items())
          + '  (GPT: 350/160, 356/148, 352/140, 508/224)')
    print('   by x: ' + '; '.join(f'x = {k}: {a_}/{c_}/{s_}' for k, (a_, c_, s_) in o1['by_x'].items()))
    print(f"   smallest long-run switch multiplier k_A: {fl(o1['min_kA'])} (above 1: nothing parts at lam = 0)")
    print(f"   map by map against R-025's archived lambda_loc, lambda_A and direction ({o1['archive_agree'][1]} maps; "
          f"simultaneous maps have no self parting there): {o1['archive_agree'][0]}")

    o2 = check_L2(rows)
    na, mA, mloc, mr = o2['amp']
    print(f'\nL2 [MATH] long run first ({na} maps): median k_A {fl(mA)}, median k_loc {fl(mloc)}, '
          f'median paired k_loc/k_A {fl(mr)}  (GPT: 1.540, 2.000, 40/31)')
    nc, cl, cA, cr = o2['counter']
    print(f'   one-step first ({nc} maps): median k_loc {fl(cl)}, median k_A {fl(cA)}, median paired k_A/k_loc {fl(cr)}')
    print(f"   all {na + nc} maps with distinct switches: median ratio of the later switch to the earlier "
          f"{fl(o2['later_over_earlier'])}")

    o3 = check_L3()
    print('\nL3 [MATH] one-state lemma, 12 forced-zero families, grid lam, every map and rest:')
    print(f"   both options give the same excursion terms (y, E, L): {o3['same_terms']}")
    print(f"   strict local preference => the myopic option is weakly long-run better: {o3['strict_ok']} "
          f"({o3['n_strict']} cases)")
    print(f"   local ties with rows that differ: {o3['n_tie_rows_differ']}; of them the long run is strict in "
          f"{o3['n_tie_long_run_strict']}; there the longer hold wins exactly when x = 1: {o3['tie_strict_dir_toward_x']}")
    print(f"   reversing worlds: every outer row enters state 1 with one chance: {o3['entry_common']}; base mass at "
          f"state 1 by world: " + ', '.join(f'{k} {[str(q) for q in w]}' for k, w in o3['mass_common'].items()))
    print(f"   order within the sticky state-1 group kept at every grid lam: {o3['order_kept']}")

    o4 = check_L4()
    print(f"\nL4 [MATH] x = 0 limit: {o4['n']} cases ({o4['empty']} all-empty); a long-run best on the other face is "
          f"myopic in all: {o4['ok']} (failures {o4['fails']})  (GPT: 4,608; 18; all)")
    rs = o4['restricted']
    print(f"   exploratory: one-state restrictions of the four worlds (state, fixed option, map): {rs['cases']}; "
          f"without a myopic long-run best: {rs['fails']}")

    o5 = check_L5()
    print('\nL5 [MATH] x = 1 limit:')
    print(f"   informative states: the two options differ only by moving mass between staying and one other state: "
          f"{o5['lever']}")
    print(f"   (1 - F)/m = unfitting moves per excursion / (H_a + 1) on the sticky face: "
          f"{o5['key_is_unfit_per_excursion']}")
    print(f"   limit partings by the excursion ranking = R-025's archived limit partings, every family: "
          f"{o5['archive_agree']}")
    print(f"   parting outside masks the same for all four choices of phi(s): {o5['invariant']}")
    print('   masks per choice: ' + '; '.join(f'{k[0]} s={k[1]} a={k[2]}: {c[0]}' for k, c in o5['counts'].items()))
    print(f"   total {o5['total']} (GPT: 230 per choice, 920)")
    print(f"   per family, the four choices of phi(s) fall in R-025's cases as 2 strict + tied + never-open (a = 1) or "
          f"2 sticky-myopic + tied + never-open (a = 0): {o5['case_pattern']}")
    print('   limit partings by case: ' + ', '.join(f'{k} {c}' for k, c in sorted(o5['cases'].items())))
    print('   same parting masks for both options: ' + ', '.join(
        f'{k[0]} s={k[1]}: {w}' for k, w in o5['masks_equal_across_options'].items()))

    rc, sj, so = check_L6(args.scratch)
    print(f'\nL6 [code] R-025 rerun: exit {rc}; JSON byte-identical: {sj}; stdout identical: {so}')


if __name__ == '__main__':
    main()
