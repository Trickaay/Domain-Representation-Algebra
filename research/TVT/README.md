<!-- PRIVATE STAGING — not published. -->

# TVT — the tensor/matrix computational representation bridge

**TVT (Topological-Volumetric Tensor) is the tensor/matrix representation layer developed within
TVA.** It is the computational bridge between the typed ternary field contract and declared
graph/matrix operations. TVT is **not** a separate framework from DRA; it is the layer that carries
TVA's calculations as numerical state and operators.

## The core operator

For state `X ∈ F^(N×d)` and an operator indexed `(j, α, i, β)` [S10]:

```text
Y[j, α] = Σ over i, β of  T[j, α, i, β] · X[i, β]
```

- A block `T[j,:,i,:]` is a **directed map** from the feature space at node `i` to that at node `j`.
- **Flattening** the paired site/feature indices gives a **matrix form of the same linear operator**.
- A **graph view must retain the edge maps and metadata** — a picture of connectivity alone does
  not carry the whole operator [S12]. Higher cells, history or boundary conditions need additional
  structure when the operation depends on them.
- Typed ternary fields bind to this numerical state through **explicit references**, not by being
  flattened into anonymous tensor entries; ordinary real/complex coefficients remain available.
- The tensor's index rank is **not** a claim about the number of physical spatial dimensions.

See [`../TVA/FIELD_AND_LAYERS.md`](../TVA/FIELD_AND_LAYERS.md) for the full statement, and the
worked parity example in
[`../../experiments/graph-matrix-parity/`](../../experiments/graph-matrix-parity/).

## Governing evidence disposition

The historical evidence ruling retains **`TVT_PARTIALLY_COMPATIBLE`** [S11]:

- the older broad v0.1 schema **omitted** the ternary-field binding;
- the claimed **v0.4/M/A execution chain remains unverified** in the governing record;
- the accepted repair keeps typed field definitions **separate** and **binds them explicitly** from
  TVT.

This is an implementation/version boundary; it does not erase the already-specified semantic
contract or the intended architecture. An encoding that quantizes the whole payload to three levels
is a **different proposal** with its own fidelity contract [S11, S14].

Source identities: **S10, S11, S12, S14** in [`../../evidence/SOURCES.md`](../../evidence/SOURCES.md).
Evidence status: **project construction / reported disposition / open (execution chain)** — see
rows 4–7 of [`../../CLAIM_TO_SOURCE_INDEX.md`](../../CLAIM_TO_SOURCE_INDEX.md).
