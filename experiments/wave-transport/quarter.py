"""Quarter turns of a reference arm, and C9 sampling of even charges.

This section models explicit *two-input* readings. A second reading law
adds an arbitrary calibrated even-frequency response to the linear fringe.
It is independent of the free Dirac dynamics.
"""
from itertools import product
from coordinates import check

EVEN=tuple(range(-8,9,2))
ORDERS=tuple(sorted((*EVEN,-1,1)))


def mult(u,v):
    a,b=u
    c,d=v
    return a*c-b*d,a*d+b*c


def terms(a,b):
    """Real and imaginary parts of each mixed bilinear in the planar sector."""
    z=lambda u,v:mult((u[0],-u[1]),v)
    f,g,h,k=[z(x,y) for x in a for y in b]
    plus=lambda u,v:tuple(i+j for i,j in zip(u,v))
    minus=lambda u,v:tuple(i-j for i,j in zip(u,v))
    return [minus(f,k),plus(f,k),plus(g,h),mult((0,1),minus(g,h))]


def point(a):
    (u,v),(x,y)=a
    l=u*u+v*v
    r=x*x+y*y
    return [l-r,l+r,2*(u*x+v*y),-2*(u*y-v*x)]


def read4(a,b):
    def add(g):
        return [tuple(u+v for u,v in zip(x,mult(y,g))) for x,y in zip(a,b)]
    return zip(*(point(add(g)) for g in [(1,0),(0,1),(-1,0),(0,-1)]))


def power(a):
    return sum(x*x for x in a)


def audit():
    values=list(product(range(-1,2),repeat=2))
    states=list(product(values,repeat=2))
    tests,diagonal_blind,zero=0,0,0
    for a in states:
        u,v=a
        neg=lambda z:(-z[0],-z[1])
        s,t,x,y=point(a)
        check(point([neg(u),neg(v)])==[s,t,x,y] and
              point([u,neg(v)])==[s,t,-x,-y],'two different sign tests')
        for b in states:
            links=terms(a,b)
            obs=list(read4(a,b))
            check(links==[((w-y)//4,(z-x)//4) for w,x,y,z in obs] and
                  all(w-y==4*r and z-x==4*i for (w,x,y,z),(r,i) in zip(obs,links)),
                  'quarter inversion')
            check(sum(map(power,links))==2*t*point(b)[1],'off-diagonal completeness')
            if not t*point(b)[1]:
                zero+=1
            elif not any(map(power,links[:2])):
                diagonal_blind+=1
                check(any(map(power,links[2:])), 'the other pair remains')
            tests+=1
    check((tests,zero,diagonal_blind)==(6561,161,128),'pair counts')
    bins={}
    for size in [3,4,9]:
        bins[str(size)]={str(j):[n for n in ORDERS if n%size==j] for j in range(size)}
    check([len(set(n%k for n in EVEN)) for k in [4,9]]==[2,9] and
          bins['9']['1']==[-8,1] and bins['9']['8']==[-1,8],'clock alias')
    # Coordinates are Re c1, Im c1. Subtract the extrapolated C9
    # interpolant containing the colliding +/-8 columns and divide by 2.
    odd=[(-1,-1),(-2,0),(-1,1)]
    determinants=[odd[i][0]*odd[j][1]-odd[j][0]*odd[i][1]
                  for i in range(3) for j in range(i+1,3)]
    check(determinants==[-2,-2,-2], 'two extras')
    return dict(clock=clock(),orders=list(ORDERS), bins=bins, determinants=determinants,
                pairs=tests, zeros=zero, rescued=diagonal_blind,
                quarter_even_rank=len({x%4 for x in EVEN}),
                c9_even_rank=len({x%9 for x in EVEN}),
                augmented_rank=len(ORDERS), ideal_link_count=8)


def clock():
    # Half-sign flag s, one independent quarter bit a. The address belongs
    # to a calibrated common phase action with the same reference phase.
    phases={}
    for j,a,s in product(range(9),range(2),range(2)):
        u=(4*j+9*a+18*s)%36
        check((7*u%9,u%2,(u//2)%2)==(j,a,s),'quarter address')
        phases[u]=[j,a,s]
    check(len(phases)==36 and all(v[1]==0 for r,v in phases.items() if r%2==0),
          'signed clock')
    for j,n in product(range(9),range(-72,73)):
        w,k=divmod(n,4)
        a,s=k%2,k//2
        check(phases[(4*j+9*n)%36]==[j,a,s] and n==4*w+2*s+a,
              'negative turn carry')
    return dict(addresses=[phases[i] for i in range(36)],signed_positions=18,
                new_positions=36,forward=[0,1,2,3,0],backward=[0,3,2,1,0],
                cases=9*145)
