"""Generate small exact support certificates from the completed numerical ledger."""
from common import read,pack,require,ROOT
from collections import defaultdict
from itertools import product
import re,sys

def index(s):
    return int(''.join(str('NXYZ'.index(c))for c in s),4)
def ids(v):
    n=0
    for u in v:
        key=1<<index(u)
        require(not n&key,('duplicate',u))
        n|=key
    return n
def replay(d):
    k=d['mode']
    cap=3 if k=='triple'else 4
    ok=sum(1<<i for i,z in enumerate(d['chosen'])if z is not None)
    flags=ids(d['existing'])
    seen=set(d['existing'])
    codes=[]
    dead=set()
    ports=[{v['name']:v for v in row}for row in d['calibrated']]
    for r in d['log']:
        u=r['target']
        mask=0;cs=[];fee=0;gain=1.
        require(u not in seen,'repeated')
        for i,(a,code,mix)in enumerate(zip(u,r['ports'],r['mix'])):
            if a=='Z':
                g=ports[i][code]
                require(g['reason']=='ready'and (i,code)not in dead and g['mix']==mix,'ineligible')
                require((g['cost'],code)==min((v['cost'],v['name'])for v in ports[i].values()if
                      v['reason']=='ready' and (i,v['name'])not in dead),'cost')
                fee+=g['cost'];gain*=g['gain']
            else:require(a==code and not mix,'direct')
            if mix:mask|=1<<i
            cs.append([(a,1),('Y',mix)]if mix else [(a,1)])
        require(fee==r['cost'] and abs(gain-r['gain'])<1e-12 and gain!=0,'gain')
        from math import prod,fsum
        terms=[[''.join(t for t,s in row),prod(s for t,s in row)]for row in product(*cs)][1:]
        require(terms==r['lower'] and all(v in seen for v,_ in terms),'expansion')
        item=index(u)+256*mask
        if r['lost'] is not None:
            i=r['lost'];dead.add((i,r['ports'][i]))
            require(r['solved']is None and r['raw']is None,'false success')
            item+=4096
        else:
            require(r['solved'] is not None and r['raw'] is not None,'false loss')
            seen.add(u)
        codes.append(item)
    require(len(seen)==d['rank'],'terminal rank')
    return ok,cap,flags,d['attempts'],d['refused'],d['rank'],tuple(codes)

def generate(data):
    s=data['summary'];templates=[]
    for lane in range(16):
        a=[v['rank']for v in s['availability']if v['mask']==lane]
        templates.append(f'theorem subset{lane} : layers {lane} = {a} := by decide +kernel')
    cases=defaultdict(list)
    for m,d in data['traces'].items():
        for k,r in d.items():
            cases[replay(r)].append(m+'/'+('subset46' if k=='partial' else k))
    for j,(row,scenes) in enumerate(cases.items()):
        a,c,start,b,l,n,trail=row
        line=',\n  '.join(','.join(map(str,trail[i:i+16]))for i in range(0,len(trail),16))
        templates.append('\n-- '+', '.join(scenes)+f'\ndef events{j} : List Nat := [\n  {line}]\n'
                  f'theorem path{j} : certified {a} {c} {start} {b} {l} {n} events{j} = true := by decide +kernel')
    signs=[]
    def num(s):return 'none'if s is None else 'some ('+str(s)+')'
    for tick,a in s['clock'].items():
        for x,y,t in zip(a['counts'],a['counts'][1:],a['sign']):
            signs.append('('+','.join(map(num,[x,y,a['edge'],t]))+')')
    templates.append("""
def vote : Option Int → Option Int → Option Int → Option Int
  | some a,some b,some c => if a=b ∧ b=c then some a.sign else none
  | _,_,_ => none
def saved : List (Option Int × Option Int × Option Int × Option Int) :=
  ["""+',\n   '.join(signs)+"""]
theorem marks : (saved.all fun (a,b,c,d) => vote a b c == d) = true := by decide +kernel""")
    text=(ROOT/'Trace.in').read_text(encoding='utf-8').replace('@@RECORDS@@','\n'.join(templates))
    names=re.findall(r'^theorem (\w+)',text,re.M)
    text+='\n'+''.join('#print axioms Trace.'+n+'\n'for n in names)
    return text.encode()
def check(data):
    require(generate(data)==(ROOT.parent/'proofs/Trace.lean').read_bytes(),
            'The checked inputs differ from the simulated traces.')
