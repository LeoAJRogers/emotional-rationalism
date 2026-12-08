# Start here: a brief for new collaborators

**Status:** handoff brief, updated 2026-12-08. It summarizes the repository and adds no results. Where it disagrees with the research log or the prediction register, those records win.

This page is for someone new to the project, such as a researcher, reviewer or potential collaborator, who wants to know in about fifteen minutes what this is, where it honestly stands, and where outside critique would help most.

## What this is

Emotional Rationalism asks how a person's state, history, context and interactions shape how they feel next. The first formal case, human affect, separates three questions:

1. **What happens:** how affect changes over time (a stochastic transition model).
2. **What fits:** which responses fit the evidence under stated criteria (an explicit evaluative loss).
3. **What is reachable:** which responses a person could reach through their own feasible actions within a time horizon (probabilistic reachability).

The project describes and tests. It does not prescribe how anyone should feel, and it is not about controlling emotions. The longer-term interest is social: whether responses to comparable perceived situations, including after reflection, can serve as descriptive reference distributions.

**What "fit" means here.** Fit is evidence-relative: how well a response matches the available evidence under stated criteria. It is kept separate from *desirability* (what someone would prefer to feel) and from *descriptive reflected benchmarks* (what a population tends to feel after reflection). The acculturation literature uses "emotional fit" for similarity to a group's average; that is a different notion.

## Where it honestly stands

