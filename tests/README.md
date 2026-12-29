# Verification

Run `python -B tests/check.py` from the repository root with Python 3.10 or later.
This checks the release examples, the field contract digest, the observer record,
the [two-observer simulation and page](../docs/paired/README.md),
the [unpaired recording page and saved fit checks](../docs/unpaired/README.md),
including rescoring the later recordings (the slower full clock replay is separate),
the [uncertainty study](../docs/uncertainty/README.md) with the exact cyclic checks, probe search,
geometry, saved counts and a fresh clock tolerance replay,
the [curvature study](../docs/curvature/README.md) with metric checks and an independent rerun of the candidate search,
the [two-observer swap](../docs/exchange/README.md) with replay of all displayed cases,
the page links and the saved study manifest using only the standard library.
The [earlier studies](../docs/studies/README.md) have a separate scientific replay
with additional dependencies. The [figure](../case-studies/certified-periods/REPRODUCE.md)
has an optional rendering check.

For the full synthetic uncertainty, curvature and exchange replays also run these from the repository root.

```sh
python -B docs/uncertainty/run.py
python -B docs/uncertainty/confirm.py
python -B docs/uncertainty/budget.py
python -B docs/curvature/study.py
python -B docs/curvature/adaptive.py
python -B docs/curvature/cost.py
python -B docs/exchange/study.py
python -B docs/exchange/balanced.py
```

## Wave transport

The default check also replays the [wave transport arithmetic](../experiments/wave-transport/README.md), inspects the saved [Lean transcript](../experiments/wave-transport/results/lean.json), regenerates the browser data in memory, and checks the reader and paper manifests. The three PDF files and the three JSON records must agree byte for byte in both locations. It does not launch the compiler, NumPy or a browser.

From the repository root, with NumPy and Lean 4.36.0 installed, run the two numerical studies and a fresh proof replay. Pass the compiler location if `lean` is not on the search path.

```sh
python -B experiments/wave-transport/replay.py --simulate --waves --lean lean
```

The optional `node tests/transport-view.cjs` needs Playwright and Chromium. Set `PLAYWRIGHT_CHANNEL` to `msedge` for a local Edge installation. It exercises eleven views at four widths, the reader’s guide, links, sign changes, geometry identification, 384 cross-frequency prediction cases, harmonic ranks and phase comparisons. It flags attempted network requests. See the [typesetting notes](../research/wave-transport/README.md) for independent PDF regeneration.

## STICKS paper reader

The standard run includes `python -B tests/sticks.py`. This checks each PDF and page image against the recorded digests, then checks the [reader](../docs/sticks/README.md) questions, links, follow-ups, prediction exercises and tour. It reads the JSON data without executing JavaScript.

For optional browser coverage with Playwright and Chromium, run `node tests/sticks-view.cjs`. Set `PLAYWRIGHT_CHANNEL=msedge` if using an installed Microsoft Edge. The test opens local files by default. To exercise a build under a project subdirectory, pass the full reader URL as its first argument. It checks both desktop and narrow layouts.

## Proposed VisiLang integration checks


When a public VisiLang interface and scrubbed fixtures are available, these source-grounded checks
should be implemented **without regrading old experiments**:

1. A state with **zero named-port output and positive energy** remains distinguishable from zero
   state. (See [N1](../experiments/n1-observability/README.md).)
2. A valid **coordinate relabelling** preserves the declared dynamics/readout after consistent
   transforms (class 1).
3. The **local-edge correction** is classified as a **changed constitutive operator** (class 2) and
   produces its source-defined change.
4. A **receiver load** is tracked as a dynamical coupling where applicable.
5. **Passive and driven** work ledgers retain their different balance laws.
6. **Zero, NOT_RUN, unresolved mapping and unqualified prediction** survive round-trip
   independently (distinct typed values — see
   [`../contracts/ternary-fields/`](../contracts/ternary-fields/)).

Run these only in a suitable working checkout with the implementation's accepted interface. This
tree does not supply or execute that checkout.
