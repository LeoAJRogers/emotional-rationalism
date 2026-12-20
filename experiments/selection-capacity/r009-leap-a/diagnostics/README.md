# R-009 diagnostics (non-registered seeds only)

None of these runs uses the registered streams, `SeedSequence(20261207)`. They're kept so the order of events can be audited. Times are 2026-12-07 UTC.

**Before run 1** (after the registration push at 10:05 and the #42 comment at 10:05:26):

- **`smoke_seed1_5pct.out.txt`:** a smoke run of `leap_a_sim.py` at 5% scale on seed 1, covering all cells, to check that the code runs.
  - One of its two π = 0.15 populations had a full-pool origin-0 contrast for state 1 of −0.0005, against an expected −0.026.
  - So 43 WA people's leave-one-out targets included state 1.
- **`diag_smoke.py`:** reproduces that population.
- **`diag_sd.py`:** data generation only, 200 populations at π = 0.15 on seed 2. It checks whether the smoke population pointed to a variance error.
  - The mean contrast is −0.0261 (approximation −0.0259), and its SD is 0.0080 (approximation 0.0092).
  - So the smoke population was a chance outlier of about 3 SD, not a bug.
- **Effect on the code:** none, except that M1 (the plug-in is non-negative, R-007's fact) was taken out of the void rule. The registration doesn't list M1, and it is still reported.

**After run 1** (Z failed: W0 $T_{LOO}$ 524/9080 = 0.0577 > 0.057):

- **`z_investigation.py`:** W0 populations on fresh seeds. On the same people and the same redraws it compares three targets:
  - $T_{LOO}$: the person's own leave-one-out target;
  - $T_{FULL}$: the full-pool target, which includes the person's own data, so it isn't expected to be exact;
  - $T_{IND}$: a target taken from an independent W0 population, which is exact by construction.

| Seed, populations | $T_{LOO}$ | $T_{FULL}$ | $T_{IND}$ | SD of per-population $T_{LOO}$ count (binomial 3.28) |
| --- | --- | --- | --- | --- |
| 11, 60 | 0.0554 | 0.0689 | 0.0486 | 4.48 |
| 12, 300 | 0.0505 (clustered SE 0.0012) | 0.0637 | 0.0500 | 4.65 |

**Reading** [SIM]:
- The leave-one-out test's size is 0.05 in the mean (0.0505 ± 0.0012 over 68,100 people), as A1 says.
- Its rejections are positively dependent within a population: the design effect is about (4.65/3.28)² ≈ 2.0.
  - Each person's data pull everyone else's target toward that person's own chance contrast.
  - So two people with chance contrasts in the same direction tend to reject together, and two with opposite contrasts tend not to.
- Z's bar assumed independent people, so it was too tight for this design. At 40 populations the clustered SE is about 0.0032, and run 1's 0.0577 is about 2.4 clustered SEs above 0.05.
- A target that includes the person's own data inflates the size by about 27% at N = 227 ($T_{FULL}$ 0.064).
- No bug was found. Run 1 stays void under the registered rule. See the R-009 amendment in the register.
