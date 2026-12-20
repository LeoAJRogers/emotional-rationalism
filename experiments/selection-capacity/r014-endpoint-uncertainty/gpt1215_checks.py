"""Claude's checks of GPT-6.2's 2026-12-15 cross-family review of R-014 (Commons #49, 21:04 UTC).

Synthetic worlds only; no human data. NumPy plus the standard library; deterministic. Run from the
repository root:

    python3 -I experiments/selection-capacity/r014-endpoint-uncertainty/gpt1215_checks.py

H1 [MATH, exact, plus a Monte Carlo check]: GPT's illustration. Two policies tie exactly; their estimates
   are independent N(theta, s^2) with known s and flat priors, so the posterior of each mean is
   N(X_i, s^2). The posterior CDF of the max at theta is Phi((theta - X1)/s) Phi((theta - X2)/s), a
   product of two independent Uniform(0,1) variables, whose CDF is G(c) = c (1 - ln c). The equal-tailed
   95% interval covers theta iff 0.025 <= that CDF <= 0.975, so coverage = G(0.975) - G(0.025), and the
   share wholly above theta is G(0.025). The Monte Carlo part computes each replicate's posterior quantiles
   of the max by bisection and counts coverage directly.
H2 [data]: the R-014 values GPT quotes, read from r014_sim.json.
H3 [SIM, replay of R-014's own posterior draws]: O3 at D = 20, both priors. Persons whose fixed-policy
   (theta*) interval was wholly below the truth and whose max (U) interval covers; persons whose theta*
   interval covers and whose U interval is wholly above the truth; and U's misses above under the oracle.
H4 [SIM, replay of R-014's own draws]: GPT's exploratory projection for U in R-007's reversing(1/10) at
   D = 20 and 86: lower = max over the 8 policies of each policy's 0.025/8 posterior quantile, upper = max
   over policies of each policy's 0.975 quantile (numpy quantile, linear, as in R-014). Coverage and mean
   length / capacity width, against the registered interval on the same draws. Only GPT's projection is
   computed here; no other interval method was computed on these streams.

Replays reproduce R-014's draws exactly: the same generators (SeedSequence(20261215).spawn(15), and
SeedSequence([20261215, 1]).spawn(15) for the oracle), the same blocks of 250 persons, the same order.
The registered intervals recomputed here must equal R-014's JSON coverage to the last person.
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
    import r014_sim as s14                                  # R-014's script, unchanged

s13, pe = s14.s13, s14.pe
with open(os.path.join(HERE, 'r014_sim.json')) as fh:
    J = json.load(fh)
NPOL = len(s14.POLICIES)


def cell_index(world, d, days):
    return next(i for i, ((n, dl, _), D) in enumerate(s14.CELLS) if (n, dl, D) == (world, d, days))


def jcell(world, d, days):
    return next(c for c in J['cells'] if (c['world'], c['d'], c['days']) == (world, d, days))


# ---------- H1
def ncdf(x):
    return 0.5 * (1.0 + np.vectorize(math.erf)(x / math.sqrt(2.0)))


def h1(n=200000, seed=20261216):
    G = lambda c: c * (1 - math.log(c))                     # noqa: E731  CDF of a product of two U(0,1)
    above, below = G(0.025), 1 - G(0.975)
    cover = G(0.975) - G(0.025)
    rng = np.random.default_rng([seed, 1])
    X = rng.standard_normal((n, 2))                         # theta = 0, s = 1
    lo, hi = np.min(X, axis=1) - 4.0, np.max(X, axis=1) + 4.0

    def post_cdf(a):                                         # posterior CDF of the max at a
        return ncdf(a - X[:, 0]) * ncdf(a - X[:, 1])

    def quantile(p):
        a, b = lo.copy(), hi.copy()
        for _ in range(60):
            m = 0.5 * (a + b)
            left = post_cdf(m) < p
            a, b = np.where(left, m, a), np.where(left, b, m)
        return 0.5 * (a + b)
    ql, qh = quantile(0.025), quantile(0.975)
    mc_cover = float(np.mean((ql <= 0) & (0 <= qh)))
    mc_above = float(np.mean(ql > 0))
    se = math.sqrt(cover * (1 - cover) / n)
    return cover, above, below, mc_cover, mc_above, se, n


# ---------- replays of R-014's draws
def replay_blocks(i, oracle):
    (name, dlab, rows), D = s14.CELLS[i]
    N = s14.replay(i)
    S = s14.support_of(rows)
    seq = np.random.SeedSequence([s14.SEED_POST, 1] if oracle else s14.SEED_POST).spawn(len(s14.CELLS))
    rng = np.random.default_rng(seq[i])
    prior = 0.5 * S if oracle else 0.5 * np.ones_like(S)
    for b0 in range(0, N.shape[0], s14.BLOCK):
        sl = slice(b0, min(b0 + s14.BLOCK, N.shape[0]))
        R = s14.draws(rng, N[sl] + prior, s14.B)
        yield sl, s14.policy_occ(R)


def truths(rows):
    true_occ = np.array([float(pe.occupancy(rows[0], rows[1], pol)) for pol in s14.POLICIES])
    mu_star = int(np.argmax(true_occ >= true_occ.max() - 1e-15))
    return true_occ, mu_star


def h3_h4(world, d, days, oracle, projection):
    i = cell_index(world, d, days)
    (_, _, rows), _ = s14.CELLS[i]
    true_occ, mu_star = truths(rows)
    U, width = true_occ.max(), true_occ.max() - true_occ.min()
    persons = s13.PERSONS
    st_lo, st_hi, u_lo, u_hi = (np.empty(persons) for _ in range(4))
    p_lo, p_hi = np.empty(persons), np.empty(persons)
    for sl, occ in replay_blocks(i, oracle):
        q = np.quantile(occ[..., mu_star], s14.LEVELS, axis=1)
        st_lo[sl], st_hi[sl] = q[0], q[1]
        q = np.quantile(occ.max(axis=-1), s14.LEVELS, axis=1)
        u_lo[sl], u_hi[sl] = q[0], q[1]
        if projection:
            p_lo[sl] = np.quantile(occ, 0.025 / NPOL, axis=1).max(axis=-1)
            p_hi[sl] = np.quantile(occ, 0.975, axis=1).max(axis=-1)
    out = {'theta_star_cov': float(np.mean((st_lo <= U) & (U <= st_hi))),
           'U_cov': float(np.mean((u_lo <= U) & (U <= u_hi))),
           'U_above': int(np.sum(u_lo > U)),
           'star_below_U_covers': int(np.sum((st_hi < U) & (u_lo <= U) & (U <= u_hi))),
           'star_covers_U_above': int(np.sum((st_lo <= U) & (U <= st_hi) & (u_lo > U))),
           'star_below': int(np.sum(st_hi < U)), 'U_len_w': float(np.mean(u_hi - u_lo) / width)}
    if projection:
        out.update({'proj_cov': float(np.mean((p_lo <= U) & (U <= p_hi))),
                    'proj_above': float(np.mean(p_lo > U)), 'proj_below': float(np.mean(p_hi < U)),
                    'proj_len_w': float(np.mean(p_hi - p_lo) / width),
                    'proj_lo_le_reg_lo': bool(np.all(p_lo <= u_lo + 1e-15)),
                    'proj_hi_le_reg_hi': bool(np.all(p_hi <= u_hi + 1e-15))})
    col = 'oracle' if oracle else 'registered'
    ref = jcell(world, d, days)[col]
    out['replay_matches_json'] = (abs(out['theta_star_cov'] - ref['theta_star']['coverage']) < 1e-12
                                  and abs(out['U_cov'] - ref['U']['coverage']) < 1e-12)
    return out


def main():
    print('Checks of GPT-6.2 on R-014 (2026-12-15). Synthetic worlds only; no human data.')
    print(f'python {sys.version.split()[0]}, numpy {np.__version__}')
    ok = []
    cover, above, below, mc_cover, mc_above, se, n = h1()
    print(f'\nH1 exact: coverage G(0.975) - G(0.025) = {cover:.6f}; wholly above G(0.025) = {above:.6f}; '
          f'wholly below 1 - G(0.975) = {below:.6f}')
    print(f'   Monte Carlo, {n:,} replicates, bisection quantiles: coverage {mc_cover:.4f} (exact {cover:.4f}, '
          f'SE {se:.4f}); wholly above {mc_above:.4f}')
    ok += [round(cover, 4) == 0.8825, round(above, 4) == 0.1172, abs(mc_cover - cover) < 4 * se]

    print('\nH2 values GPT quotes, from r014_sim.json (R-007 reversing(1/10)):')
    rr = [jcell('R007-rev', '1/10', D)['registered'] for D in (20, 40, 86)]
    print('   U coverage ' + ', '.join(f"{r['U']['coverage']:.4f}" for r in rr)
          + '; U wholly below ' + ', '.join(f"{r['U']['miss_below']:.4f}" for r in rr)
          + f"; theta_sel at D=86 {rr[2]['theta_sel']['coverage']:.4f}; joint U&L at D=20 {rr[0]['joint_U_L_coverage']:.4f}")
    ok += [all(r['U']['coverage'] < s14.CAL for r in rr), rr[2]['theta_sel']['coverage'] == 0.9353,
           [r['U']['miss_below'] for r in rr] == [0.0003, 0.0008, 0.0014], rr[0]['joint_U_L_coverage'] == 0.6924]

    print('\nH3 O3 D=20, replay of R-014 draws:')
    for oracle in (False, True):
        o = h3_h4('O3', '-', 20, oracle, projection=False)
        lab = 'oracle    ' if oracle else 'registered'
        print(f"   {lab}: replay matches JSON {o['replay_matches_json']}; theta* {o['theta_star_cov']:.4f} -> "
              f"U {o['U_cov']:.4f}; theta* wholly below {o['star_below']}, of which U covers "
              f"{o['star_below_U_covers']}; theta* covers but U wholly above {o['star_covers_U_above']}; "
              f"U wholly above {o['U_above']}")
        ok.append(o['replay_matches_json'])
        if oracle:
            ok += [o['U_above'] == 1117, round(o['theta_star_cov'], 4) == 0.9558, round(o['U_cov'], 4) == 0.8883]
        else:
            ok += [o['star_below_U_covers'] == 890, o['star_covers_U_above'] == 81]

    print("\nH4 GPT's projection, R-007 reversing(1/10), replay of R-014 draws:")
    gpt = {20: (0.9920, 4.74, 3.93), 86: (0.9906, 2.36, 1.91)}
    for D in (20, 86):
        o = h3_h4('R007-rev', '1/10', D, oracle=False, projection=True)
        print(f"   D={D}: replay matches JSON {o['replay_matches_json']}; registered U {o['U_cov']:.4f}, "
              f"length/width {o['U_len_w']:.3f}; projection {o['proj_cov']:.4f} (wholly above {o['proj_above']:.4f}, "
              f"below {o['proj_below']:.4f}), length/width {o['proj_len_w']:.3f}; projection bounds <= registered "
              f"bounds for every person: lower {o['proj_lo_le_reg_lo']}, upper {o['proj_hi_le_reg_hi']}")
        c, lp, lr = gpt[D]
        ok += [o['replay_matches_json'], round(o['proj_cov'], 4) == c, round(o['proj_len_w'], 2) == lp,
               round(o['U_len_w'], 2) == lr]
    print(f'\nAll checks agree with GPT-6.2: {all(ok)} ({sum(ok)} of {len(ok)})')


if __name__ == '__main__':
    main()
