"""Three exact distinctions in the two-term observer complexes.

The graph has two vertices, three parallel arrows and *no* filled faces.
It compares alternative transports. It is not the cohomology of a K3 surface.
"""
from collections import Counter
from fractions import Fraction as F
from itertools import product
from math import gcd

from coordinates import B, WORDS, check, dot, eliminate, eye, inv, mm
from paths import wave, target, KAPPA, visits, phase_steps, P


def coboundary(phases):
    """Flatten A and B by rows. One arrow contributes H A - B W."""
    rows = []
    for c, s in phases:
        left, right = target(c, s), wave(c, s)
        for i, j in product(range(4), repeat=2):
            rows.append([left[i][u] if j == v else 0 for u, v in product(range(4), repeat=2)]
                        + [-right[v][j] if i == u else 0 for u, v in product(range(4), repeat=2)])
    return rows


def rank(m):
    return len(eliminate(m, len(m[0]))[1])


def graph():
    # A rational test pair in place of irrational prefixes. The rank criterion
    # is the presence of a flat arrow and a relative non-real phase.
    neutral = (F(1), F(0))
    points = [(F(3, 5), F(4, 5)), neutral, (F(5, 13), F(-12, 13))]
    d = coboundary(points)
    check(rank(d[:16]) == 16 and rank(d) == 26, 'one arrow and three alternatives')
    check(rank(coboundary([neutral]*3)) == 16, 'all flat control')
    # A response change that can be absorbed at the two endpoints.
    v = [(7*i+3)%17-8 for i in range(32)]
    cob = [dot(row, v) for row in d]
    # Add B N times the input N functional to the first arrow alone.
    wrong = [v+int(j in (0, 12)) for j, v in enumerate(cob)]
    n = inv(B)[0]

    def loop(y):
        return dot(n, [y[4*i]-y[16+4*i] for i in range(4)])

    check(loop(cob) == 0 and loop(wrong) == 1, 'loop obstruction')
    check(rank([row+[v] for row, v in zip(d, cob)]) == 26 and
          rank([row+[v] for row, v in zip(d, wrong)]) == 27, 'augmented systems')
    # Classify all registered graphs directly by the relative phase spectra.
    groups = {}
    for name, rev, k, step, _, z in phase_steps(visits()):
        groups.setdefault((name, rev, step), {})[k] = z
    counts = Counter()
    weights = Counter(sum((0, 1, -1, 0)[i] for i in w) for w in WORDS)
    for bundle in groups.values():
        check(bundle[0] == 1 and set(bundle) == set(KAPPA), 'three parallel arrows')
        for m in range(-8, 9):
            def blocks(dims):
                chars = Counter()
                for w, dim in dims.items():
                    chars[tuple(pow(bundle[k], w*m, P) for k in KAPPA)] += dim
                return sum(q*q for q in chars.values())
            counts[blocks({0: 2, 1: 1, -1: 1}), blocks(weights)] += 1
    check(counts == {(16, 65536): 484, (6, 12870): 4480}, 'relative phase coverage')
    def types(k, d):
        r = 2*d*d-k
        return dict(h0=k, rank=r, h1=3*d*d-r)
    return dict(examples=[dict(count=count, local=types(i, 4), joint=types(j, 256))
                           for (i, j), count in sorted(counts.items())],
                loop=[int(loop(cob)), int(loop(wrong))], augmented=[26, 27])


def filtration():
    """Hom of the direction-count filtration into the full target."""
    rows = []
    labels = {w: sum((0, 1, -1, 0)[i] for i in w) for w in WORDS}
    target_dims = Counter(labels.values())
    for cap in range(5):
        read = Counter(v for w, v in labels.items() if w.count(3) <= cap)
        hidden = Counter(v for w, v in labels.items() if w.count(3) > cap)
        hom = sum(read[k]*m for k, m in target_dims.items())
        other = sum(hidden[k]*m for k, m in target_dims.items())
        check(read+hidden == target_dims and hom+other == 12870, 'split on weights')
        rows.append(dict(cap=cap, observed=sum(read.values()), source_weights=[read[j]
                         for j in range(-4, 5)], factors_through=hom, remaining=other))
    check([r['observed'] for r in rows] == [81, 189, 243, 255, 256], 'power ranks')
    check(rows[0]['factors_through'] == 3748 and rows[-1]['remaining'] == 0, 'Hom dimensions')
    return rows


def changes(n):
    """An integer complex with n-1 successive differences and the total.

    The domain coordinates are these differences and x_(n-1). In these
    coordinates the last row is (1,2,...,n-1,n). Eliminate it integrally.
    """
    m = [[int(i == j)-int(i+1 == j) for j in range(n)] for i in range(n-1)]+[[1]*n]
    u = [[int(j >= i) for j in range(n)] for i in range(n)]
    v = eye(n)
    v[-1] = [-j for j in range(1, n)]+[1]
    diagonal = eye(n)
    diagonal[-1][-1] = n
    check(mm(v, mm(m, u)) == diagonal, 'integral unitriangular changes')
    sizes = {}
    for q in [2, 3, 6, 9, 11, 27]:
        allowed = [t for t in range(q) if all(dot(row, [t]*n) % q == 0 for row in m)]
        check(len(allowed) == gcd(q, n), 'torsion under reduction')
        sizes[str(q)] = allowed
    return dict(n=n, diagonal=[row[i] for i, row in enumerate(diagonal)], constants=sizes)


def audit():
    return dict(graph=graph(), levels=filtration(), torsion=[changes(n) for n in (3, 9)])
