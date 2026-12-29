"""Replay two recorded walks, the simultaneous depth test and the three frames."""
from collections import Counter
from fractions import Fraction as F
from itertools import product
from math import isqrt, tau
import cmath
import csv
from coordinates import HERE, check, eye, eliminate

# Offsets from the common interval origin. The two instruments have different origins.
MOTIFS = {
    'tri': [(0, 0), (0, 2), (2, 2), (2, 4), (4, 4), (4, 6)],
    'kag': [(0, -1), (-1, 0), (-1, 1), (0, 1), (1, 1), (1, 2),
            (1, 3), (2, 3), (3, 3), (3, 4), (3, 5), (4, 5)],
}
KAPPA = (1, 0, -1)
P, ROOT9 = 4339, 1863


def visits():
    """Check every lift, address and clock mark against the repeated motifs."""
    data = {k: [] for k in MOTIFS}
    with (HERE/'inputs/routes.csv').open(encoding='ascii', newline='') as src:
        for row in csv.DictReader(src):
            k = row['route']
            i = len(data[k])
            lap, j = divmod(i, len(MOTIFS[k])-1)
            dx, dy = MOTIFS[k][j]
            x, y = dx+4*lap, dy+6*lap
            a, u = divmod(x//2+4, 9)
            b, v = divmod(y//2+4, 9)
            m = u-v
            s = (m-int(k == 'kag')) % 9
            state = ['residual', 'spherical', 'hyperbolic', 'flat'][2*(x % 2)+y % 2]
            values = [k, i, x, y, state, f'{u//3}{u%3}{v//3}{v%3}', u, v, a, b, s, m]
            check(list(row.values()) == list(map(str, values)), ('walk', k, i))
            data[k].append(s)
    check([len(data[k]) for k in MOTIFS] == [46, 100], 'walk lengths')
    check(data['tri'][::5] == data['kag'][::11] == [(-j) % 9 for j in range(10)],
          'common clock')
    return data


def concurrent():
    """Subtract each origin and sample the transverse signal at shared times."""
    def height(motif, t):
        x0, y0 = motif[0]
        z = t*(len(motif)-1)
        j = min(int(z), len(motif)-2)
        point = [(j+1-z)*u+(z-j)*v for u, v in zip(motif[j], motif[j+1])]
        return 4*(point[1]-y0)-6*(point[0]-x0)

    front, back = [], []
    for j in range(56):
        t = F(j, 55)
        c = 4*6*t-6*4*t
        tr, kg = (height(motif, t) for motif in MOTIFS.values())
        a, b = j+7, 3-2*j
        shift = [x+a+i*b for i, x in enumerate([c, tr, kg])]
        front.append(c-2*tr+kg)
        back.append(shift[0]-2*shift[1]+shift[2])
        check(shift[2]+4-2*(shift[1]+1)+shift[0] == front[-1]+2,
              'quadratic drift must survive')
    check(front == back and any(front), 'depth contrast')
    return dict(shared_marks=10, wraps=[2, 3], subintervals=55,
                max_abs_contrast=str(max(map(abs, front))), quadratic_bias='2')


def phase_steps(data):
    # g = (1 + kappa*r^2*zeta^d)/(1 + kappa*r^2*zeta^(-d)).
    # The residue is a certificate of inequality only, never a phase estimate.
    for name, stations in data.items():
        for reverse in (False, True):
            order = stations[::-1] if reverse else stations
            for k in KAPPA:
                z = 1+0j
                residue = 1
                for step, s in enumerate(order):
                    prev = order[step-1] if step else s
                    a = 1 + k*(9/20)**2*cmath.exp(1j*tau*(s-prev)/9)
                    z *= a/a.conjugate()
                    num = 400+k*81*pow(ROOT9, s-prev, P)
                    den = 400+k*81*pow(ROOT9, prev-s, P)
                    check(num % P and den % P, 'specialization of unit')
                    residue = residue*num*pow(den, -1, P) % P
                    yield name, reverse, k, step, z, residue


def wave(c, s):
    return [[1, 0, 0, 0], [0, c, -s, 0], [0, s, c, 0], [0, 0, 0, 1]]


def target(c, s):
    """Matrix of M -> R M R^t, where R rotates by half the angle."""
    return [[x/2 for x in row] for row in [
        [1+c, -s, -s, 1-c], [s, 1+c, c-1, -s],
        [s, c-1, 1+c, -s], [1-c, s, s, 1+c]]]


def equations(w, h):
    return [[(h[i][u] if j == v else 0) - (w[v][j] if i == u else 0)
             for u, v in product(range(4), repeat=2)]
            for i, j in product(range(4), repeat=2)]


def paired_rows(anchors):
    return [[x[j] if i == k else 0 for i, j in product(range(4), repeat=2)]
            for x in anchors for k in range(4)]


def null_basis(rows):
    reduced, cuts = eliminate(rows, 16)
    vectors = []
    for j in range(16):
        if j not in cuts:
            v = [int(j == k) for k in range(16)]
            for i, k in enumerate(cuts):
                v[k] = -reduced[i][j]
            vectors.append([v[l:l+4] for l in range(0, 16, 4)])
    return vectors


def transport():
    data = visits()
    check(all(P % q for q in range(2, isqrt(P)+1)), 'residue characteristic')
    check((ROOT9**6 + ROOT9**3 + 1) % P == 0 and pow(ROOT9, 3, P) != 1,
          'primitive ninth root')
    # One nonreal phase generates the same real linear equations as any other.
    c, s = F(3, 5), F(4, 5)
    eq = equations(wave(c, s), target(c, s))
    basis = null_basis(eq)
    check(len(basis) == 6, 'unexpected intertwiner dimension')
    check(len(null_basis(equations(eye(4), eye(4)))) == 16, 'flat')
    check(len(null_basis(equations(wave(F(-1), 0), target(F(-1), 0)))) == 8,
          'half rotation in the overlap plane')
    # A polar and an equatorial launch. These are hypothetical paired vector responses.
    anchors = [[1, 0, 0, 1], [1, 1, 0, 0]]
    free = [len(null_basis(eq+paired_rows(anchors[:j]))) for j in range(3)]
    check(free == [6, 4, 0] and len(null_basis(eq+paired_rows(anchors[1:]))) == 2,
          'local ambiguity')
    rows, ends = Counter(), {}
    distinct = set()
    for name, rev, k, i, z, residue in phase_steps(data):
        check(abs(abs(z)-1) < 2e-13, 'unit phase')
        # If a modular image is 1 we still need an *independent* proof of equality.
        # Cancel opposite steps in the abelian group of phases.
        walk = data[name][::-1] if rev else data[name]
        steps = Counter((t-u+4) % 9-4 for u, t in zip(walk[:i], walk[1:i+1]))
        trivial = k == 0 or all(steps[d] == steps[-d] for d in range(1, 5))
        if trivial:
            check(residue == 1 and abs(z-1) < 2e-13, 'cancelled walk')
        else:
            check(all(pow(residue, j, P) != 1 for j in range(1, 65)),
                  'undecided specialization')
            distinct.add(residue)
        for m in range(-8, 9):
            g = z**m
            flat = trivial or m == 0
            rows[k, 'identity' if flat else 'separating'] += 1
            check(abs(g-1) < 1e-10 if flat else min(abs(g**j-1) for j in range(1, 9)) > 1e-9,
                  'numeric resonance diagnostic')
        if i+1 == len(data[name]):
            ends[name, rev, k] = z
    for name in data:
        for k in KAPPA:
            check(abs(ends[name, True, k]*ends[name, False, k]-1) < 2e-13, 'reverse')
    check(sum(rows.values()) == 14892, 'path coverage')
    return dict(concurrent=concurrent(), total=sum(rows.values()),
                curves={str(k): {tag: rows[k, tag] for tag in ['identity', 'separating']}
                        for k in KAPPA},
                specials=sorted(distinct), local_nullity={'unit': 16, 'minus_unit': 8,
                'nonreal': len(basis)}, paired_nullity=free, equatorial_only=2,
                empirical_pairs=0, recovered_empirical_map=None)


def serial():
    """An extra model, superposing no amplitudes. Pass through all three charts.

    Compare all six orders of the same three rotations on each common prefix
    and angular order. This asks whether the order of the chart labels survives.
    """
    from collections import defaultdict
    from itertools import permutations
    from math import prod
    groups = defaultdict(dict)
    visits0 = visits()
    for name, rev, k, step, z, residue in phase_steps(visits0):
        groups[name, rev, step][k] = z, residue
    free = separating = compared = 0
    for (name, rev, step), layers in groups.items():
        path = visits0[name][::-1] if rev else visits0[name]
        dt = Counter((b-a+4) % 9-4 for a, b in zip(path[:step], path[1:step+1]))
        cancels = all(dt[j] == dt[-j] for j in range(1, 5))
        check(set(layers) == set(KAPPA), 'unaligned chart')
        carrier = prod(v[0] for v in layers.values())
        r = prod(v[1] for v in layers.values()) % P
        if cancels:
            check(r == 1 and abs(carrier-1) < 2e-13, 'unwound path')
        else:
            check(all(pow(r, j, P) != 1 for j in range(1, 65)), 'serial resonance')
        for m in range(-8, 9):
            for order in permutations(KAPPA):
                check(abs(prod(layers[k][0]**m for k in order)-carrier**m) < 2e-12,
                      'chart sequence')
                compared += 1
            if cancels or m == 0:
                free += 1
            else:
                separating += 1
    check(separating == 4480 and free == 484 and compared == 29784, 'serial coverage')
    return dict(prefixes=len(groups), orders_tested=compared, identity=free,
                separating=separating, distinct_permutations_by_action=1)
