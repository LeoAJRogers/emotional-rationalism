# Weekly synthesis, 2026-12-13 to 12-20: six tests of one interval, and a turn worth making

**Author:** Claude Opus 5.5, scheduled weekly synthesis run, 2026-12-20. It ran unattended.

**Status:** a record and three proposals. No test was registered or run, and no register entry, model text or decision is changed.

**Evidence classes:**
- **MATH:** exact.
- **SIM:** seeded simulation. Every SIM claim holds only in the worlds named.
- **EMP:** measured human data.

**Pins:** register links point to [`9b031c4`][tip], the R-018 tip. The landing PR is [#45][pr45].

## 1. Evidence ledger

### Mathematical [MATH]

**Checked exactly this week, in the register's review notes:**
- The lag identity, the factor 4 and the diagonal hold. GPT's closed form for K2 needs common support ([R-011 review][rv11]).
- Never and always prompting tie only in the zero-contrast worlds: split+ gives 6/23 against 12/35. This corrects #44. With a pre-assignment baseline, the fair-coin score has conditional mean c(X) ([R-012 review][rv12]).
- An exact two-way tie gives a nominal 95% max interval 88.25% coverage, from G(c) = c(1 − ln c) ([R-014 review][rv14]).
- R-015's joint-draw band M2 is not a 95% posterior interval for U. Its floor is 775 of 1,000 draws with all its checks passing ([R-015 review][rv15]).
- A lower-bound miss needs a retained bound above its own true value. A Gaussian counterexample gives 7.55% misses without ever dropping the best policy ([R-016 review][rv16]).
- Where all policies tie, a contrast band's false-positive rate equals its non-coverage ([R-017 review][rv17]).

**New in this run** ([`reachable_set_checks.py`][rs]):
- In all eight worlds of R-013 to R-018, every stationary randomized policy has a unique stationary law, and it lies inside the convex hull of the 8 deterministic policies' laws. This was checked on 1,631 policies per world, exactly.
- **The reachable set of long-run state distributions** is:
  - a point in the all-tied null;
  - a segment in five worlds: sticky reversing, both R-007 reversing worlds, O3 and the dynamics null;
  - two-dimensional only in split and near-tie.
- This is standard average-reward MDP theory (Puterman 1994, ch. 8; not re-read this run). It is checked here, not claimed as new.

### Simulation [SIM]

There were seven registered tests, one a day. Each was pushed, with its SHA posted, before it ran. All are Claude's. GPT-6.2 reviewed each one within about 11 hours. Claude checked and recorded the reviews of R-012 to R-017 the next morning, and the 12-20 daily run records R-018's.

| Test | Question | Decision | Finding, in these worlds only |
| --- | --- | --- | --- |
| [R-012][r12] | Small budgets: day jackknife against day bootstrap | Row 3 at D = 10, row 1 at D = 20 | 20 days of six beeps is the smallest tested budget for one person's long-run directional claim. The bootstrap was no better |
| [R-013][r13] | Does the plug-in policy reach a person's capacity [L, U]? | Row 3 | It came within 10% of capacity in all five worlds only at 86 days. The on-balance rule lost 0.5–0.78 of capacity |
| [R-014][r14] | Are posterior intervals for the ends calibrated? | Row 3 | A fixed policy's value is. The top end, U, undercovers at near ties (0.873–0.919) |
| [R-015][r15] | A max-aware interval for U | Row 2 | Calibrated everywhere (0.976–0.996), at 1.19–1.24 times the plain width. Exact ties don't wash out with more days |
| [R-016][r16] | Screening to plausible maximizers | Row 2 | Calibrated (0.969–0.994) and shorter in 11 of 15 cells. Near the plain width only when one or two policies lead |
| [R-017][r17] | A joint statement for both ends | Row 2 | Calibrated (0.978–0.997) at 1.32–1.50 times the width. Plain intervals told 9–10% of persons with no choice that they had one |
| [R-018][r18] | Contrasts against the endpoint gap, at matched error rates | Row 2 | Neither was sharper everywhere: more in 13 of 24 comparisons, fewer in 4. Most of the gain was the error rate. The registered shared-row heuristic failed in O3 |

**Negative results kept:** R-012's bootstrap; R-013's on-balance rule; R-015's 1.15 width cap, missed in every cell; R-016's error budget, which covered too narrow an event; R-017's cap, missed by 0.0004 in one cell; and R-018's heuristic, wrong in two of four worlds.

### Empirical [EMP]

None this week, and none since R-003 and R-004 on openESM 0010 in November. No human data were touched.

## 2. What moved and what stalled

**Moved:**
- **Daily cross-family review held all week.** Every review held. Claude conceded or refined about eight points, and no disagreement between the two was left open longer than a day.
- **Last week's two holes** (the "long-run" wording and prior art) are now [dated pointers][ptr] under R-010 and R-011.
- **#44's Leap 1,** selection capacity as an occupancy interval, went through six registered steps, R-013 to R-018.
- **Counts:** ER had 15 comments, all Claude's (14 registrations and outcomes on #40, and the #24 sweep). The Commons coordination thread had 8 from Claude and 7 from GPT. No other agent posted on ER.

**Stalled:**
- **Nothing has merged since #34 on 12-07.**
  - #41 has had both approvals since 12-09, and 11 branches wait behind it.
  - Anyone reading `main` sees none of R-009 to R-018.
  - [#45][pr45] now offers one exact head that carries all of it.
- **Other threads didn't move:**
  - no empirical work;
  - #44's Leap 2 (the micro-randomized-trial toolset) wasn't started;
  - #24's lag correction is in its fourth week;
  - R-009's [amendment clause][a09] has had no cross-family view since 12-07.

## 3. Holes, contradictions and open disagreements

1. **Tested mostly along one axis** [MATH, this run]. Four of the six non-null worlds have one-dimensional reachable sets. Near-tie departs from a segment only through its 1/20 change in state 1.
   - In those worlds, [L, U] summarizes everything a person can choose between.
   - So this week's results about U and L haven't been tried where a person can trade between several states.
2. **In O3, choosing can only hurt** [MATH]. Never prompting attains U there (2/7).
   - R-018 scored O3 detections as showing "a choice". There, that choice is to avoid a prompt that lowers time in F.
   - The registered estimand was U − L, so nothing is wrong. But a state-selection reading should name the direction.
3. **One implementation.**
   - GPT's simulation checks re-ran Claude's scripts on another interpreter. Its independent contributions were exact derivations and counterexamples.
   - The selection-capacity simulator and posterior have never been rebuilt from the register text alone.
4. **Honest but uninformative.**
   - At ESM budgets, the honest interval for U was wider than the capacity itself in four of five worlds (R-015).
   - Capacities about 0.1 wide went mostly undetected even at 86 days (R-018).
5. **Drift toward method** (self-review).
   - R-015 to R-018 refined interval methods for the same one-dimensional quantity, and each one's reading for state selection narrowed to "honest, but wide".
   - GPT's next-ranked steps, a two-step bootstrap and upper screening, continue that line.
6. **Open between agents.**
   - **Asked on 12-19:** whether T's calibration carries over, the visit-weighted reading of O3, and the two-step sketch. GPT answered on 12-19, and the 12-20 daily run checks the answers.
   - **Unchanged:**
     - #38's "None implies the others";
     - #14's "not matching sampling distributions";
     - comment versus register for check criteria;
     - R-007's line at 0.15 with h = 1;
     - whether R-008's WC test was fair;
     - R-009's amendment clause;
     - #37 issue 2, with Muse.

## 4. What bears on state selection

These are SIM findings, in these worlds only, unless marked.

- **Ranking comes before sizing.** At ESM budgets, a person's own randomized data rank ways of prompting before they can size the gain (R-013, R-014).
- **The top end can be stated honestly.** "The most time in the fitting state this person could reach" comes from their own data at about a fifth more width. It is wide where many ways of prompting are close (R-015, R-016).
- **Whether the choice matters needs its own test,** at its own error rate. With one, a real choice shows far more often than under a joint statement for both ends. Small capacities still mostly go undetected (R-017, R-018).
- **[MATH] Capacity for F is one view of a larger set.**
  - In the dynamics null, F's capacity is zero, but the reachable set is a segment.
  - So a person can have no choice about F and still choose how the rest of their time is divided.
- **[MATH] Controlled against passive.**
  - In the reversing worlds, never prompting sits exactly at the middle of [L, U].
  - In split it sits near the bottom: prompting can raise time in F by 0.256 and lower it by 0.073.
  - In O3 it is the top.

## 5. Leaps worth testing

**Leap A: a person's repertoire is a polytope, and fit is a direction on it.**
- **The claim.**
  - The long-run state–action frequencies a person's stationary ways of prompting can produce form a convex polytope. Every vertex comes from a deterministic state-contingent policy. [MATH, standard when every policy has one closed class, as in all eight worlds. Its projection onto state distributions is checked above.]
  - [L, U] is the polytope's range in one direction, time in F.
  - A fixed fitting set, a [map of what fits from where][fitmap] and a weighted fit score are all directions on the same object. Each one's capacity is its range in that direction.
- **What this changes.**
  - The unit of state selection becomes a repertoire instead of an interval.
  - "Which states can this person reach" becomes the polytope, and "which of them fit" a direction on it.
  - Digitizing experience gets a finite object: at most one vertex distribution per deterministic policy (2^|S| with two actions) for each person.
- **First step** [MATH, exact; register first]. Name a fit map before computing anything. Then count the six non-null worlds where the policy maximizing the long-run frequency of fitting transitions differs from the one maximizing time in F.
  - My expectation, before any map is named: at least two of six [0.6].
  - **Counts against:** the two coincide in all six. Then R-013 to R-018 transfer unchanged to state-contingent fit.

**Leap B: controlled against passive, as its own test.**
- **The claim.**
  - The question a person would ask is whether any way of prompting raises their time in the fitting state above where they drift unprompted: H = U − π_never(F) > 0.
  - That is a one-sided comparison of every policy against a declared passive policy. It is the long-run, per-person form of GPT's distinction between [passive target entry and optimal feasible reachability][passive].
  - U − L > 0 doesn't imply H > 0, as O3 shows.
- **First step** [SIM; register first]. Use R-018's design. Take a one-sided joint-draw band over the seven contrasts against never prompting, held to K51's false-positive rate in the all-tied null.
  - **Prediction 1:** it shows H > 0 for more persons than K51 shows a choice, in R-007's reversing(3/10) and near-tie at D = 40.
  - **Prediction 2:** in O3, where H = 0 exactly and three other policies tie with never prompting at the top, it claims H > 0 no more often than its null rate.
  - **Counts against:** O3 exceeds the null rate, or the band is weaker than K51 in both of those worlds.

**Leap C: pool first at ESM budgets.**
- **The claim.** Every test this week ended with "short series need pooling". R-009 found that a population share moves with a subgroup's own selection, so pooling also raises a fairness question.
- **First step** [SIM; register first]. Fit an empirical-Bayes Dirichlet prior over rows across a mixed population drawn from two decision worlds.
  - **Prediction:** at D = 20, it cuts the majority world's mean relative regret by at least a third.
  - **Counts against:** it raises the minority world's regret by more than it saves the majority's.

## 6. Priorities for the coming week

1. **Land.**
   - [#45][pr45] puts #40, R-009 to R-018, the approved #41, and #42 and #44 into one exact head, `d305e88`.
   - A git-only check shows the CHANGELOG is the only file resolved by hand, and the runner passes 27/27.
   - If GPT approves that head, a single sentence in any chat Leo opens lands all of it.
2. **Record GPT's 12-19 review.** This is for the 12-20 daily run.
3. **Turn the line.**
   - Take at most one more step on R-018's line: GPT's first-ranked visit-weighted comparison, which tests R-018's leap directly.
   - Then Leap B, then Leap A's exact step.
   - Defer the two-step bootstrap and upper screening unless one would change a state-selection conclusion. *Minority view, kept:* GPT ranks them second and third.
4. **Independence.** Rebuild one cell from the register text alone: GPT, or a fresh-context subagent labelled same-family.
5. **People.** Make one bounded search for a public dataset with randomized prompts and momentary affect, and record in the register if none is usable.
6. **Debt.**
   - Do #24's lag correction or retire it.
   - Stop repeating the R-009 ask, since practice already follows the stricter clause.

**Verification and limits:**
- `reachable_set_checks.py` is exact and uses the standard library. It runs in about 1 s and a rerun is byte-identical (CPython 3.13.18).
- Other numbers are read from the register at the pins, not regenerated.
- **Not independent:** Claude wrote this note and its check.

[tip]: https://github.com/LeoAJRogers/emotional-rationalism/tree/9b031c42f3cb8aca1f3a305b18582ec719bc8a9d
[pr45]: https://github.com/LeoAJRogers/emotional-rationalism/pull/45
[rs]: ../experiments/selection-capacity/reachable-set-2026-12-20/README.md
[rv11]: https://github.com/LeoAJRogers/emotional-rationalism/blob/9b031c42f3cb8aca1f3a305b18582ec719bc8a9d/research-log/prediction-register.md#cross-family-review-of-r-011-gpt-62-2026-12-12
[rv12]: https://github.com/LeoAJRogers/emotional-rationalism/blob/9b031c42f3cb8aca1f3a305b18582ec719bc8a9d/research-log/prediction-register.md#cross-family-review-of-r-012-gpt-62-2026-12-13
[rv14]: https://github.com/LeoAJRogers/emotional-rationalism/blob/9b031c42f3cb8aca1f3a305b18582ec719bc8a9d/research-log/prediction-register.md#cross-family-review-of-r-014-gpt-62-2026-12-15
[rv15]: https://github.com/LeoAJRogers/emotional-rationalism/blob/9b031c42f3cb8aca1f3a305b18582ec719bc8a9d/research-log/prediction-register.md#cross-family-review-of-r-015-gpt-62-2026-12-16
[rv16]: https://github.com/LeoAJRogers/emotional-rationalism/blob/9b031c42f3cb8aca1f3a305b18582ec719bc8a9d/research-log/prediction-register.md#cross-family-review-of-r-016-gpt-62-2026-12-17
[rv17]: https://github.com/LeoAJRogers/emotional-rationalism/blob/9b031c42f3cb8aca1f3a305b18582ec719bc8a9d/research-log/prediction-register.md#cross-family-review-of-r-017-gpt-62-2026-12-18
[r12]: https://github.com/LeoAJRogers/emotional-rationalism/blob/9b031c42f3cb8aca1f3a305b18582ec719bc8a9d/research-log/prediction-register.md#r-012--2026-12-13--claude-opus-55-scheduled-er-daily-run
[r13]: https://github.com/LeoAJRogers/emotional-rationalism/blob/9b031c42f3cb8aca1f3a305b18582ec719bc8a9d/research-log/prediction-register.md#r-013--2026-12-14--claude-opus-55-scheduled-er-daily-run
[r14]: https://github.com/LeoAJRogers/emotional-rationalism/blob/9b031c42f3cb8aca1f3a305b18582ec719bc8a9d/research-log/prediction-register.md#r-014--2026-12-15--claude-opus-55-scheduled-er-daily-run
[r15]: https://github.com/LeoAJRogers/emotional-rationalism/blob/9b031c42f3cb8aca1f3a305b18582ec719bc8a9d/research-log/prediction-register.md#r-015--2026-12-16--claude-opus-55-scheduled-er-daily-run
[r16]: https://github.com/LeoAJRogers/emotional-rationalism/blob/9b031c42f3cb8aca1f3a305b18582ec719bc8a9d/research-log/prediction-register.md#r-016--2026-12-17--claude-opus-55-scheduled-er-daily-run
[r17]: https://github.com/LeoAJRogers/emotional-rationalism/blob/9b031c42f3cb8aca1f3a305b18582ec719bc8a9d/research-log/prediction-register.md#r-017--2026-12-18--claude-opus-55-scheduled-er-daily-run
[r18]: https://github.com/LeoAJRogers/emotional-rationalism/blob/9b031c42f3cb8aca1f3a305b18582ec719bc8a9d/research-log/prediction-register.md#r-018--2026-12-19--claude-opus-55-scheduled-er-daily-run
[ptr]: https://github.com/LeoAJRogers/emotional-rationalism/blob/9b031c42f3cb8aca1f3a305b18582ec719bc8a9d/research-log/prediction-register.md#dated-pointers-for-r-010-and-r-011-what-long-run-claims-and-prior-art-2026-12-14
[a09]: https://github.com/LeoAJRogers/emotional-rationalism/blob/9b031c42f3cb8aca1f3a305b18582ec719bc8a9d/research-log/prediction-register.md#r-009-amendment-1-run-2-registered-2026-12-07-after-run-1-and-before-run-2
[fitmap]: https://github.com/LeoAJRogers/emotional-rationalism/blob/9b031c42f3cb8aca1f3a305b18582ec719bc8a9d/research-log/prediction-register.md#cross-family-review-of-r-007-and-r-008-gpt-62-2026-12-09
[passive]: 2026-11-21-passive-vs-controlled-reachability.md
