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

Claims added 2026-11-30 [MATH], resolving the synthesis note's "leads, cited from memory".
W(e | d) is the endpoint law of a deterministic policy d; for a fully observed finite MDP the
deterministic time-indexed Markov policies suffice for every per-endpoint supremum.
  K1  1 + G_h = sum_e max_d W(e | d), so log(1 + G_h) is the maximal leakage L(D -> E) = Sibson's
      I_inf for any full-support law on deterministic policies (Issa, Wagner & Kamath,
      arXiv:1807.07878, Thm 1). Checked: the DP suprema equal the maxima over enumerated policies.
  K2  Shannon capacity of W <= log(1 + G_h) (ibid., Lemma 2 and the remark after it); equality when
      policies reach distinct endpoints surely; strict for a noisy binary channel. Checked with the
      certificate max_d D(W_d || Q*) <= log(1 + G_h), Q* proportional to max_d W(. | d), and with
      Blahut-Arimoto lower bounds (floating point, natural log).
  K3  Open loop versus closed loop. Empowerment (Klyubin, Polani & Nehaniv) is the Shannon capacity
      from open-loop action sequences (Salge, Glackin & Polani, arXiv:1310.1863, sec. 4.4.3). It is
      <= log(1 + G_h^open) <= log(1 + G_h), but it can be 0 when G_h > 0. Exact example (h = 2):
      nature moves to 0 or 1 at random; the second action keeps or flips the state. Every fixed
      plan gives a uniform endpoint (open-loop G = 0, empowerment 0); a state-contingent rule gives
      G_2 = 1 and policy-channel capacity log 2; if the person cannot observe the intermediate
      state, only plans are admissible and G_2 = 0.
  K4  Seeded random MDPs: G_h^open <= G_h^closed in every case, often strictly.
  K5  Two actions, any finite outcome set: G_1 = total-variation distance between the two outcome
      laws; with a binary outcome this is C3's |DeltaP|. (Maier & Seligman, 1976, define
      uncontrollability by p(RF/R) = p(RF/not R) for all responses; they do not call it DeltaP.)
  K6  The converse of C1 on cases where it is not vacuous: actions change the one-step law but not
      the two-step law, so G_1 > 0, G_2 = 0, and every deterministic Markov policy gives one law.
