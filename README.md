<!-- PRIVATE STAGING — not published. -->

# Domain Representation Algebra (DRA)

**Typed representations, geometric transport and verifiable transformations.**

Domain Representation Algebra is an open research programme investigating how mathematical
objects and operations can be represented across domains while retaining explicit meaning,
assumptions and evidence. It was developed through the **COGA → STGA → TVA** investigations
and brings together proposed definitions, reproducible-where-supported computations, and
clearly stated open questions. [VisiLang](https://github.com/Trickaay/Visilang) provides an
executable, bounded example of this approach.

> **The name describes an agenda; it does not retrospectively establish algebraic laws.**
> TVA's candidate definition explicitly leaves closure, composition, identity and
> invertibility of its proposed operators **open** [S1 §11]. Earlier proposals are kept as
> **labelled history**, not silently rewritten.

## The central bridge

> **typed ternary field contract → TVT tensor/matrix representation → declared graph/matrix
> operations**, with VisiLang as the intended typed programming language and visual interface.

Temporal state is one field instance; it does not define the meaning of the shared carrier for
every domain.

## Read in this order

1. [`research/lineage/COGA_STGA_TVA.md`](research/lineage/COGA_STGA_TVA.md) — where the ideas came from and what was corrected.
2. [`docs/mathematical-foundations.md`](docs/mathematical-foundations.md) — the minimum per-transformation contract.
3. [`docs/representation-contracts.md`](docs/representation-contracts.md) — the three transformation classes and the operation-preservation square.
4. [`contracts/ternary-fields/`](contracts/ternary-fields/) — the frozen ternary field contract and the TVT/matrix/graph layers.
5. [`experiments/graph-matrix-parity/REPRESENTATION_PARITY.md`](experiments/graph-matrix-parity/REPRESENTATION_PARITY.md) — one computation in two representations.
6. [`CLAIM_TO_SOURCE_INDEX.md`](CLAIM_TO_SOURCE_INDEX.md) — every claim mapped to its source and evidence status.

## Repository layout

| Path | Contents |
|---|---|
| [`docs/`](docs/) | Introduction, minimum mathematical contract, the three transformation classes, and the VisiLang integration. |
| [`research/`](research/) | The corrected lineage (COGA/STGA/TVA), the TVT tensor/matrix bridge, and the DRA synthesis. |
| [`contracts/`](contracts/) | The frozen ternary-field contract, geometry notes, the candidate phase/admissibility extension, and representation-equivalence. |
| [`experiments/`](experiments/) | Graph–matrix parity, a scoped typed-interactions reference, and the N1 observability case study. |
| [`case-studies/`](case-studies/) | Reported certified-period bounds and the open Hodge-correspondence question. |
| [`evidence/`](evidence/) | The private source register and the evidence-status legend. |
| [`tests/`](tests/) | Prospective regression fixtures — **NOT_RUN** here; fresh checks run in the release environment. |

## What this edition does and does not claim

- It offers inspectable definitions, a corrected historical lineage,
  reproducible-where-supported computational components, and clearly stated open questions.
- It does **not** establish the general Hodge conjecture or that a solution is close; it does
  **not** assert closure/composition/identity/invertibility of the proposed TVA operators; and a
  sibling repository with VisiLang does **not** imply a unified grammar, arithmetic profile or
  backend already exists.
- Where a page states a numerical result it is a **reported** source value, not a fresh
  computation performed in this curation. The underlying research artifacts (sources **S1–S14**,
  see [`evidence/SOURCES.md`](evidence/SOURCES.md)) are **private** and are **not redistributed**
  in this tree.

## Status

**Private staging.** Nothing here is published. Licence, public source locations for S1–S14,
release-environment verification, and repository publication are owner-only steps (see
[`REPOSITORY_MAP.md`](REPOSITORY_MAP.md)).
