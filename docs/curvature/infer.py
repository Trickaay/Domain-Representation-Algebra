"""The observer sees repeated readings in calibrated units and a radius."""
from math import acos, atanh, cos, sqrt, sin, sinh, tanh, hypot
from pathlib import Path
from statistics import fmean, stdev
import sys

# Reuse the previous experiment's cyclic operator and ball law.
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'uncertainty'))
from cyclic import cyclic
from geometry import mobius, norm
sys.path.pop(0)

GATE = 3.5
RESOLUTION = .035


def stats(samples):
    return fmean(samples),stdev(samples)/sqrt(len(samples))


def summarize(record):
    """Cyclic differences of simultaneous, equally timed rotation readings."""
    x = [cyclic(t) for t in zip(record['forward'],record['reverse'],record['still'],strict=True)]
    odd = stats([d[2]/2 for d in x])
    even = stats([(d[0]-d[1])/2 for d in x])
    return stats(record['size']),odd,even


def size(k,r):
    if k==0:
        return r
    a = sqrt(abs(k))
    return (sin(a*r) if k>0 else sinh(a*r))/a


def distance(k,r):
    """Geodesic separation of two radius-r points, a right angle apart."""
    if abs(k)<1e-10:
        return sqrt(2)*r
    a = sqrt(abs(k))
    if k>0:
        return acos(cos(a*r)**2)/a
    b = tanh(a*r/2)/a
    displacement = mobius((-b,0.),(0.,b),-k)
    return 2*atanh(a*norm(displacement))/a


def slope(fn,k,r,delta=1e-5):
    return (fn(k+delta,r)-fn(k-delta,r))/(2*delta)


def category(lo,hi):
    if hi<0:
        return 'hyperbolic'
    if lo>0:
        return 'spherical'
    if max(abs(lo),abs(hi))<=RESOLUTION:
        return 'flat-compatible'
    return 'unresolved'


def infer(r,inner):
    (s,ds),(h,dh),(e,de) = summarize(inner)
    if s<=0 or min(ds,dh,de)<=0:
        raise ValueError('Need positive size and estimable repeat variation')
    c = 1-h
    k = (2*h-h*h)/s**2
    ks,kh = -2*k/s,2*c/s**2
    dk = hypot(ks*ds,kh*dh)
    lo,hi = k-3*dk,k+3*dk
    # Same s,h underpin both quantities. Include their shared error.
    g = slope(size,k,r)
    local = (s-size(k,r))/hypot((1-g*ks)*ds,g*kh*dh)
    return dict(k=k,se=dk,band=[lo,hi],estimate=category(lo,hi),
                s=s,h=h,ds=ds,dh=dh,even=e,even_z=e/de,local_z=local,
                outer_size=[2*s*c,hypot(2*c*ds,2*s*dh)],
                outer_turn=[2*(2*h-h*h),abs(4*c)*dh],
                quarter=[distance(k,2*r),abs(slope(distance,k,2*r))*dk])


def validate(fit,outer,independent):
    """Use frozen predictions. A missing distance never becomes a measured zero."""
    (s,ds),(h,dh),(e,de) = summarize(outer)
    def compare(pair,x,dx):
        return (x-pair[0])/hypot(dx,pair[1])
    z_size = compare(fit['outer_size'],s,ds)
    z_turn = compare(fit['outer_turn'],h,dh)
    z_dist = None if independent is None else compare(fit['quarter'],*stats(independent))
    coherent = max(abs(v) for v in (fit['local_z'],z_size,z_turn)) <= GATE
    rings = fit['estimate'] if coherent else 'conflict'
    final = ('conflict' if not coherent else 'unchecked' if z_dist is None
             else 'conflict' if abs(z_dist)>GATE else rings)
    return dict(size_z=z_size,turn_z=z_turn,distance_z=z_dist,
                large_s=s,large_h=h,measured_distance=None if independent is None else fmean(independent),
                even_flag=max(abs(fit['even_z']),abs(e/de))>GATE,
                rings=rings,decision=final)
