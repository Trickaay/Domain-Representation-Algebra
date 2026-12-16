# Which representation preserves the answer?

**Later checkpoint** · The [third study](TRANSFER.md) now includes the fresh integrations. The text below preserves the evidence available for the second study.

Richard Cross · Domain Representation Algebra · Observer studies, second experiment

[Interactive comparison](choice.html) · [Primary design](SELECTION-PLAN.md) · [Follow-up](COVERAGE-PLAN.md) · [Results](choice.json)

## The result in one example

Work in the four coordinates of the C11 marking, reduced modulo 3. Let B be the ordinary Gram measurement G below. The states zero and d = (1,0,2,0) have exactly the same four readings. They have different first coordinates. Their totals coincide. In fact, every state has total 2(Bx)₁ + (Bx)₄ modulo 3. This identity is a decoder that can be discovered before the next state is sampled.

A fifth reading of the first or third coordinate resolves the ambiguity for every task. A direct reading of the second or fourth cannot, because both vanish on d. The effect of adding a channel depends on its direction.

## Correcting the research sequence

The earlier page selected a tractable v0.20 question and left the later Hodge programme out of view. Its obstruction concerns the **auxiliary Prym pair**. The later construction uses a marked Jacobian route. C10 explicitly leaves the identification of the auxiliary pair with that product unestablished. No result about the first pair is transferred to the second.

| Record | What is carried forward | Evidence boundary |
|---|---|---|
| v0.13–v0.18 | Fixed surfaces, section lattice, cycle marking and bounded periods. A conditional existence argument for powers of the fixed models precedes the explicit search. | Geometric and arithmetic hypotheses remain in force. |
| v0.19–v0.23 | Auxiliary Prym splitting, modulus test, independent branch periods and energy certificates. | Separate from the marked product. The earlier matrix comparison remains scoped here. |
| C1–C3 | First Jacobian map, divisor lattice, a second pencil and elliptic factors. | The geometric inputs to the Jacobian construction are inherited. |
| C4–C8 | Pointed model, normalized differential, descent and determinant-cycle transport. | Summary from the context bank and C8. These computations were not repeated here. |
| C9–C10 | Original β subgroup selected among two possibilities. Conditional rational matrix ±M with determinant 1/12. The normalized determinant cycle is C_W/2 in the stated marking. | Global graph sign open. Gram preservation by itself does not prove the Hodge identification. |
| C11–C12 | Integral lattice and loaded periods, primitive starting cycles and section normal functions. | The lattice change and the archived numerical section coefficients were checked here. The geometric comparison is inherited. |
| C13–C14 | Analytic audit with partial execution, then a pinned-runtime example replay with 15 v16 and 10 v17 checks reported. | The subsequent successful examples leave the original partial record intact. |
| C15 | Two full v17 period runs reported, each passing 99 checks. All 58 saved-enclosure comparisons overlap. | Historical replay evidence. This study does not integrate the paths again. |

**Source distinctions.** The supplied Dual Channel Geometry and Hodge Context Bank Word document has a specific C3–C15 section and a sixth continuation item. R038 is a byte-level reconciliation of an early archive through selected v0.22 stages. The visual context ZIP preserves the v0.21–23 text and later physical work. Its version numbers do not delimit the C-series. The separate recovered R039 addendum carries the nested C1, v17 and v16 sources.

**New static checks.** The nested v16 and v17 archive hashes matched R038. All 16 and 20 respective listed member hashes matched. Reading the saved decimal balls with twice the displayed error, each of 36 finite monodromy entries contains a unique integer and imaginary zero. The nine ordered matrices have determinant one and their product closes with the recorded infinity matrix. Both six-entry section vectors match the parent on their declared grids. This checks the saved enclosures and conventions, without validating the process that produced the balls.

The sum of the two stored v17 real j intervals lies strictly inside (1496,1498) and the imaginary sum includes zero. Using the C9 equation 32r² + 140721r + 46875 = 0 and the formula

```
a(r) = (1461812992251264 r + 6194416520753792) / 3814697265625
```

the larger root gives a value inside the recorded sum interval and the smaller root gives a negative value. Exclusion of the negative candidate is decisive only under the C9 two-choice and marking hypotheses. Interval overlap alone cannot prove equality. The next numerical dependency remains a fresh v16 replay of the nine ordered loop transports and normalized sections. The expanded cycle support and descent to the rationals are separate questions.

## Arithmetic actually used

Use column coordinates in W's archived integral T basis. The product basis has the C9 factor order. The [exact check](marking.py) recovers the surface Gram matrix from C11 by a determinant-one change and compares it with the v16 parent record. It multiplies the archived split basis R by the product marking C to recover M.

```
G = [ 2 -6  2  0 ]         N = M⁻¹ = [ -6  0  0  4 ]
    [-6  0  0  4 ]                    [ -1  0 -1  1 ]
    [ 2  0  2  0 ]                    [ -1  0 -1 -1 ]
    [ 0  4  0 -2 ]                    [  0 -1  0  0 ]

Mᵀ G M = G_A        det M = 1/12        Nᵀ G_A N = G.
```

The direction is important. M goes from product to surface over the rationals. N is the integral map in the reverse direction for a chosen reference sign. The test reduces N, never rational M at a denominator prime. The synthetic bank N is a reference encoding. Availability as an instrument and its orientation are assumptions.

