"""Exact local transport and a synthetic marked-orbit control."""
from math import lcm
import sympy as sp

x, z = sp.symbols("x z")
# phi(m)^2/m >= 1/2, by the product over prime powers.
orders = [m for m in range(1, 2*24**2 + 1) if sp.totient(m) <= 24]
cycles = {m: sp.Poly(sp.cyclotomic_poly(m, z), z) for m in orders}


def companion(coeff):
    assert coeff[0] == 1
    n = len(coeff)-1
    return sp.Matrix(n, n, lambda i, j: -coeff[n-i] if j == n-1 else int(i == j+1))


def ratio_test(Q, T):
    """Return integer factors of the ratio polynomial supported on roots of unity."""
    poly = sp.Poly(sp.resultant(Q, T.subs(x, z*x), x), z)
    assert poly.degree() == 24 and poly.TC() != 0
    left = poly
    hits = {}
    for m, c in cycles.items():
        while left.rem(c).is_zero:
            left = left.exquo(c)
            hits[m] = hits.get(m, 0) + 1
    return hits, [int(c) for c in poly.all_coeffs()]


def hom(A, B):
    """Basis for B M = M A. The vectorization stacks rows."""
    k = sp.kronecker_product(B, sp.eye(A.rows)) - sp.kronecker_product(sp.eye(B.rows), A.T)
    maps = [v.reshape(B.rows, A.rows) for v in k.nullspace()]
    assert all(B*M == M*A for M in maps)
    return maps


def solve(row):
    p = row["p"]
    a, b = row["E"]
    A = companion(row["Q"])
    B = sp.diag(sp.kronecker_product(companion([1, -a, p]),
                                     companion([1, -b, p])), p, p)
    Q, T = (M.charpoly(x).as_expr() for M in (A, B))
    assert Q == sp.Poly.from_list(row["Q"], x).as_expr()
    assert sp.expand(T - sp.Poly.from_list(row["R"], x).as_expr()*(x-p)**2) == 0
    assert sp.discriminant(Q, x) and a*a != 4*p and b*b != 4*p
    hits, coefficients = ratio_test(Q, T)
    f = lcm(1, *hits)
    basis = hom(A**f, B**f)
    # Diagonalizable operators. Each matching eigenpair contributes one dimension.
    assert len(basis) == sum(int(sp.totient(m))*k for m, k in hits.items())
    # Independent zero test via gcd of characteristic polynomials at this power.
    common = sp.gcd((A**f).charpoly(x).as_expr(), (B**f).charpoly(x).as_expr())
    bound = int(sp.degree(common, x))
    witness = max(basis, key=lambda M: M.rank(), default=sp.zeros(6, 4))
    for n in range(1, 10):
        if witness.rank() == bound:
            break
        candidate = sum((n**(i*i)*M for i, M in enumerate(basis)), sp.zeros(6, 4))
        if candidate.rank() > witness.rank():
            witness = candidate
    assert witness.rank() == bound and B**f*witness == witness*A**f
    return dict(p=p, coefficients=coefficients, cyclotomic={str(m): k for m,k in hits.items()},
                exponent=f, hom_dimension=len(basis), max_rank=bound,
                witness=[[str(e) for e in r] for r in witness.tolist()] if bound else None)


def orbit(F, v):
    return sp.Matrix.hstack(*(F**j*v for j in range(F.rows)))


def marked_control(coeff):
    A = companion(coeff)
    H = sp.Matrix([[1, 1, 0, 0], [0, 1, -1, 0], [0, 0, 1, 2], [0, 0, 0, 1]])
    B = H*A*H.inv()
    u = sp.eye(4)[:, 0]
    v = H*u
    # Knowing A, B and u -> v suffices when the source orbit spans.
    M = orbit(B, v)*orbit(A, u).inv()
    assert M == H and M*A == B*M
    assert M*(2*A**2-A+sp.eye(4)) == (2*B**2-B+sp.eye(4))*M
    assert all(M*A**i*u == B**i*v for i in range(4, 13))
    assert M*A**4*u != (B+sp.eye(4))*(B**3*v)
    # A different, diagonal operator has a noncyclic, nonzero mark.
    J = sp.diag(1, 2, 3, 4)
    assert orbit(J, u).rank() == 1 and sp.diag(1, 2, 1, 1)*u == u
    # Synthetic ratio of order 5, invisible over powers 1 to 4.
    C = companion([1, 1, 1, 1, 1])
    assert ratio_test(C.charpoly(x).as_expr(), (x-1)**6)[0] == {5: 6}
    assert all(not hom(C**f, sp.eye(6)) for f in range(1, 5))
    assert len(hom(C**5, sp.eye(6))) == 24
    return dict(unmarked_dimension=len(hom(A, B)), marked_rank=int(M.rank()),
                orbit_checks=[4, 12], wrong_continuation_rejected=True,
                noncyclic_rank=1, delayed_match_order=5,
                recovered=[[int(v) for v in r] for r in M.tolist()])


def run(rows):
    return dict(orders_tested=len(orders), control=marked_control(rows[0]["Q"]),
                local=[solve(row) for row in rows])
