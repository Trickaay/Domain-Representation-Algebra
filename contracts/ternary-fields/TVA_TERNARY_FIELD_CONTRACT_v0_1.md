# TVA Ternary Field Contract v0.1
## Frozen semantic carrier and anti-coupling rules

**Programme:** Cross Dynamics / TVA / CSRM / ContextStream  
**Date:** 2026-09-17  
**Status:** FROZEN  
**Scope:** TVA ternary-field semantics only  
**Does not freeze:** full TVA architecture, topology substrate `K`, transport/holonomy, spectral/wave diagnostics, UTS-like observers, Neural Nebula, or cross-field causal semantics.

---

## 1. Canonical primitive

TVA uses one canonical typed ternary carrier:

\[
\tau_f(x)\in\{-1,0,+1\}
\]

where:

- `f` identifies the field;
- `x` identifies the state/location/object under that field;
- `-1`, `0`, and `+1` are carrier states only;
- semantic meaning is supplied by the field definition.

The raw ternary value has no universal semantic meaning.

## 2. Field semantics

Each ternary field MUST define an explicit, versioned semantic map:

\[
\mathcal L_f:\{-1,0,+1\}\rightarrow \text{field-specific meanings}
\]

A field definition therefore includes at minimum:

```text
field_id
mapping_version
scope
meaning(-1)
meaning(0)
meaning(+1)
provenance / definition source
```

A ternary value without its field identity and mapping version is semantically incomplete.

## 3. Examples

### Temporal field

\[
\tau_{\mathrm{time}}
\]

```text
-1 -> past
 0 -> present
+1 -> future
```

### Polarity field

\[
\tau_{\mathrm{polarity}}
\]

```text
-1 -> negative
 0 -> neutral
+1 -> positive
```

### Evidence-status field

\[
\tau_{\mathrm{evidence}}
\]

Preferred research-safe wording:

```text
-1 -> disconfirmed / contradicted
 0 -> unresolved / unknown
+1 -> supported
```

Stronger labels such as `proven` require the underlying domain to justify that claim.

### Möbius calibration field

\[
\tau_{\mu}
\]

```text
-1 -> square-free with an odd number of distinct prime factors
 0 -> contains a repeated prime factor
+1 -> square-free with an even number of distinct prime factors
```

The `0` state here means repeated-factor structure. It does not mean `present`, `neutral`, or `unknown`.

## 4. One carrier, many fields

TVA does not create a new algebra for every ternary use case.

Instead:

```text
TernaryField
│
├── temporal
│   ├── -1 past
│   ├──  0 present
│   └── +1 future
│
├── polarity
│   ├── -1 negative
│   ├──  0 neutral
│   └── +1 positive
│
├── evidence
│   ├── -1 disconfirmed
│   ├──  0 unresolved
│   └── +1 supported
│
├── Möbius
│   ├── -1 odd square-free parity
│   ├──  0 repeated factor
│   └── +1 even square-free parity
│
└── future typed fields
```

This keeps the system hierarchical and avoids proliferating incompatible special-purpose state types.

## 5. Typed independence

Multiple ternary fields may coexist on the same state/object.

For example:

```text
claim X

temporal:
    +1  predicted / future

evidence:
     0  unresolved

polarity:
    +1  positive expected effect
```

Coexistence does not imply interaction.

The base TVA representation therefore permits a state such as:

\[
x=
\left(
\tau_{\mathrm{time}},
\tau_{\mathrm{evidence}},
\tau_{\mathrm{polarity}},
\ldots
\right)
\]

while preserving the semantic independence of each coordinate.

## 6. No implicit cross-field arithmetic

If:

\[
\tau_a,\tau_b\in\{-1,0,+1\},
\]

TVA MUST NOT infer a derived field using operations such as:

\[
\tau_a+\tau_b
\]

or:

\[
\tau_a\tau_b
\]

unless a specific interaction rule has been explicitly declared for those fields.

Shared carrier values do not create shared semantics.

## 7. TVA-C1 — association does not imply coupling

**Frozen invariant:**

