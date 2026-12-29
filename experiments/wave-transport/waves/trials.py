"""The test harness keeps the launches out of both decision loops."""
import bench as b, observe as o
from common import require,near,clock
import sync
import blind
from itertools import product
from collections import Counter
from math import sin,pi,prod
from dataclasses import asdict
import numpy as np

MEDIA=('sound','light')
GAPS=(0.,2/11,4/11,.1,.875)
DRIVES=(.25,.735,1.,1.423,2.)
INDICES=(1.,11/8,7/4)
RANKS={'power':81,'lost':192,'triple':255,'bad':192}
FILL=[81,108,54,12,1]
def code(z):
    return {w:[r.value,r.error]for w,r in z.items()}
def event(q,r,x):
    return dict(target=q.key,ports=q.ports,gain=q.gain,mix=list(q.mix),cost=q.price,
                lower=list(q.terms[1:]),lost=r.lane if x is None else None,
                raw=[r.value,r.error]if x else None,solved=[x.value,x.error]if x else None)
def info(frame):
    s=np.moveaxis(frame,2,0)
    return [[[complex(z).real,complex(z).imag]for z in a]for a in s[:,0]]
def solve(medium,mode='normal',scene='dense',seed=9108,f=1.,q=1.375,gap=2/11,noise=0.,save=False):
    cal=b.calibration(medium,f,q,gap)
    cats,meta,pilots=b.pilots(cal,mode)
    orig=b.config(mode)
    f0,r0,w=b.scene(scene,seed)
    ph,eps,fits=b.acquire(f0,r0,cal,noise,mode=='audit')
    lanes,ids=sync.make(ph)
    lanes[1].reverse()   # Arrival order differs from acquisition order.
    ph=np.asarray(sync.align(lanes,ids))
    vals,errs=b.outputs(ph,eps,mode)
    existing=b.initial(ph,eps,w,orig['start'])
    meter=b.ScalarMeter(vals,errs,w,orig['refusal'])
    planner=o.Observer(cats,orig['limit'],existing).finish(meter)
    rival=planner.witness()
    rank=len(planner.known)
    # Independent post-test. No input to the scalar planner is derived from truth.
    target=b.tensor(b.coords(f0,r0),w)
    errors={k:abs(v.value-target[o.ORD[k]])for k,v in planner.known.items()}
    worst=float(max(errors.values()))
    require(rank==RANKS.get(mode,256),(rank,medium,mode))
    require((planner.vector()is None)==(rival is not None)==(rank<256),'unresolved ledger')
    require(max(errors[k]-v.error for k,v in planner.known.items())<1e-12,'uncertainty budget')
    require(noise or worst<2e-10,(mode,worst))
    refused=sum(x is None for _,_,x in planner.log)
    require(refused==int(mode=='retry') and planner.initial+meter.attempts-refused==rank,'accounting')
    for row in cats:
        for v in row:
            if v.name=='V'and mode!='power':require(v.reason=='pilot mismatch','nonlinear port')
            if v.name=='H'and mode not in ('audit','power'):require(v.reason=='no direction','blind half')
    if mode=='retry':
        require(all(q.ports[1]!='Q'for q,r,x in planner.log if x is not None),'reuse')
    audit=None if mode=='power'else b.half_test(ph,eps)
    if audit is not None:require(audit['passed']==(mode!='audit'),'half audit')
    if mode=='audit':require(audit['max']>.04,'weak adversary')
    if mode=='normal':
        # Reference instrument with shared synchronized streams. Same shot, no averaging first.
        raw=b.batch(ph)
        batchError=float(np.max(abs(b.tensor(raw,w)-target)))
        if not noise:require(batchError<2e-10,'batch')
    else:batchError=None
    counts=[sum(k.count('Z')==j for k in planner.known) for j in range(5)]
    if rank==256:require(counts==FILL,'direction multiplicities')
    msg=dict(medium=medium,mode=mode,scene=scene,seed=seed,conditions=[f,q,gap,noise],
        rank=rank,counts=counts,initial=len(existing),attempts=meter.attempts,refused=refused,
        report=('held' if audit and not audit['passed'] else 'complete' if rank==256 else 'incomplete'),
        witness=rival,shots=len(w),half=audit,streamError=batchError,maxError=worst,fit=fits,
        bound=max(v.error for v in planner.known.values()),calibration=meta,
        ports=[''.join(v.name for v in row if v.reason=='ready') for row in cats],
        chosen=[v.name if v else None for v in o.best(cats,planner.disabled)])
    if save:
        msg.update(existing=code(existing),log=[event(*step)for step in planner.log],
                   calibrated=[[asdict(v) for v in row]for row in cats],
                   units=cal,firstShot=info(ph)if mode!='power'else None)
    return msg
