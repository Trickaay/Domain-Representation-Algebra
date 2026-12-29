"""Re-run the calibrated sensors. The raw shot tables are regenerated in memory."""
import json,platform
import trials as t
from trials import b,o,np
from common import ROOT,pack,compare,read,clock,require
def plan():
    report=dict(clock=clock(),negative=t.guards(),localSpan=t.support(),availability=t.algebra(),
                drive=t.DRIVES,index=t.INDICES,gap=t.GAPS,media={})
    data={'traces':{},'sweep':{},'anonymous':{},'pairs':{},'launches':{}}
    for scene in b.SCENES:
        f,r,w=b.scene(scene)
        data['launches'][scene]=dict(weights=w.tolist(),lanes=np.stack([f.real,f.imag,r.real,r.imag],axis=-1).tolist())
    for m in t.MEDIA:
        table={}
        for scheme in b.SCHEMES:
            table[scheme]=t.solve(m,scheme,gap=4/11 if scheme=='weak'else 2/11,save=True)
        for k in ('mixed','standing','travelling','product'):
            table[k]=t.solve(m,scene=k,save=True)
        table['perturbed']=t.solve(m,scene='mixed',noise=1e-4,save=True)
        table['wide']=t.solve(m,scene='mixed',gap=4/11,save=True)
        p=t.pair(m)
        table['even'],table['odd']=p.pop('trace')
        data['traces'][m]=table
        print(m,'scenarios',len(table),flush=True)
        stats,grid=t.sweep(m);data['sweep'][m]=grid
        print(m,'clean / perturbation',stats['clean']['trials'],stats['noisy']['trials'],flush=True)
        tests,examples=t.anonymous(m)
        data['anonymous'][m]=dict(tests=tests,examples=examples)
        pairs=t.isolated(m)
        data['pairs'][m]=pairs
        report['media'][m]=dict(sweep=stats,retained=t.retained(m),controls=t.contrasts(m),parity=p,
              anonymous=dict(trials=len(tests),largest=max(a['menu']for a in tests),
              maxError=max(a['maxError']or 0 for a in tests),
              byMenu={k:[a['base'],a['rank'],a['menu'],a['screened']] for k,a in examples.items()}),
              rivals=dict(pairs=len(pairs),sharedError=max(a['shared']for a in pairs),
                           maxError=max(a['maxError']for a in pairs)),
              cases={k:{j:v[j]for j in ('initial','attempts','refused','rank','report','maxError','witness','chosen')}
                     for k,v in table.items()})
        print(m,'blind',len(tests),'rivals',len(pairs),flush=True)
    data['summary']=report
    return data

def run():
    import audit, generate, positive
    data = json.loads(pack(plan(), compact=True))
    compare(data['summary'], read('summary.json'))
    audit.run(data['anonymous'], extended=True)
    positive.run()
    generate.check(data)
    print('Wave acquisition and Lean trace inputs agree.', platform.python_version(),
          'NumPy', np.__version__)

if __name__ == '__main__':
    run()
