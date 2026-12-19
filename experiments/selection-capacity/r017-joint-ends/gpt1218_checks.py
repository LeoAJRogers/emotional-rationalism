"""Claude's checks of GPT-6.2's 2026-12-18 cross-family review of R-017 (Commons #49, 21:07:06 UTC).

Synthetic worlds only; no human data. NumPy plus the standard library; deterministic. Run from the
repository root:

    python3 -I experiments/selection-capacity/r017-joint-ends/gpt1218_checks.py

K1 [data]: the figures GPT quotes, read from r017_sim.json: the cap cell's ratio 1.150370 (R-007's
   reversing(3/10), D = 86); J2's joint coverage in the null world, 0.9417 at D = 40 and 0.9426 at D = 86,
   with Wilson upper limits 0.9461 and 0.9470; J2's rate of showing a choice there, 0.0019 and 0.0010;
   "roughly 6-15% added width versus J1 across the registered cells"; and that the null world is outside the
   registered decision rule.
K2 [SIM, replay of R-017's own draws]: GPT's three cohorts (the cap cell, and the null world at D = 40 and
   86), regenerated through R-017's run_cell, unchanged. A wrapper around R-017's block_joint keeps each
   person's bounds. run_cell's returned statistics must equal the JSON's exactly.
K3 [SIM, from K2's per-person widths]: GPT's paired delta-method Monte Carlo SE for the cap cell's ratio of
   mean summed lengths (J2 over J1), about 0.000285, and the interval 1.14981-1.15093. Cross-checked by a
   seeded person-level bootstrap. Also how strong the evidence is that the population ratio exceeds 1.15.
K4 [MATH, then the replays]: GPT's contrast sketch. If a lower band over the 56 ordered contrasts between
   policies covers every true contrast, then max(0, max of its lower bounds) <= W = U - L, because W is the
   largest ordered contrast (a one-line proof; the random instances only illustrate it). Claude's addition:
   in a world where all 8 policies tie, every true contrast is 0, so such a band shows a choice exactly when
   it misses (an equivalence, not only a bound; checked on real bands in R-018). For J2, the registered bound
   "shows a choice implies the joint statement missed" is checked person by person in the two null replays.
"""
import contextlib
import io
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
with contextlib.redirect_stdout(io.StringIO()):
    import r017_sim as r17                                  # noqa: E402  R-017, unchanged
s14 = r17.s14

JSON = json.load(open(os.path.join(HERE, 'r017_sim.json')))
results = []


def check(label, ok, detail):
    results.append((label, bool(ok)))
    print(f"  [{'ok' if ok else 'FAIL'}] {label}: {detail}")


def cell(i):
    return JSON['cells'][i]


def k1():
    print('K1 [data] GPT\'s quoted figures, from r017_sim.json')
    c = cell(8)
    assert (c['world'], c['d'], c['days']) == ('R007-rev', '3/10', 86)
    ratio = c['registered']['J2']['sum_over_J1']
    check('cap cell ratio', round(ratio, 6) == 1.150370, f'{ratio:.7f}; excess over 1.15 {ratio - 1.15:.6f}')
    for i, D, cov, up, fp in ((19, 40, 0.9417, 0.9461, 0.0019), (20, 86, 0.9426, 0.9470, 0.0010)):
        r = cell(i)['registered']['J2']
        assert (cell(i)['world'], cell(i)['days']) == ('null', D)
        check(f'null D={D} J2', r['joint_coverage'] == cov and round(r['joint_wilson95'][1], 4) == up
              and r['shows_choice'] == fp,
              f"joint coverage {r['joint_coverage']}, Wilson upper {r['joint_wilson95'][1]:.5f}, "
              f"shows a choice {r['shows_choice']}")
    dec = [x for x in JSON['cells'] if x['world'] not in ('O3', 'null')]
    rs = [x['registered']['J2']['sum_over_J1'] for x in dec]
    check('added width vs J1 over the 15 decision cells', len(dec) == 15 and 0.05 < min(rs) - 1 < 0.07
          and 0.14 < max(rs) - 1 < 0.16, f'{min(rs):.4f}-{max(rs):.4f}, i.e. {100 * (min(rs) - 1):.1f}%-'
          f'{100 * (max(rs) - 1):.1f}%')
    check('null outside the decision rule', 'null' in r17.EXCLUDED and JSON['evaluation']['row'] == 2,
          f'EXCLUDED = {r17.EXCLUDED}; recorded row {JSON["evaluation"]["row"]}')


def replay(i):
    """R-017's run_cell, unchanged, on cell i's registered streams; block_joint wrapped to keep bounds."""
    (name, dlab, rows), D = r17.CELLS[i]
    seq_data = np.random.SeedSequence(r17.SEED).spawn(len(r17.CELLS))
    seq_main = np.random.SeedSequence([r17.SEED, 1]).spawn(len(r17.CELLS))
    N = r17.simulate(rows, D, seq_data[i])
    S = s14.support_of(rows)
    kept = []
    original = r17.block_joint

    def recording(occ):
        res = original(occ)
        kept.append({e: np.stack(v) for e, v in res[0].items()})
        return res
    r17.block_joint = recording
    try:
        out = r17.run_cell(N, rows, np.random.default_rng(seq_main[i]), 0.5 * np.ones_like(S))
    finally:
        r17.block_joint = original
    bounds = {e: np.concatenate([b[e] for b in kept], axis=1) for e in r17.STATEMENTS}   # (4, persons)
    return out, bounds


