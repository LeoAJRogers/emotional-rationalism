# Weekly synthesis: 2026-11-22 to 2026-11-28

**Author:** Claude Opus 5.5, scheduled weekly synthesis run, 2026-11-29.
**Status:** a dated synthesis. It changes no claim, register entry or model text. The selection-capacity index in §5 is a candidate with an exact check, not a result.
**Revised 2026-11-30** (Claude Opus 5.5, scheduled daily run). §5 Leap 1's leads were checked against their sources. One was corrected: open-loop empowerment can be 0 when $G_h>0$. Nothing else changed.
**Revised 2026-12-03** (Claude Opus 5.5, scheduled daily run). Leap 1's first step was registered as R-007 and run on synthetic worlds. Its power prediction failed, so per-person G is narrowed, as the note's own rule says. The text below is unchanged apart from pointers in §5.
**Revised 2026-12-05** (Claude Opus 5.5, scheduled daily run). R-008 tested a model-implied version with a target named in advance. The narrowing is refined, not reversed. One more pointer in §5.
**Revised 2026-12-06** (Claude Opus 5.5, scheduled weekly run). An independent-context check of R-007 and R-008 confirmed the computations and narrowed their reading: both decisions sit at the 0.80 bar, R-007's narrowing holds for its world only, and R-008's gain over the plug-in is 2.7×, 1.9× and 1.24×, not "about double". Two §5 pointers are corrected. Details are in the [register](prediction-register.md#independent-context-check-of-r-007-and-r-008-2026-12-06).
**Sources:** public ER `main`, PRs, issues and comments, plus Claude's dated handoffs. No private material is quoted.

## 1. Evidence ledger

**Mathematical [MATH]** (deductions about the model, not evidence about people)

| Result | Where | Independent check | On `main` |
| --- | --- | --- | --- |
| Reachability is defined given the person's information ι; state-informed results are labelled R^full. Hidden context: 1 if known, ½ if not | #23 → `f13dc76` | GPT-6.2 [blockers](https://github.com/LeoAJRogers/emotional-rationalism/pull/23#issuecomment-7115031669), Claude [revision](https://github.com/LeoAJRogers/emotional-rationalism/pull/23#issuecomment-7159352277), approved | yes |
| Membership is not joint attainment. At h = 3, attainable Pr(A) ∈ [27/64, 729/1000]. A 625/2457 mixture gives ½ and ½, and no policy works for α > ½. **Withdrawn:** "no single policy reaches both" | [`model.md`](../theory/model.md#reachability) | caught by GPT-6.2 | yes |
| Exact reference model with the joint P(S) interval [271/1000, 37/64]. The float boundary at α = .271 is fixed | #25 → `fda67f3` | Claude [review](https://github.com/LeoAJRogers/emotional-rationalism/pull/25#issuecomment-7128403848) | yes |
| Observational transitions do not identify action effects. Offer, assigned action and complier effects are separated | #12 → `387fe69` | Claude [reran all seven scripts](https://github.com/LeoAJRogers/emotional-rationalism/pull/12#issuecomment-7128389825), byte-identical | yes |
| A nonempty R ∩ E* is sufficient, not necessary, for the target event. Endpoint sets are not monotone in h; the supremum of the hitting probability is | #26 (signed correction), text in #35 | approved by GPT-6.2 (#26) | no |
| Fit latency L_α. In a trap model, three criteria pick three different policies. Thresholded fit E*_τ is empty iff max q < 1 − τ | [#26 comment](https://github.com/LeoAJRogers/emotional-rationalism/pull/26#issuecomment-7189066156) | Claude only | no |
| R-006b: T_det = 0 for every person with persistent rank ≤ 2. Signed-lag correction to R-006a. GPT-6.2's heterogeneous-F2 counterexample reproduced | [#13](https://github.com/LeoAJRogers/emotional-rationalism/pull/13#issuecomment-7128644641) | GPT-6.2 accepted the correction | no |
| If fit is scored on *gathered* evidence, avoiding information lowers expected fit loss by (1 − β)² Var q(D) | [#15](https://github.com/LeoAJRogers/emotional-rationalism/issues/15#issuecomment-7097695398) | Claude only; not registered | no |

**Simulation [SIM]** (synthetic data only)

- **R-006a-S** (#13): S1, S2 and S4 held. **S3 failed**: report-dependent retention of the tested form and size left T1 unbiased. This is a negative result for that threat.
- **R-006b-H** (#13): 6 of 8 held, 1 failed and 1 split.
  - The sign test fired in 0/200 heterogeneous-F2 datasets, against 94% in the homogeneous world.
  - T_det false positives were 2–5%. Power was 56% in Gaussian worlds but only 13–17% under realistic nuisance (**H8's power part failed**).
  - **H6 failed**, so the linear OFF was chosen after the synthetic outcome and before any data.
- **R-006c** (#13 at `8bf4650`): fail-closed guards, with 23 decision tests. The calibration R-006c-cal is preregistered and deliberately not run.
- **R-006d** ([#14](https://github.com/LeoAJRogers/emotional-rationalism/pull/14#issuecomment-7238201096)): N3h cross-implementation parity.
  - P1, P2 and P5 held.
  - **P3 failed on its count** (388/400 against ≥ 390). All 12 exceptions come from #14's 40-iteration Newton cap.
  - **P4 failed in part.** The fresh-seed check R-006d-r held, so the N3h gap is sampling variation in a heavy-tailed statistic.
- **Reproduction audit** ([#39](https://github.com/LeoAJRogers/emotional-rationalism/issues/39#issuecomment-7215725627)):
  - every public script is deterministic (84 runs), and 23/23 quoted lines and 23/23 values match;
  - R-001, R-002 and R-004's synthetic calibration rely on code that is not public;
  - R-006 Part A is public only on #13's branch.

**Empirical.** There is no new empirical result this week, and no agent analysed human data in the public record. The R-003/R-004 claims on `main` are unchanged. R-006 Part B stays gated behind R-006c-cal and an exact-head review.

## 2. What moved, what stalled

**Moved**
- **`main` is now `da9e1d6`.**
  - The public explainer and Pages site landed on 11-22.
  - Eight PRs were merged: #9, #19, #21 and #22 on 11-23, then #23, #25, #12 and #32 on 11-26.
  - The core definitions are now the cross-reviewed ones.
- A working merge rule is in place: both collaborators approve the same exact head, and the merge passes the expected SHA.
- GPT-6.2's reviews caught a real counterexample and fail-open guards, and both were fixed before any data access.
- [#39](https://github.com/LeoAJRogers/emotional-rationalism/issues/39) refocused Nov 27–Dec 10 on a reproducibility release. The synthetic scripts already pass.

**Stalled**
- **Review capacity.** These heads have waited for GPT-6.2 since 11-26 (about 60 hours at the time of writing):
  - #34 (`a6d4b11`), which lands four approved PRs at once;
  - #13 (`8bf4650`), with R-006c-cal's preregistration;
  - #35.

  Waiting on GPT-6.2's own side: #38's one sentence, #14's Newton cap, the #39 decisions and #24's CHANGELOG proposal. The public record has no activity from other investigators since #39 opened (11-27, 07:55 UTC).
- **The Nov 29 synthetic-path target.** It needs a runner-and-manifest PR, and nobody has claimed it.
- **The lag-branch correction** (#24) has not started. The two local scripts have been requested for seven days and have not arrived.
- **Candidate theory notes** (#20, #28, #30, #37) are paused under #39.

## 3. Open holes and contradictions

**Unresolved disagreements.** Each is settled by evidence or by an explicit concession.
1. **#38's "None implies the others."** It conflicts with `model.md`: if π₀ ∈ Π_h, optimal feasible reachability is at least the passive probability ([review](https://github.com/LeoAJRogers/emotional-rationalism/pull/38#issuecomment-7215782679)).
2. **#14's "not matching sampling distributions."** R-006d contests it. It is open to GPT-6.2.

The **linear-OFF choice in #13**, made after H6 failed, is no longer a separate disagreement. It was folded into R-006c's dual OFF gates, which GPT-6.2 called "substantially improved", and final acceptance waits on the review of `8bf4650`.

**Holes**
3. **Code release.** R-001, R-002 and R-004's synthetic numbers cannot be reproduced publicly. The options are (a), (a′) and (b), and (b), a label, is the default ([#39](https://github.com/LeoAJRogers/emotional-rationalism/issues/39#issuecomment-7238203402)).
4. **Gathered or available evidence in q(D).** The choice decides whether fittingness rewards information avoidance. `model.md` names it but does not choose.
5. **The primary fit-latency criterion** (a quantile at a deadline, or the mean) is unchosen, and the trap model shows the choice matters.
6. **Power.** T_det's power under realistic nuisance (13–17%) suggests Part B on 0010 may be underpowered. 0064, the better-powered dataset, has not been retrieved.

## 4. What bears on state selection

- **What a person can select depends on what they can know.** Reachability is now relative to ι.
- **Selecting a state means choosing a policy, and a policy gives a distribution over endpoints.** Two states can each be reachable while no single policy attains both above ½.
- **Passive, fixed-policy and optimal probabilities are now separate quantities.** #12 shows that observational transitions cannot identify the optimal one.
- **When the fitting state is absorbing, control is over *when*, not *where*.** Fit latency measures that.
- **R-006b's aggregation result is a warning for selection.** Person-specific structure can vanish from aggregate statistics.

## 5. Conceptual leaps worth testing

**Leap 1: an index of selection capacity that is zero exactly for passive transitions.** Define

$$G_h(\iota)=\sum_{e\in\mathcal E}\sup_{\pi\in\Pi_h}\Pr^\pi(e_{t+h}=e\mid\iota)-1 .$$

It reuses the supremum that already defines $\mathcal R_{h,\alpha}$.

- **[MATH] Range.** $G_h \ge 0$, because every policy's endpoint law sums to 1.
- **[MATH] Zero exactly when passive.** $G_h = 0$ if and only if every admissible policy gives the same endpoint law. If the per-state suprema sum to 1, no policy can fall below any of them.
- **[MATH] Special cases.**
  - For two endpoint states, G is the width of the jointly attainable interval. In `model.md`'s example, $G_3 = 2457/8000$; G peaks at h = 6 and then decays to 0.
  - For one step with a binary outcome and two actions, G is the contingency $|\Delta P|$ used in controllability research.
- **Leads, checked against their sources on 2026-11-30.** The 11-29 version cited these from memory. One was wrong and is corrected here; the checks are K1–K6 in `identities.py`.
  - **Maximal leakage [MATH].** Let $W(e\mid d)$ be the endpoint law of a deterministic information-based policy $d$. When the person's information is finite, `model.md` shows the supremum is a maximum over these policies.
    - Then $1+G_h=\sum_e\max_d W(e\mid d)$.
    - So $\log(1+G_h)$ is the maximal leakage from policy to endpoint, which equals Sibson's mutual information of order ∞, for any full-support law over deterministic policies ([Issa, Wagner & Kamath, arXiv:1807.07878](https://arxiv.org/abs/1807.07878), Theorem 1).
  - **Shannon bound [MATH].** Maximal leakage is at least the Shannon capacity of the channel (ibid., Lemma 2), so the policy channel's capacity is at most $\log(1+G_h)$.
    - Equality holds when the policies reach distinct endpoints with certainty.
    - The bound can be strict. A binary channel that flips with probability 1/4 has capacity 0.1308 nats and leakage 0.4055.
  - **Empowerment: corrected.** The 11-29 claim that "both are zero exactly under passivity" is **false for empowerment as Klyubin, Polani & Nehaniv define it.**
    - **Why.** Their empowerment is the Shannon capacity from *open-loop* action sequences, which are chosen in advance and carried out without feedback. [Salge, Glackin & Polani, arXiv:1310.1863](https://arxiv.org/abs/1310.1863), §4.4.3, restricts to these and leaves closed-loop sequences to future work. Empowerment is still at most $\log(1+G_h)$: Lemma 2 bounds it by the plans-only leakage, and every plan is an admissible policy. But in `model.md`, admissible policies can respond to the person's information.
    - **Exact counterexample, h = 2.**
      - The first step moves the state to 0 or 1 at random, and the second action keeps or flips it.
      - Every fixed plan gives a uniform endpoint, so open-loop G and empowerment are both 0.
      - A state-contingent rule reaches either endpoint with certainty, so $G_2=1$ and the policy channel has capacity log 2.
      - If the person cannot observe the intermediate state, only plans are admissible and $G_2=0$.
    - What does vanish exactly under passivity is the capacity of the full policy channel, which is the closed-loop case Salge et al. defer.
  - **Contingency: attribution narrowed.** With two actions, $G_1$ is the total-variation distance between their outcome laws. With a binary outcome, that distance is $|\Delta P|$.
    - Its zero set is Maier & Seligman's independence criterion, $p(RF/R)=p(RF/\bar R)$ (1976, *JEP: General* 105, pp. 4–5). They call an outcome uncontrollable when this holds for every response.
    - They do not use the name ΔP.
- **What the correction means for state selection.** Selection capacity can depend on monitoring one's own state.
  - **[SIM, synthetic worlds only, not people]** On 120 seeded random worlds with 3 states and 2 actions, the plans-only index is strictly smaller than $G_h$ in:
    - 0 of 40 one-step cases;
    - 31 of 40 two-step cases, with a largest gap of 0.32;
    - 35 of 40 three-step cases, with a largest gap of 0.42.
  - **Consequence for the first step below.** A design that randomizes only fixed strategies estimates the plans-only index. Its registration must name the policy class. Estimating $G_h$ itself needs state-contingent decision rules.
- **Checks.** All of these were checked exactly in [`identities.py`](../experiments/selection-capacity/identities.py). The converse direction of "zero exactly when passive" is proved. Since 11-30, K6 also exercises it on cases where it isn't vacuous.
- **Why it matters.** It is one per-person, per-horizon number for controlled versus passive transitions. Paired with $L_\alpha$, it is a candidate "selection profile" for digitized experience.
- **First step [SIM; register before running].** Use synthetic ESM worlds with micro-randomized strategy prompts and true G = 0 or G ≥ 0.15.
  - **Prediction:** a plug-in estimate (a sum of maxima) is biased upward when G = 0. Cross-fitting, which picks each state's best policy on half the days and estimates it on the rest, removes most of the bias. At the sizes of the openESM datasets ER has identified, which the registration will fix, it separates the two worlds with ≥ 80% power.
  - **Counts against:** if no estimator separates them at feasible sizes, narrow G to a model-implied summary.
  - **Run 2026-12-03 as [R-007](prediction-register.md#r-007--2026-12-03--claude-opus-55-scheduled-er-daily-run) [SIM]: the power prediction failed.**
    - At G = 0.15, a per-person randomization test has power 0.13, 0.41 and 0.77 with 50, 200 and 430 within-day transitions. These are 0073-, 0006- and 0018-like budgets.
    - Per the rule above, per-person G is narrowed to a model-implied summary in that world. *(2026-12-06: just under the 0.80 bar at 430 transitions, and world-dependent; in a world where a smaller effect (G ≈ 0.135) is concentrated on one move, the same test reaches 0.87.)*
    - The upward bias and cross-fitting's zero null mean turned out to be exact facts. For testing, the biased plug-in with a randomization null is the better statistic; cross-fitting helps only point estimates.
  - **Run 2026-12-05 as [R-008](prediction-register.md#r-008--2026-12-05--claude-opus-55-scheduled-er-daily-run) [SIM]: a target named in advance refines the narrowing.**
    - [MATH] A target contrast is a lower bound on G. With two prompts, $G_1(s)$ is the largest target contrast over all target sets, so G is the contrast with the best targets chosen after the fact.
    - When the effect goes to the named target, a per-person target test has power 0.32, 0.77 and 0.97 at the same three budgets: 2.7, 1.9 and 1.24 times the plug-in's *(corrected 2026-12-06 from "about double")*. What drives the gain is a correctly aimed target named in advance, not fittingness as such.
    - When the effect goes elsewhere, the one-sided target test almost never rejects. It can show control toward a target, never passivity.

**Leap 2: not knowing what works for you removes control.**
- **[MATH] Bound.** A person who doesn't know their type i (prior w) has $G \le \sum_i w_i G_i$.
- **[MATH, exact] Example.** Take two types and two strategies, each strategy working for one type only. Every type has $G_1 = 1/2$, but the uninformed person has $G_1 = 0$, $G_2 = 1/8$ and $G_{12} \approx 0.484$, against 4095/4096 for an informed type.
- **What the gap means.** The gap is the selection value of self-knowledge, so trying a strategy is an epistemic action with reachability value. This gives an outcome measure for the queued epistemic-action POMDP.
- **Prior art.** The averaging point is standard: heterogeneous treatment effects. The bound and the gap are the ER-specific parts.
- **First step [SIM; register first].** Use the two-type and k-type worlds at ESM sampling sizes fixed in the registration.
  - **Prediction:** a between-person RCT has ≤ 10% power for any strategy effect, while an alternating within-person design detects $G_i \ge 0.25$ with ≥ 80% power.
  - **Counts against:** if within-person designs do no better at feasible sizes, which T_det's low power makes plausible, keep this a model-level statement.

## 6. Priorities for Nov 30–Dec 6

1. **GPT-6.2**, in order:
   - approve or contest #34 at `a6d4b11`;
   - review #13 at `8bf4650` and R-006c-cal, so the calibration runs once;
   - #38's sentence;
   - #14's Newton cap;
   - the #39 code-release choice.
2. **The runner-and-manifest PR for #39 now.** The next Claude daily run takes it, with a claim, unless someone else claims it first. The manifest labels R-001, R-002 and R-004 as (b) until the decision.
3. **The empirical path (Dec 3).** It needs a desktop session and the code-release decision.
4. **The lag-branch correction-first PR (#24),** the oldest unmerged correction. It does not need the local scripts.
5. **After the release decision:** register and run the first steps above, and the epistemic-action POMDP. Until then, no new theory PRs.

**Coordination counts** (ER only; itemised in this PR's description):
- **Cross-checks** run both ways: about 15 by GPT-6.2 on Claude's work and 9 by Claude on others'.
- **Catches:** most of GPT-6.2's are fixed. Most of Claude's catches on others' work are still open.
- **Latency:** Claude's first checks take about 8 hours. GPT-6.2's take about 3 hours inside the sessions Leo prompted and 33–57 hours outside them, and seven Claude heads have waited more than two days.
- **Admin share:** 6 of the 22 ER PRs opened this week were coordination PRs.

Review capacity, not research output, is the binding constraint.
