"""Check the finite Fourier step in polynomial descent, including a clock alias."""
from fractions import Fraction as F
from coordinates import check, dot

# A real series is (DC, {frequency : (cosine coefficient, sine coefficient)}).
def row(s, cap):
    dc, pairs = s
    check(all(1 <= j <= cap for j in pairs), 'Fourier range')
    return [dc, dc] + [x for j in range(1, cap+1) for x in pairs.get(j, (0, 0))]


def shift(s, c, t):
    dc, pairs = s
    u, v = 1, 0
    out = {}
    for j in range(1, max(pairs, default=0)+1):
        u, v = u*c-v*t, u*t+v*c
        if j in pairs:
            a, b = pairs[j]
            out[j] = a*u+b*v, b*u-a*v
    return dc, out


def gram(series, cap):
    rows = [row(v, cap) for v in series]
    return [[dot(a, b) for b in rows] for a in rows]


def folded(s, period):
    dc, pairs = s
    check(period % 2 == 1, 'odd sample period')
    freq = {}
    for j, (a, b) in pairs.items():
        k = j % period
        if k == 0:
            dc += a
        else:
            if k > period//2:
                k, b = period-k, -b
            x, y = freq.get(k, (0, 0))
            freq[k] = x+a, y+b
    return dc, freq


def audit():
    # Unit equatorial inputs in every lane and a common rotation t:
    # U = product(X+iY), V = product over first three lanes times N in the last.
    # Outputs are (1+Re U^3, Im U^3, Re V, Im V), polynomials in table entries.
    series = [(1, {12: (1, 0)}), (0, {12: (0, 1)}), (0, {3: (1, 0)}), (0, {3: (0, 1)})]
    expected = [[3, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]]
    test = gram(series, 12)
    check(test == expected, 'two times the orbit second moment')
    at_zero = [1, 0]*13
    check([dot(row(s, 12), at_zero) for s in series] == [2, 0, 1, 0], 'origin')
    shifted = [shift(s, F(3, 5), F(4, 5)) for s in series]
    check(gram(shifted, 12) == test, 'shift invariance')
    mixed = series + [(2, {3: (2, -3), 4: (1, 2)}), (-1, {3: (4, 1), 12: (-1, 2)})]
    check(gram([shift(s, F(-5, 13), F(12, 13)) for s in mixed], 12)
          == gram(mixed, 12), 'off-diagonal controls')
    short = gram([folded(s, 9) for s in series], 4)
    long = gram([folded(s, 25) for s in series], 12)
    check(long == test and short[0][2] == short[1][3] == 1, 'nonlinear clock alias')
    return dict(maximum_frequency=12, twice_moment=test, clock_nine=short,
                long_clock=25, phase_pairs=[[3, 4, 5], [-5, 12, 13]])
