<!-- PRIVATE STAGING — not published. -->

# Representation contracts: three transformation classes

DRA's central discipline is that a transformation must declare **which of three kinds it is**,
because each kind preserves something different. Conflating them is the most common error the
programme guards against.

| Class | What changes | Required treatment |
|---|---|---|
| **1. Representation / coordinate change** | A different description of the *same* specified system | Transform state, operators, metric and readout consistently; check the declared invariant |
| **2. Constitutive / dynamical change** | A changed energy, stiffness, coupling or evolution law | Give the changed model its own operator identity; a difference in response may be the intended result |
| **3. Passive observation / readout change** | A different measurement of a given state | Give the observer and measured quantity their own identities; **equal output does not imply equal full state** |

A receiver that extracts energy is more than a passive observer: changing the load can change the
damping operator and therefore the dynamics (class 2, not class 3). The
[N1 observability case study](../experiments/n1-observability/README.md) is the concrete
discriminator — a state with **zero named-port readout and strictly positive mechanical energy**,
where a local-edge correction changes the stiffness and frequency while the readout stays null.

## The operation-preservation square

For a suitable pair of representations with maps `rho_A`, `rho_B` and operators `F`, `G`, an
operation-preservation claim may take the form:

```text
rho_B( F(x) ) = G( rho_A(x) )
```

This is a **proposed way to state a contract**, not a claim that all current mappings satisfy it.

- **Approximate** maps need a declared norm, tolerance and justification.
- **Lossy** maps need a specified query or equivalence relation (see
  [representation-equivalence](../contracts/representation-equivalence/README.md)).
- Observational equivalence under one readout is **weaker** than full state/model equivalence.

## Consequences for an algebraic rewrite engine

An equality-saturation or e-graph pass must **not** merge two complete systems merely because one
detector yields the same scalar. Exact representation changes, observer projections, changed
coupling and approximate compression retain **different contracts**. A domain-specific base value
(for example a ternary `0`) must not be collapsed with ordinary numeric zero merely because its
encoded symbol is zero — see [`contracts/ternary-fields/`](../contracts/ternary-fields/).

## The minimum contract these classes build on

Every supported representation still answers the eight questions in
[`mathematical-foundations.md`](mathematical-foundations.md): domain/carrier, representation,
operation, preconditions, equivalence/observation, composition, loss/inverse, and
witness/evidence.
