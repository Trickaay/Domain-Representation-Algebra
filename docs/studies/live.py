"""Matched interventions while the unknown state is available."""
from itertools import product, combinations
import numpy as np

SHIFTS = np.array(list(product(range(2), repeat=4))[1:], dtype=int)
FAULTS = [ids for k in range(1, 4) for ids in combinations(range(4), k)]
KNOWN = [(3,), (1, 2), (0, 1, 2)]


def differences(values, p):
    a, b, c = values
    d = np.array([b-c, c-a, a-b]) % p
    assert not np.any(d.sum(axis=0) % p)
    return d


def experiment(p):
    X = np.array(list(product(range(p), repeat=4)), dtype=int).T
    total = X.sum(axis=0) % p

    def lanes(x):
        # Instrument response, decoded and corrected for the known intervention.
        y = x.sum(axis=0)
        e = np.stack([np.prod(x[list(key)], axis=0) for key in FAULTS])
        return (y+e) % p

    baseline = lanes(X)
    shifted = [(lanes((X+s[:, None]) % p)-s.sum()) % p for s in SHIFTS]
    bad = baseline != total
    alerts = [baseline != y for y in shifted]

    def score(i, j):
        missed = np.sum(bad & ~(alerts[i] | alerts[j]), axis=1)
        return int(max(missed)), int(sum(missed)), i, j

    pair = min(score(i, j) for i, j in combinations(range(len(SHIFTS)), 2))
    original = tuple(next(i for i, s in enumerate(SHIFTS) if list(s) == u)
                     for u in ([0, 1, 0, 0], [0, 0, 1, 1]))

    def evaluate(i, j):
        d = differences([baseline, shifted[i], shifted[j]], p)
        flags = np.any(d != 0, axis=0)
        assert np.array_equal(flags, alerts[i] | alerts[j])
        return dict(shifts=SHIFTS[[i, j]].tolist(),
                    missed=[int(k) for k in (bad & ~flags).sum(axis=1)],
                    correct_at_base_flagged=int(np.sum(~bad & flags)))

    old, best = evaluate(*original), evaluate(*pair[2:])
    assert all(old["missed"][FAULTS.index(key)] == 0 for key in KNOWN)
    # Test a rival outside the monomial set.
    U = np.array(best["shifts"])
    w = next(v for v in X.T if np.any(v) and not np.any(U @ v % p))
    slope = [((X+u[:, None]).sum(axis=0)+w @ (X+u[:, None])-sum(u)) % p
             for u in [np.zeros(4, dtype=int), *U]]
    assert not np.any(differences(slope, p))
    assert np.any(w @ X % p) and np.all(np.any(X[:, 1:].T @ np.eye(4, dtype=int) % p, axis=1))
    for offset in (0, 1):
        observed = [((X+u[:, None]).sum(axis=0)+offset-sum(u)) % p
                    for u in [np.zeros(4, dtype=int), *U]]
        assert not np.any(differences(observed, p))
        assert np.all((observed[0] != total) == bool(offset))
    return dict(p=p, harmful=[int(n) for n in bad.sum(axis=1)], fixed=old,
                optimized=best, hidden_linear=w.tolist(),
                hidden_wrong=int(np.count_nonzero(w @ X % p)), common_missed=p**4)


def run():
    return dict(faults=["".join(str(i+1) for i in key) for key in FAULTS],
                known=["4", "23", "123"], fields=[experiment(p) for p in (2, 3, 5, 7)])
