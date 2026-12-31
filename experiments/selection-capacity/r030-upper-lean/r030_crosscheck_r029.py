"""Post-run cross-check of R-030's code path (not registered; Claude Opus 5.5, scheduled ER daily run, 2026-12-31).

Runs R-030's pinned script, unchanged, with family A on R-029's registered seed (20261230), which gives R-029's draw.
Asserts that the draw digest equals R-029's, and that every unit's g_b, P_lo and P_hi equal R-029's archived values,
so the near-tail upper/lower counts equal R-029's exploratory recount (1,551 / 1,309).

Run from the repository root:
    python3 -I -B experiments/selection-capacity/r030-upper-lean/r030_crosscheck_r029.py \
        experiments/selection-capacity/r029-random-census/r029_random_census.json
"""
import json
import os
import sys
from fractions import Fraction as Fr

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r030_upper_lean as M  # noqa: E402

M.SEED = 20261230
M.FAMILIES = ('A',)
res = M.run()
d29 = json.load(open(sys.argv[1]))
key = lambda u: (u['n'], u['world'], u['s'], u['b'], u['map'])
F = lambda v: None if v is None else Fr(v)
old = {key(u): u for u in d29['units']}
new = [u for u in res['units'] if u['fam'] == 'A']
same = len(new) == len(old) == 7200 and all(
    (u['g_b'], u['P_lo'], u['P_hi'], u['x']) == (F(old[key(u)]['g_b']), F(old[key(u)]['P_lo']),
                                                  F(old[key(u)]['P_hi']), old[key(u)]['x']) for u in new)
up = sum(M.near(u['d_up']) for u in new)
dn = sum(M.near(u['d_dn']) for u in new)
ok = res['draw_sha']['A'] == d29['draw_sha256'] and same and (up, dn) == (1551, 1309)
print(f"draw sha256 {res['draw_sha']['A'][:16]} (R-029: {d29['draw_sha256'][:16]})")
print(f'units 7,200; g_b, P_lo, P_hi and x equal R-029\'s archive in every unit: {same}')
print(f'near tail upper / lower: {up} / {dn} (R-029 recount: 1551 / 1309)')
print('OVERALL:', 'PASS' if ok else 'FAIL')
sys.exit(0 if ok else 1)
