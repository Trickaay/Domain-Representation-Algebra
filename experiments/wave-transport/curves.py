"""Check the arithmetic used to specialize the conditional target theorem.

The mathematical use of these identities requires the theorems cited in the paper.
The input is algebraic. No floating-point j-value or numerical isogeny test occurs.
"""
from fractions import Fraction as F
from itertools import product
from math import isqrt
from coordinates import check


def arithmetic():
    b, c = 140721, 46875
    delta = b*b-4*32*c
    check(delta == 19796399841 and 140699**2 < delta < 140700**2, 'quadratic field')
    s, t = -F(b, 32), F(c, 32)  # r^2 = s*r-t

    def mul(u, v):
        a0, a1 = u
        b0, b1 = v
        return a0*b0-a1*b1*t, a0*b1+a1*b0+a1*b1*s

    def divide(x, y):
        a, d = y
        norm = a*a+a*d*s+d*d*t
        return mul(x, ((a+d*s)/norm, -d/norm))

    def poly(*coefficients):
        p, q = F(0), F(0)
        for f in coefficients:
            p, q = f-t*q, p+s*q
        return p, q

    sig = divide(poly(6, 80, 180, 216, 54), poly(27, 0, 0, 0))
    u = poly(1, 8, 30, 36, 9)
    v = poly(1, 3)
    pi = divide(mul(mul(u, u), u),
                mul(poly(27, 0, 0, 0, 0, 0, 0), mul(mul(v, v), mul(v, poly(3, 1)))))
    d0, d1 = (a-4*x for a, x in zip(mul(sig, sig), pi))
    x, y = d0-b*d1/64, d1/64
    check(x < 0 < y and x*x > y*y*delta, 'non-real conjugate roots')
    tr = 1728*(2*sig[0]+s*sig[1])
    check(tr == F(-6415979482039433708, 3814697265625) and tr.denominator > 1,
          'trace of unnormalized sum')
    p, r = 131, 77
    check(all(p % i for i in range(2, isqrt(p)+1)) and
          (32*r*r+b*r+c) % p == 0 and (64*r+b) % p, 'simple place')
    a = 2*(3*r**4+40*r**3+90*r*r+108*r+27)*pow(27*r**3, -1, p) % p
    d = (r**4+8*r**3+30*r*r+36*r+9)**3*pow(27*r**6*(r+3)**3*(3*r+1), -1, p) % p
    roots = [i for i in range(p) if (i*i-a*i+d) % p == 0]
    check([a, d] == [15, 53] and roots == [67, 79], 'two simple roots')
    table = []
    for j in roots:
        z = -j*pow(j-1, -1, p)
        alpha, beta = 3*z % p, 2*z % p
        check((4*alpha**3+27*beta**2) % p, 'good reduction')
        n = 1+sum((v*v-w**3-alpha*w-beta) % p == 0 for w, v in product(range(p), repeat=2))
        table.append([alpha, beta, n, p+1-n])
    check(table == [[122, 125, 138, -6], [2, 45, 132, 0]], 'point counts')
    # Traces differing only in sign are insufficient. Include the actual twist.
    other = 1+sum((v*v-w**3-95*w-83) % p == 0 for w, v in product(range(p), repeat=2))
    check(other == 126 and (132-other)**2-2*p == table[0][-1]**2-2*p, 'degree two control')
    def coords(a, d):
        return list(map(str, [a, d]))

    return dict(discriminant=delta, normalized_discriminant=coords(x, y),
                j_real=coords(864*(sig[0]-b*sig[1]/64), 864*sig[1]/64),
                j_imag_sq=coords(-864**2*x, -864**2*y),
                j_sum_trace=str(tr), place=[p, r], roots=roots, curves=table,
                control_trace_at_degree_two=36-2*p)
