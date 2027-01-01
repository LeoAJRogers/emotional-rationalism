"""Exploratory recount of R-029's archived JSON, and of R-028's, by the end's direction (upper or lower), not by
x's side. Written after R-029's registered run (Claude Opus 5.5, scheduled ER daily run, 2026-12-30); not registered.

R-029's near tail split by x (toward x when x = 1, away when x = 0), so in fit-level terms it sat at the upper end
in all four slices. This recount asks that directly, in both censuses: below 1/20, how many upper ends (P_hi - g_b,
P_hi < 1) and lower ends (g_b - P_lo, P_lo > 0); and which finite end is nearer. R-028's units are its family-and-
map records, unweighted and weighted by its P4 pairs.

Run from the repository root:
    python3 -I -B experiments/selection-capacity/r029-random-census/r029_json_recount.py \
        experiments/selection-capacity/r029-random-census/r029_random_census.json \
        experiments/selection-capacity/r028-breakpoints/r028_breakpoints.json
"""
import json
import sys
from fractions import Fraction as Fr

NEAR = Fr(1, 20)


def F(v):
    return None if v is None else Fr(v)


def ends(r):
    gb, lo, hi = F(r['g_b']), F(r['P_lo']), F(r['P_hi'])
    up = None if hi is None or hi >= 1 else hi - gb
    down = None if lo is None or lo <= 0 else gb - lo
    return up, down


def lt(a, b):
    return a is not None and (b is None or a < b)


def tally(recs, weight):
    out = {}
    for r in recs:
        up, down = ends(r)
        w = weight(r)
        for key in ('all', f"x = {r['x']}"):
            t = out.setdefault(key, {'up tail': 0, 'down tail': 0, 'up nearer': 0, 'down nearer': 0, 'equal': 0})
            t['up tail'] += w * (up is not None and up < NEAR)
            t['down tail'] += w * (down is not None and down < NEAR)
            t['up nearer' if lt(up, down) else ('down nearer' if lt(down, up) else 'equal')] += w
    return out


def show(lab, out):
    print(lab)
    for k in sorted(out):
        t = out[k]
        print(f"  {k}: near tail upper {t['up tail']} / lower {t['down tail']}; nearer end upper {t['up nearer']} / "
              f"lower {t['down nearer']} / equal or neither {t['equal']}")


def main():
    d29 = json.load(open(sys.argv[1]))
    u = d29['units']
    # consistency with the registered tallies: x's side is the upper end when x = 1
    ok = True
    for r in u:
        up, down = ends(r)
        dx, do = (up, down) if r['x'] == 1 else (down, up)
        ok &= dx == F(r['delta_x']) and do == F(r['delta_o'])
    print(f'R-029 records {len(u)}; ends re-derived from P_lo, P_hi and g_b match delta_x and delta_o: {ok}')
    show('R-029 (each unit once)', tally(u, lambda r: 1))
    for n in (4, 5):
        show(f'R-029, n = {n}', tally([r for r in u if r['n'] == n], lambda r: 1))
    d28 = json.load(open(sys.argv[2]))
    m = d28['maps']
    show("R-028 (family and map, unweighted)", tally(m, lambda r: 1))
    show("R-028 (weighted by P4 pairs)", tally(m, lambda r: r['pairs']))


if __name__ == '__main__':
    main()
