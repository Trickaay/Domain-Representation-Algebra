"""The rational target, the marked readings and the four invariant coefficients.

All columns here are ordinary ordered tensor coordinates. No analytic period matrix
is inferred from a wave. Only the final interpretation uses a Hodge group.
"""
from fractions import Fraction as F
from itertools import permutations, product
from math import comb, prod, lcm
from pathlib import Path
import json

HERE = Path(__file__).resolve().parent
WORDS = list(product(range(4), repeat=4))
PAIRINGS = [(0, 1, 2, 3), (0, 2, 1, 3), (0, 3, 1, 2)]
# In the rational basis ac,ad,bc,bd the two factors cross once.
G = [[0, 0, 0, -1], [0, 0, 1, 0], [0, 1, 0, 0], [-1, 0, 0, 0]]
Q = [[1, 0, 0, 0], [0, -1, 0, 0], [1, 0, 1, 0], [-3, -1, 0, 2]]
# One *chosen* normalized map from N,X,Y,Z into real period frames.
B = [[1, 1, 0, 0], [0, 0, 1, -1], [0, 0, 1, 1], [1, -1, 0, 0]]


def check(condition, message):
    if not condition:
        raise ValueError(message)


def word(w):
    return ''.join('NXYZ'[i] for i in w)


def transpose(m):
    return [list(v) for v in zip(*m, strict=True)]


def eye(n):
    return [[int(i == j) for j in range(n)] for i in range(n)]


def times(f, m):
    return [[f*x for x in r] for r in m]


def dot(a, b):
    return sum(x*y for x, y in zip(a, b, strict=True) if x and y)


def mm(a, b):
    bt = transpose(b)
    return [[dot(r, c) for c in bt] for r in a]


def congruent(a, g):
    return mm(mm(a, g), transpose(a))


def tensor(a, b):
    return [[x*y for x in r for y in s] for r in a for s in b]


def sign(p):
    return (-1)**sum(x > y for j, x in enumerate(p) for y in p[j+1:])


def det(a):
    return sum(sign(p)*prod(r[j] for r, j in zip(a, p))
               for p in permutations(range(len(a))))


def eliminate(m, n):
    a = [list(map(F, row)) for row in m]
    pivots = []
    for j in range(n):
        k = len(pivots)
        r = next((i for i in range(k, len(a)) if a[i][j]), None)
        if r is None:
            continue
        a[k], a[r] = a[r], a[k]
        a[k] = [x/a[k][j] for x in a[k]]
        for i, row in enumerate(a):
            if i != k and row[j]:
                a[i] = [x-row[j]*y for x, y in zip(row, a[k], strict=True)]
        pivots.append(j)
    return a, pivots


def inv(a):
    n = len(a)
    b, pivots = eliminate([row + r for row, r in zip(a, eye(n))], n)
    check(len(pivots) == n, 'singular matrix')
    return [row[n:] for row in b]


def strings(a):
    return [list(map(str, row)) for row in a]


def marking(counts):
    """Solve from signed multiplicities. The last two sweeps use ell = a-b."""
    def recover(pair):
        d, e, c, s = [u-v for u, v in pair]
        return [d, 12*(c+s), 2*e-d, F(3*d, 2)+3*c]

    def plus(a, b, sg=1):
        return [x + sg*y for x, y in zip(a, b, strict=True)]

    check(set(counts) == {'ad', 'bc', 'lc', 'ld'}, 'sweep labels')
    ad, bc, lc, ld = [recover(counts[k]) for k in ('ad', 'bc', 'lc', 'ld')]
    ac, bd = plus(lc, bc), plus(ad, ld, -1)
    return times(F(1, 48), transpose([ac, ad, bc, bd]))


def pair_rows(g, volume):
    """Rows of the three pair products and the alternating volume form."""
    return [[g[w[i]][w[j]] * g[w[k]][w[l]] for w in WORDS]
            for i, j, k, l in PAIRINGS] + [
                [volume*sign(w) if len(set(w)) == 4 else 0 for w in WORDS]]