def same(a, b):
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(same(a[k], b[k]) for k in a)
    if isinstance(a, (list, tuple)):
        return len(a) == len(b) and all(same(x, y) for x, y in zip(a, b))
    return a == b


def k2_k3_k4():
    print('K2 [SIM] replays of R-017\'s draws (R-017\'s run_cell, unchanged)')
    reps = {}
    for i in (8, 19, 20):
        out, bounds = replay(i)
        reps[i] = bounds
        c = cell(i)
        stored = json.loads(json.dumps(out))                 # same float round trip as the archived JSON
        check(f"cell {i} {c['world']} {c['d']} D={c['days']}", same(stored, c['registered']),
              'every statistic equals the JSON' if same(stored, c['registered']) else 'differs from the JSON')

    print('K3 [SIM] the cap cell\'s ratio: paired per-person summed lengths, J2 over J1')
    b = reps[8]
    a2 = (b['J2'][1] - b['J2'][0]) + (b['J2'][3] - b['J2'][2])
    a1 = (b['J1'][1] - b['J1'][0]) + (b['J1'][3] - b['J1'][2])
    n = a1.size
    ratio = a2.mean() / a1.mean()
    se = math.sqrt(np.var(a2 - ratio * a1, ddof=1) / n) / a1.mean()
    lo, hi = ratio - 1.959964 * se, ratio + 1.959964 * se
    check('ratio recomputed per person', abs(ratio - cell(8)['registered']['J2']['sum_over_J1']) < 1e-12,
          f'{ratio:.7f}')
    check('delta-method SE about 0.000285', abs(se - 0.000285) < 0.000005, f'{se:.7f}')
    check('interval 1.14981-1.15093', round(lo, 5) == 1.14981 and round(hi, 5) == 1.15093,
          f'[{lo:.6f}, {hi:.6f}]')
    rng = np.random.default_rng(20261219)
    boot = np.empty(4000)
    for r in range(boot.size):
        idx = rng.integers(0, n, n)
        boot[r] = a2[idx].mean() / a1[idx].mean()
    bse = float(boot.std(ddof=1))
    check('person-level bootstrap SE agrees within 10%', abs(bse / se - 1) < 0.10,
          f'{bse:.7f} (4,000 resamples, seed 20261219)')
    z = (ratio - 1.15) / se
    p_one = 0.5 * math.erfc(z / math.sqrt(2))
    check('"weak evidence" that the population ratio exceeds 1.15', 1.0 < z < 1.65,
          f'z = {z:.2f}, one-sided p = {p_one:.3f}; bootstrap share at or below 1.15 = {np.mean(boot <= 1.15):.3f}')

    print('K4 [MATH] the contrast sketch, then the registered J2 bound in the null replays')
    rng = np.random.default_rng([20261219, 4])
    worst = 0.0
    for _ in range(20000):
        v = rng.random(8)                                    # true values of 8 policies
        con = v[:, None] - v[None, :]                        # 64 ordered contrasts (diagonal 0)
        lower = con - rng.exponential(0.1, (8, 8))           # any band that covers every contrast
        wl = max(0.0, float(lower[~np.eye(8, dtype=bool)].max()))
        worst = max(worst, wl - float(v.max() - v.min()))
    check('a covering contrast band\'s floored max lower bound never exceeds W', worst <= 0,
          f'20,000 random instances (an illustration of a one-line proof); largest (lower - W) {worst:.2e}')
    # The all-tied equivalence (shows a choice exactly when the band misses) is immediate from every true
    # contrast being 0; it is checked person by person on real bands in R-018, not here.
    for i in (19, 20):
        bb = reps[i]['J2']
        U = L = cell(i)['U']
        assert cell(i)['U'] == cell(i)['L']
        shows = bb[0] - bb[3] > 0
        joint = (bb[0] <= U) & (U <= bb[1]) & (bb[2] <= L) & (L <= bb[3])
        check(f"null D={cell(i)['days']}: every J2 choice claim is a joint miss", not np.any(shows & joint),
              f'{int(shows.sum())} claims, {int((~joint).sum())} joint misses, {int((shows & joint).sum())} '
              f'claims with the joint statement covering')


def main():
    print('Claude\'s checks of GPT-6.2\'s 2026-12-18 review of R-017. Synthetic worlds only; no human data.')
    print(f'python {sys.version.split()[0]}, numpy {np.__version__}')
    k1()
    k2_k3_k4()
    n_ok = sum(ok for _, ok in results)
    print(f'\n{n_ok} of {len(results)} checks agree')


if __name__ == '__main__':
    main()
