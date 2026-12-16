"""Generate two independent logs. Score only after the estimator returns."""
import json
from pathlib import Path
from random import Random
import sys

from solver import estimate, match, predict
from transport import inverse, vec, times, eye, shear, signed_chart, text_matrix

ROOT = Path(__file__).resolve().parent


def pulse(r):
    return tuple(r.randint(-3, 3) for _ in range(4))


def trial(k, mode):
    a = (-33+7*k)
    b = .89+.023*k
    c = 0 if mode == 'affine' else (-1)**k*(.00028+.00001*k)
    delay = 3 if mode == 'mixed' else 0
    transform = times(signed_chart(k), times(shear(4, 0, 2, 2 if k%2 else -2),
                                           shear(4, 1, 3, 1)))
    return transform, (a,b,c,delay)


def effective(clock, t):
    a,b,c,d = clock
    return (a+d)+t*(b+c*t)


def logs(k, mode, later=False):
    transform, clock = trial(k,mode)
    r = Random(80231+101*k+int(later))
    n = 14 if later else 21
    a, b = [], []
    tick = 170 if later else 0
    for j in range(n):
        tick += r.randint(4,9)
        x = pulse(r)
        if j == 2:
            repeat = x
        if j == 8:
            x = repeat
        y = vec(transform,x)
        jitter = r.uniform(-.02,.02)
        t = effective(clock,tick)
        observed = t+(jitter if mode == 'mixed' else 0)
        if mode != 'mixed' or j not in (5,11):
            a.append((tick,x,j))
        if mode != 'mixed' or j not in (3,10):
            b.append((observed,y,j))
        if mode == 'mixed':
            if j in (1,7,12):
                b.append((observed+2.1,y,100+j))  # payload decoy
            if j in (3,10):
                b.append((observed,pulse(r),200+j))  # time decoy
            if j in (4,9):
                a.append((tick+.9,pulse(r),300+j))
    r.shuffle(a)
    r.shuffle(b)
    return a,b


def hide(log):
    return [(t,x) for t,x,i in log]


def truth(a,b):
    return {(i,j) for i,(_,_,u) in enumerate(sorted(a))
            for j,(_,_,v) in enumerate(sorted(b)) if u == v}


def counts(pairs, labels):
    selected = set(pairs)
    return [len(selected & labels), len(selected-labels), len(labels-selected)]


def score(k, mode, reverse):
    t, clock = trial(k,mode)
    a,b = logs(k,mode)
    future_a,future_b = logs(k,mode,True)
    if reverse:
        a,b = b,a
        future_a,future_b = future_b,future_a
    fit = estimate(hide(a),hide(b))
    out = dict(decision=fit['decision'])
    if fit['decision'] != 'fit':
        return out, None
    m,h = fit['transform'],fit['clock']
    clean = sorted(hide(future_a)), sorted(hide(future_b))
    labels = truth(future_a,future_b)
    exact = inverse(t) if reverse else t
    # True event times enter this scoring block only.
    errors = []
    for tick,x,j in logs(k,mode,True)[0]:
        if j >= 100:
            continue
        other = effective(clock,tick)
        prediction = predict(h, other if reverse else tick)
        errors.append(abs(prediction-(tick if reverse else other)))
    out.update(map_exact=(m == exact), learned=text_matrix(m), degree=fit['degree'],
               inverse_polynomial=h[0], coefficients=[round(x,10) for x in h[1]],
               training=counts(fit['pairs'], truth(a,b)),
               validation=counts(match(*clean,m,h),labels),
               time_only=counts(match(*clean,None,h),labels),
               vector_only=counts(match(*clean,m,None),labels),
               max_clock_error=round(max(errors),8))
    return out,fit


def assessment(k,mode):
    f,fg = score(k,mode,False)
    g,gf = score(k,mode,True)
    out = dict(case=k, first=f, second=g)
    if fg and gf:
        out['inverse_maps'] = times(fg['transform'],gf['transform']) == eye(4)
        out['same_matches'] = set(fg['pairs']) == {(j,i) for i,j in gf['pairs']}
    return out


def controls(k):
    a,b = logs(k,'affine')
    x,y = hide(a),hide(b)
    # A second equally coherent exchange with opposite signs and later timestamps.
    twin = y+[(t+600,tuple(-v for v in row)) for t,row in y]
    r = Random(k+400)
    r.shuffle(twin)
    independent = [(t,pulse(r)) for t,row in y]
    deficient = [(t,(*row[:3],0)) for t,row in x]
    corrupt = [(t,(row[0]+r.randint(1,40),*row[1:])) for t,row in y]
    def decisions(left,right):
        return [estimate(left,right)['decision'],estimate(right,left)['decision']]
    fu,fv = logs(k,'affine',True)
    shifted = [(t,(row[0]+1,*row[1:])) for t,row,i in fv]
    fitted = estimate(x,y)
    post = None if fitted['decision'] != 'fit' else len(match(
        sorted(hide(fu)), sorted(shifted), fitted['transform'],fitted['clock']))
    _, clock = trial(k,'mixed')
    origin,rate,drift,delay = clock
    alternate = origin+delay,rate,drift,0
    return dict(case=k, twin=decisions(x,twin), independent=decisions(x,independent),
                rank=decisions(deficient,y), corruption=decisions(x,corrupt),
                after_change_matches=post,
                delay_twin=all(effective(clock,t)==effective(alternate,t) for t in range(300)))


def run():
    return {name:[assessment(k,name) for k in range(12)] for name in ('affine','drift','mixed')} | {
        'controls':[controls(k) for k in range(12)]}


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run without -O.')
    results = run()
    path = ROOT/'results.json'
    if '--write' in sys.argv:
        path.write_text(json.dumps(results,indent=1)+'\n', encoding='utf8', newline='\n')
    else:
        assert results == json.loads(path.read_text('utf8')), 'Saved record differs'
    print('Replayed 36 pairs of logs in both directions and 12 sets of controls.')
