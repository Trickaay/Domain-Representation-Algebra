"""Synthetic coherent time records for the three-label clock.

Apply geometry to one travelling branch at fixed angular order. Separate
time and angle by independent Fourier evaluations, with synchronized
complex samples at two spatial pickups. The classifier receives only a
contrast, a calibrated error budget and the observed branch magnitude.
"""
from itertools import product
import numpy as np

from coordinates import check
from geometry9 import TAGS, decode

ORDERS = np.arange(-8, 9)
LINES = np.arange(1, 5)
BASE = np.arange(9)/9
TAU = 2*np.pi


def ph(turns):
    return np.exp(1j*TAU*turns)


def basis(angles):
    return ph(np.outer(angles, ORDERS))


def extra(size):
    return (np.arange(size)+0.5)/size


def coefficient(m):
    """Weights on the base and the extra angular readings. The other bins
    need not have been recovered. Reflection handles negative orders."""
    if m == 0:
        return BASE, np.full(9, 1/9)
    a = abs(m)
    size = max(a, 9-a)
    sites = np.r_[BASE, extra(size)]
    z = ph(extra(size))
    weight = z**(-a)/(1-z**(-9))/size
    reflected = np.arange(-8, 1)
    interpolate = (z[:,None]**reflected) @ ph(-np.outer(reflected, BASE))/9
    w = np.r_[-weight @ interpolate, weight]
    if m < 0:
        w = w.conjugate()
    return sites, w


def frame():
    """Independent sampling checks, including a worst-case rival."""
    rows = {}
    for m in ORDERS.tolist():
        sites,w = coefficient(m)
        target = (ORDERS == m).astype(float)
        check(max(abs(w @ basis(sites)-target)) < 1e-13, 'targeted functional')
        rows[m] = dict(extra=len(sites)-9, amplification=float(sum(abs(w))))
    # One shifted measurement of the field phase supplies no new angle.
    first = basis(BASE)
    quarter = basis(BASE+.25)
    half = basis(BASE+.5)
    ranks = [int(np.linalg.matrix_rank(v, tol=1e-10)) for v in
             (first,np.vstack([first,1j*first]),np.vstack([first,quarter]),
              np.vstack([first,half]))]
    check(ranks == [9,9,17,17], 'rotation versus spatial samples')
    # Two aliases cancel on the base circle. The quotient after dividing
    # the shifted bin by the order-seven factor is R7 - i R(-2).
    clean = ((ORDERS == 7).astype(float)-(ORDERS == -2)).astype(complex)
    before = first@clean
    check(max(abs(before)) < 1e-13, 'invisible alias')
    def val(offset):
        return ph(-7*(BASE+offset)) @ (basis(BASE+offset)@clean)/9
    check(abs(val(.25)-(1+1j)) < 1e-13 and abs(val(.5)-2) < 1e-13, 'relative shift')
    # Uniform full-band interlace. Any one missing sample can be supplied
    # by the alternating sum. An extra order 9 defeats that assumption.
    uniform = basis(np.arange(18)/18)
    left = np.delete(uniform, 17, axis=0)
    check(np.linalg.matrix_rank(left)==17, 'full reconstruction')
    for a in range(1,18,2):
        for b in range(a+2,18,2):
            probe = np.zeros(18)
            probe[a],probe[b] = 1,-1
            alt = uniform.conj().T@probe/18
            check(max(abs(uniform@alt-probe)) < 1e-13 and abs(alt[15]) > .01,
                  'two missing interlace sites')
    fake = np.linalg.solve(left, (-1.)**np.arange(17))
    check(max(abs(left@fake-(-1.)**np.arange(17))) < 1e-12 and
          abs(uniform[-1]@fake+1)>17.99, 'unseen order 9')
    # Stronger ambiguity for the optimized 16-site schedule. An order 133
    # agrees with 7 on both grids, although its return generally differs.
    sites, w = coefficient(7)
    check(max(abs(ph(133*sites)-ph(7*sites))) < 3e-13, 'unbounded spectrum')
    return dict(weights=rows,ranks=ranks,alias_quarter=[1,1],alias_half=2,
                missing_pairs=36,overband=[9,133],selected_amplification=rows[7]['amplification'])


def factor(sign, squared, backwards):
    # Direct complex product, independent of the exact root enclosures.
    p = np.prod(1+sign*squared*ph(np.array([1,2,6])/9))
    g = p/p.conjugate()
    return g.conjugate() if backwards else g


