<!-- PRIVATE STAGING — not published. -->

# TVA — candidate operators, field contract and layer roles

**Current edition in the lineage; the proposed DRA framing grows out of it.**

TVA proposes typed state and operators. **General operator laws remain open**: closure,
composition, identity and invertibility are stated as **proof obligations**, not results [S1 §11].

This directory carries the layer roles and the TVT core operator:

- [`FIELD_AND_LAYERS.md`](FIELD_AND_LAYERS.md) — the frozen ternary field contract summary, the
  layer table (TVA → field contract → TVT-Core → matrix/graph → computation/ML → VisiLang), and
  the TVT core operator `Y[j,α] = Σ T[j,α,i,β]·X[i,β]`.

Related:

- The frozen contract artifact itself: [`../../contracts/ternary-fields/`](../../contracts/ternary-fields/).
- The TVT tensor/matrix bridge and its evidence disposition: [`../TVT/README.md`](../TVT/README.md).
- Full lineage: [`../lineage/COGA_STGA_TVA.md`](../lineage/COGA_STGA_TVA.md).

Source identity: **S1** (candidate definition), with the field contract **S9** and the TVT
corrections **S10–S12**. Evidence status: **project construction / open** — see rows 1, 4, 6, 10 of
[`../../CLAIM_TO_SOURCE_INDEX.md`](../../CLAIM_TO_SOURCE_INDEX.md).
