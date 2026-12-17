"""Execute the paired experiments. Only the scorer receives true curvatures."""
from collections import Counter
from math import pi,cos
from pathlib import Path
from statistics import fmean
import json,sys
from observer import (affine,apply,det,forecast,gap,interpret,pattern,product,translate)
from lab import direct,quarter,record,world

ROOT = Path(__file__).resolve().parent
N = 120
MODES = ('clean','noisy','reader','site','partial','copy','remount')


def solve(anchors,data):
    before,after = data
    # A learns B→A on the first events. B learns A→B on different events.
    maps,first,forecasts = [None]*2,[None]*2,[None]*2
    for j in (0,1):
        ix = slice(3*j,3*j+3)
        maps[j],first[1-j],forecasts[j] = forecast(
            anchors[1-j][ix],anchors[j][ix],before[1-j])
    held = [abs(translate(maps[j],u)-v) for j in (0,1)
            for u,v in zip(anchors[1-j][6:],anchors[j][6:])]
    baseline = [abs(u-v) for u,v in zip(anchors[0][6:],anchors[1][6:])]
    loopback = [abs(translate(maps[0],translate(maps[1],v))-v) for v in anchors[0][6:]]
    # Only now do we read post-swap packets.
    last = [interpret(r) for r in after]
    errors = [gap(forecasts[j],last[j]['odd']) for j in (0,1)]
    unchanged = [gap(first[1-j]['odd'],last[j]['odd']) for j in (0,1)]
    diff = [abs(first[1-j]['x']-last[j]['x']) for j in (0,1)]
    agrees = [diff[j]<= (first[1-j]['width']**2+last[j]['width']**2)**.5 for j in (0,1)]
    return dict(visits=first+last,held=held,baseline=baseline,loopback=loopback,
                operator=errors,unaligned=unchanged,difference=diff,agrees=agrees,
                parity=[1 if det(m[0])>0 else -1 for m in maps],
                pattern=pattern(first,last),maps=maps)


def example(result,truth):
    def describe(u):
        return {k:(round(v,6) if isinstance(v,float) else v)
                for k,v in u.items() if k!='odd'}
    def describe_map(pair):
        (a,b),c = pair
        return [[round(x,6) for x in row] for row in ((a.real,b.real,c.real),(a.imag,b.imag,c.imag))]
    return dict(truth=[round(v,6) for v in truth],visits=list(map(describe,result['visits'])),
                maps=list(map(describe_map,result['maps'])),pattern=result['pattern'],
                operator=[round(x,6) for x in result['operator']])


def summarize(rows):
    flat = lambda key:[v for r in rows for v in r[key]]
    avg = lambda key:round(fmean(flat(key)),7)
    return dict(decisions=dict(sorted(Counter(v['decision'] for v in flat('visits')).items())),
                correct=sum(r['correct'] for r in rows),covered=sum(r['covered'] for r in rows),
                affine_pass=sum(e<=.025 for e in flat('held')),mean_frame_error=avg('held'),
                mean_unmapped_error=avg('baseline'),round_trip_error=avg('loopback'),
                parity_correct=sum(r['parity_ok'] for r in rows),
                operator_pass=sum(v<=.05 for v in flat('operator')),
                mean_operator_error=avg('operator'),mean_unmapped_operator_error=avg('unaligned'),
                mean_swap_gap=avg('difference'),agrees=sum(flat('agrees')),
                fault_hits=sum(r['located'] for r in rows),
                patterns=dict(sorted(Counter(r['pattern'] for r in rows).items())),
                curved_challenges=sum(r['challenges'] for r in rows),
                curved_rejections=sum(r['rejections'] for r in rows))


def checks():
    try:
        affine((0j,1+0j,2+0j),(1j,1+1j,2+1j))
    except ValueError:
        pass
    else:
        raise AssertionError('Collinear handoff accepted')
    # Length units cancel. A dilation r→3r, K→K/9 changes no normalized quantity.
    for x in (-.12,0.,.07):
        def read(k,r):
            s,h = direct(k,r)
            return (direct(k,2*r)[0]/(2*s),cos(2*pi*h),quarter(k,2*r)/(2*r))
        assert max(abs(a-b) for a,b in zip(read(x,1),read(x/9,3)))<1e-12
    v = record(0)[1][0][0]
    assert interpret([(s,t,None) for s,t,d in v])['decision']=='untested'
    # Exact local frame change on an unseen probe.
    m = (1+.2j,.4-1.3j)
    pts = (.1-.33j,1+.2j,.6+1.5j)
    f = lambda z: apply(m,z)+.38j
    fit = affine(pts,tuple(map(f,pts)))
    assert abs(translate(fit,-.25j)-f(-.25j))<1e-12


def run():
    checks()
    rows = {mode:[] for mode in MODES}
    saved = {}
    for i in range(N):
        frames,base = world(i)
        parity = 1 if det(frames[0][0])*det(frames[1][0])>0 else -1
        original = record(i)
        first = None
        for mode in MODES:
            a,data,truth = original if mode=='clean' else record(i,mode)
            result = solve(a,data)
            if mode=='clean':
                actual = result.copy()
            elif mode=='copy':
                assert (a,data)==original[:2] and result==actual
            elif mode=='reader':
                first = data[0]
            elif mode=='site':
                assert data[0]==first
            elif mode=='partial':
                assert all(e[:2]==f[:2] for pairs,clean in zip(data,original[1])
                           for x,y in zip(pairs,clean) for e,f in zip(x,y))
            if i==1:
                saved[mode] = example(result,truth)
            expected = 'reader '+'AB'[i%2] if mode=='reader' else 'site '+'XY'[i%2]
            result['located'] = mode in ('reader','site') and result['pattern']==expected
            result['parity_ok'] = result['parity'].count(parity)
            result['correct']=result['covered']=result['challenges']=result['rejections']=0
            for u,site in zip(result['visits'],(0,1,1,0)):
                x = truth[site]
                regime = 'flat-compatible' if x==0 else 'positive' if x>0 else 'negative'
                result['correct'] += u['decision']==regime
                result['covered'] += abs(u['x']-x)<=u['width']
                if base[site]!=0:
                    result['challenges'] += 1
                    result['rejections'] += u['decision']=='conflict'
            rows[mode].append(result)
    return dict(worlds=N,twins=N,pre_swap_twins=N,summary={k:summarize(v) for k,v in rows.items()},
                examples=saved)


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    result = run()
    path = ROOT/'results.json'
    if '--write' in sys.argv:
        path.write_text(json.dumps(result,indent=1)+'\n',encoding='utf8',newline='\n')
    else:
        assert result==json.loads(path.read_text('utf8'))
    for mode,row in result['summary'].items():
        print(mode,row['decisions'],row['patterns'],row['correct'],row['operator_pass'])
