# Which part changed?

[Try the experiment](index.html) · [Initial plan](PLAN.md) · [Observer](observer.py) · [Generator](run.py) · [Saved outcomes](results.json)

An observer hears a louder signal. Did its reader change, did the link amplify more, or did the source get stronger? A longer passive recording need never tell them apart. A useful experiment makes the three explanations predict different readings.

**Synthetic evidence.** The observer learns the scale of repeat variation, the source reference and the probe sequence. It receives the stage model, a stable calibration period and permission to change the inputs. It gets no labels, true noise scale or change size. This experiment measures repeatability and decisions under that model. It cannot infer an arbitrary cause from noise alone.

## The smallest intervention in the stated menu

Use signed dimensionless readings in a fixed frame. The mean response is `b + g(sp + q)` with reader offset b, positive link gain g, positive source scale s, signed drive p and an independent injection q just upstream of the link. Each shot adds independent Gaussian reader error. Parameters stay fixed within one trial except for the stated single change. The observer estimates s as the difference between drive and null readings divided by the difference between unit injection and null readings. Write q = r times that estimate.

Ordinary operation uses (p,r) = (1,0). For a sustained shift of size Δ at that setting, the possible shifts at a probe are Δ times **1, p+r, p** in the order reader, link, source, assuming exact calibration. For zero-mean independent fluctuations use **excess variance**, with the same factors squared. All three worlds receive identical live histories, down to the random draws. Repeating that setting cannot resolve the stage.

| Additional setting (p,r) | Shift factors | Excess variance factors |
|---|---|---|
| Reverse (−1,0) | +1, −1, −1 | 1, 1, 1 |
| Clamp (0,0) | +1, 0, 0 | 1, 0, 0 |
| Reference alone (0,1) | +1, +1, 0 | 1, 1, 0 |
| Reverse plus reference (−1,1) | **+1, 0, −1** | **1, 0, 1** |

The [search](observer.py) partitions the surviving causes at every allowed setting. It minimises the worst number of extra settings, then the sum over causes. Remaining ties use tuple order. It excludes the combined high output (1,1). For a mean shift only the last row separates all three in one step. For scatter every row has at most two distinct outcomes. The last row and a conditional clamp take one or two extra settings, averaging 5/3 for equal stage weights. Other first probes tie for scatter. Without injection the link and source coincide at every drive. A fractional setting (½,¼) would give ideal excess variance factors 1, 9/16 and 1/4. Resolving those levels would require a quantitative variance test. Its finite-sample performance is untested.

Here zero means the **change relative to that setting's baseline** vanishes. The residual can be small while the physical reading is nonzero. A skipped clamp is missing. A quiet screen means the data passed the two thresholds. An unresolved decision means the observer could not assign a stage.

## Why the cyclic matrix needs its third reading

Take L, R and Z as the baseline-subtracted live, reversed-with-reference and clamped readings. For this algebraic extension alone allow additive contributions B (reader), C (link), S (source). Use sign e = −1 for signed shifts or +1 for independent excess variances. Then

```text
(L, R, Z) = (B+C+S, B+eS, B)
A(L,R,Z)  = (R−Z, Z−L, L−R) = (eS, −C−S, C+(1−e)S)
S = e(R−Z)       C = L−Z−S       B = Z
```

The [DRA cyclic operator](../../README.md) cancels a reader-only change exactly. A stable reader and a reader shifted equally at all settings can give identical cyclic differences. **Retain Z** and all three components are identifiable in this ideal additive model. For example a link shift of two and a simultaneous reader and source shift of one each both give (L,R) = (2,0). Their Z readings are zero and one. This is why the single-cause minimum does not generalise to mixtures.

[Exact check](cyclic.py) covers 125 signed and 27 nonnegative variance triples. This calculation is separate from the single-cause classifier. It assumes perfect cancellation, no correlated fluctuations and additive component effects. Simultaneous multiplicative changes can introduce cross terms.

## What the observer actually learned

Each of 160 systems receives three pilots of 64 shots and five settings with 64 baseline shots plus 199 batches of 16 per setting. That is **16,432 calibration shots per system** before a 16-shot live batch. In the flat run the mean absolute relative reference error was 0.46%. For each setting take the 198th smallest of 199 absolute batch-mean deviations from its baseline, and separately the same rank of sample standard deviations. The supplied 99% target is marginal for each score. These thresholds describe repeated healthy observations. They are not posterior probabilities of a particular cause.

At a live alert, excess scatter takes priority. Under the mean model a probe must agree with exactly one predicted change within the combined widths. Excess scatter on that probe leads to refusal. The scatter branch follows the above/below-threshold pattern. That binary choice can mistake a weak signal for an absent one.

| True change in baseline noise units | Correct | Wrong | Quiet | Unresolved | Extra 16-shot batches over all 480 |
|---|---:|---:|---:|---:|---:|
| Shift ±2σ | 447 | 4 | 0 | 29 | 480 |
| Added jitter 3σ | 475 | 2 | 3 | 0 | 796 |
| Shift ±0.45σ | 13 | 3 | 393 | 71 | 87 |
| Added jitter 0.75σ | 43 | 68 | 366 | 3 | 133 |

