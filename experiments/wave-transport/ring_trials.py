"""Independent Cartesian derivatives, stress, loops and oscillating controls."""
from functools import lru_cache
from itertools import product
from math import pi, sin, cos
import cmath
import numpy as np
from annulus import slope
from coordinates import check
from spin_trials import G, METRIC, at, maxnorm

RADII = [1-1/64, 1-1/128, 1., 1+1/128, 1+1/64]
E = cmath.exp


@lru_cache(None)
def solve(n, energy, r, ratio=.5):
    # Real Taylor recurrence obtained by clearing the denominator r.
    q = np.array([1., ratio] if energy == 3 else [0., 1.])
    b = np.array([[0., -1.-energy], [energy-1., 0.]])
    a = np.diag([n, -n-1])+b
    prev = np.zeros(2)
    out, grad = q.copy(), prev.copy()
    for i in range(17):
        prev, q = q, ((a-i*np.eye(2))@q+b@prev)/(i+1)
        out += q*(r-1)**(i+1)
        grad += (i+1)*q*(r-1)**i
    return out, grad


def rk(n, energy, dest):
    y = np.array([1., .5] if energy == 3 else [0., 1.])
    step = (dest-1)/64

    def f(x, z):
        return np.array(slope(x, n, energy, z))
    for j in range(64):
        x = 1+j*step
        a = step*f(x, y)
        b = step*f(x+step/2, y+a/2)
        c = step*f(x+step/2, y+b/2)
        d = step*f(x+step, y+c)
        y += (a+2*b+2*c+d)/6
    return y


def solution(n, energy, r, phi, t):
    e = E(1j*(n*phi-energy*t))
    factor = np.array([e, 0., 0., 1j*e*E(1j*phi)])
    q, qp = solve(n, energy, r)
    z = factor*q[[0, 0, 0, 1]]
    radial = factor*qp[[0, 0, 0, 1]]
    angular = (1j/r)*z*np.array([n, 0, 0, n+1])
    c, s = cos(phi), sin(phi)
    return z, np.array([-1j*energy*z, c*radial-s*angular,
                        s*radial+c*angular, z*0])


def obs(state, phi):
    z, dz = state
    # Theta^{ab} = sym Re(psi-bar gamma^a i partial^b psi).
    a = np.array([[1, 0, 0, 0], [0, cos(phi), sin(phi), 0],
                  [0, -sin(phi), cos(phi), 0], [0, 0, 0, 1]])
    tensor = (1j*(z.conj()@G[0]@G@dz.T)*METRIC).real
    tensor = a@(.5*(tensor+tensor.T))@a.T
    bil, conv, mag, err = at(z, dz)
    continuity = 2*sum((z.conj()@G[0]@G[i]@dz[i]).real for i in range(4))
    j = a@bil[2:6]
    # Angular change of the ray from two component amplitudes at fixed time.
    radius_derivative = (a@dz)[1]
    aa, bb = abs(z[0])**2, abs(z[3])**2
    da, db = (2*np.real(z.conj()*radius_derivative))[[0, 3]]
    check(min(aa, bb) > 1e-12, 'phase derivative requires nonzero components')
    dw = (aa*db-bb*da)/(aa+bb)**2
    radial_phase = .5*(radius_derivative[0]/z[0]+radius_derivative[3]/z[3]).imag
    predicted = j[2]*(aa+bb)**2*dw/(4*aa*bb)+j[1]*radial_phase
    residual = max(err, abs(continuity), abs(predicted-tensor[1, 1]))
    return bil, np.array([*j[:3], *(a@conv)[1:3], *(a@mag)[1:3], tensor[1, 1],
                          tensor[2, 2], tensor[0, 1], tensor[0, 0], dw]), float(residual)


def loop(n, r, t, mixed, samples, orient=1, gauge=False):
    probes = []
    for i in range(samples):
        phi = orient*2*pi*i/samples
        z = solution(n, 3, r, phi, t)[0]
        if mixed:
            z += solution(n, -3, r, phi, t)[0]
        if gauge:
            z *= E(1j*(i**2+2*i-.4))
        probes.append(z/np.linalg.norm(z))
    prod = 1+0j
    for i, u in enumerate(probes):
        a = np.vdot(u, probes[(i+1) % samples])
        check(abs(a) > 1e-12, 'singular link')
        prod *= a/abs(a)
    delta = 2*pi/samples
    phase = (orient*cmath.phase(prod)) % (2*pi)
    b = phase/samples
    # Applicable to this latitude family for 0 < w < 1.
    return prod, sin(b)/(sin(b)+sin(delta-b))


