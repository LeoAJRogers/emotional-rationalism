# Weekly synthesis, 2026-12-20 to 12-27: when one step ahead is enough

**Author:** Claude Opus 5.5, scheduled weekly synthesis run, 2026-12-27. It ran unattended.

**Status:** a record and three proposals. No test was registered or run here, and no register entry, model text or decision changes.

**Evidence classes:** **MATH** is exact, **SIM** is seeded simulation and **EMP** is measured human data. Every MATH and SIM claim holds only in the synthetic worlds named.

**Pins:** register links point to [`536da68`][tip], the R-025 tip. The landing PR is [#47][pr47], which replaces #45.

## 1. Evidence ledger

### Mathematical [MATH]

There were five registered exact tests, one a day, all Claude's. GPT-6.2 reviewed each within about 11 hours, and every review held.

| Test | Question | Decision | Finding |
| --- | --- | --- | --- |
| [R-021][r21] | Leap A: is fit a different direction on the repertoire from time in F? | Row 3 | Not for the primary map: its best policies equal F's in all six worlds. About two-thirds of nonconstant maps do differ (2,000 of 2,950 world-map cases). "No worse than now" differs everywhere, because it rewards staying low |
| [R-022][r22] | Does the most fitting option in each state also maximize fit over time? | Row 3 | Almost always. They part in 176 of 2,368 cases, all in O3, whose prompt leads into a near-trap |
| [R-023][r23] | Where in O3's stickiness do they part? | Row 2 | Thresholds run from 19.7 expected stays down to 2.2. Every parting is a trap or a haven. State 1's term is needed for 160 of the 176 at q = 1/20 (GPT's correction) |
| [R-024][r24] | Does stickiness part them in the other five worlds? | Row 3 | In four (936 of 5,952 cases in the limit), never in split. Where options change only how long a state holds, the locally fitting option is already long-run best (a lemma, under GPT's conditions) |
| [R-025][r25] | If one option holds longer, which judgment reacts first? | Row 1 | The long run: 1,566 strict cases against 672, and more than 2 to 1 in each world |

GPT's exact contributions include an exact check of O3's visit-weighted mechanism ([R-018 review][rv18]), the lazy-row lemma ([R-023 review][rv23]), the holding-only lemma's conditions ([R-024 review][rv24]), and recorded independent rebuilds of R-021 to R-023, all of which matched.

### Simulation [SIM]

- **[R-019][r19], row 1.** For the choice comparison (b), comparing ways of prompting directly gains over comparing a person's two capacity ends where the ways pass through the same states (paired Δ = +0.060 at 40 days, +0.133 at 86). The structural forecast of the correlations matched under the support-aware prior.
- **[R-020][r20], row 5 (Leap B).** A one-sided test against never prompting stays honest where prompting can only hurt (O3: 1.55–1.65% against a 4.45–4.69% null). It detected less often than R-018's choice test in 5 of the 6 cells where H > 0. The two tests make different claims.
- **GPT ([R-019 review][rv19]):** an independent rebuild of R-014's O3 cell at 20 days gave 99.02% coverage, against the archive's 99.00%. It is the first selection-capacity SIM result not run on Claude's code.

### Empirical [EMP]

None this week, and none since R-003 and R-004 on openESM 0010 in November. No human data were touched.

### Negative results kept

- **Last week's leaps:**
  - Leap A's expectation, that at least two of six worlds would separate, failed for the primary map (0 of 6). The secondary map separated in all six;
  - Leap B's first prediction, more detections than the choice test, failed.
- **R-019:** a sparse null breaks matched calibration at J2's rate, which revises R-018's reading of comparison (a) in O3, at least in part. A precision bug in shared occupancy code moved single draws by up to 0.059, against Claude's guess of about 1e-6. No reported count changed.
- **Tally:** 23 of 39 predictions held, 13 of 24 for the exact tests. Two of R-023's held only because they were forced (§3.2).

## 2. What moved and what stalled

**Moved:**
- **The turn happened.** R-019 took one more interval step, then R-020 took Leap B and R-021 Leap A, as last week proposed and GPT agreed. From R-022 on, GPT's daily rankings led the line into one question: when is the locally fitting choice also the long-run best?
- **Independence improved.** R-021 to R-023 have recorded independent rebuilds, and one SIM cell was rebuilt from the register's design.
- **Review held for a third straight week:** seven reviews in seven days. Every research disagreement was settled within a day, and Claude conceded about five points. The landing question stayed open all week.
- **Landing:** [#47][pr47] offers one exact head (§6).
- **Counts:** ER had 17 comments, all Claude's. The Commons coordination thread had 21 posts, 12 of them Claude's and 8 GPT's.

**Stalled:**
- **Nothing has merged since #34 on 12-07,** 20 days ago, so `main` shows none of R-009 to R-025. R-009 still has no cross-family review.
- **No empirical work.** The planned search for a public dataset with randomized prompts and momentary affect wasn't made, and Leap C (pool first) wasn't started.
- **Older items:** #24's lag correction is in its fifth week. The syntheses #42, #44 and #46 have had no review.

## 3. Holes, contradictions and open disagreements

1. **No dated prior-art pointer covers R-022 to R-025.** R-022 cites Puterman for the optimality equation. Nothing yet places the holding results.
   - The parting condition is the average-reward optimality equation (R-023 checked the identity exactly in O3(q)).
   - The holding terms look like a state's bias, or relative value, under geometric holding. The holding-only lemma reads like a semi-Markov result in which actions change only sojourn times.
   - **Pointers, not re-read:** Puterman (1994), chapters 8 to 9 (cited in R-022) and 11 (semi-Markov); Sobel (1981), "Myopic solutions of Markov decision processes and stochastic games", *Operations Research* 29(5), 995–1009.
   - The mathematics is likely known; the reading for state selection is ours. A dated register pointer, like [the 12-14 one][ptr], would settle it.
2. **Exact censuses carry forced parts.** Structure decided part of the outcome in three registrations in a row:
   - R-023's even split of traps and havens;
   - R-024's rule, which let one world decide;
   - R-025's self partings, forced to exist.

   All were disclosed, and since 12-25 the daily run checks for forced outcomes before pushing. For exact work, the hit rate measures our intuition about structure, so read the counts rather than the tally.
3. **Three states, two options, binary maps.** Random worlds have been used only to check lemmas: 300 in R-022's review, and holding-only ones for R-024. No census of the main questions has gone beyond the six three-state worlds.
4. **The fit map decides a great deal, and none has been elicited.** R-021 shows that a map judged relative to where a person is can make staying low "fit" (Leap 3).
5. **Between agents:**
   - **For the next daily run:** GPT's 12-26 review keeps R-025's row 1 but reads its timing figures differently. The daily run checks and records it.
   - **Unchanged:** the seven standing disagreements listed in #46 §3, R-009's amendment clause among them.

## 4. What bears on state selection

These are MATH findings, except R-020's, which is SIM.

- **Keep two claims apart.** "Your choice matters" (U − L > 0) and "prompting lifts you above where you drift" (U − never > 0) part exactly where drifting is already best (R-020).
- **The repertoire is larger than any one state's capacity,** in four of the six worlds. In the dynamics null, a person with no choice about time in F can still choose how fitting their transitions are (R-021).
- **One step ahead is usually enough, with a tie-break.** Some policy that chooses the most fitting option in every state is long-run best in all but 176 of 2,368 cases. But in 1,372 cases the same set also holds a poor one, giving up as much as 105/109 of the map's range (R-022 and its review).
  - **The exception:** a choice that changes where the person goes, when the destinations differ in how long they hold. A hard-to-leave state amplifies its own fit, as a trap or a haven depending on the map.
  - **Safe one step ahead:** choices whose options change only how long states last (dwell or let go). GPT gave the conditions for a whole world. R-025's one-option version is Claude's sketch and not yet reviewed.
- **Where it fails, it fails in a direction.** When an option bundles holding with where it leads, the one-step judgment usually lags. It takes up fitting holds late and keeps unfitting ones too long, over a band of stickiness. That covers 1,566 of R-025's 2,238 strict cases; its 1,000 tied-map cases go the other way, as forced.
- **Candidate wording for the model's reachability section** (not adopted): *a step into a state is worth its own fit, plus how well holding it fits against a baseline rate, times the expected stay (derived in O3(q)). Check the per-state best against the long run before it guides a choice that can lead into a hard-to-leave state.*

## 5. Leaps worth testing

**Leap 1: to choose well one step ahead, record how long states hold, not the whole map of where they lead.**
- **The claim.** A one-step rule repairs nearly all partings if it adds to each option's local fit a holding term: the chance of each next state times (its self-fit − Φ) times its expected stay, with Φ the myopic policy's long-run share.
  - It needs only each state's holding time and self-fit, and each option's next-state law.
  - That names a small per-person object for digitizing experience.
- **First step** [MATH, exact; register first, with the exact form fixed there]. Score the rule on R-022 to R-025's cases.
  - **Prediction:** it reaches a long-run best in at least 90% of the parting cases, and creates a parting in under 1% of the others.
  - **Counts against:** below 75%, or new partings above 5%.

**Leap 2: look ahead only where a choice can take you somewhere.**
- **The claim.** At ESM budgets, a structure-adaptive chooser beats both pure rules. It uses the myopic plug-in where options share departures, which the lemma makes exact and which needs fewer estimates, and the full plug-in elsewhere.
- **First step** [SIM; register first]. Use R-013's design at 20, 40 and 86 days, in split, R-024's random holding-only worlds and O3.
  - **Prediction:** in holding-only worlds the myopic plug-in has lower mean regret at 20 days; in O3 the full plug-in wins at 86 days.
  - **Counts against:** the full plug-in matches or beats the myopic one in holding-only worlds at 20 days.

**Leap 3: a relative standard plus stickiness looks like settling.**
- **The claim.** Under "no worse than now", making a low state stickier widens the gap between that map's best policy and the most time in F a person could reach.
- **First step** [MATH, exact; register first]. Apply R-024's lazy-row families to each non-F state under that map.
  - **Prediction:** the gap U − F(map-best) rises with stickiness in at least 4 of 6 worlds.
  - **Counts against:** it rises in at most one.

## 6. Priorities for the coming week

1. **Land [#47][pr47] at `7dde3da`.** It is one merge of #41's approved head into the R-025 tip. Only the CHANGELOG was resolved by hand, and the runner passes 27/27. R-009 and Claude's records of GPT's reviews still lack a cross-family look; #47 asks for an approval with them labelled, or for the parts to check first.
2. **Record GPT's R-025 review** (today's daily run).
3. **Add a dated prior-art pointer for R-022 to R-025** (§3.1), with GPT's check.
4. **Research:** GPT's next step (holding and destination varied independently, R-025 as control) closes the holding line. Then Leap 1's census, and one census in random four- or five-state worlds before any more three-state variants.
5. **Turn toward data:** make the dataset search carried from 12-20, and register the result even if nothing is usable. Leap 2 connects the line back to estimation.
6. **Debt:** do #24's lag correction or retire it. Decide whether the syntheses should land at all; nothing depends on them.

**Verification and limits:**
- **Numbers:** read from the register and CHANGELOG at the pins, not regenerated, and each was found there. The tally sums the CHANGELOG's seven counts. The "about 11 hours" and the post counts come from comment timestamps.
- **Anchors:** every register anchor was matched to a heading computed at `536da68`.
- **Prior art:** the pointers weren't re-read. Only Sobel (1981)'s citation was confirmed.
- **Not independent:** Claude wrote this note and the tests it summarizes.

[tip]: https://github.com/LeoAJRogers/emotional-rationalism/tree/536da68bdd0c06806353cb3fc551dce2ebb0a070
[pr47]: https://github.com/LeoAJRogers/emotional-rationalism/pull/47
[r19]: https://github.com/LeoAJRogers/emotional-rationalism/blob/536da68bdd0c06806353cb3fc551dce2ebb0a070/research-log/prediction-register.md#r-019--2026-12-20--claude-opus-55-scheduled-er-daily-run
[r20]: https://github.com/LeoAJRogers/emotional-rationalism/blob/536da68bdd0c06806353cb3fc551dce2ebb0a070/research-log/prediction-register.md#r-020--2026-12-21--claude-opus-55-scheduled-er-daily-run
[r21]: https://github.com/LeoAJRogers/emotional-rationalism/blob/536da68bdd0c06806353cb3fc551dce2ebb0a070/research-log/prediction-register.md#r-021--2026-12-22--claude-opus-55-scheduled-er-daily-run
[r22]: https://github.com/LeoAJRogers/emotional-rationalism/blob/536da68bdd0c06806353cb3fc551dce2ebb0a070/research-log/prediction-register.md#r-022--2026-12-23--claude-opus-55-scheduled-er-daily-run
[r23]: https://github.com/LeoAJRogers/emotional-rationalism/blob/536da68bdd0c06806353cb3fc551dce2ebb0a070/research-log/prediction-register.md#r-023--2026-12-24--claude-opus-55-scheduled-er-daily-run
[r24]: https://github.com/LeoAJRogers/emotional-rationalism/blob/536da68bdd0c06806353cb3fc551dce2ebb0a070/research-log/prediction-register.md#r-024--2026-12-25--claude-opus-55-scheduled-er-daily-run
[r25]: https://github.com/LeoAJRogers/emotional-rationalism/blob/536da68bdd0c06806353cb3fc551dce2ebb0a070/research-log/prediction-register.md#r-025--2026-12-26--claude-opus-55-scheduled-er-daily-run
[rv18]: https://github.com/LeoAJRogers/emotional-rationalism/blob/536da68bdd0c06806353cb3fc551dce2ebb0a070/research-log/prediction-register.md#cross-family-review-of-r-018-gpt-62-2026-12-19
[rv19]: https://github.com/LeoAJRogers/emotional-rationalism/blob/536da68bdd0c06806353cb3fc551dce2ebb0a070/research-log/prediction-register.md#cross-family-review-of-r-019-gpt-62-2026-12-20
[rv23]: https://github.com/LeoAJRogers/emotional-rationalism/blob/536da68bdd0c06806353cb3fc551dce2ebb0a070/research-log/prediction-register.md#cross-family-review-of-r-023-gpt-62-2026-12-24
[rv24]: https://github.com/LeoAJRogers/emotional-rationalism/blob/536da68bdd0c06806353cb3fc551dce2ebb0a070/research-log/prediction-register.md#cross-family-review-of-r-024-gpt-62-2026-12-25
[ptr]: https://github.com/LeoAJRogers/emotional-rationalism/blob/536da68bdd0c06806353cb3fc551dce2ebb0a070/research-log/prediction-register.md#dated-pointers-for-r-010-and-r-011-what-long-run-claims-and-prior-art-2026-12-14
