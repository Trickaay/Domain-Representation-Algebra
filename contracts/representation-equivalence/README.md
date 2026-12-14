<!-- PRIVATE STAGING — not published. -->

# Representation equivalence

When are two representations "the same"? DRA answers only **relative to a declared task**, never
unconditionally.

## Operation-preservation square

For maps `rho_A`, `rho_B` and operators `F`, `G`:

```text
rho_B( F(x) ) = G( rho_A(x) )
```

A **proposed way to state a contract**, not a claim that all current mappings satisfy it. Approximate
maps need a declared norm and tolerance; lossy maps need a specified query or equivalence relation.

## Operation-preserving compression

Define equivalence relative to a declared family of downstream contexts / probes `C`:

```text
x ∼_C y  ⟺  for all C in the family:  Outcome(C[x]) = Outcome(C[y])
```

A compression projection `q:X→Q` is valid for `C` only when `q(x)=q(y) ⇒ x ∼_C y`. A **finite list
of tested contexts is evidence for those tests** — it does **not** prove an unrestricted universal
equivalence.

## What a single matching observation does NOT establish

Observational equivalence under one readout is **weaker** than full state/model equivalence. An
e-graph or merge pass must not treat two complete systems as equal because one detector yields the
same scalar. This is the direct consequence of the
[three transformation classes](../../docs/representation-contracts.md): equal output under a passive
observer (class 3) does not imply equal full state, still less a changed constitutive law (class 2).

The [N1 observability case study](../../experiments/n1-observability/README.md) is the concrete
counterexample: **zero named-port readout coexisting with strictly positive mechanical energy**.

## Parity is scoped, not global

The [graph–matrix parity example](../../experiments/graph-matrix-parity/REPRESENTATION_PARITY.md)
shows two representations agreeing on a **scalar energy** — not on edge identity or orientation, and
not as an ML improvement. Parity holds for what the contract declares, and no more.
