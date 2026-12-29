"""Exact checks for the two fans. Keep chart labels apart from faces."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import combinations, permutations, product
from coordinates import check
from paths import P, ROOT9, visits

A = F(9, 20)
ORIENTED = [(0, i, j, 0) for i, j in permutations(range(1, 9), 2)]
REF = (0, 3, 6, 0)


def faces():
    return [(4, i, (i+1) % 4) for i in range(4)]+[(5, (i+1) % 4, i) for i in range(4)]


def topology():
    cover = faces()
    edges = Counter((u, v) for f in cover for u, v in zip(f, f[1:]+f[:1]))
    check(len(edges) == 24 and all(n == edges[v, u] == 1 for (u, v), n in edges.items()),
          'internal edge cancellation')
    # Gray labels for the equatorial cycle. The extra bit specifies the cap.
    tags = [(j//4, (j % 4)//2, int(j % 4 in (1, 2))) for j in range(8)]
    for i, j in combinations(range(8), 2):
        check((len(set(cover[i]) & set(cover[j])) == 2) ==
              (sum(a != b for a, b in zip(tags[i], tags[j])) == 1), 'dual cube')
    check(6-12+8 == 2 and set(Counter(i for f in cover for i in f).values()) == {4},
          'vertex links')
    return dict(V=6, E=12, F=8, oriented=[list(v) for v in cover], dual=[''.join(map(str, x)) for x in tags])


def pack(L):
    # Global view in the square plane. The bottom face chart is mirrored
    # so that m is local on the oriented cap. Do not sum repeated slots.
    nodes, shadow = defaultdict(list), set()
    for side, face, l in product([1, -1], range(4), range(L+1)):
        for m in range(-l, l+1):
            x, y = side*m, l
            for _ in range(face):
                x, y = y, -x
            shadow.add((x, y))
            nodes[x, y, side*(L-l)].append((side, face, l, m))
    counts = Counter(map(len, nodes.values()))
    check(len(shadow) == (2*L+1)**2 and len(nodes) == 8*L**2+2
          and sum(map(len, nodes.values())) == 8*(L+1)**2
          and counts[4] == 6 and counts[2] == 16*L-12, 'square fan')
    # The independent depth is piecewise linear. It labels the gluing,
    # without assigning the metric along an edge.
    return dict(visits=8*(L+1)**2, shadow=len(shadow), sewn=len(nodes),
                multiplicities={str(k): counts[k] for k in (1, 2, 4)})


def increments(path):
    return [(j-i+4) % 9-4 for i, j in zip(path, path[1:])]


def winding(path):
    d = sum(increments(path))
    check(d % 9 == 0 and path[0] == path[-1], 'closed path')
    return d//9


def image(k, path):
    out = 1
    for d in increments(path):
        u = 400+k*81*pow(ROOT9, d, P)
        v = 400+k*81*pow(ROOT9, -d, P)
        check(u % P and v % P, 'unit')
        out = (out*u*pow(v, -1, P)) % P
    return out


def audit():
    disc, by_layer = [], {}
    for k in [1, -1]:
        w = k*A*A
        lam = (1+w)/(2*A)
        # Gauss-Bonnet terms in turns. The boundary metrics agree.
        K, B = 2*w/(1+w), (1-w)/(1+w)
        check(K+B == 1 and 2*lam*A/(1+w) == 1, 'boundary length')
        disc.append(dict(layer=k, scale=str(lam), curvature=str(k/lam**2),
                         bulk=str(K), boundary=str(B)))
        ref = image(k, REF)
        same = []
        for path in ORIENTED:
            if image(k, path) == pow(ref, winding(path), P):
                same.append(path)
        check(same == [REF, REF[::-1]], 'constant tip predictions')
        check(all(image(k, q) != pow(ref, winding(q), P) for q in visits().values()),
              'each archived walk fails the single tip prediction')
        by_layer[str(k)] = dict(reference=ref, agree=[list(p) for p in same],
                                triangle_tests=56, long_disagreements=2)
    return dict(topology=topology(), layouts={str(l): pack(l) for l in [1, 4, 7, 8]},
                metric=disc, fitted=by_layer,
                proof_modulus=P, seam_turns=str(sum(F(q['boundary']) for q in disc)))
