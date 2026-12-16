# Can the observer detect a broken assumption?

Richard Cross · Domain Representation Algebra · Third observer study in this series

[Interactive demonstration](transfer.html) · [Initial decisions](TRANSFER-PLAN.md) · [Follow-up](LIVE-PLAN.md) · [All finite cases](transfer.json) · [Numerical record](replay.json)

## A change to the reading need not change the answer

The question is whether a calibrated receiver can still recover the total of four marked coordinates after the state, measuring instrument or orientation is expressed differently. The finite states are dimensionless residues modulo 2, 3, 5 and 7. Each state is fixed during one measurement. The changes of coordinates are algebraic. There is no assumption here that a physical surface evolves between the fields.

Use a state x and an invertible coordinate change U. The receiver returns y = B U x, with additional invertible changes of output basis and an orientation sign. A target is T x. Using four independent paired preparations, the observer chooses a bank and learns a decoder L with L B U = T in that field, including the output changes in B. The observer receives the prices and previous responses. It does not see the test inputs, matrix names or drift cases during selection. A correct transformation of the decoder is essential. Reusing old coefficients without identifying the new frame is not justified.

**Shoshin.** Is a difference between old and new sensor values itself a failure? A receiver can change by Δ with LΔ = 0. The recorded signal changes while the requested answer remains intact. The study checks both statements on the same states. It still flags a change to the instrument when the answer is preserved.

**Pinocchio.** With the field, state and decoder fixed, introduce a perturbation in either a direction seen by L or its kernel. Compare known reference responses with the measured values and with their decoded answers. Set the alarm before evaluating the unknown grid. For the harmful change, a predicted answer differs on at least one possible input. After a stop, the evaluator computes the counterfactual errors only for scoring. A false-alarm count makes sense only with the stated question held fixed.

### Why 11 or 15 reference readings suffice

Assume the response is a fixed polynomial function of total degree at most two during the references and acquisition. The residual of a linear decoder on such a response is also of degree at most two. In four variables its independent features are one constant, four linear terms, four squares and six cross terms. Modulo 2 each square equals its variable, leaving eleven. The [code](transfer.py) greedily retains independent feature rows from zero, the unit vectors, their doubles and their pairwise sums. It checks the resulting span. Any residual vanishing on that set vanishes identically within the assumed family. With fewer independent scalar evaluations some nonzero residual in this unrestricted feature space can pass. These are reference states whose correct answers are known.

In 96 configurations the recalibrated total survived all 74,952 state checks. The raw sensor alarm flagged all 96 deliberately harmless shifts while the answer alarm correctly accepted them. Among the six stable in-family rows there were 360 harmful and 216 harmless configurations. The answer alarm separated them exactly. The four basis probes alone missed every mixed quadratic. These are repeated finite enumerations, not estimates of generalization accuracy.

The timing and degree controls are decisive. A cubic supported on three coordinates vanished on every selected reference. Another instrument switched after the final reference. In each of 96 configurations per fault the detector accepted a law that would sometimes answer incorrectly. No rule based only on an identical past can detect an arbitrary change after the last observation.

## Bringing the comparison into the measurement

The follow-up has a stronger apparatus. It can hold an unknown state still, add two known perturbations and use the same current scalar response y on all three. For a linear question T form the corrected lanes

```
a = y(x)      b = y(x+u) − T(u)      c = y(x+v) − T(v)
d = (b−c, c−a, a−b).
```

If y = T + e, the differences cancel T(x) and compare e at the three positions. Their sum is always zero. Agreement means the errors agree, including a possible shared error. In particular a constant offset survives every displacement. A separate known absolute reading on the same instrument can expose that specific fault, subject to stability.

Use u = e₂ and v = e₃ + e₄. These probe the three observed failures x₄, x₂x₃ and x₁x₂x₃. For the cubic, a nonzero error implies x₁x₃ is nonzero, so the first displacement changes the error. The linear and mixed cases follow directly. All 6,682 corrupted baseline inputs for these three cases were flagged across the four fields. The follow-up was designed after those failures.

For all 14 individual square-free monomial disturbances of degrees one through three, the same pair missed 3,225 of 31,136 harmful state–fault pairs. The [live test](live.py) tries all 105 pairs of nonzero binary shifts per field, first minimizing the largest per-fault miss count and then the total. This reduces misses to 435 within the search family. A disagreement can also occur when the unperturbed answer happens to be right and the shifted one is wrong. Those counts are retained separately.

For every chosen pair, the program constructs a nonzero linear error wᵀx with wᵀu = wᵀv = 0. It defeats the test on all its harmful inputs. Two shifts in four dimensions cannot span all directions. Four independent shifts suffice to expose any persistent nonzero linear slope. An arbitrary offset still requires an absolute reference. This proves a boundary on what the three-lane comparison can establish.

## What carries through the C9 changes of basis?

