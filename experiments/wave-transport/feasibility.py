"""Exact witnesses for overlap of the positive cone with a calibrated fixed span.

The sign-averaged statistic is linear. It makes sense both on the observed
power words and on the projection of an arbitrary candidate fixed tensor.
"""
from fractions import Fraction as F
from itertools import product
from coordinates import (B, WORDS, check, dot, mm, pair_rows, word)
from cone import fixed_lift, mixture


def shape(a, b, c):
    return [[1, 0, 0, b], [0, -a, 0, 0], [0, 0, -a, 0], [b, 0, 0, c]]


def merge(u, v):
    """The last entry is the single-excitation statistic on the joined slots."""
    h, x, y, t = u
    k, p, q, s = v
    return h*k, x*k+h*p, y*k+h*q, t*k+h*s+2*(x*p+y*q)


def evaluate(w, sign):
    h, x, y, t = 1, 0, 0, 0
    for j in w:
        v = [(1, 0, 0, 1), (0, 1, 0, 0), (0, 0, 1, 0), (sign, 0, 0, -sign)][j]
        h, x, y, t = merge((h, x, y, t), v)
    return F(t, 4)


def witness(full=True):
    return [F(evaluate(w, -1)+evaluate(w, 1), 2) if full else evaluate(w, 0) for w in WORDS]


def pair_source(u, v, bias, radius):
    """A rational instance of the general square-root construction.

    A shared z sign has mean bias, and the two transverse signs are fair.
    Independent antipodal mixing gives each lane the required shorter mean.
    """
    check(2*u*u+v*v == radius**2 and 0 < radius <= 1 and abs(bias) <= 1, 'pair law')
    for x, y, z, s, t in product((-1, 1), repeat=5):
        q = (1+z*bias)*(1+s*radius)*(1+t*radius)/32
        if q:
            yield q, [(1, s*x*u/radius, s*y*u/radius, s*z*v/radius),
                      (1, -t*x*u/radius, -t*y*u/radius, t*z*v/radius)]


def distribution(rows, pair):
    rows = list(rows)
    check(sum(q for q, _ in rows) == 1, 'pair mass')
    for q, rays in rows:
        check(q > 0 and all(u[0] == 1 and dot(u[1:], u[1:]) == 1 for u in rays), 'pure')
    actual = [[sum(q*u[i]*v[j] for q, (u, v) in rows) for j in range(4)] for i in range(4)]
    check(pair == actual, 'pair moments')
    return len(rows)


def audit():
    power, full = witness(False), witness()
    expected = []
    for w in WORDS:
        types = word(sorted(w))
        v = {'NNNN': 1, 'ZZZZ': -1, 'NNXX': F(1, 2), 'NNYY': F(1, 2),
             'XXZZ': F(1, 2), 'YYZZ': F(1, 2)}.get(types, 0)
        expected.append(v)
    check(full == expected and power == [x if 3 not in w else 0
                                          for w, x in zip(WORDS, full)], 'witness expansion')
    extra = [word(w) for w, x in zip(WORDS, full) if x and 3 in w]
    check(len(extra) == 13 and sum(x != 0 for x in power) == 13, 'support')
    # Three independent variables. Degree at most two in each coordinate.
    # A tensor grid of three values per coordinate determines each polynomial.
    grid = [F(-2), F(0), F(3)]
    for a, b, c in product(grid, repeat=3):
        basis = pair_rows(shape(a, b, c), 1)
        for j, observed in [(-1, [evaluate(w, -1) for w in WORDS]),
                            (1, [evaluate(w, 1) for w in WORDS]), (0, power)]:
            factor = (1 + 2*j*b+j*j*c)*(1-j*j*c-2*a)
            check([dot(observed, r) for r in basis] == [factor]*3+[0], 'polynomial grid')
        check([dot(full, r) for r in basis] == [(1+c)*(1-c-2*a)]*3+[0], 'flip average')
    # A calibrated ellipsoid, including a nonzero mixed NZ moment.
    biased = []
    for r in [F(1), F(3, 4)]:
        u, v, bias = 2*r/3, r/3, F(-1, 2)
        pair = shape(u*u, v*bias, v*v)
        count = distribution(pair_source(u, v, bias, r), pair)
        vals = [dot(row, pair_rows(pair, 1)[0]) for row in (power, full)]
        check(vals[1] == (1+v*v)*(1-r*r), 'biased margin')
        biased.append(dict(radius=str(r), atoms_per_pair=count, readings=list(map(str, vals))))
    scales = {}
    for beta in [F(1), F(3, 2), F(2)]:
        a = 1/beta**2
        scale = [[int(i == j)*(beta if i else 1) for i in range(4)] for j in range(4)]
        basis = fixed_lift(mm(B, scale))
        projected = [[4*dot(v, col) for col in zip(*basis)] for v in [power, full]]
        check(projected == [[1-2*a]*3+[0], [(1+a)*(1-3*a)]*3+[0]], 'scaled fixed span')
        scales[str(beta)] = dict(power=str(projected[0][0]), full=str(projected[1][0]))
    # A positive source with a matching power table at scale 3/2 but no full match.
    rows = []
    for j in (1, 2, 0):
        for s in (-1, 1):
            p = F(2, 9) if j else F(1, 18)
            u = (1, s*int(j == 1), s*int(j == 2), s*int(j == 0))
            v = (1, -u[1], -u[2], s*int(j == 0))
            rows.append((p, [u, v]))
    distribution(rows, shape(F(4, 9), 0, F(1, 9)))
    actual, count = mixture((p*q, u+v) for (p, u), (q, v) in product(rows, repeat=2))
    desired = pair_rows(shape(F(4, 9), 0, F(4, 9)), 1)[0]
    check(all(u == v for w, u, v in zip(WORDS, actual, desired) if 3 not in w), '81-word rival')
    check(dot(full, actual) == 0 and dot(full, desired) == -F(13, 27), 'strict separation')
    return dict(extra=extra, visible_terms=13, comparisons=27*4*4, scales=scales,
                tilted=biased, hidden_extension=dict(shots=count, identical_power_words=81,
                measured=str(dot(full, actual)), proposed=str(dot(full, desired))))


if __name__ == '__main__':
    import json
    print(json.dumps(audit(), indent=2))
