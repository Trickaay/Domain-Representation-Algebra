"""A source-only observer selecting pure product probes from a reproducible menu.

An accepted pivot modulo a prime proves a nonzero minor over the Gaussian
rationals. A rejection is a scheduling decision only. No target is consulted.
"""
from math import prod, sqrt, log
from random import Random
from coordinates import WORDS, check

MOD = 1009
UNIT = 469  # a square root of -1 mod 1009
WEIGHTS = [sum((0, 1, -1, 0)[x] for x in w) for w in WORDS]
BLOCKS = [[i for i, k in enumerate(WEIGHTS) if k == j] for j in range(-4, 5)]
MENU = 856


def launches(seed, count):
    """Each lane is Re F, Im F, Re R, Im R. Normalize by the square root of N."""
    rng = Random(seed)
    for _ in range(count):
        shot = []
        while len(shot) < 4:
            lane = [rng.randint(-8, 8) for _ in range(4)]
            if any(lane):
                shot.append(lane)
        yield shot


def proposals(seed=MENU):
    yield [[1, 0, 0, 0]]*4
    yield [[1, 0, 0, 0]]*4  # duplicate to exercise rejection
    yield from launches(seed, 200)


def row(lane):
    a, b, c, d = lane
    f, r = a*a+b*b, c*c+d*d
    x, y = 2*(a*c+b*d), 2*(a*d-b*c)
    check(0 < f+r < MOD and (f+r)**2 == x*x+y*y+(f-r)**2, 'pure local state')
    return [f+r, x+UNIT*y, x-UNIT*y, f-r]


def extend(rows, v):
    for j, r in rows.items():
        if v[j]:
            v = [(x-v[j]*y) % MOD for x, y in zip(v, r, strict=True)]
    j = next((i for i, x in enumerate(v) if x), None)
    if j is None:
        return {}
    u = pow(v[j], -1, MOD)
    return {j: [(x*u) % MOD for x in v]}


def rank_menu(shots):
    """Greedy pivoted orthogonalization, scored before a target can respond.

    One weight from each conjugate pair suffices for residual updates. Include
    both in the score. Rounding the log score makes ties deterministic. This
    is a conditioning heuristic. The modular elimination below is the proof.
    """
    def physical(lane):
        a, b, c, d = lane
        f, r = a*a+b*b, c*c+d*d
        w = sqrt(2)*complex(a, -b)*complex(c, d)/(f+r)
        return [1, w, w.conjugate(), (f-r)/(f+r)]

    work = []
    for probe in shots:
        lanes = list(map(physical, probe))
        work.append([[prod(a[x] for a, x in zip(lanes, WORDS[i])) for i in block]
                     for block in BLOCKS[4:]])

    def norm_sq(v):
        return sum(z.real*z.real+z.imag*z.imag for z in v)

    remain = list(range(len(work)))
    order = []
    for n in range(max(map(len, BLOCKS))):
        def score(idx):
            sums = [max(norm_sq(v), 1e-100) for v in work[idx] if len(v) > n]
            return round(2*sum(map(log, sums))-log(sums[0]), 8)
        j = max(remain, key=score)
        remain.remove(j)
        order.append(j)
        for q, v in enumerate(work[j]):
            if len(v) <= n:
                continue
            scale = norm_sq(v)
            check(scale > 1e-16, 'deficient trial block')
            for i in remain:
                w = work[i][q]
                b = sum(x.conjugate()*y for x, y in zip(v, w))/scale
                work[i][q] = [y-b*x for x, y in zip(v, w)]
    return order + remain


def select(seed=MENU, greedy=True):
    check(all(MOD % q for q in range(2, 32)) and UNIT**2 % MOD == MOD-1, 'specialization')
    pivots = [{} for _ in BLOCKS]
    accepted, rejected, history = [], [], []
    menu = list(proposals(seed))
    for j in rank_menu(menu) if greedy else range(len(menu)):
        shot = menu[j]
        factors = list(map(row, shot))
        v = [prod(r[x] for r, x in zip(factors, w)) % MOD for w in WORDS]
        update = [extend(p, [v[i] for i in block]) if len(p) < len(block) else {}
                  for p, block in zip(pivots, BLOCKS)]
        if not all(u or len(p) == len(block) for u, p, block in zip(update, pivots, BLOCKS)):
            rejected.append(j)
            continue
        for p, u in zip(pivots, update):
            p.update(u)
        accepted.append(j)
        history.append(sum(map(len, pivots)))
        if history[-1] == len(WORDS):
            break
    ranks = list(map(len, pivots))
    check(ranks == list(map(len, BLOCKS)), 'finite menu exhausted')
    check(len(accepted) == 70 and history[-2:] == [255, 256], 'minimal calibration count')
    return dict(menu=seed, candidates=len(menu), greedy=greedy, chosen=accepted,
                skipped=rejected, ranks=ranks, orbit_span=history)


def materialize(plan):
    menu = list(proposals(plan['menu']))
    return [menu[j] for j in plan['chosen']]


def exact_family():
    """An analytic, poorly conditioned second construction for the upper bound.

    For integer t from 0 to 69 use F=1, R=alpha^t in each lane. In local
    coordinates |F|^2, conj(F)R, F conj(R), |R|^2 the nodes are as below.
    Do not confuse this proof design with the 202-candidate numerical trial.
    """
    axes = [(2, 1), (3, 2), (4, 1), (5, 2)]
    nodes = []
    for w in WORDS:
        a, b = 1, 0
        for j, (c, d) in zip(w, axes):
            e, f = [(1, 0), (c, d), (c, -d), (c*c+d*d, 0)][j]
            a, b = a*e-b*f, a*f+b*e
        nodes.append((a, b))
    check(len(set(nodes)) == 256, 'Gaussian nodes collide')
    check(all(len({nodes[i] for i in block}) == len(block) for block in BLOCKS), 'sector')
    return dict(bases=axes, distinct=len(set(nodes)), maximum=max(map(len, BLOCKS)))