Use the first Jacobian lattice in the C1 marking. Its basis change S has final column (0,0,1/2,1/2) and the other three identity columns. The integral form is G₁ = Sᵀ G S. The [subgroup calculation](subgroups.py) enumerates the 36 classes of its dual modulo the lattice. Nine have even integral norm. Four have order six. A second direct enumeration in denominator-six coordinates confirms the same four generators.

For the C9 representatives β and β′, the numerators 6β and 6β′ modulo six are (1,0,5,0) and (2,3,4,0). The other two are their negatives. Modulo 2 the generator sign vanishes and the groups are distinct. Modulo 3 the two generators become negatives of one another, so the sets of possible oriented readings coincide. A parity coordinate separates the groups. An additional mod-3 reading separates the two signs within each group. This minimum is for scalar projections at the two specified primes. One mod-6 reading can carry both pieces of information.

After each integral coordinate change A the form becomes A⁻ᵀ G₁ A⁻¹. The observer searches scalar projections separating the supplied equivalence classes. A fixed first parity bit succeeded in 15 of 24 changed frames. Adaptive selection succeeded in all 24. The calculation identifies what to retain when encoding a marked class. It does not select the realized pencil from unmarked geometric data. Neither choosing β as a subgroup nor labelling a representative resolves the overall sign of the geometric correspondence.

## Fresh numerical replay and the C9 link

The [summary](replay.json) records fresh computations. The finite tests above use their own exact fixtures. They do not establish the geometric inputs used here.

**v16.** The original C1 packet recovered inside R039 contains the v17 and v16 archives. Their hashes match the R038 records. The source check verified 29 v15, 16 v16 and 20 v17 manifest entries and eleven dependencies pinned by v17. Windows CPython 3.13.15 used python-flint 0.8.0, FLINT 3.3.1, SymPy 1.14.0 and mpmath 1.3.0. The earlier C15 report used CPython 3.12.11.

The original v16 marking ran twice at 320 bits and Taylor order 128. One execution recorded each accepted step and refinement through an external wrapper. Each returned 3,467 accepted steps and 74 refinements, for 3,541 recorded attempts in the observed run. The checker followed the recorded endpoints in order across 99 segments and verified each accepted ratio and relative tail threshold. The verification groups comprise 15 transport-engine checks, 9 endpoint-frame checks, 54 marking checks and 45 parent lattice checks. The engine and marking checks ran in both lanes. Frames and the parent lattice were checked separately once.

The two fresh certificate files agree byte for byte. All 108 complex enclosures overlap the archived results. All JSON values agree after accounting for the single additional archived engine-check hash, independently verified against the original file. The ordinary Windows engine output also matches those source bytes after normalizing line endings. Instrumentation fidelity tests the recorder. The two executions share the mathematical method.

Ordered column monodromies close with the recorded action at infinity. Swapping the first two leaves the nonidentity product [[−3,8],[−8,21]] even though every factor still has determinant one. Preserving orientation and order carries information that the determinant discards.

**C15 comparison.** A fresh run of the five v17 numerical stages used the eleven original bindings, 512 bits and 192 Taylor coefficients. It took 1,651 steps and 25 refinements. The four check groups passed 20 + 10 + 62 + 7 = 99 checks. All 58 complex quantities overlap the saved archive, including 20 endpoint components, 18 interval components and 20 assembled quantities. Some interval widths and printed values differ. This is one new period run against the original inputs. The v16 recorder was the paired experiment here.

**Joining the runs.** The original v17 assembly reads earlier matrices. A separate calculation therefore inserted the freshly returned v16 matrices and section vectors into the chain recurrence. Starting with a zero two-by-six matrix, advance Wᵢ = Mᵢ Wᵢ₋₁ + vᵢ bᵢ, where vᵢ is the archived vanishing-cycle column and bᵢ is the corresponding row of the cycle basis. All six chains close at infinity. Each of their nine finite coefficient pairs agrees exactly with the archived convention. Combining the coefficients with the new intervals yields overlapping surface periods. Both section products contain zero for P = (−1,−1,−3,1,0,1) and R = (0,−1,−5,3,2,1).

The split basis obtained from the rechecked parent gives the same four split periods within their enclosures. Evaluating the elliptic invariants gives a real sum near 1496.171426524596 with imaginary enclosure containing zero. The negative conjugate candidate is near −1,683,406.697. Under C9's inherited gluing, two-choice and period-marking arguments, exclusion of that conjugate selects the original β subgroup. An overlapping numerical value alone would not justify that deduction. The reference matrix again has determinant 1/12. The overall sign of the graph remains unresolved.

**Scope and next test.** The numerical gap for this v16 replay is closed under the original inputs. The geometric Picard and divisor arguments, identification of the cycles and normal functions, and validity of the underlying interval method remain dependencies. This is not a general Hodge proof. For the sign, obtain a single independently oriented nonzero period pairing on the actual model graph and compare it with both candidate signs. A coordinate convention alone cannot supply that observation.
