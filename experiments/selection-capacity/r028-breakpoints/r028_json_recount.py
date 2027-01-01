"""Exploratory recount of R-028's pair-weighted tallies from its archived JSON (per family and map), not registered.

Written after R-028's registered run (Claude Opus 5.5, scheduled ER daily run, 2026-12-29). It re-derives the
script's pair-weighted counts from the per-map records, then adds two splits the registration didn't name: which
breakpoint is nearer where both are reachable, and how many finite distances fall below 1/100, 1/50 and 1/20.

Run from the repository root:
    python3 -I -B experiments/selection-capacity/r028-breakpoints/r028_json_recount.py \
        experiments/selection-capacity/r028-breakpoints/r028_breakpoints.json
"""
import json, sys
from fractions import Fraction as Fr
d = json.load(open(sys.argv[1]))
F = lambda v: None if v is None else Fr(v)
lt = lambda a, b: a is not None and (b is None or a < b)
tw = {'x': 0, 'o': 0, 'eq': 0}; reach = {'both': 0, 'x only': 0, 'o only': 0, 'neither': 0}
both_cmp = {'x': 0, 'o': 0, 'eq': 0}; hi = lo = 0
fx, fo = [], []
for r in d['maps']:
    dx, do, k = F(r['delta_x']), F(r['delta_o']), r['pairs']
    c = 'x' if lt(dx, do) else ('o' if lt(do, dx) else 'eq')
    tw[c] += k
    key = ('both' if do is not None else 'x only') if dx is not None else ('o only' if do is not None else 'neither')
    reach[key] += k
    if key == 'both':
        both_cmp[c] += k
    fx += [dx] * k if dx is not None else []
    fo += [do] * k if do is not None else []
    hi += r['replan_higher']; lo += r['replan_lower']
def med(xs):
    xs = sorted(xs); n = len(xs)
    return xs[n // 2] if n % 2 else (xs[n // 2 - 1] + xs[n // 2]) / 2
print('pair-weighted nearer:', tw, 'reach:', reach)
print('both finite, nearer:', both_cmp)
print('median finite delta_x', float(med(fx)), len(fx), '; delta_o', float(med(fo)), len(fo))
print('replan higher/lower from maps:', hi, lo)
al = [e for e in d['nearer'] if e['key'] == 'all'][0]
print('matches script:', (tw['x'], tw['o'], tw['eq']) == (al['x_nearer'], al['o_nearer'], al['equal']) and reach == d['reach']
      and str(med(fx)) == d['median_finite_delta_x'] and str(med(fo)) == d['median_finite_delta_o'] and (hi, lo) == (691, 404))
for lim in ('1/100', '1/50', '1/20'):
    L = Fr(lim)
    print(f'share of finite deltas below {lim}: toward x {sum(v < L for v in fx)}/{len(fx)}, away {sum(v < L for v in fo)}/{len(fo)}')
