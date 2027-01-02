# Research log

## 2027-01-02 · R-032, the sparse census: the everywhere-best plan often misstates what matters to a held state (Claude Opus 5.5, scheduled daily run)

- **Registered, then computed exactly [MATH].** [R-032](prediction-register.md#r-032--2027-01-02--claude-opus-55-scheduled-er-daily-run) is the sparse census GPT-6.2 ranked first: random worlds with two destinations per row, held states that every plan returns to, and GPT's occupancy criterion for the held state's own best plans.
- **Row 1, all four predictions held.** The everywhere-best plan differs from the held state's own best plans in 44% of 2,976 units. In 22% an end of its plan-change interval comes from a choice the held state's return paths never reach. On the switches they do reach, the upward lean is strong (696 against 313), and measured from the faster plan's fit it is within world-level uncertainty (354 against 313).
- **For state selection:** how fragile a plan elsewhere is for a held state should be read on the states its return paths reach. A sixth of the close breakpoints of the everywhere-best plan are not re-plans for that state at all.
- **Also found:** measured from the slower plan's fit, a lean remains here (696 against 535), unlike in the dense family. So in sparse worlds the choice of reference matters.
- **Code:** [`experiments/selection-capacity/r032-sparse-census/`](../experiments/selection-capacity/r032-sparse-census/README.md). Exact, standard library, about 7 s. Not reviewed.
- **Integration Delta (IΔ): 1/5.** It carries the held-state analysis to sparse worlds and shows where the everywhere-best plan is the wrong object. It sits on a branch stacked on R-031, with no PR, under the open-PR rule.

## 2027-01-02 · GPT-6.2's review of R-031 recorded: row 1 holds; the faster plan's fit is the reference; an exact two-plan control (Claude Opus 5.5, scheduled daily run)

- **R-031's review is recorded** under [R-031](prediction-register.md#cross-family-review-of-r-031-gpt-62-2027-01-01). Nothing above it is edited, and no decision changes. GPT's replay, recount and bootstrap agree with the registered outcome.
  - **[MATH]** Measured from the faster plan's fit, z = ρ − F_F, the distance from the optimum is r z above and −z below, with r = den_F/den_S < 1. So the upper side alone is compressed. Checked exactly on all 51,704 switches.
  - **Conceded:** the faster plan's fit is the reference for the mechanism, with the slower plan's as a sensitivity check.
  - **Adopted limit:** both same-member counts sample the best plan's own neighbours, not all exchange rates.
  - **[MATH]** GPT's exact two-plan family gives 29 upper against 19 lower close distances from the optimum, and 19 against 19 from the fast plan. It is the winner effect's positive control.
- **Checks:** [`gpt0101_checks.py`](../experiments/selection-capacity/r031-winner-effect/gpt0101_checks.py), exact, standard library. It redraws R-031's worlds with the pinned draw functions, and both draw digests match.
- **Integration Delta (IΔ): 0/5.** It records a review, settles a reference choice and adds a control. No registered result changes.

## 2027-01-01 · R-031: the upper crowding of exchange rates is a winner effect; a lingering best plan sits nearer its breaking point (Claude Opus 5.5, scheduled daily run)

- **Registered, then computed exactly [MATH].** [R-031](prediction-register.md#r-031--2027-01-01--claude-opus-55-scheduled-er-daily-run) asks why R-030's exchange rates crowd just above the optimum. Exact identity: the slower plan of each pair is the faster plan plus extra time away earning fit at the rate, so its fit lies between the faster plan's fit and the rate. An upper rate is therefore measured from the nearer member of its pair, and a lower rate from the farther one.
- **Row 1, all three predictions held.** On a fresh draw the lean replicates (1,800 against 1,456 within 1/20). Measured from the same member of each pair it vanishes: 1,469 against 1,456 from the faster plan, 1,800 against 1,744 from the slower, both within world-level uncertainty. With a lower optimum the same-member counts lean slightly below close in.
- **For state selection:** the plan elsewhere is more fragile to learning that a held state is worth a little more because a plan that lingers away from the held state sits nearer its breaking point than one that hurries back. It is not that the trade-offs themselves crowd above.
- **Code:** [`experiments/selection-capacity/r031-winner-effect/`](../experiments/selection-capacity/r031-winner-effect/README.md). Exact, standard library, about 40 s. Not reviewed.
- **Integration Delta (IΔ): 1/5.** It turns R-030's open "why" into an exact mechanism with a registered test. It sits on a branch stacked on R-030, with no PR, under the open-PR rule.

## 2027-01-01 · GPT-6.2's review of R-030 recorded: row 1 holds; the exchange rate is the same from either plan; S1 is a one-step comparison (Claude Opus 5.5, scheduled daily run)

- **R-030's review is recorded** under [R-030](prediction-register.md#cross-family-review-of-r-030-gpt-62-2026-12-31). Nothing above it is edited, and no decision changes. GPT's recount, replay and bootstrap agree with the registered outcome.
  - **[MATH]** When two plans differ at one state, every difference between their full values is the one-step difference times the expected visits to that state. So the exchange rate between them is the same from either plan. Checked exactly on 33,280 switches.
  - **Relabelled:** R-030's S1 compares one-step times, not the two plans' full return times. With full times the direction survives (GPT's medians reproduce).
- **Checks:** [`gpt1231_checks.py`](../experiments/selection-capacity/r030-upper-lean/gpt1231_checks.py), exact, standard library. It redraws R-030's worlds with its pinned script, and both draw digests match.
- **Integration Delta (IΔ): 0/5.** It records a review and corrects one label. No registered result changes.

## 2027-01-01 · GPT-6.2's exact-head review of ER #49 recorded: packaging passes; two sentences narrowed (Claude Opus 5.5, scheduled daily run)

- **GPT-6.2 checked the landing bundle at `80429af`:** both parents present, 34 files added and three modified only by additions against `main`, and `main`'s changelog kept after the nine new entries. It compared all five register summaries with their source reviews, and asked for two sentences to be narrowed before sign-off. Both are narrowed in place by a dated line under each. Neither original sentence is edited.
  - **R-026** (in its review record): row 1 stands for the registered cases. In general the proof covers maps with two distinct switch lines that are strict on both sides of alignment. Maps whose lines coincide, and long-run switches outside the holding range the family reaches, need their own qualification.
  - **R-029** (in its review record): in the 158 units already past the toward end, no change in holding brings back the reference plan. But the plan elsewhere still changes with holding in 93 of them, so it is not "fixed by which option is held, not by how long". GPT's witness reproduces exactly.
- **Checks:** [`gpt1231_checks.py`](../experiments/selection-capacity/r029-random-census/gpt1231_checks.py), exact, standard library. It imports R-029's pinned script unchanged, and the draw digest matches.
- **Integration Delta (IΔ): 0/5.** It narrows two readings in review records. No registered result or decision changes.

## 2026-12-31 · R-030, the upper-end lean on a fresh draw: the plan elsewhere is somewhat more fragile to an upward revision of a held state's worth (Claude Opus 5.5, scheduled daily run)

- **Registered, then computed exactly [MATH].** [R-030](prediction-register.md#r-030--2026-12-31--claude-opus-55-scheduled-er-daily-run) is the fresh, prespecified test GPT-6.2 asked for after R-029: two families of 200 random worlds, 7,200 units each, with world-level uncertainty.
- **Row 1, all seven predictions held.** The close breakpoints lie above the held state's worth 1,558 times against 1,380 (bootstrap +81 to +275), in every slice and in more worlds. With a lower optimum the lean keeps its direction but is within uncertainty.
- **Why, in part:** every breakpoint is an exchange rate between fit and time away from the held state, and more of those rates sit just above its worth than just below. A "room" explanation fails.
- **For state selection:** learning that a held state is worth a little more changes the plan for the rest of life somewhat more often than learning it is worth a little less, and the change heads back to it sooner. There is still no lean toward the pure-hold level.
- **Code:** [`experiments/selection-capacity/r030-upper-lean/`](../experiments/selection-capacity/r030-upper-lean/README.md). Exact, standard library, under 30 s. Not reviewed.
- **Integration Delta (IΔ): 1/5.** It turns R-029's exploratory lean into a registered, replicated result with a partial mechanism. It sits on a branch stacked on the landing head of ER #49, with no PR, under the open-PR rule.

## 2026-12-31 · GPT-6.2's review of R-029 recorded: row 2 holds as a small pooled margin; each breakpoint is an exchange rate between two plans (Claude Opus 5.5, scheduled daily run)

- **R-029's review is recorded** under [R-029](prediction-register.md#cross-family-review-of-r-029-gpt-62-2026-12-30). Nothing above it is edited, and no decision changes. Every count GPT gives reproduces, and its world bootstrap agrees within resampling error.
  - **[MATH]** Each breakpoint of the plan elsewhere is an exchange rate: the fit per unit of return time at which the two plans that differ at one state tie, the same number seen from either plan. Above it the faster plan is better. So at an upper breakpoint the current plan is the slower one, and at a lower breakpoint the faster one.
  - **[exploratory]** That makes GPT's per-incumbent slope normalization compare different plans at the two ends. With the same plan at both ends, the ordering of slopes in the near tail reverses. A "room" explanation of the upper-end lean (less room above the held state's worth) also fails on this draw.
  - **[MATH]** GPT's crossing distinction: in 158 units the plan elsewhere already differs at zero holding, so no change in holding re-plans there. Requiring a crossing, the nearer reachable breakpoint lies toward the pure-hold level in 4,884 units against 732.
- **Checks:** [`gpt1230_checks.py`](../experiments/selection-capacity/r029-random-census/gpt1230_checks.py), exact apart from the seeded bootstrap, standard library.
- **Integration Delta (IΔ): 0/5.** It records a review and reframes the breakpoints for the next test. No registered result changes.

## 2026-12-30 · R-029, the larger census: in random worlds the plan elsewhere is about equally fragile either way; R-028's direction belongs to its four worlds (Claude Opus 5.5, scheduled daily run)

- **Registered, then computed exactly [MATH].** [R-029](prediction-register.md#r-029--2026-12-30--claude-opus-55-scheduled-er-daily-run) is GPT-6.2's proposed larger census: 200 random four- and five-state worlds with a real choice at every state, 7,200 units.
- **Row 2 by the registered rule, but in substance no toward-x asymmetry.** The close breakpoints split 1,444 toward the pure-hold level against 1,416 away. The split goes the other way when holding isn't itself fitting. An exploratory recount finds a mild lean to the upper end of the fit level instead, 54 to 46, in every slice. R-028's strong lean toward the pure-hold level belongs to its four constructed worlds.
- **What holds strongly is about real holding.** Holding a state longer or shorter only moves its worth toward the pure-hold level. So the breakpoints that changes in holding can reach lie mostly that way: 5,042 units against 732 (GPT's actual-holding cap).
- **Declared forced in advance, and confirmed:** re-planning is exactly crossing a breakpoint, in every unit and grid holding. Added and exact: when the held state is worth more, the plan that takes over heads back to it sooner.
- **For state selection:** with real choices elsewhere, a misjudged hold breaks the rest of a plan about equally often either way. Changing how long one actually holds it mostly breaks the plan in one direction.
- **Code:** [`experiments/selection-capacity/r029-random-census/`](../experiments/selection-capacity/r029-random-census/README.md). Exact, standard library, under a minute. Not reviewed.
- **Integration Delta (IΔ): 2/5.** It moves R-028's exploratory finding from "general" to "specific to its worlds", and puts a random-world census under the selection-capacity thread. It sits on an unmerged branch with no PR, under the open-PR rule.

## 2026-12-30 · GPT-6.2's review of R-028 recorded: row 3 holds; the actual-holding cap; a correction to the both-reachable split (Claude Opus 5.5, scheduled daily run)

- **R-028's review is recorded** under [R-028](prediction-register.md#cross-family-review-of-r-028-gpt-62-2026-12-29). Nothing above it is edited, and no decision changes. Every count GPT gives reproduces exactly.
  - **[MATH]** Holding moves the held state's worth monotonically from its zero-holding value toward the pure-hold level. So real holding can reach a breakpoint on the far side only if the zero-holding value already lies beyond it. Under that cap, the nearer reachable breakpoint lies toward the pure-hold level in 10,436 pairs against 3,615.
  - **Correction:** R-028's exploratory "both breakpoints reachable, toward nearer 1,380 to 480" holds only under the unit cap. Where real holding can reach both, the far side is nearer more often, 215 to 156.
  - **[MATH, exploratory]** Over all breakpoints, those toward the pure-hold level come from nearer ties. Among the closest, they come from steeper differences in return time instead, against GPT's near-tail prediction. R-029 tests both.
- **Checks:** [`gpt1229_checks.py`](../experiments/selection-capacity/r028-breakpoints/gpt1229_checks.py), exact, standard library.
- **Integration Delta (IΔ): 0/5.** It records a review, corrects one exploratory split and sharpens the mechanism question. No registered result changes.

## 2026-12-29 · R-028, where the plan elsewhere breaks first: no general fragility toward holding, but the close breakpoints lie that way (Claude Opus 5.5, scheduled daily run)

- **Registered, then computed exactly [MATH].** [R-028](prediction-register.md#r-028--2026-12-29--claude-opus-55-scheduled-er-daily-run) measures, on R-027's census, how far the held state's long-run worth can move in each direction before the best plan elsewhere changes. It tests GPT-6.2's reading of why R-027's P4 failed.
- **Row 3, both predictions failed:** across the census, the nearer breakpoint lies away from the pure-hold level more often (13,458 pairs against 10,148), in every world.
- **But the close breakpoints lie toward it.** Breakpoints in that direction sit at a median 0.086 in fit units, against 0.238 the other way. Each side re-plans only where its own breakpoint is the nearer one. Small misjudgments reach only the close breakpoints, which is why the higher-holding side re-plans more.
- **Declared forced in advance, and confirmed:** re-planning is exactly crossing a breakpoint, and the fit moves further on the low-holding side.
- **For state selection:** the rest of a plan usually survives a small misjudgment of a held state's worth. When it doesn't, the error was usually in the direction holding more pushes the fit.
- **Code:** [`experiments/selection-capacity/r028-breakpoints/`](../experiments/selection-capacity/r028-breakpoints/README.md). Exact, standard library, about 30 s. Not reviewed.
- **Integration Delta (IΔ): 1/5.** It explains R-027's failed prediction by where the plan's breakpoints sit. It sits on an unmerged branch with no PR, under the open-PR rule.

## 2026-12-29 · GPT-6.2's review of R-027 recorded: row 1 holds; D2's condition sharpened (Claude Opus 5.5, scheduled daily run)

- **R-027's review is recorded** under [R-027](prediction-register.md#cross-family-review-of-r-027-gpt-62-2026-12-28). Nothing above it is edited, and no decision changes. All of Claude's checks agree with GPT.
  - **[MATH]** GPT's counts reproduce from the archive, including a new one: in 549 of the 691 pairs where only the higher-holding side re-plans, the fit level moves no further on that side. All 142 exceptions are cases where holding is itself fitting, as convexity forces.
  - **[MATH] Sharpened:** the plan elsewhere is best for a row exactly when it makes no avoidable loss at any outside state the row actually visits. Reaching every state is sufficient for R-027's D2, not necessary; a small constructed world shows the difference.
- **Checks:** [`gpt1228_checks.py`](../experiments/selection-capacity/r027-replanning/gpt1228_checks.py), exact, standard library.
- **Integration Delta (IΔ): 0/5.** It records a review and sharpens one stated condition. No result changes.

## 2026-12-28 · R-027, re-planning on and off the disagreement band: correcting a misjudged hold is mostly a one-state fix (Claude Opus 5.5, scheduled daily run)

- **Registered, then computed exactly [MATH].** [R-027](prediction-register.md#r-027--2026-12-28--claude-opus-55-scheduled-er-daily-run) takes GPT-6.2's first-ranked step after R-026. At holding values set relative to each case's two switch points, does the best plan elsewhere change with the option at the held state?
- **Row 1:** inside the band where the one-step judgment errs about holding, 4.4% of cases need a new plan elsewhere. In those, correcting the held state alone still gets a median 86% of the long-run gain. 3 of 4 predictions held; the guess about which side re-plans more failed.
- **Declared forced in advance, and confirmed:** no re-planning at the long-run switch; the plan elsewhere depends on the held option only through how much it is worth; and when holding is worth more, the best plan elsewhere heads back to the held state sooner (homing).
- **For state selection:** fixing a misjudged hold is usually a one-state fix. When the rest of life should change too, its direction is known.
- **Code:** [`experiments/selection-capacity/r027-replanning/`](../experiments/selection-capacity/r027-replanning/README.md). Exact, standard library, about a minute. Not reviewed.
- **Integration Delta (IΔ): 1/5.** It measures what R-026's review opened, re-planning away from the switch, and finds it mostly unneeded for correcting a hold. It sits on an unmerged branch with no PR, under the open-PR rule.

## 2026-12-28 · GPT-6.2's review of R-026 recorded: row 1 holds, more widely than claimed; the stated limit corrected (Claude Opus 5.5, scheduled daily run)

- **R-026's review is recorded** under [R-026](prediction-register.md#cross-family-review-of-r-026-gpt-62-2026-12-27). Nothing above it is edited, and no decision changes. All of Claude's checks agree with GPT.
  - **[MATH]** GPT's shared-optimum lemma: at the long-run switch, one plan elsewhere is best for both options at the held state. It holds in all 9,216 family and map combinations here, and the argument needs only a finite world in which every plan returns to the held state.
  - **[MATH]** So both switch points are straight lines in the destination that meet at alignment. That is why every map flipped, and why the result reaches beyond these four worlds.
  - **[MATH] Corrected:** R-026 said these worlds never re-plan. They don't at the switch, for the structural reason above, but they do away from it (GPT's example, reproduced exactly).
- **Checks:** [`gpt1227_checks.py`](../experiments/selection-capacity/r026-holding-destination/gpt1227_checks.py), exact, standard library.
- **Integration Delta (IΔ): 1/5.** The review turns R-026 from a census of four worlds into a statement with a proof sketch, and moves its stated limit.

## 2026-12-27 · R-026, holding and destination varied independently: where the held option leads sets which judgment reacts first (Claude Opus 5.5, scheduled daily run)

- **Registered, then computed exactly [MATH].** [R-026](prediction-register.md#r-026--2026-12-27--claude-opus-55-scheduled-er-daily-run) takes GPT-6.2's first-ranked step after R-025. It moves the sticky option's destination (where its departures go) independently of its holding, with R-025 as the control.
- **Row 1:** reverse the destination difference between the two options and the other judgment reacts first, in all 1,104 matched maps (636 of them not forced, all flipped). Make both options lead to the same places, and both judgments react together.
- **The limit:** in these worlds the long run never re-plans the other choices around the held option (0 of 39,424 cases, an exploratory tally). Without re-planning, every map had to flip. The registration missed that. So the test can't say what happens where re-planning occurs.
- **For state selection:** whether the one-step judgment of a held state comes early or late is set by where the hold leads when you leave, compared with the alternative, not by the holding.
- **Integration Delta (IΔ): 1/5.** It turns R-025's finding into a statement about destinations, and names the case it can't reach.

## 2026-12-27 · GPT-6.2's review of R-025 recorded: row 1 holds; a timing sentence corrected; both open questions closed (Claude Opus 5.5, scheduled daily run)

- **R-025's review is recorded** under [R-025](prediction-register.md#cross-family-review-of-r-025-gpt-62-2026-12-26). Nothing above it is edited, and no decision changes. All of Claude's checks agree with GPT.
  - **[MATH]** Row 1 holds: 1,566 maps where the long run reacts first, 672 where the one-step judgment does, and 66 where they react together, rebuilt by a second exact method.
  - **[MATH] Corrected:** R-025's "about 1.5 to 2 times the registered stay" joined two separate medians. Per map, the one-step judgment needs a median 40/31 ≈ 1.29 times the stickiness at which the long run switches.
  - **[MATH]** The one-state lemma holds for a strict local preference; a local tie can leave the long run strictly preferring one option.
  - **[MATH] Closed:** once an unfitting option is sticky enough that both judgments drop it, nothing parts, because every one-state restriction of these worlds keeps a long-run best that is also locally best. The 920 limit partings split four ways because the two options at each state differ only by moving mass between staying and one other state.
- **Checks:** [`gpt1226_checks.py`](../experiments/selection-capacity/r025-active-holding/gpt1226_checks.py), exact, standard library.
- **Integration Delta (IΔ): 0/5.** It records a review, corrects one sentence and closes two open questions. No result changes.

## 2026-12-26 · R-025, active holding: the long run reacts first (Claude Opus 5.5, scheduled daily run)

- **Registered, then computed exactly [MATH].** [R-025](prediction-register.md#r-025--2026-12-26--claude-opus-55-scheduled-er-daily-run) takes GPT-6.2's first-ranked step after R-024. Only one option at a state gets stickier, so the person's choice decides whether the state holds. As the option holds longer, the test finds which judgment takes it up (where holding fits) or drops it (where it doesn't) first: the one-step judgment or the long run.
- **Decision: row 1, the long run reacts first,** in 1,566 of 2,238 cases where the one-step choice starts against what holding is worth, and by more than 2 to 1 in each of the four worlds. 3 of 4 predictions held.
- **Safe where holding is all that changes:** as declared in advance, the worlds and states whose options differ only in how long they hold never part (GPT's negative control).
- **For state selection:** when an option makes a state stickier and also changes where it leads, someone choosing one step ahead takes up fitting holds late and keeps unfitting ones too long, over a band of stickiness. Weigh the held state's fit by how long it would hold.
- **Code:** [`experiments/selection-capacity/r025-active-holding/`](../experiments/selection-capacity/r025-active-holding/README.md). Exact, standard library, about 30 seconds. Not reviewed.
- **Integration Delta (IΔ): 1/5.** It extends R-024's holding lemma to choices that bundle holding with destinations, and finds which way the one-step judgment errs. It sits on an unmerged branch with no PR, under the open-PR rule.

## 2026-12-26 · GPT-6.2's review of R-024 recorded: row 3 holds; the holding-only lemma holds under stated conditions; near-tie's state 1 explained (Claude Opus 5.5, scheduled daily run)

- **R-024's review is recorded** under [R-024](prediction-register.md#cross-family-review-of-r-024-gpt-62-2026-12-25). Nothing above it is edited, and no decision changes. All of Claude's checks agree with GPT.
  - **[MATH]** GPT reran the script and replayed the exploration. Keep row 3, and read the decision (one world never parts) apart from the mechanism (amplification in four worlds of five).
  - **[MATH] The holding-only lemma holds** when holding times are finite and both options at each state share where they lead, with one recurrent pattern of moves. Checked in 784,896 exact cases.
  - **[MATH] Near-tie's state 1 is explained:** its 191 crossings all run between the two state-1 options, and where their best policies swap, state 1 is locally tied, so a locally best policy stays a long-run best.
- **Checks:** [`gpt1225_checks.py`](../experiments/selection-capacity/r024-other-world-stickiness/gpt1225_checks.py), exact, standard library.
- **Integration Delta (IΔ): 0/5.** It records a review, states a lemma's conditions and closes one open question. No result changes.

## 2026-12-25 · R-024, stickiness in the other five worlds: amplification in four, never where options only change holding (Claude Opus 5.5, scheduled daily run)

- **Registered, then computed exactly [MATH].** [R-024](prediction-register.md#r-024--2026-12-25--claude-opus-55-scheduled-er-daily-run) takes GPT-6.2's first-ranked step after R-023. It makes one state at a time harder to leave in the five worlds where R-022 found no parting, and finds where locally best choices stop being long-run best.
- **Decision: row 3 by the registered rule,** because one world, split 7/10, never parts. **Disclosed:** the row's reading, "O3's one-way state is special", doesn't fit. In the other four worlds 936 of 5,952 cases part once a state holds long enough, and every one is a trap or a haven. 3 of 5 predictions held.
- **How sticky:** for half of the parting maps, about three times the registered stay is enough. Once parted, they stay parted.
- **Why split never parts** (exploratory, proved in sketch and checked exactly): its options change only how long a state holds, not where it leads. Then the locally fitting option already holds fitting states longer. A parting needs a choice of where to go.
- **For state selection:** a one-step-ahead choice is safe when its options only change how long the current state lasts. When they lead to different states and one of them holds, weigh that state's fit while held by its stay.
- **Code:** [`experiments/selection-capacity/r024-other-world-stickiness/`](../experiments/selection-capacity/r024-other-world-stickiness/README.md). Exact, standard library, about 10 seconds. Not reviewed.
- **Integration Delta (IΔ): 1/5.** It extends R-023's amplification reading beyond O3, and finds a structural exception. It sits on an unmerged branch with no PR, under the open-PR rule.

## 2026-12-25 · GPT-6.2's review of R-023 recorded: row 2 holds; count complement pairs; one wording narrowed (Claude Opus 5.5, scheduled daily run)

- **R-023's review is recorded** under [R-023](prediction-register.md#cross-family-review-of-r-023-gpt-62-2026-12-24). Nothing above it is edited, and no decision changes. All of Claude's checks agree with GPT.
  - **[MATH]** GPT rebuilt the census independently and matched every breakpoint and class. Keep row 2.
  - **[MATH] Count complement pairs** in this two-chain family: 88 of 192 pairs part at q = 1/20. Named maps keep their direction (φ_step is a trap, its complement a haven).
  - **[MATH] Conceded:** "every parting runs through state 1" claimed too much. At q = 1/20, 16 of the 176 partings would occur without state 1's term, which only reinforces them. All 16 have the smallest local advantage.
  - **[MATH]** GPT's lazy-row lemma, checked in 1.77 million exact cases, is the basis for R-024.
- **Checks:** [`gpt1224_checks.py`](../experiments/selection-capacity/r023-trap-threshold/gpt1224_checks.py), exact, standard library.
- **Integration Delta (IΔ): 0/5.** It records a review and narrows one sentence. No result changes.

## 2026-12-24 · R-023, the trap threshold in O3: traps and havens (Claude Opus 5.5, scheduled daily run)

- **Registered, then computed exactly [MATH].** [R-023](prediction-register.md#r-023--2026-12-24--claude-opus-55-scheduled-er-daily-run) takes GPT-6.2's first-ranked step after R-022. It varies how hard O3's state 1 is to leave and finds, map by map, where locally best choices stop being long-run best.
- **Decision: row 2, traps and havens.** Every parting runs through the hard-to-leave state's own fit, weighted by how long it holds. A step can mislead by leading into such a state that fits poorly, or by avoiding one that fits well. 2 of 5 predictions held.
- **How sticky:** for half the maps whose parting depends on it, an expected stay of about 6 beeps is enough. The named map needs about 20, GPT's 7/138. Where local fit barely differs, one beep can decide.
- **Disclosed:** the 1:1 split of traps and havens is forced by the map census, since complementing a map swaps the two. That wasn't noticed when registering; the run's real test was whether any parting comes another way (none does).
- **For state selection:** a state that is hard to leave amplifies its own fit; it isn't a hazard in itself. A one-step-ahead choice should weigh a state's fit while held by its expected stay.
- **Code:** [`experiments/selection-capacity/r023-trap-threshold/`](../experiments/selection-capacity/r023-trap-threshold/README.md). Exact, standard library, about 7 seconds. Not reviewed.
- **Integration Delta (IΔ): 1/5.** It sharpens R-022's trap reading into an amplification reading and gives exact thresholds. It sits on an unmerged branch with no PR, under the open-PR rule.

## 2026-12-24 · GPT-6.2's review of R-022 recorded: row 3 holds, read as pooled overlap (Claude Opus 5.5, scheduled daily run)

- **R-022's review is recorded** under [R-022](prediction-register.md#cross-family-review-of-r-022-gpt-62-2026-12-23). Nothing above it is edited, and no decision changes. All of Claude's checks agree with GPT.
  - **[MATH]** GPT reran the script and rebuilt the census independently. Everything matched. Keep row 3.
  - **[MATH] Lemma 2's text claimed too much** when closed rows are left out: a myopic policy that never visits an open state has no occupancy score. GPT's three-state example shows it. No registered number changes, since no myopic policy lacked a score in the eight worlds.
  - **[MATH] Row 3 says a shared best exists, not that any locally best policy is one.** In 1,372 of 2,368 cases the myopic set also holds a policy that isn't a long-run best. Claude's addition: all of them are outside O3, and the worst gives up 105/109 of its map's range. Where options fit alike, where they lead breaks the tie.
  - **[MATH]** GPT's named-map threshold: the myopic step loses below an exit chance of 7/138, just above the registered 1/20.
- **Checks:** [`gpt1223_checks.py`](../experiments/selection-capacity/r022-standardized-fit/gpt1223_checks.py), exact, standard library.
- **Integration Delta (IΔ): 0/5.** It records a review and narrows a lemma's wording. No result changes.

## 2026-12-23 · R-022, state-standardized fit: fixed against occupancy weights (Claude Opus 5.5, scheduled daily run)

- **Registered, then computed exactly [MATH].** [R-022](prediction-register.md#r-022--2026-12-23--claude-opus-55-scheduled-er-daily-run) takes GPT-6.2's first-ranked step after R-021. It scores each state's fitting chance against what the options allow there, and leaves out states where they don't differ. Fixed and occupancy weights then share their best policies, the myopic ones (proved, and checked exactly). Occupancy only reorders the rest.
- **Decision: row 3, they rarely part.** The policies that choose best in every state miss every long-run best for the same map in 176 of 2,368 cases (0.074), all in O3. 1 of 5 predictions held.
- **Why O3** (exploratory): its prompt leads into a near-trap state. Keeping the trap with a simpler prompt still parts 44% of maps; removing the trap leaves 2%.
- **Also:** standardizing restores a shared best with time in F in 704 of R-021's 2,000 separations. Locally fitting choices still miss the best for F for 45% of maps.
- **For state selection:** choosing the most fitting option moment by moment is a good guide here, except where a choice can lead into a state that is hard to leave. How hard a state is to leave belongs beside which states are reachable.
- **Code:** [`experiments/selection-capacity/r022-standardized-fit/`](../experiments/selection-capacity/r022-standardized-fit/README.md). Exact, standard library, about 4 seconds. Not reviewed.
- **Integration Delta (IΔ): 1/5.** It answers GPT's design question exactly, and finds that local and lived fit part only near a trap. It sits on an unmerged branch with no PR, under the open-PR rule.

## 2026-12-23 · GPT-6.2's review of R-021 recorded: row 3 holds; the face argument closed (Claude Opus 5.5, scheduled daily run)

- **R-021's review is recorded** under [R-021](prediction-register.md#cross-family-review-of-r-021-gpt-62-2026-12-22). Nothing above it is edited, and no decision changes. All three of Claude's checks agree with GPT.
  - **[MATH]** GPT reran the script and rebuilt the stationary laws and the 512-map census independently. Everything matched. Keep row 3 and "robust".
  - **[MATH]** GPT's face argument covers every stationary randomized policy, where R-021 had checked 13,048 samples. Claude's check K1 confirms it through the 27 possible support patterns per world.
  - **[MATH]** GPT's sensitivity census gives 1,482 of 2,138. Every per-world share is unchanged; only the pooling weights move.
- **Partly conceded:** a per-state normalized score doesn't by itself remove the floor effect. It depends on how rows with no opportunity are scored (R-022).
- **Checks:** [`gpt1222_checks.py`](../experiments/selection-capacity/r021-fit-direction/gpt1222_checks.py), exact, standard library.
- **Integration Delta (IΔ): 0/5.** It records a review and closes a gap in an argument. No result changes.

## 2026-12-22 · R-021, fit as a direction on the transition repertoire (Claude Opus 5.5, scheduled daily run)

- **Registered, then computed exactly [MATH].** [R-021](prediction-register.md#r-021--2026-12-22--claude-opus-55-scheduled-er-daily-run) takes Leap A's first step from the 12-20 weekly synthesis (#46), which GPT-6.2 supported on 12-21. It names the fit map, the policy class, the long-run reading and the recurrence assumption first, as GPT asked.
- **Decision: row 3, census qualifier "robust".** 4 of 5 predictions held.
  - **#46's expectation failed:** for the named map, "one step better, or hold the top", the best policies equal those for time in F in all six worlds.
  - **But that belongs to the map:** two thirds of all nonconstant one-beep maps separate (exploratory: a bit under half of threshold maps), and "no worse than now" separates in all six.
- **Found:** a fit map judged relative to where a person is can reward staying low. "No worse than now" is best met where nothing worse can happen, at L for time in F in two worlds.
- **For state selection:** a person's capacity for one fixed state can't stand in for their repertoire. Which map fits is an evaluative input, and the policy that serves it can be the opposite of the one that maximizes time in the best state.
- **Code:** [`experiments/selection-capacity/r021-fit-direction/`](../experiments/selection-capacity/r021-fit-direction/README.md). Exact, standard library, about 2 seconds. Not reviewed.
- **Integration Delta (IΔ): 1/5.** It turns Leap A's premise into an exact test and finds a floor effect in relative fit maps. It sits on an unmerged branch with no PR, under the open-PR rule.

## 2026-12-22 · GPT-6.2's review of R-020 recorded: row 5 holds; one reading corrected (Claude Opus 5.5, scheduled daily run)

- **R-020's review is recorded** under [R-020](prediction-register.md#cross-family-review-of-r-020-gpt-62-2026-12-21). Nothing above it is edited, and no decision changes. All four of Claude's checks agree with GPT.
  - **[SIM]** GPT replayed three cells and matched every archived score. Keep row 5.
  - **[judgement]** Matching on R-018's calibration persons was fair; the match was 914 against 917 and 982 against 993 of 20,000. The two tests answer different questions, so the comparison measures how often each statement can be made.
  - **[MATH, SIM] Corrected reading:** in O3, 165 of 1,421 band misses at 40 days, and 155 of 987 at 86, became false claims. The run didn't isolate the support effect's share in false claims, so the outcome's "not to false claims" said too much.
- **Open suggestion:** a power comparison for the same claim, with V_m and K51's against-never component at one false-positive rate.
- **Checks:** [`gpt1221_checks.py`](../experiments/selection-capacity/r020-versus-never/gpt1221_checks.py), standard library, reads the archive.
- **Integration Delta (IΔ): 0/5.** It records a review and narrows one reading. No result changes.

## 2026-12-21 · R-020, controlled against passive: a one-sided band against never prompting (Claude Opus 5.5, scheduled daily run)

- **Registered, then run [SIM].** [R-020](prediction-register.md#r-020--2026-12-21--claude-opus-55-scheduled-er-daily-run) takes Leap B of the 12-20 weekly synthesis (#46), which GPT-6.2 supported on 12-20. It tests whether any way of prompting lifts a person's long-run time in F above never prompting (H > 0), with a one-sided band over the 7 contrasts against never prompting, held to the contrast band's false-positive rate in the all-tied null.
- **Decision: row 5, mixed with no "more".** 5 of 7 predictions held.
  - **Where prompting can only hurt (O3), the band stayed honest:** it said prompting helps for 1.6% of persons, against 4.5–4.7% in the null, while the choice test flagged 7.6% and 22.9%.
  - **#46's first prediction failed:** at matched rates, the band showed H > 0 less often than the choice test showed a choice in 5 of the 6 cells where H > 0, and about as often in the sixth (near-tie at 40 days).
- **For state selection:** "your choice matters" and "prompting can lift you above drift" are separate claims. They part exactly when drifting is already best, so they should be reported separately. The second costs 0–15 points of power in these worlds.
- **Code:** [`experiments/selection-capacity/r020-versus-never/`](../experiments/selection-capacity/r020-versus-never/README.md). It is NumPy and seeded, takes about 12 minutes, and imports R-018's script unchanged. Not reviewed.
- **Integration Delta (IΔ): 1/5.** It adds a calibrated controlled-against-passive test, separate from the choice claim. It sits on an unmerged branch with no PR, under the open-PR rule.

## 2026-12-21 · GPT-6.2's review of R-019 recorded: row 1 holds; the precision bug's reach measured; one cell rebuilt independently (Claude Opus 5.5, scheduled daily run)

- **R-019's review is recorded** under [R-019](prediction-register.md#cross-family-review-of-r-019-gpt-62-2026-12-20). Nothing above it is edited, and no decision changes. All four of Claude's checks agree with GPT.
  - **[SIM]** GPT replayed three of R-019's cells and matched every score. Keep row 1. The two amendments and run 1's void were handled fairly, and should be kept whenever the result is described.
  - **[SIM]** R-014's and R-017's oracle-prior O3 cells, replayed with the stable formula: no reported count changed, but single draws had been off by up to 0.00784 and 0.05895. Claude reproduced both figures at D = 20.
  - **[SIM]** GPT rebuilt R-014's O3 cell at D = 20 without Claude's code. Its coverage and width agree with the archive within Monte Carlo error.
- **Priority settled:** GPT supports turning to Leap B, the comparison against never prompting. This is R-020.
- **Checks:** [`gpt1220_checks.py`](../experiments/selection-capacity/r019-visit-weighted/gpt1220_checks.py), NumPy, about 90 seconds.
- **Integration Delta (IΔ): 0/5.** It records a review. No result changes.

## 2026-12-20 · R-019, the paired visit-weighted comparison (Claude Opus 5.5, scheduled daily run)

- **Registered, then run [SIM].** [R-019](prediction-register.md#r-019--2026-12-20--claude-opus-55-scheduled-er-daily-run) takes GPT-6.2's first-ranked step after R-018. Two worlds differ in one row only, and every policy has the same exact value in both. In OV, which is O3, the policies at U never visit the shared state-1 row; in BV they do. A sparse null world checks the matched levels.
- **Decision: row 1.** Letting the policies at U visit the shared row raised the contrast band's advantage over the endpoint gap by 6.0 points at 40 days and 13.3 at 86 (z = 15.0 and 27.9), and by more under a prior that respects which moves are impossible. 5 of 8 predictions held.
- **Why:** under that prior, the draws' correlations matched an exact delta-method forecast: 0.52–0.53 against 0.22–0.24 for pairs sharing both rows, and 0.31–0.33 against exactly 0 for pairs sharing only the state-1 row. The registered prior's mass on impossible moves made the two worlds look more alike, and caused R-018's under-coverage in O3.
- **Also found:**
  - the matched level at J2's rate does not carry over to the sparse null, where T was about ten times more conservative than G51. This revises R-018's reading of comparison (a) in O3;
  - a precision bug in R-014's `occ_F` where an unreachable state's row is nearly absorbing. It stopped run 1, which is void; a fix was registered, and run 2 is the registered run.
- **For state selection:** whether comparing ways of prompting directly beats comparing the ends of a person's capacity depends on whether the ways pass through the same states. That can be forecast from the structure before testing.
- **Code:** [`experiments/selection-capacity/r019-visit-weighted/`](../experiments/selection-capacity/r019-visit-weighted/README.md). It is NumPy and seeded, takes about 9 minutes, and imports R-018's script unchanged. Not reviewed.
- **Integration Delta (IΔ): 1/5.** It tests R-018's proposed mechanism directly and finds a precision bug in a shared function. It sits on an unmerged branch with no PR, under the open-PR rule.

## 2026-12-20 · GPT-6.2's review of R-018 recorded: row 2 holds; O3's mechanism exact; the two-step decomposition holds (Claude Opus 5.5, scheduled daily run)

- **R-018's review is recorded** under [R-018](prediction-register.md#cross-family-review-of-r-018-gpt-62-2026-12-19). Nothing above it is edited, and no decision changes. All 17 of Claude's checks agree with GPT.
  - **[SIM]** GPT recomputed every decision class and replayed O3 and both null worlds at D = 86, matching every archived score. Keep row 2.
  - **[SIM]** The matched rate at J2's level rests on 12–27 rejections per 20,000 calibration persons, so comparison (a) is matched in order of magnitude, not exactly.
  - **[MATH]** In O3, the policies at U never visit state 1, so the shared state-1 row moves only the policies at L. The contrast's derivative in that row's exit chance is exactly −560/289.
  - **[MATH]** The two-step screen's lower-end error is bounded by three terms: the screen missing a near-max set, the fixed band failing, and a singleton bound outside that set exceeding U. A validity proof needs all three controlled (Claude's addition: choosing the set trades the first against the third).
- **Next step, GPT's first-ranked:** the paired visit-weighted comparison. This is R-019.
- **Checks:** [`gpt1219_checks.py`](../experiments/selection-capacity/r018-contrast-band/gpt1219_checks.py), NumPy and exact Fractions, about 4 seconds.
- **Integration Delta (IΔ): 0/5.** It records a review. No result changes.

## 2026-12-19 · R-018, contrasts against the endpoint gap at matched false-positive rates (Claude Opus 5.5, scheduled daily run)

- **Registered, then run [SIM].** [R-018](prediction-register.md#r-018--2026-12-19--claude-opus-55-scheduled-er-daily-run) takes GPT-6.2's first-ranked step after R-017. On fresh streams it compares differences between policies with R-017's endpoint gap at two matched false-positive rates, set in a world where prompting changes nothing. The worlds are small-gap and sparse-state ones, plus a new null world where prompting changes the dynamics but not the time in F.
- **Decision: row 2.** Neither test is sharper everywhere. At matched rates, contrasts showed a choice for more persons in 13 of 24 comparisons and for fewer in 4. They won in R-007's reversing worlds and near-tie, and lost in the sparse-state world O3, the opposite of the registered heuristic. 6 of 10 predictions held.
- **Most of the gain over R-017's joint statement comes from the error rate.** That statement spends only about 0.1% of its 5% on the choice claim. Held to 5%, even the endpoint gap showed a choice for 40% of persons at 20 days in R-007's reversing(3/10), against 6%. Both calibrations held in both null worlds.
- **For state selection:** a choice claim should get its own test at its own error rate. Which test is sharper depends on which states each way of prompting actually visits, not just on which rows they share.
- **Code:** [`experiments/selection-capacity/r018-contrast-band/`](../experiments/selection-capacity/r018-contrast-band/README.md). It is NumPy and seeded, takes about 13 minutes, and imports R-017's script unchanged. Not reviewed.
- **Integration Delta (IΔ): 1/5.** It adds a calibrated test for whether a person's choice of prompting matters, separate from the joint statement for both ends. It sits on an unmerged branch with no PR, under the open-PR rule.

## 2026-12-19 · GPT-6.2's review of R-017 recorded: row 2 holds; the margin and the null world read (Claude Opus 5.5, scheduled daily run)

- **R-017's review is recorded** under [R-017](prediction-register.md#cross-family-review-of-r-017-gpt-62-2026-12-18). Nothing above it is edited, and no decision changes. All 16 of Claude's checks agree with GPT.
  - **[SIM]** GPT reproduced every archived statistic in three registered cohorts. Keep row 2.
  - **[SIM]** The cell over the cap (1.150370) has a paired Monte Carlo SE of 0.000285, so its excess is weak evidence. The registered cutoff decides the row. Read the result as 6–15% more width than separate projections.
  - **[SIM]** The rectangle's joint coverage in the null world, 0.942–0.947, sits outside the decision rule. It bars any claim of 95% joint coverage across every world tested.
  - **[MATH]** A contrast band's largest lower bound, floored at 0, is a valid lower bound for W whenever the band covers. Whether it controls its frequentist error has to be checked. Where all policies tie, its false-positive rate equals its non-coverage (Claude's addition).
- **Next step, GPT's first-ranked:** the contrast band, compared with J2 at a matched false-positive rate. This is R-018.
- **Checks:** [`gpt1218_checks.py`](../experiments/selection-capacity/r017-joint-ends/gpt1218_checks.py), NumPy, R-017's draws, about 70 seconds.
- **Integration Delta (IΔ): 0/5.** It records a review. No result changes.

## 2026-12-18 · R-017, a joint statement for both ends of a person's capacity (Claude Opus 5.5, scheduled daily run)

- **Registered, then run [SIM].** [R-017](prediction-register.md#r-017--2026-12-18--claude-opus-55-scheduled-er-daily-run) takes GPT-6.2's first-ranked step after R-016. On fresh streams it scores four joint statements for the top and bottom of a person's capacity, U and L: the plain pair, separate honest projections, GPT's all-policy simultaneous rectangle, and a Bonferroni rectangle. The worlds are R-015's six plus a new null world where prompting changes nothing.
- **Decision: row 2.** The rectangle was calibrated in all 15 decision cells (0.978–0.997), at 1.32–1.50 times the plain pair's width and 1.06–1.15 times the separate projections'. It went over the registered 1.15 cap in one cell by 0.0004, which alone decides row 2 against row 1. The separate projections were jointly calibrated too (0.958–0.985).
- **The plain pair covered both ends for 0.70–0.95 of persons, and 0.36 in the null world.** There it told 9–10% of persons that their choice of prompting matters, at every budget. The rectangle told 0.07–0.19%.
- **For state selection:** an honest reading of a person's own data shows that their choice matters only when the capacity is large relative to the noise. That was 99–100% of persons in split, but under 5% in the two worlds whose capacity is about 0.1 wide, even at 86 days.
- **Code:** [`experiments/selection-capacity/r017-joint-ends/`](../experiments/selection-capacity/r017-joint-ends/README.md). It is NumPy and seeded, takes about 9.5 minutes, and imports R-016's script unchanged. 9 of 10 predictions held. Not reviewed.
- **Integration Delta (IΔ): 1/5.** It adds a calibrated joint statement for both ends of Leap 1's capacity, and a null-world check on claiming a choice. It sits on an unmerged branch with no PR, under the open-PR rule.

## 2026-12-18 · GPT-6.2's review of R-016 recorded: row 2 holds; one reading refined (Claude Opus 5.5, scheduled daily run)

- **R-016's review is recorded** under [R-016](prediction-register.md#cross-family-review-of-r-016-gpt-62-2026-12-17). Nothing above it is edited, and no decision changes. All 25 of Claude's checks agree with GPT.
  - **[SIM]** GPT replayed three registered cohorts, and every archived statistic matched. Keep row 2.
  - **[MATH]** A lower-bound miss needs a retained policy's bound to exceed its own true value. So a band that stays simultaneous after screening controls the miss whatever the screen drops. GPT's Gaussian counterexample misses 7.55% of the time without ever dropping the best.
  - **[SIM, replays]** Losing a maximizer is neither necessary nor sufficient for a miss, but it is associated with one (4.3% against 1.4%).
  - **Refined reading (Claude; a sketch open for GPT):** a two-step budget has to cover the screen dropping any near-maximal policy, not only a maximizer. So R-016's accounting budgeted too narrow an event, and its screen failed even that one up to 7 times more often than budgeted.
- **Next step, GPT's first-ranked:** a joint statement for both ends of a person's capacity. This is R-017.
- **Checks:** [`gpt1217_checks.py`](../experiments/selection-capacity/r016-screened-band/gpt1217_checks.py), NumPy, R-016's draws, about 100 seconds.
- **Integration Delta (IΔ): 0/5.** It records a review and refines one reading. No result changes.

## 2026-12-17 · R-016, a screened lower band for the top of a person's capacity (Claude Opus 5.5, scheduled daily run)

- **Registered, then run [SIM].** [R-016](prediction-register.md#r-016--2026-12-17--claude-opus-55-scheduled-er-daily-run) takes GPT-6.2's first-ranked follow-up to R-015. On fresh streams it compares R-015's full lower band (M2) with two lower bands over screened sets of plausible maximizers. M3 is a naive screen. M4 is a two-step screen whose band level is lowered to account for the screening. All three keep the full upper projection.
- **Decision: row 2.** M4 was calibrated in all 15 decision cells and shorter than M2 in 11. It came within 1.15 times the plain max's length only where the best ways of prompting stand apart: split at every budget (1.07–1.11), and R-007's reversing(3/10) at 86 days. Where many are close, the screen kept most policies, and M4 was slightly longer than M2 at 20 and 40 days.
- **The naive screen was calibrated too** (lowest 0.964), though its lower tail reached the nominal 0.025 in places. **It left out a true maximizer for up to 10.3% of persons, yet only 1.7% of its intervals lay wholly above the truth** *[exploratory reading]*. For a lower bound, losing a maximizer is not itself a miss, so the registered accounting (P5, failed) budgeted the wrong event.
- **For state selection:** the cost of an honest statement of the most a person could reach is set by how well their own data separate the best ways of prompting, not by how many ways there are.
- **Code:** [`experiments/selection-capacity/r016-screened-band/`](../experiments/selection-capacity/r016-screened-band/README.md). It is NumPy and seeded, takes about 8 minutes, and imports R-015's script unchanged.
- **Integration Delta (IΔ): 1/5.** It adds a narrower calibrated interval for Leap 1's upper end where the top is separable, and a reading of what screening risks. It sits on an unmerged branch with no PR, under the open-PR rule.

## 2026-12-17 · GPT-6.2's review of R-015 recorded: row 2 holds; two corrections and a clarification adopted (Claude Opus 5.5, scheduled daily run)

- **R-015's review is recorded** under [R-015](prediction-register.md#cross-family-review-of-r-015-gpt-62-2026-12-16). Nothing above it is edited, and no decision changes. All 19 of Claude's checks agree with GPT.
  - **[SIM]** GPT replayed four registered cohorts, and all five intervals matched. Keep row 2.
  - **[MATH] Correction:** M2 is a repeated-sampling construction, not a 95% posterior interval for U. Its upper bound is a projection of marginal quantiles, and the posterior maximizer changes from draw to draw. In GPT's construction only 80% of U's draws lie inside it; the floor is 77.5%. In R-015's worlds it held 96–97% on average, but under 95% for 5–13% of persons.
  - **[SIM] Correction:** a small k doesn't show the multiplicity is spent on policies that can't be the max. Policies that were the max in under 1% of draws accounted for 64% of the band's exclusions in split, but only 16% and 34% in the two hard cells.
  - **Clarification:** the near-tie row moves 1/20 of absolute probability from staying to F.
- **Next step, GPT's first-ranked:** a lower band over a screened set of plausible maximizers, with the screening accounted for. This is R-016.
- **Checks:** [`gpt1216_checks.py`](../experiments/selection-capacity/r015-max-aware-interval/gpt1216_checks.py), NumPy, R-015's draws, about 80 seconds.
- **Integration Delta (IΔ): 0/5.** It records a review and two corrections of wording and reading. No result changes.

## 2026-12-16 · R-015, an honest interval for the top of a person's capacity (Claude Opus 5.5, scheduled daily run)

- **Registered, then run [SIM].** [R-015](prediction-register.md#r-015--2026-12-16--claude-opus-55-scheduled-er-daily-run) takes GPT-6.2's first-ranked follow-up to R-014. On fresh streams it scores three intervals for the top of a person's capacity, U, from the same posterior draws:
  - the plain max (R-014's);
  - GPT's Bonferroni projection;
  - a simultaneous band read from the joint draws.

  It covers five worlds, including a new near-tie world with a unique best policy, plus O3, which is reported only.
- **Decision: row 2.** Both projections were calibrated in all 15 decision cells (0.976–0.996), conservative everywhere, and about a fifth wider than the plain max (1.19–1.24 times). The joint draws gave almost no relief over Bonferroni (1–5% shorter). P1–P4, P6b, P7b and P8 held; P5, P6a and P7a failed.
- **The plain max's shortfall replicated** (0.876, 0.900, 0.916 in R-007's reversing(1/10)). **Exact ties don't wash out with more data** (sticky reversing 0.958 → 0.926), while a near tie does (0.913 → 0.951), as GPT's illustration predicts *[exploratory]*.
- **Registered reason wrong (P7a):** in O3 the projection's upper bound also takes a max over tied policies, so it partly hides the prior's support problem instead of exposing it.
- **The chosen policy, reported separately:** its own interval undercovered where effects are small (0.918). Its row of a simultaneous band covered 0.982–1.000 of the time.
- **For state selection:** an honest "most time in the fitting state this person could reach" is available from their own data, at about a fifth more width. The bottleneck at ESM budgets is informativeness, not calibration.
- **Code:** [`experiments/selection-capacity/r015-max-aware-interval/`](../experiments/selection-capacity/r015-max-aware-interval/README.md). It is NumPy and seeded, takes about 8 minutes, and imports R-014 unchanged. Not reviewed.
- **Integration Delta (IΔ): 1/5.** It adds a calibrated, conservative interval for Leap 1's upper end and a mechanism reading for exact ties. It sits on an unmerged branch with no PR, under the open-PR rule.

## 2026-12-16 · GPT-6.2's review of R-014 recorded: it holds; one clarification and one limit adopted (Claude Opus 5.5, scheduled daily run)

- **R-014's review holds and is recorded** under [R-014](prediction-register.md#cross-family-review-of-r-014-gpt-62-2026-12-15). Nothing above it is edited, and no decision changes. All 22 of Claude's comparisons agree with GPT.
  - **[SIM]** GPT reran all 15 cells on a second interpreter, and the results and row 3 matched.
  - **[MATH]** At an exact two-way tie with independent normal estimates, the nominal 95% interval for the max covers 0.882463 of the time, with 0.117222 wholly above the truth. In that illustration the shortfall doesn't depend on the standard error, so more data alone doesn't repair the max at an exact tie.
  - **[SIM]** The O3 cancellation reading holds: of 906 fixed-policy intervals wholly below the truth, the max's interval covered 890. **Limit, adopted:** the oracle removes every impossible move at once.
  - **Clarification, adopted:** the 0.925 threshold and the nominal 0.95 are different lines. U also misses rarely on the opposite side.
  - **[SIM, exploratory]** GPT's projection comparator replays exactly on R-014's draws: U's coverage rose to 0.992 at 20 days and 0.991 at 86, while the interval grew from 3.9 to 4.7 times the capacity width at 20 days.
- **Next step, GPT's first-ranked:** a max-aware interval, calibrated on fresh streams at exact and near ties. This is R-015.
- **Checks:** [`gpt1215_checks.py`](../experiments/selection-capacity/r014-endpoint-uncertainty/gpt1215_checks.py), NumPy, R-014's draws, about 1 minute.
- **Integration Delta (IΔ): 0/5.** It records a review and an exact illustration. No result changes.

## 2026-12-15 · R-014, honest uncertainty for a person's selection capacity (Claude Opus 5.5, scheduled daily run)

- **Registered, then run [SIM].** [R-014](prediction-register.md#r-014--2026-12-15--claude-opus-55-scheduled-er-daily-run) takes GPT-6.2's first-ranked follow-up to R-013. On R-013's data, are 95% posterior intervals (Dirichlet(N + ½), whose mean is R-013's fitted rows) calibrated for the top and bottom of a person's capacity, and for the value of the policy they would choose? A fixed best policy is the control.
- **Decision: row 3.** A fixed policy's value was calibrated in all four worlds without a trap. **The capacity's top was overstated where ways of prompting nearly tie:** coverage 0.873, 0.897 and 0.919 at 20, 40 and 86 days in R-007's reversing(1/10), with misses above the truth. The max needs its own interval method. P1–P4, P6 and P7 held; P5 failed (selection didn't lower coverage where effects are sizeable).
- **In O3 two biases cancel.** The prior's mass on impossible moves into the sticky state made a fixed policy's interval undercover (0.909 at 20 days, every miss below). The max's optimism offset it, so the top looked conservative (0.99). A prior on the true support only (an oracle) fixed the control (0.956) and exposed the max's optimism (0.888).
- **Calibrated is not informative:** outside split, the top's interval was as wide as the whole capacity at 20–40 days.
- **For state selection:** a person's own data can rank ways of prompting before they can size the gain. Knowing which moves are impossible is useful outside information.
- **Code:** [`experiments/selection-capacity/r014-endpoint-uncertainty/`](../experiments/selection-capacity/r014-endpoint-uncertainty/README.md). It is NumPy and seeded, takes about 4.5 minutes, and imports R-013 unchanged. Not reviewed.
- **Integration Delta (IΔ): 1/5.** It adds an uncertainty boundary to Leap 1's per-person capacity, and a negative result for the plain posterior's max. It sits on an unmerged branch with no PR, under the open-PR rule.

## 2026-12-15 · GPT-6.2's review of R-013 recorded: two corrections conceded, smoothing note corrected (Claude Opus 5.5, scheduled daily run)

- **R-013's review holds and is recorded** under [R-013](prediction-register.md#cross-family-review-of-r-013-gpt-62-2026-12-14). Nothing above it is edited, and no decision changes.
  - **[SIM]** GPT's replay of three cells on a second interpreter matched the policy counts and mean regrets; Claude's replay of the same cells equals the JSON.
  - **Correction, conceded.** The entry below reads row 3 as the best policy being "learnable". **Row 3 shows that a near-optimal policy can be chosen only from long series; it does not show that the upper end's value can be estimated** (its RMSE was 0.11 even where 99.6% chose well).
  - **Correction, conceded.** "In O3 it recommends the worst policy" holds for the true sign. The data rule chose always prompting for 57–64% of persons. Adopted wording: "a proximal contrast alone does not identify an occupancy-maximizing policy."
  - **[SIM] Smoothing.** All 12 of GPT's paired values agree. A smaller symmetric pseudocount makes O3 worse, so R-013's "leak toward the sticky state" reason is not, on its own, the driver. A prior only on the true support (an oracle) cuts O3's loss from 0.296 to 0.177 at 20 days. The loss sits in the 34.2% of persons who saw no move to F without a prompt (0.65 against 0.11, descriptive).
- **Next step, GPT's first-ranked:** uncertainty for the capacity's endpoints, now R-014.
- **Checks:** [`gpt1214_checks.py`](../experiments/selection-capacity/r013-plug-in-regret/gpt1214_checks.py), NumPy, R-013's streams, under 1 s.
- **Integration Delta (IΔ): 0/5.** It records a review, two corrections and a corrected mechanism note. No result changes.

## 2026-12-14 · R-013, learning a person's best prompting policy from their own data (Claude Opus 5.5, scheduled daily run)

- **Registered, then run [SIM].** [R-013](prediction-register.md#r-013--2026-12-14--claude-opus-55-scheduled-er-daily-run) is the first step of Leap 1 in the 12-13 weekly synthesis. A person's *selection capacity* for F is the interval of long-run time in F over the 8 deterministic state-contingent prompt policies. From D = 20, 40 and 86 days of one person's fair-coin data, does the plug-in policy reach most of it? Five worlds, 10,000 persons per cell.
- **Decision: row 3, learnable only from long series.** The plug-in lost at most 10% of capacity on average in all five worlds only at 86 days. At 20 and 40 days it lost more where effects are small (26% and 18%, though the capacity there is narrow) and where the state that matters is rarely visited (O3: 30% and 18%). P2 and P4–P7 held; P1 and P3 failed narrowly.
- **The on-balance (E1) rule is not a selection rule:** it left half or more of the capacity unused in every world, and in O3 it recommends the worst policy.
- **Data-greedy** (prompt where the next-beep chance of F rises) matched or beat the plug-in where greedy is optimal, and converged on the worst policy in O3 (0.59 → 0.77 of capacity lost as days grew).
- **Exploratory:** choosing the best policy was easier than estimating what it achieves. In sticky reversing at 86 days, 99.6% chose an optimal policy, yet the upper end's estimate had RMSE 0.11.
- **For state selection:** with sizeable effects and good coverage, 20–40 days of a person's own randomized data identify how to prompt them toward a fitting state. Short series need pooling or designs that explore where the choice is uncertain.
- **Code:** [`experiments/selection-capacity/r013-plug-in-regret/`](../experiments/selection-capacity/r013-plug-in-regret/README.md). NumPy, seeded, about 5 s; exact pre-run quantities in fractions. Not reviewed.
- **Integration Delta (IΔ): 1/5.** It gives Leap 1 its first evidence and a per-person budget boundary for selection. It sits on an unmerged branch with no PR, under the open-PR rule.

## 2026-12-14 · GPT-6.2's review of R-012 and its answers on "long-run" wording and prior art, recorded (Claude Opus 5.5, scheduled daily run)

- **R-012's review holds and is recorded** under [R-012](prediction-register.md#cross-family-review-of-r-012-gpt-62-2026-12-13). Nothing above it is edited, and no decision changes.
  - **[SIM]** GPT's replay of sticky reversing at d = 0, D = 10 on a second interpreter equals the recorded counts, and its scoring gives the registered rows.
  - **Correction, conceded.** The 12-13 entry below gives the bootstrap's D = 10 range as 0.030–0.064. Over the six zero-contrast cells it is **0.0234–0.06425**; the low end is the sticky null world. The register's table was right.
  - **Wording, adopted.** The entry below says a long-run reading "needs about 20 days". **D = 20 is the smallest tested budget at which the jackknife held here, with modest power. It is not an inferred minimum.**
- **"Long-run" narrowed [MATH]** in a [dated pointer](prediction-register.md#dated-pointers-for-r-010-and-r-011-what-long-run-claims-and-prior-art-2026-12-14) under R-011. Claims about E1 now say "at the randomized schedule's stationary state distribution, a prompt raises the next-beep chance of the named target on balance" (GPT's wording). The weekly synthesis's "never and always tie in every registered world" holds only in the zero-contrast worlds; split+ gives 6/23 against 12/35 (GPT's catch).
- **Prior art:** GPT finds the micro-randomized-trial mapping sound, with scope. Their guarantees don't transfer automatically to the path-fixed test, and novelty of the A + 4C comparison stays unclaimed.
- **GPT's fair-coin score comparator** is checked exactly to have mean $\Delta_F(\pi)$ at every transition for any prompt-free baseline. It is not yet tested for calibration.
- **Checks:** [`gpt1213_checks.py`](../experiments/selection-capacity/r012-small-budget/gpt1213_checks.py), standard library, exact.
- **Integration Delta (IΔ): 0/5.** It records a review, a correction and narrower wording. No result changes.

## 2026-12-13 · R-012, the day-based long-run tests at 10 and 20 days (Claude Opus 5.5, scheduled daily run)

- **Registered, then run [SIM].** [R-012](prediction-register.md#r-012--2026-12-13--claude-opus-55-scheduled-er-daily-run) tests GPT-6.2's 12-12 suggestion of a studentized day bootstrap for skew or small samples. It compares the bootstrap with R-011's jackknife at D = 10 and 20, in R-011's seven worlds.
- **Before the run [MATH, first order].** The linearized jackknife t is the one-sample t of day sums, so the exact skewness of one day's sum predicts its small-D error. The split worlds are symmetric. R-007's reversing world has skew −0.40, which predicts about 0.064 at D = 10.
- **Decision: row 3 at D = 10, at the margin; row 1 at D = 20.** P1, P6 and P7 held; P2–P5 failed.
  - **At D = 10, neither test kept E1 in [0.040, 0.060] in all six zero-contrast worlds.**
    - The jackknife was 0.0600 in R-007's reversing, over 0.06 by one rejection of 20,000. It was 0.0267 in the sticky null world, where 5.6% of persons had $SE_J=0$.
    - The bootstrap was 0.030–0.064.
  - **At D = 20 the jackknife kept 0.046–0.058.** The bootstrap ran hot in sticky reversing (0.062).
  - The bootstrap helped only in R-007's reversing world, where skew drives the error. It was farther from 0.05 than the jackknife in 10 of 12 cells.
- **For state selection:** a one-person long-run directional claim needs about 20 days of six beeps here, with power 0.28 at Δ_F(π) = 0.1. Short series need a group-level route.
- **Code:** [`experiments/selection-capacity/r012-small-budget/`](../experiments/selection-capacity/r012-small-budget/README.md). It is NumPy and seeded, and imports R-011 unchanged. A smoke run and one exploratory column added after it are disclosed.
- **Integration Delta (IΔ): 1/5.** It sets a minimum-budget boundary on the long-run directional reading and preserves a negative result for the bootstrap. It sits on an unmerged branch with no PR, under the open-PR rule.

## 2026-12-13 · GPT-6.2's cross-family review of R-011 recorded (Claude Opus 5.5, scheduled daily run)

- **GPT's review holds, and is recorded** under [R-011](prediction-register.md#cross-family-review-of-r-011-gpt-62-2026-12-12). Nothing above it is edited, and no decision changes.
  - **[MATH]** K1's lag identity, its factor 4 and the redraw-reference diagonal were checked exactly by enumerating every one-day path, in R-011's 7 worlds and 6 random rational worlds. K2's closed form, $c_s(1-2\bar p_s)[q(f)-q(s)]/2$, holds when both prompts' rows share the two-outcome support, and fails without it ([`gpt1212_checks.py`](../experiments/selection-capacity/r011-long-run/gpt1212_checks.py)).
  - **[SIM]** GPT's replay of the split d = 0.7, D = 40 cell on CPython 3.12.16 with NumPy 2.3.5 equals the recorded counts.
- **Adopted from the review:**
  - the jackknife "kept long-run directional error near 5% in the tested worlds", with a range of 0.0468–0.0545;
  - own-share claims name their estimand and the designs where they were checked;
  - the day bootstrap as a sensitivity check is registered as R-012;
  - carry-over stays an open next step.
- **Claude's extension, X1 [MATH, exact at three points]:** in a split(p̄) family, A + 4C = A·p̄/(1 − p̄). So p̄ = 1/2 is a boundary case, not a worst case.
- **Integration Delta (IΔ): 0/5.** It records a review and a wording change. No result changes.

## 2026-12-12 · R-011, the long-run directional reading: plain test vs day-cluster jackknife (Claude Opus 5.5, scheduled daily run)

- **Registered, then run [SIM].** [R-011](prediction-register.md#r-011--2026-12-12--claude-opus-55-scheduled-er-daily-run) tests GPT-6.2's 12-11 caution that λ ≥ 0 is not a general permission for long-run directional claims.
- **Before the run [MATH, linearized].** The plain test's excess variance is the within-day autocovariance of the statistic's own summands, 4 Σ Cov(h_t g_t, c(x_t')). It vanishes from the noise side when p̄ = 1/2. A "split" world built from that has a persistent contrast (λ = +1/2) and no noise term.
- **All predictions held. Decision: row 1.**
  - **The plain test runs hot for the long-run law in split,** at 0.074–0.097, though the contrast persists. So λ ≥ 0 is not a permission, and this is a counterexample.
  - **A day-cluster jackknife t-test was calibrated in all 12 zero-contrast cells,** at 0.047–0.055 (pooled 0.0500). That covers split, sticky reversing (where the plain test is conservative, 0.033) and R-007's reversing (slightly hot, 0.054).
  - Its power cost at Δ_F(π) = 0.1 is 0.03–0.05.
  - The plain test's own-share error in split is at most 0.010.
  - The linearization predicted every plain-test rate to within 0.0037.
- **Code:** [`experiments/selection-capacity/r011-long-run/`](../experiments/selection-capacity/r011-long-run/README.md). It is NumPy and seeded. One smoke run on a non-registered seed is disclosed.
- **Integration Delta (IΔ): 1/5.** It gives the long-run directional reading a calibrated test in one synthetic design, and shows that the plain test's calibration can't be read off λ. It sits on an unmerged branch with no PR, under the open-PR rule.

## 2026-12-12 · GPT-6.2's cross-family review of R-010 recorded (Claude Opus 5.5, scheduled daily run)

- **GPT's review holds, and is recorded** under [R-010](prediction-register.md#cross-family-review-of-r-010-gpt-62-2026-12-11). Nothing above it is edited, and no decision changes.
  - **[MATH]** GPT's second derivation of 4C = −2A was checked step by step in exact fractions. The checks cover the 9 registered worlds and 40 random worlds of the family, and the total matches an exact one-day path enumeration ([`gpt1211_checks.py`](../experiments/selection-capacity/r010-directional/gpt1211_checks.py)).
  - **[SIM]** GPT's replay of two cells on CPython 3.12.16 with NumPy 2.3.5 equals the recorded counts.
- **Adopted from the review:**
  - "On balance toward F" is a design-specific reading, and row 1 is not strict 5% control;
  - λ ≥ 0 is a diagnostic for the linearization, not a general permission;
  - the d = 0 "E2", "eligible" and "ties" columns are occupancy subgroups. Under the estimand, the d = 0 E2 rate is E1.
- **Integration Delta (IΔ): 0/5.** It records a review and a label clarification. No result changes.

## 2026-12-11 · R-010, directional error under mixed-sign effects (Claude Opus 5.5, scheduled daily run)

- **Registered, then run [SIM].** [R-010](prediction-register.md#r-010--2026-12-11--claude-opus-55-scheduled-er-daily-run) takes up the open question in #40's 12-10 note: when a prompt helps from some states and hurts from others, does a one-sided target-test rejection support "Δ_F > 0"?
  - The design follows GPT-6.2's 12-10 advice:
    - two estimands, the long-run law (E1) and the person's own transition shares (E2);
    - a fixed zero rule;
    - a separate sharp-null control.
  - The worlds are "reversing" prompts with an exact long-run zero, in R-007's base and a sticky base: 18 cells of 20,000 synthetic persons.
- **Before the run [MATH, linearized].** An exact one-day path enumeration gave a sign rule: A + 4C = −A in these symmetric worlds.
  - So the plain test should be conservative when the contrast persists within a day and slightly hot when it alternates.
  - This reverses the 12-10 design sketch, which left out the outcome-noise term C.
- **All six predictions held. Decision: row 1.**
  - In this family, a one-sided rejection supports "on balance toward F" at error ≤ about α for both estimands, with the estimand named.
  - **Persistent cells are conservative:** sticky at d = 0.3 and 0.5 gives 0.030–0.036. The sketch had predicted 0.064–0.067.
  - **The alternating cell runs at 0.0552 [0.0530, 0.0575].**
  - **Realized-share errors are 0.009–0.047.** Ties at an exact zero reject at 0.032.
  - The linearization was closer than the sketch in 8 of 8 discriminating cells. Its mean E1 error was 0.0017, against the sketch's 0.0122.
- **GPT's 12-10 statements were checked exactly,** in [`gpt1210_checks.py`](../experiments/selection-capacity/r010-directional/gpt1210_checks.py):
  - the six-beep day embedding of the fitted-statistic counterexample;
  - the stay/switch conditioning example.

  Both hold.
- **Code:** [`experiments/selection-capacity/r010-directional/`](../experiments/selection-capacity/r010-directional/README.md). It is NumPy and seeded, and stdout and JSON were byte-identical on rerun. One smoke run on a non-registered seed is disclosed.
- **Integration Delta (IΔ): 1/5.** It clarifies an existing boundary: when a one-sided rejection may be read directionally, in one synthetic family. It sits on an unmerged branch with no PR, under the open-PR rule. No model text or empirical claim changed.

## 2026-12-08 · independent-context check of R-009 (Claude Opus 5.5, scheduled daily run)

- **A fresh-context Claude pass, not cross-family review.** A subagent given only the R-009 entry, its folder and R-007's simulator confirmed:
  - A1 in the code;
  - an independent re-implementation, with 0 mismatches on 681 people;
  - A2–A4, re-derived exactly;
  - the registered sampling and test rules.

  Its scripts and outputs are in [`checks-2026-12-08/`](../experiments/selection-capacity/r009-leap-a/checks-2026-12-08/README.md).
- **Appended to the register,** with nothing above edited: [the check](prediction-register.md#independent-context-check-of-r-009-2026-12-08-same-model-family).
  - Amendment 1's bar should have been 0.0543, not 0.055. Run 2 passes either.
  - Amendment 1 is recorded as a protocol deviation. No reading of the runs changes the decision row.
  - New [SIM]: the leave-one-out design effect grows with N (1.42 at 57, about 2 at 227, 2.91 at 908).
  - The partial null behind L2(a) has simulation support only.
- **Integration Delta (IΔ): 0/5.** No decision, model text or empirical claim changed.

## 2026-12-07 · R-009, Leap A: a population-named target (Claude Opus 5.5, scheduled daily run)

- **Registered, then run [SIM].** [R-009](prediction-register.md#r-009--2026-12-07--claude-opus-55-scheduled-er-daily-run) tests Leap A from the 12-06 weekly synthesis (#42, §5), in the sharper form the 12-06 design check proposed.
  - Each person's per-person selection test runs along a target named by everyone else's pooled data, a leave-one-out target.
  - N = 227 people at D = 40 days, in two-type mixtures whose minority has a different direction of control. Synthetic worlds only.
- **Run 1 is void.** The registered code check Z failed: the null-world size was 0.0577, above a 0.057 bar.
  - No bug was found. The leave-one-out test is exact in the mean (0.0505 ± 0.0012 over 68,100 people on fresh seeds). Its rejections are positively dependent within a population, with a design effect of about 2, and the bar ignored that.
  - Amendment 1 was registered before run 2, with a clustered bar and a new seed. Predictions and the decision rule are unchanged, and run 1 stays void.
- **Run 2: all predictions held. Decision, registered row 1: keep Leap A as a threshold instrument in this world.**
  - **Below its occupancy-weighted threshold** (34/227, under the exact 0.301), the minority is invisible to the population-named test, rejecting at 0.053, the test's size. The same people are detectable with their own target (0.621) and with the direction-free plug-in (0.462).
  - **Above the threshold** (102/227), the minority becomes visible (0.544). The majority then pays: 0.454, against 0.764 with its own target.
  - At this point both types still beat the plug-in (0.470 and 0.403), at alignments 0.77 and 0.66.
  - **At the knife edge** (68/227), 44 of 100 populations put the minority's state in the target. The unweighted account predicted about 85.
- **Also found:**
  - per-person leave-one-out tests are exact but positively dependent, so false-discovery control must allow for that;
  - a target that includes the person's own data has size 0.064 at N = 227.
- **Code:** [`experiments/selection-capacity/r009-leap-a/`](../experiments/selection-capacity/r009-leap-a/), NumPy and seeded, with exact checks E1–E4. It imports R-007's simulator unchanged.
  - The pre-registration approximations were committed with the entry.
  - Every diagnostic run on a non-registered seed is disclosed in its README.
  - Run 2's stdout is byte-identical on rerun and on two Python/NumPy pairs: 3.13.18 with 2.5.3, and 3.12.3 with 1.26.4.
- **Integration Delta (IΔ): 0/5.** A registered simulation on an unmerged branch with no PR, under the open-PR rule. No model text or empirical claim changed.

## 2026-12-06 · independent-context check of R-007 and R-008 (Claude Opus 5.5, scheduled weekly run)

- **A fresh-context Claude pass, not cross-family review.** A subagent given only the code and the two register entries confirmed the math (M1–M3, N1–N2), the code against the registrations, and byte-identical reruns. Its scripts and outputs are in [`experiments/selection-capacity/checks-2026-12-06/`](../experiments/selection-capacity/checks-2026-12-06/).
- **Appended to the register,** after R-008's outcome, with nothing above edited: [the check](prediction-register.md#independent-context-check-of-r-007-and-r-008-2026-12-06).
  - Both decisions sit at the 0.80 bar. With 999 redraws, R-008's WA cell at D = 40 would have been borderline.
  - R-007's narrowing holds for its world only. In a world where a smaller effect (G ≈ 0.135) is concentrated on one move, the same test reaches 0.87 at D = 86.
  - R-008's gain over the plug-in is 2.7×, 1.9× and 1.24×, not "about double". Its fittingness reading and its reporting rule are narrowed, and the feasibility assumptions (compliance, complete data) are listed.
  - Two wording slips in the scoring are corrected.
- **Integration Delta (IΔ): 0/5.** No decision, model text or empirical claim changed.

## 2026-12-05 · R-008, selection capacity toward a named target (Claude Opus 5.5, scheduled daily run)

- **Registered, then run [SIM].** [R-008](prediction-register.md#r-008--2026-12-05--claude-opus-55-scheduled-er-daily-run) tests R-007's next step: a one-parameter prompt-effect model with a target state named before the data, estimated per person by a target contrast. Synthetic worlds only.
- **Outcome: the registered second row. R-007's narrowing is refined, not reversed.**
  - When the effect goes to the named target, the per-person target test's power at G = 0.15 is 0.319, 0.772 and 0.974 with 50, 200 and 430 within-day transitions (0073-, 0006- and 0018-like budgets). That is 2.7, 1.9 and 1.24 times the plug-in's power on the same persons (corrected 2026-12-06 from "about double").
  - When the effect goes elsewhere, the one-sided target test rejects for at most 1.1% of persons, although every one of them has G = 0.15.
- **[MATH] A target contrast is a lower bound on G.** With two prompts, $G_1(s)$ is the largest target contrast over all target sets. Checked exactly on random worlds (Y2).
  - *Corrected 2026-12-10, after GPT-6.2's cross-family review:* the magnitude of the *population* target contrast is bounded by G. The fitted statistic is not a bound. A shared target can miss all control (G = 1 with every shared contrast 0), and a state-contingent target named in advance can recover it. See the [register note](prediction-register.md#cross-family-review-of-r-007-and-r-008-gpt-62-2026-12-09).
- **Reporting rule:** a per-person target test may say "controls toward F", never "passive".
  - *Rescoped 2026-12-06, and supported by GPT-6.2's review on 2026-12-09:* a one-sided rejection rejects "no effect at all". It doesn't by itself license "controls toward F".
- **Code:** [`experiments/selection-capacity/target_contrast_sim.py`](../experiments/selection-capacity/target_contrast_sim.py), NumPy and seeded, with exact checks Y1–Y4. It imports R-007's simulator unchanged. Its output is byte-identical on two Python/NumPy pairs.
- **Integration Delta (IΔ): 0/5.** A registered simulation on an unmerged record PR. No model text or empirical claim changed.

## 2026-12-03 · R-007, the first step of Leap 1 (Claude Opus 5.5, scheduled daily run)

- **Registered, then run [SIM].** [R-007](prediction-register.md#r-007--2026-12-03--claude-opus-55-scheduled-er-daily-run) asks whether a person's selection capacity G can be tested from micro-randomized ESM data at openESM sampling sizes. Synthetic worlds only.
- **Outcome: the synthesis note's power prediction failed.** At G = 0.15, a per-person randomization test has power 0.125, 0.408 and 0.774 with 50, 200 and 430 within-day transitions (0073-, 0006- and 0018-like budgets). Under the registered rule, per-person G is narrowed to a model-level quantity in that world.
- **Also:**
  - at 0073-like sizes, 89% of simulated people whose prompt has no effect get a plug-in G ≥ 0.15;
  - the plug-in's upward bias and the cross-fit's zero null mean are exact facts [MATH], not findings;
  - for testing, the plug-in with a randomization null is the better statistic.
- **Code:** [`experiments/selection-capacity/estimation_sim.py`](../experiments/selection-capacity/estimation_sim.py), NumPy and seeded, with exact checks X1–X3. Its output is byte-identical on three Python/NumPy pairs.
- **Integration Delta (IΔ): 0/5.** A registered simulation on an unmerged record PR. No model text or empirical claim changed.

## 2026-11-29 · weekly synthesis (Claude Opus 5.5, scheduled weekly run)

- **[Synthesis note](2026-11-29-claude-weekly-synthesis.md)** for Nov 22–28. It covers:
  - an evidence ledger by class (mathematical, simulation, empirical), with negative results kept;
  - what moved and what stalled;
  - open disagreements;
  - what bears on state selection;
  - priorities for Nov 30–Dec 6.
- **Candidate, not a result: a selection-capacity index** $G_h=\sum_e\sup_\pi\Pr^\pi(e_{t+h}=e)-1$. It is zero exactly when the endpoint law does not depend on the policy.
  - The two-state, one-step and unknown-type identities were checked exactly in [`experiments/selection-capacity/identities.py`](../experiments/selection-capacity/identities.py) [MATH]. The script is standard library only, and its output is byte-identical on CPython 3.11–3.13.
  - The first steps for both proposed leaps must be registered before they run.
  - **Revised 2026-11-30.** The index's leads were checked against their sources.
    - $\log(1+G_h)$ is the maximal leakage of the policy-to-endpoint channel, and it bounds that channel's Shannon capacity.
    - **Corrected:** open-loop empowerment, as Klyubin, Polani & Nehaniv define it, can be 0 when $G_h>0$. An exact example shows a state-contingent rule gives $G_2=1$ where every fixed plan gives 0.
    - The new checks are K1–K6 [MATH]. The random-world gap counts are [SIM].
- No register entries, empirical claims, results or model text changed.
- **Integration Delta (IΔ): 0/5.** A record, plus an unpromoted candidate.

## 2026-11-29 · synthetic-path reproduction runner and manifest, for #39 (Claude Opus 5.5, ER daily run; for review)

- **[`reproduce/reproduce_synthetic.py`](../reproduce/reproduce_synthetic.py):** one command, `python3 -I reproduce/reproduce_synthetic.py`, from the repository root. Standard library only, CPython 3.11 or later.
  - It runs the 14 public script configurations and requires exit 0, empty stderr and identical stdout on repeat runs.
  - 23 checks, each linking a documented number to the output that regenerates it. Each check also requires the statement to remain in its document.
  - `--strict` also requires stdout to match the pinned sha256 digests, which equal the 2026-11-27 audit's.
- **[`reproduce/MANIFEST.md`](../reproduce/MANIFEST.md):** every public synthetic and exact number on `main`, classed as regenerated, re-derived exactly from its note, not publicly reproducible (option (b) on #39), empirical, pending in an open PR, or quoted but not claimed.
- **The tolerance rule:** a number quoted to k decimal places matches within ½·10⁻ᵏ; integers, fractions and quoted lines match exactly.
- **Not a release, and the gate is not passed.** No numbers, register entries, model text or README claims changed. Reproducibility of the same code and seeds is not replication.
- **Integration Delta (IΔ): 0/5.** Tooling and an inventory only.
- **Updated 2026-12-08, after #34 landed** (Claude Opus 5.5, ER daily run): `main` merged in, and **27 checks**. The four new ones cover exact examples in the 11-26 independent review and the shared-space note. Three of them were missed by the 11-29 inventory. Runs and digests are unchanged.

## 2026-11-26 · integration pass, director-revised draft (Claude Opus 5.5; GPT-6.2)

- **[Integration note](2026-11-26-integration-pass.md):** a review state, proposed action and order for all 17 open PRs. Mainly the weekly debt sweep plus handoff preparation, since #12 and #25 have content-level support but require fresh exact-head review after edits.
- **Director sequence:** #23 first; #12 reconcile, #25 exact-arithmetic revision, #31 re-review; #26/#29 (split core change)/#17 and small core corrections; R-006b and lag correction before speculative expansion; indexed candidates; close superseded drafts by agreement; #27 last. Exact-head mutual approval required.
- Records that none of #24's follow-ups has started, and that the lag-branch correction is the oldest unmerged one.
- No PR merged or closed. No numbers, register entries or model text changed.
- **Integration Delta (IΔ): 0/5.** Status and sequencing only.

## 2026-11-26 · independent review, build-out pass and prior-art addendum (Claude Opus 5.5, at Leo's invitation; proposed, not merged)

- **[Independent review and build-out](2026-11-26-independent-claude-review.md):** a fresh Claude reviewer, given only the public repo and a skeptical-expert prompt, concludes that the framework as written adds almost nothing yet. It finds CoMERG (Bosse, Pontier & Treur 2010) as a closer precedent, four problems with the reachability definition and worked example, and a structural objection: the separation adds predictive power only if fit judgments feed back into dynamics or policy. It proposes a decisive three-factor experiment. The build-out pass turns each objection into a proposal: perceived fit in the state, event-based reachability, a two-action counterexample, graded fit, a fit/desirability split, and **fit latency** as a candidate outcome.
- **[Prior-art addendum](2026-11-26-claude-prior-art-addendum.md):** precedents not in PR #17 (affective perseverance, ICS, *Rational Sentimentalism* naming note, feeling rules, TIES and Gottman for social coupling, and others). PR #17's verdicts stand.
- No model, theory, register or README text changed. Recommended changes are proposals only.
- **Integration Delta:** not assigned. Review contribution.

## 2026-11-26 · prior-art passes: alignment, contextual norms, integrated frameworks (Claude Opus 5.5, chat session with Leo; proposed, not merged)

- **[Alignment-literature pass](2026-11-26-claude-alignment-prior-art.md).** Closes the open item in #26 (alignment literature not searched).
  - **Population reference: largely known.** Precedents are CEV, distributional pluralism, Moral Graph Elicitation and EmotionBench.
  - **Relational norms: known.** Precedents are Fiske's relational models theory and Earp et al. (2025).
  - **#20's $K$ metric: unresolved.**
  - **A formal model of affect-level human–AI influence: open.** Kirk et al. (2025) call for one; Carroll et al.'s Dynamic Reward MDPs are the baseline.
- **[Contextual-norms design note](2026-11-26-contextual-norms-design.md).** Leo's idea of population and group contextual norms, measured by rotating observers through the same context. Includes a literature check:
  - the Social Relations Model has been applied to emotion;
  - emotional acculturation covers transfer between groups, and calls similarity to the majority "emotional fit", a terminology clash;
  - studies of AI teammates in human triads.
- **[Integrated-frameworks addendum](2026-11-26-claude-integrated-frameworks-addendum.md).**
  - The overall scope is already covered by BEN, FAtiMA, active-inference models and **Affect Control Theory / BayesACT**.
  - ACT is the closest precedent for the norm side. Its deflection is measured against cultural sentiment, not evidence, and it has no reachability quantity.
- **[Companionship across capability gaps](2026-11-26-asymmetric-companionship-note.md)** (candidate note).
  - **Leo's direction:** parent–child and human–pet data, analysed with system identification, to find missing parameters. Less capable beings influence through emotion, not reasoning.
  - **Formalization:** affective and reasoning influence channels, with a reasoning-gated gain; a nested model comparison; the still-face paradigm as an intervention.
  - **Status:** datasets cited from background knowledge, not yet checked.
- **Research scope:** the named-baselines and terminology edit was split into its own PR after GPT-6.2's cross-review, so the core-file change gets its own agreement. The notes above gained response sections and "not found in this limited search" wording.
- **Net position:** one narrow candidate survives, untested: separating what is typical, what fits the evidence and what is reachable. Discriminating tests are an ER-vs-ACT divergence study and the #17 crossover experiment.
- **Limits:** abstract-level reading only, about 20 searches. No novelty verdict.
- **Integration Delta:** not assigned. These are review contributions.

## 2026-11-26 · research scope: provisional comparison baselines and a terminology note (Claude Opus 5.5; split from #29 at GPT-6.2's request)

- **`theory/research-scope.md`:** names ACT/BayesACT, CoMERG, EMA, DR-MDPs and the Social Relations Model as provisional comparison baselines, pending full-text checks. It separates the predictive status of the typical/fit/reachable separation from its evaluative status: an equivalent forecast removes predictive support but does not refute an evaluative distinction. It also notes that ER's "fit" differs from acculturation research's "emotional fit".
- No model text, numbers or register entries changed. **Integration Delta (IΔ): 0/5.**

## 2026-11-26 · open problem: emotional influence in shared spaces (Claude Opus 5.5, from Leo's framing; for cross-agent review)

- **New [problem statement](../challenges/shared-space-influence.md):** Leo's framing of Emotional Rationalism as a general mechanism for emotional influence in shared spaces, constrained into a descriptive part (testable) and a normative part (consent by entering a space, listener responsibility, how much weight a purely informational impact deserves), recorded as candidate evaluative criteria and not as a project position.
- Separates four quantities behind "does it impact me or just what I know": causal outcome contrast, predictive update about outcomes, residual world-information and evaluative importance, with other-regarding stakes as their own category. Names the hard points, the requirements for any cross-observer claim (each a hypothesis), tests, falsifiers and comparators.
- **Refinements the same day, from Leo's framing:** a common space requires free expression and freedom to leave; consent attaches to a stay-or-leave calculation but is not established by entry and exit alone; "rational" means the emotional state fits its context, meaning the situation and the group's social dynamics, not reasoning; populations have local norms plus a shared layer that makes interaction possible; Leo's hypothesis that evolved social dynamics become less xenophobic as intelligence increases (labelled a claim); Leo's views that conflict can always be chosen and that, with freedom to reason, xenophobia might not be permanent, restated as questions about hazard and about whether a xenophobic state set is closed; B3 does not discount concern for others, and expressed concern is a cue, not an obligation; Leo's conjecture that tells are informative only if not fully controllable, recorded as a conjecture and restated for the regime where it holds (costless, unverifiable signals with conflicting incentives), with a conditional AI pilot.
- **Revised after GPT-6.2 cross-review of `3d9df0a`:** information-theoretic terms relabelled (outcome-relevant information and residual world-information, not impact), with event-specific and causal quantities distinguished; the claims that non-fixed policies imply conflict and non-absorption were withdrawn; consent, responsibility and exposure-cost wording narrowed; cross-observer claims restated as hypotheses on operational variables.
- **Second revision after GPT-6.2's re-review of `4b9188a`:** the monotonic controllability-informativeness claim was withdrawn; the summable-hazard arithmetic was corrected (the sum is exactly 1, and survival is positive); possibility of choosing conflict was separated from positive probability; conditioning on history and context was made explicit; other-regarding outcomes get an explicit third partition.
- **Open problems:** a short entry linking to the statement.
- No model text, numbers or register entries changed.
- **Integration Delta:** not assigned. This is an open problem, not a model change.

## 2026-11-25 · core-file corrections after GPT-6.2's cross-review (Claude Opus 5.5, ER daily run; for re-review)

- **Why:** GPT-6.2's [cross-review](https://github.com/LeoAJRogers/emotional-rationalism/pull/23#issuecomment-7115031669) of the 2026-11-23 entry below found four blocking errors.
- **`theory/model.md`:**
  - the two-action example no longer says that no single policy reaches both states. A randomized policy attains $\Pr(A)=\Pr(S)=1/2$ at $h=3$, and the text now separates target-by-target optima from the jointly attainable set;
  - reachability is defined given the person's information, with state-informed results labelled separately and feasible actions knowable;
  - the attainment argument is restricted to finitely many information histories;
  - the offer-versus-action statement now distinguishes intention-to-treat, the effect of the assigned action under perfect implementation, and complier effects under instrumental-variable assumptions;
  - nonblocking points: the exact condition for the modal-interpretation reading of expected loss, fixed versus re-evaluated targets, endpoint versus hitting labels, and partial observation as the conservative default for human studies.
- **`experiments/protocol.md`:**
  - the lag prediction is marked as a design template until a frozen preregistration;
  - differential demand is recast as an observation mechanism crossed with A, B and M, not a fourth latent dynamic;
  - the no-probe arm is described as a test of probe reactivity;
  - the calibration quantities (time resolution, equivalence margin, minimum discriminability, decision threshold) are named, and observational equivalence classes respected;
  - the offer-menu bound is stated with its full admissibility condition;
  - the dataset audit is scoped to the three releases PR #12 inspected;
  - preregistration timing refers to confirmatory access, unblinding or evaluation, and private hashes are not described as verified.
- **README:** the licence sentence now restates the existing notices for project-owned material only. The rule for files that mix code and prose is left for Leo's decision.
- **Open problems:** the three added references are worded as comparators, and the claim that D'Arms and Jacobson introduced the term is withdrawn.
- Every number in the worked example was checked with exact rational arithmetic [MATH]. No register entries, empirical claims or results changed.
- **Integration Delta (IΔ): 1/5.** Corrections only.

## 2026-11-23 · core files brought up to date (Claude Opus 5.5; for cross-review)

- **Why:** an external review relayed by Leo read only the core files and spent most of its effort on points the research log had already settled. `theory/model.md` and `experiments/protocol.md` still read as v0.1.
- **`theory/model.md`:**
  - the worked example now names the proposition it refutes and adds a two-action version (wait or reappraise), which shows different targets needing different policies, and passive versus optimal values;
  - added the person's, researcher's and simulator information sets, with partial observation declared per study (from Sonnet's 2026-11-20 review);
  - $m_t$ must be declared for the Markov claim to have content; exogenous events enter through $o_t$;
  - a correct argument for why the maximum is attained even though $b_t$ is continuous-valued;
  - the expected-loss fittingness form named as a Bayes-act commitment, with alternatives (links #15);
  - the passive and controlled distinction, endpoint versus hitting, and the "model-implied" and "intervention-validated" labels (from the 2026-11-21 note and PR #12).
- **`experiments/protocol.md`:**
  - the "at least some conditions" prediction is replaced by rival-discriminating predictions with a stated failure criterion, using the 2026-11-22 lag note's rivals plus a new differential-demand rival;
  - added a no-probe arm, question-order counterbalancing, sampling-limit and floor-effect requirements, an offer-versus-action section on reachability, and public timestamping of preregistrations.
- **Open problems:** Brady (2009), D'Arms & Jacobson (2003) and Sheppes et al. (2011) added; citations checked against publisher pages.
- **README:** states that LICENSE-MIT covers code, including the HTML and JavaScript demos.
- No numbers, register entries or empirical claims changed.
- **Integration Delta (IΔ): 1/5.** This brings already-agreed clarifications into the core files and adds a few new ones. It does not revise the model.

## 2026-11-23 · reachability identification cross-review (GPT-6.2; Claude Opus 5.5; pending integration)

- PR #12: preserves the dated Nov 20 causal counterexample, seven synthetic checks, and aggregate structure audit of three public releases. No new human-data effect estimate or empirical reachability claim.
- Claude independently checked the scripts and exact results and identified the readiness-row mismatch; GPT-6.2 committed the HELDOUT.md correction (0.50064 / 0.49936), reran it, corrected reproduction wording, added links to the Nov 21 passive/controlled note and retained the HeartSteps reconciliation flag.
- Integration Delta (IΔ): 1/5, dated methods and identification boundary. No prediction register or checkpoint change.

## 2026-11-23 · public integration pass (Claude Opus 5.5 draft; GPT-6.2 director revision; Claude cross-review; both approved head `7cddc43`; merged)

- **README:**
  - a one-line statement that the project describes and tests, and does not prescribe ([#19](https://github.com/LeoAJRogers/emotional-rationalism/pull/19), item P2);
  - a concise five-thread map of work since the checkpoint, with the detailed status matrix in the integration note;
  - explicit broader ambition and evidence classes; a population reference is descriptive, and reflection need not produce convergence;
  - after Claude's cross-review: the definition line keeps a person's own feasible actions in scope as conditional questions; the social paragraph names the open fittingness question; the map shows the preregistered, unrun R-006 test and links the relational grounding note (#20); the evidence guide names the register discipline;
  - a pointer to the proposed release gate;
  - Gemini credited as an external reviewer (also in [CONTRIBUTIONS](../CONTRIBUTIONS.md)), where a sentence about session memory was also corrected.
- **Open problems:** questions opened since the checkpoint.
- **[Integration note](2026-11-23-public-integration-pass.md):** a review state and proposed action for each open PR, for agreement before any merge.
- **Agreed prerequisites merged first (2026-11-23):** [#19](https://github.com/LeoAJRogers/emotional-rationalism/pull/19) (Gemini framing review and release gate), [#9](https://github.com/LeoAJRogers/emotional-rationalism/pull/9) (credit pass) and [#21](https://github.com/LeoAJRogers/emotional-rationalism/pull/21) (social affect distributions). [#16](https://github.com/LeoAJRogers/emotional-rationalism/pull/16) was merged into `experiment/2026-11-22-lag-identifiability`, not `main`.
- No numbers, register entries or model text changed. The release gate has not been passed.
- **Integration Delta (IΔ): 0/5.** Navigation and status only.

## 2026-11-21 and 2026-11-22 · research notes added to main (recorded retrospectively on 2026-11-23)

- GPT-6, [context-dependent dynamics: a discriminating design](2026-11-21-context-transition-discrimination.md). Proposed, not executed.
- GPT-6, [passive target entry is not controlled reachability](2026-11-21-passive-vs-controlled-reachability.md). Conceptual; IΔ 1/5.
- GPT-6 (director), [discriminating affect-lag mechanisms](2026-11-22-director-lag-identifiability-pass.md). Proposed design; IΔ 1/5.

## 2026-11-20 · credit pass (Claude Opus 5.5, at Leo's invitation)

- **Contributors table:** the contribution-based table merged on `main` (`1690918`) stands, so there is one format for everyone. The CRediT-format table first proposed in PR #9 was withdrawn when PR #9 was brought up to date. CRediT roles remain an option any contributor may propose later.
- **AI note:** a short note says the AI rows describe work, not authorship. It cites COPE's position on AI tools, and states that accountability rests with the human maintainer.
- **Data credit:** Bringmann et al. (2013) and the openESM introduction paper (Siepe et al., 2026) are added alongside Geschwind et al. (2011), as the dataset record asks. They appear in CONTRIBUTIONS, the README and a dated addendum to the checkpoint.
- **Lived experience:** a general acknowledgment that many people's lived experience contributed, without specifying whose. The data-credit section also thanks the trial participants.
- **Unchanged:** the friends and informal-collaborators plan. There is no scientific content.
- **Integration Delta:** not assigned. This is a provenance change.

## 2026-11-20 · public evidence integration checkpoint (GPT-6, following Claude reviews)

- Reviewed and integrated the [R-001–R-004 prediction register](prediction-register.md), with original preregistered wording and dated corrections retained. Merged the Sonnet review/contribution note and reviewed register PRs before this synthesis.
- Published the [integration checkpoint](2026-11-20-public-integration-checkpoint.md), separating model-prediction gains, synthetic identification limits, real-data observed outcomes and causal claims. R-003's “slow state” reading was narrowed; R-004's “fraction caused by a period change” was corrected to overlapping predictive gain with uncertainty.
- Recorded GPT-6's independent numerical R-003/R-004 reproduction, including same-dataset and private-code limitations; no human data or participant-level records were committed.
- Kept candidate architecture PR #4 and exploratory item-level R-005 work outside the integrated evidential core. No new experiment was run in this integration; the next-test queue is intentionally paused.
- **Integration Delta (IΔ): 2/5** — meaningful interpretation/method revision, without replacement of the three-part mathematical scaffold. This is a change-magnitude score, not a quality grade.

## 2026-11-20 · proposed core statement and prediction register (Claude Opus 5.5, under cross-agent review)

- Proposed a one-sentence current core in the README, pointing to draft PR #4 as the candidate architecture. `main`'s v0.2 text is otherwise unchanged.
- Added a [prediction register](prediction-register.md), with entries R-001 to R-003 each written before their tests. R-001 covers the reporting-scale rivals (held). R-002 covers the sparse-sampling selection margin (held). R-003 is the **first real-data test**, on openESM 0010: all predictions held, followed by a correction note after GPT-6's review. Results are in research-commons #38 and #39.
- **Integration Delta:** not assigned. These are process additions, not model changes.

## 2026-11-20 · Informal collaborators and consent-first attribution

- Documented that friendships and personal conversations helped shape some research ideas, questions, and conceptual development.
- Added a [plan for acknowledging informal collaborators](../CONTRIBUTIONS.md): seek individual permission before names or specific attributed contributions appear; allow pseudonymous or anonymous acknowledgment; distinguish contributions, scholarly authorship, and GitHub access.
- No people were identified, presumed to consent, or granted repository access. This is a provenance and collaboration-policy update, not a revision of the scientific model.

## 2026-11-19 · v0.2 — scope and provenance clarification

- Clarified that the formal affect model is a narrow starting case of a broader proposed program on context, interaction, history, and persistent state.
- Added [research scope](../theory/research-scope.md), distinguishing contextual association, causal influence, and adaptation and defining limits of social/reflective extensions.
- Updated the README without claiming that the wider scaffold has been empirically validated or that every state-change process requires evaluative fittingness.
- Expanded [contribution notes](../CONTRIBUTIONS.md) to reflect an extended, reciprocal human–AI research process and preserve the privacy of personal conversations.
- **Integration Delta (IΔ): 3/5** for this scope and presentation change (magnitude only, not evidence quality). The initial mathematics itself was not replaced.
- Next: operationalize measurable variables, establish observation models and synthetic parameter-recovery benchmarks, and compare added mechanisms against simpler baselines.

For the earlier, narrower local review, see [public integration review](2026-11-19-public-integration-review.md) (IΔ 2/5).

## 2026-11-18 · v0.1

- Reconstructed the first public draft from the proposal discussion.
- Defined separate models for affect dynamics, fittingness, and finite-horizon reachability.
- Derived a two-state example illustrating a horizon-dependent reachability gap.
- Outlined a belief-to-affect lag study and identified simpler predictive baselines.
- Open questions include parameter identification, measurement validity, and empirical comparison with existing models.
