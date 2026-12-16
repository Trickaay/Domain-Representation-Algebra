# The observer as a pointer

Richard Cross · Domain Representation Algebra · Research edition

The observer here makes a choice with a consequence. If two descriptions give the same reading, it seeks a measurement or a preserved relationship on which they disagree. The reading can then favour one proposal, falsify both, or leave them indistinguishable. In the three-lane form the differences of (A, B, C) are (B−C, C−A, A−B). Their sum vanishes identically. Evidence comes from an independently acquired C.

## 1. A boundary with memory

**Supplied premise.** The N1-A record of TVA v0.30–31 places six faces in cyclic order. Write (Sq)ⱼ = qⱼ₊₁, B = I+S and D = I−S. An alternating unit displacement nⱼ = (−1)ʲ/√6 has Bn = 0. The local energy correction (k/6)‖Dq‖² gives 1/3 for either sign of n at k = 1/2. This exact calculation concerns displacement in a finite model. A zero at a junction does not establish confinement. The old RFR echo experiment gave its third memory variable zero coefficient. No downstream operation on those same echoes can distinguish states differing only there.

**Synthetic change.** Give the observer new hardware access to Dq/2, while keeping the old receiver Bq/2. The state is a superposition of the unit constant, cos(2πj/6)/√3 and n. Each mode follows z(t+1) = a z(t) + (1−a)u(t) with a = exp(−1/τ). Times 3, 14 and 38 are in ticks. The inputs are independent standard normal block drives, 20 blocks of eight ticks, followed by zero input for 96 ticks. This transfers a measurement question to a new synthetic model. It does not derive these clocks from the mechanical energy or extend the original scalar impedance law without new coupling.

**Blind design.** The time basis U is obtained from the 24 pilot releases of the old ports by SVD. Fit the leading right singular vector of the residual (I−UUᵀ) applied to the six pilot traces, stacked across histories and time. The wires have a fixed unknown signed permutation. The controller in [observer.py](observer.py) gets readings and the noise scale. Geometry, clock values and target labels stay outside design. If the residual clears the [fixed threshold](PLAN.md), one unit-norm signed combination is retained. Implementing it still requires access to its constituent edges. Its overall sign is arbitrary. The labelled witness supplies the sign of a prediction.

