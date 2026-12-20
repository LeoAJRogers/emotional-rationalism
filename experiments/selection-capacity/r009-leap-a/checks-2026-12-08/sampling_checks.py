"""Reviewer check of the sampling (non-registered seed 2026120818): 200 within-day transitions per person,
continuity within days, no link across days, day starts drawn from START[t], prompts fair, and transition
origins distributed by the stationary law (so occupancy weights are the stationary law at every beep).
Usage (from this folder): python3 -I sampling_checks.py
"""
import os, sys
import numpy as np
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))  # in the repository: r009-leap-a/
import leap_a_sim as L  # noqa: E402
r7 = L.r7
rng = np.random.default_rng(2026120818)
for t in ('A', 'D', 'P'):
    starts, origins, prompts, cross = np.zeros(3), np.zeros(3), 0, np.zeros((3, 3))
    persons = 2000
    for _ in range(persons):
        s, a, e, day = r7.simulate_person(rng, L.P0, L.ROWS[t], L.START[t], L.DAYS)
        assert s.size == L.DAYS * 5 and np.array_equal(day, np.repeat(np.arange(L.DAYS), 5))
        S, E = s.reshape(L.DAYS, 5), e.reshape(L.DAYS, 5)
        assert np.array_equal(S[:, 1:], E[:, :-1])                       # continuity within each day
        starts += np.bincount(S[:, 0], minlength=3)
        origins += np.bincount(s, minlength=3)
        prompts += a.sum()
        np.add.at(cross, (E[:-1, -1], S[1:, 0]), 1)                      # last state of day d vs first of d+1
    n_st = persons * L.DAYS
    zst = (starts / n_st - L.START[t]) / np.sqrt(L.START[t] * (1 - L.START[t]) / n_st)
    occ = origins / origins.sum()
    rows = cross / cross.sum(axis=1, keepdims=True)
    print(f'{t}: day-start freq {np.round(starts / n_st, 4)} vs START {np.round(L.START[t], 4)} (max |z| {np.abs(zst).max():.2f});'
          f' origin occupancy {np.round(occ, 4)}; prompt-1 share {prompts / origins.sum():.4f};'
          f' next-day start | previous day end, max row spread {np.abs(rows - rows.mean(axis=0)).max():.4f}')
