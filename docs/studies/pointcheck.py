"""Hold out F_(7^4). Count via a quadratic tower and separately recheck 11, 11^2, 11^3."""
import numpy as np
from itertools import product
from pathlib import Path
import json
def count(p,k):
    # F_7[i]/(i^2+1) with w^2 a nonsquare in this quadratic field.
    # For 11 use linear, quadratic i^2=-1 and a root of z^3+z+d.
    assert (p,k) in [(7,4),(11,1),(11,2),(11,3)]
    def cm(a,b):return (a[0]*b[0]-a[1]*b[1],a[0]*b[1]+a[1]*b[0])
    info=''
    if k==4:
        squares={tuple(int(u%p) for u in cm(a,a)) for a in product(range(p),repeat=2)}
        h=next(x for x in product(range(p),repeat=2) if x not in squares)
        info=str(h)
    if k==3:
        d=next(d for d in range(p) if all((v**3+v+d)%p for v in range(p)))
        info=str(d)
    def mul(a,b):
        if k==1:return a*b%p
        if k==2:return np.array(cm(a,b))%p
        if k==3:
            t=a[2]*b[2];u=a[1]*b[2]+a[2]*b[1]
            return np.array([a[0]*b[0]-d*u,a[0]*b[1]+a[1]*b[0]-u-d*t,
                            a[0]*b[2]+a[1]*b[1]+a[2]*b[0]-t])%p
        A=cm(a[:2],b[:2]);B=cm(h,cm(a[2:],b[2:]))
        C=cm(a[:2],b[2:]);D=cm(a[2:],b[:2])
        return np.array([A[0]+B[0],A[1]+B[1],C[0]+D[0],C[1]+D[1]])%p
    t=np.array(list(product(range(p),repeat=k)),dtype=np.int64).T
    unit=np.zeros((k,1),dtype=np.int64);unit[0]=1
    encode=lambda a:sum((a[j]%p)*p**(k-j-1) for j in range(k))
    chi=-np.ones(p**k,dtype=np.int8);t2=mul(t,t);chi[encode(t2)]=1;chi[0]=0
    assert chi.sum()==0
    c=(125*pow(8,-1,p))%p;t3=mul(t,t2);t4=mul(t2,t2)
    B0=(162*c*c*t2-27*c*c*unit+108*c*t3-54*c*t+18*t4-15*t2+2*unit)%p
    B2=(9*c*c*unit+18*c*t+5*t2-4*pow(3,-1,p)*unit)%p
    a=(2*pow(3,-1,p)*B0-mul(6*t2-unit,B2))%p
    b=(-24*c*mul(t3,B0))%p
    a=np.column_stack((a,-18*unit));b=np.column_stack((b,0*unit))
    # Independent character factorization chi(x) chi(x^2+a*x+b)
    acc=0
    for j in range(0,a.shape[1],48):
        v=t2[:,None,:]+mul(a[:,j:j+48,None],t[:,None,:])+b[:,j:j+48,None]
        acc+=int((chi[encode(v)]*chi[None,:]).sum())
    return dict(p=p,k=k,S=acc,choice=info)
def p4(Q):
    _,a,b,c,d=Q
    t=-a;t2=-a*t-2*b;t3=-a*t2-b*t-3*c
    return -a*t3-b*t2-c*t-4*d
def run(data):
    row=next(a for a in data if a['p']==7)
    pred=p4(row['Q'])+2*7**4
    rival=p4(row['R'])+2*7**4
    print('Before F2401 count, predicted S',pred,'strict product',rival,flush=True)
    checks=[count(7,4)]+[count(11,k) for k in range(1,4)]
    print(checks,flush=True)
    assert checks[0]['S']==pred
    assert [a['S'] for a in checks[1:]]==next(a for a in data if a['p']==11)['s']
    return dict(predicted=pred,strictProduct=rival,counts=checks)
if __name__=='__main__':
    result=run(json.loads(Path('arithmetic.json').read_text()))
    Path('pointcheck.json').write_bytes(json.dumps(result,indent=1).encode())
