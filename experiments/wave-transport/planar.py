"""Separate a planar axis, the sign of a component and two signed flows.

Use a common direction and two real analyser axes. This is an extra
experiment with two resolved modes. It cannot be reconstructed from the
one-mode wave amplitudes alone.
"""
from fractions import Fraction as F
from itertools import product
from coordinates import check

# (xx, xy, yy) represents a real symmetric two by two matrix.
def plus(a, b, sign=1):
    return tuple(x + sign*y for x, y in zip(a, b, strict=True))


def scale(a, k):
    return tuple(k*x for x in a)


def components(d):
    a, b, c = d
    return a+c, a-c, 2*b


def det(d):
    a, b, c = d
    return a*c-b*b


def psd(d):
    return d[0] >= 0 and d[2] >= 0 and det(d) >= 0


def read(d):
    a, b, c = d
    return a, F(a+2*b+c, 2), c


def recover(settings):
    x, diag, y = settings
    return x, diag-F(x+y, 2), y


def rotate(d, co, si):
    a, b, c = d
    return (a*co*co-2*b*co*si+c*si*si,
            (a-c)*si*co+b*(co*co-si*si),
            a*si*si+2*b*si*co+c*co*co)


def classify(d):
    s, x, y = components(d)
    value = s*s-x*x-y*y
    check(value == 4*det(d), 'orthogonal flux test')
    if value < 0:
        return 'opposed'
    if not value:
        return 'zero' if not any(d) else 'one zero'
    return 'same'


def examples():
    # Identical summed planar polarization, including its preferred axis.
    c = (F(4), F(0), F(1))
    return c, {
        'same': (F(1, 8), F(0), F(3, 8)),
        'opposed': (F(-1, 2), F(0), F(1)),
        'same trace, hidden axis': (F(1, 4), F(1, 2), F(1, 4)),
        'rank one': (F(1, 2), F(0), F(0)),
        'balanced': (F(-1), F(0), F(1)),
        'zero': (F(0), F(0), F(0)),
    }


def beams(c, d):
    a = scale(plus(c, d), F(1, 2))
    b = scale(plus(c, d, -1), F(1, 2))
    check(psd(a) and psd(b) and plus(a, b) == c and plus(a, b, -1) == d,
          'unphysical directional split')
    return a, b


def audit():
    c, rows = examples()
    out = {}
    for name, d in rows.items():
        f, r = beams(c, d)
        check(recover(read(d)) == d, 'three analysers')
        s, x, y = components(d)
        check(classify(d) == classify(scale(d, -1)), 'orientation')
        out[name] = dict(trace=str(s), contrast=[str(x), str(y)],
                         determinant=str(det(d)), inference=classify(d),
                         reads=list(map(str, read(d))), forward=list(map(str, f)),
                         reverse=list(map(str, r)))
    check([classify(d) for d in rows.values()] ==
          ['same', 'opposed', 'opposed', 'one zero', 'opposed', 'zero'], 'controls')
    for d in list(rows.values())[:2]:
        s, x, _ = components(d)
        check(s == F(1, 2) and s*x < 0, 'opposed trace and contrast in both cases')
    check(read(rows['same trace, hidden axis'])[0::2] == (F(1, 4), F(1, 4)),
          'two positive readings can hide opposition')
    # Equal XX and YY, unequal diagonal reading. For each single omitted
    # reading there is a pair with distinct answers and even the same C.
    rivals = [((1, 0, 1), (0, F(1, 2), 1)),
              ((F(1, 4), 0, F(1, 4)), rows['same trace, hidden axis']),
              ((1, 0, 1), (1, F(1, 2), 0))]
    for i, (a, b) in enumerate(rivals):
        for d in [a, b]:
            beams((4, 0, 4), d)
        check(classify(a) == 'same' and classify(b) == 'opposed' and
              [j for j, (u, v) in enumerate(zip(read(a), read(b))) if u != v] == [i],
              'analyser left out')
    count = 0
    for d in product(range(-3, 4), repeat=3):
        s, x, y = components(d)
        for a, b, n in ((1, 0, 1), (0, 1, 1), (-1, 0, 1), (3, 4, 5), (5, -12, 13)):
            co, si = F(a, n), F(b, n)
            u, v = co*co-si*si, 2*co*si
            dd = rotate(d, co, si)
            check(components(dd) == (s, u*x-v*y, v*x+u*y) and det(d) == det(dd)
                  and recover(read(dd)) == dd, 'spin two')
            count += 1
    return dict(summed=list(map(str, c)), examples=out, rotation_tests=count,
                linear_settings=[0, 45, 90], one_omitted_rivals=len(rivals))