| Integral receiver | Smith factors | Rank mod 2 | Rank mod 3 | Rank mod 5 and 7 |
|---|---|---:|---:|---:|
| G | 2, 2, 2, 18 | 0 | 3 | 4 |
| N | 1, 1, 2, 6 | 2 | 3 | 4 |
| H = G/2 | 1, 1, 1, 9 | 4 | 3 | 4 |

The rank is the number of factors surviving in the chosen field because the integral basis changes have determinant ±1. Computing H over the integers is legal since all entries are even. If only Gx modulo 2 reaches the observer, every reading is already zero. No postprocessing can reproduce Hx from it in general. A different upstream measurement is necessary. At 3, all three banks annihilate the same direction. Even combining them cannot recover the first coordinate. These are properties of finite coordinate encodings, unrelated to smooth reduction or counting surface points at 2 or 3.

## How the observer makes a choice

**DRA difference.** Compare possible inputs x and x′ through d = x−x′. For a linear question T and receiver B, every pair with equal readings has equal answers exactly when ker B is contained in ker T. Equivalently T = L B for some decoder L. Necessity follows by applying L to equal readings. For sufficiency define L(Bx) = Tx on the image. The kernel condition makes it well defined, and a basis extension completes L. The triple-contrast example is the special case where all shifts by a common constant disappear.

**Before measurement.** The [decision module](selector.py) receives only the arithmetic, prices, coverage information and paired historical responses. Four independent past preparations form columns X of an unknown invertible matrix. Earlier outputs are BX and TX. Solving L(BX) = TX implies LB = T by right multiplication by X⁻¹. The observer never receives X, G, M, N, the instrument names, or any new reading. It tries subsets in increasing total price, then number of banks and anonymous index. The first successful subset supplies the decoder. It searches a supplied menu. It does not invent instruments, infer the user's objective or acquire calibration for free.

**After commitment.** [The evaluator](selection.py) scrambles the past preparations, bank ordering and output bases. It freezes all choices for a field before constructing the test grid. For each pool and task a separate exhaustive oracle enumerates state differences and all subsets, using a collision test instead of fitting. It then checks every selected decoder on every state. The four grids have 16, 81, 625 and 2,401 states. The digest for each field records the ordered prices, bank choices and decoders. It is a reproducibility check inside one program, not an externally timestamped blind trial.

## What changed the decision

**Shoshin.** Does the observer always need a faithful description of the entire interior? With direct marks available, 22 of 24 field–task settings had nonconstant targets. Five of those 22 admitted a strictly cheaper representation than full reconstruction. The ordinary pairing alone lost required information in seven. At 5 and 7 the ordinary pairing already sufficed for every target. All costs are assigned units. The choice of cheapest working instrument can change with different prices.

**Pinocchio.** Hold the apparatus and field fixed at 3. Change only the question from sum to first coordinate. A one-unit pairing suffices for the sum. A four-unit direct mark wins for the coordinate. Remove direct marks and the coordinate becomes impossible. The exact collision above survives every remaining bank. This supports task-specific selection for the tested finite linear family. The complete-state rival still works when available, at greater cost in those five settings.

Across six tasks, four fields, two equipment pools and twelve scramblings, there were 576 decisions. The 540 selected plans all reached the exhaustive minimum price, with zero errors over 446,796 state–task checks. The 36 correct abstentions concerned the full state, first coordinate and contrast at 3 without direct marks. Two tasks at 2 vanish identically and cost zero. The repeated scramblings are algebraically related. These checks are not independent samples from a physical population.

### Can the observer check the history too?

The [second test](calibration.py) removes the assertion that the earlier preparations span. Retain a four-dimensional ceiling. A stack of earlier bank readings and that question's reference labels has rank at most the preparation rank. Rank four therefore proves coverage. Rank below four is inconclusive. On fresh scramblings the observer selected 504 plans, proved 36 impossible and withheld judgment on 36. One historical first-coordinate witness, used only for the coverage test, resolved those 36 into usable plans. The witness never entered the new-state decoder. With one past preparation duplicated it deferred on all 576 controls. Incomplete coverage is a reason to defer under this rule, not a universal proof of impossibility.

### A failure the observer cannot rule out

The measurements x₁ and x₁+x₄ agree on the first three coordinate probes, yet only one directly gives x₁. Even a complete earlier calibration cannot guarantee that a later instrument has stayed fixed. A silent switch between these two produced 500 wrong answers among 625 inputs at 5. A nonlinear readout x₁+x₂x₃ passed every basis probe and failed on 400 inputs. Testing the sum of the second and third basis vectors would expose this particular rival.

Finally, M and −M have identical Gram action and determinant in dimension four. They give opposite responses on a nonzero oriented probe over the rationals. For N the first marked probe also distinguishes the signs at 3, 5 and 7, while characteristic 2 erases the distinction. No oriented geometric observation was supplied here. The actual graph sign remains unresolved.

**Next discriminator.** Before the unknown state arrives, interleave a known fourth-direction probe with a mixed second-plus-third probe in randomized order. Compare each response to its frozen prediction. The pair separates the two tested rivals under stable timing. An adversarial change after the last reference remains undetectable without a simultaneous witness.
