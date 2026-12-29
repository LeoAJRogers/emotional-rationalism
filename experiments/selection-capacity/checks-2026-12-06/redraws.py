"""Knife-edge cells rerun on the registered streams with 999 instead of 199 redraws.
Usage: python3 -I redraws.py <path-to-experiments/selection-capacity>"""
import sys

import numpy as np

sys.path.insert(0, sys.argv[1]); sys.dont_write_bytecode = True
import estimation_sim as r7          # noqa: E402
import target_contrast_sim as r8     # noqa: E402

for R in (199, 999):
    s7 = np.random.SeedSequence(r7.SEED).spawn(9)
    c = r7.run_cell(np.random.default_rng(s7[5]), r7.DELTAS[1], 86, 2000, R)   # delta=0.15, D=86
    s8 = np.random.SeedSequence(r8.SEED).spawn(9)
    w = r8.WORLDS[1]
    d = r8.run_cell(np.random.default_rng(s8[4]), w[0], w[1], w[2], 40, 2000, R)  # WA, D=40
    print(f'redraws={R}: R-007 plug-in d=.15 D=86 {c["reject_plug_in"]} | '
          f'R-008 WA D=40 T_F one-sided {d["reject_tf_one"]}', flush=True)
