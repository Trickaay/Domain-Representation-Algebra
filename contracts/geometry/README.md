# Geometry contracts

Geometry in DRA is **typed and declared**, never inferred from visual similarity.

## Preserved quantities as evidence (STGA)

STGA proposes, as evidence, **preserved invariants, Euclidean limits, covariance and independently
referenced convergence** (§23) [S3]. These are to be stated as explicit example contracts with
their failure cases — visual similarity alone is insufficient. A change of basis **requires
changing the associated operators and metric**; reversing an incidence convention is **not**
automatically a physical phase reversal.

## Curvature regime vs. magnitude (exploratory precommitment)

A separate concrete example [S13]: a selector `tau_K` chooses **hyperbolic**, **Euclidean/parabolic**
or **spherical/elliptic** geometry, while an **independent** continuous magnitude `rho` supplies

```text
K = tau_K · rho
```

Curvature **regimes** and three-axis **transformation fields** must **not** be silently substituted
for one another. S13 is an **exploratory precommitment** — a field definition and planned checks,
**not a result** (row 3 of [`../../CLAIM_TO_SOURCE_INDEX.md`](../../CLAIM_TO_SOURCE_INDEX.md)).

The later [synthetic curvature study](../../docs/curvature/README.md) tests sign and magnitude
using circle measurements and transport. It includes a flat apparatus with matching
readings and leaves the historical evidence status unchanged.

## Relationship to the other contracts

- The three transformation classes (representation / constitutive / observer) that a geometric
  change must declare: [`../../docs/representation-contracts.md`](../../docs/representation-contracts.md).
- Typed phase coordinates that are **not** interchangeable with geometric axes:
  [`../phase-and-admissibility/README.md`](../phase-and-admissibility/README.md).

Source identities: **S3, S13** in [`../../evidence/SOURCES.md`](../../evidence/SOURCES.md).
