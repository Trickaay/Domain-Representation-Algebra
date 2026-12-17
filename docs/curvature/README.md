# Can an observer discover its geometry?

[Interactive comparison](index.html) · [Initial plan](PLAN.md) · [Search plan](FOLLOWUP.md) · [Cost comparison](COST.md)

Two instruments trace the same apparent circles. Both report the same rotation when a direction travels around the loop. One sits on a hyperbolic patch. The other sits on a plane with a distorted readout. What could the observer measure to tell them apart?

**Synthetic result.** A search over 120 candidate expressions found one that stayed consistent as the radius changed. It selected the signed curvature formula without receiving curvature labels. A flat instrument could imitate that relationship exactly. A separate distance measurement exposed the imitation whenever that channel remained trustworthy in the 128-shot trial. Even the best uncertainty estimate from repeats missed a bias shared by all channels.

## What was given and what was learned

The [geometry contract](../../contracts/geometry/README.md) distinguishes curvature regime from magnitude. Here a candidate K has units of inverse length squared, the sign selects the local regime, and |K| gives its scale. A result compatible with a plane is a resolution statement. It does not prove exact zero or determine global topology.

The observer knows a length unit, geodesic radius, signed orientation and which readings belong to the same apparatus. Each traversal takes the same time. The apparatus reports circumference divided by 2π, denoted S, and unwrapped changes in direction in turns. It supplies several independent shots at each setting. Its offsets and noise scales are hidden. The initial experiment gives the observer an identity. The follow-up searches for that identity from a finite menu. The two experiments have different evidence roles.

## The connection to the cyclic matrix

Let F, R and Z be the turns recorded on forward, reverse and stationary runs. The [cyclic operator](../../README.md) returns

```text
d = (R−Z, Z−F, F−R)
H = d₃ / 2              rotation that reverses with the path
E = (d₁ − d₂) / 2       motion common to both walks, relative to rest
```

A shared additive frame offset cancels. A rotation that accumulates equally during both walks survives in E. Curvature reverses the sign of H when the path reverses. A direction-sensitive instrument can do that too. Z is measured. An absent distance test is recorded separately.

On a constant-curvature patch, geodesic spreading satisfies S″ = −KS with S(0) = 0 and S′(0) = 1. The polar metric is dr² + S² dθ². Transport around a disk gives H = ∫₀ʳ K S(t) dt = 1 − S′(r) with our orientation and turn convention. Differentiating S′² + KS² gives zero. Its value at the centre is one, hence

```text
K = [1 − (1 − H)²] / S² = (2H − H²) / S² .
```