Each row comprises 160 matched triples, with shared calibration and live draws. A correct call needs both the mode and stage. Of 5,120 held-out stable batches, 5,065 passed the mean screen, 5,073 passed scatter and 5,018 passed both. Of the 102 alerts, 53 remained unresolved and 49 received a false attribution. No claim of 480 independent systems or universal error rates follows.

### Shoshin and Pinocchio checks

Start with unchanged data and retain the competing explanations. A faulty injection path can change the response factor to p+2r in the ideal limit. It then looks exactly like a reader shift at both the live and chosen reversed setting. The observer called 159 of 160 such faults a reader shift and one a change in link scatter.

The [exploratory confirmation](FOLLOWUP.md) repeats positive calls and challenges repeated reader shifts at zero input. It left all 102 quiet alerts unresolved and reduced the 160 false fault assignments to one. It also lost 35 correct clear shifts and four correct clear scatter calls. For weak scatter, only ten correct and 14 wrong remained. The confirmation policy increases the clear shift cost from 480 to 1,538 extra batches and clear scatter from 796 to 2,070. [Complete counts](confirmation.json).

A second [exploratory study](BUDGET.md) used 160 fresh systems. It pooled the controls to estimate uncertainty at several fixed sample sizes. Read the 16-shot row as the control for this changed estimator. The same input streams were extended within each setting.

| Shots per setting | Weak shifts correct / wrong | Weak scatter correct / wrong | Stable alerts out of 1,280 |
|---:|---:|---:|---:|
| 16 | 4 / 0 | 39 / 45 | 18 |
| 64 | 164 / 3 | 159 / 99 | 8 |
| 256 | 408 / 4 | 464 / 10 | 5 |
| 1,024 | 474 / 3 | 477 / 3 | 5 |

Each change column has 480 cases. The first tested size with ≥90% correct, ≤2% wrong and ≤2% stable alerts was 1,024 for both modes. Untried sizes may work. The observer chooses settings, while sample size is fixed externally for each run. [All calls and shot counts](budget.json).

## Are the vectors gyrovectors?

DRA [declares its geometry](../../contracts/geometry/README.md). The earlier [unpaired study](../unpaired/README.md) used ordinary four-vectors, a linear map and determinant relations. A negative-curvature ball with Möbius addition and its compatible scaling provides a gyrovector representation. Its tangent vectors at a fixed point obey ordinary vector arithmetic. Comparisons between tangent spaces require a common frame or transport rule. See [Ganea, Bécigneul and Hofmann, sections 2.2–2.3 and Lemma 6](https://proceedings.neurips.cc/paper/2018/file/dbab2adc8f9d078009ee3fa810bea142-Paper.pdf#page=3).

The [geometry test](geometry.py) takes curvature −1 and a known offset o = (0,0.35,0,0). Encode y as o ⊕ exp₀((y,0,0,0)). Undo the offset on the left and use log₀ before comparing measurements. All 1,920 changed-case decisions matched the flat control. Treating the first ball coordinate as the reading instead changed 297 decisions, including a fall from 447 to 179 correct clear shifts. This shortcut affects calibration as well as the probe. The scalar readout alone cannot identify curvature. An invertible sensor nonlinearity can give the same effect.

A separate four-dimensional witness lifts the earlier shear T as exp₀ ∘ T ∘ log₀. A five-point linear relation carried over directly in ball coordinates misses by 0.030829 in coordinate norm. In common tangent coordinates the relation holds within 10⁻¹². Swapping two non-collinear Möbius additions changes the coordinate result by 0.043111. At curvature −10⁻⁹ the addition differs from the ordinary sum by 2.2 × 10⁻¹¹. This tests the chosen representation, without deriving curvature or assuming that T is an isometry.

## What transfers to the two clocks?

[Receiver check](clock_check.py) · [Per-world results](clock.json). Freeze the original maps and clocks in twelve mixed worlds, keep the 0.35 timing gate and learn a maximum-coordinate error tolerance from 199 independent zero-return samples per world. Exact equality recovered zero of 120 later matches with a 0.001 offset. The learned tolerance recovered 120 with the offset alone, 119 with random errors alone, 115 with both, zero with a 0.05 offset plus noise and 107 with random errors and near twins. No wrong matches were selected on these trials. Contested endpoints are discarded. Accepting an offset does not explain it. Discovery of the initial matching under noise remains open.

## Reproduce

Use Python 3.10+ from the repository root with assertions enabled. These commands compare computed results with saved records without rewriting them.

```sh
python -B docs/uncertainty/run.py
python -B docs/uncertainty/confirm.py
python -B docs/uncertainty/budget.py
python -B docs/uncertainty/clock_check.py
python -B docs/uncertainty/cyclic.py
python -B docs/uncertainty/build.py
```

**Next discriminating measurement.** Give the observer a second independent reference and allow both the reader and the first reference to drift. Can it choose when to spend a clamp or a second-reference reading, while keeping the rate of erroneous attributions below a declared limit? Use fresh systems and evaluate the stopping rule itself.
