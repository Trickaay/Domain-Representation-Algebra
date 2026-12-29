# Domain Representation Algebra

**The cyclic ternary matrix and the field contract**

Richard Cross · Cross Dynamics · First research edition · 0.1

[Edition guide](../RELEASE_NOTES.md) · [Two observers swap places](exchange/README.md)

[Read three preprints with STICKS](sticks/index.html) · [Reader guide](sticks/README.md)

[Try the three probes](index.html) · [Example field and operator](contract.json) · [All 27 inputs](triples.json) · [Exact checks](verify.py)

Three probes read **(−1, 0, 0)**. Move all three up one step. They now read **(0, 1, 1)**. The two situations produce exactly the same ordered differences **(0, 1, −1)**. An observer keeping only those differences sees no change.

What would let the observer tell them apart?

## Start with the operation

```
    ⎡  0   1  −1 ⎤       ⎡ a ⎤       ⎡ b − c ⎤
A = ⎢ −1   0   1 ⎥   x = ⎢ b ⎥   d = ⎢ c − a ⎥ = A x
    ⎣  1  −1   0 ⎦       ⎣ c ⎦       ⎣ a − b ⎦
```

Each row points to a relationship between the other two lanes. Their order fixes the signs. The coefficients use the ternary alphabet −1, 0, +1. The input can be any three comparable numbers in an appropriate arithmetic system. In this small example, each input is itself one of three signed steps. Differences include ±2. Reducing to signs is a separate, lossy operation.

## Give each symbol a meaning

The TVA Ternary Field Contract v0.1 (17 September 2026) uses the same three carrier symbols across fields. Each field declares its identifier, mapping version, scope, three meanings and provenance. Here we introduce a worked calibration field. Its three probes share the same frame, sample, scale and orientation. Only these matched numeric readings are compared.

| Field | −1 | 0 | +1 |
|---|---|---|---|
| Calibration step, this example | Down one | Unchanged | Up one |
| Temporal | Past | Present | Future |
| Polarity | Negative | Neutral | Positive |
| Evidence status | Contradicted | Unresolved | Supported |

The last three rows illustrate different meanings of the carrier. No subtraction between those fields is defined here. A shared symbol alone supplies no coupling. Even within a field, arithmetic must be justified by its declared interpretation. Missing data has separate validity. An unmeasured reading, a measured baseline and equality of two readings have distinct meanings.

## Recover the missing component

Write **1** for the all-ones column. Over the reals the kernel of A is the line spanned by **1**. Its rank is two. Direct multiplication gives

```
Aᵀ = −A           AᵀA = 3I − 11ᵀ          A³ = −3A
d₁ + d₂ + d₃ = 0                         s = a + b + c
3x = s1 + Aᵀd = s1 − Ad
```

Keeping the exact total distinguishes the example inputs. Their sums are −1 and 2. A single independently calibrated lane also suffices. Given c, recover a = c − d₂ and b = c + d₁. An unobserved sum must remain unknown unless some other constraint determines it.

Bounded inputs are informative too. On the 27 allowed triples, 12 inputs are unique from their differences alone because they already span both extreme values. Six pairs can move together and the three constant inputs share the same output. That gives 19 distinct outputs. The free common shift of the unrestricted problem can disappear at a boundary.

## Change the arithmetic

A three-valued field need not use arithmetic modulo three. To see why that matters, deliberately reduce the differences and total mod 3. Now d₂ − d₃ = s − 3a, so the total is already encoded. There is no division by three in this arithmetic. Each of the nine possible contrast vectors has three admissible inputs. Retaining c distinguishes them all without division.

| Kept | Outputs | Inputs recoverable uniquely |
|---|---:|---:|
| Signs of differences | 13 | 6 |
| Integer differences | 19 | 12 |
| Integer differences and exact sum | 27 | 27 |
| Differences and sum modulo 3 | 9 | 0 |
| Differences and c modulo 3 | 27 | 27 |

## Where the framework goes next

DRA asks which relationships survive a change of representation, what is lost and what measurement would recover it. This example links directed graph differences, the triangle Laplacian, typed fields and an observer. The wider mathematical lineage includes COGA, STGA, TVA, TVT, geometric transport and RFR investigations. The matrix is one entry point into that programme.

For VisiLang, the same example asks what a representation must carry when a drawing changes. Preserve the field, lane order, operator, arithmetic, validity, observed quantities and evidence. Mark any discarded information explicitly. The worked contract is a teaching example. The seven-operation mathematical reference does not expose this as an additional registered operation.

### Wave transport

[Step through the sign clock](transport/index.html#sign) or [vary frequency and pickup separation](transport/index.html#paths). A signed wave and its negative share normalized sphere data. A phase reference can separate them. [Compare three geometries](transport/index.html#domains) to test which angular reading can identify a chart. The [reader’s guide](transport/guide.html) connects these examples to the joint harmonic basis, the elliptic comparison and the limits of the synthetic data.

### Reproduce

Run `python -B verify.py` in this directory using Python 3. The standard-library check compares an exhaustive enumeration against the saved records, verifies the matrix identity and exercises invalid cases. It assumes matched frames for the exact grid. It is a finite mathematical demonstration, separate from a VisiLang compiler or full schema validator. Open `index.html` locally with JavaScript to explore. The arithmetic table and derivation are available without JavaScript.


Continue to the [closure study](../experiments/closure/README.md) or explore the [earlier studies](studies/README.md).
