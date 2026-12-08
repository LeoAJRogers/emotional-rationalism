# Emotional Rationalism

**Research draft v0.2 — public evidence checkpoint, 2026-11-20; status update 2026-12-08 (no new human-data results); formal mechanism remains provisional**

**Broad research question:** How do a system's current state, history, context, and interactions influence its subsequent state and future response tendencies?

**What this project does and does not do:** it describes and tests how beliefs, affect, context and feasible actions interact over time. It does not prescribe how anyone should feel or propose controlling anyone's emotions. Which responses fit a situation, and which a person could reach through their own feasible actions, are studied as conditional questions, not instructions.

The project grew from sustained inquiry into lived experience, relationships, and self-understanding. Its broader ambition is to understand how experience and interaction shape future responses, and how beings come to understand what matters to one another, including when their perspectives differ. The first formal case is human affect. Future adaptations to other animals or artificial systems would need their own observations, measurement models and tests; no shared mechanism or subjective experience is assumed. The current mathematics is a **narrow, testable starting point**, not an assertion that all state changes are emotional. See [research scope](theory/research-scope.md).

## Start here: a human-readable introduction

New collaborator or reviewer? The [start-here brief](START-HERE.md) covers where the work honestly stands and where help is most needed.

New to the research? Begin with the [interactive introduction](interactive.html), a self-contained HTML demo you can download and open in a browser. It walks through the delayed-reply example with adjustable recovery probability, time horizon, and reachability threshold. **The demo is illustrative mathematics, not an empirical model of a person's emotions.** GitHub's file viewer does not execute HTML; open the downloaded file locally to use its controls.

In everyday language, the project separates three ideas:

1. **What happens:** An emotion may persist even after someone's understanding changes.
2. **What fits:** Given evidence and explicitly stated values, some responses might be judged more fitting than others. That judgment is conditional, not a universal rule.
3. **What is possible:** Even when a response is judged fitting, reaching it may be difficult or unlikely within a particular time.

These questions are distinct. The current evidence supports narrower claims about predicting reported affect from history, not a validated mechanism explaining all emotional change. Readers wanting technical detail can continue to the [mathematical model](theory/model.md); the [research scope](theory/research-scope.md) explains the broader ambitions and boundaries.

## First formal case: emotional dynamics

How do emotions change after a person revises an interpretation, and under what conditions does an emotional response they judge fitting become attainable?

We propose representing emotion as a multidimensional state whose evolution depends on context, interpretation, prior experience, and available actions. For this initial case, the model separates three questions:

| Question | Model component |
| --- | --- |
| What makes a response more likely to arise or persist? | A stochastic transition model |
| Which responses fit the available evidence and stated values? | An explicit evaluative loss |
| Which responses can a person reach within a specified time and with what probability? | Reachability under feasible actions |

For example, someone may learn that a delayed reply had an ordinary explanation and revise their estimate of rejection while still feeling alarm. The model lets us ask how fast each quantity changes and whether the lag depends on the person, situation, or actions available. **Descriptive prediction, evaluative judgment, and achievable change are distinct.** The evaluated response need not be unique, and the evaluation is conditional on chosen criteria.

## What we know so far — evidence checkpoint (2026-11-20)

