"""Independent finite-field checks for the fixed TVA model. Run with Python, NumPy, SymPy."""
import numpy as np, sympy as sp
from fractions import Fraction
from itertools import product
from math import gcd
from functools import lru_cache
import json
x=sp.Symbol('x')
orders=[1,2,3,4,5,6,8,10,12]
def cubic(p):
    return [(1,-2,4,15625*pow(4,-1,p)),(1,422099*pow(32,-1,p),178167598569*pow(4096,-1,p),0)]
def chi(a,p):
    v=pow(int(a)%p,(p-1)//2,p)
    return -1 if v==p-1 else v
def coeff(t,c):
    B=162*c**2*t**2-27*c**2+108*c*t**3-54*c*t+18*t**4-15*t**2+2
    a=54*c**2*t**2-9*c**2-36*c*t**3-18*c*t-18*t**4+3*t**2
    return a,-24*c*t**3*B
def good(p):
    c=125*pow(8,-1,p)%p
    poly=lambda a:sp.Poly(a,x,modulus=p)
    a,b=coeff(x,c)
    a,b=poly(a),poly(b)
    D=a*a-4*b
    assert D==poly(3*(6*x**2-1)**2*(c+3*x)*(3*c+x)**3)
    radical=poly(x*(6*x**2-1)*(c+3*x)*(3*c+x))*(b.exquo(poly(x**3)))
    assert radical.degree()==9 and radical.is_sqf
    assert sp.gcd(radical,a*a-3*b).degree()==0
    assert a.degree()==4 and b.degree()==7 and int(a.LC())%p==-18%p
    for _,A,B,C in cubic(p): assert poly(x**3+A*x*x+B*x+C).is_sqf
    return c
def prime(p):
    c=good(p)
    def count(a,b,d):
        return sum((y*y-t**3-a*t*t-b*t-d)%p==0 for t in range(p) for y in range(p))
    e=[p-count(A,B,C) for _,A,B,C in cubic(p)]
    s=sum(count(a,b,0)-p for a,b in [coeff(t,c) for t in range(p)]+[(-18,0)])
    return e,s
class Field:
    """Represent elements by base p digits modulo a monic polynomial of degree at most 3."""
    def __init__(self,p,k):
        self.p=p;self.k=k;q=self.q=p**k
        self.f=(0,) if k==1 else next(u for u in product(range(p),repeat=k)
          if all((a**k+sum(v*a**i for i,v in enumerate(u)))%p for a in range(p)))
        # No linear root implies irreducible for degrees two and three.
        self.dig=np.array([[n//p**i%p for n in range(q)] for i in range(k)],dtype=np.int32)
        self.e=np.arange(q,dtype=np.int32)
        self.add=np.zeros((q,q),np.int16)
        for i,v in enumerate(self.dig):
            for j in range(0,q,200):
                self.add[j:j+200]+=((v[j:j+200,None]+v[None,:])%p*p**i).astype(np.int16)
        self.square=self.mul(self.e,self.e)
        self.char=-np.ones(q,dtype=np.int8);self.char[self.square]=1;self.char[0]=0
        assert sum(map(int,self.char))==0 and np.sum(self.char==1)==(q-1)//2
    def mul(self,a,b):
        d=self.dig[:,a];e=self.dig[:,b]
        w=[0]*(2*self.k-1)
        for i,u in enumerate(d):
            for j,v in enumerate(e):w[i+j]=w[i+j]+u*v
        for i in range(len(w)-1,self.k-1,-1):
            for j,v in enumerate(self.f):w[i-self.k+j]=w[i-self.k+j]-(w[i]%self.p)*v
        return sum((w[i]%self.p)*self.p**i for i in range(self.k)).astype(np.int32)
    def eval(self,expr):
        v=np.zeros(self.q,dtype=np.int32)
        for h in sp.Poly(expr,x).all_coeffs():v=self.add[self.mul(v,self.e),int(h)%self.p]
        return v
def character_sum(p,k):
    f=Field(p,k)
    a,b=coeff(x,(125*pow(8,-1,p))%p)
    av=np.r_[f.eval(a),(-18)%p];bv=np.r_[f.eval(b),0]
    s=0
    # t and x include all singular affine fibers. Add the infinity chart (a,b)=(-18,0).
    for j in range(0,len(av),64):
        y=f.add[f.mul(f.add[f.e,av[j:j+64,None]],f.e),bv[j:j+64,None]]
        s+=int(np.sum(f.char[f.mul(f.e,y)]))
    return s,list(f.f)
def integer(a,b):
    assert a%b==0
    return a//b
def cyclo(poly,p):
    a=sp.Poly(sp.expand(poly.subs(x,p*x)),x,domain=sp.QQ).monic()
    g={}
    for i in orders:
        b=sp.Poly(sp.cyclotomic_poly(i,x),x,domain=sp.QQ)
        n=0
        while a.rem(b).is_zero:a=a.exquo(b);n+=1
        if n:g[str(i)]=n
    return g,int(a.degree())
def test(p):
    e,s1=prime(p)
    runs=[character_sum(p,k) for k in (1,2,3)]
    sums=[t[0] for t in runs];assert sums[0]==s1
    traces=[v-p**i*(chi(-6,p)**i+chi(-1,p)**i) for i,v in enumerate(sums,1)]
    t,t2,t3=traces
    u=integer(t*t-t2,2);v=integer(t**3-3*t*t2+2*t3,6)
    sign=integer(v,p*p*t)
    assert abs(sign)==1 and u==sign*u
    Q=x**4-t*x**3+u*x*x-v*x+sign*p**4
    a,b=e
    R=x**4-a*b*x**3+p*(a*a+b*b-2*p)*x*x-p**2*a*b*x+p**4
    A=sp.Matrix([[0,-p],[1,a]]);B=sp.Matrix([[0,-p],[1,b]])
    assert sp.kronecker_product(A,B).charpoly(x).as_expr()==R
    cq,nq=cyclo(Q,p);cr,nr=cyclo(R,p)
    spin=None
    if sign==1:
        total=sp.Rational(u,p)+2*p
        spin=[str(i) for i in sp.solve(x*x-total*x+t*t,x)]
    return dict(p=p,moduli=[m for _,m in runs],s=sums,traces=traces,sign=sign,Q=[int(i) for i in sp.Poly(Q,x).all_coeffs()],
        E=e,R=[int(i) for i in sp.Poly(R,x).all_coeffs()],cycQ=cq,cycR=cr,nQ=nq,nR=nr,
        obstruction=nq>nr,squaredTraceCandidates=spin)
def run():
    out=[]
    for p in (7,11,13,17):
        a=test(p);out.append(a);print(a,flush=True)
    return out
if __name__=='__main__':open('arithmetic.json','w',encoding='utf8').write(json.dumps(run(),indent=1)+'\n')
