"""An adaptive mixed-row example on physical, unit-power ensembles.
Both table inputs have strictly positive weights on all 350 component groups.
The exact proof allowing arbitrary deterministic policies is in Interior.lean."""
import bench as b, observe as o
from common import read,pack,compare,require,ROOT
from itertools import product
import sys,random
from blind import Basis
import numpy as np

def path(t,permutation):
    # For the first 174 replies, ask for a difference or sum of adjacent
    # hidden coordinates, plus a known baseline. The last answer sets the
    # sign of the next query, with a safe margin from the threshold.
    out=[]
    for k,(a,c)in enumerate(zip(permutation,permutation[1:])):
        sign=1 if not out or out[-1][3]>0 else -1
        offset=(-1 if k%3==0 else 1)*sign
        y=float(t[a]+sign*t[c]+offset*t[0])
        out.append([int(a),int(c),sign,y])
    return out
def finish(perm,early,scalar):
    # Columns use instrument order. The pilot-calibrated NNNN term is already known.
    # Its sign is reconstructed from the rule, never from the reference launch.
    b=Basis(len(perm));col={v:i for i,v in enumerate(perm)}
    for k,(i,j,z,y)in enumerate(early):
        initial=(-1 if k%3==0 else 1)*z
        state=b.probe({col[i]:1,col[j]:z})
        require(bool(state[0]),'dependent mixed row')
        b.accept(state,y-initial*scalar(0))
    require(len(b.rows)==174 and b.solution() is None,'early closure')
    free=[i for i in range(len(perm)) if i not in b.rows]
    require(len(free)==1,'expected one remaining direction')
    i=free[0]
    last=scalar(perm[i])
    b.accept(b.probe({i:1}),last)
    restored=b.solution()
    require(restored is not None,'incomplete')
    return perm[i],last,restored

def construct():
    perm=[k for k,v in enumerate(o.WORDS)if 'Z' in v]
    random.Random(918).shuffle(perm)
    ref=np.zeros(256,dtype=np.int64);ref[0]=1
    v=ref.copy();v[0]=0;v[perm[0]]=1
    transcript=path(ref,perm)
    for a,c,sign,y in transcript:v[c]=-sign*v[a]
    # Compare 350 times each target in exact integers. The trigger uses only the sign.
    for side in [1,-1]:
        require([[i,j,z,y/350]for i,j,z,y in path(350*ref+side*v,perm)]==transcript,'exact path')
    require(len(transcript)==174 and np.count_nonzero(v)==175,'length')
    return perm,v,transcript

def test(m):
    cal=b.calibration(m)
    perm,v,ref=construct()
    weights=[[],[]];groups=[]
    signs=np.array(list(product([1,-1],repeat=4)))
    for k in perm:
        a=np.zeros((16,4,4));a[:,:,0]=1
        p=np.ones(16)
        for i,c in enumerate(o.WORDS[k]):
            a[:,i,o.AXES.index(c)or 3]=signs[:,i]
            if c!='N':p*=signs[:,i]
        for s in [1,-1]:
            group=a[p==s]
            require(len(group)==8,'component size')
            groups.append(group)
            for idx,side in enumerate([1,-1]):
                w=int(2+side*s*v[k]) # individual weights 1/5600 or 3/5600
                weights[idx].extend([w]*8)
    states=np.concatenate(groups)
    f,r=b.fields(states)
    samples,e,met=b.acquire(f,r,cal)
    require(b.half_test(samples,e)['passed'],'half')
    phases=b.batch(samples)
    tables=[]
    for j,weight in enumerate(weights):
        require(sum(weight)==5600 and min(weight)>0,'unit weights')
        t=b.tensor(phases,np.array(weight)/5600)
        t0=(1 if j==0 else -1)*v/350.
        t0[0]=1
        require(float(max(abs(t-t0)))<1e-11,'measured mixture')
        tables.append(t)
    paths=[path(t,perm)for t in tables]
    require(all(r[:3]==s[:3]==c[:3]for r,s,c in zip(*paths,ref)),'decision drift')
    diff=max(abs(r[3]-s[3])for r,s in zip(*paths))
    require(diff<1e-11 and abs(tables[0][perm[-1]]-tables[1][perm[-1]])>.005,'separation')
    found=[finish(perm,path_t,lambda k:float(t[k]))for t,path_t in zip(tables,paths)]
    require(all(k==perm[-1]for k,last,recovered in found),'unexpected pivot')
    restored=max(float(np.max(abs(t[perm]-solution)))for t,(_,_,solution)in zip(tables,found))
    require(restored<1e-10,'back substitution')
    before=float(max(abs(tables[0][o.ORD[w]]-tables[1][o.ORD[w]])for w in o.BASE))
    require(before<1e-11,'power leak')
    return dict(groups=len(groups),shots=len(states),maxPowerDifference=before,maxAdaptiveDifference=diff,
                hiddenCount=int(np.count_nonzero(abs(tables[0]-tables[1])>1e-6)),
                last=o.WORDS[found[0][0]],lastValues=[k[1]for k in found],maxReconstruction=restored,
                transcript=[[o.WORDS[r[0]],o.WORDS[r[1]],r[2],r[3],s[3]] for r,s in zip(*paths)],
                minimumWeight='1/5600',maximumWeight='3/5600',fit=met)
def run():
    d={m:test(m)for m in ['sound','light']}
    name='adaptive.json'
    compare(d,read(name))
    print('Positive mixtures · 174 adaptive mixed readings',[(k,x['last'],x['lastValues'],x['maxAdaptiveDifference'])for k,x in d.items()])
if __name__=='__main__':run()
