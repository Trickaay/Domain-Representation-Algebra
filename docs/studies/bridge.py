"""Exact cross-representation experiment on the six-cycle, independent of TVA quartics."""
from itertools import combinations
from math import gcd
import sympy as sp


def learn(S, J, initial, first, second):
    """Assume a one-dimensional real shift law. Two signed readings fix its scale and sign."""
    if not first:
        raise ValueError("A zero mark does not fix the sign.")
    sign = sp.Rational(second, first)
    if sign**6 != 1:
        raise ValueError("Inconsistent return after six shifts.")
    U = sp.Matrix.hstack(*(S**j*initial for j in range(6)))
    if U.rank() != 6:
        raise ValueError("The probe orbit does not span the faces.")
    h = sp.Matrix([[first*sign**j for j in range(6)]])*U.inv()
    return J.col_join(h), sp.diag(S, sign)


def run():
    I = sp.eye(6)
    S = I[:, 1:].row_join(I[:, :1]).T
    J = I+S
    u = I[:, 0]
    actual = sp.Matrix([[1, -1, 1, -1, 1, -1]])
    full = J.col_join(actual)
    M, G = learn(S, J, u, (actual*u)[0], (actual*S*u)[0])
    wrong, _ = learn(S, J, u, 1, 1)
    assert M == full and M*S == G*M and wrong.rank() == 5
    assert all(M*S**k*u == G**k*full*u for k in range(2, 13))
    assert M*(2*I-S-S**5) == (2*sp.eye(7)-G-G**5)*M
    assert M*(3*I+2*S-S**3) == (3*sp.eye(7)+2*G-G**3)*M
    # Independently inspect all maximal minors. No division by 2 in this encoding.
    minors = [int(M[list(rows), :].det()) for rows in combinations(range(7), 6)]
    assert gcd(*minors) == 6
    local = J.col_join(u.T)
    assert abs(local[:5, :].col_join(u.T).det()) == 1
    ranks = {}
    for p in (2, 3, 5, 7, 11, 13, 17):
        fp = sp.GF(p)
        rank = lambda A: int(sp.polys.matrices.DomainMatrix.from_Matrix(A).convert_to(fp).rank())
        ranks[str(p)] = [rank(J), rank(M), rank(local)]
        assert ranks[str(p)] == [5, 5 if 6 % p == 0 else 6, 6]
    return dict(first_two=[1, -1], recovered=[int(v) for v in M[-1, :]],
                wrong_sign_rank=int(wrong.rank()), rank=int(M.rank()),
                maximal_minors=minors, modular_ranks=ranks)
