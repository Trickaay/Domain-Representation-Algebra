"""Evaluate an explicit real map for the two calculated lattice periods.

The data in this test are synthetic. The target action comes from Hodge
eigenlines. The wave map comes from real and imaginary period columns.
These two implementations are compared only after constructing each.
"""
import cmath
from math import pi
import numpy as np
from coordinates import B, G, Vt, GI, coefficients, check
from paths import phase_steps, visits, wave
from seeds import launches
from period import Q, J, UNIT
from learner import fourth


def period_frame(t):
    return np.array([[1., 0.], [t.real, t.imag]])/t.imag**.5


def eigen(t, z):
    # dz has period coordinates (1,tau). The basis is dual to 1,tau.
    frame = np.array([[1, 1], [t, t.conjugate()]])
    w = cmath.exp(-.5j*cmath.phase(z))
    a = frame @ np.diag([w, w.conjugate()]) @ np.linalg.inv(frame)
    check(np.max(abs(a.imag)) < 1e-12, 'nonreal period action')
    return a.real


def j_theta(q):
    """A separate check via the modular lambda function from theta series."""
    z = cmath.log(q)/2
    a = sum(cmath.exp(z*(n+.5)**2) for n in range(-12, 13))
    b = sum(cmath.exp(z*n**2) for n in range(-12, 13))
    l = (a/b)**4
    return 256*(1-l+l*l)**3 / (l*l*(1-l)**2)


def maximum(x):
    return float(np.max(np.abs(x)))


def evaluate(sensors):
    q = complex(*Q)/UNIT
    tau = cmath.log(q)/(2j*pi)
    err = abs(j_theta(q)-complex(*J)/UNIT)
    check(tau.imag > 0 and err < 1e-9, 'independent nome convention')
    pair = [tau, -tau.conjugate()]
    s = np.kron(*map(period_frame, pair))
    b = np.array(B, float)
    a = s @ b
    g = np.array(G, float)
    check(maximum(s.T@g@s-g) < 1e-12 and abs(np.linalg.det(a)+4) < 1e-12,
          'symplectic frames')
    full = fourth(a)
    verify = np.array(GI, float) @ np.array(Vt) @ full
    invariant = maximum(verify-np.array(coefficients(B), float))
    # Choose independent integral changes of marked bases. All four
    # coefficient rows must be unaffected even though the ambient map moves.
    change = np.kron([[1, 2], [0, 1]], [[1, 0], [-1, 1]])
    altered = fourth(change @ a)
    shifted = maximum(np.array(GI, float) @ np.array(Vt) @ altered - verify)
    check(max(invariant, shifted) < 1e-10 and maximum(altered-full) > 1, 'basis change')
    responses = {}
    probes = list(launches(13942, 12))
    for name in ('sound', 'light'):
        x, _ = sensors(probes, name, 1.625, .735)
        responses[name] = (x, full @ x)
    errors = dict.fromkeys(responses, 0.)
    seen, wrong, worst = 0, 0., 0.
    for route, back, k, i, base, _ in phase_steps(visits()):
        z = base**(1+i % 8)
        h = np.kron(*(eigen(t, z) for t in pair))
        w = np.array(wave(z.real, z.imag))
        worst = max(worst, maximum(h@a - a@w))
        wrong = max(wrong, maximum(h@b - b@w))
        if route == 'kag':
            hh, ww = fourth(h), fourth(w)
            for name, (x, y) in responses.items():
                errors[name] = max(errors[name], maximum(hh@y-full@(ww@x)))
            seen += len(probes)
    check(worst < 1e-11 and wrong > .01 and seen == 7200 and
          max(errors.values()) < 1e-9, 'real period example')
    return dict(upper_period=[tau.real, tau.imag], local_matrix=a.tolist(),
                eigenline_error=worst, unadjusted_error=wrong,
                projection_error=invariant, remarked_projection_error=shifted,
                theta_error=float(err), held_out=errors, vectors_per_medium=seen,
                from_measurement=False)
