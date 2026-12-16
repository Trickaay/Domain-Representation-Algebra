# Domain Representation Algebra · Observer studies

**Fourth study** · [Finding zero and the C9 sign](reference.html) · [Derivation](REFERENCE.md) · [Exact results](reference.json) · [Period comparison](orientation.json)

The standard build runs the reciprocal observer, error bounds and exact pairing tests. It checks the saved interval record for consistency. To repeat the 512-bit period comparison separately, use Python with python-flint 0.8.0 (tested with FLINT 3.3.1) and SymPy. Run `python -B orientation.py --check` from this directory. This reads four split intervals from the prior local v17 replay. Running `python -B orientation.py` without the flag regenerates the interval record. Rebuild the pages and checksums after any such change.

**Third study** · [Live comparison and numerical replay](transfer.html) · [Methods](TRANSFER.md) · [Fresh replay summary](replay.json) · [Finite results](transfer.json)

The portable build recomputes the finite tests and verifies invariants of the saved replay summary. It does not launch the long v16 and v17 integrations. Their original inputs, traces and source checks remain in the separate local evidence packet.

**New study** · [Choose before measuring](choice.html) · [C1–C15 record and proofs](CHOICE.md) · [Decision groups](choice.json)

The integrated build now replays the premeasurement selector, finite-state comparison and calibration checks alongside the earlier studies. The new study uses the later C9–C11 marked arithmetic. The older arithmetic test below applies only to the auxiliary v0.20 pair. The original archived integrations are separate from this replay.

[Open the interactive reader](index.html) · [Six-part framework](framework.html) · [Historical selection](history.html) · [Study and proof](STUDY.md) · [Collaborate](CONTRIBUTING.md)

This DRA-only directory is a companion to the first research edition. It connects the COGA, STGA, TVA and TVT mathematical programme to a synthetic RFR-inspired measurement study and a conditional test of one proposed arithmetic transport. The two experiments have different evidence. The six-cycle demonstrates a mechanism in a solvable model. It supplies no period correspondence for the surface.

## Run locally

Open `index.html` directly. For a full replay, start in this directory with Python 3.13, NumPy 2.5.5 and SymPy 1.14.0, the tested environment. These are optional research dependencies. No VisiLang build or network is needed once installed.

```sh
python -B build.py --check
python -B build.py
python -B build.py --export ../dra-site
```

The first command verifies without updating the saved records. The second reruns all studies and refreshes the results, page and hashes together. The third also creates a new, explicitly enumerated static directory. It refuses to overwrite an existing export. The command uses assertions, so leave Python optimization off. NumPy or BLAS differences can change the last decimal places or reverse the sign of an equivalent fitted row. Verify any differing calculation independently. The saved floating-point trials are rounded to ten decimal places. The arithmetic uses exact integers and rational entries.

## Results and publication boundary

* [Original decisions](PLAN.md) and [exploratory follow-up](FOLLOWUP.md) explain the order of the experiments. [Observer](observer.py), [substrate](substrate.py) and [polarity](polarity.py) generate 132 trial records.
* [Six-cycle](bridge.py) tests the signed map and modular ranks. [Arithmetic](hodge.py), [separate count](pointcheck.py) and [transport](transport.py) check the fixed auxiliary pair.
* [Results](results.json), [counts](arithmetic.json), [cross-check](pointcheck.json) and [SHA-256](SHA256SUMS) travel with the page. The recorded checksums identify the LF-normalized edition. They do not certify the truth of a model.

This directory is served as a unit under the DRA page. Rebuild it locally and run the checks before committing a study.

## Provenance

The self-contained framework reader was carried forward from the first DRA review edition. The field counter and independent tower check come from the preceding memory and transport study. Their source identities appear in the checksum list. The archived mathematical inputs are TVA v0.12–13 for the surface and sections, v0.17–18 for bounded periods and the algebraic search, and v0.20 for the proposed elliptic factors. The v0.20 source text had SHA-256 `e2134b891ec1daefd1d56bc7b083e3adb287ac6daf26d3a3bd59f5d3b22d3cbb` in the previous source inventory. This is an inherited identifier. The exact formulas used here are included in the counter.

The [historical reader](history.html) contains six selected mathematical excerpts and notes. Original files, archival inventories and the private review packet are excluded. These six historical labels are local to the reader. The repository source register has its own independent numbering.
