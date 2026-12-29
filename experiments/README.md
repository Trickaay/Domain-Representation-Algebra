# Experiments and worked computations

Scoped, inspectable computations. Each states what it **does** and **does not** show, and carries
its evidence status. Counts below concern finite examples.

| Experiment | What it demonstrates | Status |
|---|---|---|
| [Wave transport](wave-transport/README.md) | Recover a signed wave and test whether geometric paths identify a map between two tensor spaces | Finite witnesses, Lean checks, synthetic controls and an open correspondence |
| [Closure discovery](closure/README.md) | Learn constraints and expose failures on signs, loop products and split periods | Reproducible from numerical inputs |
| [`graph-matrix-parity/`](graph-matrix-parity/) | One operator's energy computed identically in graph, matrix and typed-operator views (energy 63) | **established (computation)** — parity only, not an ML improvement |
| [`typed-interactions-dpc1/`](typed-interactions-dpc1/) | A scoped reference to the typed cross-field interaction direction (DPC-1) | **reference / NOT_RUN here** |
| [`n1-observability/`](n1-observability/) | Zero named-port readout coexisting with strictly positive mechanical energy; a changed constitutive operator shifts frequency while the readout stays null | **reported (scoped synthetic study); physics NOT promoted** |

See [`../CLAIM_TO_SOURCE_INDEX.md`](../CLAIM_TO_SOURCE_INDEX.md) for the per-claim source bindings
and [`../evidence/README.md`](../evidence/README.md) for the status legend.
