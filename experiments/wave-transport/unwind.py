"""Query unwrapping on a closed route with a bound on angular travel.

The reference channel is sampled on demand. The base channel is provided
everywhere, and is independent of any common scalar phase. Bounds and data
are in turns. A phase observation may be either a Fraction or a float.
"""
from fractions import Fraction as F
from math import ceil, floor
from coordinates import check
from torus import lift

ERR = F(1,144)


def infer(n, bound, dose, take, parts=9, error=ERR):
    """Read only wrapped phases of F^dose. No path or winding labels enter."""
    check(1<=parts<=n and dose in (1,2) and bound>0 and error>=0,'input contract')
    edges=[i*n//parts for i in range(parts+1)]
    cache={i:take(i) for i in edges[:-1]}
    if None in cache.values():
        return None
    while True:
        arcs=[]
        for i,j in zip(edges,edges[1:]):
            d=cache[j%n]-cache[i]
            budget=dose*((j-i)*bound+2*error)
            lo,hi=ceil(-budget-d),floor(budget-d)
            if lo>hi:
                return None
            arcs.append([i,j,lo,hi])
        # The fractional differences telescope. Closure requires total
        # lift divisible by dose. Intervals here are outer bounds.
        low=-((-sum(a[2] for a in arcs))//dose)
        high=sum(a[3] for a in arcs)//dose
        if low>high:
            return None
        if low==high:
            return dict(winding=low,asked=sorted(cache),arcs=arcs)
        for k,(i,j,lo,hi) in enumerate(arcs):
            if lo<hi and i+1<j:
                m=(i+j)//2
                cache[m]=take(m)
                if cache[m] is None:
                    return None
                edges.insert(k+1,m)
                break
        else:
            return None


def phases(key):
    raw=lift(key)
    graph=[(F(x-y,18)+F(2*x+3*y,234),F(2*x+3*y,234)) for x,y in raw]
    yield 'saved',[(F(x,18),F(y,18)) for x,y in raw]
    yield 'graph',graph
    if key=='kag':
        edit=graph[:]
        edit[4]=tuple(t+F(1,234) for t in graph[4])
        yield 'edited',edit


def wrap(a):
    return (a+F(1,2))%1-F(1,2)


def nearest(data):
    return sum(wrap(b-a) for a,b in zip(data,data[1:]+data[:1]))


def admissible(n,b):
    # Largest universally safe gap for charge one.
    L=ceil((F(1,2)-2*ERR)/b)-1
    k=ceil(F(n,L))
    check(L*b+2*ERR<F(1,2) and b*(L+1)>=F(1,2) and (k-1)*L<n<=k*L,
          'strict phase budget')
    # Two paths differ by one invisible turn between the gap endpoints.
    g=L+1
    hidden=[]
    for side in (-1,1):
        z=[side*F(i,2*g) for i in range(g+1)]+[
           F(side,2)+F(i,2*(n-g)) for i in range(1,n-g+1)]
        check(max(abs(a-d) for a,d in zip(z,z[1:]))<=b,'adversary step')
        hidden.append(z)
    check(all((hidden[0][i]-hidden[1][i])%1==0 for i in [0,*range(g,n+1)]) and
          [z[-1] for z in hidden]==[0,1], 'same sparse observations')
    return dict(max_gap=L, fixed=k, blind_gap=g, blind_counts=[0,1])


def audit():
    out={}
    for key,b in [('tri',F(2,18)),('kag',F(1,18))]:
        n=len(lift(key))-1
        base=admissible(n,b)
        rows={}
        for route,pts in phases(key):
            ys=[y for _,y in pts]
            ds=[x-y for x,y in pts]
            check(max(abs(a-d) for a,d in zip(ys,ys[1:]))<=b and
                  max(abs(a-d) for a,d in zip(ds,ds[1:]))<=F(1,9),
                  'predeclared lift speed')
            check(nearest(ds[:-1])==-1 and ys[0]==0, 'base winding')
            r={}
            for dose in [1,2]:
                count=[]
                for order in [ys,ys[::-1]]:
                    for j in range(1+2*9):
                        obs=[((a+F(j,43)+(ERR if (i+j)%2 else -ERR)*int(j>0))*dose)%1
                             for i,a in enumerate(order[:-1])]
                        result=infer(n,b,dose,obs.__getitem__)
                        check(result is not None and result['winding']==order[-1]-order[0],
                              'certified arcs')
                        count.append(len(result['asked']))
                        if dose==1:
                            alt=infer(n,b,dose,obs.__getitem__,base['fixed'])
                            check(len(alt['asked'])==base['fixed'] and alt['winding']==result['winding'],
                                  'fixed schedule')
                plain=[(y*dose)%1 for y in ys[:-1]]
                clean=infer(n,b,dose,plain.__getitem__)
                r[str(dose)]=dict(winding=clean['winding'], asked=clean['asked'],
                         count=[min(count),max(count)], naive_charge=str(nearest(plain[::n//9])))
            if route=='saved':
                check(r['2']['naive_charge']=='-3' and r['1']['winding']==3 and
                      len(r['1']['asked'])==9, 'even charge alias')
            rows[route]=r
        check(infer(n,b,1,lambda _:None) is None, 'zero branch')
        check(infer(n,b,1,lambda i: F(i,2)%1) is None,'inconsistent bound')
        check(infer(n,b,2,lambda i:F(i,n)) is None,'nonintegral winding refused')
        out[key]=dict(bound=str(b), design=base, lifts=rows)
    return out

def lower(key, route, pts, b):
    """Two gaps each admitting a half-turn decrement conceal a full turn.

    Mandatory initial samples are the nine common marks. At queried visits
    the alternative has the same F^2 and at *all* visits the same base phase.
    The only prior on the unknown common phase is the forward speed bound.
    """
    n=len(pts)-1
    h=n//9
    target=pts[-1][1]
    minimum=2 if route=='saved' else 1
    witnesses=[]
    for reverse in [False,True]:
        series=pts[::-1] if reverse else pts
        y=[p[1] for p in series]
        unit=-1 if reverse else 1
        gaps=[]
        for j in range(9):
            u,v=j*h,(j+1)*h
            for cut in (range(u,v) if minimum==2 else [u]):
                a,c=next((a,c) for a,c in [(u,cut),(cut,v)]
                         if a<c and abs(y[c]-y[a]-unit*F(1,2))<=b*(c-a))
                check(u<=a<c<=v and not a<cut<c,'no measured interior point')
                gaps.append((a,c))
        # Test all pairs of exceptional blocks. Interpolating the two
        # increments in each missed gap and translating the rest gives
        # a continuous rival, with a common sign change on the middle arc.
        for i in range(9):
            for j in range(i+1,9):
                a,c=gaps[i*(h if minimum==2 else 1)]
                d,e=gaps[j*(h if minimum==2 else 1)]
                z=y[:]
                for k in range(n+1):
                    if a<k<c or d<k<e:
                        continue
                    z[k]-=unit*F(int(k>=c)+int(k>=e),2)
                    check((2*z[k]-2*y[k])%1==0,'same even phase')
                for l,r in [(a,c),(d,e)]:
                    for k in range(l+1,r):
                        z[k]=z[l]+(z[r]-z[l])*F(k-l,r-l)
                check(max(abs(s-t) for s,t in zip(z,z[1:]))<=b and
                      z[-1]-z[0]==unit*(target-1),'hidden decrement')
                witnesses.append([i,j])
    return dict(extra=8*minimum, total=9+8*minimum, witness_pairs=len(witnesses))


def verify():
    data=audit()
    for key,d in data.items():
        for route,pts in phases(key):
            rec=d['lifts'][route]
            rec['minimum_square']=lower(key,route,pts,F(d['bound']))
            count=rec['minimum_square']['total']
            check(rec['1']['count']==[9,9] and rec['2']['count']==[count,count],
                  'adaptive query count attains the bound')
    data['flag_counterexamples']=flag_test()
    data['disconnected']=disconnected()
    return data

def flag_test():
    # At one omitted marked sign, change the half phase on the two
    # incident arcs. Measurements elsewhere agree even with absolute sign.
    out=[]
    for key,b in [('tri',F(1,9)),('kag',F(1,18))]:
        for name,pts in phases(key):
            n=len(pts)-1
            gap=n//9
            q=[y for _,y in pts[::gap]]
            target=q[-1]-q[0]
            for blind in range(9):
                # Accumulate half steps and choose the start sign so
                # precisely the missing mark is different on the circle.
                z=[q[0]+F(int(blind==0),2)]
                for j in range(9):
                    z.append(z[-1]+q[j+1]-q[j]-F(int(j in ((blind-1)%9,blind)),2))
                check(all((z[i]-q[i])%1==F(int(i%9==blind),2) for i in range(10)) and
                      max(abs(a-c) for a,c in zip(z,z[1:]))<=b*gap and
                      z[-1]-z[0]==target-1,'missing marked sign')
                out.append((key,name,blind))
    return len(out)


def disconnected():
    """A raw carrier may be compared by a graph of relative signs."""
    from collections import Counter
    totals=Counter()
    for key,b in [('tri',F(1,9)),('kag',F(1,18))]:
        for name,pts in phases(key):
            stride=(len(pts)-1)//9
            q=[y for _,y in pts[::stride]]
            for mask in range(1,511):
                signs=[(mask>>(j%9))&1 for j in range(10)]
                cut=[a!=c for a,c in zip(signs,signs[1:])]
                z=[q[0]+F(signs[0],2)]
                for j in range(9):
                    z.append(z[-1]+q[j+1]-q[j]-F(int(cut[j]),2))
                check(sum(cut) in (2,4,6,8) and
                      all((z[i]-q[i])%1==F(signs[i],2) for i in range(10)) and
                      max(abs(a-c) for a,c in zip(z,z[1:]))<=b*stride and
                      q[-1]-q[0]-(z[-1]-z[0])==F(sum(cut),2),'disconnected signs')
                totals[str(sum(cut)//2)]+=1
    check(sum(totals.values())==2550,'all nontrivial cuts')
    return dict(totals)
