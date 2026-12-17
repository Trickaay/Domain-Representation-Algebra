"""Separate, exploratory unlabelled search and fixed versus chosen measurement."""
from collections import Counter
import json
from pathlib import Path
from random import Random
from statistics import fmean
import sys

from infer import summarize
from search import PILOT,GRID,search,drift,evaluate,choose
from worlds import direct,settings,N

ROOT = Path(__file__).resolve().parent
RADII = (.57,.90,1.14)
KINDS = ('spherical','hyperbolic','plane','weak')


def errors(stream,n):
    """Raw simultaneous noise shots, independent between channels."""
    rng = Random(stream)
    return {key:[rng.gauss(0,1) for _ in range(n)]
            for key in ('size','forward','reverse','still')}


def calibration(index,j):
    rng = Random(140000+4*index+j)
    return rng.uniform(.003,.014),rng.uniform(.006,.026),rng.uniform(-.12,.12)


def measurement(index,j,k,raw,n):
    s,h = direct(k,RADII[j])
    ds,dh,offset = calibration(index,j)
    levels = dict(size=s,forward=offset+h,reverse=offset-h,still=offset)
    data = {key:[mu+v*(ds if key=='size' else dh) for v in raw[key][:n]] for key,mu in levels.items()}
    (x,dx),(y,dy),_ = summarize(data)
    return x,y,dx,dy


def unlabelled(start):
    groups = []
    for i in range(start,start+60):
        k = Random(280000+i).uniform(-.62,.62)
        groups.append([measurement(i,j,k,errors(320000+4*i+j,128),128) for j in range(3)])
    return groups


def describe(rows):
    def tally(key):
        return {str(k):v for k,v in sorted(Counter(x[key] for x in rows).items())}
    return dict(correct=sum(x['right'] for x in rows),
                wrong_sign=sum(x['false_sign'] for x in rows),
                covered=sum(x['covered'] for x in rows),outcomes=tally('choice'),
                radii=tally('radius'),shots=tally('n'),
                mean_final_shots=round(fmean(x['n'] for x in rows),3),
                mean_half_width=round(fmean(x['width'] for x in rows),7),
                achieved_width=sum(x['width']<=.003 for x in rows))


def experiments(law,compare=False):
    modes = ('equal','adaptive') if compare else ('small','large','adaptive')
    runs = {kind:{mode:[] for mode in modes} for kind in KINDS}
    for i in range(1000,1000+N):
        pilots = [errors(400000+4*i+j,PILOT) for j in range(3)]
        finals = [errors(500000+4*i+j,max(GRID)) for j in range(3)]
        for kind in KINDS:
            k = settings(i)[kind]
            preview = {r:measurement(i,j,k,pilots[j],PILOT) for j,r in enumerate(RADII)}
            proposals = dict(small=(RADII[0],128),large=(RADII[-1],128),
                             adaptive=choose(law,preview))
            if compare:
                proposals = dict(equal=(RADII[-1],760),adaptive=proposals['adaptive'])
            for mode,(r,n) in proposals.items():
                j = RADII.index(r)
                u,du = evaluate(law,measurement(i,j,k,finals[j],n))
                w = 3*du
                choice = ('positive' if u>w else 'negative' if u < -w else
                          'flat-compatible' if abs(u)+w<=.005 else 'unresolved')
                right = choice==('positive' if k>0 else 'negative' if k<0 else 'flat-compatible')
                runs[kind][mode].append(dict(choice=choice,right=right,covered=abs(u-k)<=w,
                    width=w,radius=r,n=n,false_sign=not right and choice in ('negative','positive')))
    summary = {kind:{mode:describe(rows) for mode,rows in trials.items()} for kind,trials in runs.items()}
    if compare:
        for kind,trial in runs.items():
            case = summary[kind]
            case['fixed_only'] = sum(a['right'] and not b['right'] for a,b in zip(trial['equal'],trial['adaptive']))
            case['adaptive_only'] = sum(b['right'] and not a['right'] for a,b in zip(trial['equal'],trial['adaptive']))
        assert sum(case['adaptive']['mean_final_shots']+3*PILOT for case in summary.values())==4*760
    return summary


def run():
    train,test = unlabelled(200),unlabelled(300)
    crossed = [[(a[0],b[1],a[2],b[3]) for a,b in zip(g1,g2)]
               for g1,g2 in zip(train,train[1:]+train[:1])]
    result = dict(training=search(train),mismatched=search(crossed))
    law = result['training']['selected']
    if law is not None:
        held = drift(law,test)
        result['validation'] = round(held,6)
        if held<=3 and law==[2,-1,2]:
            result['measurements'] = experiments(law)
    return result


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    path = ROOT/'adaptive.json'
    record = run()
    if '--write' in sys.argv:
        path.write_text(json.dumps(record,indent=1)+'\n',encoding='utf8',newline='\n')
    else:
        assert record==json.loads(path.read_text('utf8'))
    print({k:v for k,v in record.items() if k!='measurements'})
    for name,trial in record.get('measurements',{}).items():
        print(name,trial['adaptive'])
