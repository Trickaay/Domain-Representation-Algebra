"""Shared I/O for replay. No download or dynamic import of archived programs."""
from pathlib import Path
import json,os,hashlib,math,cmath
from observe import require
ROOT=Path(__file__).resolve().parent
def read(p):
    return json.loads((ROOT/p).read_bytes())
def pack(obj,compact=False):
    return (json.dumps(obj,ensure_ascii=False,sort_keys=True,allow_nan=False,
                       indent=None if compact else 1,separators=(',',':')if compact else None)+'\n').encode()
def sha(p):
    return hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
def near(a,b,bound=2e-10):
    d=abs(a-b)
    require(math.isfinite(d) and d<=bound,(a,b,d,bound))
    return d
def compare(a,b,path='root'):
    if type(b) is float and type(a)in (float,int):
        require(math.isfinite(a) and abs(a-b)<2e-10*max(1,abs(b)),(path,a,b))
    elif isinstance(b,dict):
        require(type(a)is dict and set(a)==set(b),path)
        for k in b:compare(a[k],b[k],f'{path}/{k}')
    elif isinstance(b,list):
        require(type(a)is list and len(a)==len(b),path)
        for i,(x,y) in enumerate(zip(a,b)):compare(x,y,f'{path}/{i}')
    else:require(type(a)is type(b) and a==b,(path,a,b))
def count(z):
    v=[cmath.phase(x.conjugate()*y)/math.tau for x,y in zip(z,z[1:]+z[:1])]
    n=math.fsum(v)
    if min(map(abs,z))<=1e-7 or max(map(abs,v))>=.47 or abs(n-round(n))>1e-7:return None
    return round(n)

def register(row,phase=1,reverse=False):
    def turn(points):
        z=[complex(x,y)*phase for x,y in points]
        return [z[0]]+z[1:][::-1]if reverse else z
    s=turn(row[0])
    direct=count(turn(row[1]))
    w=[count(s[::skip])for skip in (8,4,2,1)]
    signs=[(a>0)-(a<0)if a is not None and a==b==direct else None for a,b in zip(w,w[1:])]
    return dict(counts=w,edge=direct,sign=signs)
def clock():
    results={}
    for k,row in read('rings.json').items():
        a=register(row)
        for reverse in (False,True):
            for r in (1,-1,1j,-1j,cmath.exp(.3j)):
                b=register(row,r,reverse)
                require(b['sign']==[(-x if reverse else x) if x!=None else None for x in a['sign']],k)
        results[k]=a
    require(results['24']['sign']==[1,1,1] and results['28']['sign']==[None,None,1] and
            results['10']['sign']==[0,0,0] and results['1']['sign']==[None]*3,'sign control')
    return results
