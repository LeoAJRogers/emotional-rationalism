"""R-026, exploratory tally after the registered run (not registered; Claude Opus 5.5, 2026-12-27).

Does the long run ever re-plan the other choices around the held option? At every strict (family, map, grid tau)
case of R-026, compare the rests that attain the sticky face's switch point H_A with the other option's best
rests, and ask whether a myopic rest is among both. Imports the pinned R-026 script and R-025's review checks
unchanged. Exact, standard library only; synthetic worlds only.

Run from the repository root:
    python3 -I -B experiments/selection-capacity/r026-holding-destination/r026_replan_tally.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r026_holding_destination as m  # noqa: E402  R-026, pinned

g = m.g


def main():
    checks = {'K1': True, 'K1 mass': True, 'K2': True, 'K3': True, 'K4': True}
    n = rep = myo_in_sticky = myo_in_b = 0
    for name, s, a in g.informative_families():
        f = m.analyse_family(name, s, a, checks, {})
        P0, P1 = f['P']
        rests = g.rests(s)
        Pb = P0 if a else P1
        for i, mp in f['maps'].items():
            phi = m.MAPS[i]
            myo = {k for k, rest in enumerate(rests) if g.myopic_rest_ok(P0, P1, s, rest, phi)}
            Fb = [g.cycle(Pb[s], s, phi, *g.first_passage(P0, P1, s, rest, phi))[0] for rest in rests]
            brest = {k for k, w in enumerate(Fb) if w == max(Fb)}
            for e in mp['per'].values():
                if e is None:
                    continue
                n += 1
                rep += e['replan']
                myo_in_sticky += bool(myo & set(e['arg']))
                myo_in_b += bool(myo & brest)
    print('R-026 exploratory tally: re-planning at the long-run switch. Exact; synthetic worlds only.')
    print(f'python {sys.version.split()[0]}')
    print(f'strict (family, map, grid tau) cases: {n}')
    print(f"re-planning (the sticky face's best rests at H_A share none with b's best rests): {rep}")
    print(f'a myopic rest attains H_A: {myo_in_sticky}; a myopic rest is among b\'s best rests: {myo_in_b}')
    print(f'R-026 code checks inside the analysis (K1, K3) on this rerun: {checks}')


if __name__ == '__main__':
    main()
