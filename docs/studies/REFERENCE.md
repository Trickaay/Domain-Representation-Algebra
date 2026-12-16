# Can two imperfect observers build a reference?

Richard Cross · Domain Representation Algebra · Fourth study in this observer series

[Interactive study](reference.html) · [Design](REFERENCE-PLAN.md) · [Readout error plan](NOISE-PLAN.md) · [Results](reference.json) · [Interval results](orientation.json) · [Earlier replay](TRANSFER.md)

**Result.** In this model each observer can discover the other’s unit interval by varying two inputs and reading just its own return. The interaction supplies the standard. Every shared measurement still permits a different interpretation in an outside coordinate system. C9 has a smaller ambiguity. Once its two candidates and markings are fixed, one sign-sensitive bit suffices.

## 1. Where would the reference come from?

**Shoshin.** Remove the premise that an observer must already know its own zero. Ask instead which inputs the interaction itself singles out, and which changes of frame preserve all replies.

The simulation uses scalar states measured in arbitrary common units. Both sensors are imperfect. Their signed nonzero gains and constant biases are hidden. An experiment prepares x and y, applies an interaction and returns a single state z to both sensors. The four recorded raw values are

```
u = p + g x       v = q + h y
r = p + g z       s = q + h z
```

Inputs are controllable in raw coordinates. Pairing of simultaneous probes, stable input and output frames, and a shared returned state are supplied assumptions. The observer receives no latent values, external units, operation labels or target output. The simulator selects four corners using scaled coordinates −3 and 2 on one input, −4 and 3 on the other. Zero and one are absent from these preparations. The learner sees the raw corners, and the scorer alone knows their latent labels.

For each response independently, fit a multi-affine polynomial F = Auv + Bu + Cv + D. The mixed coefficient A is the corner difference of differences divided by the signed product of the input spans. Four distinct rectangular corners determine all coefficients in this family. Insufficient coverage returns a refusal. The observer looks for fixed points and for absorbing and identity inputs. Many other families fit four observations.

| Interaction in the simulated frame | Distinguishing test | Recoverable in that model |
|---|---|---|
| z = (x+y)/2 | r = u and s = v along a whole line | Matching readings between instruments |
| z = x+y | r = u and s = v at one pair | Shared additive zero |
| z = xy/κ, with unknown signed κ ≠ 0 | Absorption and identity on both sides | Zero, unit and direction relative to κ |

A unique common fixed point of an arbitrary affine law only singles out a fixed point. Interpreting it as an additive identity requires the additional identity property. Likewise, the two diagonal fixed points of multiplication are insufficient by themselves. The test varies the other input.

### The reciprocal measurement

For a product the returns can be written exactly as

```
r = p + (u−p)(v−q)/(hκ)
s = q + (u−p)(v−q)/(gκ).
```

For either fitted polynomial with nonzero mixed coefficient, its two slopes vanish at p = −C/A and q = −B/A. Check that the absorbing returns are p and q respectively. The striking cancellation is that the first receiver's own gain g disappears from its mixed coefficient. Its reciprocal is **the second instrument's signed unit displacement hκ**. The second receiver obtains gκ the same way. Exchange the two values. The identity levels are p + gκ and q + hκ. Both endpoints can now be tested by interventions. Normalized readings (u−p)/(gκ) and (v−q)/(hκ) represent x/κ and y/κ.

For example, let p = 7, q = −4, g = 2, h = −3 and κ = 3. The mixed coefficients are −1/9 and 1/6. The instruments independently reconstruct unit readings −13 and 13 on their partners. In the interactive example raw inputs (19,5) represent (2,−1) in local units. The product returns (−5,14), two readings of the same local value −2.

**DRA check.** Form a triple of two normalized returns and a prediction from the proposed operation. Evaluate (b−c, c−a, a−b) and also check each raw prediction. A common discrepancy added to all three lanes is invisible in these differences. Their sum vanishes by construction. The prediction is model-derived. A third independent calibration is still absent. In the experiment the raw fits are tested on held-out pairs, and the proposed algebra is checked separately against the inferred marks.

### Pinocchio · What could fool both receivers?

For any t and nonzero λ, replace every state X by t+λX. Each instrument uses gain g/λ and bias p−gt/λ, with the analogous change on the other side. Replace the law L by

```
L′(X,Y) = t + λ L((X−t)/λ,(Y−t)/λ).
```

All four raw readings stay identical. This is also an induction proof for adaptive experiments. Equal histories select the same next raw intervention, which produces identical returns. Randomized policies have the same property with matched random choices. The twins have shifted or reversed *external* reference values. If the zero of the law is known by premise to equal a particular external zero, the translated alternatives are excluded by that premise. A change of scale or sign can still survive. If κ itself is a trusted signed external unit, the product transfers that standard.

