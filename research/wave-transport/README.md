# Wave transport preprints

**Richard Cross · Cross Dynamics · December 2026**

Local review edition. This set contains one main paper and two companions. Each includes its own hypotheses, counterexamples, checks and references.

| Manuscript | Question | Where to start |
|---|---|---|
| [Four wave channels and the limits of transport](output/pdf/Wave-Transport.pdf) · 33 pages · [source](Wave-Transport.tex) | Can the wave table be identified with the geometric target? | Sections 3–7 for the 256-dimensional model and the rational obstruction. Sections 8–13 for a specified map, seven further direct readings and the synthetic tests |
| [Radial currents and their phase lifts](output/pdf/Ring-Transport.pdf) · 15 pages · [source](Ring-Transport.tex) | Which phase information survives the projection of a current? | Sections 1–4 for opposite stresses with equal local data. Sections 8–13 for radial motion and timing |
| [Lifted paths, harmonics and resonance](output/pdf/Fibre-Transport.pdf) · 33 pages · [source](Fibre-Transport.tex) | What does a quarter turn measure, and which harmonics can coincide? | Sections 1–9 for sign, winding and the coherent reference. Sections 10–20 for the harmonic lift and two surfaces. Sections 21–25 for resonance and masking. Sections 26–31 for the three signs, angular sampling theorem and held-out prediction |

The [interactive notebook](../../docs/transport/index.html#sign) and its [reading guide](../../docs/transport/guide.html) work offline. The [study](../../experiments/wave-transport/README.md) contains the data, simulations and an [inventory of formal results](../../experiments/wave-transport/PROOFS.md). Open the HTML from the extracted directory.

## Evidence for the comparison

The geometric target is the specified elliptic tensor model. There are 256 ambient entries, a 70-dimensional central weight space and four rational fixed directions under the assumptions in the main paper. These counts answer different questions. The common phase has a 12,870-dimensional space of real intertwiners. The rational restrictions in Sections 6 and 7 depend on the action, the coordinate fields and the domain. Neither a dimension match nor the presence of a real isomorphism singles out a physical calibration.

The paired examples are generated controls. No independent wave and algebraic-cycle observations were supplied. The [earlier correspondence problem](../../case-studies/hodge-correspondence/OPEN_QUESTION.md) and the general Hodge conjecture remain open. The papers do not infer a force from a holonomy or a particular interaction from a sign change alone.

## Rebuilding the papers

Each source builds from this directory. A copy of the repository includes the vector figures and [launch table](launches.tex), so this step needs only Tectonic and its TeX assets. Use a disposable checkout if rebuilding. The renderer rewrites generated files.

The reference toolchain is CPython 3.12.14, ReportLab 4.4.9 and Tectonic 0.17.0. Set the timestamp **before** generating the figures and keep it for typesetting. In PowerShell use `$env:SOURCE_DATE_EPOCH='1798416000'`. In a POSIX shell use `export SOURCE_DATE_EPOCH=1798416000`.

```sh
python -B cert_table.py
python -B figures.py
python -B ring_figures.py
python -B fibre_figures.py
tectonic --outdir output/pdf Wave-Transport.tex
tectonic --outdir output/pdf Ring-Transport.tex
tectonic --outdir output/pdf Fibre-Transport.tex
```

Use `--only-cached` with Tectonic for an offline build if the required TeX assets are installed. The table and figure scripts read the adjacent experiment. The main paper also includes [axes.tex](axes.tex) and [harmonics.tex](harmonics.tex). The last companion includes [domains.tex](domains.tex). Font subsets in the vector plates come from ReportLab’s bundled [Bitstream Vera fonts](Vera-LICENSE.txt). Different TeX bundles and font versions can affect rendering.

[SHA256SUMS](SHA256SUMS) records the review copy. From the repository root, `python -B tests/check.py` checks the archived files and that the reader’s three PDFs and three reports match their source copies. The default test does not retypeset the papers.

## Attribution

Cite Richard Cross, the title of the individual paper, Cross Dynamics, December 2026, with the revision used. See the [repository notice](../../NOTICE) for the original research material and code. This review edition has no assigned DOI or journal acceptance.
