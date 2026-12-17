"""Check the saved trials, recompute all displayed cases and verify the reader."""
import json
from pathlib import Path
import sys
from study import checks,example,record,solve,MODES

ROOT=Path(__file__).resolve().parent


def row(label,*cells):
    return '<tr><th scope="row">'+label+'</th>'+''.join(f'<td>{v}</td>' for v in cells)+'</tr>'


def build():
    checks()
    first=json.loads((ROOT/'results.json').read_text('utf8'))
    second=json.loads((ROOT/'balanced.json').read_text('utf8'))
    s=first['summary']
    b=second['summary']
    cases=first['examples']
    for mode in MODES:
        a,data,truth=record(1,mode)
        assert example(solve(a,data),truth)==cases[mode]
    assert cases['reader']['visits'][:2]==cases['site']['visits'][:2]
    assert cases['clean']['visits']==cases['copy']['visits']
    assert cases['clean']['truth']!=cases['copy']['truth']
    assert cases['remount']['operator'][0]>.05>cases['remount']['operator'][1]
    assert first['worlds']==first['twins']==first['pre_swap_twins']==120
    assert len(second['signs'])==9 and not second['misses']
    for key in ('reader','site','systems','covered','clean_flags','clean_correct'):
        assert b[key]==sum(item[key] for item in second['signs'].values())
    assert b['reader']==b['site']==b['systems']==180
    assert b['partial_conflict']==b['curved_visits']==480 and not b['complete_conflict']
    assert b['curved_transfer_flag']==b['curved_mounted']==120 and not b['flat_transfer_flag']
    rows=''
    for label,key,total in [('Correct local result','correct',480),('Curvature in band','covered',480),
                            ('New points mapped within tolerance','affine_pass',960),
                            ('Relative handedness recovered','parity_correct',240),
                            ('Loop prediction within tolerance','operator_pass',240)]:
        rows+=row(label,*(f'{s[mode][key]} / {total}' for mode in ('clean','noisy')))
    grid=''
    for label,key,total in [('Error follows a reader','reader','systems'),
                            ('Error stays at a site','site','systems'),
                            ('Reflected frame on curved site','curved_transfer_flag','curved_mounted'),
                            ('Reflected frame on flat site','flat_transfer_flag','flat_mounted')]:
        grid+=row(label,f'{b[key]} / {b[total]}')
    html=(ROOT/'page.in').read_text('utf8').replace('@@ROWS@@',rows).replace('@@BALANCED@@',grid)
    # Truth labels live in the recording, not in the observer's inputs.
    html=html.replace('@@DATA@@',json.dumps(cases,separators=(',',':')))
    assert '@@' not in html
    return html


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    page=build()
    path=ROOT/'index.html'
    if '--write' in sys.argv:
        path.write_text(page,encoding='utf8',newline='\n')
    else:
        assert page==path.read_text('utf8')
    print('Verified swap recordings, geometry, frame controls and balanced evidence.')
