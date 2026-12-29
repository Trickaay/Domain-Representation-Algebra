"""Separation by C9 triangles. Exact comparison of the closest two labels."""
from functools import lru_cache
from itertools import combinations, product
from math import gcd
from caps import image, ORIENTED, P
from coordinates import check

SHAPES = sorted({tuple(sorted((a,b-a,9-b))) for _,a,b,_ in ORIENTED if b>a})
TYPES = [(0,0)]+[(k,m) for k in [1,-1] for m in range(-8,9) if m]
PAIRS = list(combinations(range(len(TYPES)),2))
ONE = (1,)+(0,)*8
S = 1<<122
UNIT = 10**14


def root():
    """Isolate t=2 cos(2pi/9), the unique root of t³−3t+1 in (3/2,2)."""
    a,b = 3*S//2,2*S
    while b-a>1:
        c = (a+b)//2
        if c**3-3*c*S**2+S**3>0:
            b = c
        else:
            a = c
    return a,b


def mul(x,y):
    a = [0]*9
    for i,u in enumerate(x):
        for j,v in enumerate(y):
            a[(i+j)%9] += u*v
    return tuple(a)


def bar(x):
    return x[:1]+x[:0:-1]


def rep(t,k,m):
    v = ONE
    for h in t:
        q = [400]+[0]*8
        q[h] = 81*k
        v = mul(v,q)
    r = ONE
    for _ in range(abs(m)):
        r = mul(r,v)
    return bar(r) if m<0 else r


def real(x):
    """Symmetric Laurent polynomial in zeta, in ascending powers of t."""
    check(x==bar(x), 'real sum')
    return x[0]-2*x[2]-x[3]+2*x[4],x[1]-x[4],x[2]-x[4]


def pmul(x,y):
    p = [0]*5
    for i,v in enumerate(x):
        for j,w in enumerate(y):
            p[i+j]+=v*w
    for i in [4,3]:
        p[i-2]+=3*p[i]
        p[i-3]-=p[i]
    return p[:3]


@lru_cache(None)
def enclosure(x):
    """Bound squared chord distance to one, multiplied by 10^14."""
    a = real(mul(x,bar(x)))
    t = real(tuple(u+v for u,v in zip(x,bar(x))))
    b = [4*y-z for y,z in zip(a,pmul(t,t))]
    lo,hi=ROOT
    def bounds(f):
        return [f[0]*S**2 + (hi if (f[1]>0)==s else lo)*S*f[1]+
                (hi if (f[2]>0)==s else lo)**2*f[2] for s in (False,True)]
    u,v=bounds(b)
    y,z=bounds(a)
    check(min(u,y)>0, 'positive separation')
    l,r=UNIT*u//z,(UNIT*v+y-1)//y
    check(0<r-l<=2, 'tight enclosure')
    return l,r


ROOT=root()


def path(t):
    return (0,t[0],t[0]+t[1],0)


def readings(t):
    return [pow(image(k,path(t)),m,P) for k,m in TYPES]


def family():
    table = []
    check(len(SHAPES)==7 and len(TYPES)==33, 'dimensions')
    for t in SHAPES:
        check(len(set(readings(t)))==33,'one loop pure')
        u = [rep(t,k,m) for k,m in TYPES]
        table.append([enclosure(mul(u[i],bar(u[j]))) for i,j in PAIRS])
    def closest(q):
        return min((max(table[j][i][0] for j in q),i) for i in range(len(PAIRS)))
    # The regular triangle attains the universal upper bound on a specific
    # pair of labels. All other triangles separate that pair less.
    i = PAIRS.index((TYPES.index((1,1)),TYPES.index((-1,-1))))
    opt = table[6][i]
    check(max(v[i][1] for v in table[:6])<opt[0], 'upper bound')
    winners = []
    for p in combinations(range(7),2):
        d,j = closest(p)
        if d==opt[0] and 6 in p:
            check(all(max(table[t][k][0] for t in p)>opt[1] or
                      k in [i,PAIRS.index((TYPES.index((1,-1)),TYPES.index((-1,1))))]
                      for k in range(len(PAIRS))), 'tie')
            winners.append(list(p))
        else:
            check(max(table[t][j][1] for t in p)<opt[0], 'inferior pair')
    check(winners==[[1,6],[2,6],[4,6],[5,6]], 'optimum')
    return dict(steps=[list(t) for t in SHAPES], unit=UNIT, optimal=winners,
                lower=[closest([j])[0] for j in range(7)], best=opt[0],
                critical=[list(TYPES[i0]) for i0 in PAIRS[i]])

def schedule(shapes,limit):
    menu = [w for w in product(range(-limit,limit+1),repeat=len(shapes))
            if sum(map(abs,w))<=limit]
    return sorted(menu,key=lambda w:(sum(map(abs,w)),w))


def mixed(shapes,limit,select=None):
    v = list(zip(*(readings(SHAPES[i]) for i in shapes)))
    menu = schedule(shapes,limit)
    orders = range(len(menu)) if select is None else select
    piv,chosen={},[]
    for j in orders:
        row=[]
        for h in v:
            c = 1
            for t,m in zip(h,menu[j]):
                c = c*pow(t,m,P)%P
            row.append(c)
        for k,x in enumerate(row):
            if x:
                if k in piv:
                    row[k:] = [(a-x*b)%P for a,b in zip(row[k:],piv[k])]
                else:
                    piv[k] = [y*pow(x,-1,P)%P for y in row[k:]]
                    chosen.append(j)
                    break
    return dict(samples=len(menu), rank_lower=len(piv), witnesses=chosen)


def audit():
    designs = [mixed([6,1],m) for m in [3,4]] + [mixed([3,4,5,6],2)]
    check([r['rank_lower'] for r in designs]==[25,33,33], 'mixture tests')
    return dict(single=family(), mixed=designs)
