"""Closure discovery. Python 3.10+, standard library only."""
from fractions import Fraction as F
from itertools import combinations, combinations_with_replacement, product
from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parent


def relations(rows, binary=False):
    """Right nullspace of a feature table, over Q or GF(2). No target labels."""
    table = [list(map(int if binary else F, row)) for row in rows]
    width = len(table[0])
    pivots = []
    for j in range(width):
        i = len(pivots)
        k = next((k for k in range(i, len(table)) if table[k][j]), None)
        if k is None:
            continue
        table[i], table[k] = table[k], table[i]
        if not binary:
            table[i] = [x / table[i][j] for x in table[i]]
        for k, row in enumerate(table):
            if k != i and row[j]:
                if binary:
                    table[k] = [x ^ y for x, y in zip(row, table[i])]
                else:
                    table[k] = [x - row[j]*y for x, y in zip(row, table[i])]
        pivots.append(j)
    basis = []
    for j in range(width):
        if j not in pivots:
            v = [0]*width
            v[j] = 1
            for i, p in enumerate(pivots):
                v[p] = table[i][j] if binary else -table[i][j]
            basis.append(v)
    return basis


def dot(a, b):
    return sum(x*y for x, y in zip(a, b, strict=True))


def fit_signs(rows):
    return relations([(1, *row) for row in rows], binary=True)


def detects(rules, row):
    return any(dot(v, (1, *row)) % 2 for v in rules)


def flip(row, indices):
    return tuple(x ^ int(i in indices) for i, x in enumerate(row))