Vt = pair_rows(G, 1)
GRAM = mm(Vt, transpose(Vt))
GI = inv(GRAM)


def coefficients(a):
    """All 4 x 256 projected coefficients for a repeated local map a."""
    return mm(GI, pair_rows(congruent(transpose(a), G), det(a)))


def apply4(rows, w):
    return [prod(rows[i][v] for i, v in zip(w, u)) for u in WORDS]


def binary(i, j):
    # Six times the one-factor projector on four letters.
    if sum(i) != 2 or sum(j) != 2:
        return 0
    return [2, -1, 2][dot(i, j)]


def checks_on_target():
    counts = json.loads((HERE/'inputs/counts.json').read_bytes())
    gamma = marking(counts)
    check(times(48, gamma) == [[8, -16, 16, 0], [0, 0, 0, 48], [-8, 40, 8, 0],
                                [0, -24, 24, 0]], 'column reconstruction')
    check(det(gamma) == F(1, 12) and det(Q) == -2, 'oriented marking')
    check(GRAM == [[16, 4, 4, 0], [4, 16, 4, 0], [4, 4, 16, 0],
                   [0, 0, 0, 24]], 'independent basis')
    # Compare the entry formula to the independent basis expansion everywhere.
    split = [(tuple(x//2 for x in w), tuple(x % 2 for x in w)) for w in WORDS]
    c = times(72, mm(GI, Vt))
    check(all(x.denominator == 1 for row in c for x in row), 'integer lift')
    c = [list(map(int, r)) for r in c]
    p72 = mm(transpose(Vt), c)
    check(all(p72[i][j] == 2*binary(a, u)*binary(b, v)
              for i, (a, b) in enumerate(split) for j, (u, v) in enumerate(split)),
          'binary formula')
    check(mm(c, transpose(Vt)) == times(72, eye(4)), 'four-dimensional image')
    # Build the conjugated projector as a product through the four coefficients.
    marked = transpose(pair_rows(congruent(gamma, G), det(gamma)))
    reduce_marked = coefficients(inv(gamma))
    check(mm(reduce_marked, marked) == eye(4), 'marked left inverse')
    proj = mm(marked, reduce_marked)
    denom, support = 1, 0
    for row in proj:
        for x in row:
            if x:
                denom = lcm(denom, x.denominator)
                support += 1
    check((denom, support) == (1944, 32813) and proj != transpose(proj), 'conjugated projector')
    # Transport probes on the invariant span.
    r = mm(Q, gamma)
    rows = pair_rows(congruent(r, G), det(r))
    slots = ['DDII', 'DIDI', 'DIID', 'DTIR']
    ids = [int(''.join(str('DTIR'.index(x)) for x in w), 4) for w in slots]
    reads = [transpose(rows)[j] for j in ids]
    check(times(-18, reads) == [[2, 0, 0, 0], [0, 2, 0, 0], [0, 0, 2, 0],
                                [0, 0, 0, 3]], 'diagonal readout')
    check(all(dot(apply4(r, WORDS[j]), v) == reads[i][k]
              for i, j in enumerate(ids) for k, v in enumerate(Vt)), 'direct evaluation')
    # u^4 is silent on the four coefficient tests. TTTT rules out membership.
    u = [0, -2, 0, -1]
    wrong = [prod(dot(Q[k], u) for k in w) for w in WORDS]
    t = WORDS.index((1, 1, 1, 1))
    check(all(wrong[i] == 0 for i in ids) and wrong[t] == 16 and
          all(v[t] == 0 for v in rows), 'off-span witness')
    changed = json.loads(json.dumps(counts))
    changed['ad'][0].reverse()
    check(marking(changed) != gamma, 'local orientation control')
    check(pair_rows(congruent(times(-1, r), G), det(times(-1, r))) == rows,
          'global sign at even length')
    return dict(ambient=len(WORDS), central=comb(8, 4), rational_rank=4,
                marked_gamma=strings(gamma), gram=GRAM, compared_entries=256**2,
                marked_denominator=denom, marked_nonzero=support,
                probes=slots, responses=strings(reads), silent_rival_TTTT=wrong[t])
