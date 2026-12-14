<!-- PRIVATE STAGING — not published. -->

# Introduction

Domain Representation Algebra (DRA) is an **open research programme**, not a finished algebra
and not a solved problem. It asks a single disciplined question of every representation and
transformation it admits: *what is actually preserved, under which preconditions, and with what
evidence?*

## What the name means

> **Domain Representation Algebra** — typed representations, geometric transport and verifiable
> transformations.

The word "algebra" names an **agenda**, not proven algebraic laws. The proposed TVA operators'
closure, composition, identity and invertibility are stated as **open proof obligations**
[S1 §11], listed in the [claim-to-source index](../CLAIM_TO_SOURCE_INDEX.md). Ordinary
function-composition laws, when used, are identified as **established mathematics**, not
presented as new theorems of DRA.

## Why a programme and not just a library

Representations are cheap to draw and easy to over-trust. A picture of a graph, a `vec3`, a
"three-role" field or a 3-bit selector does not by itself carry a semantic contract. DRA's unit
of honesty is the [minimum mathematical contract](mathematical-foundations.md): eight questions
every supported representation must answer before its results are trusted.

## The lineage, honestly

DRA is the current framing of a line of investigation — **COGA → STGA → TVA** — kept as labelled
history with corrections visible rather than erased. See
[`research/lineage/COGA_STGA_TVA.md`](../research/lineage/COGA_STGA_TVA.md). The later framing
does not retroactively inherit the earlier work's authority, and the earlier work does not
inherit the later corrections.

## How DRA and VisiLang relate

DRA is the mathematical/theoretical foundation. VisiLang is its intended **executable** typed
programming language and visual interface; its `0.1.0-rc1` reference implements a **bounded
subset**. See [`docs/visilang-integration.md`](visilang-integration.md). The two are
**independently versioned**; this edition links to VisiLang releases rather than copying its
runtime.

## Reading the evidence labels

Every claim in this edition carries a status — **established**, **reported**, **project
construction**, or **open** — defined in [`evidence/README.md`](../evidence/README.md) and
applied row-by-row in [`CLAIM_TO_SOURCE_INDEX.md`](../CLAIM_TO_SOURCE_INDEX.md).
