<!-- PRIVATE STAGING — not published. -->

# DRA ↔ VisiLang integration

DRA is the mathematical foundation; **[VisiLang](https://github.com/Trickaay/Visilang)** is its
intended executable typed programming language and visual interface. The two repositories are
**independently versioned** and linked, not merged: use links to versioned VisiLang releases
rather than copying its runtime into this tree.

## The layer roles

| Layer | Role |
|---|---|
| TVA / proposed DRA framing | Objects, geometry, admissible transformations, preservation questions |
| Frozen ternary field contract | Field-specific meanings, versions, permitted relationships |
| TVT-Core | Tensor-valued numerical state and tensor/matrix operators representing TVA calculations |
| Matrix and graph representations | Alternate encodings of a declared operator, preserving types, index maps and structure |
| Computation / ML profiles | Transport, recurrent state, selection, readout — each separately measured |
| **VisiLang** | Programming language and typed IR for authoring, describing and displaying operations; `0.1.0-rc1` implements a bounded subset |

See [`research/TVA/FIELD_AND_LAYERS.md`](../research/TVA/FIELD_AND_LAYERS.md) for the layer roles
in full and the TVT core operator.

## What VisiLang implements today (bounded)

VisiLang's public `0.1.0-rc1` canonical JSON and exact glyph-template codec are a **small
implementation boundary** — not the limit of the language programme [S5, S14]. VisiLang's typed
IR stack (Stream / DRA-algebraic / State / Tensor / Tile / Token) is described in its own
repository; DRA supplies the **types and laws** that the DRA-algebraic IR layer is meant to carry.

## What a shared umbrella does NOT imply

A sibling repository does **not** establish that a unified grammar, a single arithmetic profile,
or a shared backend already exists. The historical evidence ruling retains
**`TVT_PARTIALLY_COMPATIBLE`**: the older broad v0.1 schema omitted the ternary-field binding, and
the claimed v0.4/M/A execution chain remains **unverified** in the governing record [S11]. The
accepted repair keeps typed field definitions separate and binds them explicitly from TVT. This is
an implementation/version boundary; it does not erase the already-specified semantic contract.

## Where the executable examples live

- Representation parity (energy-63) — [`experiments/graph-matrix-parity/`](../experiments/graph-matrix-parity/).
- The VisiLang reference implementation, walkthroughs and IR inventory — in the VisiLang repository.
