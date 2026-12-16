"""Blind calibration, exact state-grid challenge and failure controls."""
from itertools import product
import hashlib
import json
import numpy as np
from marking import G, N, audit
from selector import choose

I = np.eye(4, dtype=int)
A, B, H = (np.array(m.tolist(), dtype=int) for m in (G, N, G/2))
BANKS = {"pair": (1, A), "inverse": (2, B), "half": (3, H)}
BANKS.update({f"mark{i+1}": (4, I[i:i+1]) for i in range(4)})
TARGETS = dict(full=I, first=I[:1], contrast=I[1:2]-I[2:3], total=I.sum(0, keepdims=True),
               pairing=A[:1], inverse=B[:1])


def scramble(rng, size, p):
    U = np.eye(size, dtype=int)
    for _ in range(12):
        if size > 1:
            i, j = rng.choice(size, size=2, replace=False)
            U[i] = (U[i]+rng.integers(1, p)*U[j]) % p
    return rng.permutation(U, axis=0)*rng.integers(1, p, (size, 1)) % p


def plan(p, seed):
    rng = np.random.default_rng(seed)
    X = scramble(rng, 4, p)
    order = list(BANKS)
    rng.shuffle(order)
    sensors = {name: scramble(rng, len(BANKS[name][1]), p) @ BANKS[name][1] % p
               for name in order}
    decisions = {}
    for pool in ("all", "unmarked"):
        labels = [n for n in order if pool == "all" or not n.startswith("mark")]
        old = [(BANKS[n][0], (sensors[n] @ X % p).tolist()) for n in labels]
        for task, T in TARGETS.items():
            y = (T @ X % p).tolist()
            proposal = choose(p, old, y, 4, 4)
            if proposal is None:
                decisions[pool, task] = None
            else:
                cost, ids, dec = proposal
                decisions[pool, task] = (cost, tuple(labels[j] for j in ids), dec)
    return sensors, decisions


def oracle(grid, p, pool, T):
    # Enumerate every nonzero difference that changes the requested quantity.
    diff = np.any(T @ grid % p, axis=0)
    masks = [(cost, np.any(M @ grid % p, axis=0)) for n, (cost, M) in BANKS.items()
             if pool == "all" or not n.startswith("mark")]
    best = None
    for bits in product((0, 1), repeat=len(masks)):
        visible = np.zeros_like(diff)
        price = 0
        for bit, (cost, mask) in zip(bits, masks):
            if bit:
                visible |= mask
                price += cost
        if not np.any(diff & ~visible):
            best = price if best is None else min(best, price)
    unseen = np.flatnonzero(diff & ~masks[0][1])
    return best, grid[:, unseen[0]].tolist() if len(unseen) else None


def evaluate(p):
    # Freeze every choice and decoder before creating any evaluation state.
    frozen = [plan(p, seed) for seed in range(501, 513)]
    pre = json.dumps([list(d.values()) for _, d in frozen], separators=(",", ":"))
    digest = hashlib.sha256(pre.encode()).hexdigest()
    grid = np.array(list(product(range(p), repeat=4)), dtype=int).T
    rows = []
    for pool in ("all", "unmarked"):
        for task, T in TARGETS.items():
            minimum, collision = oracle(grid, p, pool, T)
            accepted, predictions = 0, 0
            bundles = {}
            for sensors, choices in frozen:
                choice = choices[pool, task]
                if choice is None:
                    assert minimum is None
                    continue
                cost, names, decoder = choice
                assert cost == minimum
                key = "+".join(sorted(names)) or "empty"
                bundles[key] = bundles.get(key, 0)+1
                # Acquire only the selected readings. The oracle never supplies a decoder.
                values = np.concatenate([sensors[n] @ grid % p for n in names], axis=0
                                        ) if names else np.zeros((0, grid.shape[1]), dtype=int)
                prediction = np.array(decoder, dtype=int) @ values % p
                assert np.array_equal(prediction, T @ grid % p)
                predictions += grid.shape[1]
                accepted += 1
            rows.append(dict(p=p, task=task, pool=pool, cost=minimum, ordinary_collision=collision,
                             certified=accepted, abstained=12-accepted, predictions=predictions,
                             constant=bool(not np.any(T % p)), bundles=bundles))
    return rows, digest


def controls():
    # Identical responses on the first three probes. The fourth direction is uncalibrated.
    p = 5
    X = I[:, :3]
    U, V = I[0:1], I[0:1]+I[3:4]
    assert np.array_equal(U @ X, V @ X)
    assert choose(p, [(1, (U @ X).tolist())], (U @ X).tolist(), 4, 3) is None
    good = choose(p, [(1, U.tolist())], U.tolist(), 4, 4)
    bad = choose(p, [(1, V.tolist())], U.tolist(), 4, 4)
    assert good is not None and bad is None
    grid = np.array(list(product(range(p), repeat=4)), dtype=int).T
    drift_errors = int(np.count_nonzero((np.array(good[2]) @ V @ grid - U @ grid) % p))
    assert drift_errors == 500
    # A nonlinear instrument agrees on every standard basis vector, yet a sum detects it.
    nonlinear = lambda Q: (Q[0]+Q[1]*Q[2]) % p
    assert np.array_equal(nonlinear(I), U[0] @ I)
    assert nonlinear(I[:, 1]+I[:, 2]) != 0
    # Same input/zero reading at p=2, opposite conclusions for the integral half-pairing.
    assert not np.any(A % 2) and np.any(H[:, 0] % 2)
    signs = {str(q): bool(np.any((2*B[:, 0]) % q)) for q in (2, 3, 5, 7)}
    assert signs == {"2": False, "3": True, "5": True, "7": True}
    return dict(insufficient_span="defer", indistinguishable_columns=3,
                changed_errors=drift_errors, changed_total=625,
                nonlinear_missed=int(np.count_nonzero((nonlinear(grid)-U[0] @ grid) % p)),
                sign_distinguished_on_first_mark=signs)


def run():
    audit_record = audit()
    rows, commitments = [], {}
    for p in (2, 3, 5, 7):
        cases, digest = evaluate(p)
        commitments[str(p)] = digest
        rows.extend(cases)
    full = {r['p']: r['cost'] for r in rows if r['pool'] == 'all' and r['task'] == 'full'}
    usable = [r for r in rows if r['pool'] == 'all' and not r['constant']]
    summary = dict(decisions=12*len(rows), predictions=sum(r['predictions'] for r in rows),
                   certified=sum(r["certified"] for r in rows),
                   abstained=sum(r["abstained"] for r in rows), nonconstant=len(usable),
                   ordinary_failures=sum(r["ordinary_collision"] is not None for r in usable),
                   cheaper=sum(r['cost'] < full[r['p']] for r in usable),
                   constant=24-len(usable), full_costs=list(full.values()))
    return dict(marking=audit_record, summary=summary, controls=controls(),
                prior_decision_digests=commitments, rows=rows)
