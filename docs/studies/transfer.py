"""Check a requested relation after coordinate changes and sensor faults."""
from itertools import combinations, product
from functools import lru_cache
import numpy as np
from selector import choose, fit
from selection import BANKS, I, scramble
from subgroups import frame


@lru_cache(None)
def probes(p):
    # Degree two as a polynomial function, with x_i^2 = x_i at 2.
    def features(x):
        squares = [i*i % p for i in x] if p != 2 else []
        return [1, *x, *squares, *(i*j % p for i, j in combinations(x, 2))]
    basis, retained = [], []
    candidates = [tuple([0]*4)]
    candidates += [tuple(v) for v in I.tolist()]
    candidates += [tuple((2*v % p).tolist()) for v in I]
    candidates += [tuple((v+w).tolist()) for v, w in combinations(I, 2)]
    for x in candidates:
        vec = [int(a) for a in features(x)]
        if fit(basis, [vec], p) is None:
            basis.append(vec)
            retained.append(x)
    k = len(basis[0])
    assert k == len(basis) and fit(basis, np.eye(k, dtype=int).tolist(), p) is not None
    return np.array(retained, dtype=int).T


def train(seed, p, U, sign):
    rng = np.random.default_rng(seed)
    X = scramble(rng, 4, p)
    names = list(BANKS)
    rng.shuffle(names)
    ops, histories = [], []
    for name in names:
        price, A = BANKS[name]
        op = sign*scramble(rng, len(A), p) @ A @ U % p
        ops.append(op)
        histories.append((price, (op @ X % p).tolist()))
    total = (X.sum(axis=0, keepdims=True) % p).tolist()
    price, ids, decoder = choose(p, histories, total, 4, 4)
    W = np.vstack([ops[j] for j in ids])
    L = np.array(decoder, dtype=int)
    assert np.array_equal(L @ W % p, np.ones((1, 4), dtype=int))
    return W, L, price


def verify(p, L, expected, received, known):
    raw = bool(np.any((received-expected) % p))
    task = bool(np.any((L @ received-known) % p))
    return raw, task


def trial(p, seed, sign):
    # U changes the input coordinates. Each bank has its own invertible output scramble.
    U = np.array(frame(seed).tolist(), dtype=int) % p
    prior, original, _ = train(seed+100, p, I, 1)
    W, L, price = train(seed, p, U, sign)
    ids = np.flatnonzero(L[0])
    i = int(ids[0])
    e = np.eye(W.shape[0], dtype=int)
    hit = e[:, i:i+1]
    if W.shape[0] < 2:
        # A one-output channel cannot have a nonzero invisible perturbation.
        quiet = None
    else:
        j = (i+1) % W.shape[0]
        quiet = (e[:, j:j+1]*L[0, i]-hit*L[0, j]) % p
        assert np.any(quiet) and not np.any(L @ quiet % p)

    def instrument(X, case, late=False):
        y = W @ X % p
        if case == 'clean':
            return y
        if case == 'sign':
            return -y % p
        if case == 'offset':
            return (y+hit) % p
        if case == 'linear':
            return (y+hit*X[3]) % p
        if case == 'mixed':
            return (y+hit*(X[1]*X[2])) % p
        if case == 'hidden':
            return (y+quiet*X[3]) % p
        if case == 'cubic':
            return (y+hit*(X[0]*X[1]*X[2])) % p
        if case == 'late':
            return (y+hit*X[3]) % p if late else y
        raise ValueError(case)

    decisions = {}
    for case in ('clean', 'sign', 'offset', 'linear', 'mixed', 'hidden', 'cubic', 'late'):
        if case == 'hidden' and quiet is None:
            continue
        def inspect(X):
            return verify(p, L, W @ X % p, instrument(X, case), X.sum(axis=0) % p)
        raw, task = inspect(probes(p))
        decisions[case] = dict(raw=raw, alarm=task, unit_alarm=inspect(I)[1])

    # Only now generate the evaluation grid. Score even the policies that would stop.
    X = np.array(list(product(range(p), repeat=4)), dtype=int).T
    truth = X.sum(axis=0, keepdims=True) % p
    assert np.array_equal(original @ prior @ X % p, truth)
    assert np.array_equal(L @ W @ X % p, truth)
    for case, result in decisions.items():
        Y = instrument(X, case, True)
        err = int(np.count_nonzero((L @ Y-truth) % p))
        result.update(wrong_if_used=err, max_states=X.shape[1])
        if case not in ('cubic', 'late'):
            assert result["alarm"] == (err > 0)
            assert result["raw"] == bool(np.any((Y-W @ X) % p))
        if case == 'mixed':
            assert result["alarm"] and not result["unit_alarm"]
        if case in ('cubic', 'late'):
            assert err and not result["alarm"]
        if case == 'hidden':
            assert result["raw"] and not result["alarm"]
    return dict(p=p, seed=seed, sign=sign, cost=price, outputs=len(W), cases=decisions)


def run():
    trials = [trial(p, seed, sign) for p in (2, 3, 5, 7)
              for seed in range(1001, 1013) for sign in (1, -1)]
    grouped = {}
    for t in trials:
        for case, r in t["cases"].items():
            row = grouped.setdefault(case, dict(tests=0, harmful=0, alarm=0, unit_alarm=0,
                                                raw=0, wrong_if_used=0, max_states=0))
            row['tests'] += 1
            row['harmful'] += int(r['wrong_if_used'] > 0)
            for key in r:
                row[key] += int(r[key])
    return dict(probes={str(p): probes(p).T.tolist() for p in (2, 3, 5, 7)},
                runs=len(trials), groups=grouped, trials=trials)
