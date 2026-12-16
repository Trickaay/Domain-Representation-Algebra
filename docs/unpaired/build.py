"""Quick check of the saved fits and generation of the offline event reader."""
import json
import sys
from fractions import Fraction
from simulate import ROOT, logs, hide, truth, counts, match, trial
from transport import times, eye

if not __debug__:
    raise SystemExit("Enable assertions")
results = json.loads((ROOT/'results.json').read_text('utf8'))
stress = json.loads((ROOT/'stress.json').read_text('utf8'))


def matrix(entry):
    return tuple(tuple(map(Fraction,row)) for row in entry['learned'])


def clock(entry):
    return entry['inverse_polynomial'],entry['coefficients']


def check():
    cases = []
    for name in ('affine', 'drift', 'mixed'):
        assert len(results[name]) == 12
        for k,row in enumerate(results[name]):
            assert row['case'] == k and row['inverse_maps'] and row['same_matches']
            first, second = row['first'],row['second']
            assert matrix(first) == trial(k,name)[0]
            assert times(matrix(first),matrix(second)) == eye(4)
            a,b = logs(k,name,True)
            for side,l,r in [(first,a,b),(second,b,a)]:
                assert side['decision']=='fit' and side['map_exact']
                assert side['degree'] == (1 if name=='affine' else 2)
                assert side['training']==([17,0,0] if name=='mixed' else [21,0,0])
                assert side['validation']==([10,0,0] if name=='mixed' else [14,0,0])
                assert side['max_clock_error'] < (.2 if name=='mixed' else 1e-6)
                left, right = sorted(hide(l)),sorted(hide(r))
                actual = truth(l,r)
                t,c = matrix(side),clock(side)
                links = {}
                for key,transform,relation in [('time_only',None,c),('vector_only',t,None),('validation',t,c)]:
                    pairs = match(left,right,transform,relation)
                    assert counts(pairs,actual)==side[key]
                    links[key]=pairs
                if name=='mixed' and side is first:
                    assert side['time_only']==[10,2,0] and side['vector_only']==[5,0,5]
                    cases.append(dict(a=left,b=right,pairs=links,truth=sorted(actual)))
    assert len(results['controls']) == 12
    for c in results['controls']:
        assert c['twin']==['ambiguous']*2 and c['independent']==c['corruption']==['unsupported']*2
        assert c['rank']==['insufficient rank']*2 and c['delay_twin'] and c['after_change_matches']==0
    assert stress == dict(reference=[120,0,0],quarter_tick=[120,0,0],half_tick=[67,0,53],
                          one_tick=[0,0,120],amplitude=[0,0,120])
    return cases


if __name__ == '__main__':
    payload = json.dumps(check(), separators=(',',':'))
    template = (ROOT/'page.in').read_text('utf8')
    assert template.count('@@LOGS@@')==1 and '<' not in payload
    rendered = template.replace('@@LOGS@@',payload)
    out = ROOT/'index.html'
    if '--write' in sys.argv:
        out.write_text(rendered,encoding='utf8',newline='\n')
    else:
        assert rendered==out.read_text('utf8')
    print('PASS | both directions, 36 synthetic pairs of logs, saved controls and clock page')
