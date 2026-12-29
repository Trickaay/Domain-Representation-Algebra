# Reading and maintaining this edition

| Location | What lives here |
|---|---|
| [docs](docs/README.md) | The static site, cyclic matrix derivation, field example and all 27 records |
| [docs/studies](docs/studies/README.md) | Earlier observer studies, six historical selections, scripts and verification records |
| [docs/paired](docs/paired/README.md) | Independent transport discovery, saved synthetic trials and interactive orientation test |
| [docs/unpaired](docs/unpaired/README.md) | Event discovery, relative clock estimation and delay controls |
| [docs/uncertainty](docs/uncertainty/README.md) | Learned uncertainty, minimal interventions, cyclic recovery and gyrovector controls |
| [docs/curvature](docs/curvature/README.md) | Signed curvature, uncertainty, blind search and matched sensor distortions |
| [docs/exchange](docs/exchange/README.md) | Uncalibrated observers, relative geometry and fault localisation |
| [Release notes](RELEASE_NOTES.md) | Edition 0.1.0, experiments, evidence scope and citation |
| [contracts](contracts/ternary-fields/README.md) | Field semantics, admissibility, geometry and equivalence |
| [docs/sticks](docs/sticks/README.md) | Paper reader, 41 preset questions, 81 page explanations and six prediction exercises |
| [docs/transport](docs/transport/guide.html) | Offline reader with eleven wave experiments, three preprints and local JSON reports |
| [research/wave-transport](research/wave-transport/README.md) | Manuscript sources, figures, review PDFs and build instructions |
| [experiments/wave-transport](experiments/wave-transport/README.md) | Wave observer, elliptic model, failure examples, numerical trials and Lean inventory |
| [research](research/README.md) | Mathematical lineage and remaining obligations |
| [experiments](experiments/README.md) | Closure discovery, graph energy, typed interactions and N1 observability |
| [case studies](case-studies/README.md) | Reported bounds and the open correspondence |
| [evidence](evidence/README.md) | Status legend and source register |
| [tests](tests/README.md) | Offline checks and optional replays |
| [Governance](CONTRIBUTING.md) and [RFCs](docs/rfcs/README.md) | Current contribution terms, proposed foundation and the process for changes to core meaning |

## GitHub Pages

The site is static. In [Pages settings](https://github.com/Trickaay/Domain-Representation-Algebra/settings/pages)
choose **Deploy from a branch**, select **main** and **/docs**, then save.
[GitHub's publishing guide](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site)
describes the setup. The entry point is [index.html](docs/index.html).
No workflow, API key or server application is required.

## Updating results

Commit the reviewed numerical inputs and generator with each study. Regenerate changed
records deliberately, inspect the diff and update the linked page and claim index.
Run `python -B tests/check.py`. Once Pages is active, changes pushed to `main`
under `docs/` update the site. A push does not run a simulation.
