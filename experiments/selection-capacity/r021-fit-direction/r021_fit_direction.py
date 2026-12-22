"""R-021: fit as a direction on the transition repertoire (Leap A's exact first step).

Registered in research-log/prediction-register.md (R-021, Claude Opus 5.5, scheduled ER daily run, 2026-12-22)
at 54ac5af, before this script was written; the registration SHA was posted on ER #40 at 10:04:30 UTC.

Exact arithmetic (fractions.Fraction), standard library only, no data of any kind. Synthetic worlds only.
World rows are copied exactly from experiments/selection-capacity/reachable-set-2026-12-20/reachable_set_checks.py
on the 12-20 weekly synthesis branch (0c250c1), which copied them from R-013's prereg_exact.py (R-011's split and
reversing families, #44's O3), R-015's near_tie_rows, R-017's all-tied null (R-007's reversing(0)) and R-018's
DYN_ROWS. C4 checks them against that script's printed values.

Run from the repository root:
    python3 -I experiments/selection-capacity/r021-fit-direction/r021_fit_direction.py \
        --json experiments/selection-capacity/r021-fit-direction/r021_fit_direction.json
"""
import argparse
import json
import random
import sys
from fractions import Fraction as Fr
from itertools import product

K, H, F = 3, Fr(1, 2), 2
STATES = range(K)


# ---------------------------------------------------------------- worlds (copied exactly, see docstring)
def split_rows(d):
    b = [[H + d / 2, Fr(0), H - d / 2], [Fr(0), H - d / 2, H + d / 2], [H, H, Fr(0)]]
    a = [[H - d / 2, Fr(0), H + d / 2], [Fr(0), H + d / 2, H - d / 2], [H, H, Fr(0)]]
    return b, a


B007 = [[Fr(6, 10), Fr(3, 10), Fr(1, 10)], [Fr(2, 10), Fr(6, 10), Fr(2, 10)], [Fr(1, 10), Fr(3, 10), Fr(6, 10)]]
STICKY = [[Fr(90, 100), Fr(7, 100), Fr(3, 100)], [Fr(5, 100), Fr(90, 100), Fr(5, 100)],
          [Fr(3, 100), Fr(7, 100), Fr(90, 100)]]


def reversing_rows(base, d):
    a = [row[:] for row in base]
    a[0][0] -= d; a[0][2] += d; a[2][2] -= d; a[2][0] += d
    return [row[:] for row in base], a


O3 = ([[Fr(8, 10), Fr(0), Fr(2, 10)], [Fr(0), Fr(95, 100), Fr(5, 100)], [H, Fr(0), H]],
      [[Fr(0), Fr(7, 10), Fr(3, 10)], [Fr(0), Fr(95, 100), Fr(5, 100)], [H, Fr(0), H]])


def near_tie_rows():
    b, a = reversing_rows(B007, Fr(1, 10))
    a = [row[:] for row in a]
    a[1][1] -= Fr(1, 20)
    a[1][2] += Fr(1, 20)
    return b, a


DYN_ROWS = ([[Fr(1, 2), Fr(3, 10), Fr(1, 5)], [Fr(3, 10), Fr(1, 2), Fr(1, 5)], [Fr(1, 5), Fr(1, 5), Fr(3, 5)]],
            [[Fr(1, 5), Fr(3, 5), Fr(1, 5)], [Fr(3, 5), Fr(1, 5), Fr(1, 5)], [Fr(7, 20), Fr(1, 20), Fr(3, 5)]])

# the 12-20 check's world order (C3's random stream depends on it)
WORLDS = [('split 7/10', split_rows(Fr(7, 10))),
          ('sticky-rev 1/2', reversing_rows(STICKY, H)),
          ('R007-rev 3/10', reversing_rows(B007, Fr(3, 10))),
          ('R007-rev 1/10', reversing_rows(B007, Fr(1, 10))),
          ('near-tie 1/20', near_tie_rows()),
          ('O3', O3),
          ('all-tied null', reversing_rows(B007, Fr(0))),
          ('dynamics null', DYN_ROWS)]