def routes(n):
    # The simulator knows the graph. The learner receives only bit rows.
    edges = list(combinations(range(n), 2))
    width = len(edges)
    edges = [edges[(3*i+1) % width] for i in range(width)] if n == 5 else edges[::-1]
    offsets = tuple(int(i in (1, 3, 8)) for i in range(width))

    def read(hidden):
        return tuple(hidden[a] ^ hidden[b] ^ t for (a, b), t in zip(edges, offsets))

    hidden = list(product((0, 1), repeat=n))
    # Leave route zero fixed. For three routes, training on every single
    # reversal would already exhaust the observable records.
    training = [read(h) for h in hidden if sum(h) <= 1 and h[0] == 0]
    biased = fit_signs(training[:2])
    rules = fit_signs(training)
    truth = {read(h) for h in hidden}
    # Several hidden assignments yield the same readings. Hold out distinct rows.
    unseen = truth.difference(training)
    accepted = {r for r in product((0, 1), repeat=width) if not detects(rules, r)}
    assert truth == accepted and unseen
    count = {}
    for weight in range(1, width+1):
        interventions = list(combinations(range(width), weight))
        caught = sum(detects(rules, flip(r, ix)) for r in truth for ix in interventions)
        count[str(weight)] = [caught, len(truth)*len(interventions)]
    restored = 0
    for r in truth:
        for j in range(width):
            guesses = [b for b in (0, 1) if not detects(rules, r[:j]+(b,)+r[j+1:])]
            restored += guesses == [r[j]]
    cut = [i for i, edge in enumerate(edges) if 0 in edge]
    assert all(not detects(rules, flip(r, cut)) for r in truth)
    stream = [read(h) for h in hidden]
    alerts = [i for i, r in enumerate(stream)
              if detects(rules, flip(r, [0]) if i >= len(stream)//2 else r)]
    assert alerts == list(range(len(stream)//2, len(stream)))
    return dict(fitted=len(rules), basis_constant_first=rules, biased=len(biased),
                biased_false_alarms=sum(detects(biased, r) for r in unseen),
                distinct_train=len(set(training)), held_out=len(unseen),
                accepted=len(accepted), possible=2**width, errors_detected_total=count,
                one_erasure_restored=restored, invisible_cut=cut,
                first_alert_zero_based=alerts[0], stream_size=len(stream))


def manufactured():
    # Canonical polarity. A computed third channel can hide an upstream error.
    true = [(x, y, x ^ y) for x, y in product((0, 1), repeat=2)]
    fit = fit_signs(true[:3])
    return dict(independent=sum(detects(fit, (1-x, y, z)) for x, y, z in true),
                derived=sum(detects(fit, (1-x, y, (1-x) ^ y)) for x, y, z in true),
                total=len(true))


PAIRS = list(combinations_with_replacement(range(4), 2))


def features(row):
    return [1, *row, *(row[i]*row[j] for i, j in PAIRS)]


def readable(rule, names):
    terms = ['1', *names, *(names[i]+'*'+names[j] for i, j in PAIRS)]
    return {key: str(val) for key, val in zip(terms, rule) if val}


def compose(word):
    a, b, c, d = 1, 0, 0, 1
    for e, f, g, h in word:
        a, b, c, d = e*a+f*c, e*b+f*d, g*a+h*c, g*b+h*d
    return a, b, c, d


def matrices(data):
    rows = [tuple(m[0]+m[1]) for _, m in data['loops']]
    train = rows[:6]
    bank, sizes = [], []
    for k in (1, 2, 3):
        bank.extend(features(compose(w)) for w in product(train, repeat=k))
        rules = relations(bank)
        sizes.append(len(rules))

    def ok(m):
        return all(dot(rule, features(m)) == 0 for rule in rules)

    test = [compose(w) for w in product(rows[6:], repeat=4)]
    novel = set(test).difference(tuple(f[1:5]) for f in bank)
    assert novel and all(map(ok, test+rows[6:]))
    # Each intervention is specified independently of the inferred coefficients.
    shifted = [(a+1, b, c, d) for a, b, c, d in rows]
    sheared = [(a+c, b+d, c, d) for a, b, c, d in rows]
    identity = (1, 0, 0, 1)
    assert compose(rows) == identity
    swaps = []
    for i in range(len(rows)-1):
        altered = rows[:]
        altered[i], altered[i+1] = altered[i+1], altered[i]
        if compose(altered) != identity:
            swaps.append(i)
    sign_counts = {}
    for k in (1, 2):
        results = []
        for indices in combinations(range(len(rows)), k):
            altered = [tuple(-v for v in m) if i in indices else m for i, m in enumerate(rows)]
            assert all(map(ok, altered))
            results.append(compose(altered) != identity)
        sign_counts[str(k)] = [sum(results), len(results)]
    return dict(nullities=sizes, inferred=[readable(v, 'abcd') for v in rules],
                lengths=[1, 2, 3], words=len(bank), held_out_words=len(test),
                held_out_distinct=len(set(test)), unseen_matrices=len(novel),
                held_out_generators=len(rows[6:]), novel_generators=len(set(rows[6:])-set(train)),
                trace_two_failures=sum(a+d != 2 for a,b,c,d in test),
                shift_detected=sum(not ok(r) for r in shifted),
                shear_detected=sum(not ok(r) for r in sheared),
                swap_detected_indices=swaps, sign_detected_total=sign_counts)


# Exact rational interval endpoints, outward by inclusion. No float in decisions.
def bounds(s):
    mid, radius = map(F, s.strip('[]').split('+/-'))
    assert radius >= 0
    return mid-radius, mid+radius


def plus(x, y):
    return x[0]+y[0], x[1]+y[1]


def times(x, y):
    p = [a*b for a in x for b in y]
    return min(p), max(p)


def mul(z, w):
    a, b = z
    c, d = w
    return plus(times(a, c), times(b, (-d[1], -d[0]))), plus(times(a, d), times(b, c))


def interval_residual(rule, z):
    one = ((1, 1), (0, 0))
    table = [one, *z, *(mul(z[i], z[j]) for i, j in PAIRS)]
    return [tuple(sum(col) for col in zip(*(times(pair[part], (v, v))
            for v, pair in zip(rule, table) if v))) for part in (0, 1)]


def contains_zero(box):
    return all(a <= 0 <= b for a, b in box)


def search(z, limit):
    """Enumerate bounded quadratics by joining halves on real interval overlap."""
    from bisect import bisect_left, bisect_right
    from math import gcd, lcm
    terms = [mul(z[i], z[j]) for i, j in PAIRS]
    scale = lcm(*(v.denominator for t in terms for pair in t for v in pair))
    scaled = [tuple(int(v*scale) for pair in t for v in pair) for t in terms]

    def halves(group):
        for coeff in product(range(-limit, limit+1), repeat=len(group)):
            lo = hi = il = ih = 0
            for c, (a, b, p, q) in zip(coeff, group):
                if c < 0:
                    a, b, p, q = b, a, q, p
                lo, hi, il, ih = lo+c*a, hi+c*b, il+c*p, ih+c*q
            yield lo, hi, il, ih, coeff

    right = sorted(halves(scaled[5:]))
    starts = [r[0] for r in right]
    max_width = max(b-a for a,b,*_ in right)
    hits = []
    for lo, hi, il, ih, x in halves(scaled[:5]):
        start = bisect_left(starts, -hi-max_width)
        stop = bisect_right(starts, -lo)
        for a, b, p, q, y in right[start:stop]:
            v = x+y
            if b+hi >= 0 and il+p <= 0 <= ih+q and next((c for c in v if c), 0) > 0:
                assert contains_zero(interval_residual([0]*5+list(v), z))
                hits.append(v)
    return dict(up_to_sign=((2*limit+1)**10-1)//2, hits=len(hits),
                primitive=[readable([0]*5+list(v), ['u0','u1','u2','u3'])
                           for v in hits if gcd(*v) == 1])


def periods(data):
    z = [tuple(map(bounds, pair)) for pair in data['split_U_period_vector']]
    # Distinct synthetic family. This preparation explicitly encodes a split form.
    training = [(t, -t*u*v, t*u, t*v) for t, u, v in product((-2, -1, 1, 2), repeat=3)]
    rules = relations(map(features, training))
    assert len(rules) == 1
    rule = rules[0]
    baseline = interval_residual(rule, z)
    shift = F(1, 10**30)
    changed = [(plus(z[0][0], (shift, shift)), z[0][1]), *z[1:]]
    reversed_z = [[(-hi, -lo) for lo, hi in pair] for pair in z]
    damaged = interval_residual(rule, changed)
    assert contains_zero(baseline) and not contains_zero(damaged)
    assert interval_residual(rule, reversed_z) == baseline
    # A unimodular change of coordinates. Repeating the experiment with a
    # wider coefficient bound tests the representational cost of the same law.
    y = [tuple(plus(a, times(b, (2, 2))) for a, b in zip(z[0], z[2])), *z[1:]]
    scans = {name: search(row, n) for name, row in (('original', z), ('shear', y))
             for n, name in [(1, name+'_1'), (2, name+'_2')]}
    def fmt(box):
        return [[f'{float(v):.6e}' for v in part] for part in box]
    return dict(synthetic_train=len(training), learned=readable(rule, ['u0','u1','u2','u3']),
                baseline_display=fmt(baseline), displaced_display=fmt(damaged),
                global_negation_invisible=True, searches=scans)


def calibration(data):
    # Deliberately fit only the constant and linear terms to measured outputs.
    readings = list(map(tuple, data['differences']))
    train = [readings[i] for i in (0, 1, 3)]
    rules = relations([(1, *r) for r in train])
    assert len(rules) == 1
    def ok(r):
        return dot(rules[0], (1, *r)) == 0
    accepted = {r for r in product(range(-2, 3), repeat=3) if ok(r)}
    assert accepted == set(readings)
    mapped = [tuple((x > 0)-(x < 0) for x in r) for r in readings]
    return dict(rule_constant_first=list(map(str, rules[0])), examples=list(map(list, train)),
                distinct_held_out=len(accepted.difference(train)), grid_accepted=len(accepted),
                faults_caught=sum(not ok((*r[:2], r[2]+1)) for r in readings),
                sign_projection_rejected=sum(not ok(r) for r in mapped))


def run():
    data = json.loads((ROOT/'inputs.json').read_text('utf8'))
    return dict(cyclic=calibration(data), three=routes(3), five=routes(5), manufactured=manufactured(),
                transport=matrices(data), split=periods(data))


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run without -O so that assertions are enabled.')
    record = run()
    target = ROOT/'results.json'
    if '--write' in sys.argv:
        target.write_text(json.dumps(record, indent=2)+'\n', encoding='utf8', newline='\n')
    else:
        assert record == json.loads(target.read_text('utf8')), 'Results differ'
    print('Closure checks passed. See results.json for counts and controls.')
