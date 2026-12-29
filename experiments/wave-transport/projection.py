"""Discovery, calibration and failure cases for the repeated local ansatz."""
from collections import Counter
from fractions import Fraction as F
from itertools import product
from math import comb, prod
from coordinates import (B, G, WORDS, check, coefficients, congruent,
                         det, dot, eye, inv, mm, pair_rows, tensor, transpose, word)
from paths import wave


def relative_word(w):
    """Two normalized parity ensembles differ by twice the requested coordinate.

    At every non-N slot use the two poles of the desired axis. At N slots
    average the two Z poles independently. For any word containing a Z there
    are eight equiprobable pure launches per parity class.
    """
    diff = [0]*len(WORDS)
    for signs in product((1, -1), repeat=4):
        parity = prod(v for v, axis in zip(signs, w) if axis)
        rows = [[1, *(v*int(j == (axis or 3)) for j in range(1, 4))]
                for v, axis in zip(signs, w)]
        for i, u in enumerate(WORDS):
            diff[i] += parity*prod(r[j] for r, j in zip(rows, u))
    return [F(x, 8) for x in diff]


def orbit_ranks():
    histogram = Counter(sum((0, 1, -1, 0)[x] for x in w) for w in WORDS)
    dims = [histogram[j] for j in range(-4, 5)]
    check(dims == [comb(8, 4+j) for j in range(-4, 5)], 'weight dimensions')
    comm = sum(v*v for v in dims)
    check(comm == comb(16, 8) == 12870, 'common transport commutant')
    h = {}
    for order in (1, 2, 4, 5, 8, 9):
        groups = Counter()
        for k, v in histogram.items():
            groups[k % order] += v
        h[str(order)] = dict(central=groups[0], blocks=len(groups),
                             parameters=sum(v*v for v in groups.values()))
    return dict(multiplicities=dims, parameters=comm, independent_phases=6**4,
                orders=h)


def compression():
    check(det(B) == -4, 'normalizing orientation')
    metric = congruent(transpose(B), G)
    check(metric == [[-2, 0, 0, 0], [0, 2, 0, 0], [0, 0, 2, 0],
                     [0, 0, 0, -2]], 'split form')
    c = coefficients(B)
    # Right inverse on the four-dimensional span, via B^{-1} on each factor.
    # The tensor of inverse columns on V is evaluated using the same pair law.
    inv_t = transpose(inv(B))
    lift = transpose(pair_rows(congruent(transpose(inv_t), G), det(inv_t)))
    check(mm(c, lift) == eye(4), 'four outputs span')
    r = wave(F(3, 5), F(4, 5))
    check(coefficients(mm(B, r)) == c, 'phase independence')
    f1, f2 = [[2, 3], [1, 2]], [[1, -5], [0, 1]]
    check(coefficients(mm(tensor(f1, f2), B)) == c, 'real frame independence')
    for sign in (1, -1):
        s = [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, sign]]
        check(mm(r, s) == mm(s, r), 'commutation')
        test = coefficients(mm(B, s))
        check(test[:3] == c[:3] and test[3] == [sign*x for x in c[3]], 'orientation control')
    shear = eye(4)
    shear[0][3] = 1
    rival = coefficients(mm(B, shear))
    check(mm(r, shear) == mm(shear, r) and rival[:3] != c[:3] and rival[3] == c[3],
          'metric rival')
    # Compare whole physical product launches, not just basis vectors.
    poles = [[1, 0, 0, 1], [1, 0, 0, -1], [1, 1, 0, 0], [1, 0, 1, 0]]
    table = [prod(v[j] for v, j in zip(poles, w)) for w in WORDS]
    vals = [dot(a, table) for a in c]
    check(vals[3] and all(u[0]**2 == dot(u[1:], u[1:]) for u in poles), 'pure launches')
    check([dot(a, table) for a in rival][:3] != vals[:3], 'metric changes measured output')
    # Ask for the nonzero columns of the composite coefficient map, in rising Z cost.
    # Zero columns never require reading. The order depends only on the instrument.
    needed = [w for w, col in zip(WORDS, transpose(c)) if any(col)]
    extras = sorted((w for w in needed if 3 in w), key=lambda w: (w.count(3), w))
    hist = [sum(w.count(3) == n for w in needed) for n in range(5)]
    check(hist == [21, 24, 18, 0, 1], 'sparse acquisition')
    for w in extras:
        d = relative_word(w)
        check(d[WORDS.index(w)] == 2 and sum(map(abs, d)) == 2 and any(dot(a, d) for a in c),
              'a required reading lacks a witness')
    # The worst-case adaptive proof uses a common interior mixture, not a pair
    # on a branch which the observer might never visit. See the text and Limit.lean.
    check(len(set(extras)) == 43 and len(needed) == 64, 'projection support')
    return dict(rank=4, pullback=metric, determinant=det(B), direct_by_z=hist,
                word_menu=[word(w) for w in extras], necessary_from_full_power=len(extras),
                paired_missing=None, four_pure_rows=poles, example=list(map(str, vals)),
                reversed_Z=list(map(str, [*vals[:3], -vals[3]])),
                sheared_N=[str(dot(a, table)) for a in rival])
