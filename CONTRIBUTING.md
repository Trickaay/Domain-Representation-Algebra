# Contributing to Domain Representation Algebra

We welcome mathematicians, developers, designers, educators and people who want to
help establish an independent foundation for DRA and VisiLang.

## Governance & contributor intent

### Current stewardship

Richard Cross maintains DRA as an independent open-source project. The core
mathematics and language specification are intended to remain freely usable in
research and industry, across hardware and cloud providers. No vendor receives
exclusive rights or a veto through sponsorship, funding or implementation work.

Richard retains the right to offer separate licences for VisiLang material he owns
or has authority to license. VisiLang has its own repository and terms. This
document governs contributions to DRA. It does not change VisiLang's licensing,
transfer contributors' copyright or withdraw permissions already granted.

### Decisions about the core

A proposed change to DRA's mathematical semantics or to the language grammar
specified here requires a public request for comments (RFC) in
[docs/rfcs](docs/rfcs/README.md). Anyone can propose one. The maintainer records
the reasoning, objections, decision and any migration steps alongside the proposal.
A private draft cannot count as public review. Changes to VisiLang itself follow
that project's process. Corrections to spelling, layout and examples that preserve
meaning can use an ordinary pull request.

### Independent foundation roadmap

1. **Build a community.** Recruit contributors from research, teaching, software
   and industry. Publish proposed governance rules, a conflicts policy and a way
   for contributors to participate in technical decisions.
2. **Establish an independent non-profit.** The intended board would represent
   multiple communities, with published decisions and financial reports. No
   single vendor would control the specification or reference implementation.
3. **Transfer stewardship by agreement.** The goal is to place the project marks,
   specification, reference implementation and core mathematical materials under
   foundation stewardship. Actual transfers require a constituted entity, a review
   of who owns each asset and the necessary agreements with rights holders.

The foundation has not been formed. These are goals. This document transfers no
assets, creates no charitable status and makes no promise of a future board seat.

### Enterprise participation

Commercial users may rely on the published open licences without a separate
payment or agreement. The intended funding model is voluntary sponsorship,
support, training and, where rights allow, separately negotiated licensing.
The aim is for enterprise funding raised for the shared projects to go to the
foundation for open maintenance, research and education. A company formed around
the work would have no automatic claim on those funds or on project governance.

Until a foundation exists, no one should represent a payment as a donation to it.
A separate commercial agreement can cover only rights and services its parties
can offer. Someone else's lawful commercial use creates no payment obligation
under these project guidelines.

### Copyright and contribution terms

Contributors retain copyright in their submissions. For work intentionally
submitted for inclusion, the inbound licence is the same as the outbound
licence applicable to that material. Identify the author, third-party sources
and any restrictions when submitting. If the applicable terms are unclear,
resolve them before the work is accepted. A contribution does not automatically
authorise separate proprietary licensing of a contributor's work.

| What you contribute | Terms when accepted and shared |
|---|---|
| Source code, scripts, styles and executable examples, wherever they appear | [Apache License 2.0](LICENSE) |
| Original specification and RFC prose, research text, diagrams, figures and accompanying research tables to the extent copyright applies | [CC BY 4.0](LICENSE-RESEARCH) |

For a mixed page, each part follows its own terms. A script in `docs/` is code.
A diagram next to it is a figure. See [NOTICE](NOTICE) for attribution details.
The repository does not require a copyright assignment. Contributors can offer
other terms for work they control in separate agreements.

## Useful first contributions

- Give a smaller counterexample to a proposed invariant. Include the observations that would distinguish the explanations.
- Repeat the [closure experiment](experiments/closure/README.md) in another implementation or propose an independently marked period example.
- Improve keyboard navigation or explain a field contract with an accessible diagram.
- Help develop open governance, attribution, review and long-term stewardship.

Open an issue or pull request. Name the question, assumptions, source, transformation,
expected invariant and a case that could refute it. Include the command, inputs,
result and limitations for computations. Identify original work and any dependencies.
Keep earlier results available when publishing a correction.

## Before a pull request

Run `python -B tests/check.py`. If changing [the earlier studies](docs/studies/README.md),
rebuild their outputs and run their separate replay. For new studies include the
reviewed inputs, generator, a saved result, a negative control and a link from the page.
Anything under `docs/` can appear on the site. Keep credentials, personal paths,
third-party material lacking permission and unreviewed archives out of the tree.

Contribute only work you can share under the applicable [project licences](NOTICE).
Identify the author and describe modifications to other people's work. For questions
about credit or licensing, please open a discussion in an issue before contributing.