The eigenvalues of the one-step shift fitted between consecutive rows of the selected time basis yield the decay times. This uses the same subspace principle as [ESPRIT and matrix pencils](https://www.tu-chemnitz.de/mathematik/preprint/2014/PREPRINT_09.pdf). After design, 48 releases supply noisy labels at face zero. A truncated least-squares fit (relative cutoff 0.02) maps ticks 0–7 to ticks 8–31. For each seed we score the prediction on 96 further releases against the clean withheld face value. Relative RMS is the Frobenius norm of the error divided by the norm of the target. A score is a ratio over the full set. Its median across seeds is not a confidence interval. The rank of the time traces and the rank of the six-face spatial operator answer different questions.

**Shoshin check.** Could any one edge do the job? Yes. Every row of D has nonzero response to n. One such row lifts the spatial rank to six, the minimum possible increase from five. At σ = 0.001 the median errors were 66.648% with the old ports, 66.650% with a redundant read, 0.292% with one edge and 0.230% with the learned combination. Most of the gain comes from physical access to a difference. The learned weighting is a modest refinement.

**Pinocchio check.** Disable the third mode and the observer abstains. Give it the visible 14-tick time and the temporal selector misses it on all 12 seeds. Add a spurious 38-tick relaxation to one sensor and the selector accepts it on all 12, even though the independent prediction gets worse in the median. A third time constant alone cannot identify a substrate state.

### A different intervention

The [follow-up](FOLLOWUP.md) was designed after seeing those failures. Use paired readings d⁺ = d+b+ε⁺ and d⁻ = −d+b+ε⁻ on the same state. Take (d⁺−d⁻)/2 to remove the common drift b. Keep (d⁺+d⁻)/2 for diagnosis. Now fit the odd readings from simultaneous old readings across preparations and time. The leading direction of the part left over selects one measurement. It needs independent variation even if the temporal laws agree.

On fresh seeds the equal-clock case went from 61.014% to 0.231% median error with only two resolved clocks. An even sensor disturbance was rejected. A disturbance entering before the polarity switch survived. The witness showed no substantial improvement on any of those 12 seeds. The second experiment changes both the comparison and the pickup protocol. The reversal identity is exact for common drift, while the measured gain combines the two changes.

If the new state is always 0.7 times the second state, the data admit a model with only two independent coordinates. The observer declines the third channel. A direct next test is to vary the preparation ratio while matching the ordinary ports, swap the pickup chain and repeat the paired test in random order. A separately coupled witness should follow a physical change across instruments. A disturbance that tracks both witness and pickup would still be confounded. No actual physical substrate, Chair44 device or biological system was tested.

## 2. Recovering a map in a model we can solve

Use integer pair sums B. The observer assumes a scalar channel h with hS = λh over the reals. The six-step return forces λ⁶ = 1. One marked unit face u and two readings hu = 1 and hSu = −1 select λ = −1. The orbit u, Su, …, S⁵u spans, so h is uniquely determined. With only magnitudes the wrong sign also fits and gives a rank-five measurement.

```
Φ = [B ; h]       G = diag(S, −1)        ΦS = GΦ
ΦP(S) = P(G)Φ     for any polynomial P.
```

The bracket stacks rows. The proof for monomials is induction, then linearity gives the polynomial statement. [bridge.py](bridge.py) checks later steps, the cycle Laplacian and a second polynomial. These checks are consequences of the shift relation, not independent empirical confirmations. The six nonzero maximal minors have absolute value six. Thus this integer Φ loses rank in characteristics 2 and 3. The old rows and one directly measured face admit a minor of determinant ±1, so that alternative works over every field. A marked face breaks the symmetric scalar transformation law. This is the cost of that repair.

The finite example distinguishes geometry, evolution, polynomial action and coefficient field. The coincidence with small primes follows from a ring of length six. There is no inferred connection to Frobenius spectra.

## 3. The auxiliary v0.20 Hodge and polynomial candidate

**Scope correction.** The later Jacobian construction developed through C15 has its own product and marking. The following calculation concerns only the auxiliary Prym pair. See [the later chain](CHOICE.md) for the conditional matrix ±M and the work still open.

**Question.** Could the fixed four-dimensional complement proposed for W at c = 125/8 map nontrivially into degree two of the auxiliary elliptic product in TVA v0.20 by a correspondence defined over a number field? This tests one proposed carrier. Finding an algebraic equation for a marked period ratio in v0.18 is a separate task.

### Rebuild the arithmetic

[hodge.py](hodge.py) specifies the surface as y² = x(x² + a(t)x + b(t)), the chart at infinity, the two elliptic cubics, and the checks on reduction. For p = 7, 11, 13, 17 it counts the quadratic character sum S over x and the base projective line for extension degrees j = 1, 2, 3. With χ the prime-field quadratic character, the archived section correction gives

```
tⱼ = S(pʲ) − pʲ[χ(−6)ʲ + χ(−1)ʲ]
e₂ = (t₁²−t₂)/2             e₃ = (t₁³−3t₁t₂+2t₃)/6
ε = e₃/(p²t₁)               Q(X) = X⁴−t₁X³+e₂X²−e₃X+εp⁴.
```

Self-dual pairing is an input. The code verifies ε = ±1 and e₂ = εe₂ here. For elliptic traces a, b the full target polynomial is

```
R(X) = X⁴−abX³+p(a²+b²−2p)X²−p²abX+p⁴
T(X) = R(X)(X−p)².
```

The last two classes come from the two factors separately. A second implementation in [pointcheck.py](pointcheck.py) verifies all three sums at 11 and the fourth-extension sum at 7. At 7 the earlier predictions and the separate count give (4614, −1872, 4614), with cyclic differences (−6486, 0, 6486). That count was withheld in the earlier work. This replay already knows the result. Both implementations share the chosen equations.

### The stronger invariant

Write A and F for the source and target actions. Any nonzero M with FᶠM = MAᶠ requires some eigenvalues α of A and β of F with αᶠ = βᶠ. Both are nonzero, so β/α must be a root of unity. The integer polynomial

```
H(z) = Res_X(Q(X), T(zX)) = ∏ over Q(α)=0 of T(zα)
```

has degree 24. A primitive root of order m contributes its whole cyclotomic polynomial. Therefore φ(m) ≤ 24. The prime-power formula φ(pᵉ)²/pᵉ = pᵉ⁻²(p−1)² is at least 1 except at 2¹, where it is 1/2. Multiplying gives m ≤ 2·24². Exactly 53 orders in that interval satisfy the degree bound. [transport.py](transport.py) tests all of them by exact division, with multiplicities.

Take f to be the least common multiple of all matching orders, or 1 with no matches. At this f every eigenvalue pair that can ever agree agrees simultaneously. Q is square-free at these primes and the two elliptic actions are diagonalizable over the algebraic closure. So the map space has dimension given by the number of matching eigenvalue pairs with multiplicity. We also solve the exact rational matrix equations. The degree of the gcd of the powered characteristic polynomials bounds the rank. A matrix attaining the bound is checked directly. Dimension of the space of maps differs from rank of one map.

| Prime | Cyclotomic part of H up to a constant | Common exponent | Dimension of map space | Maximum rank |
|---|---|---:|---:|---:|
| 7 | 1 | 1 | 0 | 0 |
| 11 | 1 | 1 | 0 | 0 |
| 13 | (z−1)²(z+1)² | 2 | 4 | 2 |
| 17 | 1 | 1 | 0 | 0 |

At 13, Q = (X²−169)(X²−10X+169). The two source eigenvalues ±13 paired with the two scalar target classes already account for all four ratio roots. The tensor block contributes none. This resolves the earlier inconclusive dimension comparison at 13. At the other three primes no nonzero map survives any positive power. One such good prime suffices for the conditional obstruction.

**Calibration.** A hidden rational conjugation of the first source matrix gives a compatible target. Equivariance alone leaves a four-dimensional family. A cyclic mark u ↦ v fixes the map as [v,Fv,…,F³v] [u,Au,…,A³u]⁻¹. The recovered matrix equals the hidden one and agrees on later iterates. A noncyclic mark leaves ambiguity. A separate order-five control matches only after a power divisible by five. The marks are supplied in these synthetic controls. This demonstrates sufficiency under stated conditions and gives no period marking for W.

**Scope.** For an algebraic correspondence over a number field, equivariance after a finite residue extension is a necessary condition at good reduction, using a coefficient prime different from p. See [Milne, Lectures on Étale Cohomology, §§20–26](https://www.jmilne.org/math/CourseNotes/LEC.pdf) for base change, Künneth, cycle maps and Frobenius. The geometric resolution, rank 18, root components, section independence, section characters and identification of this complement with the intended transcendental part remain inherited assumptions. No Hodge conjecture is proved or disproved. No universal exclusion of elliptic products, complex cycles or other TVA routes follows.

**Next discriminating test.** Independently reconstruct the section and component action at 13 from the resolved model and compare it with the subtraction in the code. For a replacement target require a compatible tensor block before trying to recover an exact J or λ. Then identify a marked period and verify continuation around a second loop. A successful polynomial fit alone would leave the marking unresolved.
