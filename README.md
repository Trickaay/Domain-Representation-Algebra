# Domain Representation Algebra

**Richard Cross · Cross Dynamics · Research edition 0.1**

[What’s in 0.1.0](RELEASE_NOTES.md) · [Cite this work](CITATION.cff) · [Contribute](CONTRIBUTING.md)

**Domain Representation Algebra (DRA) is a way of working out which facts about a system survive when you change how it’s represented — and which quietly disappear.** It gives you a small algebra, a field contract that fixes what each symbol means, and a set of reproducible experiments for asking that question precisely — no VisiLang install required.

Here is the whole idea in one example. Three probes read **(−1, 0, 0)**. Move each one up a step. Now they read **(0, 1, 1)**. Both records have exactly the same cyclic differences.

```text
    ⎡  0   1  −1 ⎤       ⎡ a ⎤       ⎡ b − c ⎤
A = ⎢ −1   0   1 ⎥   x = ⎢ b ⎥   d = ⎢ c − a ⎥ = A x
    ⎣  1  −1   0 ⎦       ⎣ c ⎦       ⎣ a − b ⎦
```

**Which relationships survive a change of representation, and what must the observer measure to recover what was lost?**

[Explore all 27 inputs](https://trickaay.github.io/Domain-Representation-Algebra/) · [Read the derivation](docs/README.md) · [Inspect the ternary field contract](contracts/ternary-fields/TVA_TERNARY_FIELD_CONTRACT_v0_1.md)

The matrix records relative steps. A common displacement disappears. Over the integers, retaining the total recovers the readings. Modulo three that total loses the very information we need. A calibrated third reading works in both cases.

The **ternary field contract** gives each symbol a meaning, mapping version, scope and origin. The zero in a calibration field can mean “at baseline”. A zero difference means two readings agree. A missing measurement has neither meaning. The same symbols in a different field require their own rules.

## Read with STICKS

Open the [interactive reader](docs/sticks/index.html) from an extracted copy. Choose **Your turn** to predict what changes when all three probes move, or search for a question such as “What is a polynomial?” Scroll the paper and switch between plain English and mathematical detail. The [printable guide](docs/sticks/STICKS-DRA-Guide.pdf) covers the demonstration, visitor questions and all 81 pages. The [technical notes](docs/sticks/README.md) list the sources and checks.

Start with [Four wave channels and the limits of transport](research/wave-transport/output/pdf/Wave-Transport.pdf) (33 pages). Two tables have 256 entries. What could tell us whether they describe the same thing? Pages 2, 9 and 12 explain why reconstructing an input, computing four summaries and ruling out a match need different measurements. [Radial currents and their phase lifts](research/wave-transport/output/pdf/Ring-Transport.pdf) and [Lifted paths, harmonics and resonance](research/wave-transport/output/pdf/Fibre-Transport.pdf) follow the phase information through further models. The examples are synthetic and the manuscripts are research preprints.

## Where this leads

Domain Representation Algebra (DRA) brings together the COGA, STGA, TVA and TVT work on geometry, typed fields, operators and transport. Earlier RFR investigations motivate questions about observing a hidden state. VisiLang explores how to express those relationships in an executable language. This research edition can be explored without a VisiLang installation.

| Question | Starting point |
|---|---|
| How can a drawing, graph and matrix preserve the same operation? | [Representation contracts](docs/representation-contracts.md) and [energy 63](experiments/graph-matrix-parity/REPRESENTATION_PARITY.md) |
| Can an observer learn when its own measurements fail? | [Closure experiment](experiments/closure/README.md) and [earlier observer studies](docs/studies/README.md) |
| Can two observers discover the map between their readings? | [Interactive experiment](https://trickaay.github.io/Domain-Representation-Algebra/paired/) and [replay](docs/paired/README.md) |
| What if neither observer knows which events match? | [Two clocks, no labels](https://trickaay.github.io/Domain-Representation-Algebra/unpaired/) and [method](docs/unpaired/README.md) |
| Can an observer tell noise from a real change? | [Choose a probe](https://trickaay.github.io/Domain-Representation-Algebra/uncertainty/) and [method](docs/uncertainty/README.md) |
| Can the observer discover its geometry? | [Compare two surfaces](https://trickaay.github.io/Domain-Representation-Algebra/curvature/) and [test the invariant](docs/curvature/README.md) |
| What happens when neither observer has a calibrated frame? | [Swap places](https://trickaay.github.io/Domain-Representation-Algebra/exchange/) and [test the maps](docs/exchange/README.md) |
| Can a sign change disappear on a sphere? | [Wave notebook](docs/transport/index.html#sign), [three preprints](research/wave-transport/README.md) and [replay](experiments/wave-transport/README.md) |
| What did the Hodge work establish? | [Open correspondence question](case-studies/hodge-correspondence/OPEN_QUESTION.md) and [reported bounds](case-studies/certified-periods/NOTE.md) |
| How did the framework develop? | [Lineage](research/lineage/COGA_STGA_TVA.md), [TVT](research/TVT/README.md) and [VisiLang](docs/visilang-integration.md) |

### Wave transport · review copy

Two wave traces can agree on the sphere and have different signed phases. A coherent comparison recovers the relative sign. [Follow the same wave](docs/transport/index.html#paths) through both pickups, its four real coordinates and the sphere. Open the HTML in a local browser after extracting the repository.

In the [three-chart experiment](docs/transport/index.html#domains), vary the temporal harmonic and the angular order independently. A regular triangle can leave two geometries indistinguishable. The observer chooses a new triangle and seven extra angles to recover the seventh order in a specified band.

The [preprint](research/wave-transport/output/pdf/Wave-Transport.pdf) asks whether three geometric transports identify a map between two 256-dimensional spaces. Many real maps satisfy the same constraints. Only four rational fixed directions remain under the specified elliptic model and covariance assumptions. The synthetic examples leave the [general question](case-studies/hodge-correspondence/OPEN_QUESTION.md) open.

## Run the checks

Open [docs/index.html](docs/index.html) locally in a browser, or run this from the repository root with Python 3.10 or newer.

```sh
python -B tests/check.py
```

The core checks use the standard library and work offline. [Further replays](tests/README.md) use optional scientific packages. The [repository map](REPOSITORY_MAP.md) explains where to find code, inputs and results.

## Evidence and collaboration

The [claim index](CLAIM_TO_SOURCE_INDEX.md) separates reported historical work, definitions, computations and open questions. The general operator laws remain open. The period checks establish finite compatibility results. The Hodge conjecture and the physical interpretation of the substrate remain research questions.

## Stewardship & foundation roadmap

Richard Cross intends to keep the core mathematics and language specification free to use and vendor-neutral across research and industry. The long-term goal is an independent, non-profit foundation for DRA and VisiLang, with open governance and no exclusive vendor control.

The foundation is proposed. Richard currently maintains DRA and retains the ability to offer separate licences for VisiLang work he controls. The aim is for enterprise support and proceeds from future foundation licensing to benefit the shared project through the foundation. Commercial use under the open licences remains free.

[Read the contributor terms and stewardship plan](CONTRIBUTING.md) · [Propose a core change](docs/rfcs/README.md) · [Cite this edition](CITATION.cff)

Original code is licensed under [Apache-2.0](LICENSE). Original research text and figures are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See [NOTICE](NOTICE) for scope and attribution.

## Acknowledgements

Built in partnership with Claude — a peer for rapid-fire feedback and pattern recognition, and a steady insistence on provenance over silent assumptions. The work and its direction are my own.
