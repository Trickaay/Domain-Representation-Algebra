"""Floating trials independent of the integer harmonic recurrences."""
from itertools import product
from math import sqrt, pi, sin, cos
import numpy as np
from coordinates import check, WORDS
from paths import phase_steps, visits
from harmonics import trace_rows, weight, joint, LANE

PAIR = np.array([[1., 0., 0., 0.],
                 [0., 1., -1j, 0.],
                 [0., 0., 0., 1.],
                 [0., -1., -1j, 0.]], dtype=complex)
PAIR[[1, 3], :] /= sqrt(2)


def peak(a):
    return float(np.max(abs(a)))


def kron(items):
    out = np.array([1.])
    for a in items:
        out = np.kron(out, a)
    return out[0] if out.ndim == 2 and out.shape[0] == 1 else out


def frames():
    matrix = np.zeros((81, 81))
    labels = []
    for i, (l, m, norm, row) in enumerate(trace_rows()):
        for j, x in row.items():
            matrix[i, j] = x*sqrt(weight(j)/norm)
        labels.append((l, m))
    unit = np.zeros((256, 256))
    mode = []
    for i, (path, l, m, norm, row) in enumerate(joint()):
        for j, x in row.items():
            unit[i, j] = x/sqrt(norm)
        mode.append((path, l, m))
    return matrix, labels, unit, mode


def tilted(transform, mode):
    # y-axis real rotations on the three spatial components. In the
    # coupled basis the same degree has the same generator in every copy.
    dy = np.zeros((4, 4))
    dy[1, 3], dy[3, 1] = 1., -1.
    gen = sum(kron([dy if i == j else np.eye(4) for i in range(4)]) for j in range(4))
    theory = np.zeros((256, 256))
    for i, (path, l, m) in enumerate(mode):
        if m > -l:
            check(mode[i+1] == (path, l, m-1), 'copy order')
            theory[i+1, i] = sqrt((l+m)*(l-m+1))/2
            theory[i, i+1] = -theory[i+1, i]
    err = peak(transform@gen-theory@transform)
    eig, u = np.linalg.eigh(1j*theory)
    for t in [.4, pi/2, -1.32]:
        r = np.array([[1, 0, 0, 0], [0, cos(t), 0, sin(t)], [0, 0, 1, 0],
                      [0, -sin(t), 0, cos(t)]])
        expected = (u*np.exp(-1j*t*eig))@u.conj().T
        err = max(err, peak(transform@kron([r]*4)-expected@transform))
    return err


def layer_rank(matrix, labels):
    angles = {}
    data = visits()
    for path, back, k, i, z, _ in phase_steps(data):
        if not back and i == len(data[path])-1:
            angles[path, k] = z
    m = np.array([i[1] for i in labels])
    rem = np.eye(81)
    # Spin-4 J_y on the nine sites, using the trigonometric matrix
    # obtained by spectral calculus. Rotate the actual experiment.
    lower = np.diag(np.sqrt(np.arange(8, 0, -1)*np.arange(1, 9)), 1)
    eig, u = np.linalg.eigh((lower.T-lower)/(2j))
    rot = (u*np.exp(-.5j*pi*eig))@u.conj().T
    tilt = matrix@np.kron(rot, rot.conj())@matrix.T
    acts = [[rem, rem, rem, rem]]
    for change in [rem, tilt]:
        for key in ['tri', 'kag']:
            p, q = [change@np.diag(angles[key, k]**m)@change.conj().T for k in (1, -1)]
            acts.append([p, rem, q, rem])
    zero = np.zeros((81, 81))
    ref = [zero, rem, zero, zero]
    pick = np.eye(81)[:1]
    z = np.zeros_like(pick)
    def rank(rows):
        return int(np.linalg.matrix_rank(np.block(rows), tol=1e-9))
    levels = [rank(acts[:3]), rank(acts), rank(acts+[ref]),
              rank(acts+[ref, [pick, z, z, z], [z, z, pick, z]])]
    check(levels == [225, 241, 322, 324], 'three fields plus remainder')
    return levels