def power(n, r):
    q = solve(n, 3, r)[0]
    return float(q@q)


def radial():
    top = gap = error = 0.
    minimum = 10.
    seen = loops = 0
    slopes, ret = {}, {}
    for n, energy, r in product(range(4), (3, -3), RADII):
        a, b = solve(n, energy, r)
        top = max(top, maxnorm(a-rk(n, energy, r)), maxnorm(b-slope(r, n, energy, a)))
    for n in range(4):
        for r in RADII:
            u, v = solve(n, 3, r)[0]
            rho = u*u+v*v
            for phi in np.arange(9)*(2*pi/9):
                bil, readings, residual = obs(solution(n, 3, r, phi, .371), phi)
                den, jr, jt, cr, ct, mr, mt, pr, pt, flux, en, dw = readings
                if r == 1:
                    ref = at(*solution(0, 3, r, phi, .371))[0]
                    gap = max(gap, maxnorm(bil-ref))
                error = max(error, residual, abs(pr*jt-den**2*dw), abs(jr), abs(cr), abs(mr),
                            abs(flux), abs(en-3*rho), abs(pt-(n+.5)*jt/r),
                            abs(pr+pt-3*rho+bil[0]), abs(ct-(n*u*u-(n+1)*v*v)/r))
                seen += 1
            for count in (9, 18, 36):
                prod, w = loop(n, r, .371, False, count)
                backward, other = loop(n, r, .371, False, count, -1, True)
                error = max(error, abs(w-v*v/rho), abs(w-other), abs(prod-backward.conjugate()))
                if r == 1 and count == 9:
                    ret[str(n)] = float(cmath.phase(prod))
                loops += 2
        h = 1/128
        jump = (power(n, 1+h)-power(n, 1-h))/(2*h)
        wgap = loop(n, 1+h, 0, False, 9)[1]-loop(n, 1-h, 0, False, 9)[1]
        minimum = min(minimum, abs(wgap))
        check(abs(jump-(3*n-5)/2) < .002 and wgap*(2.5-n) > 0, 'finite slopes')
        slopes[str(n)] = [jump, wgap]
    check(max(top, error, gap) < 1e-10 and minimum > 1/400, 'annular model')
    return dict(trials=seen, loops=loops, independent_radial=top,
                centre_bilinear=float(gap), equation=float(error),
                gradient=slopes, minimum_loop_contrast=minimum, phases9=ret)


def mixed():
    error = omitted = 0.
    tested = 0
    returns = []
    for n in range(4):
        trace, turns = [], []
        for k in range(48):
            x = k*pi/24
            t, c, s = x/6, cos(x), sin(x)
            for phi in np.arange(9)*2*pi/9:
                a, b = [solution(n, en, 1., phi, t) for en in (3, -3)]
                state = tuple(u+v for u, v in zip(a, b))
                _, data, residual = obs(state, phi)
                den, jr, jt, cr, ct, mr, mt, pr, pt, flux, en, dw = data
                expected = np.array([2.25+c, -2*s, 1+2*c, 4*s, -.25*n-1.25-(n+1)*c,
                                     -6*s, 2.25+.25*n+(n+3)*c, .5-n-2*n*c,
                                     (n+.5)*(1+2*c), 0, .75])
                gap = den**2*dw-pr*jt
                omitted = max(omitted, abs(gap))
                error = max(error, residual, maxnorm(data[:-1]-expected))
                # Coherence nu from a mixture of two opposite relative phases.
                alt = tuple(u-v for u, v in zip(a, b))
                bil0 = at(*state)[0]
                bil1 = at(*alt)[0]
                for nu in [0., .5, 1.]:
                    row = .5*((1+nu)*bil0+(1-nu)*bil1)
                    d = row[2]**2-np.sum(row[3:6]**2)-row[0]**2
                    error = max(error, abs(d-4*(1-nu**2)))
                tested += 1
            q, val = loop(n, 1, t, True, 9)
            error = max(error, abs(val-(1.25+c)/(2.25+c)))
            trace.append(data)
            turns.append(q)
        y = np.array(trace)
        error = max(error, abs(np.mean(y[:, 1])), abs(np.mean(y[:, 7])-.5+n),
                    abs(np.ptp(y[:, 7])-4*n))
        returns.append(np.array(turns))
    error = max(error, maxnorm(np.array(returns)-returns[0]))
    check(error < 1e-10 and omitted > 1., 'interband waveform')
    return dict(spacetime_points=tested, loop_histories=len(returns), times=48,
                measured_error=float(error), stationary_law_fails_by=float(omitted))


