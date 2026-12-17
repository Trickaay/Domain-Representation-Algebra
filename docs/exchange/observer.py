"""Inference sees only the exchanged records and matching protocol."""
from math import acos, acosh, hypot, pi, sqrt, cos, sin, sinh
from statistics import fmean,stdev
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'curvature'))
from infer import cyclic,distance,slope
sys.path.pop(0)

# A real 2 by 2 matrix is stored by columns as two complex numbers.
def apply(m,z):
    return m[0]*z.real+m[1]*z.imag


def product(m,n):
    return tuple(apply(m,z) for z in n)


def det(m):
    return (m[0].conjugate()*m[1]).imag


def inverse(m):
    a,b = m
    d = det(m)
    if abs(d)<.05*abs(a)*abs(b) or abs(d)<1e-10:
        raise ValueError('insufficient frame span')
    return complex(b.imag,-a.imag)/d,complex(-b.real,a.real)/d


def columns(triple):
    a,b,c = triple
    return b-a,c-a


def affine(src,dst):
    m = product(columns(dst),inverse(columns(src)))
    inverse(m)
    return m,dst[0]-apply(m,src[0])


def translate(mapping,v):
    m,offset = mapping
    return apply(m,v)+offset


def gap(m,n):
    return hypot(*[abs(u-v) for u,v in zip(m,n,strict=True)])


def estimate(values):
    return fmean(values),stdev(values)/sqrt(len(values))


def kappa(c):
    return acos(c)**2 if c<1 else -acosh(c)**2


def turn_cos(c):
    return cos(2*pi*(1-c))


def across(x):
    # Use the small radius as the local unit. The two outer legs are length 2.
    return distance(x,2)/2


def interpret(packet):
    ratios,cosines,odds,legs = [],[],[],[]
    for sizes,vectors,dist in packet:
        z,s,t = sizes
        ratios.append((t-z)/(2*(s-z)))
        f,b,rest = vectors
        raw = [cyclic(row) for row in zip(f,b,rest,strict=True)]
        base = inverse(columns(rest))
        # d3/2 is odd under traversal reversal. (d1-d2)/2 is even minus rest.
        odd = product(columns([d[2]/2 for d in raw]),base)
        even = product(columns([(d[0]-d[1])/2 for d in raw]),base)
        cosines.append(1+(even[0].real+even[1].imag)/2)
        odds.append(odd)
        if dist is not None:
            zero,leg,chord = dist
            legs.append((chord-zero)/(leg-zero))
    c,dc = estimate(ratios)
    x = kappa(c)
    dx = abs((kappa(c+1e-6)-kappa(c-1e-6))/2e-6)*dc
    cosine,ds = estimate(cosines)
    z_loop = (cosine-turn_cos(c))/hypot(ds,2*pi*sin(2*pi*(1-c))*dc)
    d = z_distance = None
    if len(legs)==len(packet):
        d,dd = estimate(legs)
        z_distance = (d-across(x))/hypot(dd,slope(distance,x,2)*dx/2)
    width = 3*dx
    regime = ('positive' if x>width else 'negative' if x < -width else
              'flat-compatible' if abs(x)+width<=.025 else 'unresolved')
    decision = ('conflict' if abs(z_loop)>4.5 else 'untested' if d is None else
                'conflict' if abs(z_distance)>4.5 else regime)
    return dict(x=x,width=width,regime=regime,loop=cosine,ratio=c,loop_z=z_loop,
                distance=d,distance_z=z_distance,decision=decision,
                odd=tuple(sum(v)/len(odds) for v in zip(*odds)))


def forecast(anchors_in,anchors_here,remote):
    """Read the other observer's packet before moving. Neither fit is inverted to get the other."""
    mapping = affine(anchors_in,anchors_here)
    m = mapping[0]
    view = interpret(remote)
    transported = product(product(m,view['odd']),inverse(m))
    return mapping,view,transported


def pattern(first,last):
    """First and last rows are ordered by reader A,B, not by site."""
    failed = [(t,i) for t,row in enumerate((first,last)) for i,rec in enumerate(row)
              if rec['decision']=='conflict']
    if not failed:
        return 'no discrepancy'
    if len(failed)==2 and failed[0][0]!=failed[1][0]:
        if failed[0][1]==failed[1][1]:
            return 'reader '+'AB'[failed[0][1]]
        return 'site '+'XY'[failed[0][1]]
    return 'unresolved'
