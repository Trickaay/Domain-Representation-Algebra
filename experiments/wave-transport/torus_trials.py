"""Synthetic fibre-sensitive observations beside their Smith sphere shadow."""
from math import sqrt, tau
import numpy as np
import torus
from coordinates import check
from depth_trials import lift,smith
from harmonic_trials import frames,peak


def spinor(xy,p):
    x,y = (xy*tau/18).T
    g,f = -1j*sqrt(1-p)*np.exp(1j*x),sqrt(p)*np.exp(1j*y)
    return np.stack([g.real,g.imag,f.imag,f.real],axis=1)


def compare(key,frame):
    p=.48
    xy=np.array(torus.lift(key),float)
    x,y=xy.T
    s=2*x+3*y
    unknotted=np.column_stack([s/13+x-y,s/13])
    q,r=[spinor(a,p) for a in [xy,unknotted]]
    ambiguity=peak(smith(q)-smith(r))
    check(ambiguity<1.e-12 and np.allclose(unknotted[-1],[0,18]) and
          np.all(np.diff(unknotted[:,1])>0),'same shadow')
    mark=(len(q)-1)//9
    ref=np.linalg.norm(q[::mark]-r[::mark],axis=1)
    check(abs(ref[2]-2*np.sin(4*np.pi/9))<1.e-12 and ref[2]>=max(ref)-1e-12,
          'one comparison after reference')
    harmonics=lift(q[:-1])@frame
    plane=harmonics[0]*np.exp(1j*tau/18*xy[:-1]@np.array(torus.FULL).T)
    charges=np.array([x+y for x,y in torus.FULL])
    fibre=np.exp(1j*tau/18*(unknotted[:-1,1]-y[:-1])[:,None]*charges)
    err=max(peak(plane-harmonics),peak(plane*fibre-lift(r[:-1])@frame))
    check(err<2e-12,'characters under a gauge change')
    coarse = np.array([row[2:4] for row in torus.data()[key][:-1]],float)
    wrapped=2*(coarse-coarse[:1])
    station=np.array([[2*r[-1],0]for r in torus.data()[key][:-1]])
    raw=lift(q[:-1])
    matrices=[raw,lift(spinor(wrapped,p)),lift(spinor(station,p)),
              lift(spinor((xy[:-1]%18),p))]
    ranks=[int(np.linalg.matrix_rank(m,tol=1e-9)) for m in matrices]
    check(ranks==([81,54,9,81] if key=='kag' else [45,45,9,45]),'layout ranks')
    data=dict(shadow=ambiguity, contrast=ref.tolist(), rank=ranks,
              lift_error=err, gauge_rival=int(np.linalg.matrix_rank(lift(r[:-1]),tol=1.e-9)))
    if key=='kag':
        rng=np.random.default_rng(2181)
        hidden=rng.normal(size=(81,16))+1j*rng.normal(size=(81,16))
        ix=np.array([i for i in range(len(plane)) if i%11 not in (0,1)])
        iy=np.array([i for i in range(len(plane)) if i%11 in (0,1)])
        y=raw@hidden
        pred=np.linalg.solve(raw[ix],y[ix])
        test=peak(raw[iy]@pred-y[iy])
        check(test<1.e-9,'held out Kagome')
        edited=spinor(np.array(torus.rival(True)[:-1])/13,p)
        check(peak(smith(edited)-smith(q[:-1]))<1.e-12,'edited gauge')
        data.update(edited_condition=float(np.linalg.cond(lift(edited))),condition=float(np.linalg.cond(raw)), short=float(np.linalg.cond(raw[ix])),
                    held=test, withheld=int(len(iy)))
    return data


def test():
    frame=frames()[0]
    return {key:compare(key,frame) for key in ['tri','kag']}
