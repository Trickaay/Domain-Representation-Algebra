"""Causal four-lane observer. No access to the simulated field, reference tensor or source labels."""
from dataclasses import dataclass, asdict
from itertools import product
from math import isfinite, fsum, prod
from functools import lru_cache

AXES='NXYZ'
WORDS=tuple(map(''.join,product(AXES,repeat=4)))
ORD={s:i for i,s in enumerate(WORDS)}
BASE=tuple(s for s in WORDS if 'Z' not in s)
SLOTS=tuple(range(4))
FLOOR=.20
TOL=1e-7

def require(yes,why):
    if not yes:
        raise ValueError(str(why))

def pilot_set():
    # Known calibration inputs only, not the target. First six are antipodes.
    return [(1.,1,0,0),(1.,-1,0,0),(1.,0,1,0),(1.,0,-1,0),(1.,0,0,1),(1.,0,0,-1),
            (1.,.48,.64,.6),(1.25,-.6,.8,-.75),(.75,.6,-.36,.27)]

@dataclass(frozen=True)
class Channel:
    name: str
    gain: float
    mix: int
    cost: int
    reason: str
    fit: float

def calibrate(name,values,fee=0):
    """Fit gain and orientation on pilots. Return a library match only on agreement."""
    if values is None:return Channel(name,0.,0,0,'missing',0.)
    p=pilot_set()
    require(len(values)==len(p),'pilot length')
    if not all(isfinite(v) for v in values): return Channel(name,0.,0,0,'invalid',0.)
    n=fsum(values[:6])/6.
    x,y,z=[(values[i]-values[i+1])/2. for i in (0,2,4)]
    raw_error=max(abs(a*n+b*x+c*y+d*z-v) for (a,b,c,d),v in zip(p,values))
    mix=min((0,1,-1),key=lambda m:abs(y-m*z))
    error=max(abs((z*(d+mix*c))-v) for (a,b,c,d),v in zip(p,values))
    if raw_error>TOL:why='pilot mismatch'
    elif abs(z)<1e-10:why='no direction'
    elif error>TOL:why='unmodelled'
    elif abs(z)<FLOOR-1e-12:why='weak'
    else:why='ready'
    # Dimensionless ranking. Prefer small error amplification, simple ports and low motion cost.
    cost=int(1000/abs(z)+.5)+fee+1200*abs(mix) if why=='ready' else 0
    return Channel(name,float(z),int(mix),cost,why,float(error))

def best(catalogue,disabled):
    return tuple(min((c for c in row if c.reason=='ready' and (i,c.name)not in disabled),
                     default=None,key=lambda c:(c.cost,c.name)) for i,row in enumerate(catalogue))

@lru_cache(None)
def expansion(key,mix):
    """Each tilted port supplies Z + m Y after division by signed gain."""
    choices=[[('Z',1),('Y',m)]if a=='Z' and m else [(a,1)] for a,m in zip(key,mix)]
    return tuple((''.join(c for c,_ in t),prod(s for _,s in t))for t in product(*choices))

@dataclass(frozen=True)
class Query:
    key: str
    ports: str
    gain: float
    mix: tuple
    price: int
    @property
    def terms(self):return expansion(self.key,self.mix)

@dataclass(frozen=True)
class Reply:
    value: float
    error: float=0.
@dataclass(frozen=True)
class Lost:
    lane: int

def covered(word,options,simultaneous):
    return word.count('Z')<=simultaneous and all(c!='Z'or options[i] is not None for i,c in enumerate(word))

def offer(word,options):
    active=[options[i] if c=='Z' else None for i,c in enumerate(word)]
    return Query(word,''.join(v.name if v else c for c,v in zip(word,active)),
                 prod(v.gain if v else 1. for v in active),
                 tuple(v.mix if v else 0 for v in active),sum(v.cost for v in active if v))

def priority(q):
    return q.key.count('Z'),q.price,ORD[q.key]

def plan(catalogue,disabled,limit,known):
    """Cheapest calibrated representative per pivot. Complexity depends on the menu, not signal values."""
    options=best(catalogue,disabled)
    rows=[offer(k,options) for k in WORDS if k not in known and covered(k,options,limit)]
    rows.sort(key=priority)
    return rows

class Observer:
    def __init__(self,catalogue,limit=4,existing=None):
        require(len(catalogue)==4 and type(limit)is int and 0<=limit<=4,'configuration')
        self.catalogue=catalogue
        self.limit=limit
        self.known=dict(existing or {})
        require(all(k in ORD and isinstance(r,Reply) and isfinite(r.value) and isfinite(r.error)
                    and r.error>=0 for k,r in self.known.items()),'invalid initial ledger')
        # Express each restored scalar in the independent accepted row basis. This lets
        # correlated repeated use of the same quantity cancel before taking absolute values.
        self.rows=dict(self.known)
        self.weights={k:{k:1} for k in self.known}
        self.initial=len(self.known)
        self.disabled=set()
        self.log=[]
        self.pending=None
        self.reset_plan()
    def reset_plan(self):
        self.queue=iter(plan(self.catalogue,self.disabled,self.limit,self.known))
    def next(self):
        if self.pending is not None:return self.pending
        q=next(self.queue,None)
        if q is not None:
            require(q.key not in self.known and q.terms[0]==(q.key,1),'already known')
            require(all(k in self.known and k.count('Z')<q.key.count('Z') for k,c in q.terms[1:]),'missing dependency')
            self.pending=q
        return q
    def receive(self,r):
        q=self.pending
        require(q is not None,'no outstanding request')
        if isinstance(r,Lost):
            i=r.lane
            require(i in SLOTS and q.key[i]=='Z','invalid refusal')
            tag=(i,q.ports[i])
            require(tag not in self.disabled,'stale refusal')
            self.disabled.add(tag)
            self.pending=None
            self.log.append((q,r,None))
            self.reset_plan()
            return
        require(isinstance(r,Reply) and isfinite(r.value) and isfinite(r.error) and r.error>=0,'bad reading')
        sub=q.terms[1:]
        y=r.value/q.gain
        coeff={q.key:1}
        for k,c in sub:
            for j,z in self.weights[k].items():
                coeff[j]=coeff.get(j,0)-c*z
        coeff={j:s for j,s in coeff.items() if s}
        base=Reply(y,r.error/abs(q.gain))
        def row(j):return base if j==q.key else self.rows[j]
        err=fsum(abs(c)*row(k).error for k,c in coeff.items())
        v=fsum(c*row(k).value for k,c in coeff.items())
        require(isfinite(v) and isfinite(err),'overflow')
        self.rows[q.key]=base
        self.weights[q.key]=coeff
        self.known[q.key]=Reply(v,err)
        self.log.append((q,r,self.known[q.key]))
        self.pending=None
    def finish(self,acquire):
        while (q:=self.next()) is not None:self.receive(acquire(q))
        return self
    def witness(self):
        require(self.next() is None,'not finished')
        missing=[k for k in WORDS if k not in self.known]
        if not missing:return None
        # Every term of every available product is itself structurally accessible.
        options=best(self.catalogue,self.disabled)
        require(all(not covered(k,options,self.limit) for k in missing),'untried coordinate')
        return missing[0]
    def vector(self):
        return [self.known[w].value for w in WORDS] if len(self.known)==len(WORDS) else None

def panel(ports):
    """What an instrument returns for one time-aligned shot, in the same coordinate order."""
    return [prod(ports[i][a]for i,a in enumerate(k))for k in WORDS]
