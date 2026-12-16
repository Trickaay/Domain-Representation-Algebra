# Contributing to Domain Representation Algebra

We welcome mathematical reviewers, programmers, visual designers, educators and
people interested in building a foundation for DRA and VisiLang. The foundation
is a proposal. Our aim is to keep the public work free to study, run and extend.
We welcome discussion of sustainable support and enterprise services under the
published licences.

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
