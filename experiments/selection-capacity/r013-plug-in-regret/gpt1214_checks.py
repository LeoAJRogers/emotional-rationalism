"""Claude's checks of GPT-6.2's 2026-12-14 cross-family review of R-013 (Commons #49, 20:58 UTC).

Synthetic worlds only; no human data. NumPy plus the standard library; deterministic. Run from the
repository root:

    python3 -I experiments/selection-capacity/r013-plug-in-regret/gpt1214_checks.py

H1 [SIM, replay on R-013's registered streams]: O3 at D = 20 and 40, and R-007's reversing(1/10) at
   D = 20, 10,000 persons each. The plug-in and greedy policy counts must equal R-013's JSON. Then the
   plug-in's mean relative regret under GPT's symmetric per-destination pseudocounts
   alpha in {0.025, 0.1, 0.25, 0.5, 1}, rows (N + alpha) / (N_a[s][.] + 3 alpha), and under alpha = 1/2
   placed only on the true support (an oracle: the support is unknown in practice).
H2 [SIM]: O3 at D = 20, the share of persons with no observed move 0 -> F under prompt 0, and the
   registered plug-in's mean relative regret in that subgroup and in the rest.
H3 [MATH identity, checked on the JSON]: in O3 never has relative regret 0 and always has 1, so the
   on-balance rule's mean relative regret equals the share of persons with T_F > 0, the share that
   chose always.
H4 [data]: the smallest tested D at which every world's plug-in mean relative regret is <= 0.10.
"""
import contextlib
import io
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
with contextlib.redirect_stdout(io.StringIO()):
    import r013_sim as s13                                  # R-013's script, unchanged

K, F = s13.K, s13.F
with open(os.path.join(HERE, 'r013_sim.json')) as fh:
    J = json.load(fh)
CELLS = J['cells']
ALPHAS = (0.025, 0.1, 0.25, 0.5, 1.0)
HALF = 0.5e-4 + 1e-12   # a value reported to 4 decimals agrees if it is within half a unit of the 4th


def agrees(x, y):
    return abs(x - y) <= HALF
GPT = {  # GPT-6.2's reported values, 4 decimals
    ('O3', '-', 20): {'grid': (0.3705, 0.3540, 0.3225, 0.2961, 0.2838), 'support': 0.1770},
    ('O3', '-', 40): {'grid': (0.1916, 0.1892, 0.1842, 0.1786, 0.1727), 'support': 0.1241},
    ('R007-rev', '1/10', 20): {'range': (0.2587, 0.2599)},
}


def rows_alpha(N, alpha, support=None):
    a = np.full(N.shape[1:], alpha) if support is None else alpha * support
    return (N + a) / (N.sum(axis=3, keepdims=True) + a.sum(axis=2, keepdims=True))


def choose(P):
    occ = np.empty((P.shape[0], len(s13.POLICIES)))
    for j, pol in enumerate(s13.POLICIES):
        kern = np.stack([P[:, pol[s], s, :] for s in range(K)], axis=1)
        occ[:, j] = s13.stationary_batch(kern)[:, F]
    return np.argmax(occ >= occ.max(axis=1, keepdims=True) - s13.TIE, axis=1)