For background see [geodesic spreading and distance circles, §§34.3–34.4](https://math.colorado.edu/`sbc21/teaching/26fall/4230/lecture_notes/) and [Peskin on parallel transport and Gauss–Bonnet](https://math.nyu.edu/`peskin/gauss.pdf). These are standard geometric identities. The question tested here is whether this observer can select, estimate and challenge the relationship.

## Test 1 · Give the observer the identity and withhold the geometry

[Generator](worlds.py) · [Inference](infer.py) · [Scoring](study.py) · [Measurements and counts](results.json)

At r = 0.57 fit K from S and H. Predict the next two quantities without touching the larger ring.

```text
S(2r) = 2 S(r) [1 − H(r)]
H(2r) = 2 [2H(r) − H(r)²]
```

Check the first ring's S against the known radial scale, then both predictions. Finally check the shortest surface distance between two points on the larger ring a quarter turn apart. This last channel has independent noise. The distance is intrinsic to the surface. A straight line through an embedding would answer a different question.

The observer calculates standard errors from within-setting repeats. With independent size and rotation errors, the estimated variance of K is the sum of [(−2K/S) SE(S)]² and [2(1−H) SE(H)/S²]². All residual checks include prediction and measurement error, including the shared S in the first-ring check. These are first-order approximations. The three-standard-error bands are descriptive. A discrepancy exceeding 3.5 propagated standard errors flags a conflict. The E flag is recorded separately. No true K, geometry label or noise level enters the estimator.

Each row uses 120 matched systems, sharing noise across counterfactuals and using nested shot counts. Strong magnitudes range from 0.18 to 0.62. Weak magnitudes are 0.005. Each budget takes four channels at each radius plus one distance channel, or 9n readings for a complete test.

| Apparatus | 16 shots per channel | 128 shots per channel |
|---|---|---|
| Spherical | 119 spherical, 1 conflict | 120 spherical |
| Hyperbolic | 119 hyperbolic, 1 conflict | 120 hyperbolic |
| Plane | 15 flat-compatible, 102 unresolved, 2 false signs, 1 conflict | 100 flat-compatible, 20 unresolved |
| Weak curvature | 17 flat-compatible, 98 unresolved, 4 signed, 1 conflict | 96 flat-compatible, 16 unresolved, 8 signed |
| Flat, size imitation only | 119 conflicts, 1 unresolved | 120 conflicts |
| Flat, rotation imitation only | 120 conflicts | 120 conflicts |
| Flat, size and rotation copied | 119 conflicts, 1 false sign | 120 conflicts |
| Flat, all readings copied | 119 false signs, 1 conflict | 120 false signs |
| Plane with equal spin on both walks | 120 spin flags | 120 spin flags |
| Radially varying K | 120 conflicts | 120 conflicts |

**The plane target failed.** At 128 shots, the three-error band contained true K in 120/120 of each clean group. Only 100/120 planes met the planned 90% classification target requiring the entire zero-containing band inside ±0.035. The two curved groups passed. Mean absolute K errors were 0.00559 spherical and 0.00580 hyperbolic. The variable surface uses K(t) = ±(0.15 + 0.6t²) and an integrated radial equation. Its large-ring test failed before any separate distance was supplied.

**What broke the tie?** At 128 shots the two-channel imitations passed all 120 ring tests. The independent distance rejected all 120. If that channel was copied too, the records and decisions were identical to those of a curved apparatus. A conflict rejects a joint explanation. It cannot say which device lied. For the fully copied world the uncertainty band missed the underlying flat K in every case.

### Gyrovectors

For K < 0 the observer uses the previous [Möbius operation](../uncertainty/geometry.py) on a Poincaré ball of curvature −c with c = −K. Radial length L maps to coordinate norm tanh(√c L/2)/√c. For orthogonal positions x and y it predicts distance 2 atanh(√c ‖(−x) ⊕ y‖)/√c. The generator uses a separate half-angle formula. See [Ganea, Bécigneul and Hofmann, equation 6](https://proceedings.neurips.cc/paper/2018/file/dbab2adc8f9d078009ee3fa810bea142-Paper.pdf#page=3).

On the 128-shot hyperbolic cases the distance error averaged 0.00224 length units versus 0.06245 using the flat prediction √2 L. The curved calculation was closer in 120/120. On planes the flat calculation won on average. This supports the inferred metric in these simulations. Gyrovectors are one way to compute its predictions. A mathematically equivalent hyperbolic model gives the same distances.

## Test 2 · Withhold the identity

[Blind search](search.py) · [Follow-up experiment](adaptive.py) · [Ranks, uncertainty and decisions](adaptive.json)

Supply 60 fresh groups, each with three pairs of mean S and H and their estimated standard errors. The search sees no curvature, radius values or regime names. It compares expressions (aH+bH²)/Sᵖ for small primitive integer coefficients with the first nonzero coefficient positive, and p from zero to four. The score is the mean squared difference between two radii divided by the estimated variance of that difference. This asks how much the candidate moves compared with the variation the observer can measure. Lower is better. Pair comparisons within a group share observations.

| Candidate | Training score |
|---|---:|
| (2H − H²)/S² | 1.078 |
| (3H − H²)/S² | 5.341 |
| (3H − 2H²)/S² | 5.965 |

The winner scored 1.028 on 60 new groups without refitting. Mismatching sizes and turns between systems made the best score 38.811 and the search refused every candidate. The target was in the library. Primitive integers and the polarity convention fix a scale and sign that constancy alone cannot supply. The mapping from the selected expression to signed curvature uses the derivation above.

### Choosing a radius and number of repeats

On 120 further matched sets, the observer obtained 16 pilot shots per channel at each of three radii. It chose the cheapest fresh batch among 32, 128, 512 and 2,048 whose predicted three-error half-width was at most 0.003, or the most precise available choice. The priority was precision. These are estimates on new draws. The larger-ring and distance challenges of Test 1 are separate. The finer flat-compatible tolerance here is ±0.005.

| Group | Fixed 128 at 0.57 | Fixed 128 at 1.14 | Adaptive | Fixed 760 at 1.14 |
|---|---:|---:|---:|---:|
| Clearly positive | 120 | 120 | 120 | 120 |
| Clearly negative | 120 | 120 | 120 | 120 |
| Plane | 0 | 53 | 118 | 120 |
| Weak signed curvature | 4 | 83 | 118 | 120 |

The adaptive policy met the signed and plane targets. It issued one false sign and one unresolved call on planes. The two remaining weak cases were flat-compatible and unresolved. Bands contained true K for 119/120 of each group. The width target was achieved in 420/480. The 128-shot small-radius plane control had 119 unresolved and one false sign.

**Cost changed the conclusion.** Adaptive measurement averaged 712 final plus 48 pilot shots per channel across the four groups. A [retrospective fixed comparison](COST.md) spent the same overall average on the largest ring, reached the width target 450/480 times and got all 480 categories right versus 476 for the adaptive rule. These are four channels per shot. The fixed size came from observed costs. The comparison offers no evidence of an adaptive efficiency gain on this grid. [Comparison code](cost.py) · [Paired results](cost.json).

## Where the evidence ends

The observer selects a local constant-curvature description under a specified measurement contract. There is no independent verification of a physical substrate, global topology or a unique chart. A common time-even rotation is separable with the stationary control. A path-sensitive change shared across instruments can exactly imitate geometry. Repeats estimate random error and can be extremely precise about a biased reading.

**Next discriminator.** Exchange the distance reader between two apparatuses and rotate the local frames independently. If the inferred discrepancy follows the reader, challenge its calibration. If it stays with the location, compare a second path through the patch. Include an exact shared-distortion control where attribution should remain unresolved.

## Replay

Use Python 3.10+ with assertions enabled from the repository root. The commands check recorded results and the offline page without modifying them.

```sh
python -B docs/curvature/study.py
python -B docs/curvature/adaptive.py
python -B docs/curvature/cost.py
python -B docs/curvature/build.py
```
