"""Coherent feedback is an extra mechanism. The archived chart has unit gain."""
from math import pi, sin, tau, sqrt
import cmath
import numpy as np
from coordinates import check
from overlay_trials import triangle
from paths import phase_steps, visits
from harmonic_trials import peak

ORDERS = np.array([-7,-2,1,2,8])
BASE = np.array([.45+.2j,-.3+.4j,.1-.5j,.8+.1j,-.15+.08j])
SOURCE = np.column_stack([BASE, (.17+.26j)*BASE[::-1]])


def phasor(f):
    return np.exp(-1j*tau*f)


def pole(g, strength=.86, omega=.033):
    return strength*phasor(.061)*(phasor(omega)*g)**ORDERS


def field(f,coefs,N=18):
    a = np.arange(N)/N
    return phasor(-a[:,None]*ORDERS)@coefs


def demix(samples):
    return np.fft.fft(samples,axis=0)[ORDERS%len(samples)]/len(samples)


def pickups(f,coefs,medium,rng,noise):
    ac = medium=='sound'
    scale = .343 if ac else 550e-9
    hz = (1000 if ac else 299792458/scale)*f
    speed = (343 if ac else 299792458)/1.375
    gaps = [4/11,1/11,2/11,3/11,5/11,6/11]
    phase = tau*hz*scale/speed
    gap = max(gaps,key=lambda d: abs(sin(phase*d)))
    angle = phase*gap
    transfer = np.array([[1,1],[cmath.exp(1j*angle),cmath.exp(-1j*angle)]])
    wave = field(f,coefs)@transfer.T
    # Calibrated pressure over four periods, or coherent optical quadratures.
    if ac:
        t = np.arange(40)*4/(40*hz)
        y = (wave[:,:,None]*phasor(hz*t)).real
        y += noise*rng.normal(size=y.shape)
        z = 2*(y@phasor(-hz*t))/len(t)
    else:
        z = wave+noise*(rng.normal(size=wave.shape)+1j*rng.normal(size=wave.shape))
    return demix(np.linalg.solve(transfer,z.T).T), gap


def recover(f,z):
    # 1/H = a - u b, a=1/launch, b/a=loop multiplier.
    x,y = (1/h for h in z)
    u,v = phasor(-np.array(f))
    b = (y-x)/(u-v)
    a = x+u*b
    return 1/a,b/a


def run(medium,sigma):
    rng = np.random.default_rng(489)
    pilots = [.875,1.25]
    held = [.75,1.,1.125,1.43]
    g0=triangle((3,3,3),1)
    trained=[]
    abs_error,forward,off,other,variation = (0.,)*5
    for g in [1,g0]:
        p = pole(g)
        y = [pickups(f,SOURCE/(1-p[:,None]*phasor(-f)),medium,rng,sigma)[0]
             for f in pilots]
        launch,fit = recover(pilots,y)
        abs_error = max(abs_error,peak(fit-p[:,None]))
        for f in held:
            q,_ = pickups(f,SOURCE/(1-p[:,None]*phasor(-f)),medium,rng,sigma)
            forward = max(forward,peak(launch/(1-fit*phasor(-f))-q))
            # Turn off both sources. Replay future complex shots independently.
            for j in [1,2,8,32]:
                target = SOURCE*p[:,None]**j/(1-p[:,None]*phasor(-f))
                replay,_ = pickups(f,target,medium,rng,sigma)
                off = max(off,peak(replay-fit**j*q))
        trained.append(fit)
    paths = visits()
    for path,back,k,i,g,_ in phase_steps(paths):
        if i==len(paths[path])-1:
            # No fitted curved path response is used to forecast the other walks.
            other = max(other,peak(trained[0]*g**ORDERS[:,None]-pole(g)[:,None]))
    variation = peak(trained[1]/trained[0]-g0**ORDERS[:,None])
    limit = 5e-11 if not sigma else .001
    check(max(abs_error,forward,off,other,variation)<limit, 'feedback controls')
    return dict(noise=sigma, pole=abs_error, held=forward, decay=off, walk=other, ratio=variation)


def test():
    p = pole(triangle((3,3,3),1))
    # A fixed pickup gap can be singular while the mode is present.
    check(abs(sin(tau*1.375*(4/11)))<1.e-12 and abs(sin(tau*1.375*(2/11)))>.99,
          'directional determinant')
    # At nine stations two orders differing by nine alias, even with perfect pickups.
    a=field(1,SOURCE,9)
    alt=SOURCE.copy()
    alt[1]+=1  # -2 vs +7, added below
    alias=field(1,alt,9)-np.exp(1j*tau*7*np.arange(9)/9)[:,None]
    check(peak(a-alias)<1.e-12, 'alias')
    # C / N and Z / N are unchanged by arbitrary nonzero common gain.
    def sphere(q):
        a,b=q.T
        n=abs(a)**2+abs(b)**2
        return np.array([2*a.conjugate()*b/n,(abs(a)**2-abs(b)**2)/n])
    wave=SOURCE/(1-p[:,None])
    check(peak(sphere(wave)-sphere(SOURCE))<1.e-12, 'common gain')
    # A change of chart angle can be absorbed into material rotation in a single run.
    g=triangle((3,3,3),1)
    check(peak(pole(g)-pole(1,omega=.033-cmath.phase(g)/tau))<1.e-12, 'one chart ambiguity')
    return dict(fields={m:[run(m,x) for x in [0.,1.e-6]] for m in ['sound','light']},
                orders=ORDERS.tolist(), chart_only_peak=1., resonant_peak=1/.14,
                nominal_omega=.033, observed_hodge_pairs=0)
