"""Prior linear responses only. No imports from the fixture or acquisition code."""
from itertools import combinations


def fit(rows, targets, p):
    """Construct coefficients of every target in the span of the received rows."""
    pivots = {}

    def reduce_row(v, weights):
        v = list(v)
        for j in sorted(pivots):
            row, basis = pivots[j]
            k = v[j]
            v = [(a-k*b) % p for a, b in zip(v, row)]
            weights = [(a-k*b) % p for a, b in zip(weights, basis)]
        return v, weights

    for i, row in enumerate(rows):
        v, w = reduce_row(row, [int(i == k) for k in range(len(rows))])
        j = next((j for j, a in enumerate(v) if a), None)
        if j is not None:
            inv = pow(int(v[j]), -1, p)
            pivots[j] = ([a*inv % p for a in v], [a*inv % p for a in w])
    decoder = []
    for t in targets:
        v, w = reduce_row(t, [0]*len(rows))
        if any(v):
            return None
        decoder.append(tuple((-a) % p for a in w))
    return tuple(decoder)


def choose(p, banks, targets, dimension, covered):
    """Each bank supplies (price, rows of earlier responses). Coverage is a premise."""
    if covered != dimension or any(len(t) != dimension for t in targets):
        return None
    offers = []
    for k in range(len(banks)+1):
        for ids in combinations(range(len(banks)), k):
            offers.append((sum(banks[i][0] for i in ids), k, ids))
    for price, _, ids in sorted(offers):
        old = [row for i in ids for row in banks[i][1]]
        dec = fit(old, targets, p)
        if dec is not None:
            return price, ids, dec
    return None
