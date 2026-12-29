"""A test that needs no guessed matching of the 256 coordinates.

Compare characteristic multiplicities. At the nine stations reduce exponents
modulo nine. At a certified nontrivial prefix powers through 64 are distinct.
"""
from collections import Counter
from functools import lru_cache
from itertools import product
from coordinates import check
from paths import phase_steps, visits, P


@lru_cache(None)
def profile(absolute_sorted):
    current = Counter({0: 1})
    for m in absolute_sorted:
        next_counts = Counter()
        for j, n in current.items():
            next_counts[j] += 2*n
            next_counts[j+m] += n
            next_counts[j-m] += n
        current = next_counts
    clock = Counter()
    for j, n in current.items():
        clock[j % 9] += n
    check(sum(current.values()) == 256 and
          sum(j*j*n for j, n in current.items()) == 128*sum(k*k for k in absolute_sorted),
          'spectral moment')
    return tuple(sorted(clock.items())), tuple(sorted(current.items()))


def spectrum(orders):
    return profile(tuple(sorted(map(abs, orders))))


def overlap(left, right):
    d = dict(left)
    return sum(min(n, d.get(k, 0)) for k, n in right)


def survey():
    base, goal = spectrum((1, 1, 1, 1))
    matches, solved = [], []
    clock_classes, path_classes = Counter(), Counter()
    for v in product(range(-8, 9), repeat=4):
        c, g = spectrum(v)
        clock_classes[c] += 1
        path_classes[g] += 1
        if c == base:
            matches.append(v)
        if g == goal:
            solved.append(v)
    check(matches == list(product((-8, -1, 1, 8), repeat=4)), 'clock alias family')
    check(solved == list(product((-1, 1), repeat=4)), 'orientation rivals')
    check(len(clock_classes) == 70 and len(path_classes) == 495, 'distinct spectra')
    check(all([clock_classes[c], path_classes[h]] == [256, 16]
              for m in range(1, 9) for c, h in [spectrum((m,)*4)]), 'all nonzero targets')
    examples = {}
    for v in [(1, 1, 1, 8), (8, 8, 8, 8), (1, 1, 1, 0), (1, 2, 3, 4)]:
        a, b = spectrum(v)
        examples[''.join(map(str, v))] = [overlap(base, a), overlap(goal, b)]
    check(examples['1118'] == [256, 128] and examples['8888'] == [256, 70],
          'maximal ranks of alias controls')
    # Stop at the first distinguishing prefix. Confirm using only the second walk.
    selected = {}
    for name, rev, k, j, z, r in phase_steps(visits()):
        if name in selected or rev:
            continue
        if all(pow(r, t, P) != 1 for t in range(1, 65)):
            selected[name] = [k, j, r]
    check(len(selected) == 2, 'incomplete path controls')
    return dict(tuples=sum(clock_classes.values()), reference=[1]*4,
                clock_matches=len(matches), lifted_matches=len(solved),
                spectrum_counts=[len(clock_classes), len(path_classes)],
                maximum_ranks=examples, first_separators=selected)
