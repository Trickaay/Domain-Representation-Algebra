"""Replay a sparse lower bound without numerical optimization or third-party packages.

Start with an exact candidate T. For each of seven disjoint blocks of addresses
there is a positive mixture differing from T *only* on that block. This defeats
adaptive six-address projection tests on the common transcript T.
"""
from fractions import Fraction as F
from itertools import combinations, permutations, product
from collections import Counter
import json

from coordinates import HERE, WORDS, check, dot, pair_rows, word
from feasibility import shape
from seven import readout

SOURCE = HERE/'inputs/witnesses.json'


def atoms(raw, index):
    case = raw['cases'][index]
    def action(w, p, swap):
        name = ''.join(w[i] for i in p)
        return name.translate(str.maketrans('XY', 'YX')) if swap else name
    # Use exactly the combined axis exchanges and slot permutations preserving
    # the set of exceptional addresses. The last two cases require joint moves.
    group = [(p, axes) for p in permutations(range(4)) for axes in ((0, 1, 2), (1, 0, 2))
             if all(action(w, p, axes[0]) in case['differ'] for w in case['differ'])]
    check(len(group) == [48, 8, 8, 2][index], 'stabilizer')
    counts = Counter()
    for weight, letters in case['rows']:
        check(len(letters) == 4 and type(weight) is int and weight > 0, 'launch row')
        local = [raw['alphabet'][i] for i in letters]
        check(all(len(v) == 3 and all(type(k) is int for k in v) and dot(v, v) == 25
                  for v in local), 'impure atom')
        for (perm, axes), sign in product(group, product((-1, 1), repeat=3)):
            beam = tuple(tuple([5]+[s*local[i][k] for s, k in zip(sign, axes)]) for i in perm)
            counts[beam] += weight
    check(sum(counts.values()) == case['weight']*len(group)*8, 'mass')
    return counts


def table(counts):
    """Accumulate every entry including those that vanish by sign averaging."""
    total = sum(counts.values())*5**4
    result = [0]*256
    for lane, wt in counts.items():
        options = [[(i, t) for i, t in enumerate(u) if t] for u in lane]
        for (i, x), (j, y), (k, z), (l, a) in product(*options):
            result[64*i+16*j+4*k+l] += wt*x*y*z*a
    return [F(v, total) for v in result]


def lean_block(raw):
    """The proof source must use the very same rays, integer weights and order."""
    rows = ['-- Begin shared launch data']
    for i, case in enumerate(raw['cases']):
        rows.append('def case'+str(i)+' : List Shot := [')
        entries = []
        for w, letters in case['rows']:
            rays = ['⟨'+','.join(str(j) for j in raw['alphabet'][k])+'⟩' for k in letters]
            entries.append('  ⟨'+str(w)+','+','.join(rays)+'⟩')
        rows.append(',\n'.join(entries)+']')
    rows.append('-- End shared launch data')
    return '\n'.join(rows)


def audit():
    raw = json.loads(SOURCE.read_bytes())
    check(lean_block(raw) in (HERE/'proofs/Seven.lean').read_text('utf8'), 'shared certificate')
    s = F(raw['moment'])
    check(s*F(raw['scale'])**2 == 1 and s == F(121, 361) and 3*s > 1, 'chosen scale')
    basis = pair_rows(shape(s, 0, s), 1)
    t = [sum(row)/F(3) for row in zip(*basis[:3])]
    value = dot(readout(), t)
    check(value == (1+s)*(1-3*s) < 0, 'target value')
    cases, groups = [], set()
    for index, c in enumerate(raw['cases']):
        source = atoms(raw, index)
        data = table(source)
        diff = {word(w): str(y-x) for w, x, y in zip(WORDS, t, data) if x != y}
        check(set(diff) == set(c['differ']) and data[0] == 1, 'collision')
        test = dot(readout(), data)
        check(test >= 0, 'positive mixture failed witness')
        for p in permutations(range(4)):
            def move(w):
                return WORDS.index(tuple(w[i] for i in p))
            check(all(t[move(w)] == u for w, u in zip(WORDS, t)), 'candidate symmetry')
            groups.add(tuple(word(w) for w, x in zip(WORDS, t) if data[move(w)] != x))
        cases.append(dict(templates=len(c['rows']), distinct_shots=len(source), error=diff,
                          statistic=str(test)))
    vertices = sorted(set().union(*groups))
    check(len(groups) == 37 and len(vertices) == 13 and all('Z' in n for n in vertices),
          'one singleton and the 36 two-word supports')
    # Infer all inclusion-minimal menus by intersecting the differences with
    # candidate schedules. No list of good schedules is supplied to this search.
    minimal = []
    for k in range(len(vertices)+1):
        for schedule in combinations(vertices, k):
            if any(set(a).issubset(schedule) for a in minimal):
                continue
            if all(set(schedule).intersection(g) for g in groups):
                minimal.append(schedule)
    predicted = [tuple(sorted(word(w) for w, v in zip(WORDS, readout(i)) if 3 in w and v))
                 for i in (1, 2)]
    check(sorted(minimal) == sorted(predicted), 'transversals and certificates')
    check(all(len(u) == 7 for u in minimal), 'sharp count')
    return dict(scale=raw['scale'], value=str(value), exact_cases=cases,
                blocks=sorted(groups), minimal=minimal, subsets=1 << len(vertices),
                forced=7, power_words=81, table_size=len(t))
