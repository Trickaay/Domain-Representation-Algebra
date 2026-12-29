"""Three typed geometry labels, the angular test and its independent controls.

The search uses a known order and the real part of the returned phase.
The chart sign, orientation, common phase and harmonic index are distinct.
Enclosure endpoints are integers. The continuum argument is in the paper.
"""
import json
from math import isfinite
from fractions import Fraction as F
from itertools import combinations, product

from coordinates import HERE, check
from overlay import SHAPES, ONE, UNIT, bar, enclosure, mul, rep

FIELD = json.loads((HERE/'inputs/geometry-labels.json').read_bytes())
TAGS = {int(k): v['code'] for k, v in FIELD['meaning'].items()}
check(FIELD['field_id'] == 'dra.wave.chart' and FIELD['mapping_version'] == '1.0'
      and TAGS == {-1:'−9', 0:'9', 1:'+9'} and FIELD['outside_carrier']['withheld'] is None,
      'geometry field identity')

SCALE = 2*UNIT
BANDS = {-1: (-1000, -856), 0: (1000, 1000), 1: (33, 34)}


def decode(x, error, amplitude):
    """Only for the calibrated order-7 test. No true label is passed in."""
    if any(a is None or not isfinite(a) for a in (x,error,amplitude)) or amplitude <= 0 or error < 0:
        return None
    viable = [k for k, (a, b) in BANDS.items()
              if a-1000*error <= 1000*x <= b+1000*error]
    return TAGS[viable[0]] if len(viable) == 1 else None


