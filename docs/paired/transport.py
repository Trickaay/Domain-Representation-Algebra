"""Independent paired-probe observers on two exact synthetic families. Python 3.10+."""
import json
import sys
from fractions import Fraction as Q
from itertools import combinations_with_replacement, permutations, product
from math import gcd, lcm
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def vec(m, x):
    return tuple(sum(a*b for a, b in zip(row, x, strict=True)) for row in m)


def trans(m):
    return tuple(zip(*m, strict=True))


def times(a, b):
    return trans([vec(a, column) for column in trans(b)])


def eye(n):
    return tuple(tuple(int(i == j) for j in range(n)) for i in range(n))


def rref(rows, width):
    table = [list(map(Q, row)) for row in rows]
    pivots = []
    for j in range(width):
        i = len(pivots)
        k = next((k for k in range(i, len(table)) if table[k][j]), None)
        if k is None:
            continue
        table[i], table[k] = table[k], table[i]
        row = table[i] = [x/table[i][j] for x in table[i]]
        for k, old in enumerate(table):
            if k != i and old[j]:
                table[k] = [x-old[j]*y for x, y in zip(old, row)]
        pivots.append(j)
    return table, pivots


def fit(pairs):
    """Only paired readings enter the learner. Never complete deficient data."""
    size = len(pairs[0][0])
    tab, piv = rref([(*a, *b) for a, b in pairs], size)
    if len(piv) < size or any(any(row[size:]) for row in tab[size:]):
        return None
    return trans([row[size:] for row in tab[:size]])


def inverse(m):
    result = fit(list(zip(trans(m), eye(len(m)))))
    assert result is not None and times(m, result) == eye(len(m))
    return result


def independent(catalogue):
    """Request another return only when it can add a new input direction."""
    selected = []
    width = len(catalogue[0])
    for i, row in enumerate(catalogue):
        trial = [catalogue[j] for j in selected]+[row]
        if len(rref(trial, width)[1]) > len(selected):
            selected.append(i)
        if len(selected) == width:
            break
    return selected


def learn(local, request):
    ids = independent(local)
    if len(ids) < len(local[0]):
        return None, ids
    return fit([(local[i], request(i)) for i in ids]), ids


def text_matrix(m):
    return [[str(x) for x in row] for row in m]


def rotate(rows, n):
    n %= len(rows)
    return rows[n:]+rows[:n]


def relabel(n, k):
    p = list(permutations(range(n)))[k % (24 if n == 4 else 6)]
    return tuple(eye(n)[j] for j in p)


def shear(n, i, j, size):
    m = list(eye(n))
    m[i] = tuple(int(i == k)+size*int(j == k) for k in range(n))
    return tuple(m)


# A. The third cyclic difference is redundant. It is checked before compression.
D = ((0, 1, -1), (-1, 0, 1), (1, -1, 0))
GRID = list(product((-1, 0, 1), repeat=3))
TEST = [x for x in product(range(-2, 3), repeat=3) if max(map(abs, x)) == 2]


def difference(x):
    d = vec(D, x)
    assert sum(d) == 0
    return d[:2]


def diagnose(local, request, monitors):
    """Probe a collision before deciding whether another sensor is needed."""
    pairs = [(i, j) for i, a in enumerate(local) for j in range(i) if a == local[j]]
    if not pairs:
        return 'unresolved', None, None
    i, j = pairs[0]
    a, b = request(i), request(j)
    if a == b:
        return 'retain', None, [i, j]
    for k, values in enumerate(monitors):
        if values[i] != values[j]:
            return 'expand', k, [i, j]
    return 'refuse', None, [i, j]


def instrument(k, limited=False):
    # Repeated measurements of contrasts are deliberately cheap decoys.
    sensors = [(1, -1, 0), (0, 1, -1), (1, 1, -2)]
    if not limited:
        sensors += [eye(3)[k % 3], (1, 1, 1)]
    return rotate(sensors, k)


def prepare(k, channel, limited=False):
    states = rotate(GRID, 7*k)
    ports = instrument(k, limited)
    readings = [difference(x) for x in states]
    bank = [[vec([p], x)[0] for x in states] for p in ports]
    status, chosen, twin = diagnose(
        readings, lambda i: difference(vec(channel, states[i])), bank)
    matrix = D[:2] if chosen is None else (*D[:2], ports[chosen])
    return dict(status=status, frame=matrix, states=states, twin=twin, chosen=chosen)


