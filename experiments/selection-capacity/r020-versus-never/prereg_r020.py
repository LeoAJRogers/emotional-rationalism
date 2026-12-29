"""R-020 (Claude Opus 5.5, 2026-12-21): exact quantities fixed before the simulation is written. [MATH, exact]

Leap B of the 2026-12-20 weekly synthesis (ER #46, section 5): controlled against passive. For each of R-018's
six worlds, the exact long-run time in F of never prompting (policy 000) and of the other 7 policies, the gain
over never prompting H = U - v_000 = max(0, max_pi (v_pi - v_000)), the capacity W = U - L, which policies
attain H, and which rows each policy shares with never prompting. No data of any kind. Run from the
repository root:
    python3 -I experiments/selection-capacity/r020-versus-never/prereg_r020.py
"""
import contextlib
import io
import os
import sys
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'r018-contrast-band'))
sys.dont_write_bytecode = True
with contextlib.redirect_stdout(io.StringIO()):
    import r018_sim as r18                                  # noqa: E402  R-018, unchanged (its six worlds)
pe = r18.pe
POLICIES = r18.POLICIES
NEVER = (0, 0, 0)
assert POLICIES[0] == NEVER
OTHERS = POLICIES[1:]                                       # the 7 policies compared with never prompting


def lab(p):
    return ''.join(map(str, p))


def shared_rows(p, q):
    """States where policies p and q use the same (prompt, state) row, so the same posterior draw of it."""
    return [s for s in range(3) if p[s] == q[s]]


def equal_rows(P0, P1):
    """States where the two prompts' true rows are equal (prompting changes nothing there in truth); the posterior
    still draws the two rows separately, from separate data."""
    return [s for s in range(3) if P0[s] == P1[s]]


def world_table(rows):
    P0, P1 = rows
    v = {p: pe.occupancy(P0, P1, p) for p in POLICIES}
    U, L = max(v.values()), min(v.values())
    gains = {p: v[p] - v[NEVER] for p in OTHERS}
    H = max(Fr(0), max(gains.values()))
    return v, U, L, H, gains


if __name__ == '__main__':
    print('R-020 exact pre-run quantities [MATH]. Policy (a0, a1, a2) = prompt in states 0, 1 and F; 000 = never '
          'prompting.')
    for name, dlab, rows in r18.WORLDS:
        P0, P1 = rows
        for r in P0 + P1:
            assert sum(r) == 1 and min(r) >= 0
        v, U, L, H, gains = world_table(rows)
        W = U - L
        assert H == U - v[NEVER] and 0 <= H <= W
        print(f'\n{name} {dlab}: never {v[NEVER]} ({float(v[NEVER]):.4f}); U {U} ({float(U):.4f}); L {L} '
              f'({float(L):.4f}); W {W} ({float(W):.4f}); H = U - v_000 = {H} ({float(H):.4f})')
        print('  policies at U: ' + ', '.join(lab(p) for p in POLICIES if v[p] == U)
              + ' | at L: ' + ', '.join(lab(p) for p in POLICIES if v[p] == L))
        eq = equal_rows(P0, P1)
        print(f'  states whose two true rows are equal: {"".join("01F"[s] for s in eq) or "none"}')
        print('  v_pi - v_000, and the rows each policy shares with 000 in every posterior draw:')
        for p in OTHERS:
            sh = shared_rows(p, NEVER)
            print(f'    {lab(p)}: {str(gains[p]):>10} ({float(gains[p]):+.4f})  shares {len(sh)} '
                  f'({"".join("01F"[s] for s in sh) or "none"})')
        npos = sum(1 for g in gains.values() if g > 0)
        nzero = sum(1 for g in gains.values() if g == 0)
        print(f'  {npos} of 7 contrasts above 0, {nzero} exactly 0, {7 - npos - nzero} below 0')
