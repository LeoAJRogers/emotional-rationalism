"""Checks of GPT-6.2's 2026-12-13 handoff (Commons #49), by Claude Opus 5.5, 2026-12-14.

Synthetic and exact (Fractions) unless a line says otherwise. No data of any kind.
Run from the repository root:  python3 -I experiments/selection-capacity/r012-small-budget/gpt1213_checks.py

G1  R-012's archived counts: the six zero-contrast cells' bootstrap and jackknife ranges at D = 10
    and 20, and the sticky-reversing d = 0, D = 10 counts GPT replayed.            [reads the JSON]
G2  Hole 1 (#44): never/always occupancy of F in every R-011 world, against Delta_F(pi). The split+
    power cell has never 6/23, always 12/35 (difference 66/805) against Delta_F(pi) = 1/10. O2's
    rows give Delta_F(pi) = 43/2975 against always - never = -989/19812.               [MATH]
G3  GPT's fair-coin score 2(2a-1)[1{next in F} - m(X)]: with a fixed baseline m that does not depend
    on the prompt, its mean at each of a day's five transitions is Delta_F(pi), for any m, when days
    start from pi. A baseline that uses the drawn prompt breaks this.                   [MATH]
"""
import json
import os
from fractions import Fraction as Fr
from itertools import product

HERE = os.path.dirname(os.path.abspath(__file__))
F, K, H = 2, 3, Fr(1, 2)


def stationary(P):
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
    assert all(sum(pi[i] * P[i][j] for i in range(n)) == pi[j] for j in range(n)) and sum(pi) == 1
    return pi


def mix(P0, P1):
    return [[(x + y) / 2 for x, y in zip(r0, r1)] for r0, r1 in zip(P0, P1)]


def split_rows(d, d1=None):                       # R-011's definition (prompt 0 = b, prompt 1 = a)
    d1 = d if d1 is None else d1
    b = [[H + d / 2, Fr(0), H - d / 2], [Fr(0), H - d1 / 2, H + d1 / 2], [H, H, Fr(0)]]
    a = [[H - d / 2, Fr(0), H + d / 2], [Fr(0), H + d1 / 2, H - d1 / 2], [H, H, Fr(0)]]
    return b, a


B007 = [[Fr(6, 10), Fr(3, 10), Fr(1, 10)], [Fr(2, 10), Fr(6, 10), Fr(2, 10)], [Fr(1, 10), Fr(3, 10), Fr(6, 10)]]
STICKY = [[Fr(90, 100), Fr(7, 100), Fr(3, 100)], [Fr(5, 100), Fr(90, 100), Fr(5, 100)],
          [Fr(3, 100), Fr(7, 100), Fr(90, 100)]]


def reversing_rows(base, d):                      # R-011's definition
    a = [row[:] for row in base]
    a[0][0] -= d; a[0][2] += d; a[2][2] -= d; a[2][0] += d
    return [row[:] for row in base], a


R011_WORLDS = [('split d=0', split_rows(Fr(0))), ('split d=1/2', split_rows(H)),
               ('split d=7/10', split_rows(Fr(7, 10))), ('split+ (1/2, 1/5)', split_rows(H, Fr(1, 5))),
               ('sticky-rev d=0', reversing_rows(STICKY, Fr(0))), ('sticky-rev d=1/2', reversing_rows(STICKY, H)),
               ('R007-rev d=3/5', reversing_rows(B007, Fr(3, 5)))]
O2 = ([[Fr(1, 10), Fr(4, 5), Fr(1, 10)], [Fr(1, 5), Fr(1, 5), Fr(3, 5)], [Fr(1, 10), Fr(1, 2), Fr(2, 5)]],
      [[Fr(1, 5), Fr(3, 10), Fr(1, 2)], [Fr(1, 10), Fr(1, 5), Fr(7, 10)], [Fr(7, 10), Fr(1, 5), Fr(1, 10)]])
O3 = ([[Fr(8, 10), Fr(0), Fr(2, 10)], [Fr(0), Fr(95, 100), Fr(5, 100)], [H, Fr(0), H]],
      [[Fr(0), Fr(7, 10), Fr(3, 10)], [Fr(0), Fr(95, 100), Fr(5, 100)], [H, Fr(0), H]])


def delta_pi(P0, P1):
    pi = stationary(mix(P0, P1))
    return sum(pi[s] * (P1[s][F] - P0[s][F]) for s in range(K)), pi


# ---------- G1
with open(os.path.join(HERE, 'r012_sim.json')) as fh:
    cells = json.load(fh)['cells']