def pair(m):
    records=[solve(m,scene=s,save=True)for s in ('even','odd')]
    recovered=[]
    for a in records:
        tab=dict(a['existing'])
        tab.update({k['target']:k['solved'] for k in a['log']})
        recovered.append([tab[v][0]for v in o.WORDS])
        require(a['log'][-1]['target']=='ZZZZ','last request')
    delta=np.abs(np.subtract(*recovered))
    first=float(max(delta[:-1]));near(first,0.)
    for u,n in zip(recovered,(1,-1)):near(u[-1],n)
    # At the level of complex wave signals, the half step reverses both travelling choices.
    # Only the sign of the quarter-wave area diagnoses direction.
    require(all(x['ports']==y['ports']for x,y in zip(records[0]['log'],records[1]['log'])),'path')
    return dict(shared=255,maxDifference=first,last=[u[-1]for u in recovered],
                blocked=solve(m,'triple','even')['witness'],trace=records)
def sweep(m):
    grid=[];noisy=[]
    for k,(f,q,gap)in enumerate(product(DRIVES,INDICES,GAPS)):
        for scene in ('dense','mixed','travelling','standing'):
            rec=solve(m,scene=scene,seed=7054+k,f=f,q=q,gap=gap)
            if scene=='standing':require(rec['half']['nodes']>=1,'standing node')
            sel=rec['chosen'][0]
            if abs(sin(2*pi*f*q*gap))<.2-1e-9:require(sel!='G','blind gap')
            if abs(f*q*gap-0.25)<1e-12:require(sel=='G','hit')
            grid.append(rec)
        if k%4==2:
            for mode in ('normal','tilted','reversed','weak'):
                noisy.append(solve(m,mode,'mixed',6841+k,f,q,gap,1e-4))
    def stats(a):
        def maximum(f):return float(max(f(x)for x in a))
        return dict(trials=len(a),maxError=maximum(lambda x:x['maxError']),
                    streamError=maximum(lambda x:x['streamError']or 0),guard=maximum(lambda x:x['bound']),
                    half=maximum(lambda x:x['half']['max']),fit=maximum(lambda x:x['fit']['error']),
                    logical=sum(x['fit']['logical']for x in a),traces=sum(x['fit']['traces']for x in a),
                    ports=dict(Counter(r['chosen'][0]for r in a)))
    return dict(clean=stats(grid),noisy=stats(noisy)),dict(clean=grid,noisy=noisy)

def algebra():
    from math import comb
    # Independent integer check of the complete power / direction matrix. The
    # number of terms and all entries are below 256, far from machine overflow.
    M=np.array([[1,1,0,0],[1,-1,0,0],[1,0,1,0],[0,0,0,1]],dtype=np.int64)
    V=np.array([[1,1,0,0],[1,-1,0,0],[-1,-1,2,0],[0,0,0,2]],dtype=np.int64)
    def kron4(a):return np.kron(np.kron(a,a),np.kron(a,a))
    A=kron4(M);B=kron4(V);I=np.eye(256,dtype=np.int64)
    require(np.array_equal(A@B,16*I) and np.array_equal(B@A,16*I),'inverse')
    # Full span of positive physically allowed local launch examples, up to a common normalization.
    P=np.array([[1,0,0,1],[1,0,0,-1],[1,1,0,0],[1,0,1,0]],dtype=np.int64)
    D=np.array([[1,1,0,0],[-1,-1,2,0],[-1,-1,0,2],[1,-1,0,0]],dtype=np.int64)
    require(np.array_equal(kron4(D)@kron4(P),16*I),'pure span')
    cal=b.calibration('sound')
    cols=b.pilots(cal,'tilted')[0]
    profile=[]
    # Each cap and each subset of functioning directional ports. Arbitrary signed
    # integer coefficients, not an estimator relying on factorization of the target.
    vals=np.random.default_rng(992).integers(-131,132,256)
    for bits,cap in product(range(16),range(5)):
        rows=[row if bits&(1<<j) else ()for j,row in enumerate(cols)]
        ledger=o.Observer(rows,cap)
        def ask(q):
            return o.Reply(q.gain*sum(int(vals[o.ORD[k]])*c for k,c in q.terms))
        ledger.finish(ask)
        marker=ledger.witness()
        n=bits.bit_count()
        expected=sum(comb(n,j)*3**(4-j)for j in range(cap+1))
        require(len(ledger.known)==expected,(bits,cap,'coverage'))
        require(all(abs(r.value-vals[o.ORD[k]])<1e-9 for k,r in ledger.known.items()),'signed table')
        if marker:
            require(all(marker not in dict(q.terms) for q,_,_ in ledger.log),'witness')
        info=dict(mask=bits,cap=cap,rank=expected,witness=marker)
        if expected==256:
            raw=np.zeros_like(I);inv=np.zeros_like(I)
            for q,_,_ in ledger.log:
                for k,c in q.terms:raw[o.ORD[q.key],o.ORD[k]]=c
            for w,d in ledger.weights.items():
                for k,c in d.items():inv[o.ORD[w],o.ORD[k]]=c
            require(np.array_equal(raw@inv,I) and np.array_equal(inv@raw,I),'row inverse')
            info.update(maxTerms=int(np.max(np.count_nonzero(raw,axis=1))),inverted=True)
        profile.append(info)
    require(profile[-1]['maxTerms']==16,'all four tilted')
    return profile

