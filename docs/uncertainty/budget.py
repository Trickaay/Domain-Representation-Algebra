"""Fixed budgets on fresh worlds. See BUDGET.md for the prespecified grid."""
from collections import Counter
import json
from math import sqrt
from statistics import fmean
import sys

from observer import STAGES, LIVE, MENU, BATCH, REPEATS, PILOT, observe, features
from run import ROOT, WORLDS, instrument, apparatus

SIZES = (16,64,256,1024)
SETTINGS = (LIVE,*MENU)
N = PILOT+REPEATS*BATCH
CONTROLS = 8


def pooled(sample):
    null = fmean(sample(0,0,PILOT))
    drive = fmean(sample(1,0,PILOT))
    aux = fmean(sample(0,1,PILOT))
    ref = (drive-null)/(aux-null)
    summaries = {}
    for p,q in SETTINGS:
        x = sample(p,q*ref,N)
        mu,sd = features(x)
        summaries[p,q] = (mu,sd**2,fmean((a-mu)**4 for a in x))
    return ref,summaries


def bands(summary,n):
    ref,moments = summary
    f = 1/n+1/N
    return ref,{k:(mu,3*sqrt(v*f),sqrt(v+3*sqrt(max(0,m4-v*v)*f)))
                for k,(mu,v,m4) in moments.items()}


def run():
    grid = {str(n):{mode:Counter(correct=0,wrong=0,quiet=0,unresolved=0,shots=0)
                    for mode in ('stable','shift','scatter')} for n in SIZES}
    for k in range(WORLDS):
        world = apparatus(10000+k)
        ref,summary = pooled(instrument(world,'flat',800000+k))
        cals = {n:bands((ref,summary),n) for n in SIZES}
        def trial(group,index,mode=None,stage=None,amount=0):
            # No access to group, stage, truth or budget comparisons in observe().
            streams = {}
            def sample(p,q,n):
                key = (p,int(q!=0))
                assert q == key[1]*ref
                if key not in streams:
                    seed = 900000+100*k+8*index+SETTINGS.index(key)
                    get = instrument(world,'flat',seed,mode,stage,amount)
                    streams[key] = get(p,q,max(SIZES))
                return streams[key][:n]
            for n in SIZES:
                result,path = observe(cals[n],sample,n)
                counts = grid[str(n)][group]
                counts['shots'] += len(path)*n
                if result in ('quiet','unresolved'):
                    counts[result] += 1
                else:
                    counts['correct' if mode and result==mode+'_'+stage else 'wrong'] += 1
            return streams[LIVE]
        for i in range(CONTROLS):
            trial('stable',i)
        for i,(mode,amount) in enumerate([('shift',.45*(-1 if k%2 else 1)),('scatter',.75)]):
            histories = [trial(mode,CONTROLS+i,mode,stage,amount) for stage in STAGES]
            assert histories[0]==histories[1]==histories[2]
    first = {}
    for mode in ('shift','scatter'):
        first[mode] = next((n for n in SIZES
            if grid[str(n)][mode]['correct'] >= .90*3*WORLDS
            and grid[str(n)][mode]['wrong'] <= .02*3*WORLDS
            and grid[str(n)]['stable']['quiet'] >= .98*CONTROLS*WORLDS),None)
    return dict(grid=grid,first_qualifying=first)


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    path = ROOT/'budget.json'
    r = run()
    if '--write' in sys.argv:
        path.write_text(json.dumps(r,indent=1)+'\n',encoding='utf8',newline='\n')
    else:
        assert r == json.loads(path.read_text('utf8'))
    print(r)
