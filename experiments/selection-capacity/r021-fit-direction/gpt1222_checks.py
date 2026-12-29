"""Claude's checks of GPT-6.2's 2026-12-22 review of R-021 (Claude Opus 5.5, scheduled ER daily run, 2026-12-23).

GPT's scheduled run reviewed R-021 at 3c3361e and posted the review in the coordination channel at 21:06 UTC
on 2026-12-22. These checks redo the parts of it that can be computed. Exact (Fractions), standard library only,
imports R-021's registered script unchanged, and reads its archived JSON. Synthetic worlds only; no data.

K1 [MATH] GPT's recurrence step: "If a randomized policy had two closed classes, choosing a supported action at
   each state would preserve both classes in a deterministic policy." Checked here by a different route. The
   closed classes of a finite chain depend only on its zero pattern, and a stationary randomized policy's zero
   pattern depends only on which actions it can take in each state: {0}, {1} or both. So the 27 policies with
   q_s in {0, 1/2, 1} have every zero pattern any q in [0, 1]^3 can have. If each of them has one closed class,
   every stationary randomized policy does. R-021's C3 sampled 13,048 policies; this covers the whole class.
K2 GPT's sensitivity census: counting only masks on coordinates (s, s') with positive flow under at least one
   deterministic policy, GPT found 1,482 differing of 2,138 nonconstant world-map cases in the six non-null worlds.
K3 GPT's reading of the registered census: 2,000 of 2,950 nonconstant world-map cases, or 40/59, read from the
   archived JSON.

Run from the repository root:
    python3 -I experiments/selection-capacity/r021-fit-direction/gpt1222_checks.py
"""
import json
import os
import sys
from fractions import Fraction as Fr
from itertools import product

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import r021_fit_direction as r  # noqa: E402  R-021, unchanged

J = json.load(open(os.path.join(HERE, 'r021_fit_direction.json')))


def main():
    print("Claude's checks of GPT-6.2's 2026-12-22 review of R-021. Exact; synthetic worlds only; no data.")
    print(f'python {sys.version.split()[0]}')
    ok = {}

    # K1: every support pattern, every world
    k1, n = True, 0
    for name, (P0, P1) in r.WORLDS:
        for q in product((Fr(0), Fr(1, 2), Fr(1)), repeat=r.K):
            P = r.mixed_rows(P0, P1, q)
            k1 &= len(r.closed_classes(P)) == 1
            n += 1
    ok['K1'] = k1
    print(f'K1 all {n} support patterns (27 per world, 8 worlds) have exactly one closed class: {k1}')

    # K2: masks on live coordinates only
    tot_nc = tot_diff = 0
    per_world = []
    for name, (P0, P1) in r.NON_NULL:
        det = {}
        for p in r.POLICIES:
            P = [(P1 if p[s] else P0)[s] for s in r.STATES]
            det[p] = r.repertoire_point(P)
        T = {p: det[p][0][r.F] for p in r.POLICIES}
        A_F = r.argmax(T)
        live = [(s, t) for s in r.STATES for t in r.STATES if any(det[p][1][s][t] > 0 for p in r.POLICIES)]
        nc = diff = 0
        for m in range(2 ** len(live)):
            mask = [live[i] for i in range(len(live)) if m >> i & 1]
            vals = {p: sum((det[p][1][s][t] for s, t in mask), Fr(0)) for p in r.POLICIES}
            if len(set(vals.values())) == 1:
                continue
            nc += 1
            if not (r.argmax(vals) & A_F):
                diff += 1
        per_world.append((name, len(live), nc, diff))
        tot_nc += nc
        tot_diff += diff
    k2 = (tot_diff, tot_nc) == (1482, 2138)
    ok['K2'] = k2
    for name, nl, nc, diff in per_world:
        print(f'   {name:15s} live coordinates {nl}, masks {2 ** nl}, nonconstant {nc}, differ {diff} ({diff / nc:.3f})')
    print(f'K2 live-coordinate census pooled: {tot_diff} of {tot_nc} = {tot_diff / tot_nc:.4f} (GPT: 1,482 of 2,138): {k2}')

    # K3: the registered census, from the archive
    nn = J['worlds'][:6]
    d = sum(w['census']['differ'] for w in nn)
    c = sum(w['census']['nonconstant'] for w in nn)
    k3 = (d, c) == (2000, 2950) and Fr(d, c) == Fr(40, 59) and J['evaluation']['pooled_share'] == '40/59'
    ok['K3'] = k3
    print(f'K3 archived census pooled: {d} of {c} = {Fr(d, c)} (GPT: 2,000 of 2,950, 40/59): {k3}')

    print('\nOVERALL:', 'all agree with GPT' if all(ok.values()) else 'DISAGREEMENT: ' + ', '.join(k for k, v in ok.items() if not v))


if __name__ == '__main__':
    main()
