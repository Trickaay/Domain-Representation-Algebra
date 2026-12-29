"""Local and spatially averaged two-tone controls, computed on the fields."""
from math import pi, tau, sin, cos, sqrt, log
import numpy as np

import vortex_trials as v
from coordinates import check

CODES = np.array([(1,1),(1,-1),(-1,1),(-1,-1),(1,0),(-1,0),(0,1),(0,-1)])
T = 128


def coef(y,j):
    return 2*np.einsum('t,t...->...',np.exp(1j*tau*j*np.arange(len(y))/len(y)),y)/len(y)


def rms(y):
    return float(np.sqrt(np.mean(abs(y)**2)))


def lines(y):
    a = np.abs(np.fft.rfft(y,axis=0))*2/T
    values = np.sqrt(np.mean(a*a,axis=(1,2)))
    winners = np.argsort(values)[::-1][:5].tolist()
    return dict(amplitudes=values.tolist(), first=winners[:2],
                global_at_max=float(abs(coef(y,winners[0]).mean())),
                local_max=float(abs(coef(y,winners[0])).max()))


def lattice(amp, comm=1, offset=12, start=None, length=384):
    # Probe fields are the differences in the material response before
    # forming the readout. A pointwise radial measurement uses a common
    # unperturbed reference. All signs see the same injection body frame.
    if start is None:
        initial = np.broadcast_to(v.U[:,None,None]*v.RHO,(8,v.N,v.N))
        past = np.broadcast_to(v.unit(-v.phase())[:,None,None]*v.RHO,initial.shape)
        origin = 0.
    else:
        initial,past,_ = v.prepare(start)
        origin = v.profile(initial,past)['phase']
    u,w = [np.repeat(i[:,None],9,axis=1) for i in [initial,past]]
    ax,ay = v.spatial(11)
    bx,by = v.spatial(16)
    data = []
    deviation = 0.
    for j in range(length):
        theta = origin+(j+1)*v.phase()
        a = tau*j*6/T
        b = tau*j*offset/T
        x = ax*cos(a)-ay*sin(a)
        y = bx*cos(b)+by*sin(b)
        g = (CODES@np.stack([x.ravel(),y.ravel()])).reshape(8,v.N,v.N)
        f = np.zeros_like(u)
        f[:,:8] = (v.rotor().T@v.tangent(theta))[:,None,None,None]*amp*g
        w,u = u,v.update(u,w,comm=comm,pre=f)
        if j<length-T:
            continue
        deviation = max(deviation,v.peak(np.sqrt(np.einsum('i...,i...->...',u,u))-v.RHO))
        base = u[:,8]/v.RHO
        first = (u[:,4]-u[:,5])/(2*amp)
        second = (u[:,6]-u[:,7])/(2*amp)
        joint = (u[:,0]-u[:,1]-u[:,2]+u[:,3])/(4*amp*amp)
        observed = np.einsum('i...,i...->...',base,joint)
        predicted = -np.einsum('i...,i...->...',first,second)/v.RHO
        t = v.tangent(theta)
        other = np.einsum('i,i...->...',t,joint)
        pure = np.einsum('i,i...->...',t,first)
        # The signed mix in a linear superposition vanishes at any frequency.
        null = sum(s*r*(s*first+r*second) for s,r in CODES[:4])
        check(v.peak(null)<1.e-11,'linear control')
        data.append([observed,predicted,other,pure])
    a,b,c,d = np.stack(data,axis=1)
    out = dict(amplitude=amp,cross=bool(comm),second_bin=offset, start=start,
               cap_error=deviation, prediction_error=v.rel(b,a), rms=rms(a),
               tangent_rms=rms(c), first_rms=rms(d), radial=lines(a),
               tangent=lines(c), first=lines(d), raw_interaction=rms(a)*amp*amp)
    return out,a

def samples(n, count, offset=0., upper=1, blocks=1):
    theta = np.arange(count)*tau/count
    t = np.arange(T*blocks)*tau/T
    a = np.cos(theta[None,:]-6*t[:,None])
    b = np.cos(n*theta[None,:]-(12+offset)*t[:,None])
    y = a+upper*b
    return coef(y-y*y, 6*blocks)


def sign_test():
    result = {}
    for n in [2,3,11]:
        at9, at18, control = samples(n,9),samples(n,18),samples(n,18,upper=-1)
        theta = tau*np.arange(18)/18
        a = np.exp(1j*theta)
        b = np.exp(1j*(n-1)*theta)
        check(v.peak((at18+control)/2-a)<1.e-12 and v.peak((control-at18)/2-b)<1.e-12,
              'sign decoding in the quadratic model')
        result[str(n)]=dict(nine=v.peak(at9), eighteen=v.peak(at18),
                            after_flip=v.peak(control), origin=float(abs(at18[0])))
    weak = float(abs(samples(2,1,1/32)[0]))
    sustained = float(abs(samples(2,1,1/32,blocks=32)[0]))
    check(weak<.12 and abs(sustained-1)<1e-12, 'longer observation')
    check(result['2']['eighteen']<1.e-12 and result['11']['nine']<1.e-12 and
          result['11']['eighteen']>1.99 and result['3']['origin']<1.e-12,'overlap')
    return dict(angular=result, short=weak, resolved=sustained, offset=1/32)

def test():
    report = []
    for a,k,s,t in [(1.e-3,1,12,None),(.0005,1,12,None),(.00025,1,12,None),
                    (.0005,0,12,None),(.0005,1,13,None),(.0005,1,12,1920)]:
        row,y = lattice(a,k,s,t)
        row['odd_shift'] = rms(y+np.roll(y,(18,18),axis=(1,2)))/rms(y)
        check(set(row['radial']['first'])=={s-6,s+6} and row['rms']>1.4 and
              row['prediction_error']<.00005 and row['cap_error']<1.e-13, 'radial interaction')
        if t is None:
            check(row['odd_shift']<1.e-8 and row['radial']['global_at_max']<1.e-9,
                  'symmetry of uniform preparation')
        report.append(row)
    scales = [log(x['raw_interaction']/y['raw_interaction'],2)
              for x,y in zip(report[:2],report[1:3])]
    check(max(abs(x-2) for x in scales)<.001, 'quadratic scaling')
    return dict(records=report, slopes=scales, signed=sign_test(), turns=384, analysed=T,
                measured_pairs=0)
