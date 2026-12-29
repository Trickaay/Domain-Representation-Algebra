"""Harmonic coordinates from the flat matrix and from four wave factors.

The 81 by 81 trace transform is derived by a tridiagonal recurrence. The
independent 256 by 256 change of basis uses integer highest vectors. All
Gram, weight, lowering and rank checks here use exact arithmetic.
"""
from collections import Counter
import csv
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations, product
from math import comb, gcd, lcm, prod

from coordinates import check, HERE, WORDS
from paths import phase_steps, visits, P
from axes import pivot, vector

SLOTS = [(l, m) for l in range(9) for m in range(-l, l+1)]
LANE = (0, -1, 0, 1)  # N, (X-iY)/sqrt(2), Z, -(X+iY)/sqrt(2)


def slot(u, v):
    return max(u, v), u-v


def cell(l, m):
    return l+min(m, 0), l-max(m, 0)


def weight(j):
    u, v = divmod(j, 9)
    a, b = divmod(280*comb(8, v), comb(8, u))
    check(not b, 'integral trace metric')
    return a


def primitive(q):
    den = lcm(*(F(a).denominator for a in q.values()))
    row = {i: int(a*den) for i, a in q.items() if a}
    g = gcd(*row.values())
    check(g > 0, 'nonzero mode')
    return {i: v//g for i, v in sorted(row.items())}


def trace_mode(l, m):
    # Unknown elements occupy a single signed diagonal.
    u, v = max(m, 0), max(-m, 0)
    x = F((-1)**(l+v))
    prev, row = 0, {}
    while u < 9 and v < 9:
        row[9*u+v] = x
        b = m*(m+1)+(u+1)*(8-u)+v*(9-v)-l*(l+1)
        value = b*x-v*(9-u)*prev
        if max(u, v) == 8:
            check(value == 0, 'terminal Casimir equation')
            break
        prev, x = x, value/((u+1)*(8-v))
        u, v = u+1, v+1
    return primitive(row)


@lru_cache(None)
def trace_rows():
    rows = []
    for l, m in SLOTS:
        a = trace_mode(l, m)
        for ll, mm, _, b in rows:
            check(not sum(x*b.get(j, 0)*weight(j) for j, x in a.items()), (ll, mm, l, m))
        norm = sum(x*x*weight(j) for j, x in a.items())
        check(all(divmod(j, 9)[0]-divmod(j, 9)[1] == m for j in a), 'signed diagonal')
        rows.append((l, m, norm, a))
    return rows


def step(q, n, up=False):
    # J_-/sqrt(2), or its transpose. Base-four digits belong to LANE.
    a = Counter()
    for j, x in q.items():
        for k in range(n):
            i = (j//(4**k)) % 4
            if i in ((1, 2) if up else (2, 3)):
                a[j+(1 if up else -1)*4**k] += x
    return {j: y for j, y in a.items() if y}


def extend(*parts):
    a = Counter()
    for q, digit, c in parts:
        for j, x in q.items():
            a[4*j+digit] += c*x
    return primitive(a)


def highest():
    old = [('', 0, {0: 1})]
    for n in range(4):
        new = []
        for path, l, q in old:
            new.append((path+'N', l, extend((q, 0, 1))))
            new.append((path+'+', l+1, extend((q, 3, 1))))
            if l:
                d = step(q, n)
                dd = step(d, n)
                new.append((path+'=', l, extend((q, 2, l), (d, 3, -1))))
                new.append((path+'-', l-1, extend(
                    (q, 1, l*(2*l-1)), (d, 2, 1-2*l), (dd, 3, 1))))
        for key, j, h in new:
            check(not step(h, n+1, True), ('raising', key, j))
        old = new
    return old


@lru_cache(None)
def joint():
    basis = []
    for key, l, v in highest():
        for m in range(l, -l-1, -1):
            row = primitive(v)
            check(all(sum(LANE[q] for q in WORDS[j]) == m for j in row), 'total order')
            lower = step(row, 4)
            back = step(lower, 4, True)
            scale = (l+m)*(l-m+1)//2
            check(back == {j: scale*x for j, x in row.items() if scale}, 'ladder norm')
            norm = sum(x*x for x in row.values())
            for _, _, mm, _, b in basis:
                if mm == m:
                    check(not sum(x*b.get(j, 0) for j, x in row.items()), 'orthogonal copies')
            basis.append((key, l, m, norm, row))
            v = lower
        check(not v, 'end of ladder')
    check(len(basis) == 256, 'square harmonic transform')
    return basis


def impulse():
    result = []
    for l, m, norm, a in trace_rows():
        if 40 in a:
            result.append([l, m, str(F(a[40]**2*weight(40), norm))])
    check([r[0] for r in result] == [0, 2, 4, 6, 8] and
          sum(F(v) for _, _, v in result) == 1, 'centre impulse')
    return result


def signature():
    basis = joint()
    copies = Counter(l for _, l, m, _, _ in basis if m == 0)
    orders = Counter(m for _, l, m, _, _ in basis)
    check([orders[i] for i in range(-4, 5)] == [1, 8, 28, 56, 70, 56, 28, 8, 1], 'order profile')
    check([copies[i] for i in range(5)] == [14, 28, 20, 7, 1], 'angular copies')
    bounds = {}
    for k, l in [(1, 8), (4, 7), (4, 8)]:
        bounds[str(k)+'x'+str((l+1)**2)] = [
            sum(min(n, k*(l+1-abs(m))) for m, n in orders.items()),
            sum((2*j+1)*min(k, n) for j, n in copies.items())]
    check(bounds == {'1x81': [53, 25], '4x64': [154, 73], '4x81': [174, 73]},
          'direct-sum capacity')
    return dict(degrees=[copies[j] for j in range(5)], orders=[orders[j] for j in range(-4, 5)],
                upper=bounds, products=sum(copies.values()), entries=len(basis),
                nonzero=sum(len(a) for *_, a in basis))


def diagonal():
    # Rational unit directions via stereographic projection. A rank 25
    # minor meets the harmonic degree-four upper bound on the diagonal.
    piv = {}
    for i, j in product(range(-3, 4), repeat=2):
        p = [1+i*i+j*j, 2*i, 2*j, 1-i*i-j*j]
        check(p[0]**2 == sum(x*x for x in p[1:]), 'normalized input')
        pivot(piv, vector([p]*4))
    check(len(piv) == 25, 'same-direction restriction')
    return len(piv)


def blocks():
    # Equal-order blocks. In a joint row, scalar factors are spectators.
    bins, out = {}, []
    for _, _, _, _, row in joint():
        def tag(j):
            w = WORDS[j]
            return (sum(LANE[q] for q in w), tuple(i for i, y in enumerate(w) if y == 0))
        key = tag(next(iter(row)))
        check(all(tag(j) == key for j in row), 'spectator')
        bins.setdefault(key, []).append(row)
    columns = []
    for key, rows in sorted(bins.items()):
        cols = [j for j in range(256) if tag(j) == key]
        columns += cols
        out.append(([1]*len(cols), [[r.get(j, 0) for j in cols] for r in rows]))
    check(sorted(columns) == list(range(256)) and len(out) == 80, 'product blocks')
    scalar = []
    for m in range(-8, 9):
        cols = [9*u+v for u, v in product(range(9), repeat=2) if u-v == m]
        rows = [a for _, k, _, a in trace_rows() if m == k]
        scalar.append(([weight(j) for j in cols], [[r.get(j, 0) for j in cols] for r in rows]))
    return out, scalar


def encode(block_list, centre):
    def pack(v):
        check(all(-centre <= x <= centre for x in v), 'centering')
        return sum((x+centre)*(2*centre+1)**i for i, x in enumerate(v))
    data = []
    for weights, rows in block_list:
        check(len(weights) == len(rows) and all(len(r) == len(rows) for r in rows), 'square')
        data.append('  ('+str(weights)+', '+str([pack(r) for r in rows])+')')
    return '[\n'+',\n'.join(data)+']'


def witness():
    study = (HERE/'proofs/HarmonicGram.lean').read_text(encoding='utf8')
    for name, b, c in zip(['joint', 'scalar'], blocks(), [15, 560], strict=True):
        expect = 'def '+name+' : List Block := '+encode(b, c)+'\n'
        check(study.count(expect) == 1, ('basis certificate', name))


def layer_test():
    # Specialization of the constant-radius mode phases already checked
    # in paths. Nonzero residues certify nonzero complex determinants.
    walks = visits()
    g = {(p, k): q for p, b, k, i, z, q in phase_steps(walks)
         if not b and i == len(walks[p])-1}
    dets = []
    for m in range(1, 9):
        p, q, u, v = [pow(g[name, k], m, P) for name in ('tri', 'kag') for k in (1, -1)]
        dets.append(((p-1)*(v-1)-(q-1)*(u-1)) % P)
    check(all(dets), 'nonzero order')
    # P_l(0) controls overlap of the two axis-invariant lines.
    zonal = [F(1), F(0)]
    for l in range(1, 8):
        zonal.append(-l*zonal[l-1]/(l+1))
    check(all(abs(t) < 1 for t in zonal[1:]), 'distinct axes')
    return dict(modulus=P, nonzero=dets, zonal=list(map(str, zonal)),
                complex_ranks=[72*3+9, 80*3+1, 80*3+1+81, 324])


def audit():
    check({cell(*t) for t in SLOTS} == set(product(range(9), repeat=2)) and
          all(slot(*cell(*t)) == t for t in SLOTS), 'slot inverse')
    seen = 0
    with (HERE/'inputs/routes.csv').open(encoding='ascii', newline='') as f:
        for t in csv.DictReader(f):
            i, j, k, l = map(int, t['word'])
            u, v = 3*i+j, 3*k+l
            degree, order = slot(u, v)
            check(cell(degree, order) == (int(t['row']), int(t['column'])) and
                  order == int(t['signedDiagonal']), 'route address')
            if t['route'] == 'kag' and t['step'] == '22':
                check((degree, order, t['word'], t['phaseClass']) == (8, 8, '2200', '7'), 'K22')
            seen += 1
    check(seen == 146, 'visits')
    witness()
    code = (HERE/'proofs/Coupling.lean').read_text(encoding='utf8')
    check('def columns : List Column := '+active_data()+'\n' in code, 'projected columns')
    return dict(walk_sites=seen, centre=impulse(), bridge=signature(), diagonal=diagonal(),
                layers=layer_test(), gram_blocks=[80, 17], fixed=fixed_gram(), measured_pairs=0)


@lru_cache(None)
def projected_columns():
    # Matrix of 18 times the four coefficient rows after changing to
    # complex spherical components. An overall real normalization of
    # 2^(k/2)*sqrt(norm) is omitted from each column here. Each integer
    # vector has a fixed number k of transverse symbols at its given m
    # only modulo 2. Move powers of two inside the sum to clear all
    # denominators to the largest k of matching parity.
    from coordinates import B, coefficients
    a = coefficients(B)
    check(all((18*x).denominator == 1 for v in a for x in v), 'integer projected rows')
    # For each column of the unitary inverse, list (row, power of i).
    options = [[(0, 0)], [(1, 0), (2, 1)], [(3, 0)], [(1, 2), (2, 1)]]
    ports = []
    for labels in WORDS:
        re, im = [0]*4, [0]*4
        k = sum(i in (1, 3) for i in labels)
        for terms in product(*(options[i] for i in labels)):
            w, p = zip(*terms)
            v = WORDS.index(w)
            phase = sum(p) % 4
            for i in range(4):
                (re if phase % 2 == 0 else im)[i] += int(18*a[i][v])*(1 if phase < 2 else -1)
        ports.append((k, re, im))
    cols = []
    for label, l, m, n, q in joint():
        e = max(ports[i][0] for i in q)
        check(all((e-ports[i][0]) % 2 == 0 for i in q), 'root parity')
        pair = [[sum(x*ports[i][u][k]*2**((e-ports[i][0])//2) for i, x in q.items())
                 for k in range(4)] for u in (1, 2)]
        check(not (any(pair[0]) and any(pair[1])), 'real or imaginary')
        if any(pair[0]+pair[1]):
            check(m == 0 and e % 2 == 0 and l % 2 == 0, 'stationary orders')
            cols.append([label, l, m, (18*2**(e//2))**2*n, *pair])
    return cols


def fixed_gram():
    from coordinates import B, coefficients, mm, transpose
    cols = projected_columns()
    count = [sum(l == k for _, l, *_ in cols) for k in range(5)]
    check(count == [14, 0, 12, 0, 1], 'fixed support')
    total = mm(coefficients(B), transpose(coefficients(B)))
    info, energies = {}, []
    for k in [0, 2, 4]:
        def gram(i, j):
            return sum(F(u[i]*u[j]+v[i]*v[j], norm)
                       for _, l, _, norm, u, v in cols if l == k)
        x, y, z = gram(0, 0), gram(0, 1), gram(3, 3)
        check(all(gram(i, j) == (z if i == j == 3 else 0 if 3 in (i, j) else
                                 x if i == j else y) for i, j in product(range(4), repeat=2)),
              'symmetric Gram form')
        d = [a/b for a, b in zip([x+2*y, x-y, z], [F(2, 3), F(4, 3), F(2, 3)])]
        energies.append(d)
        info[str(k)] = dict(gram=list(map(str, [x, y, z])), fractions=list(map(str, d)))
    check([sum(v) for v in zip(*energies)] == [1, 1, 1] and min(energies[0]) == F(1, 9)
          and total[0] == [F(10, 9), F(-2, 9), F(-2, 9), 0], 'average stability')
    return dict(coupled=count, degrees=info, columns=cols, amplification=3)


def active_data():
    rows = []
    for _, l, _, norm, re, im in projected_columns():
        scale, rem = divmod(13063680, norm)
        check(not rem, 'Gram clearing scale')
        v = re if any(re) else im
        rows.append('  ('+str(l)+', '+str(scale)+', '+str(v)+')')
    return '[\n'+',\n'.join(rows)+']'
