"""Rebuild the two small finite matrix certificates independently of Lean.

A complete dot product fits a radix digit. Encoding a row and the reverse
of a column lets the kernel check the middle digit of a multiplication.
"""
import depth
import overlay
import torus
from paths import P
from seeds import MOD
from coordinates import HERE, check

BASE = 1 << 27  # enough for 81 entries modulo 1009


def inverse(rows, modulus):
    n = len(rows)
    a = [[*r,*[int(i==j) for j in range(n)]] for i,r in enumerate(rows)]
    for i in range(n):
        k = next(j for j in range(i,n) if a[j][i])
        t = pow(a[k][i],-1,modulus)
        a[i],a[k]=a[k],a[i]
        a[i]=[(x*t)%modulus for x in a[i]]
        for j in range(n):
            if j!=i:
                s=a[j][i]
                a[j]=[(x-s*y)%modulus for x,y in zip(a[j],a[i])]
    check(all(a[i][:n]==[int(i==j) for j in range(n)] for i in range(n)),'inverse')
    return [r[n:] for r in a]


def pack(a, modulus, radix):
    n = len(a)
    check(n*(modulus-1)**2<radix and all(len(r)==n for r in a),'no carry')
    b = inverse(a,modulus)
    left = [sum(v*radix**i for i,v in enumerate(r)) for r in a]
    right = [sum(v*radix**i for i,v in enumerate(reversed(c))) for c in zip(*b)]
    power = radix**(n-1)
    for i,x in enumerate(left):
        for j,y in enumerate(right):
            check(x*y//power%radix%modulus==int(i==j),'middle digit')
    return left,right


def matrices():
    a = depth.all_rows()
    x = [a[tuple(k)] for k in depth.fresh()['order']]
    a,b = [overlay.readings(overlay.SHAPES[i]) for i in [6,1]]
    y = [[pow(s,j,P)*pow(t,k,P)%P for s,t in zip(a,b)]
         for j,k in overlay.schedule([6,1],4)[:33]]
    return [('depth',MOD,BASE,x),('mixed',P,1<<30,y),
            ('kagome',P,1<<31,torus.recovery())]


def literal(name,data):
    return 'def '+name+' : List Nat := [\n  '+',\n  '.join(map(str,data))+']'


def body():
    out=[]
    for name,p,b,a in matrices():
        rows,cols=pack(a,p,b)
        out += [literal(name+'Rows',rows),literal(name+'Cols',cols)]
    return '\n\n'.join(out)


def audit():
    path=HERE/'proofs/BlockInverse.lean'
    check(body() in path.read_text('utf8'),'Lean matrices')
    return dict(depth=[81,MOD,BASE], mixed=[33,P,1<<30], kagome=[81,P,1<<31])
