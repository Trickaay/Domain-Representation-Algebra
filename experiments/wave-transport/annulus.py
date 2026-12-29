"""Free Dirac ring. Exact data, finite sign budgets and standing controls.

The independent derivative and gamma-matrix experiments are in ring_trials.
"""
from fractions import Fraction as F
from itertools import product
from coordinates import check


def slope(r, n, e, pair):
    u, v = pair
    return n*u/r-(e+1)*v, (e-1)*u-(n+1)*v/r


def radial(n):
    r = F(1)
    u, v = F(1), F(1, 2)
    du, dv = slope(r, n, 3, (u, v))
    density, j = u*u+v*v, 2*u*v
    c = (n*u*u-(n+1)*v*v)/r
    m = -(u*du+v*dv)
    stress = u*dv-v*du
    hoop = (2*n+1)*u*v/r
    w = v*v/density
    dw = (2*v*dv*density-2*v*v*(u*du+v*dv))/density**2
    check(j == 1 and c+m == j and stress*j == density**2*dw and
          stress+hoop == 3*density-(u*u-v*v), 'circle balance')
    return dict(w=str(w), C=str(c), M=str(m), j_phi=str(j), j_r='0',
                P_r=str(stress), P_phi=str(hoop), dw=str(dw), density_slope=str(-2*m))


def margin():
    # The accompanying note bounds the third derivative of T12 by 13000
    # for angular indices 1 through 3. Sign loss at a bound is abstention.
    e = F(1, 512)
    errors = {d: F(13000, 6*d*d)+e*d for d in (64, 128, 256, 512, 1024)}
    best = min(errors, key=errors.get)
    check(best == 128 and errors[best] < F(1, 2) and
          [d for d in errors if errors[d] < F(1, 2)] == [128], 'dyadic design')
    # Crude bounds over the shorter interval. q=(u,v), ||q||_inf <=16/15.
    u0, v0, u1, v1 = F(14, 15), F(13, 30), F(16, 15), F(17, 30)
    low, high = F(127, 128), F(129, 128)
    check(u1*u1+v1*v1 < F(3, 2) and 2*u0*v0 > F(4, 5) and
          F(7, 2)*2*u1*v1/low < 5 and (F(1, 2)-F(5, 128))/high > F(9, 20),
          'signed momentum bound')
    w_gap = 2*F(1, 128)*F(4, 5)*F(9, 20)/F(3, 2)**2
    check(w_gap == F(1, 400) and w_gap > 2*F(1, 1000), 'resolved holonomy')
    return dict(choice='1/128', T12_error=str(e),
                bounds={str(d): str(k) for d, k in errors.items()}, w_gap=str(w_gap))


def audit():
    rows = [radial(n) for n in range(4)]
    check([a['P_r'] for a in rows] == ['5/2', '3/2', '1/2', '-1/2'] and
          [a['M'] for a in rows] == ['5/4', '1/2', '-1/4', '-1'] and
          all(a['w'] == '1/5' for a in rows), 'same spin ray and unequal stress')
    count = 0
    for nu, turn, n in product([F(0), F(1, 2), F(1)], [(1, 0), (0, 1), (-1, 0),
                            (0, -1), (F(3, 5), F(4, 5))], range(4)):
        c, s = [nu*x for x in turn]
        rho, flow, current, scalar = F(9, 4)+c, -2*s, 1+2*c, -F(1, 4)-c
        check(rho**2-flow**2-current**2-scalar**2 == 4*(1-nu**2), 'state sphere')
        check(4*s-6*s == flow and F(1, 2)-n-2*n*c+F(2*n+1, 2)*current ==
              1+c, 'interband split')
        count += 1
    return dict(rings=rows, guard=margin(), mixtures=count,
                beat='6', measured_pairs=0, pressure_law='no material interface')