def tagged_addresses():
    words = set()
    for j, d, k, g in product(range(9), (-1, 1), range(4), TAGS):
        u = (4*j+9*d*k) % 36
        a, b = u % 2, (u//2) % 2
        check((7*u % 9, a+2*b) == (j, d*k % 4), 'decode clock')
        words.add((TAGS[g], u))
    # Ordinary integers erase the explicit plus. Modulo nine loses all three.
    integers = {int(label.replace('−', '-')) for label, _ in words}
    check(len(words) == 108 and len(integers) == 2 and
          {n % 9 for n in integers} == {0}, 'typed marker')
    return dict(field_id=FIELD['field_id'], mapping_version=FIELD['mapping_version'],
                tags=TAGS, names={int(k):v['name'] for k,v in FIELD['meaning'].items()}, stations=9, phases=36, station_labels=27,
                tagged_phases=len(words), numeric_labels=len(integers), residues=1)


def projection(steps, m, sign, den):
    """Enclose X=Re((p/conj p)^m). The distance squared is 2-2X."""
    if not m or not sign:
        return [SCALE, SCALE]
    q = ONE
    for gap in steps:
        factor = [den]+[0]*8
        factor[gap] = 81*sign
        q = mul(q, factor)
    value = ONE
    for _ in range(m):
        value = mul(value, q)
    if den == 400:
        check(value == rep(steps, sign, m), 'same edge algebra')
    lo, hi = enclosure(value)
    check(enclosure(bar(value)) == (lo, hi), 'walk reversal')
    return [SCALE-hi, SCALE-lo]


def distance(x, y):
    lo, hi = x[0]-y[1], x[1]-y[0]
    return [max(0, lo, -hi), max(abs(lo), abs(hi))]


def trial(t, m):
    flat = [SCALE]*2
    s = projection(t, m, 1, 400)
    h = projection(t, m, -1, 400)
    b = projection(t, m, -1, 319)
    gaps = [distance(s, flat), distance(h, flat), distance(s, h),
            distance(b, flat), distance(s, b)]
    return dict(steps=list(t), vertices=[0, t[0], t[0]+t[1], 0], order=m,
                sphere=s, hyp=h, matched=b,
                equal=[min(d[i] for d in gaps[:3]) for i in (0, 1)],
                endpoints=[min(d[i] for d in gaps) for i in (0, 1)])


def mesh_bound():
    """Additional rational check on H over the interval, independent of monotonicity.

    |dX/du| <= 42/(1-u) < 57 for u in [81/400,81/319].
    Midpoints have u=81/d only when the denominator d is rational.
    We clear both denominators before invoking the same root enclosure.
    """
    n = 2048
    start, end = F(81, 400), F(81, 319)
    step = (end-start)/n
    top = -SCALE
    for i in range(n):
        u = start+(2*i+1)*step/2
        v = ONE
        for j in (1, 2, 6):
            factor = [u.denominator]+[0]*8
            factor[j] = -u.numerator
            v = mul(v, factor)
        w = ONE
        for _ in range(7):
            w = mul(w, v)
        left, _ = enclosure(w)
        top = max(top, SCALE-left)
    margin = F(top, SCALE)+57*step/2
    check(start < end and F(42)/(1-end) < 57 and margin < F(-856, 1000),
          'continuous H enclosure')
    return dict(parts=n, derivative_bound=57, largest_midpoint_upper=top,
                full_upper=str(margin))


def budgets(rows):
    # Eligibility concerns isolated-coefficient reconstruction first.
    # An arbitrary joint estimator of raw paired samples is a different task.
    plans = []
    for sites, target, bound, competitor in ((5,5,544,463),(6,6,749,545),
                                               (7,7,890,750),(8,7,890,750)):
        eligible = [row for row in rows if max(row['order'], 9-row['order']) <= sites]
        ranked = sorted(eligible, key=lambda row: -row['endpoints'][1])
        win, rival = ranked[:2]
        check(win['steps'] == [1,2,6] and win['order'] == target, 'budget optimum')
        check(win['endpoints'][0]*1000 > SCALE*bound and
              rival['endpoints'][1]*1000 < SCALE*competitor, 'endpoint bounds')
        check(win['sphere'][0] > 0 and win['hyp'][1] < 0 and win['matched'][1] < 0,
              'one positive and two negative endpoints')
        plans.append(dict(budget=sites, eligible=len(eligible), order=target,
                          vertices=win['vertices'], gap=win['endpoints'],
                          next_upper=rival['endpoints'][1]))
    return plans


def costs():
    result = []
    for m in range(1,9):
        d = m-1
        b = max(m,9-m)
        # On the b extra roots of minus one, only exponent d is
        # congruent to d inside the range 0,...,7.
        check([r for r in range(8) if (r-d) % b == 0] == [d], 'isolated coefficient')
        check(all(9*(2*j+1) % (2*b) != 0 for j in range(b)), 'off base grid')
        for t in range(b):
            # If t <= d, z^(d-t)Q has leading term z^d.
            # Otherwise z^d Q has nonzero coefficient at d.
            check((t <= d and d <= 7) or (d+t <= 7), 'indistinguishable alternative')
        result.append(b)
    check(result == [8,7,6,5,5,6,7,8], 'costs')
    return result


def selection():
    rows = [trial(t, m) for t in SHAPES for m in range(1, 9)]
    check(len(rows) == 56, 'orders and shapes')
    chosen = max(rows, key=lambda r: r['endpoints'][0])
    rivals = [r for r in rows if r != chosen]
    runner = max(rivals, key=lambda r: r['endpoints'][1])
    check((chosen['steps'], chosen['order']) == ([1, 2, 6], 7), 'selected probe')
    check(1000*chosen['endpoints'][0] > 890*SCALE and
          1000*runner['endpoints'][1] < 750*SCALE, 'single best by shape and order')
    check(33*SCALE < 1000*chosen['sphere'][0] and
          1000*chosen['sphere'][1] < 34*SCALE, 'S interval')
    check(1000*max(chosen[k][1] for k in ('hyp', 'matched')) < -856*SCALE, 'H endpoints')
    # At steps 3,3,3 the two opposite geometries have conjugate returns
    # when the hyperbolic denominator is 319. The real parts coincide.
    regular = next(r for r in rows if r['steps'] == [3, 3, 3] and r['order'] == 1)
    check(regular['endpoints'][0] == 0 and regular['endpoints'][1] <= 2, 'regular alias')
    check(2*400-81 == 2*319+81, 'conjugate factors')
    check(all(r['equal'][1] < regular['equal'][0] for r in rows
              if r['order'] == 1 and r != regular), 'order-one optimum at equal radius')
    return dict(scale=SCALE, winner=chosen, competitor=runner, rows=rows,
                unit_regular=regular, budgets=budgets(rows), grid=mesh_bound(), bands_per_thousand=BANDS)


def angular():
    orders = range(-8, 9)
    groups = [[m for m in orders if m % 9 == r] for r in range(9)]
    check(groups[7] == [-2, 7], 'collision at seven')
    check(len({m % 18 for m in orders}) == 17 and 9 not in {m % 18 for m in orders},
          'one missing frequency at eighteen')
    # Omit any two odd vertices of the interlaced grid. A vector supported
    # by +1 and -1 at those two indices has no bin 9 and nonzero bin 7.
    rivals = []
    for a, b in combinations(range(1, 18, 2), 2):
        check(9*(a-b) % 18 == 0 and 7*(a-b) % 18 != 0, 'two unseen odd sites')
        rivals.append([a, b])
    return dict(extra_by_order=costs(), bins=groups, full_band=17, additional=8, pairs=rivals,
                spare_bin=9, half_relative=-1, quarter_relative='-i')


def audit():
    for key,(a,b) in BANDS.items():
        for x,noise in product((a,b), (-440, 440)):
            check(decode(F(x+noise,1000), F(44,100), 1) == TAGS[key], 'guard bands')
    check(decode(1, 0, 0) is None and decode(None, 0, 1) is None and
          decode(1, 0, None) is None and decode(1,0,float("nan")) is None and
          decode(F(-411,1000), F(45,100), 1) is None and decode(0, 0, 1) is None,
          'abstain on missing, overlap or out of model')
    return dict(clock=tagged_addresses(), probe=selection(), sampling=angular())
