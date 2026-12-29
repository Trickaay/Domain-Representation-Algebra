"""Exact controls for the rotating background and the two-tone readout."""
from math import factorial, prod
from itertools import product
from coordinates import check, eye

TRIPLES=[(1,2,3),(1,4,5),(1,7,6),(2,4,6),(2,5,7),(3,4,7),(3,6,5)]


def plus(a,b):
    return [x+y for x,y in zip(a,b)]


def cross(a,b):
    out=[0]*8
    for i,j,k in TRIPLES:
        for _ in range(3):
            out[k]+=a[i]*b[j]-a[j]*b[i]
            i,j,k=j,k,i
    return out


def d(a,flip=False):
    out=[0]*8
    for q in [(1,2,3),(4,6,5) if flip else (4,-6,5)]:
        for i,j in zip(q,q[1:]+q[:1]):
            s=1 if i*j>0 else -1
            out[abs(i)]+=s*a[abs(j)]
            out[abs(j)]-=s*a[abs(i)]
    return out


def rotor():
    b=eye(8)
    for a in b:
        check(d(d(d(a)))==[-3*x for x in d(a)],'two planes')
    defects = [sum(d(cross(x,y),flip)!=plus(cross(d(x,flip),y),cross(x,d(y,flip)))
                   for x,y in product(b,repeat=2)) for flip in [False,True]]
    check(defects[0]==0 and defects[1]>0,'orientation of second plane')
    # P, the image of d, is spanned by the following four orthogonal rows.
    # Its cross products land in the kernel. Cross with a unit vector a
    # squares to -1 on its orthogonal complement, by polarization below.
    p=[[0,1,-1,0,0,0,0,0],[0,-1,-1,2,0,0,0,0],
       [0,0,0,0,1,0,1,0],[0,0,0,0,-1,2,1,0]]
    def dot(a,b):
        return sum(x*y for x,y in zip(a,b))
    for u,v in product(p,repeat=2):
        check((u==v or not dot(u,v)) and not any(d(cross(u,v)))
              and d(d(u))==[-3*x for x in u],'rotating plane')
    for i,j,k in product(range(1,8),repeat=3):
        a,b0,c=b[i],b[j],b[k]
        check(plus(cross(a,cross(b0,c)),cross(b0,cross(a,c)))==
              [dot(a,c)*y+dot(b0,c)*x-2*dot(a,b0)*z for x,y,z in zip(a,b0,c)],
              'polarized norm')
    return dict(derivation_failures=defects, skew_cube=8, cross_tests=343)


def cubic():
    """One possible calibration to split sign-degenerate cubic terms."""
    pts=[(x,d-x) for d in range(4) for x in range(d+1)]
    def falling(x,n):
        return prod(x-i for i in range(n))
    mat=[[falling(a,u)*falling(b,v) for u,v in pts] for a,b in pts]
    check(all(mat[i][j]==0 for i in range(10) for j in range(i+1,10)), 'triangular')
    determinant=prod(mat[i][i] for i in range(10))
    check(determinant==prod(factorial(x)*factorial(y) for x,y in pts), 'diagonal')
    check(determinant==576,'unisolvent two-variable design')
    for a,b in product([-1,1],repeat=2):
        check(a**3==a and a*b**2==a,'sign alone')
    # A fourth-degree term is unseen by all ten rows.
    check(all(a*(a-1)*(a-2)*(a-3)==0 for a,b in pts),'beyond cubic')
    return dict(points=list(map(list,pts)), abs_det=int(determinant), unseen_at_four=24)


def audit():
    return dict(rotor=rotor(), signed=cubic())
