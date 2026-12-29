"""Independently check the synthetic contour winding on the nine-station clock.

Read stored decimal endpoints as rationals. Signed ray crossings compute
the polygonal winding. A separate guard brackets the original .47-turn
rejection without trigonometric rounding. Agreement of sampled polygons
is still a test on those polygons, not a continuous interpolation theorem.
"""
from fractions import Fraction as F
import json
from itertools import product

from coordinates import HERE, check


def turn(x, y, k):
    return ((x, y), (-y, x), (-x, -y), (y, -x))[k % 4]


def count(poly):
    if any(x*x+y*y <= F(1, 10**14) for x, y in poly):
        return None
    winding = 0
    for (x, y), (u, v) in zip(poly, poly[1:]+poly[:1]):
        cross = x*v-y*u
        dot = x*u+y*v
        if dot < 0:
            # cos(.94 pi)^2 = cos(.06 pi)^2 lies strictly inside
            # (95/100, 99/100) by the first three cosine terms and
            # 3 < pi < 22/7. Require the stored inputs to miss this band.
            fraction = dot*dot/(dot*dot+cross*cross)
            if fraction >= F(99, 100):
                return None
            check(fraction <= F(95, 100), 'angle too close to the guard for this certificate')
        if y <= 0 < v and cross > 0:
            winding += 1
        if v <= 0 < y and cross < 0:
            winding -= 1
    return winding


def reading(row, k, order):
    def transform(p):
        pts = [turn(*z, k) for z in p]
        return pts if order == 1 else pts[:1]+pts[1:][::-1]
    ring, edge = map(transform, row)
    check(len(ring) == 72 and len(edge) == 12, 'two independent sample lists')
    values = [count(ring[::step]) for step in (8, 4, 2, 1)]
    direct = count(edge)
    signs = [(a > 0)-(a < 0) if a is not None and a == b == direct else None
             for a,b in zip(values, values[1:])]
    return dict(counts=values, edge=direct, sign=signs)


def audit():
    base = HERE/'waves'
    rings = json.loads((base/'rings.json').read_text('utf8'), parse_float=F)
    expected = json.loads((base/'summary.json').read_bytes())['clock']
    check(set(rings) == set(expected) == {'1','10','24','28'}, 'contour examples')
    tested = 0
    for key, k, order in product(rings, range(4), (-1,1)):
        result = reading(rings[key], k, order)
        def flip(n):
            return n*order if n is not None else None
        for label in ('counts', 'sign'):
            check(result[label] == list(map(flip, expected[key][label])), (key, k, order, label))
        check(result['edge'] == flip(expected[key]['edge']), 'direct winding')
        tested += 1
    check(expected['10']['sign'] == [0,0,0] and expected['1']['sign'] == [None]*3,
          'withheld versus zero')
    check(expected['28']['counts'] == [0,None,1,1] and expected['28']['sign'] == [None,None,1],
          'refinement required')
    check(reading(rings['24'], 2, 1)['sign'][0] == 1 and
          reading(rings['24'], 2, -1)['sign'][0] == -1, 'one half turn, both winding signs')
    return dict(tests=tested, levels=[9,18,36,72], contours=expected)
