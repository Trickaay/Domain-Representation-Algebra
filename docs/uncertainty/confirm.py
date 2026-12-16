"""Exploratory follow-up. The initial trials and stored outcomes stay unchanged."""
from collections import Counter, defaultdict
import json
import sys

from observer import STAGES, BATCH, calibrate, observe, features
from run import ROOT, WORLDS, QUIET, instrument, apparatus, summarize


def confirm(cal, decision, trace, repeat, challenge):
    if decision in ('quiet','unresolved'):
        return decision, 0
    again,path = observe(cal,repeat)
    cost = len(path)
    if again != decision:
        return 'unresolved', cost
    if decision == 'shift_reader':
        _,delta,radius,_,_ = trace[0]
        mu,width,upper = cal[1][0,0]
        mean,sd = features(challenge(0,0,BATCH))
        cost += 1
        if sd > upper or abs(mean-mu) <= width or abs(mean-mu-delta) > width+radius:
            return 'unresolved', cost
    return decision,cost


def run():
    before,after,costs = (defaultdict(Counter) for _ in range(3))
    for k in range(WORLDS):
        world = apparatus(k)
        cal = calibrate(instrument(world,'flat',1000+k))
        def trial(name,seed,*args):
            def fresh(offset):
                return instrument(world,'flat',seed+offset,*args)
            first,trace = observe(cal,fresh(0))
            final,additional = confirm(cal,first,trace,fresh(200000),fresh(300000))
            before[name][first] += 1
            after[name][final] += 1
            costs[name][str(len(trace)-1+additional)] += 1
        for j in range(QUIET):
            trial('quiet',10000+100*k+j)
        for mode,label,factor,base in [('shift','clear',2,50000), ('shift','weak',.45,51000),
                                       ('scatter','clear',3,52000), ('scatter','weak',.75,53000)]:
            amount = factor*(-1 if mode=='shift' and k%2 else 1)
            for stage in STAGES:
                trial(label+'_'+mode+'_'+stage,base+k,mode,stage,amount)
        trial('faulty_reference',50000+k,'shift','faulty',2*(-1 if k%2 else 1))
    saved = json.loads((ROOT/'results.json').read_text('utf8'))['flat']
    assert before == saved['outcomes']
    results = dict(outcomes=dict(after),costs=dict(costs))
    results['summary'] = summarize(results)
    return results


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    path = ROOT/'confirmation.json'
    r = run()
    if '--write' in sys.argv:
        path.write_text(json.dumps(r,indent=1)+'\n',encoding='utf8',newline='\n')
    else:
        assert r == json.loads(path.read_text('utf8'))
    print(r['summary'])
    for key in ('quiet','faulty_reference'):
        print(key,r['outcomes'][key],r['costs'][key])
