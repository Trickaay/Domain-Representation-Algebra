# Two observers swap places

[Try the swap](index.html) · [Initial plan](PLAN.md) · [Balanced follow-up](FOLLOWUP.md) · [Recorded results](results.json) · [Balanced counts](balanced.json)

**What they recovered.** Within the simulated instrument family, each observer predicted the other site's local curvature in units of a repeated loop. Each learned how to express the other observer's vectors in its own frame. Swapping locations separated the two programmed fault types. If every available channel shares a compatible distortion, the observers cannot tell that they are both mistaken.

The [previous experiment](../curvature/README.md) used a known length unit and a direction convention. Here the observers share a procedure. Neither receives a calibrated ruler, a compass, the other frame, a noise level or the true geometry. Matched probe identities, the ratio between two radii, a reproducible traversal order and right-angle construction are supplied. The [unpaired clock study](../unpaired/README.md) tested event matching separately. It is not assumed to solve noisy event matching here.

## What is measured

A starts at X and B at Y. Each local patch has constant Gaussian curvature K. The observer can trace a small geodesic circle of radius r and another of radius 2r. The first sensor reports reduced circumferences (circumference divided by 2π) with an unknown offset and positive gain. Subtract the reading for zero length and take a ratio

```text
c = [reading(2r) − zero] / [2 (reading(r) − zero)] .
```

Within the tested range, the [geodesic doubling law](../curvature/README.md) gives c = cos(√x) for x > 0, c = 1 on a plane and c = cosh(√−x) for x < 0, with **x = K r²**. The observer inverts these expressions. Absolute K needs a length unit. Replacing r by 3r and K by K/9 preserves all dimensionless ratios. Dividing the unknown length gains by three also preserves the raw noiseless lengths. A flat-compatible result states the resolution of the test.

The second sensor reports a transported pair of independent tangent arrows and an origin in an unknown affine frame. Use a matched forward loop F, reverse loop R and stationary reference Z for each vector. Apply the [DRA cyclic matrix](../../README.md) to the three readings component by component.

```text
d = (R−Z, Z−F, F−R)
odd  = d₃ / 2            = (F−R) / 2
even = (d₁ − d₂) / 2     = (F+R) / 2 − Z
```

