"""Blind phase-count acquisition from two time traces per queried visit.

No source path is provided to infer(). The simulator exposes an independent
base analyzer on all visits and either a signed or a squared phase at requested
visits. The squared channel is simulated by discarding the sign after fitting.
"""
from fractions import Fraction as F
from math import tau
import numpy as np

from coordinates import check
from unwind import ERR, infer, phases


def wrapped(v):
    return (v+.5)%1-.5


def trial(key,pts,dose,rate,drive,reverse,generator):
    n=len(pts)-1
    b=F(1 if key=='kag' else 2,18)
    path=np.asarray(pts[::-1] if reverse else pts,float)[:-1]
    initial=generator.uniform(-.5,.5,2)
    phase=path+initial
    f=np.sqrt(.48)*np.exp(1j*tau*phase[:,1])
    r=-1j*np.sqrt(.52)*np.exp(1j*tau*phase[:,0])
    # The base observation uses its own normalized complex quadrature.
    base=np.angle(np.conj(f)*r)/tau+generator.uniform(-.001,.001,n)
    delta=wrapped(np.diff(np.r_[base,base[0]]))
    check(max(abs(delta))<.12,'base continuity')
    relative=round(sum(delta))
    # Time is measured in seconds. Optical acquisition uses a local
    # oscillator with the same beat at both probe spacings.
    tone=1000*drive if rate=='sound' else 1600.
    theta=tau*tone*np.arange(1440)/48000
    design=np.column_stack([np.cos(theta),np.sin(theta)])
    gram_inv=np.linalg.solve(design.T@design,design.T)
    scale=1/drive
    gap=scale*2/11
    g=np.exp(1j*tau*11/8*drive*gap)
    visited=[]
    errors=[]

    def pickup(i):
        check(i not in visited, 'duplicate sample')
        visited.append(i)
        shift=generator.uniform(-.005,.005)
        pair=np.array([f[i]+r[i],f[i]*g+r[i]/g])*np.exp(1j*tau*shift)
        trace=design@np.vstack((pair.real,pair.imag))
        trace+=generator.uniform(-.001,.001,trace.shape)
        re,im=gram_inv@trace
        c0,c1=re+1j*im
        forward=(c1-c0/g)/(g-1/g)
        if abs(forward)<1e-7:
            return None
        errors.append(abs(wrapped(np.angle(forward)/tau-phase[i,1])))
        return float(np.angle(forward**dose)/tau)

    found=infer(n,b,dose,pickup)
    check(found and sorted(visited)==found['asked'] and max(errors)<float(ERR),'phase estimate')
    winding=[found['winding']+relative,found['winding']]
    return winding,len(visited),float(max(errors))


def test():
    summaries={}
    for k,rate in enumerate(['light','sound']):
        rng=np.random.default_rng(10311+k)
        counts={}
        error=0.
        total=0
        for key in ['kag','tri']:
            for name,pts in phases(key):
                for rev in [False,True]:
                    for dose in [1,2]:
                        for drive in [1.,1.272,2.]:
                            # 1.272 exercises a nonintegral acoustic record.
                            for _ in range(4):
                                w,j,err=trial(key,pts,dose,rate,drive,rev,rng)
                                check(w==[(-1 if rev else 1)*int(x) for x in pts[-1]],
                                      'wrong signed turn count')
                                expected=9 if dose==1 else 25 if name=='saved' else 17
                                check(j==expected,'unexpected adaptive count')
                                counts[str(j)]=counts.get(str(j),0)+1
                                total+=1
                                error=max(error,err)
        check(total==240,'trial count')
        summaries[rate]=dict(trials=total, counts=counts, max_raw_error=error,
                             observed_instruments=0)
    # At a half-wave base separation the two equations are negatives.
    # Swapping branch phases leaves both traces unchanged, even without noise.
    a,b=np.exp(1j*tau*np.array([.171,.299]))
    c=np.array([[1,1],[-1,-1]])
    check(np.array_equal(c@[a,b],c@[b,a]) and abs(a-b)>.5,'blind half step')
    return summaries
