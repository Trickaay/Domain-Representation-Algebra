# What Lean checks

Richard Cross · Cross Dynamics · Wave transport study

The [compiler transcript](results/lean.json) lists all 784 theorem names in order. Lean 4.36.0 reports 143 with no axioms. For the remainder the audit permits only `propext`, `Classical.choice` and `Quot.sound`. The 214 negative controls are deliberately false statements. The runner expects Lean's decision procedure to report falsity at specific lines. Syntax failures and timeouts fail the test.

Run `python -B kernel.py --lean lean` from this directory with the pinned compiler available. For the source check alone, run `python -B kernel.py`. See [kernel.py](kernel.py) for the complete dependency and rejection checks.

## Reading the scope

- [Quarter.lean](proofs/Quarter.lean) separates a clock address, a quarter offset and the half-turn flag. It proves the sign identities and the polynomial cross-term formulas. [PathSign.lean](proofs/PathSign.lean) keeps the local half-phase bit separate from an independently checked winding sign on a closed contour. This distinction holds even when both arms use the same phase increment. The [polygon calculation](pathsign.py) tests the saved decimal data separately. [Unwind.lean](proofs/Unwind.lean) checks the bounds behind the winding experiment. Counting complete turns requires extra path information.
- [Geometry9.lean](proofs/Geometry9.lean) verifies the three typed labels at register 9, the 108 tagged quarter addresses, multiplication identities, aliasing, integer bounds and selected guard checks. The geometric transfer law is an assumption.
- [AngularSample.lean](proofs/AngularSample.lean) proves conditional uniqueness and lower bounds for the indicated polynomial coefficients over a field. The complex sample sites and Fourier interpretation are given in [the paper](../../research/wave-transport/domains.tex). The finite loop search, real-variable bounds and numerical noise trials are separate.
- [Predict.lean](proofs/Predict.lean) proves that the same seven extra sites resolve both calibration orders, that their ratio fixes a static multiplier with common nonzero gain under the displayed assumptions, and that signed propagation is reversible. An order-dependent gain can defeat this identification.
- [Homology.lean](proofs/Homology.lean) checks the indicated maps algebraically. [Bridge.lean](proofs/Bridge.lean) concerns a chosen comparison. The proofs have explicit assumptions. A map that respects those assumptions need not be uniquely determined.
- [Limit.lean](proofs/Limit.lean) and [Seven.lean](proofs/Seven.lean) address different measurement objectives. Read the admissible observation laws before comparing counts.

A formal result is the proposition in its source file. Numerical sweeps, stability, interpretation of the signals, the external theorems about elliptic curves and the general Hodge conjecture lie outside this inventory.

## Positive modules in build order

The last column gives one entry point per file. Search for the displayed name in the file to see all hypotheses.

