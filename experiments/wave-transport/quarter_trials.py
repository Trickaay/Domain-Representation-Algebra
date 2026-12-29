"""Reference-arm scans with four quarter turns and the nine native phases."""
from fractions import Fraction as F
from math import pi, tau,sqrt
import numpy as np

from coordinates import check
from spin_trials import G, SIG, ONE, BASIS, maxnorm
from quarter import EVEN, ORDERS
from unwind import infer, phases, ERR

# Component order S, T12, T02, T01 on the full 4-spinor.
A=G[0]@np.array([ONE,SIG[1,2],SIG[0,2],SIG[0,1]])
I4=np.arange(4)/4
I9=np.arange(9)/9


def exp(t):
    return np.exp(1j*tau*t)


def spinors(q):
    z=np.zeros((*q.shape[:-1],4),complex)
    z[...,0],z[...,3]=q[...,0],q[...,1]
    return z


def read(a,b,m=A):
    return np.einsum('...i,kij,...j->...k',a.conj(),m,b)


def fringe(a,b,shifts):
    t=a[...,None,:]+exp(shifts)[:,None]*b[...,None,:]
    return read(t,t).real


def decode(fr,shifts):
    return (fr*exp(-shifts)[:,None]).mean(axis=-2)


def bilinears():
    rng=np.random.default_rng(12346)
    raw=rng.normal(size=(2,512,4))+1j*rng.normal(size=(2,512,4))
    # All 16 Dirac components are invariant under a common phase.
    a,b=raw
    c=exp(rng.random(512))[:,None]*b
    full=maxnorm(read(b,b,G[0]@BASIS)-read(c,c,G[0]@BASIS))
    a,b=spinors(raw[...,:2])
    direct=read(a,b)
    four=fringe(a,b,I4)
    x=decode(four,I4)
    third=decode(fringe(a,b,np.array([0.,1/3,2/3])),np.array([0.,1/3,2/3]))
    s,t,r,j=x.T
    outer=.5*np.stack([t+s,r-1j*j,r+1j*j,t-s],axis=1).reshape(-1,2,2)
    q=raw[0,:,:2]
    v=(q[:,None,:]@outer)[:,0]/(np.linalg.norm(q,axis=1)**2)[:,None]
    residuals=[full,maxnorm(direct-x),maxnorm(direct-third),
               maxnorm(v-raw[1,:,:2]),maxnorm(fringe(a,-b,I4)-np.roll(four,2,axis=1))]
    check(max(residuals)<5e-13,'Dirac amplitude controls')
    polar=spinors(np.eye(2,dtype=complex))
    orth=decode(fringe(*polar,I4),I4)
    check(maxnorm(orth-np.array([0,0,1,1j]))<1e-12,'opposite poles')
    flat=spinors(np.array([1,1j])/sqrt(2))
    check(maxnorm(fringe(flat,1j*flat,I4)[0]-fringe(flat,-1j*flat,I4)[0])<1e-12,
          'first reading alone can hide the sign')
    return dict(samples=len(a),worst=max(residuals),orthogonal=[0,0,1,1])


def trials():
    rng=np.random.default_rng(793)
    totals={}
    for medium,frequency in [('sound',1000),('light',1600)]:
        t=tau*frequency*np.arange(1440)/48000
        sample=np.column_stack([np.cos(t),np.sin(t)])
        inv=np.linalg.solve(sample.T@sample,sample.T)
        cases,exposures,largest,links=0,0,0.,0
        angle_errors=[]
        for key,v in [('tri',F(1,9)),('kag',F(1,18))]:
            for name,pts in phases(key):
                for direction in [1,-1]:
                    for drive in [1.,2.]:
                        # Sound drive changes the pressure frequency. Light
                        # keeps a fixed beat against a tuned oscillator.
                        if medium=='sound':
                            sample=np.column_stack([np.cos(t*drive),np.sin(t*drive)])
                            inv=np.linalg.solve(sample.T@sample,sample.T)
                        for frac in [.48,.5,.75]:
                            z=np.array(pts[::direction],float)[:-1]
                            f=sqrt(frac)*exp(z[:,1]+rng.random())
                            r=sqrt(1-frac)*exp(z[:,0]+rng.random())
                            # Two *different* dials: a fixed spatial delay
                            # of a quarter cycle, and four relative phases
                            # in the controlled superposition with visit 0.
                            phase=exp((11/8)*drive*(2/(11*drive)))
                            n=len(z)
                            asked=[]

                            def probe(i):
                                if i==0:
                                    return 0.
                                asked.append(i)
                                scan=exp(I4)
                                h=f[0]+scan*f[i]
                                k=r[0]+scan*r[i]
                                pair=np.column_stack([h+k,h*phase+k/phase])
                                traces=sample@np.stack([pair.real.ravel(),pair.imag.ravel()])
                                traces+=rng.uniform(-.001,.001,traces.shape)
                                re,im=inv@traces
                                p1,p2=(re+1j*im).reshape(4,2).T
                                fh=(p2-p1/phase)/(phase-1/phase)
                                rh=p1-fh
                                # Only the four scalar/tensor readings per
                                # channel reach the quarter decoder.
                                local=spinors(np.column_stack([fh,rh]))
                                values=read(local,local).real
                                s,t,_,_=decode(values,I4)
                                link=(t+s)/2
                                if abs(link)<1e-7:
                                    return None
                                angle_errors.append(float(abs(np.angle(link/(f[0].conj()*f[i])))/tau))
                                return float(np.angle(link)/tau)
                            w=infer(n,v,1,probe)
                            check(w is not None and len(asked)==8 and
                                  w['winding']==direction*int(pts[-1][1]), 'quarter route')
                            for i in asked:
                                error=probe_for_test(f,r,i)
                                largest=max(largest,error)
                            links+=len(asked)
                            cases+=1
                            exposures+=4*len(asked)
        check(cases==60 and links==480 and exposures==1920 and largest<1e-12, 'tested links')
        check(len(angle_errors)==links and max(angle_errors)<float(ERR), 'phase tolerance')
        totals[medium]=dict(trials=cases,links=links,exposures=exposures,
                            noisy_turn_error=max(angle_errors),
                            ideal_error=largest,real_instruments=0)
    return totals


