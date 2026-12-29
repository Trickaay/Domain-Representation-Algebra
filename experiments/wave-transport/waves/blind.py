"""A second observer that works with unnamed response vectors.

Public inputs are pilot records, digitizer costs and a channel concurrency cap.
No target word, signed mask, ground truth or presumed rank increments are supplied.
"""
from dataclasses import dataclass
from itertools import product
from math import gcd,prod
from random import Random
from fractions import Fraction
import numpy as np
import bench as b
from observe import require,pilot_set,WORDS,SLOTS

@dataclass(frozen=True)
class Port:
    socket:int
    row:tuple
    gain:float
    effort:int
    extra:bool

@dataclass(frozen=True)
class Action:
    ports:tuple
    row:tuple
    scale:float
    priority:tuple
    extra:int

def learn(socket,ref,response,fee,extra):
    # First six pilot waves fit four coefficients. Validate on unsupplied mixtures.
    y=np.array(response)
    if not np.all(np.isfinite(y)): return None
    row=np.linalg.lstsq(ref[:6],y[:6],rcond=None)[0]
    g=max(abs(row))
    if g<.2-1e-12:return None
    # This experiment uses a finite response dictionary up to gain, not general analogue rounding.
    a=np.rint(row/g).astype(int)
    if np.max(abs(ref@(a*g)-y))>1e-7:return None
    return Port(socket,tuple(map(int,a)),float(g),int(fee+round(1000/g)),extra)

def actions(devices,limit):
    # Keep distinct addresses through scheduling, so a refused request has alternatives.
    options=[]
    for ports in product(*devices):
        m=sum(a.extra for a in ports)
        if m>limit:continue
        key=tuple(c.socket for c in ports)
        entry=Action(key,tuple(c.row for c in ports),prod(c.gain for c in ports),
                     (m,sum(c.effort for c in ports),key),m)
        options.append(entry)
    return sorted(options,key=lambda a:a.priority)

def expand(rows):
    out={0:1}
    for row in rows:
        out={4*i+j:x*y for i,x in out.items() for j,y in enumerate(row)if y}
    return out

