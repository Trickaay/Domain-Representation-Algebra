"""Exact, normalized positive mixtures and sharp distances to the pulled-back span."""
from fractions import Fraction as F
from itertools import product
from math import prod
from coordinates import (B, G, WORDS, check, coefficients, congruent, det, dot, inv, mm,
                         pair_rows, transpose)
from paths import wave


def pole(j, t):
    return (1, *(t*int(i == j) for i in range(1, 4)))


def mixture(stream):
    table = [F(0)]*256
    total, size = F(0), 0
    for weight, lanes in stream:
        check(weight > 0 and len(lanes) == 4 and
              all(v[0] == 1 and dot(v[1:], v[1:]) == 1 for v in lanes), 'pure factors')
        total += weight
        size += 1
        for i, w in enumerate(WORDS):
            table[i] += weight*prod(u[j] for j, u in zip(w, lanes))
    check(total == 1 and table[0] == 1, 'unit mixture')
    return table, size


def even(q):
    for j in range(1, q+1):
        for a, b, c in product((-1, 1), repeat=3):
            yield F(1, 8*q), [pole(j, s) for s in (a, b, c, a*b*c)]


def pair_law():
    # XX and YY anticorrelate, ZZ correlates, remaining mass independent.
    for j, relative in enumerate((-1, -1, 1), start=1):
        for t in (-1, 1):
            yield F(1, 8), [pole(j, t), pole(j, t*relative)]
    for a, b in product((-1, 1), repeat=2):
        yield F(1, 16), [pole(3, a), pole(3, b)]


def fixed_lift(a):
    r = inv(a)
    return transpose(pair_rows(congruent(r, G), det(r)))


def boundary():
    lift = fixed_lift(B)
    diag = [WORDS.index((i,)*4) for i in range(4)]
    check([lift[i] for i in diag] == [[F(1, 4)]*3+[0]]*4, 'equal letters')
    record = {}
    for q in (2, 3):
        t, size = mixture(even(q))
        check(all(x == (1 if i == 0 else F(1, q) if i in diag[1:q+1] else 0)
                  for i, x in enumerate(t)), 'parity cancellation')
        a = F(q+1, 2*q)
        candidate = [dot(row, [4*a/3]*3+[0]) for row in lift]
        residuals = [abs(z-x) for w, z, x in zip(WORDS, t, candidate) if max(w) <= q]
        gap = max(residuals)
        check(gap == F(q-1, 2*q), 'sharp on visible coordinates')
        record[str(q)] = dict(launches=size, visible=len(residuals), max_norm=str(gap),
                              comparison_diagonal=str(a))
    # A rescaling that commutes with every phase has a nonzero physical member.
    scale = [[int(i == j)*(1 if i == 0 else 2) for i in range(4)] for j in range(4)]
    change = wave(F(3, 5), F(4, 5))
    check(mm(change, scale) == mm(scale, change), 'commuting scale')
    different = mm(B, scale)
    t, count = mixture((p*q, u+v) for (p, u), (q, v) in product(pair_law(), repeat=2))
    check(all(t[i] == 4*r[0] for i, r in enumerate(fixed_lift(different))),
          'scaled physical member')
    check([dot(r, t) for r in coefficients(different)] == [4, 0, 0, 0],
          'scaled coefficient readback')
    check(t[diag[1]] != t[0], 'different normalized answer')
    record['scaled'] = dict(launches=count, diagonal=[str(t[i]) for i in diag],
                            invariant_coefficients=[4, 0, 0, 0])
    return record