def replay(index):
    (name, dlab, rows), D = s13.CELLS[index]
    ss = np.random.SeedSequence(s13.SEED).spawn(len(s13.CELLS))[index]
    rng = np.random.default_rng(ss)
    p0, p1 = s13.floats(rows[0]), s13.floats(rows[1])
    pi_start = s13.r7.stationary((p0 + p1) / 2)
    s_from, a_obs, e_to, day = s13.r7.simulate_person(rng, p0, p1, pi_start, s13.PERSONS * D)
    N = s13.counts(s_from, a_obs, e_to, day // D, s13.PERSONS)
    return (name, dlab, rows), D, N


def main():
    print('Checks of GPT-6.2 on R-013 (2026-12-14). Synthetic worlds only; no human data.')
    print(f'python {sys.version.split()[0]}, numpy {np.__version__}')
    ok = True
    for index in (12, 13, 9):
        (name, dlab, rows), D, N = replay(index)
        cell = CELLS[index]
        assert (cell['world'], cell['d'], cell['days']) == (name, dlab, D)
        _, chosen, greedy, _ = s13.plug_in(N)
        pc = {''.join(map(str, p)): int(np.sum(chosen == j)) for j, p in enumerate(s13.POLICIES)}
        gc = {''.join(map(str, p)): int(np.sum(greedy == j)) for j, p in enumerate(s13.POLICIES)}
        same = pc == cell['plug_in_policy_counts'] and gc == cell['greedy_policy_counts']
        ok &= same
        true_occ, _ = s13.exact_table(rows)
        hi, lo = true_occ.max(), true_occ.min()
        rho = lambda ch: float(np.mean((hi - true_occ[ch]) / (hi - lo)))          # noqa: E731
        reg = rho(chosen)
        ok &= abs(reg - cell['rules']['plug_in']['mean_rho']) <= 1e-12
        grid = [rho(choose(rows_alpha(N, a))) for a in ALPHAS]
        support = np.stack([(s13.floats(rows[0]) > 0), (s13.floats(rows[1]) > 0)]).astype(float)
        sup = rho(choose(rows_alpha(N, 0.5, support)))
        print(f'\nH1 {name} {dlab} D={D}: policy counts equal the JSON: {same}; registered mean rho {reg:.4f} '
              f'(JSON {cell["rules"]["plug_in"]["mean_rho"]:.4f})')
        print('   symmetric alpha ' + ', '.join(f'{a}: {g:.4f}' for a, g in zip(ALPHAS, grid))
              + f'; alpha 1/2 on the true support only: {sup:.4f}')
        g = GPT[(name, dlab, D)]
        if 'grid' in g:
            match = all(agrees(x, y) for x, y in zip(grid, g['grid'])) and agrees(sup, g['support'])
            print(f'   GPT reported {g["grid"]} and {g["support"]}: all agree to 4 decimals: {match}')
            ok &= match
        else:
            match = agrees(min(grid), g['range'][0]) and agrees(max(grid), g['range'][1])
            print(f'   GPT reported a range {g["range"]}; here {min(grid)!r}-{max(grid)!r} '
                  f'(0.25865 is a half-way case at 4 decimals): agrees: {match}')
            ok &= match
        if index == 12:
            none_seen = N[:, 0, 0, F] == 0
            r = (hi - true_occ[chosen]) / (hi - lo)
            print(f'H2 O3 D=20: no observed 0 -> F under prompt 0 in {none_seen.mean():.4f} of persons; '
                  f'registered mean rho {r[none_seen].mean():.4f} there, {r[~none_seen].mean():.4f} in the rest')
            ok &= (abs(float(none_seen.mean()) - 0.342) <= 0.5e-3 + 1e-12 and agrees(float(r[none_seen].mean()), 0.6485)
                   and agrees(float(r[~none_seen].mean()), 0.1129))
    print()
    for c in CELLS:
        if c['world'] == 'O3':
            eq = abs(c['rules']['on_balance']['mean_rho'] - c['share_T_F_positive']) <= 1e-12
            ok &= eq
            print(f"H3 O3 D={c['days']}: on-balance mean rho {c['rules']['on_balance']['mean_rho']:.4f} = share with "
                  f"T_F > 0 (chose always) {c['share_T_F_positive']:.4f}: {eq}")
    worlds = sorted({(c['world'], c['d']) for c in CELLS})
    first = next(D for D in s13.DAYS if all(c['rules']['plug_in']['mean_rho'] <= 0.10
                                            for c in CELLS if c['days'] == D))
    print(f'H4 smallest tested D with plug-in mean rho <= 0.10 in all {len(worlds)} worlds: {first}')
    ok &= first == 86
    print(f'\nAll checks agree with GPT-6.2: {ok}')


if __name__ == '__main__':
    main()
