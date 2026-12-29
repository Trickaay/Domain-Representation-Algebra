# Read DRA with STICKS

**Richard Cross · Cross Dynamics**

[Open the STICKS reading guide](STICKS-DRA-Guide.pdf) for a short demonstration, the complete question list and page notes. Select a contents row to go to that section.

What would you trust a measurement to tell you? Open the [paper reader](index.html) and choose **Your turn**. Predict the effect of adding one to three probes. Try uneven spacing and keep a single calibrated reading. The next test changes the arithmetic.

STICKS uses 41 written questions, a twelve-stop tour and six prediction exercises. Each of the 81 paper pages has a plain-language explanation and a technical note. Scroll the left card or select a topic. Use **Explain this page** to return from an example to its source page. **All topics** searches a fixed list. An unmatched question stays unanswered. The reader stores no predictions and sends no searches. **Read aloud** is optional and appears only when an English device voice reports local service.

## The reading order

| Read | A question to bring |
|---|---|
| [Four wave channels and the limits of transport](../transport/files/Wave-Transport.pdf), 33 pages | On pp. 2, 9 and 12, why do the answers include 175, 43 and 7? Identify the task and unit first. |
| [Radial currents and their phase lifts](../transport/files/Ring-Transport.pdf), 15 pages | On pp. 4–7, which phase information does a picture of the ring leave out? |
| [Lifted paths, harmonics and resonance](../transport/files/Fibre-Transport.pdf), 33 pages | On pp. 26–29, when does moving a pickup help, and when do we need a different test? |

For the first paper, seven additional direct words separate the two model sets after all powers in the stated disjoint regime. This is a sharp worst case. Computing the four coefficients for the named calibration B needs 43 further words. Recovering arbitrary joint mixtures from direct words needs all 175 remaining ones. The third paper’s seven extra angular positions address a different sampling theorem.

The three papers report synthetic observations. Matching 256 entries does not establish a unique wave-to-geometry correspondence. The Hodge calculation treats one product sector under explicit assumptions. The general conjecture remains outside these results.

## Sources for the questions

- The [three probes](../README.md), [minimal contract](../mathematical-foundations.md), [types of change](../representation-contracts.md), [graph calculation](../../experiments/graph-matrix-parity/REPRESENTATION_PARITY.md), [TVT](../../research/TVT/README.md) and [VisiLang](../visilang-integration.md) supply the DRA examples. These are starting points for the paper. Their examples appear alongside related pages.
- The page selector and PDF button use the physical page numbers of the three [manuscripts](../../research/wave-transport/README.md). The [experimental record](../../experiments/wave-transport/README.md) distinguishes the numerical replay from the [Lean inventory](../../experiments/wave-transport/PROOFS.md).
- The vocabulary examples use the usual [polynomial definition](https://mathworld.wolfram.com/Polynomial.html) and [logistic sigmoid](https://docs.scipy.org/doc/scipy/reference/generated/scipy.special.expit.html). Compare the logistic curve with the algebraic example x/√(1 + x²) using the same input. These two curves are background vocabulary. See the [official Hodge problem statement](https://www.claymath.org/wp-content/uploads/2022/06/hodge.pdf) for the general question.

## Offline and project pages

Keep the whole docs directory together. Open the reader locally in a modern browser or serve that directory as the site root. There is no build step. For direct navigation append a fragment to the reader URL, for example `#wave/12`, `#ring/4`, `#fibre/28`, `#dra-polynomial` or `#try/1`. The original PDFs remain available for searching, copying and enlarged reading. The zoomable cards use page images with short text alternatives, so use the PDFs for the complete notation.

The data file `content.js` assigns one JSON object with schema `dra-reader/1`. Keep IDs stable. Each page carries the SHA-256 digest of a 1520 × 2150 WebP rendering of its source page. Each book records the SHA-256 of the original PDF. The pages were rendered with Poppler at width 1520, preserving aspect ratio, then encoded at WebP quality 91. Regenerate both the pages and their digests after a paper changes and recheck every cue. The [test instructions](../../tests/README.md) cover the static data and browser behaviour.

Original code and research material follow the [repository notice](../../NOTICE).