def probe_for_test(f,r,i):
    a,b=spinors(np.array([[f[0],r[0]],[f[i],r[i]]]))
    s,t,_,_=decode(fringe(a,b,I4),I4)
    return float(abs((s+t)/2-f[0].conj()*f[i]))


def design(t,orders=ORDERS):
    return exp(np.outer(t,orders))


def mixed():
    rng=np.random.default_rng(318)
    coef=rng.normal(size=(11,128))+1j*rng.normal(size=(11,128))
    coef=(coef+coef[::-1].conj())/2
    z=coef[ORDERS.index(1)]
    odd=design(I4)@coef
    reference=exp(-I4)@odd/4
    alias=exp(-I9)@(design(I9)@coef)/9
    check(maxnorm(reference-z)<1e-12 and maxnorm(alias-z-coef[0])<1e-12,'fringe alias')
    check(maxnorm(odd.imag)<1e-12,'real fringes')
    out={}
    for key,t in [('quarter',I4),('native',I9),
                  ('one',np.r_[I9,.25]),('two',np.r_[I9,.25,.75]),
                  ('complement',np.r_[I9,.25,.5]),('full',np.r_[I9,I4[1:]]),
                  ('free',np.r_[I9,5/84,23/84])]:
        a=design(t)
        rank=int(np.linalg.matrix_rank(a,1e-10))
        out[key]=dict(count=len(t),rank=rank)
        if rank==11:
            error=maxnorm(np.linalg.lstsq(a,(a@coef).real,rcond=None)[0]-coef)
            check(error<1e-12,'all charges recovered')
            u=t[9:]
            w=exp(u)-exp(-8*u)
            h=np.column_stack([w.real,-w.imag])
            out[key].update(error=error,condition=float(np.linalg.cond(a)),
                            conditional=float(np.linalg.eigvalsh(h.T@h)[0]))
    check([v['rank'] for v in out.values()]==[4,9,10,11,11,11,11],'sample ranks')
    check(abs(out['free']['conditional']-4*np.cos(pi/28)**2)<1e-12,'continuous optimum')
    check(maxnorm(exp(-3*I4)-exp(I4))<1.e-12,'third harmonic confounder')
    # The allowed basis is a model assumption. An odd third harmonic
    # aliases the first under four settings. Its conjugate need not.
    return out


def test():
    return dict(clock=psi_clock(),spin=bilinears(),calibration=trials(),band=mixed())


def psi_clock():
    p=np.array([sqrt(.48),-1j*sqrt(.52)])
    worst=0.
    count=0
    # detour through the 4-spinor here is only a bilinear cross-check
    constant=read(spinors(p),spinors(p))
    shots=[]
    for j in range(9):
        for sign in (1,-1):
            row=exp(j/9+sign*np.arange(5)/4)[:,None]*p
            m=spinors(row)
            direction=np.sign(np.vdot(row[0],row[1]).imag)
            check(direction==sign,'phase sense')
            err=max(maxnorm(row[0]-row[4]),maxnorm(row[0]+row[2]),
                    maxnorm(row[1]+row[3]),maxnorm(read(m,m)-constant))
            worst=max(worst,err)
            count+=1
            shots.extend(row[:4])
    # A spin-space rotation is a separate operation from multiplying
    # by a scalar phase. A spatial turn by 2 pi changes spinor sign.
    turns=np.arange(9)/4
    spin=np.column_stack([exp(-turns/2),exp(turns/2)])*p
    check(maxnorm(spin[4]+p)<1e-12 and maxnorm(spin[8]-p)<1e-12 and
          maxnorm(spin[2]+p)>.5,'spatial-rotation control')
    check(worst<1e-12 and len(set(np.round(np.array(shots)[:,0],9)))==36,'quarter clock')
    return dict(series=count,points=36,maximum=worst)