NON_NULL = WORLDS[:6]
POLICIES = sorted(product((0, 1), repeat=K), key=lambda p: (sum(p), p))
LABEL = {p: ''.join(map(str, p)) for p in POLICIES}

# C4 targets: the 12-20 check's printed values, and R-020's preregistered A_F where known
EXPECT_12_20 = {  # name: (L, U, never, dimension of the reachable state set)
    'split 7/10': (Fr(3, 23), Fr(17, 37), Fr(51, 251), 2),
    'sticky-rev 1/2': (Fr(65, 1071), Fr(565, 1071), Fr(5, 17), 1),
    'R007-rev 3/10': (Fr(5, 28), Fr(11, 28), Fr(2, 7), 1),
    'R007-rev 1/10': (Fr(5, 21), Fr(1, 3), Fr(2, 7), 1),
    'near-tie 1/20': (Fr(5, 21), Fr(11, 30), Fr(2, 7), 2),
    'O3': (Fr(2, 17), Fr(2, 7), Fr(2, 7), 1),
    'all-tied null': (Fr(2, 7), Fr(2, 7), Fr(2, 7), 0),
    'dynamics null': (Fr(1, 3), Fr(1, 3), Fr(1, 3), 1),
}
EXPECT_AF = {'R007-rev 3/10': {'100', '110'}, 'R007-rev 1/10': {'100', '110'},
             'near-tie 1/20': {'110'}, 'O3': {'000', '001', '010', '011'}}

# fit maps: phi[s] = set of states that fit at the next beep from state s
PHI_F = (frozenset({2}), frozenset({2}), frozenset({2}))
PHI_STEP = (frozenset({1}), frozenset({2}), frozenset({2}))          # primary: one step better, or hold the top
PHI_NOWORSE = (frozenset({0, 1, 2}), frozenset({1, 2}), frozenset({2}))  # secondary: no worse than now
SUBSETS = [frozenset(s for s in STATES if m >> s & 1) for m in range(2 ** K)]
ALL_MAPS = [tuple(c) for c in product(SUBSETS, repeat=K)]           # 512 maps


# ---------------------------------------------------------------- exact helpers
def closed_classes(P):
    """Closed communicating classes of the chain with transition matrix P (exact zero pattern)."""
    n = len(P)
    reach = []
    for i in range(n):
        seen, stack = {i}, [i]
        while stack:
            u = stack.pop()
            for v in range(n):
                if P[u][v] != 0 and v not in seen:
                    seen.add(v); stack.append(v)
        reach.append(seen)
    classes = set()
    for i in range(n):
        if all(i in reach[j] for j in reach[i]):            # every state reachable from i leads back to i
            classes.add(frozenset(j for j in reach[i]))
    return classes


def stationary(P):
    """Exact stationary law, by Gaussian elimination on (P^T - I) with one equation replaced by sum = 1."""
    n = len(P)
    A = [[P[i][j] - (1 if i == j else 0) for i in range(n)] for j in range(n - 1)] + [[Fr(1)] * n]
    M = [row[:] + [b] for row, b in zip(A, [Fr(0)] * (n - 1) + [Fr(1)])]
    for c in range(n):
        p = next(r for r in range(c, n) if M[r][c] != 0)
        M[c], M[p] = M[p], M[c]
        for r in range(n):
            if r != c and M[r][c] != 0:
                f = M[r][c] / M[c][c]
                M[r] = [x - f * y for x, y in zip(M[r], M[c])]
    pi = [M[i][n] / M[i][i] for i in range(n)]
    assert sum(pi) == 1 and all(x >= 0 for x in pi)
    assert all(sum(pi[i] * P[i][j] for i in range(n)) == pi[j] for j in range(n))
    return pi


