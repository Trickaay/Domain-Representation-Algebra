"""Compare two explicit realizations of the eight angular panels."""
import cmath
from itertools import product
from math import acos, atan2, degrees, pi, sin, cos, sqrt, tau
import numpy as np
from caps import A, ORIENTED, REF, winding, faces
from coordinates import check
from paths import visits, phase_steps


def point(i):
    return float(A)*1j*cmath.exp(1j*tau*i/9)


def pair(a, b, k):
    return a[0]*b[0]+a[1]*b[1]+k*a[2]*b[2]


def model(z, k):
    x, y = z.real, z.imag
    d = 1+k*(x*x+y*y)
    p = np.array([2*x/d, 2*y/d, 2/d-1])
    u = np.array([1-2*k*x*x/d, -2*k*x*y/d, -2*k*x/d])
    v = np.array([-2*k*x*y/d, 1-2*k*y*y/d, -2*k*y/d])
    check(max(abs(pair(p, p, k)-k), abs(pair(u, v, k)), abs(pair(u, p, k)),
              abs(pair(v, p, k)), abs(pair(u, u, k)-1), abs(pair(v, v, k)-1)) < 1e-12, 'frame')
    return p, u, v


def link(i, j, k):
    if not k:
        return 1.+0j
    p, v, _ = model(point(i), k)
    q, a, b = model(point(j), k)
    # Transport a tangent vector in the embedding space. For -1 the
    # final axis is timelike. Both induced metrics on the caps are positive.
    out = v-k*pair(v, q, k)*(p+q)/(1+k*pair(p, q, k))
    z = complex(pair(out, a, k), pair(out, b, k))
    check(abs(abs(z)-1) < 1e-12 and abs(pair(out, q, k)) < 1e-12, 'transport')
    return z


def direct(i, j, k):
    z = 1+k*point(i).conjugate()*point(j)
    return z/z.conjugate()


def loop(g, p):
    z = 1.+0j
    for i, j in zip(p, p[1:]):
        z *= g[i, j]
    return z


def unit(x):
    return x/np.linalg.norm(x)


def apex_angle(h, z):
    return acos((h*h-z*z)/sqrt((2+(h-z)**2)*(2+(h+z)**2)))


def defect(h, z=1.):
    return tau-4*apex_angle(h, z)


def height(beta, z=1.):
    s = sin(beta/4)
    value = z*z + 2*s*(s+sqrt(1+2*z*z*(1-s*s)))/(1-s*s)
    check(value > 0., 'real separated heights')
    return (1 if beta >= 0 else -1)*sqrt(value)


def folded(ring, apex):
    # Follow the faces in increasing projected station orientation.
    # Compare to a normal oriented by that cap's local coordinates.
    spokes = [unit(p-apex) for p in ring]
    normals = [unit(np.cross(u, v)) for u, v in zip(spokes, spokes[1:]+spokes[:1])]
    e = spokes[0].copy()
    for i in range(4):
        a, b, s = normals[i], normals[(i+1) % 4], spokes[(i+1) % 4]
        c, t = a@b, np.cross(a, b)@s
        e = c*e+t*np.cross(s, e)+(1-c)*(s@e)*s
        check(abs(b@e) < 1e-11 and abs(e@e-1) < 1e-11, 'folded tangent')
    return atan2(float(np.cross(spokes[0], e)@normals[0]), float(spokes[0]@e))


def vertex_angles(points):
    defects = [tau]*6
    for f in faces():
        for i, a in enumerate(f):
            b, c = f[(i+1) % 3], f[(i+2) % 3]
            p, q = points[b]-points[a], points[c]-points[a]
            defects[a] -= acos(float(unit(p)@unit(q)))
    check(abs(sum(defects)-4*pi) < 1e-11, 'total defect')
    return [degrees(x) for x in defects]


def test():
    ring = [np.array(v, float) for v in [(1, 1, 1), (-1, 1, -1), (-1, -1, 1), (1, -1, -1)]]
    apices, layers, error = [], {}, 0.
    walks = visits()
    turns = list(phase_steps(walks))
    count = 0
    for k in (1, -1, 0):
        g = {(i, j): link(i, j, k) for i, j in product(range(9), repeat=2)}
        angles = [abs(v-direct(i, j, k)) for (i, j), v in g.items()]
        error = max(error, max(angles))
        for name, back, sign, t, target, _ in turns:
            if k != sign:
                continue
            p = walks[name][::-1] if back else walks[name]
            actual = loop(g, p[:t+1])
            # Once a frame agrees, every integer order is determined.
            error = max(error, *(abs(actual**m-target**m) for m in range(-8, 9)))
            count += 1
        if not k:
            continue
        beta = cmath.phase(loop(g, REF))
        h = height(beta)
        tip = np.array([0., 0., h])
        apices.append(tip)
        phase = folded(ring, tip)
        alt = height(beta, 1.25)
        error = max(error, abs(phase-beta), abs(defect(h)-beta), abs(defect(alt, 1.25)-beta))
        check(alt != h and defect(h, 0) >= 0 and defect(-h, 0) == defect(h, 0), 'height ambiguity')
        def compare(p):
            return abs(cmath.exp(1j*phase*winding(p))-loop(g, p))
        check([q for q in ORIENTED if compare(q) < 1e-10] == [REF, REF[::-1]], 'calibrated face')
        pairs = {}
        for name, p in dict(walks, near=[0, 1, 2, 0]).items():
            pairs[name] = [winding(p), degrees(winding(p)*phase), degrees(cmath.phase(loop(g, p)))]
            check(compare(p) > .01, 'extra walk unmasks the fitted tip')
        layers[str(k)] = dict(height=h, alternative_height=alt, target=degrees(beta),
                              folded=degrees(phase), predictions=pairs)
    check(count == 876 and error < 1e-10, 'cap registration')
    return dict(layers=layers, defects=vertex_angles(ring+apices), angular_orders=17,
                comparisons=count*17, max_error=error, direct_edges=3*81)
