# Can an observer learn its own closure tests?

**DRA observer study · Richard Cross / Cross Dynamics · Research edition 0.1**

Here closure means a consistency condition on a record, or a return to the starting frame after an ordered circuit. Algebraic closure of the full proposed TVA operator family remains open. A failed test tells us which recorded relationship broke. Its cause could be a changed interaction, an instrument fault, a representation change or an inadequate hypothesis class.

Run `python -B observe.py` here with Python 3.10 or later. It works offline and compares a fresh calculation with [the recorded results](results.json). [Inputs](inputs.json) contain finite measurements and source digests. [The program](observe.py) uses rational arithmetic for the decisions. The displayed interval endpoints are rounded.

## 1 · Learn from three readings

Give the learner only the difference records `(0,0,0)`, `(−1,1,0)` and `(1,0,−1)`. Fit all affine linear relations by row reduction. The one independent relation is

$$d_1+d_2+d_3=0.$$

It accepts exactly 19 of the 125 integer triples in the declared output range −2 through 2. These are precisely the outputs of the cyclic matrix on the 27 admissible probe triples, including 16 distinct outputs withheld from the fit. Adding one to the last reading triggers 27 alerts out of 27 trials. Reducing each difference to its sign also triggers six alerts on valid inputs. The field, units and observation operator therefore belong with the rule.

Consider the difference `(−2,1,1)`. Its signs `(−1,1,1)` sum to one. A loss of magnitude can look like a failure of closure. A common shift of all three input probes can also escape detection entirely.

## 2 · Withhold the wiring

The simulator reverses hidden route signs and measures each pair's relative sign. It permutes the channels and reverses selected sensor polarities. The learner sees only binary rows with negative encoded as 1. It finds the nullspace of rows prefixed by 1 over GF(2). The leading term permits an unknown offset. This supplies the family of possible rules, without giving the learner the graph, polarities, number of constraints or their coefficients.

For training, hold one route fixed and use the baseline and one reversal of each remaining route. Training on every single reversal for three routes would exhaust the four distinct observable rows. Score only distinct held-out rows. Freeze the learned tests before introducing faults.

| Test | Three routes | Five routes |
|---|---:|---:|
| Measured channels | 3 | 10 |
| Distinct training / held-out records | 3 / 1 | 5 / 11 |
| Independent fitted constraints | 1 | 6 |
| Accepted records in an exhaustive scan | 4 / 8 | 16 / 1,024 |
| Single corruptions detected | 12 / 12 | 160 / 160 |
| Double corruptions detected | 0 / 12 | 720 / 720 |
| Single missing readings uniquely inferred | 12 / 12 | 160 / 160 |

In the three-channel chart the inferred rule is `1 + b₁ + b₂ + b₃ = 0` modulo two. The offset corresponds to reversed polarity. With five routes, flipping the four sensors incident to one route always mimics a legitimate route reversal. Of 3,360 four-channel interventions, 80 pass. The other 3,280 trigger alerts. The counts enumerate this noiseless simulator. They are not statistical estimates for field measurements.

A permanent single-channel reversal first triggers at sample 5 of 8 and 17 of 32 respectively, the exact intervention points. Nothing here predicts the reversal. Repairing an erasure presupposes that the other readings are reliable. Recomputing a third reading from the first two hides all four upstream errors in the control. An independently measured third reading exposes all four.

**Shoshin check.** Varying only one route first produces nine apparent constraints on ten channels. Those reject every one of the eleven valid held-out records. Varying four independent routes reduces nine constraints to six and eliminates those false alarms. More repeated observations from the same restricted preparation would not settle the question.

## 3 · Return to the Hodge transport records

The supplied v16 marking has nine finite loops and one loop at infinity. Write a recorded matrix by rows as `((a,b),(c,d))`. Supply all 15 monomials through degree two, including the constant. Fit the rational nullspace on the first six generators and then on all their words through lengths two and three. For a word in traversal order, multiply each new matrix on the left.

| Training set | Independent candidate relations |
|---|---:|
| Six single loops | 9 |
| Add all 36 pairs | 1 |
| Add all 216 triples | 1 |