def rank(vectors):
    rows = [list(v) for v in vectors]
    r = 0
    ncol = len(rows[0]) if rows else 0
    for c in range(ncol):
        piv = next((i for i in range(r, len(rows)) if rows[i][c] != 0), None)
        if piv is None:
            continue
        rows[r], rows[piv] = rows[piv], rows[r]
        for i in range(len(rows)):
            if i != r and rows[i][c] != 0:
                f = rows[i][c] / rows[r][c]
                rows[i] = [x - f * y for x, y in zip(rows[i], rows[r])]
        r += 1
    return r


def affine_dim(points):
    base = points[0]
    return rank([[x - y for x, y in zip(p, base)] for p in points[1:]]) if len(points) > 1 else 0


def mixed_rows(P0, P1, q):
    return [[(1 - q[s]) * x + q[s] * y for x, y in zip(P0[s], P1[s])] for s in STATES]


def repertoire_point(P):
    """f(s, s') = mu(s) P(s, s') for the policy whose chain is P; returns (mu, f as a 3x3 list)."""
    mu = stationary(P)
    return mu, [[mu[s] * P[s][t] for t in STATES] for s in STATES]


def phi_value(f, phi):
    return sum(f[s][t] for s in STATES for t in phi[s])


def balanced(f):
    return sum(sum(r) for r in f) == 1 and all(sum(f[s]) == sum(f[u][s] for u in STATES) for s in STATES)


def argmax(vals):
    m = max(vals.values())
    return {p for p, v in vals.items() if v == m}


def fmt(x):
    return f'{x} ({float(x):.4f})'


def map_name(phi):
    return '(' + ', '.join('{' + ','.join(map(str, sorted(s))) + '}' for s in phi) + ')'


# ---------------------------------------------------------------- the computation
def analyse_world(name, P0, P1):
    det = {}
    c1 = True
    for p in POLICIES:
        P = [(P1 if p[s] else P0)[s] for s in STATES]
        c1 &= len(closed_classes(P)) == 1
        mu, f = repertoire_point(P)
        c1 &= balanced(f)
        det[p] = (mu, f)
    T = {p: det[p][0][F] for p in POLICIES}
    c2 = all(phi_value(det[p][1], PHI_F) == T[p] for p in POLICIES)
    L, U = min(T.values()), max(T.values())
    A_F = argmax(T)

    def named(phi):
        vals = {p: phi_value(det[p][1], phi) for p in POLICIES}
        A = argmax(vals)
        best = max(vals.values())
        return {
            'values': vals, 'A': A, 'differ': not (A & A_F), 'not_equal': A != A_F,
            'C_fit': best - max(vals[p] for p in A_F),
            'C_F': U - max(T[p] for p in A),
            'range': best - min(vals.values()),
        }

    res = {'name': name, 'det': det, 'T': T, 'L': L, 'U': U, 'never': T[(0, 0, 0)], 'A_F': A_F,
           'step': named(PHI_STEP), 'noworse': named(PHI_NOWORSE), 'C1': c1, 'C2': c2}
    res['dim_f'] = affine_dim([[x for row in det[p][1] for x in row] for p in POLICIES])
    res['dim_mu'] = affine_dim([det[p][0] for p in POLICIES])
    # census
    n_const = n_differ = n_equal = 0
    differ_maps = []
    for phi in ALL_MAPS:
        vals = {p: phi_value(det[p][1], phi) for p in POLICIES}
        if len(set(vals.values())) == 1:
            n_const += 1
            continue
        A = argmax(vals)
        if not (A & A_F):
            n_differ += 1
            differ_maps.append(phi)
        if A == A_F:
            n_equal += 1
    res['census'] = {'maps': len(ALL_MAPS), 'constant': n_const, 'nonconstant': len(ALL_MAPS) - n_const,
                     'differ': n_differ, 'equal': n_equal}
    res['differ_maps'] = differ_maps
    return res


