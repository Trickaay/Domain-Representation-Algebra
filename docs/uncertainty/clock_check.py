"""Receiver-side uncertainty on frozen fits from the preceding clock trial."""
from fractions import Fraction
import json
from pathlib import Path
from random import Random
import sys

from observer import cutoff
ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'unpaired'))
from simulate import hide, truth, logs, counts
from solver import vec, unique, residual
sys.path.pop(0)


def score(left,right,labels,transform,clock,tolerance):
    predicted = [(t,vec(transform,x)) for t,x in left]
    def possible(i,j):
        t, x = predicted[i]
        u, y = right[j]
        return (residual(clock,t,u) <= .35 and
                max(abs(float(a)-b) for a,b in zip(x,y)) <= tolerance)
    edges = [(i,j) for i in range(len(left)) for j in range(len(right)) if possible(i,j)]
    return counts(unique(edges),labels)


def run():
    frozen = json.loads((ROOT.parent/'unpaired'/'results.json').read_text('utf8'))['mixed']
    cases = []
    for k,case in enumerate(frozen):
        h = case['first']
        m = tuple(tuple(map(Fraction,row)) for row in h['learned'])
        clock = h['inverse_polynomial'],h['coefficients']
        a,b = logs(k,'mixed',True)
        ground = truth(a,b)
        left,right = sorted(hide(a)),sorted(hide(b))
        rng = Random(5561+k)
        sigma = rng.uniform(.0006,.002)
        def noise():
            return tuple(rng.gauss(0,sigma) for _ in range(4))
        baseline = [noise() for _ in range(199)]
        radius = cutoff([max(map(abs,v)) for v in baseline])
        errors = [noise() for _ in right]
        records = {}
        for name,delta in [('offset',.001), ('random',0), ('both',.001), ('large',.05), ('near',0)]:
            disturbed = []
            for (tick,x),err in zip(right,errors):
                v = tuple(value+(delta if j==0 else 0)+(0 if name=='offset' else err[j])
                          for j,value in enumerate(x))
                disturbed.append((tick,v))
            if name=='near':
                # Add a plausible near twin to one genuine B return. This extra
                # row has no matching A event. Indices of the old rows stay fixed.
                i,j = min(ground)
                t,v = right[j]
                disturbed.append((t+.001,(v[0]+.0001,*v[1:])))
            records[name] = dict(exact=score(left,disturbed,ground,m,clock,0),
                                 learned=score(left,disturbed,ground,m,clock,radius))
        cases.append(dict(radius=round(radius,9), tests=records))
    totals = {key:{mode:[sum(v) for v in zip(*(case['tests'][key][mode] for case in cases))]
                   for mode in ('exact','learned')} for key in cases[0]['tests']}
    return dict(cases=cases,totals=totals)


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    path = ROOT/'clock.json'
    result = run()
    if '--write' in sys.argv:
        path.write_text(json.dumps(result,indent=1)+'\n',encoding='utf8',newline='\n')
    else:
        assert result == json.loads(path.read_text('utf8'))
    print(result['totals'])
