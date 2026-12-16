# Two observers, one exchange

[Interactive experiment](index.html) · [Simulation](transport.py) · [Complete results](results.json) · [Earlier closure study](../../experiments/closure/README.md)

**Question.** Can each observer decide whether its own representation is adequate, then independently recover the transformation to the other observer's readings?

The two failures below call for different actions. When one local record has two different replies, the observer needs more information. When a reversible coordinate change hides a quadratic from a small search, it needs a more expressive description.

## Reproduce offline

Use Python 3.10 or later from this directory. No external packages, source archives or network access are needed.

```sh
python -B transport.py
python -B build.py
```

The first command compares all newly computed records with `results.json`. The second checks the page and counts against the saved trials. For an intentional revision, add `--write` to each command in the same order and inspect both differences. The [initial design](PLAN.md), [sign follow-up](FOLLOWUP.md) and [validation amendment](AUDIT.md) record the sequence of decisions.

## What the observers receive

All data are synthetic and dimensionless. Each probe holds its state fixed for an exchange. Both observers assume exact signed measurements, reproducible preparation, matched requests and a time-independent linear map through zero. They can explore a local catalogue before paying for a partner reply. Each direction selects its own input basis from its own readings. The simulator supplies a fresh paired response on request. The learners never receive the hidden matrix, their partner's fit or the direction of a known shear. Truth matrices enter scoring only.

A and B use the same algorithm with different local inputs. Independence means separate fits and separate choices of probes. Both still depend on shared pairing and on the experimental model.

## Experiment 1 · Should I measure more?

The cyclic reading of `(a,b,c)` is `(b−c,c−a,a−b)`. Two entries determine the third, so the observer stores only the first two. Call this two-row operator D. The invisible direction is the vector e = (1,1,1).

A deterministic linear predictor of the partner's contrasts exists exactly when `D T e = 0` for the interaction T. Necessity follows by comparing x and x + e. For sufficiency, any two local preparations with equal contrasts differ by a multiple of e. The partner's contrasts are then equal, so the prediction is well-defined on the entire contrast space. This proof is an external check. The learner never evaluates T directly.

In each direction the observer finds two distinct commands with equal local readings and requests both returns. When they disagree it selects the first extra sensor that separates the same pair. A scalar responding to e completes the three-dimensional reading. A bank of redundant contrast sensors cannot do that. The same sensor choice becomes part of the partner's requested output. A fit on the selected local basis gives the map of **measured coordinates**. It need not equal the apparatus matrix in a hidden basis.

The simulator uses the 27 triples in {−1,0,1}³ for local exploration. It composes six coordinate permutations with four nonzero shear sizes for the mixing cases. It uses six permutations and their global negatives as controls. The second grid has 98 new preparations with maximum absolute coordinate 2.

| Outcome | Mixing | Control |
|---|---:|---:|
| Interactions, two directions each | 24 | 12 |
| Directed decisions to expand | 48 / 48 | 0 / 24 |
| Paired requests per direction, including the initial two | 5 | 4 |
| Correct new returns | 4,704 / 4,704 | 2,352 / 2,352 |
| Refusals with redundant sensors only | 48 / 48 | 0 / 24 |

A request count excludes local sensor readings and offline scoring. It includes repeated requests. One additional independent scalar is minimal here because the missing dimension is one. The protocol makes no claim to minimise the total number of exchanges.

**Shoshin control.** A change of frame can preserve every requested output while leaving the common level unobservable. In the control cases no new channel was necessary. With time variation, noise or a faulty pairing, a collision alone could have other causes.

## Experiment 2 · Should I change my description?

The simulator generates 25 records `(1,−uv,u,v)` for integer u and v from −2 through 2. Each observer receives them in a different coordinate system. The 24 pairs use permutations, sign changes and a shear of size ±2, alternating which observer has the more complicated coordinates. The synthetic generator deliberately imposes a split quadratic. The learner receives no target polynomial.

Each side fits the ten homogeneous quadratic monomials over the rationals. The nine-dimensional row span leaves a single independent relation. Divide its integer coefficients by their greatest common divisor. If any primitive coefficient has magnitude above one, no nonzero homogeneous quadratic in these collected monomials with ternary coefficients fits the observations. This limit concerns the dictionary, not the three carrier symbols. Repeating terms or adding intermediate variables could encode the same operation differently.

For the first pair the observations lead to

$$u_0u_1+u_2u_3=0,\qquad y_0y_1-2y_1y_2+y_2y_3=0.$$

Let X and Y have four paired readings as columns. A selects four independent local readings by rank gain and learns `F = Y X⁻¹`. B chooses its own four probes and fits G independently. In the first case, A recovers `y₀ = u₀ + 2u₂`, while B recovers `u₀ = y₀ − 2y₂`. The other coordinates agree. Substitution removes the extra terms exactly.

- All 48 directed maps agreed with their hidden relative maps. The two independently learned maps composed to the identity in every pair. Pulling back the quadratic gave the other form up to sign.
- The observer with a limited ternary dictionary identified the failure in all 24 pairs. Its partner retained the smaller dictionary. The local tests accepted 384 new valid records and rejected 384 displaced records. The map itself remained predictive for both groups.
- Restricting preparations to a plane gave rank two. Both observers declined to infer a full four-dimensional map in all 24 pairs.
- The fifth paired reading was chosen from local inputs so it could replace any of the four calibration vectors and preserve full rank. Equivalently, it has a nonzero coefficient on every fitted basis vector. Shifting the first coordinate of any one calibration return by one was caught in all 192 trials. This amended check extends the original targeted test. Multiple offsets can cancel.

## When both observers agree and are wrong

**Pinocchio control.** Negate every paired return in both directions. The learned pair becomes `−F,−G`. Its round trip is still the identity. A homogeneous quadratic satisfies `q(−x) = q(x)`, so the relation check still passes in all 24 pairs. The meaning of “wrong” here refers to the simulator's recorded physical sign convention.

When the only alternatives are F and −F, each observer can pick a predicted nonzero component and request one independent sign bit. A correctly calibrated witness resolved all 48 direction choices. Magnitude and a missing reading leave the sign ambiguous. A witness routed through the same sign reversal reinforced the wrong answer every time. The witness is an extra assumption, not a consequence of interaction.

## Scope and next test

The split form connects this controlled example to the earlier Hodge investigation. These synthetic records provide no new period measurements or determination of the archived C9 sign. The calculations do not construct an algebraic correspondence. The next test would remove guaranteed pairing and introduce clock drift. The observer would need to distinguish a bad match from a missing measurement before expanding its representation.