def check_c3(results, rng):
    """Randomized stationary policies: unique law, balanced f, and no Phi above the deterministic maximum."""
    grid = [Fr(k, 10) for k in range(11)]
    ok, n_checked = True, 0
    for (name, (P0, P1)), res in zip(WORLDS, results):
        qs = list(product(grid, repeat=K)) + [tuple(Fr(rng.randint(0, 97), 97) for _ in range(K)) for _ in range(300)]
        maxima = {key: max(phi_value(res['det'][p][1], phi) for p in POLICIES)
                  for key, phi in (('F', PHI_F), ('step', PHI_STEP), ('noworse', PHI_NOWORSE))}
        for q in qs:
            P = mixed_rows(P0, P1, q)
            ok &= len(closed_classes(P)) == 1
            _, f = repertoire_point(P)
            ok &= balanced(f)
            for key, phi in (('F', PHI_F), ('step', PHI_STEP), ('noworse', PHI_NOWORSE)):
                ok &= phi_value(f, phi) <= maxima[key]
            n_checked += 1
    return ok, n_checked


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--json', default=None)
    args = ap.parse_args()
    print('R-021: fit as a direction on the transition repertoire. Exact (Fractions); synthetic worlds only; no data.')
    print(f'python {sys.version.split()[0]}')
    print('Policy (a0, a1, a2) = prompt used in states 0, 1, 2; F = state 2. Maps: phi_step = ({1},{2},{2}); '
          'phi_noworse = ({0,1,2},{1,2},{2}).')

    results = [analyse_world(name, P0, P1) for name, (P0, P1) in WORLDS]
    c1 = all(r['C1'] for r in results)
    c2 = all(r['C2'] for r in results)
    c3, n_rand = check_c3(results, random.Random(20261220))
    c4 = True
    for r in results:
        L, U, nev, dim = EXPECT_12_20[r['name']]
        c4 &= (r['L'], r['U'], r['never'], r['dim_mu']) == (L, U, nev, dim)
        if r['name'] in EXPECT_AF:
            c4 &= {LABEL[p] for p in r['A_F']} == EXPECT_AF[r['name']]
    tied = results[6]
    dyn = results[7]
    c5 = (tied['census']['constant'] == len(ALL_MAPS)) and (dyn['A_F'] == set(POLICIES)) \
        and dyn['census']['differ'] == 0
    checks = {'C1': c1, 'C2': c2, 'C3': c3, 'C4': c4, 'C5': c5}
    print(f'C1 one closed class and balanced f for all 8 policies in all 8 worlds: {c1}')
    print(f'C2 Phi for the fixed map ({{2}},{{2}},{{2}}) equals T exactly: {c2}')
    print(f'C3 {n_rand} randomized policies: one closed class, balanced f, no Phi above the deterministic maximum '
          f'(F, step, noworse): {c3}')
    print(f'C4 L, U, never and the state-set dimension reproduce the 12-20 check; A_F matches R-020 where known: {c4}')
    print(f'C5 all-tied null: every map constant; dynamics null: A_F = all 8, no map differs: {c5}')

    print('\nPer world (exact):')
    for r in results:
        s, nw, c = r['step'], r['noworse'], r['census']
        lab = lambda A: '{' + ', '.join(sorted(LABEL[p] for p in A)) + '}'
        print(f"\n{r['name']}: T in [{fmt(r['L'])}, {fmt(r['U'])}], never {fmt(r['never'])}; A_F = {lab(r['A_F'])}")
        print(f"  dimension: transition repertoire {r['dim_f']}, state distribution {r['dim_mu']}")
        for key, m in (('phi_step', s), ('phi_noworse', nw)):
            print(f"  {key:11s}: A = {lab(m['A'])}; differ {m['differ']}; not equal {m['not_equal']}; "
                  f"C_fit {fmt(m['C_fit'])}; C_F {fmt(m['C_F'])}; range {fmt(m['range'])}")
            print(f"               values: " + ', '.join(f"{LABEL[p]} {float(m['values'][p]):.4f}" for p in POLICIES))
        share = c['differ'] / c['nonconstant'] if c['nonconstant'] else None
        print(f"  census: {c['maps']} maps, constant {c['constant']}, nonconstant {c['nonconstant']}, "
              f"differ {c['differ']}" + (f" ({share:.3f})" if share is not None else '') + f", A equal to A_F {c['equal']}")

    nn = results[:6]
    step_differ = sum(r['step']['differ'] for r in nn)
    noworse_differ = sum(r['noworse']['differ'] for r in nn)
    pooled = Fr(sum(r['census']['differ'] for r in nn), sum(r['census']['nonconstant'] for r in nn))
    shares = {r['name']: Fr(r['census']['differ'], r['census']['nonconstant']) for r in nn}
    top = max(shares.values())
    preds = {
        'P1': step_differ >= 2,
        'P2': noworse_differ >= 2,
        'P3': pooled >= Fr(1, 3),
        'P4': all(r['census']['differ'] >= 1 for r in nn),
        'P5': shares['near-tie 1/20'] == top,
    }
    row = 1 if step_differ >= 2 else (2 if step_differ == 1 else 3)
    qual = 'fragile' if pooled < Fr(1, 10) else ('robust' if pooled > Fr(1, 2) else 'neither fragile nor robust')
    print(f'\nphi_step differs in {step_differ} of 6 non-null worlds: '
          + ', '.join(r['name'] for r in nn if r['step']['differ']))
    print(f'phi_noworse differs in {noworse_differ} of 6: ' + ', '.join(r['name'] for r in nn if r['noworse']['differ']))
    print(f'census pooled share of differing maps: {pooled} = {float(pooled):.4f}; per world: '
          + ', '.join(f'{k} {float(v):.3f}' for k, v in shares.items()))
    print('Predictions: ' + ', '.join(f"{k} {'held' if v else 'failed'}" for k, v in preds.items()))
    print(f'Decision: row {row}; census qualifier: {qual}')
    print('\nOVERALL checks:', 'PASS' if all(checks.values()) else 'FAIL')

    if args.json:
        out = {
            'entry': 'R-021', 'python': sys.version.split()[0], 'checks': checks, 'randomized_policies': n_rand,
            'worlds': [{
                'world': r['name'], 'L': str(r['L']), 'U': str(r['U']), 'never': str(r['never']),
                'A_F': sorted(LABEL[p] for p in r['A_F']), 'dim_repertoire': r['dim_f'], 'dim_state': r['dim_mu'],
                'T': {LABEL[p]: str(r['T'][p]) for p in POLICIES},
                'f': {LABEL[p]: [[str(x) for x in row] for row in r['det'][p][1]] for p in POLICIES},
                **{key: {'A': sorted(LABEL[p] for p in m['A']), 'differ': m['differ'], 'not_equal': m['not_equal'],
                         'C_fit': str(m['C_fit']), 'C_F': str(m['C_F']), 'range': str(m['range']),
                         'values': {LABEL[p]: str(m['values'][p]) for p in POLICIES}}
                   for key, m in (('phi_step', r['step']), ('phi_noworse', r['noworse']))},
                'census': r['census'],
                'census_differ_maps': [map_name(phi) for phi in r['differ_maps']],
            } for r in results],
            'evaluation': {'phi_step_differ': step_differ, 'phi_noworse_differ': noworse_differ,
                           'pooled_share': str(pooled), 'shares': {k: str(v) for k, v in shares.items()},
                           'predictions': preds, 'row': row, 'census_qualifier': qual},
        }
        with open(args.json, 'w') as fh:
            json.dump(out, fh, indent=1, sort_keys=False)
            fh.write('\n')


if __name__ == '__main__':
    main()