def contrasts(m):
    # Show why the order of multiplication and averaging matters.
    result={}
    for scene in b.SCENES:
        f,r,w=b.scene(scene)
        v=b.coords(f,r)
        good=b.tensor(v,w)
        unsuitable=b.tensor(np.einsum('s,sij->ij',w,v)[None,:,:],np.ones(1))
        result[scene]=float(max(abs(good-unsuitable)))
    require(result['dense']>1e-5 and result['product']<1e-10,'product failure')
    near(result['even'],1);near(result['odd'],1)
    # Synchronous time slips leave independent local means unchanged.
    f,r,w=b.scene('even')
    ph,eps,_=b.acquire(f,r,b.calibration(m))
    a=b.batch(ph);shuffled=a.copy();shuffled[:,3]=a[::-1,3]
    before=b.tensor(a,w);after=b.tensor(shuffled,w)
    d=float(np.max(abs(np.mean(a,axis=0)-np.mean(shuffled,axis=0))))
    near(d,0.)
    require(abs(before[-1]-after[-1])>1.9,'phase-alignment adversary')
    lanes,ids=sync.make(ph)
    lanes[3].reverse()
    repaired=b.tensor(b.batch(np.asarray(sync.align(lanes,ids))),w)
    require(np.array_equal(repaired,before),'ID repair')
    refused=[]
    for cause in ('missing','duplicate','wrong ID','clock skew'):
        l,t=sync.make(ph);x,y,z=l[3][0]
        if cause=='missing':l[3].pop(0)
        if cause=='duplicate':l[3].append((x,y,z))
        if cause=='wrong ID':l[3][0]=('unknown',y,z)
        if cause=='clock skew':l[3][0]=(x,y+.02,z)
        try:sync.align(l,t)
        except ValueError:refused.append(cause)
    require(len(refused)==4,'sync failed open')
    return dict(meanFailure=result,scrambled=[float(before[-1]),float(after[-1])],marginalDifference=d,
                repaired=float(repaired[-1]),rejected=refused)

def anonymous(m):
    out=[];examples={}
    for seed in (9122,10471,3033):
        for mode in ('normal','reversed','retry','tilted','lost','power','bad','triple','weak','blend'):
            custom=mode=='blend'
            a=blind.experiment(m,'normal'if custom else mode,seed,'dense',custom)
            require(a['base']==(1 if custom else 81) and a['rank']==RANKS.get(mode,256),('anon',mode,a['rank']))
            require(len(a['chosen'])==a['rank'] and len(a['refused'])==int(mode=='retry'),'ledger')
            if seed==9122:examples[mode]=a
            out.append(dict(mode=mode,seed=seed,first=a['physical'][0],last=a['physical'][-1],
                            refused=len(a['refused']),**{k:a[k]for k in ('drive','q','menu','rank','base','screened','maxError','witness')}))
    require(len({a['first'] for a in out})>=2,'permutation')
    return out,examples