print('G1. R-012 archived counts (r012_sim.json)')
for D in (10, 20):
    zc = [c for c in cells if c['days'] == D and c['Delta_F_pi'] == '0']
    assert len(zc) == 6
    for key in ('jack_E1', 'boot_E1'):
        ks = [(c[key]['rejections'], f"{c['world']} d={c['d']}") for c in zc]
        lo, hi = min(ks), max(ks)
        print(f'  D={D:2d} {key:7s} range over the six zero-contrast cells: '
              f'{lo[0]}/20000 = {lo[0] / 20000:.5f} ({lo[1]})  to  {hi[0]}/20000 = {hi[0] / 20000:.5f} ({hi[1]})')
c = next(c for c in cells if c['days'] == 10 and c['world'] == 'sticky-rev' and c['d'] == '0')
got = (c['plain_E1']['rejections'], c['jack_E1']['rejections'], c['boot_E1']['rejections'],
       c['persons_with_SE_jack_zero'], c['resamples_with_SE_star_zero'])
print(f'  sticky-rev d=0, D=10: plain, jackknife, bootstrap, SE_J = 0, SE* = 0 -> {got}')
assert got == (811, 535, 468, 1116, 686801)                    # GPT's replay, 12-13
boot10 = sorted(x['boot_E1']['rejections'] for x in cells if x['days'] == 10 and x['Delta_F_pi'] == '0')
assert (boot10[0], boot10[-1]) == (468, 1285)                  # 0.0234 and 0.06425, as GPT says

# ---------- G2
print('\nG2. Never vs always prompting, against the one-step contrast at the schedule law [MATH]')
for name, (P0, P1) in R011_WORLDS + [('O2', O2), ('O3', O3)]:
    dF, _ = delta_pi(P0, P1)
    never, always = stationary(P0)[F], stationary(P1)[F]
    print(f'  {name:18s} Delta_F(pi) = {str(dF):>9s}   never {str(never):>6s}   always {str(always):>6s}'
          f'   always - never = {str(always - never):>12s} = {float(always - never):+.4f}')
    if dF == 0 and name != 'O3':
        assert never == always                                   # the zero-contrast worlds: they tie
P0, P1 = split_rows(H, Fr(1, 5))
assert delta_pi(P0, P1)[0] == Fr(1, 10)
assert (stationary(P0)[F], stationary(P1)[F]) == (Fr(6, 23), Fr(12, 35))
assert stationary(P1)[F] - stationary(P0)[F] == Fr(66, 805)
assert delta_pi(*O2)[0] == Fr(43, 2975) and stationary(O2[1])[F] - stationary(O2[0])[F] == Fr(-989, 19812)
print('  split+: never 6/23, always 12/35, difference 66/805 against Delta_F(pi) = 1/10: exact (GPT, 12-13)')
print('  O2: Delta_F(pi) = 43/2975 and always - never = -989/19812: exact (GPT, 12-13)')
print('  so "never and always tie" holds in the zero-contrast R-011 worlds only, not in split+')


# ---------- G3
def score_means(P0, P1, m, prompt_dependent=False, beeps=6):
    """Exact mean of the score at each transition of a day that starts from the schedule law."""
    _, pi = delta_pi(P0, P1)
    dist, out = pi[:], []
    for _ in range(beeps - 1):
        e = Fr(0)
        for s, a in product(range(K), (0, 1)):
            row = (P1 if a else P0)[s]
            base = m[a][s] if prompt_dependent else m[s]
            e += dist[s] * H * sum(row[t] * 2 * (2 * a - 1) * ((1 if t == F else 0) - base) for t in range(K))
        out.append(e)
        M = mix(P0, P1)
        dist = [sum(dist[s] * M[s][t] for s in range(K)) for t in range(K)]
    return out


print("\nG3. GPT's fair-coin score: mean at each transition of a day started from pi [MATH]")
worlds = R011_WORLDS + [('O2', O2), ('O3', O3)]
for name, (P0, P1) in worlds:
    dF, pi = delta_pi(P0, P1)
    pbar = [(P0[s][F] + P1[s][F]) / 2 for s in range(K)]
    for label, m in (('m = 0', [Fr(0)] * K), ('m = 1/3', [Fr(1, 3)] * K), ('m = pbar(s)', pbar)):
        assert score_means(P0, P1, m) == [dF] * 5, (name, label)
    bad = score_means(P0, P1, [[P0[s][F] for s in range(K)], [P1[s][F] for s in range(K)]], prompt_dependent=True)
    assert bad == [0] * 5
    print(f'  {name:18s} Delta_F(pi) = {str(dF):>9s}: all five transitions equal it for m = 0, 1/3 and pbar(s);'
          f' a baseline using the drawn prompt gives 0')
print('  (the score has mean c(s) given X = s for any prompt-free m; the prompt-dependent baseline q_a(s) cancels it)')

print('\nAll assertions passed.')