Subtract each measured origin and place the two resulting columns side by side. Multiply on the right by the inverse stationary basis. For ideal transport through angle θ, the even operator equals (cos θ − 1)I and the odd operator is a change of basis of the quarter-turn operator times sin θ. The observer compares one plus half the trace of the even operator with cos(2π(1−c)). This is a holonomy check. Its cosine alone loses the sign. An ordinary scalar test can miss a reflection even when the predicted odd operator changes. See [Peskin on parallel transport](https://math.nyu.edu/`peskin/gauss.pdf).

A third sensor measures the shortest surface distance between two points one quarter turn apart on the outer ring, divided by its own reading of the outer radial leg after zero subtraction. Its scale and offset are independent of the circumference sensor. In local units its prediction is distance(x,2)/2. The negative-curvature branch uses [Möbius displacement on a Poincaré ball](../uncertainty/geometry.py), while the generator uses a half-angle formula. Other coordinate descriptions of the same metric can agree. See [the hyperbolic distance formula](https://proceedings.neurips.cc/paper/2018/file/dbab2adc8f9d078009ee3fa810bea142-Paper.pdf#page=3).

## A prediction before either observer moves

The handoff provides matched, repeated, noncollinear probes at a common location. Their true coordinates are hidden. Each observer measures vectors as y = Mv + b + noise. M can scale, shear, rotate or reflect. Given triples of readings, the columns formed by subtracting the first point from the others give two matrices U and V. Fit T = V U⁻¹ and offset t = v₀ − Tu₀. Exact collinearity forces refusal. A fits B→A using three events. B fits A→B using three **different** events. Neither receives the other fit. Four further matched events test each direction.

Each observer estimates x from the remote packet. It predicts the peer's odd operator in its own frame by T O T⁻¹. Offsets drop out of vector differences. The maps, remote estimates and predictions are fixed before the second readings. The transport here translates between instrument coordinates under a repeatable alignment protocol. It does not reconstruct an arbitrary connection between distant patches.

## First experiment

[Measurement simulator](lab.py) · [Observer](observer.py) · [Scorer](study.py)

In each of 120 matched worlds the readers swap positions, preserving the site and reader identities. Each visit uses 24 independent repeats of each setting. There are 480 visits, 240 directed transfers and 960 held-out point predictions. The same random draws are reused between rival explanations. These counts are related, not independent replications.

| Test | Ordinary noise | Four times the noise |
|---|---:|---:|
| Correct regime and both checks passed | 478/480 | 464/480 |
| True x inside three-error band | 477/480 | 477/480 |
| Held-out affine errors ≤0.025 local units | 960/960 | 957/960 |
| Correct relative handedness | 240/240 | 240/240 |
| Predicted odd operator within 0.05 | 240/240 | 240/240 |
| Swapped estimates agree within combined bands | 237/240 | 237/240 |

Mean held-out coordinate error was 0.00184 compared with 2.595 using the incoming numbers unchanged. Mean odd-operator error in Frobenius norm fell from 0.42117 to 0.00184 after frame translation. Both ordinary-noise conflicts were on planes. At four times the noise there was one conflict and 15 unresolved cases.

The observer estimates standard errors from the repeated readings and propagates them to x and the two check residuals using first derivatives. A band excluding zero names the sign. A zero-containing band must fit inside ±0.025 for flat compatibility. Otherwise the sign remains unresolved. A loop or distance residual above 4.5 estimated errors overrides a classification. An absent distance channel stays untested. A separate 0.05 operator threshold checks the frame prediction. These are finite experimental choices. The bands describe repeat variation and can miss systematic bias.

## What the swap can distinguish

**Shoshin.** One anomalous reading at Y can belong to B or to the site. The first packets are identical under these rivals. After swapping, an anomaly at X with B follows the reader. An anomaly remaining at Y with A follows the site. The rule checks which two of the four visits failed. Other patterns can remain unresolved. With multiple faults, a location pattern need not identify the underlying cause.

The initial 120/120 results in both fault families had an assignment imbalance. No negative-curvature site received the programmed site fault. The [follow-up](balanced.py) crossed all nine ordered sign pairs with both fault choices and ten fresh seeds each. It kept the original equations and thresholds.

| Balanced test | Outcome |
|---|---:|
| Clean local classification | 718/720 correct, 716/720 bands contained x |
| Nonlinear ring error follows a reader | 180/180 located |
| Same error stays at one site | 180/180 located |
| Reflect A after fitting, curved destination | 120/120 detected by operator, 0/120 by scalar checks |
| Reflect A after fitting, flat destination | 0/60 detected by operator or scalar checks |
| Flat apparatus copies curved rings and loops | 480/480 curved imitations rejected by the distance check |
| Flat apparatus also copies the distance channel | 0/480 curved imitations rejected |

On an ideal plane the odd loop operator is zero. Conjugating zero gives zero in either frame. An extra pair of noncollinear transferred arrows could reveal the remount. This is a missing observable, distinct from zero curvature having been proved.

**Pinocchio.** The complete imitation assigns the same measurement function to a physically different synthetic world. The generator asserts equality of every observed packet and, in the first grid, every decision. The observer can detect failed predictions and can state that a fully shared error remains possible. It cannot infer which of two identical records is genuine. A compatible result always leaves absolute identification open.

## Reproduce

Run these read-only comparisons from the repository root with Python 3.10+ and assertions enabled. No additional packages or network are needed.

```sh
python -B docs/exchange/study.py
python -B docs/exchange/balanced.py
python -B docs/exchange/build.py
```

**Next experiment.** After the swap, let the observer choose between another loop and exchanging two independent directions. Test whether it learns to request the latter on flat patches. Keep the choice hidden from the generator and retain a complete-copy rival.