The sole surviving relation up to scale is **ad − bc = 1**. All six singles also have trace two. That tempting rule fails on **230 of 256** length-four words from the last four loop positions. The determinant rule holds throughout. Those 256 words give 75 distinct matrices, of which 74 are unseen in training. Only two of the four reserved generator values are novel. These are new compositions of archived data, with repeated generators and shared ancestry.

Adding 1 to entry `a` fails ten of ten local checks. Adding row two to row one passes all ten. For a separate global test we supply the recorded traversal order and the expected identity return. Six of nine adjacent swaps break that return. The other three exchange commuting neighbours. A single matrix negation passes the local determinant test and changes the circuit return to −I in all ten cases. Every pair of negations passes both tests. Neither test fixes the absolute sign of the C9 transport ±M. In fact negating an entire four-dimensional transport can preserve a quadratic pairing.

## 4 · What survives a change of coordinates?

For the archived complex v17 period vector in the C9 split marking, search all homogeneous quadratics in four variables. Ten monomials and coefficients from {−1,0,1} give (3¹⁰−1)/2 = 29,524 nonzero possibilities up to overall sign. Treat decimal midpoint and radius strings as exact rational input bounds. Form rectangular complex interval products. Keep a candidate only when both residual intervals contain zero. A meet-in-the-middle search joins two sets of five terms on real overlap and checks the imaginary interval. This is an exclusion test. Overlap can overestimate feasibility.

The only surviving ternary candidate in this chart is

$$u_0u_1+u_2u_3=0.$$

An exploratory control relabels the coordinates by `y₀ = u₀ + 2u₂` and `yᵢ = uᵢ` for the remaining components. This is invertible over the integers. Repeat the search.

| Coordinates | Maximum absolute coefficient | Possibilities up to sign | Compatible / primitive |
|---|---:|---:|---:|
| Original | 1 | 29,524 | 1 / 1 |
| Changed | 1 | 29,524 | 0 / 0 |
| Original | 2 | 4,882,812 | 2 / 1 |
| Changed | 2 | 4,882,812 | 1 / 1 |

The second original hit is a multiple. The changed chart needs

$$y_0y_1-2y_1y_2+y_2y_3=0.$$

Substituting the coordinate map cancels the two extra terms exactly. A search failure under a small coefficient budget can tell us about that budget. Widening the coefficients here leaves the semantics of the ternary field contract intact.

A separate fit on 64 synthetic tuples `(t,−tuv,tu,tv)` recovers the original relation by construction. The archived residual includes zero in both components. Adding 10⁻³⁰ to the real part of the first coordinate excludes zero. Global negation leaves the residual unchanged. This deliberately large perturbation relative to the supplied widths checks discrimination, without estimating physical sensitivity.

**Pinocchio check.** The split chart, interval data and polynomial search family are supplied. The earlier split identity was known when designing the search. This is a retrospective recovery with a bounded dictionary. One complex vector provides at most two real linear constraints on ten real coefficients. There is no unrestricted uniqueness claim, new period integration, algebraic correspondence or proof of the Hodge conjecture here.

## Reconstructing the input

- `differences` lists the ordered `d` entries of the [27-case table](../../docs/triples.json).
- `loops` contains the recorded name and integer monodromy of each finite loop from the v16 certified marking in archive C15, followed by the infinity matrix. The v16 archive was nested under v17. The digests in `source_sha256` identify those nested ZIPs.
- `split_U_period_vector` preserves the real and imaginary interval strings in row order from `bounded_period_checks_v017.json` pinned by C9. The C9 period digest identifies that source file. The historical packets are outside this edition. Readers can reproduce the calculations from the numerical extract. Verifying extraction independently requires the original packets.

**Next experiment.** Hide the coordinate change and fit the transport between two independently probed charts. Reserve a new preparation to check that the inferred map predicts both a positive case and a violated constraint. Keep an oriented witness separate to distinguish ±M. Finding another quadratic cannot by itself settle the sign.
