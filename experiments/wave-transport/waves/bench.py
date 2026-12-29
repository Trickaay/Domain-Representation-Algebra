"""Synthetic apparatus. The scheduler is in observe.py and receives individual replies only."""
import os
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[k]='1'
import numpy as np
from math import sqrt,pi,prod
from itertools import product
from functools import lru_cache
from observe import AXES, BASE, WORDS, SLOTS, calibrate, pilot_set, Reply, Lost, require

# Names are hardware addresses. Never use their nominal meanings in the planner.
FEES={'G':0,'Q':20,'R':50,'E':40,'H':0,'L':20,'K':50,'U':0,'V':0}
SCENES=('dense','mixed','standing','travelling','even','odd','product')
SCHEMES=('normal','retry','tilted','power','lost','triple','partial','cold','weak','reversed','bad','audit')
def config(s):
    require(s in SCHEMES,s)
    return dict(limit=3 if s=='triple' else 4,
                start='empty' if s=='cold' else 'part' if s=='partial' else 'powers',
                refusal=1 if s=='retry' else None)
def allow(mode,i,name):
    if mode=='power':return False
    if name in 'HUV':return True
    if mode=='lost' and i==2:return False
    if mode=='tilted':return name==('K' if i%2 else 'L')
    if mode=='retry' and i==1:return name in 'QKL'
    if mode=='weak':return name in 'GE'
    if mode=='reversed':return name=='Q'
    if mode=='bad' and i==2:return name=='V'
    return True

def calibration(medium,f=1.,q=1.375,gap=2/11):
    require(medium in ['sound','light'] and f>0 and q>0 and gap>=0,'calibration')
    acoustic=medium=='sound'
    reference=.343 if acoustic else 550e-9
    speed=(343. if acoustic else 299792458.)/q
    drive=(1000. if acoustic else 299792458./reference)*f
    wavelength=speed/drive
    return dict(medium=medium,f=f,q=q,gap=gap,wave=wavelength,speed=speed,drive=drive,
        readout=drive if acoustic else 1600.,metres=[0,wavelength/4,wavelength/2,wavelength/8,
                                                     3*wavelength/4,reference*gap])

def fields(states):
    a=np.asarray(states,dtype=float)
    n,x,y,z=np.moveaxis(a,-1,0)
    require(np.max(abs(n*n-x*x-y*y-z*z))<1e-10,'not a pure calibrated field')
    f=np.sqrt(np.maximum((n+z)/2,0)).astype(complex)
    r=np.sqrt(np.maximum((n-z)/2,0))*np.exp(1j*np.arctan2(y,x))
    return f,r

def coords(f,r):
    c=2*np.conj(f)*r
    return np.stack([abs(f)**2+abs(r)**2,c.real,c.imag,abs(f)**2-abs(r)**2],axis=-1)

def scene(key,seed=9108):
    """Independent generator. Size refers to synchronized four-lane shots."""
    rng=np.random.default_rng(seed)
    if key=='dense':
        pool=np.array([[1.,0,0,1],[1.,0,0,-1],[1.,1,0,0],[1.,0,1,0]])
        indices=np.array(list(product(range(4),repeat=4)))
        weights=rng.integers(1,80,len(indices)).astype(float)
        # Separate rotations, amplitudes fixed per local state. Relative amplitudes vary per lane.
        f,r=fields(pool[indices])
        phase=np.exp(1j*rng.uniform(-pi,pi,(4,4)))[np.arange(4),indices]
        scale=np.sqrt(rng.uniform(.45,1.45,(4,4))[np.arange(4),indices])
        f=f*phase*scale;r=r*phase*scale
    elif key in ('even','odd'):
        signs=np.array([s for s in product([1,-1],repeat=4)if prod(s)==(1 if key=='even' else -1)])
        weights=np.ones(len(signs))
        f=(signs==1).astype(complex);r=(signs==-1).astype(complex)
    else:
        require(key in SCENES,key)
        k=1 if key=='product' else 37
        z=rng.uniform(-.99,.99,(k,4));amp=rng.uniform(.5,1.2,(k,4))
        if key=='standing':z*=0
        if key=='travelling':z=np.sign(z)
        u,v=rng.uniform(-pi,pi,(2,k,4))
        f=amp*np.sqrt((1+z)/2)*np.exp(1j*u)
        r=amp*np.sqrt((1-z)/2)*np.exp(1j*v)
        if key=='standing':r[0,0]=-f[0,0]
        weights=rng.integers(1,20,k).astype(float)
    return f,r,weights/weights.sum()

@lru_cache(None)
def time_base(hz):
    t=np.arange(1440)/48000
    theta=2*pi*hz*t
    design=np.column_stack((np.cos(theta),np.sin(theta)))
    gram=design.T@design
    require(np.linalg.cond(gram)<2,'ill-conditioned phase fit')
    return design,np.linalg.solve(gram,design.T),t