def signs(k, preserve):
    # Hidden interaction in the two apparatus frames. No simulator matrix is
    # passed to diagnose(), learn(), fit() or independent().
    if preserve:
        fwd = tuple(tuple((1 if k < 6 else -1)*v for v in row) for row in relabel(3, k))
    else:
        size = (-2, -1, 1, 2)[k//6]
        fwd = times(relabel(3, k), shear(3, 0, 1, size))
    rev = inverse(fwd)
    assert all(x.denominator == 1 for row in rev for x in row)
    channels = [fwd, tuple(tuple(map(int, row)) for row in rev)]
    observers = [prepare(2*k+i, m) for i, m in enumerate(channels)]
    fitted, results = [], []
    for i, channel in enumerate(channels):
        side, partner = observers[i], observers[1-i]
        frame, other = side['frame'], partner['frame']
        states = side['states']
        local = [vec(frame, x) for x in states]

        def reply(x):
            return vec(other, vec(channel, x))

        learned, ids = learn(local, lambda j: reply(states[j]))
        assert learned is not None
        fitted.append(learned)
        # Score after freezing the fit, with independent apparatus coordinates.
        correct = times(learned, frame) == times(other, channel)
        failures = sum(vec(learned, vec(frame, x)) != reply(x) for x in TEST)
        blind = prepare(2*k+i, channel, limited=True)
        assert correct and failures == 0
        assert side['status'] == ('retain' if preserve else 'expand')
        assert blind['status'] == ('retain' if preserve else 'refuse')
        a, b = (states[j] for j in side['twin'])
        extra = [vec(frame, x)[-1] for x in (a, b)] if not preserve else []
        results.append(dict(decision=side['status'], port=side['chosen'], extra=extra,
                            contrasts=difference(a), replies=[difference(vec(channel, x)) for x in (a,b)],
                            no_new_channel=blind['status'], paired_requests=2+len(ids),
                            dimension=len(frame), learned=text_matrix(learned),
                            unseen_errors=failures, matches_readout=correct))
    assert times(*fitted) == times(*reversed(fitted)) == eye(len(fitted[0]))
    return dict(case=k, directions=results)


# B. All rational homogeneous quadratic relations in four observed coordinates.
PAIRS = list(combinations_with_replacement(range(4), 2))


def terms(x):
    return tuple(x[i]*x[j] for i, j in PAIRS)


def primitive(rows):
    reduced, piv = rref([terms(x) for x in rows], len(PAIRS))
    if len(piv) != 9:
        return None
    j, = set(range(10))-set(piv)
    v = [Q(0)]*10
    v[j] = Q(1)
    for i, p in enumerate(piv):
        v[p] = -reduced[i][j]
    scale = lcm(*(x.denominator for x in v))
    v = [int(x*scale) for x in v]
    divisor = gcd(*v)*(1 if next(x for x in v if x) > 0 else -1)
    return tuple(x//divisor for x in v)


def value(rule, x):
    return vec([rule], terms(x))[0]


def pullback(rule, m):
    # Evaluate at basis vectors and their pairwise sums to recover coefficients.
    cols = trans(m)
    diag = [value(rule, x) for x in cols]
    out = []
    for i, j in PAIRS:
        if i == j:
            out.append(diag[i])
        else:
            x = tuple(a+b for a,b in zip(cols[i], cols[j]))
            out.append(value(rule, x)-diag[i]-diag[j])
    return tuple(out)


def split(u, v, t=1):
    return (t, -t*u*v, t*u, t*v)


PREP = [split(u, v) for u,v in product(range(-2, 3), repeat=2)]
UNSEEN = [split(u, v, t) for u,v,t in product((-4, 3), (-3, 4), (-2, 2))]
VIOLATIONS = [(x[0], x[1]+1, *x[2:]) for x in UNSEEN]


def signed_chart(k):
    m = relabel(4, k)
    return tuple(tuple((-1 if (k >> i) & 1 else 1)*v for v in row) for i,row in enumerate(m))


def choose_sign(m, probe, witness):
    """A binary comparator only, restricted to an already established pair ±M."""
    prediction = vec(m, probe)
    j = next((j for j, x in enumerate(prediction) if x), None)
    if j is None:
        return None
    bit = witness(j)
    if bit not in (-1, 1):
        return None
    return 1 if (prediction[j] > 0) == (bit > 0) else -1


def discover(k, direction, source, target):
    # Local calibration records are unpaired until the observer asks.
    latent = rotate(PREP, k+11*direction)
    own = [vec(source, x) for x in latent]
    remote = [vec(target, x) for x in latent]
    rule = primitive(own)
    assert rule is not None
    budget_failure = max(map(abs, rule)) > 1
    learned, chosen = learn(own, remote.__getitem__)
    assert learned is not None
    # Pick a fifth row before choosing a fault. It must be able to replace
    # any of the four calibration rows while retaining full rank.
    hold = next(i for i in range(len(own)) if i not in chosen and
                all(len(rref([own[j] for j in chosen if j != omit]+[own[i]], 4)[1]) == 4
                    for omit in chosen))
    caught = 0
    for bad in chosen:
        damaged = remote.copy()
        r = damaged[bad]
        damaged[bad] = (r[0]+1, *r[1:])
        wrong, _ = learn(own, damaged.__getitem__)
        assert all(vec(wrong, own[j]) == damaged[j] for j in chosen)
        caught += vec(wrong, own[hold]) != remote[hold]
    assert caught == 4
    # A second fit with consistent inversion of every paired return.
    reversed_map, _ = learn(own, lambda i: tuple(-x for x in remote[i]))
    assert vec(reversed_map, own[hold]) != remote[hold]
    assert vec(learned, own[hold]) == remote[hold]
    # Restricted preparation. Vary t and u only, with v held fixed.
    flat = [vec(source, split(u, 1, t)) for u,t in product(range(4), (1, 2))]
    under, ids = learn(flat, lambda i: vec(target, split(i//2, 1, 1+i%2)))
    assert under is None and len(ids) == 2
    # Follow-up on a distinct preparation. The comparator is independent by design.
    probe, actual = vec(source, split(7, -5)), vec(target, split(7, -5))
    def clean(j):
        return (actual[j] > 0)-(actual[j] < 0)
    assert choose_sign(learned, probe, clean) == 1
    assert choose_sign(reversed_map, probe, clean) == -1
    assert choose_sign(reversed_map, probe, lambda j: -clean(j)) == 1
    assert choose_sign(learned, probe, lambda j: None) is None
    assert choose_sign(learned, (0,0,0,0), clean) is None
    assert tuple(map(abs, vec(reversed_map, probe))) == tuple(map(abs, actual))
    # Inspect truth and otherwise unseen examples only after freezing the learner.
    assert learned == times(target, inverse(source))
    for x in UNSEEN + VIOLATIONS:
        assert vec(learned, vec(source, x)) == vec(target, x)
    assert all(value(rule, vec(source, x)) == 0 for x in UNSEEN)
    assert all(value(rule, vec(source, x)) != 0 for x in VIOLATIONS)
    return learned, reversed_map, rule, dict(
        ternary_inadequate=budget_failure, primitive=rule, local_rank=4,
        training_ids=chosen, extra_check_id=hold, deficient_rank=len(ids),
        matrix=text_matrix(learned), single_reply_faults_detected=caught, true_map_matched=True,
        clean_signed_probe_rejects_twin=True, independent_bit_separates=True,
        shared_sign_error_misleads=True)


def chart_game(k):
    # The first world is the direct shear. The others hide coordinate labels.
    base = signed_chart(k)
    other = times(signed_chart(5*k), shear(4, 0, 2, 2 if k%4 < 2 else -2))
    if k%2:
        base, other = other, base
    f, rf, q, a = discover(k, 0, base, other)
    g, rg, p, b = discover(k, 1, other, base)
    assert a['ternary_inadequate'] != b['ternary_inadequate']
    for left, right in [(f,g), (rf,rg)]:
        assert times(left,right) == times(right,left) == eye(4)
        assert pullback(p,left) in (q, tuple(-v for v in q))
        assert pullback(q,right) in (p, tuple(-v for v in p))
    return dict(case=k, directions=[a,b], reciprocal=True, reversed_pair_also_passes=True)


def run():
    lost = [signs(k, False) for k in range(24)]
    retained = [signs(k, True) for k in range(12)]
    charts = [chart_game(k) for k in range(24)]
    return dict(changed=lost, controls=retained, quadrics=charts,
                test_per_direction=len(TEST), positive=len(UNSEEN), negative=len(VIOLATIONS))


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    record = json.dumps(run(), indent=1)+'\n'
    path = ROOT/'results.json'
    if '--write' in sys.argv:
        path.write_text(record, encoding='utf8', newline='\n')
    else:
        assert json.loads(record) == json.loads(path.read_text('utf8'))
    print('PASS | 36 difference interactions, 24 split-chart pairs, two independent directions each')