| Module | Theorems | First theorem |
|---|---:|---|
| [Waves](proofs/Waves.lean) | 11 | `halfSeparately` |
| [Products](proofs/Products.lean) | 5 | `one` |
| [Rivals](proofs/Rivals.lean) | 13 | `realized` |
| [Schedule](proofs/Schedule.lean) | 9 | `sumEq` |
| [Pivot](proofs/Pivot.lean) | 7 | `elimination` |
| [Limit](proofs/Limit.lean) | 7 | `fewerRows` |
| [Trace](proofs/Trace.lean) | 34 | `totals` |
| [Interior](proofs/Interior.lean) | 12 | `labels` |
| [GoodPlace](proofs/GoodPlace.lean) | 21 | `coefficientSupport` |
| [Reconstruction](proofs/Reconstruction.lean) | 21 | `unique` |
| [AllLengths](proofs/AllLengths.lean) | 65 | `d_zero` |
| [Fixed](proofs/Fixed.lean) | 14 | `traceNotIntegral` |
| [Bridge](proofs/Bridge.lean) | 15 | `inverse` |
| [Cone](proofs/Cone.lean) | 9 | `component` |
| [Counting](proofs/Counting.lean) | 15 | `weights` |
| [Orders](proofs/Orders.lean) | 5 | `fromMoments` |
| [Interpolation](proofs/Interpolation.lean) | 6 | `subtract` |
| [Covariance](proofs/Covariance.lean) | 14 | `positive` |
| [FiniteActions](proofs/FiniteActions.lean) | 7 | `factorTest` |
| [Walk](proofs/Walk.lean) | 11 | `primeTrial` |
| [Threshold](proofs/Threshold.lean) | 12 | `fromRay` |
| [Corners](proofs/Corners.lean) | 7 | `fair` |
| [Seven](proofs/Seven.lean) | 10 | `positive` |
| [Moments](proofs/Moments.lean) | 7 | `rotate` |
| [Homology](proofs/Homology.lean) | 16 | `arrows` |
| [Orbit](proofs/Orbit.lean) | 12 | `inverses` |
| [RationalGrid](proofs/RationalGrid.lean) | 8 | `both` |
| [Periods](proofs/Periods.lean) | 12 | `realBox` |
| [Planar](proofs/Planar.lean) | 18 | `scalarAxisSkew` |
| [Dirac](proofs/Dirac.lean) | 17 | `spinEquations` |
| [Gordon](proofs/Gordon.lean) | 6 | `clifford` |
| [Axes](proofs/Axes.lean) | 13 | `splitPairing` |
| [Six](proofs/Six.lean) | 3 | `size` |
| [Annulus](proofs/Annulus.lean) | 17 | `radialEquations` |
| [Beat](proofs/Beat.lean) | 18 | `twoEnergies` |
| [Hopf](proofs/Hopf.lean) | 9 | `cone` |
| [Fibre](proofs/Fibre.lean) | 13 | `continuity` |
| [Latitude](proofs/Latitude.lean) | 13 | `one` |
| [LiftClock](proofs/LiftClock.lean) | 12 | `ideal` |
| [Visibility](proofs/Visibility.lean) | 10 | `pure` |
| [HarmonicGram](proofs/HarmonicGram.lean) | 4 | `scalarSize` |
| [Angular](proofs/Angular.lean) | 15 | `inverse` |
| [Coupling](proofs/Coupling.lean) | 8 | `support` |
| [Caps](proofs/Caps.lean) | 13 | `boundary` |
| [Depth](proofs/Depth.lean) | 15 | `slots` |
| [Exposure](proofs/Exposure.lean) | 10 | `interval` |
| [Overlay](proofs/Overlay.lean) | 11 | `pure` |
| [BlockInverse](proofs/BlockInverse.lean) | 3 | `depth` |
| [Resonance](proofs/Resonance.lean) | 14 | `orientation` |
| [Interaction](proofs/Interaction.lean) | 12 | `demix` |
| [Torus](proofs/Torus.lean) | 14 | `curves` |
| [Unwind](proofs/Unwind.lean) | 25 | `uniqueArc` |
| [Quarter](proofs/Quarter.lean) | 24 | `invert` |
| [PathSign](proofs/PathSign.lean) | 8 | `commonUnit` |
| [Geometry9](proofs/Geometry9.lean) | 38 | `readBack` |
| [AngularSample](proofs/AngularSample.lean) | 26 | `expand` |
| [Predict](proofs/Predict.lean) | 10 | `inner` |

## Rejection controls

The runner compiles these files under temporary Lean names after the positive modules.

| File | Required rejections |
|---|---:|
| [WaveFalse.lean.txt](controls/WaveFalse.lean.txt) | 16 |
| [FixedFalse.lean.txt](controls/FixedFalse.lean.txt) | 6 |
| [ProjectorFalse.lean.txt](controls/ProjectorFalse.lean.txt) | 8 |
| [TransportFalse.lean.txt](controls/TransportFalse.lean.txt) | 12 |
| [BoundaryFalse.lean.txt](controls/BoundaryFalse.lean.txt) | 8 |
| [HomFalse.lean.txt](controls/HomFalse.lean.txt) | 4 |
| [OrbitFalse.lean.txt](controls/OrbitFalse.lean.txt) | 6 |
| [PeriodFalse.lean.txt](controls/PeriodFalse.lean.txt) | 6 |
| [PlanarFalse.lean.txt](controls/PlanarFalse.lean.txt) | 8 |
| [DiracFalse.lean.txt](controls/DiracFalse.lean.txt) | 9 |
| [AxesFalse.lean.txt](controls/AxesFalse.lean.txt) | 8 |
| [AnnulusFalse.lean.txt](controls/AnnulusFalse.lean.txt) | 14 |
| [FibreFalse.lean.txt](controls/FibreFalse.lean.txt) | 16 |
| [AngularFalse.lean.txt](controls/AngularFalse.lean.txt) | 17 |
| [DepthFalse.lean.txt](controls/DepthFalse.lean.txt) | 26 |
| [UnwindFalse.lean.txt](controls/UnwindFalse.lean.txt) | 10 |
| [QuarterFalse.lean.txt](controls/QuarterFalse.lean.txt) | 12 |
| [PathSignFalse.lean.txt](controls/PathSignFalse.lean.txt) | 4 |
| [Geometry9False.lean.txt](controls/Geometry9False.lean.txt) | 12 |
| [AngularSampleFalse.lean.txt](controls/AngularSampleFalse.lean.txt) | 8 |
| [PredictFalse.lean.txt](controls/PredictFalse.lean.txt) | 4 |
