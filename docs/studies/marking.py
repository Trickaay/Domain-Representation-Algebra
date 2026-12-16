"""Exact transcription checks. Coordinate columns in the C9 and C11 markings."""
import sympy as s
from sympy.matrices.normalforms import smith_normal_form

# G and R are carried by the v16 parent lattice recheck.
G = s.Matrix([[2, -6, 2, 0], [-6, 0, 0, 4], [2, 0, 2, 0], [0, 4, 0, -2]])
R = s.Matrix([[-1, 7, 3, 1], [0, 6, 0, 0], [1, -19, -6, -4], [0, 6, 3, -3]]) / 6
# C9 product marking and product form, E_plus then E_minus.
C = s.Matrix([[1, 1, 3, 3], [0, 0, 0, -1], [0, 1, 0, 3], [0, 0, 1, 1]])
GA = s.Matrix([[0, 0, 0, -1], [0, 0, 1, 0], [0, 1, 0, 0], [-1, 0, 0, 0]])
M = R*C
N = M.inv()


def smith(A):
    return [abs(int(v)) for v in smith_normal_form(A, domain=s.ZZ).diagonal()]


def audit():
    # Recover the v16 form by the separate C11 integral basis change.
    GT = s.Matrix([[0, 0, 6, 0], [0, 2, 4, -2], [6, 4, -10, 0], [0, -2, 0, 0]])
    D = s.Matrix([[-2, 0, -1, 0], [1, 1, 1, 1], [0, 1, 0, 0], [0, 0, 0, 1]])
    assert D.det() == 1 and D.T*GT*D == G and G.det() == 144
    assert 6*M == s.Matrix([[-1, 2, -2, 0], [0, 0, 0, -6],
                            [1, -5, -1, 0], [0, 3, -3, 0]])
    assert M.T*G*M == GA and M.det() == s.Rational(1, 12)
    assert N == GA.inv()*M.T*G and N.T*GA*N == G and N.det() == 12
    assert all(v.is_integer for v in N) and all(v.is_integer for v in G/2)
    assert (-M).det() == M.det() and (-M).T*G*(-M) == GA
    probe = next(i for i in range(4) if N[:, i] != -N[:, i])
    return dict(G=smith(G), half=smith(G/2), inverse=smith(N),
                inverse_matrix=[[int(v) for v in row] for row in N.tolist()],
                oriented_probe=probe+1, determinant=str(M.det()))
