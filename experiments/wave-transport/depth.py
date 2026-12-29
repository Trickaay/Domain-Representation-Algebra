"""The fourth coordinate of the 81-slot harmonic lift.

Algebraic checks use integers and rational numbers. Coordinate order for
q is w,x,y,z with F=w+iz, R=x+iy. The fourth coordinate w is fixed under
the old rotations of the cube. It can be changed by an independent setting.
"""
from collections import Counter
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
from math import comb, factorial as fac, gcd, isqrt, prod

from coordinates import check, HERE, mm
from harmonics import trace_rows, weight
from axes import pivot
from seeds import MOD


def gegen(n, l):
    """C_(n-l)^(l+1) in ascending powers of the signed slice coordinate."""
    return {n-l-2*j: (-1)**j * 2**(n-l-2*j) * fac(n-j)
            // (fac(l)*fac(j)*fac(n-l-2*j)) for j in range((n-l)//2+1)}


def norm2(n, l):
    """Squared normalization with respect to both probability measures."""
    return F(4**l*(n+1)*fac(n-l)*fac(l)**2, fac(n+l+1))


def radial2(n, l, w):
    d = sum(a*w**k for k, a in gegen(n, l).items())
    return norm2(n, l)*(1-w*w)**l*d*d


def legendre(l, m):
    """Polynomial coefficients of the |m|th derivative of P_l."""
    b = abs(m)
    return {l-b-2*j: F((-1)**j*fac(2*l-2*j), 2**l*fac(j)*fac(l-j)*fac(l-2*j-b))
            for j in range((l-b)//2+1)}


# Monomials w^u z^v (x²+y²)^k. Strip a common (x+i sign(m)y)^|m|.
def product_formula(n, l, m):
    """Regular solid continuation from S3. Return the rational part and scale²."""
    out = Counter()
    for u, a in gegen(n, l).items():
        t = (n-l-u)//2
        # Multiply by (w²+z²+x²+y²)^t for homogeneous degree n.
        for v, b in legendre(l, m).items():
            s = (l-abs(m)-v)//2
            for j in range(t+1):
                for k in range(t-j+s+1):
                    out[u+2*j, v+2*(t-j+s-k), k] += a*b*comb(t, j)*comb(t-j+s, k)
    scale = F((2*l+1)*fac(l-abs(m)), fac(l+abs(m)))*norm2(n, l)
    return {p: a for p, a in out.items() if a}, scale


def matrix_entry(u, v):
    """Column v of Sym^8([[w−iz, y+ix],[−y+ix,w+iz]]) in monomials.

    Each z^d term has omitted factor i^(|u−v|+d). Retain its real sign.
    """
    out = Counter()
    for c in range(max(0, u-v), min(8-v, u)+1):
        b = v-u+c
        a, d = 8-v-c, v-b
        base = (-1)**min(c, b)*comb(8-v, c)*comb(v, b)
        for j in range(a+1):
            for k in range(d+1):
                out[a+d-j-k, j+k, min(b, c)] += base*(-1)**j*comb(a, j)*comb(d, k)
    return {p: x for p, x in out.items() if x}


def laplacian(p, m):
    terms = Counter()
    for (u, v, k), a in p.items():
        if u >= 2:
            terms[u-2, v, k] += u*(u-1)*a
        if v >= 2:
            terms[u, v-2, k] += v*(v-1)*a
        if k:
            terms[u, v, k-1] += 4*k*(k+abs(m))*a
    return {t: x for t, x in terms.items() if x}


def agree():
    """Compare every coefficient of both polynomials, including square roots."""
    stats = Counter()
    data = []
    for l, m, norm, row in trace_rows():
        p, d = product_formula(8, l, m)
        check(not laplacian(p, m) and all(u+v+2*k+abs(m) == 8 for u, v, k in p),
              'harmonic polynomial')
        alt = Counter()
        for j, x in row.items():
            for t, a in matrix_entry(*divmod(j, 9)).items():
                alt[t] += x*weight(j)*a*(-1)**(((t[1]+abs(m)-l)//2) % 2)
        check(all((t[1]+abs(m)-l) % 2 == 0 or not a for t, a in alt.items()), 'phase')
        # The old trace row is unit for sqrt(weight). Matrix components
        # have scale 3*sqrt(weight/280) on the unit sphere in R^4.
        b = {i: v for i, v in alt.items() if v}
        check(set(b) == set(p), ('powers', l, m))
        t = min(p)
        ratio = b[t]/p[t]
        check(all(b[i] == ratio*a for i, a in p.items()) and
              F(9, 280*norm)*ratio**2 == d, ('normalization', l, m))
        sign = 1 if ratio > 0 else -1
        stats[(l % 2, m > 0, m % 2, sign)] += 1
        data.append([l, m, len(p), sign])
    return data, stats

Q = [[200,-40,95],[65,-112,-184],[80,191,-88]]


def directions(redirect=True):
    """Retain all three turn settings. Coordinates are primitive rational rays."""
    for i,x,y,z in product(range(3), repeat=4):
        v = [x-1,y-1,z-1]
        if not any(v):
            if not redirect:
                continue
            v = [1,2,-2]
        if redirect and (x,y,z)==(0,0,0):
            v = [2,2,-1]
        for _ in range(i):
            v = [sum(j*k for j,k in zip(row,v)) for row in Q]
        yield i,tuple(t//gcd(*v) for t in v)


def exps(d):
    return [(j,k,d-j-k) for j in range(d+1) for k in range(d-j+1)]


def powers(d, v):
    return [prod(a**e for a,e in zip(v,idx)) for idx in exps(d)]


def redirected():
    check(mm(mm(Q,Q),Q)==[[225**3*int(i==j) for i in range(3)] for j in range(3)]
          and mm(Q,list(zip(*Q)))==[[225**2*int(i==j) for i in range(3)] for j in range(3)],
          'cubic order')
    info = []
    for switch in [False,True]:
        ray = {v for i,v in directions(switch)}
        pairs = sorted({min(v,tuple(-x for x in v)) for v in ray if tuple(-x for x in v) in ray})
        lines = sorted({min(v,tuple(-x for x in v)) for v in ray})
        blocks = []
        for d, vectors in [(8,lines),(7,pairs)]:
            piv = {}
            for v in vectors:
                pivot(piv,powers(d,v))
            blocks.append(len(piv))
        check(blocks==([45,36] if switch else [39,36]), 'angular sampling')
        info.append(dict(lines=len(lines), pairs=len(pairs), ranks=blocks))
    return info


@lru_cache(None)
def extension(a,b,c,e):
    """Harmonic extension of w^e x^a y^b z^c on w=0, e=0,1 via Cauchy data."""
    row = {(a,b,c,e):F(1)}
    if e<=1:
        # Subsequent terms from -(dxx+dyy+dzz) divided by the two new powers of w.
        for j in range(e,8,2):
            for (p,q,r,h), x in list(row.items()):
                if h!=j:
                    continue
                for i,k in enumerate((p,q,r)):
                    if k>=2:
                        t = [p,q,r,j+2]
                        t[i] -= 2
                        t = tuple(t)
                        row[t] = row.get(t,0)-x*F(k*(k-1),(j+1)*(j+2))
    return row


def ternary():
    """Rank over Q on every nonzero direction of the centred three-level hypercube."""
    reps = [v for v in product(range(-1,2),repeat=4) if v>tuple(-x for x in v)]
    piv = {}
    for a,b,c,e in [(*t,i) for i in [0,1] for t in exps(8-i)]:
        col = [sum(w*prod(x**k for x,k in zip(v,t)) for t,w in extension(a,b,c,e).items())
               for v in reps]
        for j,x in enumerate(col):
            if not x:
                continue
            if j not in piv:
                piv[j] = [y/x for y in col[j:]]
                break
            col[j:] = [y-x*z for y,z in zip(col[j:],piv[j])]
    return len(piv)


def surface(r, sign=1):
    b = 3+r**2
    h = F(3*sign,b)
    slope = F(-6*sign*r,b*b)
    curvature = F(108*(1-r*r),b**5*(1+slope*slope)**2)
    return h, slope, curvature


def level(w):
    u = [radial2(8,l,w) for l in range(9)]
    check(sum((2*l+1)*y for l,y in enumerate(u))==81, 'unit total')
    return dict(height=str(w), gains_squared=list(map(str,u)), min_sq=str(min(u)),
                rank=sum(2*l+1 for l,x in enumerate(u) if x), weakest=u.index(min(u)))


def design():
    """A single probe or two equal exposures over the original 51 radius stops."""
    table = []
    for j in range(51):
        r = F(j,20)
        h,s,k=surface(r)
        check(surface(r,-1)==(-h,-s,k),'vertical mirror')
        table.append([radial2(8,l,h) for l in range(9)])
    best = max(range(51),key=lambda i:min(table[i]))
    scores = [(min((x+y)/2 for x,y in zip(table[i],table[j])),i,j)
              for i in range(51) for j in range(i,51)]
    val,i,j = max(scores)
    return dict(single=[best,str(min(table[best]))], pair=[i,j,str(val)])

def columnset():
    out = []
    for e in [0,1]:
        for alpha in exps(8-e):
            coeffs = extension(*alpha,e)
            lap = Counter()
            for idx,v in coeffs.items():
                for j,t in enumerate(idx):
                    if t > 1:
                        a = list(idx)
                        a[j] -= 2
                        lap[tuple(a)] += t*(t-1)*v
            check(not any(lap.values()), 'Cauchy Laplacian')
            out.append({k:x.numerator*pow(x.denominator,-1,MOD)%MOD for k,x in coeffs.items()})
    return out


def turn(q, i):
    a,b,c,w = q
    for _ in range(i):
        a,b,c = [sum(j*k for j,k in zip(row,(a,b,c))) for row in Q]
        w *= 225
    return a,b,c,w


def tilted(v, side):
    """Apply a rational unit quaternion on the left. Input coordinate order x,y,z,w."""
    x,y,z,w = v
    a,b,c,d = side
    return (d*x+a*w+b*z-c*y, d*y-a*z+b*w+c*x, d*z+a*y-b*x+c*w, d*w-a*x-b*y-c*z)


def setting_catalogue():
    return [v for v in product(range(-1,2),repeat=4) if v>tuple(-x for x in v)]


def all_rows():
    cols = columnset()
    keys = set().union(*cols)
    rows = {}
    for i in range(3):
        for j,v in enumerate(setting_catalogue()):
            q = turn(v,i)
            a = {k:prod(pow(x,t,MOD) for x,t in zip(q,k))%MOD for k in keys}
            rows[i,j] = [sum(x*a[k] for k,x in p.items())%MOD for p in cols]
    return rows


def tied(key):
    i,j = key
    w = setting_catalogue()[j][-1]
    return (i-1)**2==w*w


def fresh():
    """The old turn tied to depth. Add exactly the missing number of rows."""
    rows = all_rows()
    piv, chosen, bounds = {}, [], []
    for i in range(3):
        for key,r in rows.items():
            if key[0]==i:
                pivot(piv,r[:])
        bounds.append(len(piv))
    check(bounds==[35,69,81] and ternary()==35, 'three depth settings')
    piv = {}
    for key,r in rows.items():
        if tied(key) and pivot(piv,r[:]):
            chosen.append(key)
    check(len(chosen)==66 and sum(map(tied,rows))==67, 'one shared pole')
    # Exact finite rank is required even when the search was numerical.
    for key in EXTRA:
        check(not tied(key) and pivot(piv,rows[key][:]),'independent gain')
    check(len(piv)==81, 'short repair')
    return dict(untied=bounds, tied=len(chosen), order=list(map(list,chosen+EXTRA)))


def visible_cap(w2):
    """Best minimum Gram eigenvalue at a fixed raw coordinate w, with free phase."""
    a = 2*F(w2)-1
    if a <= F(-1,3):
        return F(-1,3), F(3,4), F(1,3)
    if a*a+6*a+1<0:
        d = 1-3*a*a-6*a
        return a, 8*a/((a-1)*d), -4*a*(1+a)/d
    d = 4+(1+a)**2
    return a, (a+3)/d, (1-a)**2/d


def audit():
    data, _ = agree()
    check(all(sign==(-1)**max(0,m) for l,m,c,sign in data), 'trace phase')
    settings = [0,F(1,4),F(1,2),1,F(3,4),F(4,7)]
    levels = [level(w) for w in settings]
    check([r['rank'] for r in levels]==[45,68,80,1,81,81], 'slice ranks')
    best = design()
    check(best['single'][0]==37 and best['pair'][:2]==[32,49], 'surface menu')
    for j in range(1001):
        w2 = F(j,1000)
        z,p,t = visible_cap(w2)
        m, u = 1-p*(1-z), 1-p*(1-z*z)
        check(0<=p<=1 and 2*w2-1<=z<=1 and 0<=t<=F(1,3) and (1-u)/2>=t and u>=t
              and (1-t)*(u-t)==m*m, 'exposure')
    caps = [list(map(str,visible_cap(w*w))) for w in settings]
    check(caps[4][-1]=='49/337' and caps[5][-1]=='1/3', 'surface contrast')
    return dict(monomials=sum(a[2] for a in data), modes=len(data), surface=best,
                levels=levels, angular=redirected(), cubic=fresh(), caps=caps, phases=phase_scan())


EXTRA = [(1,4),(1,10),(1,13),(2,20),(1,28),(1,33),(1,18),(1,34),
         (0,32),(1,24),(2,32),(2,5),(1,36),(1,27),(1,19)]

def strengths(p):
    """Squared column scales of a carrier and differential phase scan.
    p=|F|². Set F=sqrt(p), R=-i sqrt(1-p) before applying the two phases.
    """
    p = F(p)
    out = []
    for j in range(81):
        u,v = divmod(j,9)
        b = max(0,u-v)
        v0 = 8-v+u-2*b
        w0 = v-u+2*b
        c = min(8-v,u)-b
        a = sum((-1)**(v-u+k)*comb(8-v,k)*comb(v,u-k)
                *p**(c+b-k)*(1-p)**(k-b) for k in range(b,c+b+1))
        out.append(F(9*weight(j),280)*p**(v0-2*c)*(1-p)**w0*a*a)
    check(sum(out)==81,'phase table norm')
    return out


def phase_scan():
    settings = {j:strengths(F(j,100)) for j in range(101)}
    best = max(min(x) for x in settings.values())
    score = [j for j,v in settings.items() if min(v)==best]
    grades = [[j,sum(bool(t) for t in settings[j])] for j in [0,25,50,75,100]]
    keys = {(u-4,(u-v)%9) for u,v in product(range(9),repeat=2)}
    check(len(keys)==81 and all(settings[j]==settings[100-j][::-1] or
          sorted(settings[j])==sorted(settings[100-j]) for j in range(51)), 'clock')
    check(score==[48,52] and [k for _,k in grades]==[9,77,73,77,9], 'phase scan')
    repairs = {}
    from paths import P, ROOT9
    for j in [75,50]:
        lost = [divmod(i,9) for i,x in enumerate(settings[j]) if not x]
        order = []
        piv = {}
        for a,b in product(range(9),repeat=2):
            row = [pow(ROOT9,(u-v)*a+(u-4)*b,P) for u,v in lost]
            for i,x in enumerate(row):
                if x%P:
                    if i in piv:
                        row[i:] = [(y-x*z)%P for y,z in zip(row[i:],piv[i])]
                    else:
                        piv[i] = [y*pow(x,-1,P)%P for y in row[i:]]
                        order.append([a,b])
                        break
            if len(piv)==len(lost):
                break
        check(len(piv)==len(lost), 'repair')
        repairs[str(j)]=dict(missing=[list(q) for q in lost], extra=order)
    return dict(best=score, min_squared=str(best), ranks=grades, repairs=repairs)
