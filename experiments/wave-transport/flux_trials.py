"""Coherent two-mode measurements of a real planar signed flux.

Light uses fixed laboratory x and y axes. Sound uses two independent
matched acoustic ports with the same real impedance. The example uses
peak phasors and reports twice the impedance times the active flux.
"""
from math import sqrt, pi, sin
import cmath
from itertools import product
import planar
from coordinates import check

AXES = ((1., 0.), (0., 1.), (1/sqrt(2), 1/sqrt(2)))
GAPS = (0., 2/11, 4/11, .1, .875)


def rays(d):
    # Unweighted real rays. Summing outer products realizes the matrix.
    a, b, c = map(float, d)
    if a == 0:
        return [(0., sqrt(c)), (0., 0.)]
    return [(sqrt(a), b/sqrt(a)), (0., sqrt(max(0., c-b*b/a)))]


def shoot(c, d):
    first, second = map(rays, planar.beams(c, d))
    return [(f, tuple(w*complex(.6, .8) for w in r)) for f, r in zip(first, second)]


def turns(probes, mode):
    def move(f, r):
        if mode == 'reverse':
            return [complex(x).conjugate() for x in r], [complex(x).conjugate() for x in f]
        if mode == 'half':
            return [-x for x in f], [-x for x in r]
        return f, r
    return [move(f, r) for f, r in probes]


def collect(probes, axis, phase):
    # Three independent formulas: separated beams, correlated pickups
    # and the complex pressure/velocity or electric/magnetic product.
    a = cmath.exp(1j*phase)
    values = [0., 0., 0., 0., 0.]
    for f, r in probes:
        u, v = [sum(x*y for x, y in zip(lane, axis)) for lane in (f, r)]
        o, wave = u+v, a*u+a.conjugate()*v
        partner = a*u-a.conjugate()*v
        data = [abs(u)**2-abs(v)**2, (o.conjugate()*wave).imag/sin(phase),
                (wave*partner.conjugate()).real, abs(wave)**2, abs(o)**2]
        values = [x+y for x, y in zip(values, data)]
    return values


def infer(trace, e=1e-10):
    # Allow absolute uncertainty e per signed reading. Zero is withheld.
    a, c = trace[:2]
    bound = e*(abs(a)+abs(c)+e)
    if a*c < -bound:
        return 'opposed'
    if len(trace) < 3:
        return 'ask'
    b = trace[2]-(a+c)/2
    bound += 4*e*(abs(b)+e)
    value = a*c-b*b
    if abs(value) <= bound:
        return 'withhold'
    return 'opposed' if value < 0 else 'same'


def experiment():
    c, rows = planar.examples()
    result = {}
    for medium in ['sound', 'light']:
        meter = .343 if medium == 'sound' else 550e-9
        speed0 = 343. if medium == 'sound' else 299792458.
        peak, powers, tried, moved = 0., 0., 0, 0
        decisions = dict(after_two=0, after_three=0, withheld=0)
        for drive, index, gap in product([.25, .735, 1., 1.423, 2.], [1., 1.375, 1.75], GAPS):
            wave = (speed0/index)/(drive*speed0/meter)
            phase = 2*pi*meter*gap/wave
            if abs(sin(phase)) < .2:
                phase = 2*pi*(wave/4)/wave
                moved += 1
            for name, d in rows.items():
                probes = shoot(c, d)
                expected = [float(v) for v in planar.read(d)]
                original = [collect(probes, axis, phase) for axis in AXES]
                for mode in ['same', 'reverse', 'half']:
                    observed = []
                    for j, axis in enumerate(AXES):
                        sample = collect(turns(probes, mode), axis, phase)
                        target = expected[[0, 2, 1][j]]*(-1 if mode == 'reverse' else 1)
                        peak = max(peak, *(abs(x-target) for x in sample[:3]))
                        powers = max(powers, *(abs(x-y) for x, y in zip(original[j][3:], sample[3:])))
                        observed.append(sample[1])
                    response = infer(observed[:2])
                    if response == 'ask':
                        response = infer(observed)
                        decisions['withheld' if response == 'withhold' else 'after_three'] += 1
                    else:
                        decisions['after_two'] += 1
                    want = planar.classify(d)
                    check(response == ('withhold' if want in ('zero', 'one zero') else want),
                          (name, response, want))
                    tried += 1
        # In the same lab frame the two circular hands have identical
        # real linear-analyser projections and opposite phase cross terms.
        hands = [[collect([((1, sign*1j), (0, 0))], axis, pi/2)[1] for axis in AXES]
                 for sign in (-1, 1)]
        check(max(abs(a-b) for a, b in zip(*hands)) < 1e-12 and hands[0][0] > .9,
              'circular ambiguity')
        check(max(peak, powers) < 1e-11 and tried == 1350 and
              decisions == dict(after_two=450, after_three=450, withheld=450),
              'two-mode flux check')
        result[medium] = dict(settings=75, repositioned=moved, trials=tried,
                              decisions=decisions, error=peak, power_gap=powers,
                              linear_handedness='indistinguishable')
    return result
