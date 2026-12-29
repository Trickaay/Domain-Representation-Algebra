"""A seven-word witness and an independent check of the boundary argument."""
from fractions import Fraction as F
from itertools import product
from math import prod
from coordinates import (WORDS, check, dot, eliminate, pair_rows, word)
from feasibility import shape, witness
from cone import mixture


def response(w, x_axis, full):
    """Expand (prod(N+Y)+prod(N-Y))/2 - Re prod(X+iZ), or exchange X and Y."""
    y_axis = 3-x_axis
    positive = int(set(w) <= {0, y_axis} and w.count(y_axis) % 2 == 0)
    z = w.count(3)
    negative = (set(w) <= {x_axis, 3} and (full or z == 0) and z % 2 == 0)
    return positive - int(negative)*(-1)**(z//2)


def readout(axis=1, full=True):
    return [response(w, axis, full) for w in WORDS]


def even(w):
    return all(w.count(k) % 2 == 0 for k in range(1, 4))


def flip(u):
    n, x, y, z = u
    return n, -x, -y, z


def equations(columns):
    """Constraints from values and sphere tangents at paired axis launches."""
    rows = set()
    def add(lanes):
        row = tuple(prod(u[i] for u, i in zip(lanes, w)) for w in columns)
        if any(row):
            rows.add(row)

    axes = [(1, *(s*int(j == i) for j in range(3))) for i in range(3) for s in (-1, 1)]
    for u, v, j in product(axes, axes, (1, 2, 3)):
        rays = [u, v, flip(v)]
        rays.insert(j, flip(u))
        add(rays)
        for k, r in enumerate(rays):
            for i in range(1, 4):
                if r[i] == 0:
                    diff = rays.copy()
                    diff[k] = tuple(int(l == i) for l in range(4))
                    add(diff)
    at_axes = len(eliminate(sorted(rows), len(columns))[1])
    # A single diagonal direction in the XY plane. Clear denominators.
    r = (5, 3, 4, 0)
    add([r, flip(r), r, flip(r)])
    return at_axes, sorted(rows)


def boundary():
    cols = [w for w in WORDS if even(w)]
    count, eq = equations(cols)
    pivots = eliminate(eq, len(cols))[1]
    check((len(cols), count, len(pivots)) == (40, 37, 38), 'supporting forms')
    wx, wy = readout(), readout(2)
    for f in (wx, wy):
        d = [v for w, v in zip(WORDS, f) if even(w)]
        check(all(dot(row, d) == 0 for row in eq), 'tangent test')
    check(wx != wy and wx[0] == wy[0] == 1, 'independent null vectors')
    sets = [[word(w) for w, t in zip(WORDS, f) if 3 in w and t] for f in (wx, wy)]
    check(all(len(t) == 7 for t in sets) and set.intersection(*map(set, sets)) == {'ZZZZ'},
          'transverse supports')
    for full in (False, True):
        x, y = readout(1, full), readout(2, full)
        check([F(u+v, 2) for u, v in zip(x, y)] == witness(full), 'symmetric witness')
        for a, b, c in product((-1, 0, 2), repeat=3):
            factor = (1+c)*(1-c-2*a) if full else 1-2*a
            for w in (x, y):
                check([dot(w, row) for row in pair_rows(shape(a, b, c), 1)]
                      == [factor]*3+[0], 'evaluation on invariant span')
    # The same 36 shots as the visibility test, recomputed using a direct axis law.
    law = []
    for axis, mass in enumerate((F(4, 9), F(4, 9), F(1, 9))):
        for s in (-1, 1):
            r = (1, *(s*int(i == axis) for i in range(3)))
            law.append((mass/2, [r, flip(r)]))
    t, size = mixture((p*q, u+v) for (p, u), (q, v) in product(law, repeat=2))
    target = pair_rows(shape(F(4, 9), 0, F(4, 9)), 1)[0]
    check(all(x == y for w, x, y in zip(WORDS, t, target) if 3 not in w), 'all power data')
    check(dot(readout(1, False), t) == F(1, 9) and dot(wx, t) == 0 and
          dot(wx, target) == -F(13, 27), 'directional separation')
    return dict(even_columns=len(cols), axis_rank=count, distinct_constraints=len(eq),
                tangent_rank=len(pivots), nullity=len(cols)-len(pivots), supplements=sets,
                uniform_size=7, visible=sum(t != 0 for t in readout(1, False)),
                demonstration=dict(scale='3/2', launches=size, measured=str(dot(wx, t)),
                                   candidate=str(dot(wx, target))))


if __name__ == '__main__':
    import json
    print(json.dumps(boundary(), indent=2))
