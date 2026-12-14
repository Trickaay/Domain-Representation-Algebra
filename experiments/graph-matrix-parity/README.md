<!-- PRIVATE STAGING — not published. -->

# Graph–matrix parity

**One computation in two representations.** For the directed path `1 → 2 → 3` with edge weights 2
and 3 and vector `x = (1, −2, 4)`, the incidence (edge) expression and the weighted-Laplacian
expression give the **same energy, 63**.

The worked derivation, with the explicit boundaries, is in:

- [`REPRESENTATION_PARITY.md`](REPRESENTATION_PARITY.md)

## What it does and does not show

- **Does:** representation parity **for this scalar energy computation** across graph, matrix and
  typed-operator views, retaining the same node order, orientation, weights, field references and
  result.
- **Does not:** it is **not** an ML improvement, and **not** a claim that all representations are
  interchangeable. The Laplacian alone does not recover directed edge identities or orientation;
  changing a basis requires changing the associated operators and metric.

Source identity: **S12**. Evidence status: **established (computation)** — row 11 of
[`../../CLAIM_TO_SOURCE_INDEX.md`](../../CLAIM_TO_SOURCE_INDEX.md). The companion "why source context
matters" example (`×2 mod 5` vs `mod 15`, both order four, distinct systems) is row 12.