def acquire(field, angular, freq, gap, speed, jitter, clock):
    # field[time order, branch, angular order]. Sample both pickups and
    # eleven equal times over one fundamental cycle.
    location = np.einsum('fbm,am->fba',field,angular)
    angle = freq*LINES*gap/speed
    phase = ph(angle)
    traces = np.stack([location[:,0]+location[:,1],
                       phase[:,None]*location[:,0]+phase.conj()[:,None]*location[:,1]])
    time = np.einsum('tf,pfa->pta',clock,traces)
    noisy = time+jitter
    bins = np.einsum('ft,pta->pfa',clock.conj().T/len(clock),noisy)
    # Verify the actual shift in time. No output can leak to off-grid
    # temporal bins before sensor error is added.
    outside = np.fft.ifft(time,axis=1)
    leak = float(np.max(abs(outside[:,[0,5,6,7,8,9,10]])))
    return bins, angle, leak


def observe(bins, angle, weights):
    result = []
    gain = abs(np.sin(TAU*angle))
    for i,h in enumerate(angle):
        if gain[i] < .2:
            result.append(None)
            continue
        returned = (ph(h)*bins[0,i]-bins[1,i])/(2j*np.sin(TAU*h))
        result.append(weights@returned)
    return result


def trial_set(name,amp):
    # Same dimensionless waves, independently generated by the units below.
    sound = name=='sound'
    reference = .343 if sound else 550e-9
    f0 = 1000. if sound else 299792458./reference
    speed = (343. if sound else 299792458.)*8/11
    sites,w = coefficient(7)
    angular = basis(sites)
    clock = ph(-np.outer(np.arange(11)/11,LINES))
    rng = np.random.default_rng(240917)
    errors,contrasts,limits,leaks = [],[],[],[]
    counts = {token:0 for token in TAGS.values()}
    failures = retries = scenes = extra_batches = 0
    records = [(-1,u) for u in np.linspace(81/400,81/319,5)] + [(0,0.),(1,81/400)]
    # Coherent errors at each sample have magnitude at most epsilon.
    epsilon = .0002
    for (g,u),drive,start,k,reverse in product(records,[.75,1.,1.625],[2/11,.137],range(4),[0,1]):
        source = (.25+.5*rng.random((4,2,17)))*ph(rng.random((4,2,17))+k/4)
        # Give bin 7 an exactly cancelling angular rival in each input.
        source[:,1,6] = -source[:,1,15]
        out = source.copy()
        transfer = factor(g,u,reverse)
        out[:,1,:] *= transfer**ORDERS
        scenes += 1
        def read_both(gap):
            result = []
            for field in [source,out]:
                jitter = epsilon*ph(rng.random((2,11,len(sites))))
                y,h,e = acquire(field,angular,drive*f0,gap*reference,speed,jitter,clock)
                leaks.append(e)
                result.append(observe(y,h,w))
            return result,abs(np.sin(TAU*h))
        (a,b),gain = read_both(start)
        if None in a:
            # One additional synchronized spacing works for all four lines.
            extra_batches += 1
            (a2,b2),gain2 = read_both(4/(55*drive))
            check(None not in a2 and min(gain2)>.58, 'one tenth of fundamental wavelength')
            for i,x in enumerate(a):
                if x is None:
                    retries += 1
                    a[i],b[i],gain[i] = a2[i],b2[i],gain2[i]
        for i,(x,y) in enumerate(zip(a,b)):
            # Interference between the same order before and after transport.
            observed = (abs(x+y)**2-abs(x-y)**2)/(4*abs(x)**2)
            bound = epsilon*amp/gain[i]
            slack = 2*bound/abs(x)
            err = max(abs(x-source[i,1,15]),abs(y-out[i,1,15]))
            check(err <= bound+1e-12, 'field error')
            check(abs(observed-(transfer**7).real)<=slack+1e-12, 'propagated ratio error')
            found = decode(observed,slack,abs(x))
            if found != TAGS[g]:
                failures += 1
            counts[TAGS[g]] += 1
            errors.append(float(err))
            contrasts.append(float(abs(observed-(transfer**7).real)))
            limits.append(float(slack))
    check(scenes==336 and len(errors)==1344 and failures==0, 'signed chart test')
    check(max(limits)<.44 and max(leaks)<1e-12 and 0<extra_batches<=retries, 'time and spacing checks')
    return dict(scenes=scenes,lines=len(errors),true_labels=counts,wrong_or_missing=failures,
                gap_retries=retries,additional_batches=extra_batches,noise_per_complex_sample=epsilon,max_coefficient_error=max(errors),
                max_contrast_error=max(contrasts),max_contrast_bound=max(limits),
                time_leak=max(leaks),reference_hz=f0)


def test():
    info = frame()
    return dict(frame=info, **{s:trial_set(s,info['selected_amplification']) for s in ('sound','light')})
