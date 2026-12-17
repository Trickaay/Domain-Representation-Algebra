"""Check the measures, independent search, cost accounting and saved page."""
import json
from pathlib import Path
import sys
from adaptive import unlabelled
from search import search,drift
from study import check_math

ROOT = Path(__file__).resolve().parent


def load(name):
    return json.loads((ROOT/name).read_text('utf8'))


def table_row(label,*cells):
    return f'<tr><th scope="row">{label}</th>'+''.join(f'<td>{x}</td>' for x in cells)+'</tr>'


def build():
    report = load('results.json')
    adaptive = load('adaptive.json')
    cost = load('cost.json')
    assert check_math()==report['checks']
    assert report['sets']==120
    samples = {}
    for n,group in report['budgets'].items():
        examples = group['examples']
        keep = {}
        for name,target in [('negative_imitation','negative_target'),('both','spherical')]:
            a,b = examples[target],examples[name]
            assert a['decision']==a['rings']==b['rings'] and b['decision']=='conflict'
            assert a['truth']!=0 and b['truth']==0
            for row in (a,b):
                center,err = row['quarter']
                assert 1.47<center-3*err<center+3*err<1.71
                assert 1.47<row['measured_distance']<1.71
            for key in ('s','h','k','se','band','quarter','outer_size','outer_turn'):
                assert a[key]==b[key]
            keep.update({target:a,name:b})
        samples[n] = keep
        assert group['ring_twins']==group['complete_twins']==120
    main = report['budgets']['128']['summary']
    for name in ('spherical','hyperbolic'):
        assert main[name]['final']=={name:120}
    assert main['plane']['final']=={'flat-compatible':100,'unresolved':20}
    assert main['both']['failed_distance']==120 and main['copy']['failed_distance']==0
    assert main['even_spin']['even_flags']==120
    assert main['variable']['failed_turn']==120
    assert main['hyperbolic']['distance_mae']<.00225<.0624<main['hyperbolic']['flat_mae']
    training = adaptive['training']
    assert search(unlabelled(200))==training and training['selected']==[2,-1,2]
    assert training['count']==120 and adaptive['mismatched']['selected'] is None
    assert round(drift(training['selected'],unlabelled(300)),6)==adaptive['validation']
    values = [training['leading'][0]['score'],training['leading'][1]['score'],
              adaptive['validation'],adaptive['mismatched']['leading'][0]['score']]
    labels = ['Selected expression','Next best expression','Selected, new systems','Best after mismatching instruments']
    ranking = ''.join(table_row(label,f'{v:.3f}') for label,v in zip(labels,values))
    budget = ''
    for key,label in [('spherical','Positive'),('hyperbolic','Negative'),('plane','Plane'),('weak','Weak curvature')]:
        a = adaptive['measurements'][key]
        assert a['adaptive']==cost[key]['adaptive']
        budget += table_row(label,a['small']['correct'],a['large']['correct'],
                            a['adaptive']['correct'],cost[key]['equal']['correct'])
    assert sum(item['adaptive']['mean_final_shots'] for item in cost.values())==4*712
    assert sum(item['equal']['correct'] for item in cost.values())==480
    assert sum(item['adaptive']['correct'] for item in cost.values())==476
    template = (ROOT/'page.in').read_text('utf8')
    content = template.replace('@@SEARCH@@',ranking).replace('@@COST@@',budget)
    page = content.replace('@@DATA@@',json.dumps(samples,separators=(',',':')))
    assert '@@' not in page
    return page


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    html = build()
    path = ROOT/'index.html'
    if '--write' in sys.argv:
        path.write_text(html,encoding='utf8',newline='\n')
    else:
        assert path.read_text('utf8')==html, 'Page differs'
    print('Verified geometry identities, matched imitations, search, cost comparison and page.')