def guards():
    cats=b.pilots(b.calibration('sound'),'normal')[0]
    answers=[]
    def fail(name,fn):
        try:fn()
        except ValueError:answers.append(name)
        else:raise AssertionError(name)
    fail('bad ledger',lambda:o.Observer(cats,4,{'NNNN':o.Reply(float('nan'))}))
    a=o.Observer(cats)
    fail('unsolicited',lambda:a.receive(o.Reply(1.)))
    q=a.next()
    fail('bad refusal',lambda:a.receive(o.Lost(2)))
    fail('bad reply',lambda:a.receive(o.Reply(float('inf'))))
    fail('negative bound',lambda:a.receive(o.Reply(1.,-1.)))
    require(a.next()==q and len(a.known)==0,'state advanced')
    a.receive(o.Reply(0.))
    require(a.known['NNNN']==o.Reply(0.) and a.next().key!='NNNN','measured zero')
    fail('premature completion',a.witness)
    for x in [o.calibrate('p',[float('nan')]*9),o.calibrate('p',None)]:
        require(x.reason!='ready','disabled')
    fail('shape',lambda:o.calibrate('p',[1.]))
    return answers

def isolated(m):
    """Construct two physical wave ensembles for EVERY omitted coordinate.
    NNNN uses variable total power. Other pairs have unit total power at every lane."""
    cal=b.calibration(m)
    signs=np.array(list(product([1,-1],repeat=4)))
    pairs=[]
    for u,k in enumerate(o.WORDS):
        amplitudes=np.zeros((16,4,4))
        amplitudes[:,:,0]=1
        parity=np.ones(16)
        for i,a in enumerate(k):
            j=o.ORD['NNN'+a]
            amplitudes[:,i,j or 3]=signs[:,i]
            if a!='N':parity*=signs[:,i]
        if u:
            groups=[amplitudes[parity==z]for z in (1,-1)]
        else:
            brighter=amplitudes.copy()
            brighter[:,0,:]*=3
            groups=[brighter,amplitudes]
        seen=[];worst=0.
        for group in groups:
            f,r=b.fields(group)
            ph,e,_=b.acquire(f,r,cal)
            require(b.half_test(ph,e)['passed'],'half check')
            w=np.ones(len(group))/len(group)
            actual=b.tensor(b.batch(ph),w)
            expected=b.tensor(group,w)
            worst=max(worst,float(max(abs(actual-expected))))
            seen.append(actual)
        diff=seen[0]-seen[1]
        shared=float(max(abs(np.delete(diff,u))))
        near(shared,0.);near(diff[u],2.);near(worst,0.)
        pairs.append(dict(word=k,left=float(seen[0][u]),right=float(seen[1][u]),
                         shared=shared,maxError=worst,shots=len(groups[0])))
    return pairs

def retained(m):
    """Reading budget for a second instrument. It can store synchronized phasors.
    O is the reference on every lane. One Q and one separate H needed per
    lane in this protocol. Each request returns a whole aligned lane stream."""
    cal=b.calibration(m)
    f,r,w=b.scene('mixed')
    ph,eps,_=b.acquire(f,r,cal)
    truth=b.tensor(b.coords(f,r),w)
    tight=0.;trials=0
    examples=[]
    for qmask,hmask in product(range(16),repeat=2):
        seen={(i,0) for i in o.SLOTS}
        for t,mask in [(1,qmask),(2,hmask)]:
            seen.update((i,t) for i in o.SLOTS if mask&(1<<i))
        required=[(i,j) for j in (1,2)for i in o.SLOTS if (i,j)not in seen]
        store={a:ph[:,a[0],a[1]]for a in seen}
        for i,j in required:store[i,j]=ph[:,i,j]
        usable=np.stack([np.stack([store[i,j]for j in range(3)],axis=-1)for i in o.SLOTS],axis=1)
        require(b.half_test(usable,eps)['passed'],'retained half')
        z=b.tensor(b.batch(usable),w)
        tight=max(tight,float(max(abs(z-truth))))
        require(len(required)==8-qmask.bit_count()-hmask.bit_count(),'duplicate')
        if (qmask,hmask)in ((0,0),(15,15),(15,0),(3,7)):
            examples.append(dict(quarter=qmask,half=hmask,required=required))
        trials+=1
    near(tight,0.)
    return dict(masks=trials,maxError=tight,examples=examples)

def support():
    # All-integer matrix orthogonality of local N±Z and the three other pairs.
    d=np.array([[[1,0,0,1],[1,0,0,-1]],[[1,1,0,0],[1,-1,0,0]],
                [[1,0,1,0],[1,0,-1,0]],[[1,0,0,1],[1,0,0,-1]]])
    W=d[:,0]+d[:,1]*np.array([[1],[-1],[-1],[-1]])
    require(np.array_equal(W,2*np.eye(4,dtype=int)),'local axes')
    return W.tolist()