One outside point can be fixed by a nontrivial reflection or rescaling. Two distinct labelled values determine an arbitrary real affine calibration. When only the choice of direction remains, a single signed displacement is enough. This distinction is the bridge to C9.

### What ran

[reciprocal.py](reciprocal.py) uses exact fractions, four possible gains on each instrument, three bias pairs and three signed scales. The 144 settings are a deterministic grid. The 16 held-out input pairs per law are separate from the four fit pairs. Some later checks intentionally repeat values. Counts are checks, without a statistical independence claim.

| Test | Outcome |
|---|---|
| Three laws, two returns per held-out pair | 13,824 of 13,824 predicted exactly |
| Remove the partner’s return during product fitting | 288 of 288 partner unit intervals recovered |
| Choose new absorption and identity probes | 576 of 576 consistent |
| Underfilled or repeated calibration rows | 288 refusals |
| Displace only the additive origin | 144 conflicts with the product origin |
| Change one return or perturb both by opposite hundredths | 144 detections in each exact test |
| Translate, reflect or combine translation and rescaling | 432 indistinguishable twins, including 2,592 feedback steps |
| Supply only an external zero | 144 twins survive |
| Supply an ordered external 0 and 1 | All 432 tested twins separated |

A deceptive higher-degree law adds (x+3)(x−2) to the product in local units. It passes every training pair, then fails at the recovered unit. A second law adds the product of x−j over j in {−3,−2,0,1,2,3,4}. It passes training, all scheduled held-out pairs and all four chosen interventions in every setting. The extra probe (5,1) exposes it in all 144. This extra probe uses knowledge of the rival. A finite schedule cannot exclude arbitrary functions.

### Readout error

In ascending raw-input order the sign of the mixed difference is the sign of the partner's unit displacement. Four additive errors bounded by ε move this contrast by at most 4ε. Certify only when the measured absolute contrast exceeds 4ε. The bound holds over the continuous error box by the triangle inequality. Counts below enumerate the 16 extreme assignments for each single receiver and setting.

| ε in raw units | Certified | Withheld | Wrong among certified | Reversed without guard |
|---|---:|---:|---:|---:|
| 0.01 | 4,608 | 0 | 0 | 0 |
| 1 | 4,464 | 144 | 0 | 0 |
| 2 | 4,080 | 528 | 0 | 48 |

**SUPPORTED_EDGE** for the internal reference under the tested law and the bounded direction rule. **REJECTED_EDGE** for recovering an arbitrary outside frame from these interactions alone. Noisy input positions, unknown error bounds, nonlinear sensors, and reliable estimates of the unit magnitude with noise remain open.

## 2. How little oriented information separates the two C9 maps?

This is a separate application to the historical mathematics. It assumes C9's two-candidate argument, including the selected subgroup, the period marking and the hypotheses behind the rational Hodge endomorphism calculation. It uses the C11 surface marking and the v17 intervals from the local replay linked in the third study. The synthetic observer supplies none of these hypotheses.

Use W basis columns t₁ through t₄ and the ordered product basis (a⊗c, a⊗d, b⊗c, b⊗d), plus factor first. In [marking.py](marking.py) M = RC. For Γ = H* (P_d)₍*₎ /48 the candidates are ±M. Here H* denotes pullback and (P_d)₍*₎ pushforward. With column coordinates the signed pairing matrix for +M is

```
        ⎡ 0  −1  −1   6 ⎤
G M  =  ⎢ 1   0   0   0 ⎥
        ⎢ 0  −1  −1   0 ⎥
        ⎣ 0  −1   1  −4 ⎦ .
```

Take e₁ = a⊗c. Then M e₁ = (−1/6,0,1/6,0)ᵀ and t₂ᵀG = (−6,0,0,4). The scalar **q = ⟨t₂, Γ e₁⟩** is +1 for +M and −1 for −M. Before dividing by 48 it is ±48. The graph intersection is a proposed oriented measurement. Evaluating the two candidate matrices predicts its outcomes.

* **Information.** Two survivors require at least one bit. The sign of q supplies that bit. This assumes trusted relative orientations of the slots. An unmarked sign can be moved into either slot.
* **Magnitude.** Every pairing on integral source and test vectors is integral because GM is integral. A unit is the least nonzero absolute value in that class. Rational rescaling removes any absolute minimum.
* **Residue.** Modulo two the normalized signs coincide. Modulo three they differ. For the raw multiple, 2, 3 and 4 all divide 96. Modulo five the two residues are 3 and 2. This differs from the earlier task of choosing a subgroup.
* **Controls.** Seven of the 16 entries vanish, seven have magnitude one. Replacing M with −M leaves the Gram equation, determinant 1/12 and fourth tensor power unchanged. [signed.py](signed.py) transports the probes through 32 pairs of independent integral basis changes. A fixed array index would represent a different probe after a generic change of basis.

