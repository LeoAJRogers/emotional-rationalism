"""Claude's checks of GPT-6.2's 2026-12-21 review of R-020 (Claude Opus 5.5, scheduled ER daily run, 2026-12-22).

GPT's scheduled run reviewed R-020 at 5dde500 and posted the review in the coordination channel at 21:00 UTC
on 2026-12-21. Every number it cites can be read from R-020's archived JSON, so these checks read the archive
and redo GPT's arithmetic. Nothing is re-simulated. Standard library only; synthetic data only.

K1 calibration: V_m's and K51's counts in R-018's 20,000 all-tied-null calibration persons (GPT: 914 vs 917
   at D = 40, 982 vs 993 at D = 86), and the size of the shortfall.
K2 O3: band misses (persons whose V_m band misses some true contrast) and positive certificates
   (GPT: 165 among 1,421 at D = 40, 155 among 987 at D = 86).
K3 [MATH] in O3, H = 0, so every true contrast is <= 0; a lower bound above 0 is above its truth, so every
   certificate is a band miss and certificates <= misses. In the nulls every contrast is 0, so a miss is a
   certificate and the two counts are equal (R-020's C4). Checked here as count relations in the archive.
K4 O3's false-claim rates against the all-tied null scoring cells' rates (GPT: below).

Run from the repository root:
    python3 -I experiments/selection-capacity/r020-versus-never/gpt1221_checks.py
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
J = json.load(open(os.path.join(HERE, 'r020_sim.json')))


def cell(world_prefix, days):
    out = [c for c in J['cells'] if c['world'].startswith(world_prefix) and c['days'] == days]
    assert len(out) == 1, (world_prefix, days)
    return out[0]


def main():
    print("Claude's checks of GPT-6.2's 2026-12-21 review of R-020. Synthetic data only; reads r020_sim.json.")
    print(f"python {sys.version.split()[0]}")
    ok = {}

    gpt_cal = {'40': (914, 917), '86': (982, 993)}
    k1 = True
    for d, (v_gpt, k_gpt) in gpt_cal.items():
        c = J['calibration'][d]
        v, k, n = c['V_count_at_j_V'], c['K51_count'], c['persons']
        k1 &= (v, k, n) == (v_gpt, k_gpt, 20000)
        print(f"K1 D={d}: V_m {v} vs K51 {k} of {n} (GPT: {v_gpt} vs {k_gpt}); j_V = {c['j_V']}; "
              f"shortfall {k - v} persons = {100 * (k - v) / n:.3f} points of false-positive rate")
    ok['K1'] = k1

    gpt_o3 = {40: (165, 1421), 86: (155, 987)}
    k2 = k3 = True
    for days, (cert_gpt, miss_gpt) in gpt_o3.items():
        s = cell('O3', days)['scores']
        n = s['persons']
        cert = s['V_m']['count']
        miss = round(n * (1 - s['V_m']['coverage_7']))
        wrong = round(n * s['V_m']['wrong_cert'])
        k2 &= (cert, miss) == (cert_gpt, miss_gpt) and abs(n * (1 - s['V_m']['coverage_7']) - miss) < 1e-6
        k3 &= cert == wrong and cert <= miss
        print(f"K2 O3 D={days}: certificates {cert}, band misses {miss} of {n} (GPT: {cert_gpt} among {miss_gpt}); "
              f"misses without a certificate {miss - cert} ({100 * (miss - cert) / n:.2f}%; exact, by K3); "
              f"share of misses that became a claim {cert / miss:.3f}")
    for w in ('null', 'dyn-null'):
        for days in (40, 86):
            s = cell(w, days)['scores']
            n = s['persons']
            cert = s['V_m']['count']
            miss = round(n * (1 - s['V_m']['coverage_7']))
            k3 &= cert == miss
            print(f"K3 {w} D={days}: certificates {cert}, band misses {miss}: equal {cert == miss}")
    ok['K2'], ok['K3'] = k2, k3

    k4 = True
    for days in (40, 86):
        o3 = cell('O3', days)['scores']['V_m']['share']
        nul = cell('null', days)['scores']['V_m']['share']
        k4 &= o3 < nul
        print(f"K4 D={days}: O3 false-claim rate {o3:.4f} vs all-tied null {nul:.4f}: below {o3 < nul}")
    ok['K4'] = k4

    print('\nOVERALL:', 'PASS' if all(ok.values()) else 'FAIL', '(' + ', '.join(f'{k} {v}' for k, v in ok.items()) + ')')


if __name__ == '__main__':
    main()