> Independently typed ternary fields may exhibit correlation, co-location, synchrony, topological overlap, shared values, repeated joint transitions, spectral coherence, or temporal succession without any causal interaction being inferred.

Therefore:

```text
same value            != same meaning
co-activation         != interaction
shared topology       != causal relation
temporal succession   != causal direction
spectral coherence    != mechanism
repeated association  != authority to couple
```

This is the TVA analogue of:

> **correlation does not imply causation.**

## 8. Explicit coupling is a separate object

Cross-field causal or functional semantics are deferred.

If a later experiment requires interaction between fields, that interaction MUST be represented separately, for example:

```text
InteractionRule

rule_id
input_fields
operator / relation
applicability conditions
expected invariants
provenance
version
tests
evidence status
```

Conceptually:

\[
\Gamma_{ij}:\tau_i\times\tau_j\rightarrow R.
\]

The existence of `Γ_ij` must never be inferred solely because `τ_i` and `τ_j` correlate.

Shared causal semantics are therefore a later research layer, not part of the base ternary carrier.

## 9. Comparison rule

Ternary values may only be interpreted or compared semantically when their field identity and mapping version are known.

Valid:

\[
\Delta(
\tau_{\mathrm{polarity}}^{(a)},
\tau_{\mathrm{polarity}}^{(b)}
)
\]

under the same compatible polarity mapping.

Invalid without an explicitly declared cross-field relation:

\[
\tau_{\mathrm{time}}(+1)
-
\tau_{\mu}(-1)
\]

because `future` and `odd square-free parity` do not inhabit the same semantic axis merely because their carrier values are numeric.

## 10. Relationship to hierarchy

The ternary field system is hierarchical by design.

A parent system may reason about:

```text
field identity
mapping version
current ternary state
scope
provenance
measurement summary
```

without needing to flatten every child's field-specific vocabulary into one global semantic namespace.

This aligns with the wider recursive principle:

> **Recursion should compress boundaries, not multiply context.**

A bounded child projection may therefore return:

```text
field_id
mapping_version
tau state / distribution
scope
provenance refs
unresolved state
```

while retaining the child's local semantics.

## 11. Separation from other TVA / platform dimensions

A ternary field is state.

It is not automatically:

```text
epistemic qualification
provenance
authority
identity
truth
causal mechanism
```

For example:

```text
field: temporal
tau: +1
meaning: future
epistemic qualification: hypothesis
authority: none
```

and:

```text
field: Möbius
tau: 0
meaning: repeated prime factor
epistemic qualification: derived
provenance: exact factorisation
```

are both valid.

## 12. Anti-divergence rules

1. Do not assign universal meaning to `-1`, `0`, or `+1`.
2. Do not interpret a ternary value without its `field_id` and mapping version.
3. Do not assume the ternary carrier is globally ordered.
4. Do not treat `0` as globally neutral, unknown, present, or false.
5. Do not combine fields arithmetically unless a coupling rule explicitly defines the operation.
6. Do not infer causation from co-occurrence, synchrony, topology, phase, frequency, or repeated transitions.
7. Do not use shared carrier representation to collapse distinct semantic fields.
8. Do not use field semantics as authority semantics.
9. Do not let later cross-field coupling silently rewrite the original independent field meanings.
10. Do not describe a later causal model as part of base TVA unless explicitly superseding this contract.

## 13. Deferred work

The following are deliberately outside this freeze:

```text
cross-field causal semantics
interaction-rule algebra
topology substrate K
metric / Hodge structure
transport / holonomy
wave / spectral diagnostics
persistent-homology / UTS-like diagnostics
Möbius / Prime-Fractalisation experimental ladder
CSRM / ContextStream integration details
Neural Nebula dynamics
full TVA difference profile
```

These may use the ternary field contract as a stable primitive.

# Frozen summary

TVA v0.1 ternary semantics are:

> **One canonical ternary carrier, typed and versioned by field. The symbols `-1`, `0`, and `+1` have no universal semantic meaning. Multiple fields may coexist independently, and no cross-field interaction or causal relation exists unless it is explicitly declared, versioned, and supported by evidence.**

**Status:** FROZEN.
