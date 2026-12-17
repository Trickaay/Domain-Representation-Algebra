"""Synthetic apparatus. Ground-truth fields never enter infer() or validate()."""
from math import sin,sinh,cos,cosh,asin,asinh,sqrt
from random import Random

R = .57
N = 120
BUDGETS = (16,128)


def direct(k,r):
    """Size and signed transport in turns, constant curvature."""
    if k==0:
        return r,0.
    a = sqrt(abs(k))
    if k<0:
        return sinh(a*r)/a,1-cosh(a*r)
    return sin(a*r)/a,1-cos(a*r)


def quarter(k,r):
    """Distance from half-angle formula, independent of ball implementation."""
    if k==0:
        return r*sqrt(2)
    a = sqrt(abs(k))
    if k<0:
        return 2*asinh(sinh(a*r)/sqrt(2))/a
    return 2*asin(sin(a*r)/sqrt(2))/a


def integrate(profile,r,steps=128):
    """Radial Jacobi field and integral of K over the disk divided by 2π."""
    def rhs(t,y):
        s,v,h = y
        f = profile(t)*s
        return v,-f,f
    def advance(y,d,step):
        return tuple(a+step*b for a,b in zip(y,d))
    y = (0.,1.,0.)
    dx = r/steps
    for i in range(steps):
        t = i*dx
        a = rhs(t,y)
        b = rhs(t+dx/2,advance(y,a,dx/2))
        c = rhs(t+dx/2,advance(y,b,dx/2))
        d = rhs(t+dx,advance(y,c,dx))
        y = advance(y,[(p+2*q+2*u+v)/6 for p,q,u,v in zip(a,b,c,d)],dx)
    return y[0],y[2]


def settings(index):
    rng = Random(37000+index)
    magnitude = rng.uniform(.18,.62)
    sign = 1 if index%2==0 else -1
    # Every imitation targets one of the same true curved records.
    k = sign*magnitude
    return {'spherical':magnitude,'hyperbolic':-magnitude,'plane':0.,
            'weak':sign*.005,'length_only':k,'odd_only':k,'both':k,'copy':k,
            'even_spin':0.,'variable':sign}


def simulate(index,name,k):
    rng = Random(59000+index)
    raw = []
    # At each radius the frame contribution is common to all three readings.
    for radius in (R,2*R):
        if name=='variable':
            s,h = integrate(lambda t:k*(.15+.6*t*t),radius)
        else:
            s,h = direct(k,radius)
        if name=='length_only':
            h = 0.
        if name=='odd_only':
            s = radius
        common = rng.uniform(-.12,.12)
        spin = .065 if name=='even_spin' else 0.
        means = dict(size=s,forward=common+spin+h,reverse=common+spin-h,still=common)
        sd_s,sd_h = rng.uniform(.003,.014),rng.uniform(.006,.026)
        raw.append({key:[mu+rng.gauss(0,sd_s if key=='size' else sd_h)
                         for _ in range(max(BUDGETS))] for key,mu in means.items()})
    d = quarter(0. if name in ('length_only','odd_only','both') else k,2*R)
    scale = rng.uniform(.010,.040)
    channel = None if name=='variable' else [d+rng.gauss(0,scale) for _ in range(max(BUDGETS))]
    return (*raw,channel)


def prefix(record,n):
    return {key:x[:n] for key,x in record.items()}
