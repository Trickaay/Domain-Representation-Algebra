"""Independent spinor, trajectory and four-axis tests, all synthetic."""
from itertools import product
from math import pi, cos, sin
import cmath
import numpy as np

from coordinates import check
from spin_trials import G, METRIC, BASIS, PAULI as P, at, maxnorm
from ring_trials import solve, solution
from lift import optimal

EX, EY, EZ = np.eye(3)
I = 1j


def vec(q):
    return (q.conj()@P@q).real


def operator(b):
    return np.tensordot(b, P, axes=1)


def jet(q, x, y, mass=1):
    t = -P[0]@x-P[1]@y-I*mass*P[2]@q
    rho = np.vdot(q, q).real
    z = q/np.sqrt(rho)
    b = vec(z)
    err = abs(b@b-1)
    out, omega, density = [], [], []
    for v in [t, x, y]:
        dr = 2*np.vdot(q, v).real
        dz = v/np.sqrt(rho)-.5*z*dr/rho
        w = np.vdot(z, dz).imag
        db = 2*(z.conj()@P@dz).real
        h = dz-I*w*z
        err = max(err, maxnorm(h-.5*operator(db)@z),
                  abs(4*np.vdot(h, h)-db@db), abs(np.vdot(h, z)), abs(b@db))
        omega.append(w)
        out.append(db)
        density.append(dr)
    bt, bx, by = out
    grad = np.array([*density[1:], 0.])/rho
    curl = np.cross(EX, bx)+np.cross(EY, by)
    rhs = .5*(bt+grad-(b@grad)*b-np.cross(2*mass*EZ+curl, b))
    matrix = np.stack([np.cross(EX, b), np.cross(EY, b)], axis=1)
    # Temporal connection follows from the real part of the free equation.
    a = np.array([*omega[1:], 0.])
    hamilton = a+mass*EZ+.5*curl
    pr = np.vdot(q, P[0]@x).imag
    err = max(err, abs(omega[0]+hamilton@b),
              maxnorm(rhs-np.cross(a, b)),
              maxnorm(np.linalg.svd(matrix, compute_uv=False)-[1., abs(b[2])]),
              abs(pr-rho*(b[0]*a[0]+.5*np.cross(bx, b)[0])))
    if abs(b[2]) > 1e-7:
        recovered = np.array([-rhs[1], rhs[0]])/b[2]
        err = max(err, maxnorm(recovered-a[:2]))
    return float(err), b, rhs, omega, pr


def derivative_tests():
    rng = np.random.default_rng(5791)
    err, tested, singular = 0., 0, 0
    for i in range(600):
        q, dx, dy = rng.normal(size=(3, 2))+I*rng.normal(size=(3, 2))
        if i < 160:
            q = np.array([[1., 0.], [0., 1.], [1., 1.], [1., I]][i % 4])
        diff, b, *_ = jet(q, dx, dy)
        err = max(err, diff)
        tested += 1
        singular += int(abs(b[2]) < 1e-7)
    check(err < 1e-9 and singular == 80, 'two-channel jet')
    return dict(cases=tested, singular=singular, maximum=err)


def tensor(q, dq):
    t = (I*(q.conj()@G[0]@G@dq.T)*METRIC).real
    return .5*(t+t.T)


def chosen(n, r, t, az, shift, mix):
    # Same free Hamiltonian. Recompute the time derivative after changing
    # Cauchy data, without treating a space-dependent phase as a symmetry.
    q, dq = solution(n, 3, r, az, t)
    if mix:
        q2, dq2 = solution(n, -3, r, az, t)
        q += q2
        dq += dq2
    rot = cmath.exp(I*shift*(r-1))
    dq[1] += I*shift*cos(az)*q
    dq[2] += I*shift*sin(az)*q
    dq[0] = -G[0]@(I*q+G[1]@dq[1]+G[2]@dq[2])
    return rot*q, rot*dq


def patch():
    err, count, zero = 0., 0, 0
    grid = [1-1/128, 1., 1+1/128]
    expected = []
    for n, r, t, i, mix in product(range(4), grid, (0., pi/4), range(9), [False, True]):
        az = 2*pi*i/9
        radial = np.array([0., cos(az), sin(az), 0.])
        raw, draw = chosen(n, r, t, az, 0., mix)
        ref = at(raw, draw)[0]
        orig = tensor(raw, draw)
        for k in [-1/3, 1/3]:
            q, dq = chosen(n, r, t, az, k, mix)
            data, _, _, residual = at(q, dq)
            stress = tensor(q, dq)
            jump = stress-orig
            jr = radial@data[2:6]
            jet_error, b, _, omega, _ = jet(q[[0, 3]], dq[1, [0, 3]], dq[2, [0, 3]])
            err = max(err, jet_error, residual, maxnorm(ref-data), abs(radial@jump@radial-k*jr),
                      abs(radial@jump[0]-k*ref[2]), abs(jump[0, 0]-k*jr))
            for m in (1, 2):
                # Every first spatial derivative of a neutral bilinear agrees.
                d = 2*(q.conj()@G[0]@BASIS@dq[m]).real
                d0 = 2*(raw.conj()@G[0]@BASIS@draw[m]).real
                err = max(err, maxnorm(d-d0))
            if i == 0 and r == 1 and n == 0 and t == pi/4 and mix:
                expected.append([float(k), float(radial@stress@radial),
                                 float(stress[0, 0]), float(radial@stress[0])])
                err = max(err, maxnorm(b-[8/9, 4/9, -1/9]), abs(omega[1]-k))
            zero += int(abs(jr) < 1e-10)
            count += 1
    err = max(err, maxnorm(np.array(expected)-[[-1/3, -1/6, 1/12, -3/4],
                                               [1/3, 7/6, 17/12, 3/4]]))
    check(err < 1e-10 and 0 < zero < count, 'phase-only perturbations')
    return dict(cases=count, zero_jr=zero, maximum=float(err), controls=expected)


