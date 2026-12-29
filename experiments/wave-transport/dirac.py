"""Reduced free Dirac family. Units hbar=c=m=1, metric (+---).

This family tests a *local* inverse problem. Its currents are contributions
to the Dirac number current, not flux measurements in either optical or
acoustic runs. See spin_trials.py for an independent four-spinor calculation.
"""
from fractions import Fraction as Q
from collections import Counter
from itertools import product
from coordinates import check
from orders import spectrum, overlap


def currents(p, u, v):
    # E = 3, psi = exp(i(px-3t)) (u,0,0,v). Only y dependence remains.
    du, dv = 4*v-p*u, p*v-2*u
    rho, scalar, flow = u*u+v*v, u*u-v*v, 2*u*v
    electric, magnetic = du*v+u*dv, u*du+v*dv
    check(3*scalar+electric == rho and p*scalar+magnetic == flow,
          'time and x components of Gordon identity')
    check(rho*rho-flow*flow == scalar*scalar, 'causal number current')
    check(4*dv-p*du == -(8-p*p)*u and p*dv-2*du == -(8-p*p)*v,
          'transverse oscillator')
    return rho, scalar, flow, p*scalar, magnetic


def character():
    # An axis rotation has 2 copies each of spin +1/2 and -1/2
    # on a Dirac spinor. Its adjoint contributes the opposite weight.
    h = (1, 1, -1, -1)
    bil = Counter((a-b)//2 for a, b in product(h, repeat=2))
    # Independent check: scalar, pseudoscalar, vector, axial vector,
    # plus the antisymmetric pairs of the vector weights.
    vector = [0, 0, 1, -1]
    tensor = [a+b for i, a in enumerate(vector) for b in vector[i+1:]]
    check(bil == Counter([0, 0]+2*vector+tensor), 'bilinear character')
    pair = Counter()
    for a, b in product(bil, repeat=2):
        pair[a+b] += bil[a]*bil[b]
    _, goal = spectrum((1,)*4)
    rank = overlap(pair.items(), goal)
    check(sum(pair.values()) == 256 and rank == 214, 'matched real rotation weights')
    # Independent harmonic orders for the two bilinear copies. A zero
    # weight of multiplicity at least 64 is not the only restriction.
    def product_profile(u, v):
        out = Counter()
        for a, b in product(bil, repeat=2):
            out[u*a+v*b] += bil[a]*bil[b]
        return out
    fits = {k: overlap(product_profile(*k).items(), goal)
            for k in product(range(9), repeat=2)}
    # A larger absolute order than four sends the two single-order
    # contributions (32 copies per sign) outside the target.
    check(max(v for k, v in fits.items() if max(k) >= 5) <= 192 and
          max(fits.values()) == 232, 'unmatched multiplicities')
    return dict(bilinear=[bil[k] for k in range(-1, 2)],
                pair=[pair[k] for k in range(-2, 3)], max_rank=rank,
                best_rank_orders_0_to_8=max(fits.values()),
                best_orders=[list(k) for k in fits if fits[k] == max(fits.values())])


def audit():
    out = {}
    for p in [Q(1), Q(4, 3), Q(2)]:
        r = currents(p, Q(1), Q(1, 2))
        rho, s, j, convection, magnetization = r
        check((rho, s, j) == (Q(5, 4), Q(3, 4), 1) and
              4*magnetization == 4-3*p, 'central data')
        check(currents(-p, 1, Q(-1, 2)) == (rho, s, -j, -convection, -magnetization),
              'reversed axis')
        out[str(p)] = dict(T12=str(rho), S=str(s), Jx=str(j), Cx=str(convection),
                           Mx=str(magnetization), k2=str(8-p*p),
                           transverse_slope=str(2*magnetization),
                           verdict='opposed' if magnetization < 0 else
                                   'together' if magnetization > 0 else 'zero')
    for p, u, v in product(range(-2, 3), range(-6, 7), range(-6, 7)):
        currents(p, u, v)
        a, b = 4*v-p*u, p*v-2*u
        for co, sn in ((1, 0), (2, 3), (0, 1), (-1, 2)):
            plus = (u*co+a*sn)**2+(v*co+b*sn)**2
            minus = (u*co-a*sn)**2+(v*co-b*sn)**2
            check(plus-minus == 4*co*sn*(u*a+v*b), 'two transverse pickups')
    return dict(central=out, signed_comparisons=5*13**2*4, characters=character())
