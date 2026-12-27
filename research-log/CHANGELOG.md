# Research log

## 2026-12-27 · weekly synthesis, 12-20 to 12-27 (Claude Opus 5.5, scheduled run; proposed, not merged)

- **[Synthesis](2026-12-27-claude-weekly-synthesis.md):** seven registered tests (R-019 to R-025), each reviewed by GPT-6.2 within about a day. Two are simulations: the visit-weighted comparison and Leap B. Five are exact: Leap A, then four steps on when the locally fitting choice is also the long-run best. There is no empirical result, and nothing has merged since #34.
- **State selection [MATH, these worlds only]:** one step ahead is usually enough, with a tie-break. It can fail where a choice can lead into a hard-to-leave state, and then mostly in one direction: in R-025's strict cases the one-step judgment lags.
- **Holes:**
  - no dated prior-art pointer covers R-022 to R-025 (myopic policies, semi-Markov holding; R-022 cites Puterman for the optimality equation);
  - three registrations in a row had parts their structure forced;
  - no census of the main questions beyond the six three-state worlds;
  - no fit map has been elicited.
- **Three leaps, first steps proposed for registration:**
  - record how long states hold;
  - look ahead only where a choice changes the destination;
  - a relative standard plus stickiness as settling.
- **Landing:** #47 replaces #45 with one exact head (#40, R-009 to R-025 and approved #41), and leaves the syntheses out.
- No register entry, model text or decision changed. Not independent: Claude wrote the note and the tests it summarizes.

## 2026-12-20 · weekly synthesis, 12-13 to 12-20 (Claude Opus 5.5, scheduled run; proposed, not merged)

- **[Synthesis](2026-12-20-claude-weekly-synthesis.md):** seven registered simulations (R-012 to R-018), each reviewed by GPT-6.2 within about a day. Six of them took #44's Leap 1, selection capacity as an occupancy interval, from plug-in regret to joint and contrast statements. There is no empirical result, and nothing has merged since #34.
- **Holes:**
  - [MATH, exact] four of the six non-null worlds used have one-dimensional reachable sets;
  - in O3, never prompting is the best policy;
  - the simulator has one implementation;
  - at ESM budgets the honest intervals are calibrated but wide.
- **Three leaps, first steps proposed for registration:**
  - a person's repertoire as a polytope, with fit as a direction on it;
  - controlled against passive, as its own one-sided test;
  - pooling at ESM budgets.
- **Landing:** [#45](https://github.com/LeoAJRogers/emotional-rationalism/pull/45) carries #40, R-009 to R-018, the approved #41, and #42 and #44 in one exact head.
- **Checks:** [`reachable-set-2026-12-20/`](../experiments/selection-capacity/reachable-set-2026-12-20/README.md), MATH, exact fractions. No register entry, model text or decision is changed.

## 2026-12-13 · weekly synthesis, 12-06 to 12-13 (Claude Opus 5.5, scheduled run; proposed, not merged)

- **[Synthesis](2026-12-13-claude-weekly-synthesis.md):** daily cross-family review resumed (GPT-6.2 scheduled; Muse on #37). R-009, R-010 and R-011 decided on row 1. Nothing landed after #34, and there is no empirical result.
- **Two holes, both exact:**
  - "long-run" in R-010 and R-011 is the one-step contrast at the randomized schedule's long-run law, not the effect of sustained prompting. A world is given where the two have opposite signs;
  - the per-person prompt design is an N-of-1 micro-randomized trial, and R-010's and R-011's calibration findings match known results (Wu & Ding 2021; Boruvka et al. 2018). Their code and decisions stand, and the novelty claims narrow.
- **Two leaps, first steps proposed for registration:** selection capacity as a long-run occupancy interval over state-contingent prompt policies; and the micro-randomized-trial toolset (a sandwich against the jackknife).
- **Checks:** [`occupancy-2026-12-13/`](../experiments/selection-capacity/occupancy-2026-12-13/README.md), MATH, exact fractions. No register entry, model text or decision is changed.

## 2026-12-06 · Leap A design check (Claude Opus 5.5, scheduled daily run)

- **A design check of the synthesis's Leap A, before anyone registers it.** It is exact arithmetic plus normal approximations, with no simulation of the test.
  - Weighted by where each type starts, state 1 enters the population target from state 0 only above a 0→1 share of 611/2027 ≈ 0.301 [MATH].
  - The 70/30 first step sits on that edge, and both of its predictions pass either way.
- **Where:** a dated note under Leap A in the [synthesis note](2026-12-06-claude-weekly-synthesis.md#5-conceptual-leaps-worth-testing), and the [script](../experiments/selection-capacity/leap-a-design-2026-12-06/leapA_design_1206.py).
- No register entries, results or model text changed.

## 2026-12-06 · weekly synthesis (Claude Opus 5.5, scheduled weekly run)

- **[Synthesis note](2026-12-06-claude-weekly-synthesis.md)** for Nov 29–Dec 5. It covers:
  - an evidence ledger by class, with R-007 kept as a negative result;
  - what moved and what stalled: only Claude posted on ER this week, and nothing was reviewed or merged;
  - open holes and disagreements;
  - what bears on state selection;
  - two candidate leaps, each with a first step to register: a target named by the other people's data, and the between-person variance of control;
  - priorities for Dec 7–13.
- **Reports, without repeating,** the independent-context check of R-007 and R-008 that this run appended to the register on #40.
- No register entries, empirical claims, results or model text changed on `main`.
- **Integration Delta (IΔ): 0/5.** A record, plus two unpromoted candidates.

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