def acquire(f,r,cal,noise=0.,half_fault=False):
    """Real traces, least squares fit. Six positions acquired independently.
    Exactly identical calibrated shot settings use one synthesized trace per distinct setting.
    The two-dimensional nuisance tone is injected before the fit.
    """
    turns=np.array(cal['metres'])/cal['wave']
    if half_fault:turns[2]+=.025
    e=np.exp(2j*pi*turns)
    ana=f[...,None]*e+r[...,None]*np.conj(e)
    base,inv,t=time_base(cal['readout'])
    # Cache identical clean settings. With noise each shot receives its own nuisance phase.
    if noise:
        packed=ana.ravel()
    else:
        packed,where=np.unique(ana.ravel(),return_inverse=True)
    fit=np.empty(len(packed),complex)
    for j in range(0,len(packed),400):
        z=packed[j:j+400]
        raw=np.column_stack((z.real,z.imag))@base.T
        if noise:
            rngphase=.73*np.arange(j,j+len(z))[:,None]+.18
            raw+=noise*np.cos(2*pi*(cal['readout']+7)*t+rngphase)
        recovered=raw@inv.T
        fit[j:j+400]=recovered[:,0]+1j*recovered[:,1]
    fitted=(fit if noise else fit[where]).reshape(ana.shape)
    # From |time error| <= noise and the operator norm of the least squares fit.
    bound=float(noise*np.sqrt(len(t))*np.linalg.norm(inv,ord=2)+2e-13)
    residual=float(np.max(abs(fitted-ana)))
    require(residual<=bound,'fit bound')
    return fitted,bound,dict(traces=len(packed),logical=ana.size,error=residual)

def outputs(ph,eps,mode='normal'):
    o,q,h,e,r,g=np.moveaxis(ph,-1,0)
    def power(z):return abs(z)**2
    def corr(z):return np.conj(o)*z
    def ep(z):return eps*(2*abs(z)+eps)
    def ec(z):return eps*(abs(o)+abs(z)+eps)
    n=(power(o)+power(q))/2;en=(ep(o)+ep(q))/2
    x=power(o)-n;y=power(e)-n
    ar=corr(q).imag
    # The bad port looks like the signed port at the six axis pilots, then fails on mixtures.
    vals=dict(N=n,X=x,Y=y,a=power(o),b=power(q),c=power(e),h=power(h),Q=ar*(-1 if mode=='reversed' else 1),R=corr(r).imag,
              H=corr(h).imag,E=corr(e).imag,G=corr(g).imag,
              L=corr(q).imag+corr(q).real,K=corr(q).imag-corr(q).real,
              U=corr(q).real,V=ar+.25*ar*corr(q).real)
    err=dict(N=en,X=en,Y=ep(e)+en,a=ep(o),b=ep(q),c=ep(e),h=ep(h),Q=ec(q),R=ec(r),H=ec(h),E=ec(e),G=ec(g),
             L=2*ec(q),K=2*ec(q),U=ec(q),V=20*ec(q))
    return vals,err

def pilots(cal,mode):
    f,r=fields(pilot_set())
    f=np.tile(f[:,None],(1,4));r=np.tile(r[:,None],(1,4))
    ph,eps,met=acquire(f,r,cal,half_fault=(mode=='audit'))
    vals,_=outputs(ph,eps,mode)
    roll=[tuple(calibrate(name,vals[name][:,i]if allow(mode,i,name)else None,fee)
           for name,fee in FEES.items())for i in SLOTS]
    return roll,met,vals

def tensor(a,weights):
    """Independent truth from branch amplitudes or an entire retained per-shot table."""
    return np.einsum('sa,sb,sc,sd,s->abcd',a[:,0],a[:,1],a[:,2],a[:,3],weights,
                      optimize=False).reshape(-1)

def batch(ph):
    """Uses O and Q alone. Half-wave is a separate consistency test."""
    o,q=ph[...,0],ph[...,1]
    a,b=abs(o)**2,abs(q)**2
    xy=np.conj(o)*q
    return np.stack([(a+b)/2,(a-b)/2,xy.real,xy.imag],axis=-1)

def initial(ph,eps,weights,kind):
    if kind=='empty':return {}
    # Invert the original table of 81 mean power products, independently of the scalar menu.
    mags=abs(ph[...,[0,1,3]])
    a=mags**2
    e=eps*(2*mags+eps)
    def cube(t):return np.einsum('sa,sb,sc,sd,s->abcd',t[:,0],t[:,1],t[:,2],t[:,3],weights)
    U=np.array([[.5,.5,0],[.5,-.5,0],[-.5,-.5,1.]])
    m=cube(a); b=np.maximum(0,cube(a+e)-m)+1e-13
    def convert(M,t):return np.einsum('ia,jb,kc,ld,abcd->ijkl',M,M,M,M,t).ravel()
    values=convert(U,m);guard=convert(abs(U),b)
    return {w:Reply(float(v),float(u))for j,(w,v,u)in enumerate(zip(BASE,values,guard))
            if kind!='part' or (j*13+5)%7<4}

class ScalarMeter:
    """The only payload interface exposed to the scalar planner."""
    def __init__(self,values,errors,weights,refusal=None):
        self.values=values;self.errors=errors;self.weights=weights
        self.refusal=refusal;self.attempts=0
    def __call__(self,query):
        self.attempts+=1
        if self.refusal is not None and query.ports[self.refusal]=='Q':
            i=self.refusal;self.refusal=None
            return Lost(i)
        res=1.;upper=1.
        for i,c in enumerate(query.ports):
            val=self.values[c][:,i]; error=self.errors[c][:,i]
            res=res*val
            upper=upper*(abs(val)+error)
        y=float(self.weights@res)
        error=float(self.weights@np.maximum(0,upper-abs(res)))+1e-13
        return Reply(y,error)

def half_test(ph,bound):
    d=ph[...,0]+ph[...,2]
    return dict(max=float(np.max(abs(d))),gate=2*bound+1e-12,
                passed=bool(np.max(abs(d))<=2*bound+1e-12),
                nodes=int(np.count_nonzero(abs(ph[...,0])<=max(bound,1e-10))))