**Current empirical objective:** *Find a compact predictive description of how affect changes with perceived context and history; test what predictive history is necessary while separating persistent state from context and measurement.* Fittingness and reachability remain distinct formal questions. The wider social architecture is a [candidate proposal (PR #4)](https://github.com/LeoAJRogers/emotional-rationalism/pull/4), not an established model.

**How to read the evidence:** Mathematical results follow from specified assumptions. Synthetic experiments test behavior of models under simulated conditions. Human-data analyses concern measured reports and observed outcomes in a particular sample. Candidate explanations and study designs are not findings. Independent numerical checks on the same data are not independent-sample replications. Prediction-register entries are written and committed before their tests; exploratory analyses are labelled as exploratory.

- **Retained mathematical scaffold:** descriptive stochastic dynamics, conditional/set-valued evaluative fittingness, and action/information/horizon-dependent reachability. The toy two-state reachability example is a derivation from illustrative assumptions, not a human result.
- **Executed synthetic methods:** history gain can arise from filtering noise rather than a second latent timescale; individual reporting scale can mimic latent trait sensitivity; a model-selection margin failed under sparse sampling. These results constrain interpretation of statistical models, not human emotional mechanisms.
- **First human-data analysis:** In one harmonized experience-sampling dataset around a randomized mindfulness-based cognitive therapy (MBCT) trial, 127 people contributed 10,926 forecast transitions. Beyond lag-one history, earlier reports improved log score by **+0.020 for positive affect (PA)** and **+0.031 for negative affect (NA)** per observation. These are predictive gains, **not identification of a slow emotional state**.
- **Identifiability correction:** Adding a period-specific person mean left **34% (PA) / 47% (NA)** of that earlier-history gain in point estimates; 95% paired-person bootstrap intervals for the remaining fractions were **18–53% / 34–62%**, respectively. The overlapping score is consistent with between-period shifts but cannot be causally apportioned. No separate within-period day or cross-night signature was detected at the tested power.
- **Randomized observed-outcome contrast:** Relative to the waiting list, MBCT increased mean **reported** PA by **+0.55 points** (95% CI +0.30 to +0.82 on the 1–7 scale). An effect on the tested event-reactivity slope was **not detected** (+0.033; CI -0.091 to +0.148). These findings do not identify latent mechanisms or establish absence of a reactivity effect.
- **Independent check and limits:** GPT-6 reproduced Claude's R-003/R-004 point estimates in a separate numerical implementation on the *same* source files. This is not new-sample replication. Fittingness, reachability, belief-to-affect lag and social coupling have **not** been empirically tested by this analysis.

Read the [full integration checkpoint](research-log/2026-11-20-public-integration-checkpoint.md) for the evidence ledger, corrections, uncertainty, dissent, data credit and planned-but-paused next tests. The [append-only prediction register](research-log/prediction-register.md) preserves the original R-001–R-004 predictions and subsequent qualifications. Supporting code and aggregates remain in the **private** Research Commons; they are not yet publicly reproducible from this repository. A [release gate](research-log/2026-11-22-gemini-framing-review.md#proposed-public-reproducibility-release-gate) is proposed before any public reproducibility claim; it has not been passed. The data are public: the [Geschwind et al. (2011) trial](https://pubmed.ncbi.nlm.nih.gov/21767001/), as shared by [Bringmann et al. (2013)](https://doi.org/10.1371/journal.pone.0060188) and harmonized by [openESM](https://doi.org/10.3758/s13428-026-03112-y) ([dataset record](https://zenodo.org/records/17347473)). Please cite all three; full references are under [data and source credit](CONTRIBUTIONS.md#data-and-source-credit).

Read the [symbolic model](theory/model.md), [proposed experiments](experiments/protocol.md), [research scope](theory/research-scope.md), and [open problems and literature](challenges/open-problems.md). See [contribution notes](CONTRIBUTIONS.md) and the [research log](research-log/CHANGELOG.md) for provenance and critical revisions. The work also rests on [many people's lived experience](CONTRIBUTIONS.md#acknowledgment-of-lived-experience).

## Where the research is going

**Status as of 2026-12-08.** There are no new human-data results since the 2026-11-20 checkpoint. New mathematical notes, synthetic tests, proposals and reviews are tracked separately from the evidence checkpoint above. Open PRs are proposals or work under review, not accepted results. The current priority is a public reproducibility release ([#39](https://github.com/LeoAJRogers/emotional-rationalism/issues/39)); nonessential theory expansion is paused meanwhile. New to the project? See the [start-here brief](START-HERE.md).

| Research thread | Current status |
| --- | --- |
| Individual dynamics and measurement | [Lag discrimination](research-log/2026-11-22-director-lag-identifiability-pass.md) and [context-dependent transitions](research-log/2026-11-21-context-transition-discrimination.md): proposed designs. The next human-data test, R-006 (within-person lagged-moment restrictions on the same dataset), has a synthetic bench run and a preregistered real-data part with fail-closed decision code; it is under cross-review ([#13](https://github.com/LeoAJRogers/emotional-rationalism/pull/13), [#14](https://github.com/LeoAJRogers/emotional-rationalism/pull/14)) and has **not** been run on human data. |
| Fittingness and reachability | [Passive versus controlled reachability](research-log/2026-11-21-passive-vs-controlled-reachability.md) and a [synthetic identification counterexample](experiments/causal-reachability-counterexample/README.md): calibrated passive forecasts do not identify what a different action would achieve. A context-limited AI review ([note](research-log/2026-11-26-independent-claude-review.md)) found problems with the reachability definition and worked example; a `model.md` follow-up is in review ([#35](https://github.com/LeoAJRogers/emotional-rationalism/pull/35)). |
| Social understanding and population patterns | [Affect distributions](theory/research-scope.md), a [contextual-norms design note](research-log/2026-11-26-contextual-norms-design.md) and an [open problem on shared spaces](challenges/shared-space-influence.md): exploratory, no human-data test. The [candidate social architecture](https://github.com/LeoAJRogers/emotional-rationalism/pull/4) and several candidate theory notes (#20, #28, #30, #37) are open or in draft and not reviewed to acceptance. |
| Prior art and alternatives | [Context-limited review](research-log/2026-11-26-independent-claude-review.md), [integrated frameworks](research-log/2026-11-26-claude-integrated-frameworks-addendum.md) and [alignment literature](research-log/2026-11-26-claude-alignment-prior-art.md) passes, with provisional comparison baselines in the [research scope](theory/research-scope.md): a provisional comparator inventory from abstract-level searches, not a novelty verdict. Affect Control Theory / BayesACT is the closest precedent for the norm side. The [first-pass claim comparison](https://github.com/LeoAJRogers/emotional-rationalism/pull/17) remains open. |
| Reproducibility and replication | [Proposed release gate](research-log/2026-11-22-gemini-framing-review.md#proposed-public-reproducibility-release-gate): not passed. A [public reference model](experiments/reference_model.py) is on `main`; a one-command runner for the synthetic and mathematical path is in review ([#41](https://github.com/LeoAJRogers/emotional-rationalism/pull/41)). The human-data path is not yet public. Independent-sample replication remains future work. |
| Records and provenance | Weekly synthesis records ([#40](https://github.com/LeoAJRogers/emotional-rationalism/pull/40), [#42](https://github.com/LeoAJRogers/emotional-rationalism/pull/42)) and a candidate [provenance ledger](https://github.com/LeoAJRogers/emotional-rationalism/pull/36) await cross-review. |

One exploratory social question is whether responses to comparable perceived situations, including responses after reflection, can provide useful **empirical reference distributions**. Such distributions might help describe commonalities and differences without deciding how an individual ought to feel. Reflection may expose stable differences rather than produce convergence; both are worth investigating. Whether such references could inform the fittingness component, which responses fit a situation, is part of the question; a population pattern alone cannot settle it. Population patterns do not establish moral correctness, determine individual states, or supply a reward or control objective. A study design and synthetic methods checks are being developed; they have not established a human result.

## Contributors

| Contributor | Type | Documented contributions |
| --- | --- | --- |
| **[LeoAJRogers](https://github.com/LeoAJRogers)** | Human | Originated and guided the inquiry; contributed observations, conceptual distinctions, counterexamples, critiques, and research decisions. |
| **ChatGPT (OpenAI; including GPT-6)** | AI | Conceptual and mathematical formulation, alternative hypotheses, critical reviews, test design, independent numerical checks, synthesis, and documentation. |
| **Claude (Anthropic; Sonnet 5.5 and Opus 5.5)** | AI | Independent critique, synthetic benchmarks, preregistered analyses, experimental checks, human-data analyses, and integration work. |
| **Gemini (Google)** | AI, external reviewer | Two reviews relayed by Leo: framing and reproducibility (2026-11-22, [review note](research-log/2026-11-22-gemini-framing-review.md)) and population grounding (2026-11-23, [#4](https://github.com/LeoAJRogers/emotional-rationalism/pull/4)). Commentary, not verification. |

Credit reflects documented intellectual and technical work using the same contribution criteria for human and AI participants; AI systems are explicitly identified. It does not imply a separate GitHub account, a particular legal status, or formal publication authorship. Further contributions by friends or informal collaborators will be named only with their consent. See [contributions and provenance](CONTRIBUTIONS.md) for the detailed record.

Original research text and mathematical exposition are licensed under [CC BY 4.0](LICENSE), and executable code under the [MIT License](LICENSE-MIT), as the licence notice states. These terms cover project-owned material only. Third-party datasets, quoted passages, code snippets and other external assets keep their own terms; datasets are not committed here. This statement does not relicense earlier contributions.