### Comparing the forms with explicit orientations

**Supplied.** C3 gives P*Ω_S = −4η Ω_A/√m with Ω_A = (dx₊/y₊) ∧ (dx₋/y₋). Lowercase m denotes C3’s scalar called M there. C8 gives d = −9kr, the twist divisor √d on the form, H*Ω_E = −8i Ω_W and degree 144. Use the unhalved forms throughout. Hence H₍*₎Ω_W = 18i Ω_E. The adjoint of Γ on the W form is

```
Γ† Ω_W = K Ω_A,       K = −3i η /(2 √m √d).
```

**Choices made for this calculation.** Take C9’s r = (−140721+√19796399841)/64, i in the upper half-plane, √d positive, √m positive imaginary and each first dx/y period with positive real part. Hold the W marking fixed. The chosen embedding gives η < 0, m < 0, d > 0 and K > 0. The recorded period ratios alone allow both cycles of one elliptic factor to be reversed together.

**Derived.** From the four [saved split intervals](orientation-input.json) u, form τ₊ = u₃/u₀+3 and τ₋ = u₂/u₀+1. Use C3's coefficients aᵢ = −3Jᵢ/(Jᵢ−1), bᵢ = −2Jᵢ/(Jᵢ−1), with Jᵢ = jᵢ/1728. For the Weierstrass lattice ω(1,τ) and y = ℘′/2 the equations are g₂/ω⁴ = −4aᵢ and g₃/ω⁶ = −4bᵢ. Therefore ω² = 3g₃/(2g₂) and the full first dx/y period is 2ω. The implementation checks both equations, the j values and the C3 scalar identities for interval compatibility. The convention follows the Weierstrass differential equation in NIST DLMF §23.3. FLINT supplies lattice invariants.

Set Z = K(2ω₊)(2ω₋). Compare Z times (1,τ₋,τ₊,τ₊τ₋) with ±Cᵀu. The fourth reference component uses the saved u₁ directly. For the first entry alone, the real parts have opposite signs. The numerical factors are K ≈ 0.02366460343 and 2ω₊ ≈ 2.39622264526 − 3.50247795563i with the other first period consistent with its conjugate.

| Component | Transported period, rounded | +M reference, rounded |
|---|---|---|
| a⊗c | 0.42618139947 | −0.42618139947 |
| a⊗d | −0.08452545652 + 0.37334288847i | 0.08452545652 − 0.37334288847i |
| b⊗c | 0.08452545652 + 0.37334288847i | −0.08452545652 − 0.37334288847i |
| b⊗d | −0.34381947534 | 0.34381947534 |

**Interval result.** At 512 bits, all four entries overlap −Cᵀu, with absolute sums below 10⁻⁴⁰ and absolute differences from +Cᵀu above 0.65. Under the inherited two-candidate argument, exclusion of +M selects **−M for these choices**. Overlap alone would be insufficient. The comparisons use the same split periods to derive the two τ values and the reference vector. They are correlated consistency checks. The sign test comes from the oriented scale.

Changing one cycle pair re-marks the source. Changing one root changes the chosen lift of the map. Either reverses the comparison. Of 16 combinations, eight select each sign. This split is a symmetry check, with no probability interpretation. Reversing both elliptic pairs together leaves the product unchanged.

**UNRESOLVED.** No independent historical orientation of all these choices or direct signed intersection of the original graph was recovered here. C11–C12 fix surface-side conventions. They leave the product-side sign question separate. The historical ± remains until a matching signed lift and product marking are documented or measured. This calculation gives no new proof of the underlying geometric inputs or of the general Hodge conjecture.

## 3. What would change the conclusion?

For the sensors, carry a single directed displacement through a third, independently calibrated channel and compare it with the inferred unit direction. Repeat after a change of response. Keep the common offset question separate. For C9, orient the actual product cycle and graph independently of the predicted matrix, then compute its intersection with t₂. A raw +48 selects +M, −48 selects −M, and any other value challenges the marking, degree normalization or two-candidate assumptions. An unsigned magnitude leaves the question open.

[Build and interval replay instructions](README.md) · [Interval program](orientation.py) · [C9 pairing program](signed.py) · [Exact synthetic experiment](reciprocal.py)
