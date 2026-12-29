"""Hold out whole temporal lines when learning the signed chart rotation.

Two adjacent calibration orders, measured only at the fundamental,
determine a unit multiplier. A second acquisition supplies the untransported
inputs on three other lines. No returned values on those lines are passed
to either predictor. Ground truth is used in generation and scoring only.
"""
from itertools import product
import numpy as np

from coordinates import check
from geometry_trials import BASE, ORDERS, TAU, basis, extra, ph

SITES = np.r_[BASE,extra(7)]
ALL = np.r_[SITES,1/6]
AWAY = np.array([.017,.163,.313,.537,.851])
EPS = .0002
HOLD = np.array([2,3,4])
DRIVE = np.array([1])


def row(m):
    """Read orders 6 and 7 on a common residual grid using Section 27."""
    t = extra(7)
    w = ph(-m*t)/(1-ph(-9*t))/7
    powers = np.arange(-8,1)
    lower = ph(np.outer(t,powers)) @ ph(-np.outer(powers,BASE))/9
    return np.r_[-w@lower,w]


PILOT = np.stack([row(6),row(7)])
ROWS = np.linalg.inv(basis(ALL))
NORM = np.sum(abs(ROWS),axis=1)
AMPLIFY = np.sum(abs(PILOT),axis=1)


def read(source, sites, lines, gap_cycles, rng):
    """Two synchronized pickups, eleven temporal visits. Recover directions."""
    cycles = lines*gap_cycles
    units = ph(cycles)
    field = source@basis(sites).T
    left = field[:,0,:]+field[:,1,:]
    right = units[:,None]*field[:,0,:]+units.conj()[:,None]*field[:,1,:]
    temporal = ph(-np.outer(np.arange(11)/11,lines))
    record = temporal @ np.stack([left,right])
    noisy = record+EPS*ph(rng.random(record.shape))
    a,b = temporal.conj().T@noisy/11
    gain = (2j*np.sin(TAU*cycles))[:,None]
    f,r = (b-units.conj()[:,None]*a)/gain,(units[:,None]*a-b)/gain
    return np.stack([f,r],axis=1), EPS/abs(np.sin(TAU*cycles))


def fit(initial, final, tolerance):
    # Only the return on the first temporal line before and after calibration.
    a,b = PILOT@initial
    c,d = PILOT@final
    Delta = np.tile(AMPLIFY*tolerance,2)
    observed = np.array([a,b,c,d])
    if not np.all(np.isfinite(observed)) or np.any(abs(observed)<=Delta):
        return None
    q = (d*a)/(b*c)
    # Telescope the four unit phases. No angle unwrapping is used.
    return q/abs(q), float(np.sum(2*Delta/abs(observed)))


def predict(multiplier, deviation, inputs, tolerance):
    # Inputs are the inferred directions BEFORE transport at the other lines.
    field = inputs@ROWS.T
    bound = np.broadcast_to(tolerance[:,None,None]*NORM,field.shape).copy()
    bound[:,1,:] += abs(field[:,1,:])*abs(ORDERS)*deviation
    field[:,1,:] *= multiplier**ORDERS
    return field,bound


def observe_at(field, lines, cycles):
    sampled = field@basis(AWAY).T
    return np.sum(sampled*ph(np.outer(lines,[cycles,-cycles]))[:,:,None],axis=1)


def held_out(raw, g, cycles):
    # Evaluate the original angular polynomial at a shifted angle. This
    # scoring path uses neither predicted coefficients nor the design matrix.
    theta=TAU*AWAY
    alpha=np.angle(g)
    k=np.arange(-8,9)
    F=np.exp(1j*np.outer(k,theta))
    R=np.exp(1j*np.outer(k,theta+alpha))
    return np.array([(a@F)*np.exp(1j*n*TAU*cycles)+(b@R)*np.exp(-1j*n*TAU*cycles)
                     for n,(a,b) in zip(HOLD,raw,strict=True)])


def controls():
    check(max(abs(PILOT@basis(SITES)-np.eye(17)[[14,15]]).flat)<1e-12,
          'six and seven from the same sixteen measurements')
    check(np.max(abs(ROWS@basis(ALL)-np.eye(17)))<1e-12,'complete input')
    check(min(abs(ph(9*AWAY)-1))>1e-4 and min(abs(ph(7*AWAY)+1))>1e-4 and
          min(abs(AWAY-1/6))>.001,'independent test angles')
    # Missing order 6. A seventh root changes the phase of order one
    # without affecting the observed seventh-order scalar.
    y=ph(7*SITES)
    root=ph(1/7)
    check(fit(y,y,EPS) is None and abs(root**7-1)<1e-12 and abs(root-1)>.8,
          'one missing order')
    # The extra input location is essential for arbitrary incident bands.
    invisible = lambda t: ph(-8*t)*(ph(9*t)-1)*(ph(7*t)+1)
    check(max(abs(invisible(SITES)))<1e-12 and abs(invisible(1/6))>3,
          'nonzero invisible band')
    check(max(abs(ph(133*SITES)-y))<1e-12,'outside declared band')
    # Separate gains mimic a different G on the calibration rows.
    g,h,r = ph(.12),ph(.19),ph(.2)
    a = ph(6*SITES)+y
    c = h*g**6*ph(6*SITES)+r*h*g**7*y
    confounded,_ = fit(a,c,EPS)
    check(abs(confounded-r*g)<1e-12 and abs(confounded-g)>1 and
          max(abs(c-(h/r**6)*((r*g)**6*ph(6*SITES)+(r*g)**7*y)))<1e-12,
          'differential calibration gain')
    return dict(missing='withheld',gain_drift='indistinguishable on the pilots',
                calibration_sites=16,source_sites=17,hidden_angles=AWAY.tolist(),
                leakage_alias=133,source_condition=float(np.linalg.cond(basis(ALL))),
                row_norms=AMPLIFY.tolist())


