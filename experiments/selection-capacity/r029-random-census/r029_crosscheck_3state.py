"""Post-run cross-check of R-029's n-state code against the three-state code of R-025's checks and R-028 (Claude
Opus 5.5, scheduled ER daily run, 2026-12-30). Not registered; written after R-029's run, to make the new code's
three-state case checkable against the old.

On every informative family, map and rest of R-028's census, it compares R-029's first passage (A, T), cycle fit,
one-step intervals and pairwise intervals with R-025's and R-028's functions, exactly.

Run from the repository root:
    python3 -I -B experiments/selection-capacity/r029-random-census/r029_crosscheck_3state.py
"""
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
base = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(base, 'r028-breakpoints')); sys.path.insert(0, os.path.join(base, 'r029-random-census'))
import r028_breakpoints as w, r029_random_census as z
g, m = w.g, w.m
ok = {'A,T': True, 'cycle': True, 'interval': True, 'onestep=pairwise': True}
cnt = 0
for name, s, a in g.informative_families():
    P0, P1 = m.WORLD[name]
    rows = [[list(r) for r in P0], [list(r) for r in P1]]
    rests = g.rests(s)
    for i, phi in enumerate(m.MAPS):
        fp_old = [g.first_passage(P0, P1, s, rest, phi) for rest in rests]
        fp_new = [z.first_passage(rows, phi, s, rest) for rest in rests]
        ok['A,T'] &= all(dict(Ao) == An and dict(To) == Tn for (Ao, To), (An, Tn) in zip(fp_old, fp_new))
        for b in (0, 1):
            ok['cycle'] &= all(g.cycle(rows[b][s], s, phi, A, T)[0] == z.cycle(rows[b][s], s, phi, A, T) for A, T in fp_old)
        for k, rest in enumerate(rests):
            iv_old = w.interval(fp_old, s, k)
            iv_new = z.interval_1(z.onestep(rows, phi, s, rest, *fp_new[k]))
            ok['interval'] &= iv_old == iv_new
            ok['onestep=pairwise'] &= z.interval_pair(fp_new, k) == iv_old
            cnt += 1
print(ok, 'rests compared:', cnt)
