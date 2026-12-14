<!-- PRIVATE STAGING — not published. The artifact file in this directory is copied verbatim and retains its own identity. -->

# Ternary fields

The governing field contract is **`TVA_TERNARY_FIELD_CONTRACT_v0_1`**, frozen **2026-09-17** [S9].
The artifact is included here **verbatim** (identity preserved — do not edit its filename, hashes
or statements):

- [`TVA_TERNARY_FIELD_CONTRACT_v0_1.md`](TVA_TERNARY_FIELD_CONTRACT_v0_1.md)

## What it defines

One carrier, `{-1, 0, +1}`, whose meaning is supplied by a **field-specific, versioned map**. Each
field definition already includes `field_id`, `mapping_version`, `scope`, meanings for all three
values, and provenance. This semantic design is **existing work**, not a new obligation.

- Temporal, polarity, evidence and Möbius fields are explicit examples. Multiple fields may coexist
  on one object.
- **Cross-field computation uses a declared interaction rule** (input types, operator,
  applicability, invariants, version, evidence); the shared carrier does **not** silently supply
  that operation.
- Intended further uses the owner identifies — geometric/axis transformations and phase/frequency
  states (**resonant, base, dissonant**) — are preserved as intended field meanings; their sign
  assignment, thresholds and reference frequencies are **not invented here**.

## What a ternary `0` is not

A field base value `0`, interpreted by its declared mapping, is **distinct** from: ordinary numeric
zero; an exact zero from a named observation operator; a missing value / absent operator; an unrun
experiment; and a failed or unqualified numerical prediction. Do **not** apply an ordinary
numeric-zero rewrite to a qualified domain value merely because its encoded base symbol is zero.

A storage buffer named `field`, a numeric `vec3`, a "three-role" selector or a 3-bit routing code do
**not** by themselves supply this semantic contract.

For the full layer roles and the TVT core operator, see
[`../../research/TVA/FIELD_AND_LAYERS.md`](../../research/TVA/FIELD_AND_LAYERS.md). Source identity:
**S9**. Evidence status: **project construction (frozen)** — rows 1–2 of
[`../../CLAIM_TO_SOURCE_INDEX.md`](../../CLAIM_TO_SOURCE_INDEX.md).