def polar_cases():
    err, samples = 0., 0
    p = np.ones(2)/np.sqrt(2)
    for m, k in product([0., 1.], [-1., 1.]):
        w = np.hypot(k, m)
        h = k*P[0]+m*P[2]
        for t in np.arange(48)*pi/(48*w):
            q = cos(w*t)*p-I*sin(w*t)*(h@p)/w
            expected = [(k*k+m*m*cos(2*w*t))/w**2, m*sin(2*w*t)/w,
                        k*m*(1-cos(2*w*t))/w**2]
            err = max(err, maxnorm(vec(q)-expected))
        err = max(err, maxnorm(2*(p.conj()@P@(-I*h@p)).real-[0, 2*m, 0]))
        if m == 1:
            for x, y, t in product([0., .5], [-.3, 0., .3], [0., .23, 1.]):
                q = np.array([1., 0., 0., 1.])*cmath.exp(y+I*k*(x-t))/np.sqrt(2)
                dq = np.stack([-I*k*q, I*k*q, q, 0*q])
                data, _, _, residual = at(q, dq)
                ref = np.array([1., 0., 0., 1.])*np.exp(y)/np.sqrt(2)
                err = max(err, residual, maxnorm(data-ref.conj()@G[0]@BASIS@ref),
                          abs(tensor(q, dq)[1, 1]-k*np.exp(2*y)))
                samples += 1
    check(err < 1e-11, 'degenerate phase family')
    return dict(strip=samples, evolved=4*48, maximum=err)


def schedule():
    gram = np.zeros((4, 4))
    states, weights = [], []
    a = optimal()
    from fractions import Fraction
    w = float(Fraction(a['lower_weight']))
    # Actual spinors at 0,3,6 on the signed clock. At each of the two
    # time settings j_r vanishes in the local polar frame.
    for t, wt in [(0., w), (pi/6, 1-w)]:
        for i in (0, 3, 6):
            az = 2*pi*i/9
            z = sum(solution(2, e, 1, az, t)[0][[0, 3]] for e in [3, -3])
            row = np.r_[1., vec(z)/(np.vdot(z, z).real)]
            check(abs(row[1]*cos(az)+row[2]*sin(az)) < 1e-12, 'turning point')
            states.append(row)
            weights.append(wt/3)
            gram += (wt/3)*np.outer(row, row)
    full = np.array(states)
    exposure = np.array(weights)
    for _ in range(3):
        full = np.kron(full, states)
        exposure = np.kron(exposure, weights)
    spectrum = np.linalg.eigvalsh(full.T@(exposure[:, None]*full))
    expected = [float(Fraction(x)) for x in a['spectrum']]
    err = max(maxnorm(np.linalg.eigvalsh(gram)-expected),
              maxnorm(spectrum-np.sort([np.prod(g) for g in product(expected, repeat=4)])))
    check(err < 1e-10 and full.shape == (1296, 256), 'four-factor timing design')
    return dict(settings=16, rows=len(full), min_eigenvalue=float(spectrum[0]),
                max_eigenvalue=float(spectrum[-1]), error=err)


def profile(n, energy):
    # Local power series in x=r-1. Evaluate by a two-channel Horner scheme.
    p, q = 0., 0.
    a, b = [1., .5] if energy == 3 else [0., 1.]
    rows = [(a, b)]
    for j in range(15):
        den = j+1
        p, q, a, b = a, b, ((n-j)*a-(1+energy)*(b+q))/den, (
            (energy-1)*(a+p)-(n+j+1)*b)/den
        rows.append((a, b))

    def evaluate(r):
        x, u, v = r-1, 0., 0.
        for g, k in reversed(rows):
            u, v = g+x*u, k+x*v
        return u, v, n*u/r-(energy+1)*v, (energy-1)*u-(n+1)*v/r

    for r in [1.-1/64, 1., 1.+1/64]:
        check(maxnorm(np.array(evaluate(r))-np.concatenate(solve(n, energy, r))) < 1e-12,
              'trajectory profile')
    return evaluate


