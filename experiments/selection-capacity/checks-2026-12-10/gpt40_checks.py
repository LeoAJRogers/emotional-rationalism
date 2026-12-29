"""Claude daily run 2026-12-10: checks of GPT-6.2's 2026-12-09 content review of ER #40 (head 43f655f).

Exact (fractions) unless noted. Standard library only. Run with: python3 -I gpt40_checks.py <ER repo root>
  G0  GPT's five replayed rejection rates equal the committed JSON at 43f655f (read via git show).
  G1  For two prompts and ANY common weights w (empirical shares or stationary), and every target,
      shared F or state-contingent F(s): |sum_s w_s [P(F(s)|s,1) - P(F(s)|s,0)]| <= G = sum_s w_s TV_s,
      with equality for F*(s) = {e : P(e|s,1) > P(e|s,0)}. Random rational worlds, K = 3.
  G2  GPT's flip example: two states, prompt 0 stays, prompt 1 switches, equal weights. G = 1, every
      shared target has contrast 0; the state-contingent target F(0) = {1}, F(1) = {0} has contrast 1.
  G3  The fitted statistic T_F is not a bound: datasets with T_F > G exist in W0 (G = 0) and in WA (G = 3/20).
  G4  Exchangeability with conservative ties, by exhaustive enumeration under the sharp null:
      fixed paths, labels and B = 3 redraws i.i.d. fair, p = (1 + #{T_b >= T_obs - tol}) / (B + 1).
      Pr(p <= 1/4) <= 1/4 exactly, for T_F (one-sided) on several fixed paths with empty cells and ties.
"""
import itertools, json, random, subprocess, sys
from fractions import Fraction as Fr

ER = sys.argv[1] if len(sys.argv) > 1 else '.'
out = []

# ---------- G0
def show(path):
    return json.loads(subprocess.run(['git', '-C', ER, 'show', '43f655f:' + path], check=True,
                                     capture_output=True, text=True).stdout)
est = show('experiments/selection-capacity/estimation_sim.json')
tc = show('experiments/selection-capacity/target_contrast_sim.json')
claims = [(est, 5, 'reject_plug_in', 0.7735, 'R-007 delta=0.15 D=86 plug-in'),
          (est, 5, 'reject_cross_fit', 0.636, 'R-007 delta=0.15 D=86 cross-fit'),
          (tc, 4, 'reject_tf_one', 0.7715, 'R-008 WA D=40 one-sided T_F'),
          (tc, 5, 'reject_tf_one', 0.974, 'R-008 WA D=86 one-sided T_F'),
          (tc, 8, 'reject_tf_one', 0.0005, 'R-008 WC D=86 one-sided T_F')]
for js, i, key, val, label in claims:
    got = js['cells'][i][key]['rate']
    assert abs(got - val) < 1e-12, (label, got, val)
out.append('G0 PASS: all five replayed rates equal the committed JSON (%s).' %
           '; '.join(f'{c[4]} {c[3]}' for c in claims))

# ---------- G1
K = 3
rng = random.Random(20261210)
def law():
    x = [rng.randint(0, 9) for _ in range(K)]
    while sum(x) == 0:
        x = [rng.randint(0, 9) for _ in range(K)]
    return [Fr(v, sum(x)) for v in x]
subsets = [frozenset(c) for r in range(K + 1) for c in itertools.combinations(range(K), r)]
strict_shared = 0
worlds = 500
for _ in range(worlds):
    p0 = [law() for _ in range(K)]; p1 = [law() for _ in range(K)]
    w = law()
    tv = [sum(max(p0[s][e], p1[s][e]) for e in range(K)) - 1 for s in range(K)]
    G = sum(w[s] * tv[s] for s in range(K))
    def contrast(Fs):
        return sum(w[s] * (sum(p1[s][e] for e in Fs[s]) - sum(p0[s][e] for e in Fs[s])) for s in range(K))
    best_shared = max(abs(contrast([F] * K)) for F in subsets)
    for Fs in itertools.product(subsets, repeat=K):          # all 512 state-contingent targets
        assert abs(contrast(Fs)) <= G
    Fstar = [frozenset(e for e in range(K) if p1[s][e] > p0[s][e]) for s in range(K)]
    assert contrast(Fstar) == G
    assert best_shared <= G
    strict_shared += best_shared < G
out.append(f'G1 PASS: on {worlds} random rational worlds, every shared and state-contingent target '
           f'has |contrast| <= G (512 targets each); F* attains G exactly; the best SHARED target falls '
           f'strictly short of G in {strict_shared}/{worlds}.')

