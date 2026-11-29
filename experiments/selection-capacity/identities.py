"""Exact checks for the selection-capacity index proposed in the 2026-11-29 weekly synthesis.

Illustrative only: no human data, no fitted parameters, no intervention claims.
Standard library only; deterministic. Run from the repository root:

    python -I experiments/selection-capacity/identities.py

Definition (endpoint version, finite affect grid E, horizon h, person's information iota):

    G_h(iota) = sum over e in E of  sup_pi Pr^pi(e_{t+h} = e | iota)  -  1

Claims checked here [MATH]:
  C1  G_h >= 0, and G_h = 0 exactly when every admissible policy gives the same endpoint law
      (proof in the synthesis note; checked on seeded random MDPs).
  C2  With two endpoint states, G_h is the width of the jointly attainable interval for Pr(A).
      For the theory/model.md example: G_3 = 2457/8000, G_7 = 0.9^7 - 0.75^7; G_h peaks at h = 6
      and tends to 0, because the fitting state is absorbing and every policy reaches it.
  C3  One step, binary outcome, two actions: G_1 = |P(O | a1) - P(O | a2)|, the contingency DeltaP.
  C4  Unknown type: G for a person who does not know which strategy works for them is at most the
      prior-weighted average of the type-informed G. In the two-type example below, every type has
      G_1 = 1/2, but the uninformed person has G_1 = 0 and G_2 = 1/8.
"""
from fractions import Fraction as F
from itertools import product
import random


# ---------- C2: the two-action example in theory/model.md (wait 1/10, reappraise 1/4; S absorbing)
def g_model_md(h):
    stay = [F(9, 10), F(3, 4)]            # per-step probability of staying at A under each action
    sup_a = max(stay) ** h                # wait throughout
    inf_a = min(stay) ** h                # reappraise throughout
    return sup_a - inf_a                  # = sup Pr(A) + sup Pr(S) - 1, since Pr(S) = 1 - Pr(A)


assert g_model_md(3) == F(2457, 8000)
assert F(729, 1000) - F(27, 64) == F(2457, 8000)                  # width of [27/64, 729/1000]
assert F(37, 64) - F(271, 1000) == F(2457, 8000)                  # same width on the P(S) scale
assert g_model_md(7) == F(9, 10) ** 7 - F(3, 4) ** 7
values = [g_model_md(h) for h in range(61)]
peak = max(range(61), key=lambda h: values[h])
assert peak == 6 and values[0] == 0 and values[60] < F(1, 100)


# ---------- C1: random finite MDPs, fully observed, exact DP over deterministic Markov policies
def sup_endpoint(P, start, target, h):
    """max over policies of Pr(e_h = target | e_0 = start); P[s][a] is a dict of next-state probs."""
    v = {s: F(int(s == target)) for s in P}
    for _ in range(h):
        v = {s: max(sum(p * v[n] for n, p in P[s][a].items()) for a in P[s]) for s in P}
    return v[start]


def endpoint_laws(P, start, h):
    """Endpoint laws of every deterministic open-loop action sequence (a subset of all policies)."""
    laws = []
    for seq in product(*(sorted(P[start]) for _ in range(h))):
        dist = {start: F(1)}
        for a in seq:
            nxt = {}
            for s, ps in dist.items():
                for n, p in P[s][a].items():
                    nxt[n] = nxt.get(n, F(0)) + ps * p
            dist = nxt
        laws.append(dist)
    return laws


def rand_law(rng, states):
    w = [rng.randint(0, 4) for _ in states]
    if sum(w) == 0:
        w[0] = 1
    return {s: F(x, sum(w)) for s, x in zip(states, w) if x}


rng = random.Random(20261129)
states = ['x', 'y', 'z']
checked_zero = checked_pos = 0
for trial in range(300):
    passive = trial % 3 == 0              # every third MDP: transitions ignore the action
    P = {}
    for s in states:
        base = rand_law(rng, states)
        P[s] = {a: (base if passive else rand_law(rng, states)) for a in ('u', 'v')}
    h = 1 + trial % 3
    g = sum(sup_endpoint(P, 'x', e, h) for e in states) - 1
    assert g >= 0
    if passive:
        assert g == 0
        checked_zero += 1
    else:
        laws = endpoint_laws(P, 'x', h)
        if g == 0:                        # C1 converse: G = 0 forces a single endpoint law
            assert all(l == laws[0] for l in laws)
        else:
            checked_pos += 1


# ---------- C3: one step, binary outcome, two actions
for _ in range(200):
    p1, p2 = F(rng.randint(0, 20), 20), F(rng.randint(0, 20), 20)
    P = {'A': {'a1': {'O': p1, 'A': 1 - p1}, 'a2': {'O': p2, 'A': 1 - p2}},
         'O': {'a1': {'O': F(1)}, 'a2': {'O': F(1)}}}
    g = sup_endpoint(P, 'A', 'O', 1) + sup_endpoint(P, 'A', 'A', 1) - 1
    assert g == abs(p1 - p2)


# ---------- C4: two equally likely types; reappraise (r) works only for type 1, distract (d) only
# for type 2, each moving A -> S with probability 1/2 per step; S absorbing; state observed.
HALF = F(1, 2)


def informed_g(h):                        # a type that knows which strategy works for it
    return (1 - HALF ** h) + 1 - 1        # sup Pr(S) = 1 - (1/2)^h; sup Pr(A) = 1 (use the other)


def uninformed_sup(h, want_s):
    """Exact DP over beliefs. While at A, the belief is fixed by the failed tries (n_r, n_d)."""
    def post(nr, nd):                     # unnormalised weights of type 1 and type 2 after failures
        return HALF * HALF ** nr, HALF * HALF ** nd

    memo = {}

    def value(nr, nd, left):              # best Pr(target at the end | still at A), given failures
        if left == 0:
            return F(0) if want_s else F(1)
        key = (nr, nd, left)
        if key not in memo:
            w1, w2 = post(nr, nd)
            z = w1 + w2
            best = None
            for a in ('r', 'd'):
                p_move = (w1 if a == 'r' else w2) / z * HALF
                end_if_move = F(1) if want_s else F(0)
                cont = value(nr + (a == 'r'), nd + (a == 'd'), left - 1)
                v = p_move * end_if_move + (1 - p_move) * cont
                best = v if best is None or v > best else best
            memo[key] = best
        return memo[key]

    return value(0, 0, h)


g_unin = {h: uninformed_sup(h, True) + uninformed_sup(h, False) - 1 for h in range(1, 13)}
assert g_unin[1] == 0 and informed_g(1) == HALF
assert g_unin[2] == F(1, 8) and informed_g(2) == F(3, 4)
assert all(0 <= g_unin[h] <= informed_g(h) for h in g_unin)


if __name__ == '__main__':
    print('Illustrative only; all exact checks passed.')
    print(f'C2 model.md example: G_3 = {values[3]} = {float(values[3]):.6f}; '
          f'G_7 = {float(values[7]):.6f}; peak at h = {peak} (G = {float(values[peak]):.6f}); '
          f'G_60 = {float(values[60]):.2e}')
    print(f'C1 random MDPs: {checked_zero} action-independent cases gave G = 0; '
          f'{checked_pos} others gave G > 0; none negative')
    print('C3 one-step binary: G = |DeltaP| in 200 of 200 seeded cases')
    print('C4 two-type example (h: informed G, uninformed G):')
    for h in (1, 2, 3, 4, 8, 12):
        print(f'   h={h:2d}: {str(informed_g(h)):>9}  {str(g_unin[h]):>12}  = {float(g_unin[h]):.6f}')
