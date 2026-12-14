<!-- PRIVATE STAGING — not published. -->

# Typed cross-field interactions (DPC-1) — scoped reference

**Status: reference / NOT_RUN in this edition.**

The frozen ternary field contract requires that **cross-field computation use a declared
interaction rule** (input types, operator, applicability, invariants, version, evidence); the
shared carrier does not silently supply that operation (see
[`../../contracts/ternary-fields/`](../../contracts/ternary-fields/)).

"DPC-1" names the typed-interaction direction at the compiler/runtime boundary — exercising a
declared interaction operator over typed field values rather than ad-hoc arithmetic on the shared
carrier. The concrete executable form lives in the **VisiLang** repository and its runtime; the
boundary-test and CUDA-call records referenced by the pipeline handoff are
**implementation-facing** and are **not reproduced** in this research tree.

## What belongs here later

A minimal, source-bound worked example of a single declared interaction rule applied to two typed
fields, with its preconditions and the invariant it preserves — authored only once the public
VisiLang interface and a scrubbed fixture are available. Until then this is a **placeholder with a
preserved reference**, not a reconstructed result.

See [`../../docs/representation-contracts.md`](../../docs/representation-contracts.md) for the class
distinctions an interaction rule must respect.