def source(rng,k):
    shape=(4,2,17)
    p=(.25+.5*rng.random(shape))*ph(rng.random(shape)+k/4)
    # Both calibrators vanish in their original nine-point bins.
    p[0,1,5:7]=-p[0,1,14:16]
    return p


def rotation(sign,u,reverse):
    # Sum the oriented edge arguments directly. The predictor sees no chart.
    step=np.array([1,2,6])*TAU/9
    a=2*np.arctan2(sign*u*np.sin(step),1+sign*u*np.cos(step)).sum()
    return np.exp((-1j if reverse else 1j)*a)


def transport(field, g):
    up=field.copy()
    up[:,1,:]*=g**ORDERS
    return up


def run(name):
    rng=np.random.default_rng(632017)
    scale=.343 if name=='sound' else 550e-9
    f0=1000 if name=='sound' else 299792458./scale
    speed=(8/11)*f0*scale
    charts=[(-1,u) for u in np.linspace(81/400,81/319,5)]+[(0,0.),(1,81/400)]
    scores=[]
    directions=[]
    nflat=0
    for (sign,u),drive,k,reverse in product(charts,[.75,1.,1.625],range(4),[0,1]):
        # Acquire only the fundamental after transport. Its scan may have
        # a common, unknown complex gain, independent of the later test.
        raw=source(rng,k)
        g=rotation(sign,u,reverse)
        gain=(.85+.3*rng.random())*ph(rng.random())
        hz=f0*drive
        gap=speed/(10*hz)
        cycles=hz*gap/speed
        initial,tol=read(raw[:1],SITES,DRIVE,cycles,rng)
        final,_=read(transport(raw[:1],g)*gain,SITES,DRIVE,cycles,rng)
        inferred=fit(initial[0,1],final[0,1],tol[0])
        check(inferred is not None,'usable neighbouring orders')
        gh,delta=inferred
        inputs,limit=read(raw[1:],ALL,HOLD,cycles,rng)
        prediction,bound=predict(gh,delta,inputs,limit)
        away=observe_at(prediction,HOLD,.137)
        # Only now produce the target lines. The checks use unperturbed
        # held-out truth, in the reference of the incident (pre-loop) scan.
        truth=transport(raw[1:],g)
        err=abs(prediction-truth)
        check(abs(gh-g)<=delta+1e-12 and np.all(err<=bound+1e-12),
              'propagated estimate')
        hidden=held_out(raw[1:],g,.137)
        check(np.max(abs(hidden-observe_at(truth,HOLD,.137)))<1e-12,
              'angle shift equals coefficient transport')
        extra=abs(away-hidden)
        check(np.all(extra<=bound.sum(axis=(1,2))[:,None]+1e-12),
              'independent pickup predictions')
        # A missing model term can flip order one at line three without
        # touching the calibration. The observer must flag that discrepancy.
        alternative=transport(raw[2:3],-g)
        bad=abs(alternative[0,1,9]-prediction[1,1,9])
        check(bad>bound[1,1,9] and bad>.49,'line-dependent rival')
        signed=abs(gh-g.conjugate())
        if sign:
            directions.append(float(signed))
            check(signed>delta,'wrong orientation')
        else:
            nflat+=1
            check(signed<=delta+1e-12,'no orientation on a flat loop')
        check(err[:,1].max()<.003 and extra.max()<.01 and delta<.023,
              'reference prediction limits')
        scores.append([abs(gh-g),delta,err[:,1].max(),bound[:,1].max(),
                       err[:,0].max(),extra.max(),bad])
    rows=np.array(scores)
    count=len(scores)
    check(count==168 and nflat==24 and len(directions)==144,'forecast scene counts')
    return dict(mixtures=count,learned_line=1,test_lines=HOLD.tolist(),
                chart_inputs_to_predictor=0,returned_test_inputs=0,
                signed_returns=count*len(HOLD)*len(ORDERS),
                withheld_pickups=count*len(HOLD)*len(AWAY),
                max_rotation_error=float(rows[:,0].max()),
                max_rotation_bound=float(rows[:,1].max()),
                max_return_error=float(rows[:,2].max()),
                max_return_bound=float(rows[:,3].max()),
                max_forward_error=float(rows[:,4].max()),
                max_pickup_error=float(rows[:,5].max()),
                line_dependent_detected=count,min_rival_error=float(rows[:,6].min()),
                curved_reversals=len(directions),min_conjugate_error=min(directions),
                flat_direction_unresolved=nflat)


def test():
    return dict(checks=controls(),sound=run('sound'),light=run('light'),
                coherent_sample_error=EPS)
