# Testing a wave-to-geometry correspondence

Richard Cross · Cross Dynamics · Research copy

Can an observer choose a map from four wave inputs to a geometric target by following paths through three curved and flat charts? In this experiment both ambient spaces have 256 coordinates. Many real maps agree with the same transport. An extra rationality requirement restricts the image to four directions in the elliptic-curve example. The instruments supply **zero independent paired wave and cycle measurements**. A fit to the supplied synthetic pairs tests the inference procedure with a planted map.

Start with the [interactive notebook](../../docs/transport/index.html#sign), the [three manuscripts](../../research/wave-transport/README.md) or the [Lean inventory](PROOFS.md). For a local copy, open `docs/transport/index.html` in a browser. No server or network is needed.

## Reproduce the results

Run from this directory. The default uses Python 3.10+ with its standard library. Keep the original file bytes and line endings. Put scratch files outside this folder.

```sh
python -B replay.py
python -B build_view.py --check
```

The first command checks the manifest, regenerates [the discrete report](results/exact.json) and reads the [saved Lean transcript](results/lean.json). It also checks the stated absence of instrument pairs. The second reconstructs the browser data from the reports and the underlying harmonic bases. Neither command launches Lean or the NumPy trials.

To run everything, provide NumPy and Lean 4.36.0. The reference numerical environment uses CPython 3.13.15 and NumPy 2.5.5. Lean uses the standard library bundled with the compiler. The command accepts a path to the compiler in place of `lean`. No package is downloaded by the scripts.

```sh
python -B replay.py --simulate --waves --lean lean
```

- `--waves` repeats the original pickup tests. There are 300 clean and 76 perturbed runs per medium, blind controls, independent rank checks and an adaptive positive-mixture experiment. The two media use the same normalized acquisition law.
- `--simulate` repeats the [numerical trials](results/simulation.json) including held-out fits, stability, ring, vortex, harmonic, winding and chart-identification controls. The comparison checks structure and integer results exactly. The outer floating comparison uses relative tolerance 2e−7 and absolute tolerance 2e−10. Individual experiments impose their own tests.
- `--lean lean` builds 57 modules in a fresh directory, inspects 784 theorem dependency reports and requires rejection at each of 214 specified false statements. It compares the positive inventory with the archived compiler run.

Use `python -B kernel.py --lean lean` to run only the proof checks. `--write-new DIRECTORY` on `replay.py` produces new reports outside this tree in a directory that must not exist. It skips comparison with the archived reports. Use the normal command for verification.

## Comparing the three charts

Open [Domains](../../docs/transport/index.html#domains) and select a temporal harmonic and a signed angular order separately. The data field `dra.wave.chart` version 1.0 preserves the strings `−9`, `9` and `+9`. They select hyperbolic, Euclidean and spherical transport respectively. A missing estimate stays `null`. Parsing as integers would merge two labels. Reduction modulo nine would merge all three. Station zero, phase, winding and the residual each retain their own meaning.

Nine stations alias angular orders 7 and −2. For one general complex signal with orders −8 through 8, seven further angles at (2j + 1)/14 turns suffice for the seventh coefficient. Eight further samples suffice for all 17 coefficients. These are sharp counts for independent recovery in each scan with the original nine sites fixed. A joint model of two scans has a different cost question.

Across seven loop shapes and eight positive orders the observer selects 0 → 1 → 3 → 0 and order 7 for a budget of seven extra angles. The objective maximises the minimum separation in real coherent return with unknown orientation over the calibrated radius range. A regular triangle can give identical curved returns. See [Sections 26–30](../../research/wave-transport/domains.tex) for the bounds, limitations and failure controls.

The saved test runs 336 mixtures of four temporal lines in each medium. The 112 lines needing a second pickup gap share 56 additional scans per medium. Both runs reuse one dimensionless model and seed. They test scaling and the inference code. They provide no independent laboratory measurements.

A separate [prediction test](prediction.py) learns the oriented unit multiplier on the fundamental from orders 6 and 7. It sees no chart, radius or returned test line. The three other input bands are supplied through 17 sites. Its 8,568 withheld return coefficients and 2,520 further pickup values per medium are generated for scoring. See Section 31 for the phase convention and the failure under unequal calibration gains.

## Where each claim comes from

| Question | Start here | Scope |
|---|---|---|
| Which pickup separates the next pair? | [Acquisition](waves/experiment.py), [adaptive choices](waves/adaptive.json), [controls](waves/blind.py) | Sound and coherent light, specified sign reference and mixture class |
| What is the target? | [Coordinates](coordinates.py), [good reductions](curves.py), [periods](period.py), [homology](homology.py) | One tensor sector for two elliptic curves, with the stated rational structures |
| What does a path preserve? | [Routes](inputs/routes.csv), [transport](paths.py), [orders](orders.py), [learning](learner.py) | Three signed curvature conventions, common phase and explicit rival actions |
| What can intensities recover? | [Projection](projection.py), [collisions](certificates.py), [seven](seven.py), [six](six.py) | Direct words, calibrated projections and independent settings have different bounds |
| Which harmonics survive? | [Coupling](harmonics.py), [lift](lift.py), [depth](depth.py), [caps](caps.py), [overlay](overlay.py) | Separate measurements from reindexing and projection |
| Which geometry fits the return? | [Typed labels](inputs/geometry-labels.json), [exact search](geometry9.py), [mixtures](geometry_trials.py), [sampling](proofs/AngularSample.lean) | A static chart, known angular band, calibrated coherent reference and a nonzero isolated return |
| Which way does the contour wind? | [Contour data](waves/rings.json), [polygon check](pathsign.py), [phase and winding](proofs/PathSign.lean) | The checked winding sign on a separate closed contour varies independently of a local half turn. A withheld reading is distinct from zero |
| What distinguishes a sign? | [Planar data](planar.py), [Dirac model](dirac.py), [ring](annulus.py), [quarter steps](quarter.py) | A common phase cancels in local bilinears. The interference control adds a second input |
| Can masking be reversed? | [Torus](torus.py), [unwrapping](unwind.py), [drive](vortex_trials.py), [mixing](mix_trials.py) | Speed bounds, sampled paths, finite sweeps and a specified response law |

The exact report includes finite arithmetic, witness checks and a small number of phase diagnostics. A check on a finite grid does not imply an unrestricted optimum. The [proof list](PROOFS.md) specifies the formal scope. Numerical fits and the background geometry in the manuscripts need separate review.

## Inputs and provenance

The [route table](inputs/routes.csv) encodes the two walks. [Marking counts](inputs/counts.json) and [collision candidates](inputs/witnesses.json) are inputs to independent checks. The [wave summary](waves/summary.json) and the [Lean trace input](waves/Trace.in) pin the earlier wave experiment. No measured data are inferred from diagrams. The fourth layer in the residual convention is defined by subtraction. Its independence must be tested before treating it as a new signal.

[SHA256SUMS](SHA256SUMS) covers the files in this folder except the manifest itself. Hashes give a byte comparison to this copy. They do not establish authorship or mathematical validity.
