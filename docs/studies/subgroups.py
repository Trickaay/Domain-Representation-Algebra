"""Exact arithmetic on C1's first Jacobian form in the C9 marking."""
from itertools import combinations, product
from math import gcd, lcm
import random
import sympy as sp
from marking import G, M, N

S = sp.eye(4)
S[:, 3] = sp.Matrix([0, 0, sp.Rational(1, 2), sp.Rational(1, 2)])
G1 = S.T*G*S
assert G1 == sp.Matrix([[2, -6, 2, 1], [-6, 0, 0, 2], [2, 0, 2, 1], [1, 2, 1, 0]])


def subgroup(v):
    return tuple(sorted(tuple((k*x) % 6 for x in v) for k in range(6)))


def recover():
    """Generate every dual class in units of 1/36 by inverse Gram columns."""
    D = abs(int(G1.det()))
    assert D == 36
    A = G1.inv()*D
    assert all(t.is_integer for t in A)
    generators = [tuple(map(int, A[:, j])) for j in range(4)]
    stack = [(0, 0, 0, 0)]
    seen = set(stack)
    while stack:
        v = stack.pop()
        for g in generators:
            w = tuple((x+y) % D for x, y in zip(v, g))
            if w not in seen:
                seen.add(w)
                stack.append(w)
    assert len(seen) == D
    even = [v for v in sorted(seen) if
            int((sp.Matrix(v).T*G1*sp.Matrix(v))[0]) % (2*D*D) == 0]
    six = [tuple(6*x//D for x in v) for v in even
           if lcm(*(D//gcd(D, x) for x in v)) == 6]
    # Exhaust a second way directly in the denominator-six grid.
    g = [[int(t) for t in row] for row in G1.tolist()]
    def eligible(v):
        w = [sum(a*b for a, b in zip(v, row)) for row in g]
        return gcd(6, *v) == 1 and not any(i % 6 for i in w) and sum(
            a*b for a, b in zip(v, w)) % 72 == 0
    assert six == [v for v in product(range(6), repeat=4) if eligible(v)]
    groups = {subgroup(v) for v in six}
    assert groups == {subgroup((1, 0, -1, 0)), subgroup((2, 3, 4, 0))}
    return D, len(even), six


def select(samples, labels, primes):
    # Distinguish labels, allowing all representatives of each label.
    sensors = [(p, j) for p in primes for j in range(4)]
    for size in range(len(sensors)+1):
        for chosen in combinations(sensors, size):
            readings = [tuple(v[j] % p for p, j in chosen) for v in samples]
            if all(labels[i] == labels[j] or readings[i] != readings[j]
                   for i, j in combinations(range(len(samples)), 2)):
                return [[p, j+1] for p, j in chosen]
    return None


def frame(seed):
    # A acts on coordinates. The congruent form is A^(-T) G1 A^(-1).
    rng = random.Random(seed)
    A = sp.eye(4)
    for _ in range(12):
        i, j = rng.sample(range(4), 2)
        A[i, :] += rng.choice([-1, 1])*A[j, :]
    assert A.det() == 1
    return A


def run():
    order, even, samples = recover()
    groups = [subgroup(v) for v in samples]
    choices = []
    for seed in [0]+list(range(901, 925)):
        A = sp.eye(4) if seed == 0 else frame(seed)
        W = A.inv().T*G1*A.inv()
        states = [tuple(int(i) % 6 for i in A*sp.Matrix(v)) for v in samples]
        for v in states:
            y = sp.Matrix(v)
            assert all(t % 6 == 0 for t in W*y) and (y.T*W*y)[0] % 72 == 0
        use = {}
        for name, labels in [('group', groups), ('generator', samples)]:
            use[name] = [select(states, labels, primes) for primes in [(2,), (3,), (2, 3)]]
        fixed = len({v[0] % 2 for v in states}) == 2
        choices.append(dict(seed=seed, fixed=fixed, **use))
    assert all(len(c["group"][0]) == 1 and c["group"][1] is None and
               c["generator"][:2] == [None, None] and len(c["generator"][2]) == 2
               for c in choices)
    assert M.det() == (-M).det() and M.T*G*M == (-M).T*G*(-M)
    assert N[:, 0] != (-N)[:, 0]
    return dict(order=order, isotropic=even, generators=samples,
                fixed_passes=sum(r['fixed'] for r in choices[1:]), choices=choices)
