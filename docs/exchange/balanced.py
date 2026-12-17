"""Follow-up grid with crossed signs and reader assignments."""
from collections import Counter
import json,sys
from lab import record,world
from study import solve,ROOT


def run():
    totals = Counter()
    grid = {}
    misses = []
    for i in range(1000,1180):
        _,x = world(i)
        pair = ''.join('+' if k>0 else '-' if k<0 else '0' for k in x)
        count = grid.setdefault(pair,Counter())
        clean = record(i)
        anchors,original,truth = clean
        base = solve(anchors,original)
        count['systems'] += 1
        count['clean_flags'] += base['pattern']!='no discrepancy'
        for item,site in zip(base['visits'],(0,1,1,0)):
            expected = 'positive' if x[site]>0 else 'negative' if x[site]<0 else 'flat-compatible'
            count['clean_correct'] += item['decision']==expected
            count['covered'] += abs(item['x']-x[site])<=item['width']
        for mode in ('reader','site'):
            a,data,_ = record(i,mode)
            if mode=='reader':
                first = data[0]
            else:
                assert data[0]==first
            outcome = solve(a,data)
            match = mode+' '+('AB' if mode=='reader' else 'XY')[i%2]
            count[mode] += outcome['pattern']==match
            if outcome['pattern']!=match:
                misses.append([i,pair,match,outcome['pattern']])
        a,data,_ = record(i,'partial')
        partial = solve(a,data)
        assert record(i,'copy')[:2]==clean[:2]
        for j,site in enumerate((0,1,1,0)):
            if x[site]:
                totals['curved_visits'] += 1
                totals['partial_conflict'] += partial['visits'][j]['decision']=='conflict'
                totals['complete_conflict'] += base['visits'][j]['decision']=='conflict'
            else:
                totals['flat_visits'] += 1
                assert partial['visits'][j]==base['visits'][j]
        a,data,_ = record(i,'remount')
        mounted = solve(a,data)
        group = 'curved' if x[1] else 'flat'
        totals[group+'_mounted'] += 1
        totals[group+'_transfer_flag'] += mounted['operator'][0]>.05
        totals[group+'_scalar_flag'] += mounted['visits'][2]['decision']=='conflict'
        totals['unchanged_transfer_flag'] += mounted['operator'][1]>.05
    assert len(grid)==9 and all(row['systems']==20 for row in grid.values())
    for row in grid.values():
        totals.update(row)
    return dict(summary=dict(totals),signs={k:dict(v) for k,v in grid.items()},misses=misses)


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    record = run()
    path = ROOT/'balanced.json'
    if '--write' in sys.argv:
        path.write_text(json.dumps(record,indent=1)+'\n',encoding='utf8',newline='\n')
    else:
        assert record==json.loads(path.read_text('utf8'))
    print(record['summary'],record['misses'][:12])
