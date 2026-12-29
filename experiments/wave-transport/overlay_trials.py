"""Read the surface, projected triangle, transported order and material wave separately."""
from itertools import product
from math import atan, atanh, cos, cosh, sin, sinh, pi, sqrt, tau
import cmath
import numpy as np
from coordinates import check
from cap_trials import model, pair, point
import overlay as o


def triangle(shape,k,a=.45):
    z = 1
    for t in shape:
        w = 1+k*a*a*cmath.exp(1j*t*tau/9)
        z *= w/w.conjugate()
    return z


def lift():
    err = 0.
    for k,s,c,r in [(1,sin,cos,atan),(-1,sinh,cosh,atanh)]:
        for x,theta in product([0,.1,.45,.64,.87],np.arange(36)*tau/36):
            z = x*cmath.exp(1j*theta)
            p = model(z,k)[0]
            a = r(x)*2
            err = max(err, abs(complex(p[0],p[1])/(1+p[2])-z),abs(p[2]-c(a)),
                      abs(s(a)-abs(complex(p[0],p[1]))))
    for k,shape in product([1,-1],o.SHAPES):
        p = model(point(0),k)[0]
        q = model(point(shape[0]),k)[0]
        for f in np.arange(33)/32:
            s = (1-f)*p+f*q
            s = s/sqrt(k*pair(s,s,k))
            z = complex(s[0],s[1])/(1+s[2])
            err = max(err,float(max(abs(model(z,k)[0]-s))))
    check(err<1.e-12,'central projections')
    matched = 9/sqrt(319)
    a,b = [triangle(o.SHAPES[j],1)*triangle(o.SHAPES[j],-1,matched) for j in [6,1]]
    check(abs(a-1)<1.e-12 and abs(b-1)>.05, 'one shape only')
    return dict(error=float(err), adjusted=matched, offset_degrees=cmath.phase(b)*360/tau)


def evaluate(indices):
    z = np.array([[triangle(o.SHAPES[j],k)**m for k,m in o.TYPES] for j in indices])
    return np.angle(z)


def mixing():
    rng = np.random.default_rng(9063)
    signals = rng.normal(size=(33,64))+1j*rng.normal(size=(33,64))
    rows = []
    for indices,limit in [([6,1],4),([3,4,5,6],2),([1],32)]:
        a = evaluate(indices)
        menu = np.array(o.schedule(indices,limit) if len(indices)>1 else [[i] for i in range(33)])
        v = np.exp(1j*menu@a)
        u,s,b = np.linalg.svd(v,full_matrices=False)
        noise = 1.e-6*u[:,-1]
        out = np.linalg.lstsq(v,v@signals,rcond=None)[0]
        worst = np.linalg.lstsq(v,noise,rcond=None)[0]
        err = float(np.linalg.norm(out-signals)/np.linalg.norm(signals))
        check(abs(np.linalg.norm(worst)*s[-1]/1.e-6-1)<1.e-7 and err<1.e-8, 'mixed inverse')
        rows.append(dict(types=indices, length=limit, size=len(v), condition=float(s[0]/s[-1]),
                         error=err, perturbation=float(np.linalg.norm(worst))))
    return rows


def unwrap():
    # A material charge n, a frame weight m and a timed phase h. Remove
    # the independent clock and frame before estimating the contour integer.
    worst, count, missed = 0.,0,0
    for n,m,k,h in product(range(-8,9),range(-8,9),[1,0,-1],[-4,0,4]):
        for t in [9,18,36,72]:
            a = np.arange(t+1)*tau/t
            g = 1+k*.45**2*cmath.exp(1j*tau/t)
            frame = (g/g.conjugate())**np.arange(t+1)
            sample = np.exp(1j*(n-h)*a)*frame**m
            z = sample*np.exp(1j*h*a)*frame.conj()**m
            d = np.angle(z[1:]*z[:-1].conj())/tau
            check(max(abs(d))<.47,'phase resolution')
            if t==9:
                missed += int(round(sum(d))!=n)
            else:
                worst = max(worst,float(abs(sum(d)-n)))
                count += 1
    check(worst<1.e-11 and missed==1224, 'signed ring')
    return dict(resolved=count, coarsely_aliased=missed, max_error=worst)


def test():
    return dict(overlay=lift(), inverse=mixing(), clock=unwrap())