def follow(n, eps, steps, retain=False):
    pos, neg = profile(n, 3), profile(n, -3)
    h = 2*pi/steps
    r, az, angle = 1., 0., 0.
    first = last = None
    phases, low, high, dots = 1.+0j, 1., 1., []
    error = 0.

    def field(r, x):
        a, b, u, v = pos(r)
        c, d, f, g = neg(r)
        t = eps*cmath.exp(I*x)
        p, q = a+t*c, b+t*d
        val = p.conjugate()*q
        rho = abs(p)**2+abs(q)**2
        dr = -val.imag/(3*rho)
        da = val.real/(3*r*rho)
        # Differential of the common-carrier-removed, co-rotating spinor.
        dp, dq = (u+t*f)*dr+I*t*c, (v+t*g)*dr+I*t*d
        rate = (p.conjugate()*dp+q.conjugate()*dq).imag/rho
        return dr, da, rate, p/rho**.5, I*q/rho**.5

    for i in range(steps+1):
        x = h*i
        a = field(r, x)
        u, v = a[-2:]
        if i == 0:
            first = (u, v)
        else:
            h0 = last[0].conjugate()*u+last[1].conjugate()*v
            phases *= h0/abs(h0)
        low, high = min(r, low), max(r, high)
        last = (u, v)
        if retain:
            dots.append([r, az, angle, *vec(np.array([u, v]))])
        if i == steps:
            break
        b = field(r+a[0]*h/2, x+h/2)
        c = field(r+b[0]*h/2, x+h/2)
        d = field(r+c[0]*h, x+h)
        dr, da, ph = [h*(a[j]+2*b[j]+2*c[j]+d[j])/6 for j in range(3)]
        r, az, angle = r+dr, az+da, angle+ph
    err = abs(r-1)+max(abs(a+cmath.exp(-I*pi)*b) for a, b in zip(first, last))
    if retain:
        error = max(abs(dots[i][0]-dots[-1-i][0]) for i in range(steps+1))
    return [low, high, r, az, angle, cmath.phase(phases), max(err, error)], dots


def trajectories():
    rows, limit, convergence = [], 0., 0.
    for n in range(4):
        expected = 2*pi*16*(25-4*n)/375
        for eps in (0., 1/256, 1/512, 1/1024):
            a, _ = follow(n, eps, 256)
            b, _ = follow(n, eps, 512, True)
            polygon = (4*b[5]-a[5])/3
            diff = max(maxnorm(np.array(a[:5])-b[:5]), abs(polygon-b[4]), b[-1])
            convergence = max(convergence, diff)
            check(1.-1/64 < b[0] <= 1. <= b[1] < 1.+1/64 and 0 < b[3] < pi, 'trajectory')
            if eps:
                check(b[4] > 0 and b[0] < 1., 'radial motion without drift')
                if eps == 1/1024:
                    limit = max(limit, abs(b[4]/eps**2-expected))
                if eps == 1/256:
                    rows.append(dict(n=n, minimum=b[0], final_r=b[2], advance=b[3],
                                     ordered_phase=b[4], phase_by_overlap=polygon, carrier=-1))
            else:
                check(abs(b[4])+abs(b[0]-1) < 1e-14, 'positive-sector control')
    check(convergence < 1e-9 and limit < .06, 'smooth and polygonal returns')
    return dict(runs=32, eps='1/256', controls=rows, convergence=convergence, small_limit=limit)


def test():
    return dict(jet=derivative_tests(), changed=patch(), equator=polar_cases(),
                timing=schedule(), paths=trajectories(), clock=clock_return())


def clock_return():
    # Use 0..8 as nine time samples in a frame following the radial
    # direction. The sign of the carrier is recorded separately.
    def loops(points):
        out, back = np.eye(2, dtype=complex), np.eye(2, dtype=complex)
        for b, c in zip(points, points[::-1]):
            out = out@((np.eye(2)+operator(b))/2)
            back = back@((np.eye(2)+operator(c))/2)
        check(abs(out.trace()) > .99 and abs(out.trace()-back.trace().conjugate()) < 1e-13,
              'clock orientation')
        return float(np.angle(out.trace()))
    ref, held = [], []
    for steps, rows in [(576, ref), (1152, held)]:
        for n in range(4):
            _, values = follow(n, 1/256, steps, True)
            points = [np.array(v[-3:]) for v in values[:-1:steps//9]]
            check(len(points) == 9, 'clock length')
            rows.append(loops(points))
    gap = min(abs(a-b) for i, a in enumerate(ref) for b in ref[:i])
    count = withheld = 0
    for true, h in enumerate(held):
        for offset in np.arange(-7, 8)*1e-6:
            choices = [i for i, a in enumerate(ref) if abs(a-h-offset) < 7.1e-6]
            check(choices == [true], 'model orders')
            count += 1
        if true:
            tied = (held[true-1]+h)/2
            choices = [i for i, a in enumerate(ref) if abs(a-tied) < 8e-6]
            check(len(choices) == 2, 'overlapping margins')
            withheld += 1
    diff = maxnorm(np.array(ref)-held)
    check(gap > 1.48e-5 and diff < 1e-11, 'clock precision')
    return dict(angles=ref, minimum_gap=gap, error=diff, correct=count, ties=withheld)
