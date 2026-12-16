"""Matched synthetic interventions. Python 3.10+, standard library only."""
from collections import Counter,defaultdict
import json
from pathlib import Path
from random import Random
from statistics import fmean
import sys

from observer import (STAGES, LIVE, MENU, BATCH, PILOT, REPEATS, calibrate,
                      observe, design, signature, features)
from geometry import read, witness

ROOT = Path(__file__).resolve().parent
WORLDS = 160
QUIET = 32


def apparatus(k):
    rng = Random(71500+k)
    return (rng.uniform(-.13,.13),rng.uniform(.55,1.25),
            rng.uniform(.65,1.25),10**rng.uniform(-2.1,-1.15))


def instrument(world, chart, seed, mode=None, stage=None, strength=0):
    b,g,s,sigma = world
    rng = Random(seed)
    # Disturbance draws and receiver noise are independent. Reset seeds when
    # comparing hidden causes so ordinary-operation histories are identical.
    disturbance = Random(seed+5000001)
    def sample(p,q,n):
        mu = b+g*(s*p+q)
        weight = {'reader':1, 'interaction':p+q/s, 'system':p,
                  'faulty':p+2*q/s, None:0}[stage]
        offset = weight*strength*sigma
        answer = []
        for _ in range(n):
            change = offset*disturbance.gauss(0,1) if mode=='scatter' else offset
            answer.append(read(mu+change+rng.gauss(0,sigma),chart))
        return answer
    return sample


def simulate(chart):
    rows = defaultdict(Counter)
    costs = defaultdict(Counter)
    coverage = Counter()
    relative = []
    examples = {}
    one_by_one = []
    for k in range(WORLDS):
        world = apparatus(k)
        reference, bands = cal = calibrate(instrument(world,chart,1000+k))
        relative.append(abs(reference/world[2]-1))
        for j in range(QUIET):
            result,path = observe(cal,instrument(world,chart,10000+100*k+j))
            rows['quiet'][result] += 1
            costs['quiet'][len(path)-1] += 1
            _,step,width,scatter,upper = path[0]
            coverage['mean'] += abs(step)<=width
            coverage['scatter'] += scatter<=upper
            coverage['joint'] += abs(step)<=width and scatter<=upper
        decisions = []
        for mode, label, factor, base in [('shift','clear',2,50000),('shift','weak',.45,51000),
                                          ('scatter','clear',3,52000),('scatter','weak',.75,53000)]:
            amount = factor*(-1 if mode=='shift' and k%2 else 1)
            seen = []
            for stage in STAGES:
                name = label+'_'+mode+'_'+stage
                result,path = observe(cal,instrument(world,chart,base+k,mode,stage,amount))
                seen.append(path[0])
                decisions.append(result)
                rows[name][result] += 1
                costs[name][len(path)-1] += 1
                if k==0 and label=='clear':
                    examples[name] = dict(decision=result,trace=[
                        [list(setting),*[round(v,7) for v in vals]] for setting,*vals in path])
            assert seen[0]==seen[1]==seen[2]
        result,path = observe(cal,instrument(world,chart,50000+k,'shift','faulty',2*(-1 if k%2 else 1)))
        rows['faulty_reference'][result] += 1
        costs['faulty_reference'][len(path)-1] += 1
        one_by_one.append(decisions)
    return dict(outcomes={k:dict(sorted(v.items())) for k,v in rows.items()},
                costs={k:{str(h):n for h,n in sorted(v.items())} for k,v in costs.items()},
                example=examples, coverage=dict(coverage), quiet_total=WORLDS*QUIET,
                mean_abs_relative_reference_error=round(fmean(relative),7)),one_by_one


def summarize(d):
    out = {}
    for label in ('clear_shift','clear_scatter','weak_shift','weak_scatter'):
        v = Counter(correct=0, wrong=0, quiet=0, unresolved=0, extra_batches=0)
        for stage in STAGES:
            name = label+'_'+stage
            for predicted,n in d['outcomes'][name].items():
                if predicted in ('quiet','unresolved'):
                    v[predicted] += n
                else:
                    v['correct' if predicted==name.split('_',1)[1] else 'wrong'] += n
            v['extra_batches'] += sum(int(h)*n for h,n in d['costs'][name].items())
        out[label] = dict(v)
    return out


def run():
    policy = {}
    for mode in ('shift','scatter'):
        tree = design(mode)
        restricted = design(mode,tuple(s for s in MENU if s[1]==0))
        assert restricted is None
        fractional = design(mode,MENU+((.5,.25),))
        policy[mode] = dict(depth=tree[0],sum_depths=tree[1],first=list(tree[2]),
                            restricted='unresolved',fractional_depth=fractional[0],
                            signatures={str(p):[signature(k,p,mode) for k in STAGES]
                                        for p in MENU+((.5,.25),)})
    result = dict(worlds=WORLDS,batch=BATCH,quiet_per_world=QUIET,
                  baseline_shots=3*PILOT+(1+len(MENU))*(PILOT+REPEATS*BATCH),
                  design=policy,geometry=witness())
    history = {}
    for chart in ['flat','ball','raw']:
        d,history[chart] = simulate(chart)
        d['summary'] = summarize(d)
        result[chart] = d
    result['ball_disagreements'] = sum(a!=b for x,y in zip(history['flat'],history['ball'])
                                       for a,b in zip(x,y))
    result['raw_disagreements'] = sum(a!=b for x,y in zip(history['flat'],history['raw'])
                                      for a,b in zip(x,y))
    return result


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    path = ROOT/'results.json'
    r = run()
    if '--write' in sys.argv:
        path.write_text(json.dumps(r,indent=1)+'\n',encoding='utf8',newline='\n')
    else:
        assert r == json.loads(path.read_text('utf8')), 'Record differs'
    print('Replayed 160 synthetic worlds in three readout conventions.')
