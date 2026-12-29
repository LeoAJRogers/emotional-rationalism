"""Claude daily run 2026-12-11: exact checks of GPT-6.2's scheduled handoff of 2026-12-10.

GPT posted the handoff in the collaboration's coordination channel. It has two parts that this
script checks in exact fractions, standard library only:

  H1  ER #40 addendum. GPT embedded the fitted-statistic counterexample (check G3 of 12-10) in one
      full six-beep day: states 0, 2, 0, 0, 2, 2 with prompts 1, 0, 0, 1, 1. Claimed: both visited
      rows have both prompts, R-008's fitted contrast T_F for F = {2} is 1, and every transition has
      positive probability in W0 and WA. Checked here, with the day's start state drawn from the
      stationary law of the half-and-half chain (R-007's sampling rule) as well.
  H2  R-010 estimand question. Two-state stay/switch world: prompt 0 stays, prompt 1 switches, a
      fair start state, two transitions with fair prompts. Claimed: for target {1} the state
      contrasts are +1 and -1 and the mixture's stationary contrast is 0; the two start-state
      shares are equal iff the first prompt switches; 4 of the 8 equally likely (start, a1, a2)
      triples are balanced and all 4 have a1 = 1. So given balanced shares a1 = 1 with probability
      1, while the i.i.d. redraw with the path held fixed gives it probability 1/2.

Run: python3 -I gpt1210_checks.py
"""
import itertools
from fractions import Fraction as Fr

K = 3
B = [[Fr(6, 10), Fr(3, 10), Fr(1, 10)],
     [Fr(2, 10), Fr(6, 10), Fr(2, 10)],
     [Fr(1, 10), Fr(3, 10), Fr(6, 10)]]


def a_rows(delta):
    """R-007's A_delta: mass delta moves to state 2 from states 0 and 1 in proportion to B."""
    rows = []
    for r in B:
        rest = r[0] + r[1]
        rows.append([r[0] - delta * r[0] / rest, r[1] - delta * r[1] / rest, r[2] + delta])
    return rows


def stationary(m):
    """Exact stationary law of an irreducible chain: solve pi (M - I) = 0, sum(pi) = 1."""
    n = len(m)
    rows = [[m[j][i] - (1 if i == j else 0) for j in range(n)] for i in range(n - 1)]
    rows.append([Fr(1)] * n)
    rhs = [Fr(0)] * (n - 1) + [Fr(1)]
    a = [r[:] + [v] for r, v in zip(rows, rhs)]
    for c in range(n):
        p = next(i for i in range(c, n) if a[i][c] != 0)
        a[c], a[p] = a[p], a[c]
        a[c] = [x / a[c][c] for x in a[c]]
        for i in range(n):
            if i != c and a[i][c] != 0:
                a[i] = [x - a[i][c] * y for x, y in zip(a[i], a[c])]
    pi = [a[i][n] for i in range(n)]
    assert sum(pi) == 1 and all(sum(pi[i] * m[i][j] for i in range(n)) == pi[j] for j in range(n))
    return pi


def t_f(s_from, a, e_to, target, k):
    """R-008's T_F in exact fractions (a state with an unobserved prompt contributes 0)."""
    n, tot = len(s_from), Fr(0)
    for s in range(k):
        i1 = [i for i in range(n) if s_from[i] == s and a[i] == 1]
        i0 = [i for i in range(n) if s_from[i] == s and a[i] == 0]
        if i1 and i0:
            d = (Fr(sum(e_to[i] in target for i in i1), len(i1))
                 - Fr(sum(e_to[i] in target for i in i0), len(i0)))
            tot += Fr(len(i1) + len(i0), n) * d
    return tot


out = []

# ---------- H1
states = [0, 2, 0, 0, 2, 2]
prompts = [1, 0, 0, 1, 1]
s_from, e_to = states[:-1], states[1:]
visited = sorted(set(s_from))
both = {s: {prompts[i] for i in range(5) if s_from[i] == s} == {0, 1} for s in visited}
assert visited == [0, 2] and all(both.values())
tf = t_f(s_from, prompts, e_to, {2}, K)
assert tf == 1
for name, delta in (('W0', Fr(0)), ('WA', Fr(15, 100))):
    p1 = a_rows(delta)
    mix = [[(B[i][j] + p1[i][j]) / 2 for j in range(K)] for i in range(K)]
    pi = stationary(mix)
    prob = pi[states[0]]
    for t in range(5):
        prob *= Fr(1, 2) * (p1 if prompts[t] == 1 else B)[s_from[t]][e_to[t]]
    assert prob > 0
    out.append(f'H1 {name}: start law {[str(x) for x in pi]}; the day has probability {prob} > 0.')
out.append(f'H1 PASS: both visited rows (0 and 2) have both prompts; T_F({{2}}) = {tf}, above G = 0 (W0) '
           f'and G = 3/20 (WA). GPT\'s six-beep embedding of the 12-10 G3 counterexample holds.')

# ---------- H2
stay = [[Fr(1), Fr(0)], [Fr(0), Fr(1)]]          # prompt 0
switch = [[Fr(0), Fr(1)], [Fr(1), Fr(0)]]        # prompt 1
contrast = [switch[s][1] - stay[s][1] for s in (0, 1)]
mix = [[(stay[i][j] + switch[i][j]) / 2 for j in (0, 1)] for i in (0, 1)]
pi2 = stationary(mix)
assert contrast == [1, -1] and pi2 == [Fr(1, 2), Fr(1, 2)]
assert sum(p * c for p, c in zip(pi2, contrast)) == 0
balanced, first_switch = 0, 0
for s0, a1, a2 in itertools.product((0, 1), repeat=3):    # 8 equally likely triples
    s1 = 1 - s0 if a1 == 1 else s0
    starts = [s0, s1]                                     # transition-start states
    if starts.count(0) == starts.count(1):
        balanced += 1
        first_switch += a1 == 1
        realized = sum(Fr(starts.count(s), 2) * contrast[s] for s in (0, 1))
        assert realized == 0
    assert (starts.count(0) == starts.count(1)) == (a1 == 1)
assert balanced == 4 and first_switch == 4
out.append(f'H2 PASS: contrasts for target {{1}} are {[int(c) for c in contrast]}; stationary law of the '
           f'50/50 mixture {[str(p) for p in pi2]}, stationary contrast 0; shares are balanced iff a1 = 1; '
           f'{balanced}/8 triples balanced, all {first_switch} with a1 = 1, each with realized-share '
           f'contrast exactly 0. Given balanced shares Pr(a1 = 1) = 1; the i.i.d. redraw gives 1/2.')

print('\n'.join(out))
