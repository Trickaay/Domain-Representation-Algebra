"""Check the recorded outcomes, ideal search, geometry and offline page."""
import json
from pathlib import Path
import sys
from cyclic import check
from geometry import witness
from observer import design, MENU, STAGES, signature, cutoff
from run import summarize

ROOT = Path(__file__).resolve().parent
LABELS = dict(clear_shift='Shift ±2σ',clear_scatter='Scatter 3σ',
              weak_shift='Shift ±0.45σ',weak_scatter='Scatter 0.75σ')


def load(name):
    return json.loads((ROOT/name).read_text('utf8'))


def table(d):
    result = []
    assert summarize(d)==d['summary']
    for key,label in LABELS.items():
        record = d['summary'][key]
        counts = [record[k] for k in ('correct','wrong','quiet','unresolved','extra_batches')]
        assert sum(counts[:4])==480
        result.append('<tr><th scope="row">'+label+'</th>'+
                      ''.join(f'<td>{v:,}</td>' for v in counts)+'</tr>')
    return ''.join(result)


def budget_table():
    b = load('budget.json')
    assert b['first_qualifying']=={'shift':1024,'scatter':1024}
    rows = []
    for n in (16,64,256,1024):
        row = b['grid'][str(n)]
        cells = []
        for name in ('shift','scatter','stable'):
            rec = row[name]
            assert sum(rec[k] for k in ('correct','wrong','quiet','unresolved')) == (
                1280 if name=='stable' else 480)
            cells.append(str(1280-rec['quiet']) if name=='stable' else
                         f"{rec['correct']} / {rec['wrong']}")
        rows.append(f'<tr><th scope="row">{n:,}</th>'+''.join(f'<td>{v}</td>' for v in cells)+'</tr>')
    return ''.join(rows)


def build():
    d = load('results.json')
    confirmation = load('confirmation.json')
    assert check()==152 and witness()==d['geometry']
    assert d['baseline_shots']==16432 and cutoff(range(1,200))==198
    assert d['ball_disagreements']==0 and d['raw_disagreements']==297
    flat = d['flat']
    assert flat['outcomes']==d['ball']['outcomes']
    assert flat['coverage']==dict(mean=5065,scatter=5073,joint=5018)
    assert flat['outcomes']['quiet']==dict(quiet=5018,unresolved=53,scatter_interaction=47,shift_reader=2)
    assert flat['outcomes']['faulty_reference']['shift_reader']==159
    assert confirmation['outcomes']['quiet']==dict(quiet=5018,unresolved=102)
    assert confirmation['outcomes']['faulty_reference']['unresolved']==159
    assert [flat['summary'][k]['correct'] for k in LABELS]==[447,475,13,43]
    assert [confirmation['summary'][k]['correct'] for k in LABELS]==[412,471,0,10]
    assert d['raw']['summary']['clear_shift']['correct']==179
    assert {k:x['learned'] for k,x in load('clock.json')['totals'].items()}=={
        'offset':[120,0,0],'random':[119,0,1],'both':[115,0,5],
        'large':[0,0,120],'near':[107,0,13]}
    for mode,depth,cost in [('shift',1,3),('scatter',2,5)]:
        assert design(mode)==(depth,cost,(-1,1))
        assert design(mode,tuple(s for s in MENU if s[1]==0)) is None
        assert design(mode,MENU+((.5,.25),))[0]==1
        live = []
        for stage in STAGES:
            case = flat['example']['clear_'+mode+'_'+stage]
            assert case['decision']==mode+'_'+stage
            steps = [v[0] for v in case['trace']]
            assert steps==[[1,0],[-1,1]]+([[0,0]] if mode=='scatter' and stage!='interaction' else [])
            live.append(case['trace'][0])
            for p in MENU:
                assert signature(stage,p,mode)==d['design'][mode]['signatures'][str(p)][STAGES.index(stage)]
        assert live[0]==live[1]==live[2]
    tables = {chart:table(d[chart]) for chart in ('flat','ball','raw')}
    tables['confirmation'] = table(confirmation)
    payload = json.dumps(dict(tables=tables,examples=flat['example']),separators=(',',':'))
    src = (ROOT/'page.in').read_text('utf8')
    html = src.replace('@@ROWS@@',tables['flat']).replace('@@BUDGET@@',budget_table()).replace('@@DATA@@',payload)
    assert '@@' not in html
    return html


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    html = build()
    path = ROOT/'index.html'
    if '--write' in sys.argv:
        path.write_text(html,encoding='utf8',newline='\n')
    else:
        assert path.read_text('utf8')==html, 'Page differs'
    print('Checked cyclic identities, probe search, calibration records, geometry and uncertainty page.')
