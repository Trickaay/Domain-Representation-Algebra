"""Run matched synthetic worlds, keep paired failures and compare with saved results."""
from collections import Counter
import json
from math import sqrt
from pathlib import Path
from statistics import fmean
import sys
from infer import distance,infer,validate
from worlds import BUDGETS,N,R,direct,integrate,prefix,quarter,settings,simulate

ROOT = Path(__file__).resolve().parent


def check_math():
    worst = [0.,0.,0.]
    for k in (-.62,-.18,-.005,-1e-8,0.,1e-8,.005,.18,.62):
        s,h = direct(k,R)
        outer = direct(k,2*R)
        calc = integrate(lambda _:k,2*R)
        worst[0] = max(worst[0],abs(calc[0]-outer[0]),abs(calc[1]-outer[1]))
        worst[1] = max(worst[1],abs(2*s*(1-h)-outer[0]),
                       abs(2*(2*h-h*h)-outer[1]),abs((2*h-h*h)/s**2-k))
        worst[2] = max(worst[2],abs(distance(k,2*R)-quarter(k,2*R)))
    assert worst[0]<1e-9 and worst[1]<1e-12 and worst[2]<1e-8
    assert abs(distance(-1e-9,2*R)-sqrt(2)*2*R)<1e-8
    assert abs(distance(1e-9,2*R)-sqrt(2)*2*R)<1e-6
    return 'passed'


def score(rows,name):
    def counts(key):
        return dict(sorted(Counter(x[key] for x in rows).items()))
    result = dict(first=counts('estimate'),rings=counts('rings'),final=counts('decision'),
                  even_flags=sum(x['even_flag'] for x in rows),
                  failed_radius=sum(abs(x['local_z'])>3.5 for x in rows),
                  failed_size=sum(abs(x['size_z'])>3.5 for x in rows),
                  failed_turn=sum(abs(x['turn_z'])>3.5 for x in rows),
                  failed_distance=sum(x['distance_z'] is not None and abs(x['distance_z'])>3.5
                                      for x in rows),
                  mean_half_width=3*fmean(x['se'] for x in rows))
    if name!='variable':
        result.update(covered=sum(x['band'][0]<=x['truth']<=x['band'][1] for x in rows),
                      mean_abs_error=fmean(abs(x['k']-x['truth']) for x in rows))
    if name in ('hyperbolic','spherical','plane','weak'):
        model = [abs(x['quarter'][0]-x['measured_distance']) for x in rows]
        flat = [abs(2*R*sqrt(2)-x['measured_distance']) for x in rows]
        result.update(distance_mae=fmean(model),flat_mae=fmean(flat),
                      closer_than_flat=sum(a<b for a,b in zip(model,flat)))
    return result


def compact(x):
    if isinstance(x,float):
        return round(x,8)
    if isinstance(x,dict):
        return {k:compact(v) for k,v in x.items()}
    if isinstance(x,list):
        return [compact(v) for v in x]
    return x


def run():
    report = dict(checks=check_math(),sets=N,radius=R,budgets={})
    for n in BUDGETS:
        rows = {name:[] for name in settings(0)}
        for i in range(N):
            cases = settings(i)
            target = 'spherical' if cases['both']>0 else 'hyperbolic'
            data = {name:simulate(i,name,k) for name,k in cases.items()}
            assert data['both'][:2]==data['copy'][:2]==data[target][:2]
            assert data['copy']==data[target]
            assert data['length_only'][0]['size']==data[target][0]['size']
            assert data['odd_only'][0]['forward']==data[target][0]['forward']
            for name,(inner,outer,cross) in data.items():
                fit = infer(R,prefix(inner,n))
                checks = validate(fit,prefix(outer,n),None if cross is None else cross[:n])
                if name in ('both','copy'):
                    assert fit['k']==rows[target][-1]['k']
                    assert checks['rings']==rows[target][-1]['rings']
                    if name=='copy':
                        assert checks['decision']==rows[target][-1]['decision']
                truth = (None if name=='variable' else 0. if name in
                         ('length_only','odd_only','both','copy') else cases[name])
                rows[name].append(dict(truth=truth,**fit,**checks))
        examples = {name:v[0] for name,v in rows.items()}
        examples['negative_imitation'] = rows['both'][1]
        examples['negative_target'] = rows['hyperbolic'][1]
        summary = {name:score(v,name) for name,v in rows.items()}
        report['budgets'][str(n)] = dict(summary=summary,examples=examples,
            ring_twins=N,complete_twins=N,
            double_pass_then_fail=sum(x['rings'] in ('spherical','hyperbolic')
                and x['decision']=='conflict' for x in rows['both']))
    return compact(report)


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    path = ROOT/'results.json'
    result = run()
    if '--write' in sys.argv:
        path.write_text(json.dumps(result,indent=1,ensure_ascii=False)+'\n',encoding='utf8',newline='\n')
    else:
        assert result==json.loads(path.read_text('utf8')), 'Saved result differs'
    for n,case in result['budgets'].items():
        print(n,case['double_pass_then_fail'])
        for name,row in case['summary'].items():
            print(name,row['final'],row.get('covered'),row['even_flags'])
