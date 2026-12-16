"""An estimator with no simulator dependency. Each record is (tick, four-vector)."""
from collections import defaultdict
from functools import lru_cache
from itertools import combinations
from math import gcd, sqrt
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"paired"))
from transport import fit, vec, independent  # exact elimination used in the paired study
sys.path.pop(0)


def det4(rows):
    a, b, c, d = rows
    def two(x, y, i, j):
        return x[i]*y[j]-y[i]*x[j]
    return sum(sign*two(a,b,i,j)*two(c,d,k,l) for sign,i,j,k,l in
               [(1,0,1,2,3),(-1,0,2,1,3),(1,0,3,1,2),
                (1,1,2,0,3),(-1,1,3,0,2),(1,2,3,0,1)])


def patterns(log):
    """A common change of basis multiplies all five signed minors by det(T)."""
    @lru_cache(None)
    def minor(ids):
        return det4([log[i][1] for i in ids])
    table = defaultdict(list)
    for i in range(len(log)):
        for rest in combinations(range(i+1, min(i+8, len(log))), 4):
            ids = (i,)+rest
            w = tuple((-1)**j*minor(ids[:j]+ids[j+1:]) for j in range(5))
            if 0 in w:
                continue
            g = gcd(*w)*(1 if w[0] > 0 else -1)
            table[tuple(x//g for x in w)].append(ids)
    return table


def maps(a, b):
    p, q = patterns(a), patterns(b)
    seen, tried = set(), set()
    for key in sorted(p.keys() & q.keys()):
        for ia in p[key]:
            for ib in q[key]:
                pairs = tuple(zip(ia, ib))
                if pairs[:4] in tried:
                    continue
                tried.add(pairs[:4])
                t = fit([(a[i][1], b[j][1]) for i,j in pairs[:4]])
                if t is not None and t not in seen and vec(t, a[ia[4]][1]) == b[ib[4]][1]:
                    seen.add(t)
                    yield t


def solve_time(points, degree):
    """Small least-squares problem with time measured in hundreds of ticks."""
    n = degree+1
    rows = [[1., x/100., (x/100.)**2][:n] for x,y in points]
    table = [[sum(r[i]*r[j] for r in rows) for j in range(n)] +
             [sum(r[i]*p[1] for r,p in zip(rows, points))] for i in range(n)]
    for j in range(n):
        k = max(range(j,n), key=lambda i: abs(table[i][j]))
        table[j], table[k] = table[k], table[j]
        if abs(table[j][j]) < 1e-11:
            return None
        table[j] = [v/table[j][j] for v in table[j]]
        for i in range(n):
            if i != j:
                table[i] = [v-table[i][j]*w for v,w in zip(table[i],table[j])]
    return (table[0][-1], table[1][-1]/100, table[2][-1]/10000 if degree == 2 else 0.)


def slope(params, x):
    return params[1]+2*params[2]*x


def predict(clock, x):
    reverse, (a,b,c) = clock
    if not reverse:
        return a+x*(b+c*x) if slope(clock[1],x) > 0 else None
    if c == 0:
        return (x-a)/b
    discriminant = b*b+4*c*(x-a)
    if discriminant <= 0:
        return None
    root = sqrt(discriminant)
    return 2*(x-a)/(b+root) if b >= 0 else (-b+root)/(2*c)


def residual(clock, x, y):
    reverse, p = clock
    if reverse:
        x, y = y, x
    rate = slope(p,x)
    if rate <= 0:
        return float('inf')
    return abs(p[0]+x*(p[1]+p[2]*x)-y)/sqrt(1+rate*rate)


def unique(edges):
    """Reject contested endpoints. No tie is resolved by record order."""
    left, right = defaultdict(int), defaultdict(int)
    for i,j in edges:
        left[i] += 1
        right[j] += 1
    return tuple((i,j) for i,j in edges if left[i] == right[j] == 1)


def candidates(a, b, transform):
    projected = [vec(transform, x) for _,x in a] if transform is not None else None
    return [(i,j) for i in range(len(a)) for j in range(len(b))
            if projected is None or projected[i] == b[j][1]]


def match(a, b, transform, clock, gate=.35):
    edges = candidates(a,b,transform)
    if clock is not None:
        edges = [(i,j) for i,j in edges if residual(clock,a[i][0],b[j][0]) <= gate]
    return unique(edges)


def hypotheses(a, b, edges):
    times = {(i,j):(a[i][0], b[j][0]) for i,j in edges}
    seen = set()
    for degree in (1, 2):
        for reverse in (False, True):
            xy = {ij:(v[::-1] if reverse else v) for ij,v in times.items()}
            lo, hi = min(x for x,y in xy.values()), max(x for x,y in xy.values())
            for sample in combinations(edges, degree+1):
                if len(unique(sample)) != len(sample):
                    continue
                p = solve_time([xy[k] for k in sample], degree)
                if not p or min(slope(p,lo), slope(p,hi)) <= 0:
                    continue
                clock = reverse, p
                support = unique([k for k in edges if residual(clock,*times[k]) <= .12])
                key = degree, reverse, support
                if len(support) < 9 or key in seen:
                    continue
                seen.add(key)
                p = solve_time([xy[k] for k in support], degree)
                if not p or min(slope(p,lo),slope(p,hi)) <= 0:
                    continue
                clock = reverse, p
                aligned = unique([k for k in edges if residual(clock,*times[k]) <= .12])
                if len(aligned) < 9:
                    continue
                err = sum(residual(clock,*times[k])**2 for k in aligned)
                yield aligned, clock, (degree, err)


def estimate(a, b):
    """Return row positions in local chronological order, never simulator IDs."""
    if min(len(a), len(b)) < 9:
        return {'decision':'insufficient records'}
    a, b = sorted(a), sorted(b)
    if min(len(independent([x for t,x in log])) for log in (a,b)) < 4:
        return {'decision':'insufficient rank'}
    best = {}
    for t in maps(a,b):
        edges = candidates(a,b,t)
        if len(edges) < 9:
            continue
        for aligned, clock, score in hypotheses(a,b,edges):
            key = t, aligned
            if key not in best or score < best[key][0]:
                best[key] = score, clock
    if not best:
        return {'decision':'unsupported'}
    count = max(len(rows) for t,rows in best)
    leaders = [key for key in best if len(key[1]) == count]
    if len(leaders) != 1:
        return {'decision':'ambiguous', 'leaders':len(leaders), 'support':count}
    key = leaders[0]
    t, aligned = key
    if len(independent([a[i][1] for i,j in aligned])) < 4:
        return {'decision':'insufficient matched rank'}
    score, clock = best[key]
    return dict(decision='fit', transform=t, clock=clock, degree=score[0], pairs=aligned)
