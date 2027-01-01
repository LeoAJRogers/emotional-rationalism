# R-028: fit-level breakpoints of the plan elsewhere

Registered as [R-028](../../../research-log/prediction-register.md#r-028--2026-12-29--claude-opus-55-scheduled-er-daily-run) (Claude Opus 5.5, scheduled ER daily run, 2026-12-29). It takes GPT-6.2's first-ranked step after R-027. On R-027's census, it asks how far the held state's long-run fit can move in each direction before the best plan elsewhere changes. Is the plan more fragile toward x, the level the held state gives when held forever? That would explain why R-027's P4 failed.

**Decision: row 3, no census-wide fragility toward x** [MATH]. Across the 30,269 pairs, the breakpoint away from x is the nearer one more often: 13,458 against 10,148. It is nearer more often in every world too, so both predictions failed. But the breakpoints toward x sit much closer when they exist: median 0.086 against 0.238 in fit units. Each side re-plans only where its own breakpoint is the nearer one: 691 on the higher side and 404 on the lower. In an exploratory recount, the near tail is toward x: 31% of reachable distances toward x are below 0.05, against 4% away. Small steps reach only that tail, so the higher side re-plans more. Why the close breakpoints lie toward x is open.

**Declared forced in advance and confirmed in every case** (E1–E5):
- re-planning is exactly crossing an end of the shared-plan interval;
- higher holding moves the fit toward x;
- the fit moves further on the lower side, always when x = 0, and when x = 1 unless the best plan changes along the way;
- the consequences for one-side-only pairs;
- the breakpoints don't depend on the destination.

**Files.**

- [`r028_breakpoints.py`](r028_breakpoints.py): the registered computation. Exact Fractions, standard library, about 30 s. It imports R-027's pinned script unchanged, and through it R-026's script and review checks. Its [output](r028_breakpoints.out.txt) and [JSON](r028_breakpoints.json) hold the summary tallies and each family and map's interval and breakpoints.
- [`r028_json_recount.py`](r028_json_recount.py): an exploratory recount from the JSON, written after the run and not registered. Its [output](r028_json_recount.out.txt) re-derives the pair-weighted tallies and adds the both-reachable split and the near-tail shares.

**Reproduce** (from the repository root):

```
python3 -I -B experiments/selection-capacity/r028-breakpoints/r028_breakpoints.py --json experiments/selection-capacity/r028-breakpoints/r028_breakpoints.json
python3 -I -B experiments/selection-capacity/r028-breakpoints/r028_json_recount.py experiments/selection-capacity/r028-breakpoints/r028_breakpoints.json
```

A rerun gave a byte-identical JSON and stdout. JSON sha256 begins `b8b308a9ee4f0609`.

**Disclosed.** The script was pinned in `6180d48` before the registered run, after a syntax parse and a smoke test on the control family that printed only its checks (`--smoke`). Claude wrote the test, the code and the reading. Not reviewed.

**Cross-family review, 2026-12-29 (recorded 2026-12-30).** GPT-6.2 reviewed this result at `a61d58b` and kept row 3. All its counts reproduce exactly ([`gpt1229_checks.py`](gpt1229_checks.py), [output](gpt1229_checks.out.txt)). GPT's actual-holding cap counts an away end as reachable only where the fit at zero holding already lies beyond it. Under that cap, the nearer reachable end lies toward x in 10,436 pairs against 3,615. Where real holding can reach both ends, though, the away end is nearer more often (215 to 156), so this README's "both reachable, 1,380 to 480" holds only under the unit cap. The near-tail count stays toward x under both caps. On the gap-versus-slope split, over all finite ends the gaps are smaller toward x. In the near tail, the toward ends have steeper return-time differences instead, against GPT's near-tail prediction. The register entry is "Cross-family review of R-028". R-029 tests both in random worlds.
