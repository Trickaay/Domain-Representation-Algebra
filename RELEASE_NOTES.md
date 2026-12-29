# Domain Representation Algebra · release notes

## Unreleased · Wave transport review

Richard Cross · Cross Dynamics

- [Read with STICKS](docs/sticks/index.html). Predict the shared shift, search 41 preset questions and follow all three papers page by page. The [reader guide](docs/sticks/README.md) lists the sources and limitations.
- [Follow a wave](docs/transport/index.html#sign) in eleven offline experiments. The dial keeps stations 0–8, separate half and quarter phase bits and an independent winding reading. [Compare three charts](docs/transport/index.html#domains) labelled −9, 9 and +9. The reader includes three papers and the data behind the views.
- [Read the main preprint and two companions](research/wave-transport/README.md). They separate a finite wave reconstruction, a rational obstruction for a specified elliptic target, and physical interpretation.
- [Reproduce the calculations](experiments/wave-transport/README.md) with the supplied inputs. The default check reads an archived compiler transcript. A separate command runs both numerical studies and a fresh Lean build.

The correspondence remains undetermined. No paired instrument and cycle data were available. This entry describes a review candidate and leaves the 0.1.0 release metadata unchanged.

## Domain Representation Algebra · 0.1.0

**Richard Cross · Cross Dynamics · First research edition**

The example at the centre of this edition takes about a minute. Change all three inputs by the same amount. The cyclic ternary matrix preserves their differences and loses the shared shift. The field contract states what the three values mean. The observer studies ask which extra measurements recover missing information.

## Start here

1. Open [the interactive reader](docs/index.html) from a local copy or use the [project site](https://trickaay.github.io/Domain-Representation-Algebra/) when published. Select a different observation rule and inspect all 27 inputs.
2. Read the [field contract](contracts/ternary-fields/TVA_TERNARY_FIELD_CONTRACT_v0_1.md) and the [mathematical derivation](docs/README.md).
3. Follow the [COGA, STGA and TVA lineage](research/lineage/COGA_STGA_TVA.md) and the [TVT representation layer](research/TVT/README.md). [VisiLang](docs/visilang-integration.md) is a separate project. The research edition runs without it.

## Observer experiments

| Question | Interactive recording | Method and replay |
|---|---|---|
| What information survives projection? | [Choose a measurement](docs/studies/choice.html) | [Earlier studies](docs/studies/README.md) |
| Can two observers learn a transport map? | [Paired exchange](docs/paired/index.html) | [Paired trials](docs/paired/README.md) |
| Which events match across clocks? | [Unlabelled recordings](docs/unpaired/index.html) | [Clock study](docs/unpaired/README.md) |
| Did the reader or the system change? | [Interventions](docs/uncertainty/index.html) | [Uncertainty study](docs/uncertainty/README.md) |
| Can measurements reveal curvature? | [Two surfaces](docs/curvature/index.html) | [Curvature study](docs/curvature/README.md) |
| What survives a change of observer? | [Swap places](docs/exchange/index.html) | [Map, invariants and counterexamples](docs/exchange/README.md) |

## Evidence and limits

- The 27-input enumeration is exact for the stated carrier and operations. The [general laws](docs/mathematical-foundations.md) have open obligations.
- The observer results are synthetic. A fully shared distortion can survive every check. Read the failures, refused cases and scope alongside each result.
- The [historical selections](docs/studies/history.html) cover part of the lineage. The [source register](evidence/SOURCES.md) distinguishes included records from separately held materials. The [Hodge question](case-studies/hodge-correspondence/OPEN_QUESTION.md) remains open.
- Run `python -B tests/check.py` from the repository root with Python 3.10 or later for the standard-library checks. [Verification](tests/README.md) lists the longer replays and optional dependencies.

## Citation and participation

Cite Richard Cross, *Domain Representation Algebra*, Cross Dynamics, research edition 0.1.0, the study used and the exact Git commit. [Citation metadata](CITATION.cff) · [Claim index](CLAIM_TO_SOURCE_INDEX.md) · [Contribution and stewardship](CONTRIBUTING.md).

Original software uses [Apache-2.0](LICENSE). Original research text, specification and figures use [CC BY 4.0](LICENSE-RESEARCH). See [NOTICE](NOTICE) for scope and attribution.
