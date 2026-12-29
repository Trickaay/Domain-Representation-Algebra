"""A rational-disc certificate for one nome of the chosen elliptic pair.

Use only integer and Fraction operations for the input box and inequalities.
The analytic theorems, complex uniformization and the frame interpretation
are stated separately in the paper. No pairing is inferred from instruments.
"""
from fractions import Fraction as F
from coordinates import check
from curves import arithmetic

UNIT = 10**30
J = (748085713262298220398551333869374, 703660333560731454562959223937480)
Q = (28437388917395273074811130, -1088388655572274915633073968)
N = 33


def mul(a, b):
    return a[0]*b[0]-a[1]*b[1], a[0]*b[1]+a[1]*b[0]


def norm(a):
    return a[0]**2 + a[1]**2


def neg(a, b, delta):
    # a + b sqrt(delta) < 0, with no subtraction of close approximations
    if b == 0:
        return a < 0
    if b > 0:
        return a < 0 and a*a > b*b*delta
    return a <= 0 or a*a < b*b*delta


def enclose(rec):
    for name, i, exponent in [('j_real', 0, 1), ('j_imag_sq', 1, 2)]:
        a, b = map(F, rec[name])
        low, high = (F(J[i]+k, UNIT)**exponent for k in (0, 1))
        check(neg(low-a, -b, rec['discriminant']) and neg(a-high, b, rec['discriminant']),
              'algebraic bound on '+name)
    check(norm(J) < (1100*UNIT)**2 and 0 < norm(Q) < (UNIT//900)**2, 'centres')


def sigma(n, d):
    return sum(k**d for k in range(1, n+1) if n % k == 0)


def times(a, b):
    return [sum(a[j]*b[i-j] for j in range(i+1)) for i in range(N+1)]


def coefficients():
    u = [1] + [240*sigma(i, 3) for i in range(1, N+1)]
    v = [1] + [-504*sigma(i, 5) for i in range(1, N+1)]
    a, b = times(u, times(u, u)), times(v, v)
    delta = [(x-y)//1728 for x, y in zip(a, b, strict=True)]
    check(all(1728*d == x-y for d, x, y in zip(delta, a, b, strict=True)), 'Delta divisibility')
    check(delta[:5] == [0, 1, -24, 252, -1472], 'q convention')
    return [(x*UNIT-J[0]*d, -J[1]*d) for x, d in zip(a, delta, strict=True)]


def horner(poly):
    """P(q0) with P coefficients represented by UNIT times their actual value."""
    s = (0, 0)
    den = 1
    for u, v in reversed(poly):
        a, b = mul(s, Q)
        s = a+u*den, b+v*den
        den *= UNIT
    return norm(s), den**2


def audit():
    enclose(arithmetic())
    poly = coefficients()
    err, den = horner(poly)
    gradient, gden = horner([(i*a, i*b) for i, (a, b) in enumerate(poly) if i])
    check(err*10**54 < 4*den and gradient > 1000**2*gden, 'linear approximation')
    # E_k bounds use consecutive term ratio <= 2^k/100 in sum n^k/100^n.
    check(1+F(240, 100-16) < 4 and 1+F(504, 100-64) == 15, 'Eisenstein bounds')
    delta = F(4**3+15**2, 1728)
    top = 300
    check(delta < 1 and 4**3+1100*delta < top, 'bound on analytic function')
    r = F(1, 10**28)
    check(r < F(1, 10**3) and F(1, 900)+r < F(1, 800), 'inner radius')
    tail = top*F(1, 8)**(N+1)/(1-F(1, 8))
    check(F(1, 900)+F(1, 200) < F(7, 1000) and top/(1-F(7, 10)) == 1000,
          'polynomial bound near q0')
    bend = 1000*(200*r)**2/(1-200*r)
    check(tail < F(1, 10**28) and bend < F(1, 10**48), 'Cauchy remainders')
    total = F(2, 10**27) + 2*delta/UNIT + tail + bend
    check(total < F(3, 10**27) < 1000*r and norm(Q) > (UNIT*r)**2, 'Rouche inequality')
    return dict(unit=UNIT, j_numerator=J, q_numerator=Q, radius='1e-28', degree=N,
                upper='3e-27', linear_lower='1e-25', empirical_pairs=0)