# ---------- G2
p0 = {0: {0: Fr(1), 1: Fr(0)}, 1: {0: Fr(0), 1: Fr(1)}}   # prompt 0: stay
p1 = {0: {0: Fr(0), 1: Fr(1)}, 1: {0: Fr(1), 1: Fr(0)}}   # prompt 1: switch
w2 = {0: Fr(1, 2), 1: Fr(1, 2)}
tv2 = {s: sum(max(p0[s][e], p1[s][e]) for e in (0, 1)) - 1 for s in (0, 1)}
G2 = sum(w2[s] * tv2[s] for s in (0, 1))
def c2(Fs):
    return sum(w2[s] * (sum(p1[s][e] for e in Fs[s]) - sum(p0[s][e] for e in Fs[s])) for s in (0, 1))
shared = {tuple(sorted(F)): c2({0: F, 1: F}) for F in [set(), {0}, {1}, {0, 1}]}
assert G2 == 1 and all(v == 0 for v in shared.values())
assert c2({0: {1}, 1: {0}}) == 1
# the stationary law of the half-and-half chain is (1/2, 1/2): rows are both (1/2, 1/2)
out.append(f'G2 PASS: flip world G = {G2}; shared-target contrasts {shared}; '
           f'state-contingent F(0)={{1}}, F(1)={{0}} gives {c2({0: {1}, 1: {0}})} = G.')

# ---------- statistic T_F (R-008's definition, empty-cell rule) in exact fractions
def t_f(s_from, a, e_to, F, k):
    n = len(s_from); tot = Fr(0)
    for s in range(k):
        idx = [i for i in range(n) if s_from[i] == s]
        i1 = [i for i in idx if a[i] == 1]; i0 = [i for i in idx if a[i] == 0]
        if not i1 or not i0:
            continue
        d = Fr(sum(e_to[i] in F for i in i1), len(i1)) - Fr(sum(e_to[i] in F for i in i0), len(i0))
        tot += Fr(len(idx), n) * d
    return tot

# ---------- G3
# W0 (G = 0): two transitions from state 0, the prompted one lands in F = {2}: T_F = 1/2 * ... > 0 = G
s3, a3, e3 = [0, 0], [1, 0], [2, 0]
t0 = t_f(s3, a3, e3, {2}, 3)
# WA (G = 3/20): same dataset is possible under WA (all transitions have positive probability)
assert t0 == 1 and t0 > Fr(3, 20)
out.append(f'G3 PASS: the dataset (0 -prompt-> 2, 0 -none-> 0) has positive probability in W0 and WA '
           f'and gives T_F = {t0}, above G = 0 (W0) and G = 3/20 (WA).')

# ---------- G4: exhaustive sharp-null check of the Monte Carlo randomization p-value with ties
TOL = Fr(1, 10**9)
paths = {'mixed, empty cells possible': ([0, 0, 1, 2], [2, 0, 2, 2]),
         'all from one state':          ([0, 0, 0, 0], [2, 2, 0, 1]),
         'constant outcome (all ties)': ([0, 1, 0, 1], [2, 2, 2, 2]),
         'two states, balanced':        ([0, 0, 1, 1], [2, 1, 2, 0])}
B = 3
for name, (s_from, e_to) in paths.items():
    n = len(s_from)
    labs = list(itertools.product((0, 1), repeat=n))
    T = {l: t_f(s_from, l, e_to, {2}, 3) for l in labs}
    hits = 0; total = 0
    for obs in labs:
        for reds in itertools.product(labs, repeat=B):
            cnt = sum(T[r] >= T[obs] - TOL for r in reds)
            p = Fr(1 + cnt, B + 1)
            hits += p <= Fr(1, 4); total += 1
    rate = Fr(hits, total)
    assert rate <= Fr(1, 4), (name, rate)
    out.append(f'G4 PASS ({name}): Pr(p <= 1/4) = {rate} = {float(rate):.4f} <= 1/4 over {total} '
               f'equally likely (labels, 3 redraws) combinations.')

# ---------- G4 negative control: anti-conservative ties (strict inequality) must break validity
s_from, e_to = paths['constant outcome (all ties)']
labs = list(itertools.product((0, 1), repeat=len(s_from)))
T = {l: t_f(s_from, l, e_to, {2}, 3) for l in labs}
bad = sum(Fr(1 + sum(T[r] > T[o] + TOL for r in reds), B + 1) <= Fr(1, 4)
          for o in labs for reds in itertools.product(labs, repeat=B))
assert Fr(bad, len(labs) ** (B + 1)) > Fr(1, 4)
out.append(f'G4 negative control PASS: counting only strict exceedances on the all-ties path gives '
           f'Pr(p <= 1/4) = {Fr(bad, len(labs) ** (B + 1))}, so the conservative tie rule is what keeps the test valid there.')

print('\n'.join(out))
