<!-- PRIVATE STAGING — not published. -->

# N1 — source-grounded modal observability (bounded synthetic study)

**Status: `SCOPED_NUMERICAL_TESTS_PASSED — PHYSICS NOT PROMOTED`** (experiment dated 2026-12-07).

This is a clean DRA-edition summary of a bounded synthetic study. It is included because its
**observability distinction** is useful DRA content regardless of whether the broader physical
hypothesis ultimately succeeds. The original numerical scripts, run outputs, owned tests and typed
observation records are **private** and are **not redistributed** here; the numbers below are
**reported** from the source report, not re-computed in this curation.

> **Boundaries up front.** No model was trained. The 44 synthetic observation records are
> **illustrative source-bound targets, not task-performance results**. This study does **not**
> establish a 3D contact-atlas port map, a full dynamic-substrate / coupled-field model, wave
> collapse, or the broader physical cosmology. A second, self-consistent third-wave model would be
> required to distinguish true spatial focusing/collapse from phase-space trajectory crossing; it
> is **NOT_RUN**.

## N1-A — a zero readout can hide nonzero energy

A passive hexagonal face/junction model with 6 face coordinates `q` and 6 junction coordinates `b`.
For the ideal junction map `(Bq)_j = q_j + q_{j+1}`, the normalised **alternating** state
`q_j = (−1)^j / √6` satisfies `Bq = 0` — **zero junction readout** — yet retains **strictly positive
mechanical energy**.

The local-edge (v0.31) boundary law adds a non-negative variance term:

```text
E_local − E_average = (k/6) · Σ_{j=0..5} (q_j − q_{j+1})^2   ≥ 0
```

At unit alternating displacement with `k = 0.5`, this extra energy equals `2k/3 = 1/3`.

The alternating-mode angular frequency is exactly:

| Model | Frequency | Expression |
|---|---|---|
| Average | **1.3416407865** | `√(Ωq² + 4c)` |
| Local-edge | **1.5705625319** | `√(Ωq² + 4c + 4k/3)` |

a **17.06%** shift — both **dark** to the six `b` coordinates for that ideal mode. **A zero junction
response does not mean zero field energy, a material shell, or zero radiation through all possible
external operators.** The local-edge variation is a **changed constitutive operator** (class 2), not
a coordinate/display reparameterisation (class 1).

### Energy ledger (fractions of the same initial mechanical energy at t=160)

The passive balance `E(t) + W_load(t) + W_parasitic(t) = E(0) = 1` holds. Nine frozen arms were
run; the five average-edge controls reproduce the published values within the frozen `5×10⁻⁴`
fractional tolerance. The largest sampled energy-ledger residual is `3.64×10⁻¹¹` of initial energy.
Nine owned test categories passed; a loss/gain-reversal and an omitted-load mutation are correctly
rejected by independent algebraic tests. (Historical `20/20` source tests remain historical and are
**not** counted as new tests.)

The local-edge *one-point* load delivers `+9.9246` percentage points more useful work through the
selected ideal load at t=160 — **not a general advantage**: local edge stiffness, modal frequency
and mode mixing all changed. It is a comparison of two proposed mechanical laws under the same
preparation and port setting, not an optimisation and not new physics.

## N1-B — resonant/dissonant drive, evaluated separately

A driven pendulum `H(q,p,t) = p²/2 − cos q − ε cos(q − 0.8 t)`. The external second wave changes the
Hamiltonian in time; the required external power `∂H/∂t = −0.8 ε sin(q − 0.8 t)` is accounted for in
the work ledger. **48** near-separatrix starts (of which **44** are initially below the unperturbed
threshold `H0 = 1`) plus 16 inner controls were integrated to t=120.

| Drive ε | Crossed / **48** near starts | Crossed / **44** initially below H0=1 | Mean finite-time stretching | Mean driver work |
|---|---:|---:|---:|---:|
| 0.00 | 0/48 = 0.0% | 0/44 = 0.0% | 0.03761 | 0 |
| 0.05 | 23/48 = 47.9% | 23/44 = 52.3% | 0.07172 | −0.03759 |
| 0.20 | 43/48 = 89.6% | 43/44 = 97.7% | 0.08602 | −0.01717 |
| 0.60 | 44/48 = 91.7% | 44/44 = 100% | 0.12752 | +0.07787 |

**Preserve both denominators when reporting both questions.** The nonzero `ε=0` stretching value is
a warning against treating a positive finite-time exponent alone as proof of global chaos. The
results support separatrix sensitivity and driven transport but **do not prove global chaos, wave
collapse or a third emergent force**.

**Convergence caveat (kept attached to the claim):** under step halving `dt .01 → .005` the undriven
sample trajectory converges (`q` difference ≈ `3.84×10⁻⁵`), while the **strong-forcing** sample
trajectory **does not** (`q` difference ≈ **10.46** at t=120). Ensemble crossing fractions remain
identical and mean stretching changes only `0.12752 → 0.12519`. **Long-time pointwise trajectories
are marked UNQUALIFIED.**

## Why this belongs in DRA

N1 is the concrete discriminator behind the
[three transformation classes](../../docs/representation-contracts.md) and
[representation-equivalence](../../contracts/representation-equivalence/README.md): equal readout
does not imply equal state (class 3 vs. the hidden energy), and a changed coupling is a new operator
identity (class 2), not a relabelling. An extracting load is itself a dynamical coupling when it
changes damping.

Source identities: **N1 results, pre-run spec and typed observations** (private; see
[`../../evidence/SOURCES.md`](../../evidence/SOURCES.md) and the reconciliation record). Reported
reproduction status: byte-identical clean replay of the frozen arms; `full_independent_physics_validation:
false`.
