# Typed cross-field interactions (DPC-1) — scoped reference

**Status: reference / NOT_RUN in this edition.**

The frozen ternary field contract requires that **cross-field computation use a declared
interaction rule** (input types, operator, applicability, invariants, version, evidence); the
shared carrier does not silently supply that operation (see
[`../../contracts/ternary-fields/`](../../contracts/ternary-fields/)).

## Proposed test

Give the interaction one calibration-step field and one temporal field. In the absence of
a registered interaction, the representation should retain both field references and refuse
to subtract them. A positive case needs an explicit joint rule and an independently specified
output type. The [worked example](../../docs/README.md) tests refusal under a single-field rule.
The compiler and hardware paths remain separate work.

See the [representation contracts](../../docs/representation-contracts.md).
