<!-- PRIVATE STAGING — not published. -->

# Phase and admissibility (CANDIDATE — NOT PROMOTED)

**Status: `CANDIDATE_EXTENSION / NOT_PROMOTED`** (source extension dated **2026-10-02**).

This is a clean DRA-edition summary of a candidate multiscale phase/admissibility extension to TVT.
It is **not** an installed validator, not an execution result, and **not promoted**. The associated
JSON is a **schema patch**, not a complete semantic validator. The original extension was authored
for a specific downstream integration programme; only its **domain-general** structures and
invariants are carried here, with that programme's private benchmark design omitted. No claim is
made that any geometric example, TVA, or a cosmological phase are the same physical system.

## Four candidate structures

| Structure | What it adds |
|---|---|
| **PhaseCoordinate** | `phase` becomes typed, not a single untyped field: `phase_id`, `phase_kind`, `carrier`, optional `scale_level` / `modulus`, `value`, optional `reference` / `update_rule`, `provenance`. |
| **AdmissibilityAtlas** | Versioned permitted relations: each relation declares source/target kinds and constraints, `operator_id`, `direction`, `admissible`, `loss_class`, and evidence/compatibility/scale rules. |
| **ScaleBinding** | Parent/child state identities with named `coarsen_operator` and `refine_operator`; **neither map is assumed invertible**. |
| **operation-preserving compression** | A projection `q:X→Q` is valid for a declared probe family `C` only when `q(x)=q(y) ⇒ x ∼_C y`, i.e. no probe in `C` can distinguish the merged states in a task-relevant way. |

### phase_kind vocabulary

`OSCILLATORY` (actual cyclic phase `φ(t)`, `e^{iφ}`, `ω=φ̇`), `HOLONOMY` (closed-path transport
`H_γ`), `HIERARCHICAL` (position inside a recursively coarsened state — a residue class,
parent/tree address), `DISCRETE_SECTOR` (a finite quotient `π:X→S`), and `UNKNOWN`. **These are not
interchangeable**: an oscillatory angle, a transported loop quantity, a tree address and a discrete
sector must not be silently substituted.

### Admissibility

A legal transition `X_j = T_{ji}(X_i)` is subject to `A_{ji}(X_i,X_j)=1`. `A_{ji}=0` means the
transition is **not admitted even if the two states are semantically similar**. Similarity alone
does not make an operation applicable, and a permitted domain relation does not expand tool/engine
authority.

### Scale stability

A scale-stable rule satisfies `C_*(A_n) ≃ A_{n+1}` exactly or within a **declared** tolerance; the
equivalence relation and tolerance must be explicit. A coarsened representation is **not** accepted
merely because it is smaller.

## Candidate invariants (carried forward)

1. Phase quantities are typed; oscillatory, holonomy, hierarchical and sector phase are not interchangeable.
2. Similarity does not imply admissibility.
3. Coarsening is valid only against a **declared operation family**.
4. A compressed state must **disclose which distinctions it intentionally erases**.
5. Scale stability is **measured, not assumed**.
6. Routing/branch selection may use phase/admissibility state **only after beating simpler
   controls** (scalar similarity, ordinary graph routing).
7. Cosmological or cross-domain meanings do **not** transfer by analogy alone; each domain must earn
   its own mapping.

## Promotion discipline

The candidate structures earn a role only through a **predeclared, matched-budget comparison**
against simpler controls (prose, ordinary JSON/graph structure, structured representation without
the extension) on predeclared primary metrics, without falling below a quality/reliability floor.
**If ordinary structure performs equally well, the extension is not promoted.** Promotion is an
explicit owner decision.

Relationship to operation-preserving compression at large: see
[`representation-equivalence`](../representation-equivalence/README.md). This candidate is directly
relevant to weight/state compression — hidden distinctions can matter to later operations.