class Basis:
    """Sparse exact integer row reduction. Values travel separately in calibrated floating point."""
    def __init__(self,size):
        self.size=size
        self.rows={}
        self.rhs={}
    def probe(self,raw):
        d=raw.copy()
        a,bias=1.,0.
        while d:
            k=min(d)
            if k not in self.rows:return d,a,bias
            z=d[k];r=self.rows[k];s=r[k]
            if s!=1:d={j:t*s for j,t in d.items()}
            for j,t in r.items():
                v=d.get(j,0)-z*t
                if v:d[j]=v
                else:d.pop(j,None)
            a*=s;bias=s*bias-z*self.rhs[k]
            if d:
                u=gcd(*d.values())
                if u>1:
                    d={j:t//u for j,t in d.items()}
                    a/=u;bias/=u
        return {},a,bias
    def accept(self,state,y):
        d,a,b=state;k=min(d)
        require(k not in self.rows,'used pivot')
        if d[k]<0:d={j:-t for j,t in d.items()};a,b=-a,-b
        self.rows[k]=d
        self.rhs[k]=a*y+b
    def solution(self):
        if len(self.rows)!=self.size:return None
        v=[0.]*self.size
        for k in sorted(self.rows,reverse=True):
            r=self.rows[k]
            v[k]=(self.rhs[k]-sum(t*v[j]for j,t in r.items()if j!=k))/r[k]
        return v
    def witness(self):
        if len(self.rows)==self.size:return None
        v=[Fraction(0)]*self.size
        v[next(i for i in range(self.size)if i not in self.rows)]=Fraction(1)
        for k in sorted(self.rows,reverse=True):
            r=self.rows[k]
            v[k]=-sum((t*v[j]for j,t in r.items()if j!=k),Fraction(0))/r[k]
        return v

def choose(devices,limit,ask):
    """Pure planning path. The only response to a query is one scalar, or the index of a lost socket."""
    basis=Basis(4**len(devices))
    rejected=set();chosen=[];attempts=[];screened=0;view=set()
    baseline=None
    menu=actions(devices,limit)
    for act in menu:
        if len(basis.rows)==basis.size:break
        if any((i,p) in rejected for i,p in enumerate(act.ports)):continue
        if act.extra and baseline is None:baseline=len(basis.rows)
        if act.row in view:continue
        raw=expand(act.row)
        candidate=basis.probe(raw)
        if not candidate[0]:
            view.add(act.row);screened+=1
            continue
        payload,fail=ask(act.ports)
        if fail is not None:
            rejected.add((fail,act.ports[fail]));attempts.append((act.ports,fail))
            continue
        require(payload is not None and np.isfinite(payload),'unusable scalar')
        basis.accept(candidate,payload/act.scale)
        view.add(act.row)
        chosen.append((act.ports,min(candidate[0]),act.extra))
    if baseline is None:baseline=len(basis.rows)
    invisible=basis.witness()
    if invisible is not None:
        # Every remaining feasible row and every accepted scalar must kill this witness.
        for a in menu:
            if any((i,p) in rejected for i,p in enumerate(a.ports)):continue
            require(sum(invisible[j]*t for j,t in expand(a.row).items())==0,'detectable rival')
        for x in basis.rows.values():
            require(sum(invisible[j]*t for j,t in x.items())==0,'rival not in accepted kernel')
    return dict(rank=len(basis.rows),base=baseline,menu=len(menu),chosen=chosen,refused=attempts,
                screened=screened,witness=None if invisible is None else {j:str(v) for j,v in enumerate(invisible)if v},
                result=basis.solution())

def experiment(medium,mode,seed,scene='dense',custom=False):
    f=(.375,.773,1.,1.3,1.75)[seed%5];q=(1.,1.375,1.75)[(seed//5)%3]
    cal=b.calibration(medium,f,q)
    rng=Random(seed)
    _,_,training=b.pilots(cal,mode)
    # Bind independently shuffled socket labels and independent basis permutations at each factor.
    sockets=[];devices=[];perms=[]
    for i in SLOTS:
        cols=list(range(4));rng.shuffle(cols);perms.append(cols)
        ref=np.asarray(pilot_set())[:,cols]
        addresses=list('abch'+''.join(p for p in b.FEES if b.allow(mode,i,p)))
        if custom:
            # Additional blind trial. Unknown linear mixtures, different in each lane.
            profile=['f','i','j','k','l']
            for name in profile:
                if name not in training:training[name]=np.empty((len(ref),4))
            addresses=profile+['h','H','V']
        rng.shuffle(addresses)
        mapping=dict(zip(rng.sample(range(100,990),len(addresses)),addresses))
        sockets.append(mapping)
        local=[]
        for namecode,t in mapping.items():
            if custom and t in 'fijkl':
                k='fijkl'.index(t)
                basis=[(1,1,1,1),(1,-1,1,-1),(1,1,-1,-1),(1,-1,-1,1),(1,1,1,1)]
                training[t][:,i]=np.asarray(pilot_set())@np.array(basis[k])
            a=learn(namecode,ref,training[t][:,i],rng.randrange(1,250),t not in 'abch')
            if a is not None:local.append(a)
        devices.append(local)
    f0,r0,w=b.scene(scene,seed)
    ph,eps,_=b.acquire(f0,r0,cal)
    out=b.outputs(ph,eps,mode)[0]
    if custom:
        for t in 'fijkl':
            coeff=basis['fijkl'.index(t)]
            out[t]=sum(y*out[v]for v,y in zip('NXYQ',coeff))
    # Only this closure sees unlabelled physical outputs. No noiseless truth is evaluated here.
    drop=[mode=='retry']
    def ask(codes):
        if drop[0]and sockets[1][codes[1]] in 'QKL':
            drop[0]=False
            return None,1
        return float(w@prod(out[sockets[i][a]][:,i]for i,a in enumerate(codes))),None
    summary=choose(devices,b.config(mode)['limit'],ask)
    # Keep the calibrated menu for independent replay, including duplicated rows.
    summary['ports']=[[vars(p) for p in local] for local in devices]
    summary['socketLabels']=[{str(k):v for k,v in row.items()}for row in sockets]
    summary['drive']=f
    summary['q']=q
    # Validation begins after the last decision. The solver never receives this permutation or the target.
    got=summary.pop('result');summary['orders']=perms
    if got is not None:
        truth=b.tensor(b.coords(f0,r0),w).reshape((4,)*4)[np.ix_(*perms)].ravel()
        err=float(np.max(abs(truth-got)))
        require(err<1e-10,('blind',mode,err))
        summary['maxError']=err
    else:summary['maxError']=None
    summary['physical']=[''.join(sockets[i][a] for i,a in enumerate(codes))for codes,_,_ in summary['chosen']]
    return summary
