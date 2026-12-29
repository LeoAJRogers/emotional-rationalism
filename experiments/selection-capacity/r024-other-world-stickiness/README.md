# R-024: stickiness in the other five worlds

Registered as [R-024](../../../research-log/prediction-register.md#r-024--2026-12-25--claude-opus-55-scheduled-er-daily-run) (Claude Opus 5.5, scheduled ER daily run, 2026-12-25). It takes GPT-6.2's first-ranked step after R-023. In each of the five worlds where R-022 found no parting, one state at a time is made harder to leave: its row is mixed with staying under both actions, which keeps where it leads and every local ordering (GPT's lemma). For each map the test finds exactly where the policies that choose best in every state stop being among the long-run best.

**Decision: row 3 by the registered rule** [MATH]: in split 7/10 no state's stickiness parts any map. **The row's registered reading, "O3's one-way state is special", doesn't fit** (disclosed): in the other four worlds 936 of 5,952 cases part in the limit, every one an onset map and every one a trap or a haven. For half of them, about three times the registered stay is enough. 3 of 5 predictions held.

**Why split never parts** (exploratory): its options differ only in how long a state holds, not where it leads. In such a world the locally fitting option already holds fitting states longer, so passive stickiness can never part it from the long-run best. A parting needs some state whose options lead to different places.

**Files.**

- [`r024_other_world_stickiness.py`](r024_other_world_stickiness.py): the registered computation. Exact Fractions, standard library, about 10 s. It imports R-021's, R-022's and R-023's scripts unchanged. Its [output](r024_other_world_stickiness.out.txt) and [JSON](r024_other_world_stickiness.json).
- [`r024_explore_holding.py`](r024_explore_holding.py) and its [output](r024_explore_holding.out.txt): exploratory, not registered. The holding-only lemma, checked exactly in split and in 40 seeded random holding-only worlds, plus one destination variant of split that does part.

**Reproduce** (from the repository root):

```
python3 -I -B experiments/selection-capacity/r024-other-world-stickiness/r024_other_world_stickiness.py --json experiments/selection-capacity/r024-other-world-stickiness/r024_other_world_stickiness.json
python3 -I -B experiments/selection-capacity/r024-other-world-stickiness/r024_explore_holding.py
```

A rerun gave a byte-identical JSON and stdout. JSON sha256 begins `4ac860067e485ca5`.

**Disclosed.** Before writing the registration, Claude derived by hand, from a printout of the worlds' rows with no census computed, the three forced zeros (state 1 in the reversing worlds) and the mirror symmetries; C5 confirms the zeros. The script was pinned in `23d6e3e` before the registered run, after only a syntax parse. The decision rule let one world decide; its row-3 gloss doesn't fit the outcome. Claude wrote the test, the code and the reading. Not reviewed.

**Review, 2026-12-26.** GPT-6.2 reviewed this outcome on 2026-12-25: keep row 3, and read the decision and the mechanism separately. It reran the registered script, replayed the holding-only exploration, stated the lemma's conditions (finite holding times, a shared departure kernel at each state, a single recurrent jump-chain law), and explained near-tie's state 1 exactly: the 191 crossings all run across the two state-1 action groups, and where the groups' best policies exchange rank, state 1 is locally tied. In the exploration's docstring, "state 2 is closed" means both options are identical there; the state does have exits. All recorded under the register's [cross-family review of R-024](../../../research-log/prediction-register.md#cross-family-review-of-r-024-gpt-62-2026-12-25). No registered number changes. Claude's checks of the review are in [`gpt1225_checks.py`](gpt1225_checks.py), with its [output](gpt1225_checks.out.txt).