def projected(transform, mode):
    from coordinates import B, G, Vt, GI, coefficients
    from harmonics import projected_columns
    from period_fit import period_frame, eigen
    from period import Q, UNIT
    import cmath
    tau = cmath.log(complex(*Q)/UNIT)/(2j*pi)
    pair = [tau, -tau.conjugate()]
    s = np.kron(*map(period_frame, pair))
    a = s@np.array(B, float)
    err = peak(s.T@np.array(G)@s-np.array(G))
    synthesis = kron([a]*4)@transform.conj().T
    measured = np.array(GI, float)@np.array(Vt, float)@synthesis
    expected = np.zeros_like(measured)
    for label, l, m, norm, re, im in projected_columns():
        expected[:, mode.index((label, l, m))] = (np.array(re)+1j*np.array(im))/sqrt(norm)
    err = max(err, peak(measured-expected))
    # Witness the sharp scalar restriction on the four-row span.
    M = np.array(coefficients(B), float)
    W, _ = np.linalg.qr(M.T)
    scalar = transform[[l == 0 for _, l, m in mode]]
    z = np.linalg.svd(scalar@W, compute_uv=False)
    err = max(err, peak(z-[1., sqrt(13/45), 1/3, 1/3]))
    # All 256 columns. The 70 axial modes with total order zero are
    # fixed by the Hodge circle, including the 43 unused here.
    orders = np.array([m for _, _, m in mode])
    for phase in [np.exp(1j*.783), np.exp(-1j*1.21)]:
        K = np.kron(*[eigen(t, phase) for t in pair])
        err = max(err, peak(kron([K]*4)@synthesis-synthesis*phase**orders))
    check(err < 1e-10, 'coupled period frame')
    return dict(error=err, columns=len(mode), active=int(np.sum(np.max(abs(measured), axis=0)>1e-10)),
                degree_zero_singular=z.tolist())


def test():
    matrix, labels, unit, mode = frames()
    transform = unit@kron([PAIR]*4)
    result = dict(orthogonal=max(peak(matrix@matrix.T-np.eye(81)),
                                 peak(transform@transform.conj().T-np.eye(256))),
                  tilt=tilted(transform, mode))
    row, col = np.nonzero(matrix)
    cells = np.arange(9)-4
    j, k = np.nonzero(unit)
    dirs = np.array([[LANE[i] for i in w] for w in WORDS])
    orders = np.array([m for _, m in labels])
    sums = np.array([m for _, _, m in mode])
    n, err = 0, 0.
    for _, _, _, _, z, _ in phase_steps(visits()):
        left = np.power(z, cells)
        diagonal = np.outer(left, left.conj()).ravel()
        a = peak(matrix[row, col]*(diagonal[col]-np.power(z, orders)[row]))
        b = peak(unit[j, k]*(np.prod(np.power(z, dirs), axis=1)[k]-np.power(z, sums)[j]))
        err, n = max(err, a, b), n+1
    result.update(prefix_error=err, scalar_columns=n*81, product_columns=n*256)
    # Directly recover a random real response on four independent directions,
    # then evaluate it on fresh settings. Coupled amplitudes may be complex.
    rng = np.random.default_rng(92614)
    t = np.array([[1, 0, 12/13, -5/13],
                  [1, -6*sqrt(3)/13, -6/13, -5/13],
                  [1, 6*sqrt(3)/13, -6/13, -5/13],
                  [1, 0, -4/5, 3/5]])
    design = kron([t]*4)
    worst, held, loss = 0., 0, 0.
    for _ in range(6):
        a = rng.normal(size=256)
        y = np.linalg.solve(design, design@a)
        coeff = transform@y
        worst = max(worst, peak(a-transform.conj().T@coeff))
        for _ in range(32):
            rays = rng.normal(size=(4, 3))
            rays /= np.linalg.norm(rays, axis=1)[:, None]
            x = kron(np.column_stack((np.ones(4), rays)))
            other = np.vdot(coeff, transform@x)
            worst = max(worst, float(abs(x@a-other)))
            loss = max(loss, float(abs(other-np.vdot(coeff[1:], (transform@x)[1:]))))
            held += 1
    result.update(held=held, recovery=worst, dropped_mode=loss)
    check(n == 876 and max(result['orthogonal'], result['tilt'], err, worst) < 1e-10
          and loss > .1, 'harmonic trials')
    result['layer_ranks'] = layer_rank(matrix, labels)
    result['period'] = projected(transform, mode)
    return result