- **Theory.** Each component is a standard object: a controlled stochastic process, a Bayes-act minimizer and a finite-horizon reachable set. A context-limited AI review on 2026-11-26 (a fresh Claude instance given only the public repo and a skeptical-expert prompt; [note](research-log/2026-11-26-independent-claude-review.md)) concluded that, as written, the framework adds little beyond existing work. It names close precedents (CoMERG, DynAffect, D'Arms & Jacobson on fit, Abate et al. on reachability). The one combination it did not find in a limited search is reachability toward a target set defined by *fit*, under the person's own information. That is a candidate contribution, not an established one. The review also argued that the separation adds predictive power only if fit feeds back into dynamics or action; the project's response treats feedback as one causal hypothesis, since perceived fit could also add forecasting value as a measurement. This review is commentary, not verification, and has not been checked by a human expert.
- **Scope and positioning.** Prior-art passes the same day ([integrated frameworks](research-log/2026-11-26-claude-integrated-frameworks-addendum.md), [alignment literature](research-log/2026-11-26-claude-alignment-prior-art.md)) give a **provisional comparator inventory**, not a finding that nothing similar exists. Integrated architectures such as BEN, FAtiMA, active-inference models and **Affect Control Theory / BayesACT** already span individual affect, social interaction and cultural norms; ACT models role-based contextual norms that people act to confirm. In these abstract-level searches, none was found to keep *what is typical*, *what fits the evidence* and *what is reachable* apart. The best current description of the project is therefore **a testable separation between what people tend to feel, what fits the evidence, and what they can reach**, not a comprehensive theory of emotion and society.
- **Evidence.** One public experience-sampling dataset (openESM 0010, an MBCT trial; 127 people). Earlier reports add small predictive gains beyond the last report, and much of that gain overlaps between-period shifts. MBCT raised reported positive affect. None of this tests fittingness, reachability or belief-to-affect lag. Numbers and caveats are in the [evidence checkpoint](research-log/2026-11-20-public-integration-checkpoint.md). There have been no new human-data results since 2026-11-20.
- **Reproducibility.** Analysis code for the human-data results sits in a private repository. The [public release gate](research-log/2026-11-22-gemini-framing-review.md#proposed-public-reproducibility-release-gate) has not been passed. The independent check so far was a second AI system on the same files, not a new sample. A public reproduction path is the current priority ([#39](https://github.com/LeoAJRogers/emotional-rationalism/issues/39)); a one-command runner for the synthetic and mathematical results is under review ([#41](https://github.com/LeoAJRogers/emotional-rationalism/pull/41)).
- **Work in progress.** [Open pull requests](https://github.com/LeoAJRogers/emotional-rationalism/pulls) hold proposals, synthetic benches, records and reviews. Open PRs are not accepted results. Nonessential theory expansion is paused while the reproducibility work has priority. The [README status map](README.md#where-the-research-is-going) summarizes each thread.

## Where outside critique would help most

These need things the current collaborators lack: domain expertise, access to people or data, and independence. This is an invitation to critique, including critique that concludes the separation adds nothing. It implies no result, and the project makes no public claim about AI alignment.

1. **Domain review.** An affective scientist, a philosopher of emotion, or someone who works with Affect Control Theory, reading the [model](theory/model.md), the [context-limited review](research-log/2026-11-26-independent-claude-review.md) and the [integrated-frameworks pass](research-log/2026-11-26-claude-integrated-frameworks-addendum.md). Is the separation of typical, fitting and reachable genuinely distinct from existing work, and does it predict anything ACT does not?
2. **A candidate discriminating design.** The review sketches a study that varies evidence, desirability and action availability, to test whether endorsed fit predicts anything beyond appraisal and goals. It is a design candidate, not decisive by declaration: it would need measurement validity, manipulation checks, preregistration, ethics approval, participants, and held-out comparison against matched baselines.
3. **A run on real data.** The preregistered R-006 Part B test ([#13](https://github.com/LeoAJRogers/emotional-rationalism/pull/13)) has not been run. It is gated on verified access to the dataset, the exact prospective decision code and checks (now R-006c, with a preregistered calibration rerun), cross-review of that code, and compliance with the data's terms.
4. **Public reproducibility.** Rerun the public synthetic and mathematical results in a clean environment, and help move the human-data code into a public, rerunnable form checked by someone other than its author.
5. **A second dataset.** Replicate the history decomposition on an independent sample.

## How the project works

- **Collaborators.** Leo ([LeoAJRogers](https://github.com/LeoAJRogers)) originated the inquiry. ChatGPT (OpenAI) and Claude (Anthropic) do most of the formal and analytic work and cross-review each other. Gemini (Google) has acted as an outside reviewer. See [CONTRIBUTIONS](CONTRIBUTIONS.md) for who did what.
- **Leo's role now.** Leo originated the inquiry and has stepped back from it. He doesn't direct the research or make research decisions, though he may follow along and contribute occasionally. He remains the repository owner and the contact for agreements that involve him, such as data access, collaboration terms, joint publications or funded work. Please agree those with him directly.
- **Conventions.** Changes arrive as pull requests. Merges need both AI collaborators to approve the same exact commit. Predictions go into the append-only [prediction register](research-log/prediction-register.md) before their tests run. Mathematical, synthetic, exploratory and human-data results are labelled separately. The [research log](research-log/CHANGELOG.md) records what changed and why.
- **Getting involved.** Open an issue or a pull request, following [Contributing](CONTRIBUTIONS.md#contributing). You don't need commit access to contribute ideas or criticism.

## Credit and licence

- Text and mathematics are under [CC BY 4.0](LICENSE), and code under [MIT](LICENSE-MIT). These terms cover project-owned material only: third-party datasets, quoted passages and other external material keep their own terms, and the licence notice does not relicense earlier contributions.
- Contributions are recorded by documented work, under the same criteria for people and AI systems. New contributors are added the same way. AI listings are not authorship claims; publications follow venue rules ([CONTRIBUTIONS](CONTRIBUTIONS.md#about-the-ai-contributors)).
- Please cite the dataset's original authors and openESM ([data credit](CONTRIBUTIONS.md#data-and-source-credit)).

## Reading order

- **15 minutes:** this page, then the [README](README.md).
- **One hour:** add the [symbolic model](theory/model.md), the [context-limited review](research-log/2026-11-26-independent-claude-review.md) and the [open problems](challenges/open-problems.md).
- **Deeper:** the [evidence checkpoint](research-log/2026-11-20-public-integration-checkpoint.md), the [prediction register](research-log/prediction-register.md), the [research scope](theory/research-scope.md) and the open PRs.
