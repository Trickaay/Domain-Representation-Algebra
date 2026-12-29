"""Independent Dirac equation and bilinear checks. NumPy only."""
from itertools import combinations
from math import sqrt, sin, cos, pi
import numpy as np
from coordinates import check

ONE = np.eye(4, dtype=complex)
ZERO = np.zeros((2, 2))
METRIC = np.array([1., -1., -1., -1.])
PAULI = np.array([[[0, 1], [1, 0]], [[0, -1j], [1j, 0]], [[1, 0], [0, -1]]])
G = np.array([np.diag([1, 1, -1, -1])]+[
    np.block([[ZERO, s], [-s, ZERO]]) for s in PAULI])
G5 = 1j*G[0]@G[1]@G[2]@G[3]
SIG = np.array([[.5j*(a@b-b@a) for b in G] for a in G])
BASIS = np.array([ONE, 1j*G5, *G, *(G@G5),
                  *(SIG[i, j] for i, j in combinations(range(4), 2))])


def maxnorm(a):
    return float(np.max(abs(a)))


def spinor(p, t, x, y, sign=1):
    # Derivatives computed directly from the trigonometric formula.
    k = sqrt(8-p*p)
    c, s = cos(k*y), sin(k*y)
    a, b = 2*sign-p, sign*p/2-2
    u, v = c+a*s/k, sign*c/2+b*s/k
    w = np.exp(1j*(p*x-3*t))
    z = np.array([u, 0, 0, v])*w
    dy = np.array([-k*s+a*c, 0, 0, -sign*k*s/2+b*c])*w
    return z, np.array([-3j*z, 1j*p*z, dy, 0*z])


def at(z, dz):
    bar, dbar = z.conj()@G[0], dz.conj()@G[0]
    j = bar@G@z
    conv = .5j*METRIC*(bar@dz.T-dbar@z)
    mag = .5*sum((dbar[i]@SIG[:, i]@z+bar@SIG[:, i]@dz[i]) for i in range(4))
    residual = 1j*sum(G[i]@dz[i] for i in range(4))-z
    bil = bar@BASIS@z
    check(maxnorm(bil.imag) < 1e-12, 'reality')
    return bil.real, conv.real, mag.real, max(maxnorm(residual), maxnorm(j-conv-mag),
                                             maxnorm(mag.imag), maxnorm(conv.imag))


def on_line(p, y, sign=1):
    z, _ = spinor(p, 0, 0, y, sign)
    return float((z.conj()@G[0]@SIG[1, 2]@z).real)


def observed(p, sign, h, e=1e-11):
    # The algorithm uses only signs on a known first lobe. Reorient
    # the x axis using the sign of the positive convection reference.
    diff = sign*(on_line(p, h, sign)-on_line(p, -h, sign))
    return 'withhold' if abs(diff) <= 2*e else 'opposed' if diff < 0 else 'together'


def test():
    for i in range(4):
        for j in range(4):
            check(np.array_equal(G[i]@G[j]+G[j]@G[i],
                                 2*int(i == j)*METRIC[i]*ONE), 'Clifford relation')
    check(np.linalg.matrix_rank(BASIS.reshape(16, 16)) == 16, 'basis')
    count = 0
    residual, local, stationary, sinc, spin, pauli = (0.,)*6
    for p in [.25, .5, 1., 4/3, 1.75, 2., 2.5, 2.75]:
        k = sqrt(8-p*p)
        for sign in [-1, 1]:
            q = sign*p
            bil0 = at(*spinor(sign, 0, 0, 0, sign))[0]
            for t, x in [(0., 0.), (1.17, .33), (-.71, 3.)]:
                r, c, m, err = at(*spinor(q, t, x, 0, sign))
                local = max(local, maxnorm(r-bil0), abs(c[1]-.75*q),
                            abs(m[1]-sign+.75*q), abs(r[13]-1.25))
                totals = []
                for j in range(48):
                    y = pi*j/(48*k)
                    psi, deriv = spinor(q, t, x, y, sign)
                    row, cv, mag, err2 = at(psi, deriv)
                    residual = max(residual, err, err2)
                    v = psi[[0, 3]]
                    n = float(np.vdot(v, v).real)
                    axes = (v.conj()@PAULI@v).real
                    pauli = max(pauli, abs(n*n-axes@axes), abs(row[13]-n),
                                abs(row[0]-axes[2]), abs(row[3]-axes[0]))
                    spin = max(spin, abs(mag[1]-(row[3]-q*row[0])))
                    totals.append(mag[1])
                    count += 1
                stationary = max(stationary, abs(float(np.mean(totals))))
            want = 'opposed' if p > 4/3 else 'together' if p < 4/3 else 'withhold'
            # The first comparison uses the common bound, not the actual k.
            for h in [pi/(4*sqrt(8)), pi/(4*k), (2/11)*2*pi/k]:
                check(observed(q, sign, h) == want, 'signed contrast')
                slope = 2*sign*(1-.75*p)
                sinc = max(sinc, abs(on_line(q, h, sign)-on_line(q, -h, sign)
                                     -slope*sin(2*k*h)/k))
            for fraction in [.25, .5]:
                check(observed(q, sign, fraction*2*pi/k) == 'withhold',
                      'blind symmetric offset')
    # A single positive-energy plane wave at E=5/3, p=4/3.
    z = np.array([1, 0, 0, .5], complex)
    r, c, m, err = at(z, np.array([-5j*z/3, 4j*z/3, 0*z, 0*z]))
    check(abs(r[13]-1.25) < 1e-12 and maxnorm(m) < 1e-12 and err < 1e-12,
          'constant tensor, nonzero current')
    check(max(residual, local, stationary, sinc, spin, pauli) < 1e-11,
          'Dirac trial tolerance')
    return dict(trials=count, central_profiles=16, current_and_equation=residual,
                line_discrepancy=local, mean_magnetization=stationary, contrast_error=sinc,
                spatial_decomposition=spin, pauli_error=pauli,
                first_lobe_checks=48, blind_controls=32)
