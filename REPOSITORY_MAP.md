<!-- PRIVATE STAGING — not published. -->

# Repository map and provenance

This tree is a **curated public-facing research edition**, staged privately. It was assembled on
2026-12-12 from already-curated, leak-scanned material; it is **not** the research source release.

## File provenance

| Path | Origin |
|---|---|
| `CLAIM_TO_SOURCE_INDEX.md` | **copied verbatim** from the curated edition (`visilang/research/dra/`) |
| `evidence/SOURCES.md` | **copied verbatim** from the curated edition |
| `docs/mathematical-foundations.md` | **copied verbatim** (was `definitions/MINIMUM_CONTRACT.md`) |
| `research/lineage/COGA_STGA_TVA.md` | **copied verbatim** |
| `research/TVA/FIELD_AND_LAYERS.md` | **copied verbatim** (was `definitions/FIELD_AND_LAYERS.md`) |
| `research/DRA/README.md` | **copied verbatim** (was `research/dra/README.md`) |
| `experiments/graph-matrix-parity/REPRESENTATION_PARITY.md` | **copied verbatim** |
| `case-studies/**` (NOTE, REPRODUCE, OPEN_QUESTION, data, figures, scripts) | **copied verbatim** |
| `contracts/ternary-fields/TVA_TERNARY_FIELD_CONTRACT_v0_1.md` | **copied byte-for-byte** from the reconciled packet; identity preserved (clean of private vocabulary) |
| `README.md`, `NOTICE`, `REPOSITORY_MAP.md`, `docs/introduction.md`, `docs/representation-contracts.md`, `docs/visilang-integration.md` | **authored** for this edition |
| `research/README.md`, `research/{COGA,STGA,TVA,TVT}/README.md`, `research/DRA` entry | **authored** connective text |
| `contracts/{ternary-fields,geometry,phase-and-admissibility,representation-equivalence}/README.md` | **authored** |
| `experiments/**/README.md` | **authored** (N1 and phase summaries are clean rewrites that preserve all outcomes/qualifications) |
| `examples/README.md`, `tests/README.md`, `evidence/README.md` | **authored** |

## Deliberately EXCLUDED (private; references preserved, not reconstructed)

Kept out of this prospective-public tree because they carry private-programme vocabulary, raw
research payloads, or private source links. The specific excluded filenames and their digests are
recorded in the **private** exclusion list delivered with the consolidation report (kept out of
this tree so the tree itself stays clean of that vocabulary):

- The raw reconciliation-packet evidence files — their **outcomes** are carried in this tree only
  through clean authored summaries (N1 observability; the candidate phase/admissibility contract;
  the TVT graph/matrix bridge).
- A private model-programme ingestion plan.
- The raw research-archive zip and the private source-index / checksum files that embed the owner's
  private library links.

## Owner-only steps before any publication

- **Licence**: the sibling VisiLang release is Apache-2.0; DRA research licensing and third-party
  asset rights must be **confirmed separately**. No `LICENSE` is asserted here.
- Replace private `S1–S14` links in `evidence/SOURCES.md` with public source/release locations and
  add the selected original artifacts.
- Release-environment verification (figure re-render; any reproduction checks) recorded as dated
  fresh evidence.
- Add `CITATION.cff`; strip the `PRIVATE STAGING` markers in the final pre-tag commit; create the
  repository visibility change / tag / Pages / DOI.

**Boundary:** this edition creates no repositories, changes no visibility, pushes nothing, and sends
nothing to external services.