"""
from fractions import Fraction as F
from itertools import product
import math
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


# ---------- K checks (added 2026-11-30). A separate seed leaves C1-C4 and their output unchanged.
krng = random.Random(20261130)


def markov_policy_laws(P, start, h):
    """Endpoint laws of every deterministic time-indexed Markov policy (closed loop, state observed)."""
    sts = sorted(P)
    rules = [dict(zip(sts, acts)) for acts in product(*(sorted(P[s]) for s in sts))]
    laws = []
    for pol in product(rules, repeat=h):
        dist = {start: F(1)}
        for rule in pol:
            nxt = {}
            for s, ps in dist.items():
                for n, p in P[s][rule[s]].items():
                    nxt[n] = nxt.get(n, F(0)) + ps * p
            dist = nxt
        laws.append(dist)
    return laws


def one_plus_g(laws, endpoints):
    return sum(max(l.get(e, F(0)) for l in laws) for e in endpoints)


def kl(p, q):
    return sum(pi * math.log(pi / qi) for pi, qi in zip(p, q) if pi > 0)


def mutual_info(px, W):
    py = [sum(px[i] * W[i][j] for i in range(len(W))) for j in range(len(W[0]))]
    return sum(px[i] * kl(W[i], py) for i in range(len(W)) if px[i] > 0)


def blahut_arimoto(W, iters=200):
    """Lower bound on the Shannon capacity (nats): mutual information at the final input law."""
    px = [1.0 / len(W)] * len(W)
    for _ in range(iters):
        py = [sum(px[i] * W[i][j] for i in range(len(W))) for j in range(len(W[0]))]
        w = [px[i] * math.exp(kl(W[i], py)) for i in range(len(W))]
        px = [x / sum(w) for x in w]
    return mutual_info(px, W)


def leakage_and_certificate(W):
    """log sum_e max_d W(e|d), and max_d D(W_d || Q*), an upper bound on capacity, Q* ~ column maxima."""
    m = [max(row[j] for row in W) for j in range(len(W[0]))]
    qstar = [x / sum(m) for x in m]
    return math.log(sum(m)), max(kl(row, qstar) for row in W)


# K1, K4 and the K2 channels: random fully observed MDPs, as in C1 but every action matters
k1_cases = k4_strict = 0
k4_by_h = {h: [0, 0, F(0)] for h in (1, 2, 3)}    # strictly smaller, cases, largest gap
k2_channels = []
for trial in range(120):
    P = {s: {a: rand_law(krng, states) for a in ('u', 'v')} for s in states}
    h = 1 + trial % 3
    g_dp = sum(sup_endpoint(P, 'x', e, h) for e in states) - 1
    closed = markov_policy_laws(P, 'x', h)
    assert one_plus_g(closed, states) == 1 + g_dp                       # K1
    g_open = one_plus_g(endpoint_laws(P, 'x', h), states) - 1
    assert 0 <= g_open <= g_dp                                          # K4
    k4_strict += g_open < g_dp
    k4_by_h[h][0] += g_open < g_dp
    k4_by_h[h][1] += 1
    k4_by_h[h][2] = max(k4_by_h[h][2], g_dp - g_open)
    k1_cases += 1
    rows = sorted({tuple(l.get(e, F(0)) for e in states) for l in closed})
    k2_channels.append([[float(p) for p in row] for row in rows])

# K2: Shannon capacity <= certificate <= log(1 + G), on the policy channels above and two fixed cases
k2_ratio = 0.0
for W in k2_channels:
    L, cert = leakage_and_certificate(W)
    ba = blahut_arimoto(W)
    assert ba <= cert + 1e-12 and cert <= L + 1e-12
    if L > 1e-12:
        k2_ratio = max(k2_ratio, ba / L)
ident = [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]]
L_id, _ = leakage_and_certificate(ident)
C_id = blahut_arimoto(ident)
assert abs(L_id - math.log(3)) < 1e-12 and abs(C_id - math.log(3)) < 1e-12     # equality case
bsc = [[0.75, 0.25], [0.25, 0.75]]
L_bsc, _ = leakage_and_certificate(bsc)
C_bsc = blahut_arimoto(bsc)
C_bsc_exact = math.log(2) + 0.75 * math.log(0.75) + 0.25 * math.log(0.25)
assert abs(L_bsc - math.log(1.5)) < 1e-12 and abs(C_bsc - C_bsc_exact) < 1e-12 and C_bsc < L_bsc - 0.2

# K3: nature moves o -> 0 or 1 at random whatever the first action; the second action keeps (0) or
# flips (1) the state. Exact.
XOR = {'o': {'0': {'0': F(1, 2), '1': F(1, 2)}, '1': {'0': F(1, 2), '1': F(1, 2)}},
       '0': {'0': {'0': F(1)}, '1': {'1': F(1)}},
       '1': {'0': {'1': F(1)}, '1': {'0': F(1)}}}
xs = sorted(XOR)
plans = endpoint_laws(XOR, 'o', 2)
g_open_x = one_plus_g(plans, xs) - 1
g_closed_x = sum(sup_endpoint(XOR, 'o', e, 2) for e in xs) - 1
assert len(plans) == 4 and all(l == {'0': F(1, 2), '1': F(1, 2)} for l in plans)
assert g_open_x == 0          # identical rows: I = 0 under every input law, so empowerment is 0
assert g_closed_x == 1        # and with the intermediate state unobserved, only plans remain: G_2 = 0
rules_x = markov_policy_laws(XOR, 'o', 2)
assert {'0': F(1)} in rules_x and {'1': F(1)} in rules_x                 # keep-or-flip rules
assert one_plus_g(rules_x, xs) == 2                                      # leakage log 2
assert abs(mutual_info([0.5, 0.5], [[1.0, 0.0], [0.0, 1.0]]) - math.log(2)) < 1e-15  # attains it

# K5: two actions, two to four outcomes, exact
for _ in range(200):
    outs = ['p', 'q', 'r', 's'][:krng.randint(2, 4)]
    wa, wb = rand_law(krng, outs), rand_law(krng, outs)
    P = {'A': {'a': wa, 'b': wb}}
    P.update({o: {'a': {o: F(1)}, 'b': {o: F(1)}} for o in outs})
    g1 = sum(sup_endpoint(P, 'A', e, 1) for e in P) - 1
    tv = sum(abs(wa.get(o, F(0)) - wb.get(o, F(0))) for o in outs) / 2
    assert g1 == tv

# K6: actions at x change the one-step law; y and z share one action-independent law
k6 = 0
for _ in range(60):
    base = rand_law(krng, states)
    la, lb = rand_law(krng, ['y', 'z']), rand_law(krng, ['y', 'z'])
    if la == lb:
        continue
    P = {'x': {'u': la, 'v': lb}, 'y': {'u': base, 'v': base}, 'z': {'u': base, 'v': base}}
    g1 = sum(sup_endpoint(P, 'x', e, 1) for e in states) - 1
    g2 = sum(sup_endpoint(P, 'x', e, 2) for e in states) - 1
    laws2 = markov_policy_laws(P, 'x', 2)
    assert g1 > 0 and g2 == 0 and all(l == laws2[0] for l in laws2)
    k6 += 1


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
    print(f'K1 {k1_cases} random MDPs: DP suprema = maxima over all deterministic Markov policies, '
          f'so log(1 + G) is the maximal leakage of the policy channel')
    print(f'K2 {len(k2_channels)} policy channels: Blahut-Arimoto <= certificate <= log(1 + G) in all; '
          f'largest capacity/leakage ratio {k2_ratio:.6f}')
    print(f'   identity channel: C = L = log 3 = {C_id:.6f}; '
          f'binary channel, flip 1/4: C = {C_bsc:.6f} < L = log 1.5 = {L_bsc:.6f}')
    print(f'K3 XOR example, h = 2: open loop G = {g_open_x}, all 4 plans uniform (empowerment 0); '
          f'closed loop G = {g_closed_x}, capacity log 2 = {math.log(2):.6f}')
    print(f'K4 {k1_cases} random MDPs: open-loop G <= closed-loop G in all; strictly smaller in {k4_strict}')
    for h, (strict, n, gap) in k4_by_h.items():
        print(f'   h={h}: strictly smaller in {strict} of {n}; largest gap {float(gap):.6f}')
    print('K5 two actions: G_1 = total-variation distance in 200 of 200 seeded cases')
    print(f'K6 {k6} cases with G_1 > 0 and G_2 = 0: every deterministic Markov policy gives one law')
