"""A coherent two-phase realization of the two archived lifted walks.

X,Y are measured relative to the beginning of the walk. Angles are
2 pi X / 18 for the return branch and 2 pi Y / 18 for the forward one.
The fixed launch phase of each branch may be arbitrary.
"""
from collections import Counter
import csv
from fractions import Fraction as F
from itertools import combinations,product
from functools import lru_cache
from coordinates import HERE,check
from paths import MOTIFS, P, ROOT9
from depth import strengths

FULL = [(u-v,u+v-8) for u,v in product(range(9), repeat=2)]
PLAIN = list(product(range(-4,5),repeat=2))
Z = (-pow(ROOT9,5,P))%P


def data():
    rows = {k:[] for k in MOTIFS}
    with (HERE/'inputs/routes.csv').open(encoding='ascii') as f:
        for row in csv.DictReader(f):
            rows[row['route']].append(tuple(int(row[j]) for j in
                  ['liftX','liftY','row','column','wrapX','wrapY','phaseClass']))
    return rows


def lift(key):
    rows=data()[key]
    x0,y0=rows[0][:2]
    return [(x-x0,y-y0) for x,y,*_ in rows]


def curve(key):
    rows=data()[key]
    xy=lift(key)
    n=len(xy)-1
    check(xy[-1]==(36,54),'two by three winding')
    h=[2*y-3*x for x,y in xy]
    s=[2*x+3*y for x,y in xy]
    check(max(h)-min(h)==8 and all(b>a for a,b in zip(s,s[1:])),'isotopy strip')
    check(s[-1]==234 and h[0]==h[-1]==0,'longitudinal advance')
    check(len({(x%18,y%18) for x,y in xy[:-1]})==n,'primitive grid')
    for x,y,u,v,a,b,m in rows:
        check((18*a+2*(u-4)+x%2,18*b+2*(v-4)+y%2)==(x,y),'unwrap')
    address=len({(u,v) for x,y,u,v,*_ in rows[:-1]})
    phases=len({(x-y)%18 for x,y in xy[:-1]})
    stations=len({r[-1] for r in rows[:-1]})
    return dict(edges=n, strip=[min(h),max(h)], jump=min(b-a for a,b in zip(s,s[1:])),
                unwrapped=[2,3], relative=-1, coarse=address, angle=min(17,phases),
                stations=stations)


def columns(xy,band=FULL):
    return [[pow(Z,x*m+y*n,P) for m,n in band] for x,y in xy]


def select(matrix,mod=P):
    piv,idx={},[]
    for j,r in enumerate(matrix):
        t=r[:]
        for i,x in enumerate(t):
            if x%mod:
                if i in piv:
                    t[i:]=[(a-x*b)%mod for a,b in zip(t[i:],piv[i])]
                else:
                    piv[i]=[a*pow(x,-1,mod)%mod for a in t[i:]]
                    idx.append(j)
                    break
    return idx


def rank_case(key,p):
    b=[t for t,z in zip(FULL,strengths(p)) if z]
    m=columns(lift(key)[:-1],b)
    return len(select(m))


def classes(band):
    return [[(a,b) for a,b in band if (2*a+3*b)%9==j] for j in range(9)]


def exact_det(steps, group):
    """All 9 by 9 minors in Z[X]/Phi_18(X). No division.

    Each tuple represents a polynomial in zeta_18, keeping all 18
    powers until the final reduction. Expand in the newest column.
    """
    minors={():[1]+[0]*17}
    for j,(a,b) in enumerate(group):
        dst={}
        exps=[(a*x+b*y)%18 for x,y in steps]
        for key in combinations(range(len(steps)),j+1):
            z=[0]*18
            for i,k in enumerate(key):
                old=minors[key[:i]+key[i+1:]]
                t=exps[k]
                w=old[-t:]+old[:-t]
                z=[x+y for x,y in zip(z,w)] if (i+j)%2==0 else [x-y for x,y in zip(z,w)]
            dst[key]=z
        minors=dst
    for idx,z in minors.items():
        for i in range(17,5,-1):
            z[i-3]+=z[i]
            z[i-6]-=z[i]
        yield idx,z[:6]


@lru_cache(None)
def minors(plain=False):
    steps = lift('kag')[:11]
    groups = classes(PLAIN if plain else FULL)
    check(all(len(v)==9 for v in groups),'nine transforms')
    failures={}
    count=0
    for j,group in enumerate(groups):
        for idx,det in exact_det(steps,group):
            count+=1
            if any(det):
                continue
            omit=tuple(i for i in range(11) if i not in idx)
            low=len(select(columns([steps[i] for i in idx],group)))
            check(low==8,'one-dimensional loss')
            failures.setdefault(omit,[]).append(j)
    check(count==495 and ((not failures) if plain else
          (sorted(failures)==[(0,5),(0,10),(2,6),(5,10)] and
           all(len(x)==2 for x in failures.values()))),'deletions')
    return dict(full=55-len(failures), count=count,
                failures=[dict(removed=list(k),blocks=v) for k,v in sorted(failures.items())])


def recovery():
    pts=[xy for i,xy in enumerate(lift('kag')[:-1]) if i%11 not in (0,1)]
    a=columns(pts)
    check(len(a)==len(select(a))==81 and pow(Z,2,P)==ROOT9 and pow(Z,9,P)==P-1 and
          (Z**6-Z**3+1)%P==0,'square Kagome certificate')
    return a


def rival(edited):
    points=[]
    for j,(x,y) in enumerate(lift('kag')):
        v=2*x+3*y+int(edited and j==4)
        points.append((v+13*(x-y),v))
    check(points[-1]==(0,234) and all(t[1]>s[1] for s,t in zip(points,points[1:])),
          'graph of an unknot')
    return points


def rival_ranks():
    # The unedited first coordinate has only eight values. There are
    # nine columns with zero second exponent. This proves rank <=80.
    check(len({x for x,y in rival(False)})==8 and sum(y==0 for x,y in FULL)==9,
          'unknot kernel')
    m=937
    check(all(m%k for k in range(2,31)) and pow(3,234,m)==1 and
          all(pow(3,234//d,m)!=1 for d in [2,3,13]),'primitive 234th root')
    ranks=[len(select([[pow(3,x*a+y*b,m) for a,b in FULL]
                       for x,y in rival(edit)[:-1]],m)) for edit in [False,True]]
    check(ranks==[80,81],'one fibre move')
    return ranks


def audit():
    tri,kag=curve('tri'),curve('kag')
    check((tri['coarse'],kag['coarse'],tri['angle'],kag['angle'])==(45,54,9,17),'address loss')
    powers=[rank_case('kag',p) for p in [F(12,25),F(3,4),F(1,2)]]
    check(powers==[81,77,73] and rank_case('tri',F(12,25))==45,'calibrated rank')
    rates=Counter(2*a+3*b for a,b in FULL)
    check(len(rates)==49 and rates[0]==1 and len({2*a+3*b for a,b in PLAIN})==39,
          'straightening')
    check(sum(a+b==0 for a,b in FULL)==9,'common phase projection')
    return dict(triangle=tri, kagome=kag, straight=len(rates), charges=9, visible=9,
                split=powers, rivals=rival_ranks(), degree_eight=minors(), plain=minors(True), rows=len(recovery()))
