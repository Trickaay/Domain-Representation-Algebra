"""Produce and check the independent modular certificate in Six.lean.

Each row of the right inverse is one base-11 integer, least significant
digit first. The design matrix itself is generated from the six planes.
"""
from axes import sparse_six
from coordinates import check, HERE


def certificate():
    # Select independent rows in acquisition order modulo 11.
    table = {}
    chosen = []
    rows = list(sparse_six())
    for i, row in enumerate(rows):
        v = [x % 11 for x in row]
        for j in range(81):
            if v[j]:
                if j not in table:
                    table[j] = [(x*pow(v[j], -1, 11)) % 11 for x in v]
                    chosen.append(i)
                    break
                v = [(x-v[j]*y) % 11 for x, y in zip(v, table[j], strict=True)]
    check(len(chosen) == 81 and len(rows) == 96, 'spatial minor')
    mat = [rows[q]+[int(j == i) for j in range(81)] for i, q in enumerate(chosen)]
    for i in range(81):
        k = next(j for j in range(i, 81) if mat[j][i] % 11)
        mat[i], mat[k] = mat[k], mat[i]
        u = pow(mat[i][i], -1, 11)
        mat[i] = [(x*u) % 11 for x in mat[i]]
        for j in range(81):
            if j != i and mat[j][i]:
                mat[j] = [(x-mat[j][i]*y) % 11 for x, y in zip(mat[j], mat[i], strict=True)]
    encoded = [sum(x*11**j for j, x in enumerate(row[81:])) for row in mat]
    for i in range(81):
        for j in range(81):
            entry = sum(a*(b//(11**j) % 11) for a, b in zip(rows[chosen[i]], encoded))
            check(entry % 11 == int(i == j), 'right inverse')
    return chosen, encoded


def fragment():
    take, code = certificate()
    return (str(take).replace(' ', '')+'\n\ndef digits : List Nat :=\n  ['+
            ',\n   '.join(str(t) for t in code)+']')


def audit():
    check(fragment() in (HERE/'proofs/Six.lean').read_text('utf8'), 'modular certificate')
    return dict(prime=11, minor=81, candidates=96)
