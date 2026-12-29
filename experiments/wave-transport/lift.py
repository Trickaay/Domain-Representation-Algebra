"""The fibre, the recoverable time jet, and normalized four-probe design.

All quantities in this file are exact. The NumPy experiment independently
propagates spinors, recovers their jets and evaluates the actual clock probes.
"""
from fractions import Fraction as F
from itertools import product
from math import comb
from coordinates import check, eye
from axes import pivot, vector

LO, HI = F(-5, 13), F(3, 5)
MID, HALF = (HI+LO)/2, (HI-LO)/2


def at_cosine(c):
    return (-1-4*c)/(9+4*c)


def optimal():
    # The unit contrast proportional to (-MID, 0, 0, 1) bounds the
    # minimum even if the four latitudes and directions are correlated.
    lam = HALF**2/(1+MID**2)
    mean = MID*(1-lam)
    weight = (HI-mean)/(HI-LO)
    second = weight*LO**2+(1-weight)*HI**2
    transverse = (1-second)/2
    check(at_cosine(F(1)) == LO and at_cosine(F(-1)) == HI and 0 < weight < 1,
          'coherent endpoints')
    check(0 < lam < min(transverse, 1+second-lam)
          and second-mean*MID == lam and mean-MID == -MID*lam
          and weight == F(2249, 4274) and lam == F(512, 2137), 'E-optimal information')
    return dict(lower=str(LO), upper=str(HI), midpoint=str(MID),
                lower_weight=str(weight), one_min=str(lam), fourth_min=str(lam**4),
                spectrum=list(map(str, (lam, transverse, transverse, 1+second-lam))))


def plane(z):
    # A non-polar latitude spans this plane as soon as three distinct
    # azimuths are available. Third roots of unity implement 0,3,6.
    return [eye(4)[1], eye(4)[2], [z.denominator, 0, 0, z.numerator]]


def coverage():
    zs = [at_cosine(F(k, 2)) for k in [2, -2, 0, -1, 1]]
    pivots, ranks = {}, []
    for count, z in enumerate(zs, 1):
        for rows in product(plane(z), repeat=4):
            pivot(pivots, vector(rows))
        ranks.append(len(pivots))
        envelope = sum(comb(4, j)*2**(4-j)*min(count, j+1) for j in range(5))
        check(len(pivots) == envelope, 'joint ring rank')
    pivots, steps, slices = {}, [], []
    for signs in product([0, 1], repeat=4):
        for rows in product(*[plane(zs[i]) for i in signs]):
            v = vector(rows)
            if pivot(pivots, v):
                steps.append(''.join(map(str, signs)))
        slices.append(len(pivots))
    # The sixteen N,Z words project each setting into one dimension.
    check(ranks[-1] == 189 and len(set(steps)) == 16 and slices[-1] == 256, 'two timing levels')
    return dict(common=ranks, independent=slices, stations=[0, 3, 6],
                times=['cos=+1', 'cos=-1'], products=6**4, measured_target_pairs=0)


def pair():
    # At one event on the ell=0 ring, c=0, s=-1. Vary only the radial
    # phase of the initial data. The free equation sets the new time jet.
    rho, jr, jt, scalar = F(9, 4), 2, 1, F(-1, 4)
    check(rho**2 == jr**2+jt**2+scalar**2, 'pure point')
    rows = []
    for k in (F(-1, 3), F(1, 3)):
        stress = F(1, 2)+k*jr
        energy = F(3, 4)+k*jr
        flow = k*rho
        check(energy > 0 and flow*k > 0 and stress*k > 0, 'signed stress pair')
        rows.append([str(v) for v in [k, stress, energy, flow, -2*k*scalar, 2*k*jt]])
    check(rows[0][1] == '-1/6' and rows[1][1] == '7/6', 'Cauchy control')
    return dict(b=['8/9', '4/9', '-1/9'], columns=['k', 'P', 'energy', 'flux', 'djt', 'dS'],
                examples=rows)


def ambiguity():
    # A finite allowed frequency menu, k = 2*pi*l. One complex radial
    # link measured in turns. Normalized endpoints on the strip have
    # identical real ray. A phase reference is required.
    menu = list(range(-8, 9))
    den = [2, 3, 4, 5, 6, 7, 8, 9]
    hits = []
    for i in den:
        for j in den:
            if i < j:
                values = {(F(k, i) % 1, F(k, j) % 1) for k in menu}
                if len(values) == len(menu):
                    hits.append((i, j))
    check(not any(len({k % i for k in menu}) == 17 for i in den), 'no single phase link')
    # Maximize separation in the wrapped sup metric over two pickups.
    def score(ij):
        return min(max(F(min(a % d, (-a) % d), d) for d in ij) for a in range(1, 17))

    best = max(map(score, hits))
    winners = [list(v) for v in hits if score(v) == best]
    check(score((3, 6)) == 0 and best > 0, 'phase alias')
    # Search all 17-grid choices up to reversal and exchange of links.
    def free(ij):
        return min(max(min(k*a % 17, (-k*a) % 17) for a in ij) for k in range(1, 17))

    pairs = [(i, j) for i in range(1, 9) for j in range(i+1, 9)]
    target = max(map(free, pairs))
    found = [list(v) for v in pairs if free(v) == target]
    check(winners == [[4, 5]] and target == 4 and [1, 4] in found, 'phase distance')
    # Independently enumerate the distance of all 136 pairs of hypotheses.
    distances = [max(min((k-l)*a % 17, (l-k)*a % 17) for a in found[0])
                 for k in menu for l in menu if k < l]
    check(len(distances) == 136 and min(distances) == 4, 'phase menu')
    return dict(candidates=menu, separations=['1/'+str(d) for d in den],
                admissible=len(hits), denominators=winners, separation=str(best),
                exclusive_per_link_error=str(best/2), grid17=found,
                optimal='4/17', optimal_exclusive_error='2/17')


def audit():
    return dict(timing=coverage(), design=optimal(), patch=pair(), links=ambiguity(),
                visibility=contrast_series())


def contrast(v):
    # Visibility v in (0,1]. At v=0 only one latitude remains.
    a, b = at_cosine(v), at_cosine(-v)
    m, d = (a+b)/2, (b-a)/2
    x = v*v
    h = 256*x*x-1440*x+3321
    lam = d*d/(1+m*m)
    w = (b-m*(1-lam))/(b-a)
    bar = w*a+(1-w)*b
    s = w*a*a+(1-w)*b*b
    p = 8*(w*(1+2*v)**2/(9+4*v)**2+(1-w)*(1-2*v)**2/(9-4*v)**2)
    check(0 < w < 1 and lam == 512*x/h and s-bar*m == lam and bar-m == -m*lam,
          'weighted latitude block')
    check(p > lam and p-lam == 8*(3321-4284*x+4352*x*x-1024*x**3)/((81-16*x)*h)
          and 1+s-lam > lam, 'transverse strength')
    return w, lam


def contrast_series():
    vs = [F(i, 64) for i in range(1, 65)]
    rows = [contrast(v) for v in vs]
    check(all(x[1] < y[1] for x, y in zip(rows, rows[1:])), 'visibility order')
    return {str(v): [str(w), str(l), str(l**4)]
            for v, (w, l) in zip(vs, rows) if v.denominator in (1, 2, 4, 8)}