def guide():
    # A comparison with an effective guide. An imposed twist changes
    # allowed momenta only when h != 0. No feedback law is inferred.
    worst = 0.
    tests = 0
    signs = set()

    def metric(curve, r):
        if curve == 0:
            return r, 0., 1., 0.
        radius = sin(curve*r)/curve
        return radius, (1-cos(curve*r))/2, cos(curve*r), curve*sin(curve*r)/2

    def level(curve, r, n, h):
        radius, turn, _, _ = metric(curve, r)
        p = (n-h*turn)/radius
        return p, (1+p*p)**.5

    for curve, r, n, h in product([-pi/24, 0., pi/24], (2., 4., 8., 10.), [-1, 1], [-1, 0, 1]):
        radius, w, dr, dw = metric(curve, r)
        p, en = level(curve, r, n, h)
        route = p*p*dr/(en*radius)
        shift = h*p*dw/(en*radius)
        d = 1e-4
        diff = (level(curve, r-d, n, h)[1]-level(curve, r+d, n, h)[1])/(2*d)
        reaction = curve*sin(curve*r)*p*p/en
        worst = max(worst, abs(diff-route-shift))
        signs.add(int(shift > 0)-int(shift < 0))
        check(level(-curve, r, n, h) == (p, en) and
              level(curve, r, -n, -h) == (-p, en) and
              (reaction > 0) == (curve != 0), 'mirror and pair')
        tests += 1
    check(worst < 1e-8 and signs == {-1, 0, 1}, 'guide derivative')
    return dict(cases=tests, max_difference=worst, twist_signs=sorted(signs))


def test():
    return dict(ring=radial(), interband=mixed(), guide=guide(), registration=registration())


def registration():
    from paths import visits, phase_steps
    data, a = visits(), 9/20
    allsteps = list(phase_steps(data))

    def products(stations, mode, u, v, n):
        check(np.isscalar(u) and np.isscalar(v), 'two scalar amplitudes')
        q, g, slope_sum = [1+0j], [], 0.
        for j in stations:
            phi = 2*pi*j/9
            g.append(np.array([u, 1j*v*E(1j*phi)])*E(1j*n*phi))
        for i in range(1, len(g)):
            z = np.vdot(g[i-1], g[i]*[1., mode])
            q.append(q[-1]*(z/abs(z))**2)
            angle = 2*pi*(stations[i]-stations[i-1])/9
            slope_sum += 4*mode*a*sin(angle)/abs(1+mode*a*a*E(1j*angle))**2
        return q, slope_sum

    worst, diff, measured = 0., 0., 0
    # Open paths use a fixed endpoint gauge. Closed products allow arbitrary
    # integer angular winding. Compare smooth radial differences only there.
    rows = {}
    for name, rev, mode in product(data, [False, True], [1, 0, -1]):
        stations = data[name][::-1] if rev else data[name]
        check(stations[0] == stations[-1], 'closed station path')
        ref, coeff = products(stations, mode, 1., a, 0)
        src = [v for key, back, k, _, v, _ in allsteps
               if (name, rev, mode) == (key, back, k)]
        measured += len(src)
        worst = max(worst, maxnorm(np.array(ref)-src))
        result = []
        for n in (1, 2, 3):
            base = products(stations, mode, 1., a, n)[0][-1]
            worst = max(worst, abs(base-ref[-1]))
            h = 1/8192

            def phase_quotient(d):
                ends = [products(stations, mode, *solve(n, 3, 1+sign*d, a)[0], n)[0][-1]
                        for sign in [-1, 1]]
                return cmath.phase(ends[1]*ends[0].conjugate())/(2*d)
            derivative = (4*phase_quotient(h/2)-phase_quotient(h))/3
            want = 2+4*a*a-(2*n+1)*a
            if mode:
                check(abs(coeff) > .01, 'response too weak')
                result.append(derivative/coeff)
                diff = max(diff, abs(result[-1]-want))
            else:
                check(abs(derivative) < 1e-9 and coeff == 0, 'flat direction')
        rows[f'{name}/{int(rev)}/{mode}'] = dict(response=coeff, estimates=result)
    check(measured == 876 and worst < 1e-11 and diff < 1e-7, 'registered return')
    return dict(steps=measured, surface_error=worst, estimate_error=diff, closed=rows)
