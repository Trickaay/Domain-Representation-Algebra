# Two clocks without supplied event pairs

[Interactive comparison](index.html) · [Design](PLAN.md) · [Estimator](solver.py) · [Synthetic logs and scoring](simulate.py) · [Results](results.json) · [Stress test](FOLLOWUP.md)

In the [paired experiment](../paired/README.md) the observers knew which readings went together. Here each receives a shuffled list of local ticks and signed four-vectors. There are no event identifiers in the estimator input. The two acquisitions are known. Each observer estimates the clock and map from the first, with the roles exchanged for a separate reverse fit. The fits are frozen before the second acquisition.

## Why five readings can help

Take five chronological four-vectors as columns. Deleting one column at a time gives five determinants. With alternating signs these form a dependence vector. Under any common invertible linear transport T each determinant gets the same factor det(T). Divide the integer coefficients by their greatest common divisor and fix the first sign positive. The resulting pattern survives even a global reversal.

The observer examines ordered groups of five spanning at most eight consecutive positions in each sorted log. Groups with zero minors are skipped. A shared pattern proposes four independent pairs and a map Y X⁻¹. The fifth pair checks the proposal but follows algebraically from the same pattern. Evidence for the candidate comes from further events and, most importantly, the second recording. A candidate can be missed when too few events share a usable neighbourhood.

One repeated vector can suggest multiple matches. For each candidate map the solver considers exact vector matches and fits a monotone clock relation to two or three proposed time pairs. It tests affine and quadratic polynomials in both directions. The quadratic inverse uses the root with positive derivative. A local timing discrepancy is the vertical residual divided by √(1 + slope²), in numerical tick units. This is a first-order distance in these declared scales, not an exact orthogonal projection. The gates are 0.12 in discovery and 0.35 in validation. They are fixed model settings, not measured uncertainty bounds.

Contested endpoints are discarded. The solver refits on support and requires at least nine unambiguous pairs and rank four. Competing maps or pair sets tied for best support force refusal. For the same map and matches, prefer lower degree and then lower squared residual. Several clock descriptions can be compatible with the same observations. The search is finite and does not guarantee identification outside the submitted candidate family.

## What the test found

Twelve worlds per family, scored in both directions. The table counts each true event once, using A to B. The reverse direction agreed on the discovery matches and recovered the inverse map in every world. Reversing the same logs does not double the number of independent trials.

| Later recording | Shared | Correct | False | Missed | Maximum forward timing error in ticks |
|---|---:|---:|---:|---:|---:|
| Affine clock | 168 | 168 | 0 | 0 | below 0.000001 |
| Quadratic drift | 168 | 168 | 0 | 0 | below 0.000001 |
| Drift, delay, jitter, losses and decoys | 120 | 120 | 0 | 0 | 0.16702157 |

The clock is scored against the underlying effective timestamp before random jitter. The largest error across either direction of the mixed cases was 0.19978248 ticks. The exact transport was recovered in 36 of 36 worlds in each direction. The clocks use arbitrary local ticks. The fitted intercept absorbs fixed latency.

In the mixed cases B has a three-tick delay and independent timing variation of up to 0.02 ticks. We drop two events from each log, place wrong vectors at plausible times, repeat exact payloads at other times and include local-only events. The underlying pulse vectors have four integer components between −3 and 3 before transport. The simulated linear maps use signs, permutations and shears. These are deliberately structured inputs.

| Evidence used on the later mixed logs | Correct | False | Missed |
|---|---:|---:|---:|
| Fitted clock only | 120 | 24 | 0 |
| Learned map only | 60 | 0 | 60 |
| Both | 120 | 0 | 0 |

These are ablations after joint discovery. They do not compare three independent training algorithms. The vector-only comparison discards contested repeats. Timestamp-only matching accepts the deliberate timing decoys.

## Controls and the limits of recovery

- Two coherent exchanges with different delays and opposite signs led to an ambiguous decision in both directions in all 12 controls. Independent logs and corrupt returns produced no supported fit. Rank-three inputs were declined. Changing the return by a constant after fitting left zero accepted pairs in all 12 trials. Lack of support cannot separate drift, corruption, loss and a changed interaction.
- **Shoshin.** A producer that emits both scheduled recordings from one source duplicates the direct-transfer observations exactly. Agreement alone cannot demonstrate communication or its direction.
- **Pinocchio.** The same arrival function results from adding the fixed delay to the clock origin and setting delay to zero. No estimator on these logs can separate the two explanations. An independent timing reference or a controlled exchange with defensible delay assumptions would add information.
- **Stress after the initial replay.** With the mixed fit frozen, the later A-to-B matches at extra delays of 0, 0.25, 0.5 and 1 tick were 120, 120, 67 and 0 out of 120. A shift of 0.001 in one amplitude on all B records eliminated every match. There were no false matches in this sweep. The exact comparison is brittle. A noisy device link needs a separately calibrated uncertainty model and fresh tests.

## Reproduce

Run from this directory with Python 3.10 or newer, assertions enabled. The solver imports exact matrix helpers from the sibling paired study. The full replay uses only the standard library and can take a few minutes. The quick page check validates the saved counts and rescoring of the later mixed recordings without repeating the full search.

```sh
python -B simulate.py
python -B stress.py
python -B build.py
```

To deliberately regenerate the records add `--write` to each command in order. The Python random generator supplies deterministic trials. Scores are exact counts and clock coefficients are rounded for storage. This is synthetic evidence. No device, physical propagation measurement, historical period identification or general clock recovery theorem is claimed.
