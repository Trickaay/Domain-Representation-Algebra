"""Retrospective matched overall cost. See COST.md."""
import json
import sys
from adaptive import ROOT,experiments


def run():
    source = json.loads((ROOT/'adaptive.json').read_text('utf8'))
    score = experiments(source['training']['selected'],compare=True)
    for name,row in score.items():
        assert row['adaptive']==source['measurements'][name]['adaptive']
    return score


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    record = run()
    path = ROOT/'cost.json'
    if '--write' in sys.argv:
        path.write_text(json.dumps(record,indent=1)+'\n',encoding='utf8',newline='\n')
    else:
        assert record==json.loads(path.read_text('utf8'))
    for name,x in record.items():
        print(name,x['equal'],x['fixed_only'],x['adaptive_only'])
