"""Post-design sensitivity checks on frozen A-to-B fits only."""
import json
import sys
from fractions import Fraction
from simulate import logs, hide, truth, trial, counts, ROOT
from solver import estimate, match
from transport import vec


def run():
    scores = {}
    for k in range(12):
        a,b = logs(k,'mixed')
        h = estimate(hide(a), hide(b))
        assert h['decision'] == 'fit'
        x,y = logs(k,'mixed',True)
        labels = truth(x,y)
        for name,lag,shift in [('reference',0,0), ('quarter_tick',.25,0),
                               ('half_tick',.5,0), ('one_tick',1,0),
                               ('amplitude',0,Fraction(1,1000))]:
            altered = [(t+lag,(v[0]+shift,*v[1:])) for t,v in hide(y)]
            pairs = match(sorted(hide(x)),sorted(altered),h['transform'],h['clock'])
            scores.setdefault(name, []).append(counts(pairs,labels))
        # A central producer can send both observations with no direct A to B link.
        a,b = logs(k,'affine')
        m,(c,r,_,_) = trial(k,'affine')
        central = [(c+r*t,vec(m,v)) for t,v in hide(a)]
        assert sorted(central) == sorted(hide(b))
    return {key:[sum(col) for col in zip(*rows)] for key,rows in scores.items()}


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    path = ROOT/'stress.json'
    s = run()
    if '--write' in sys.argv:
        path.write_text(json.dumps(s,indent=1)+'\n', encoding='utf8', newline='\n')
    else:
        assert s == json.loads(path.read_text('utf8'))
    print(s)
