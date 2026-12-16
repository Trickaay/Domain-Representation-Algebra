"""Exact finite checks for the public introduction. Python 3, standard library."""
import json
from itertools import product
from collections import Counter, defaultdict
from pathlib import Path
from fractions import Fraction

A = ((0,1,-1),(-1,0,1),(1,-1,0))
CARRIER = (-1,0,1)
RULE = ("calibration-step","1","three matched probes","step")


def encode(x, fields):
    if len(x)!=3 or len(fields)!=3 or any(f!=RULE for f in fields):
        raise ValueError("No declared rule for these fields, versions, scopes or units")
    if any(type(v) is not int or v not in CARRIER for v in x):
        raise ValueError("A missing or invalid reading has no carrier value")
    return tuple(sum(a*b for a,b in zip(row,x)) for row in A)


def recover(d,total):
    if len(d)!=3 or any(type(z) is not int for z in d) or sum(d):
        raise ValueError("Expected a closed integer triple")
    if type(total) is not int:
        raise ValueError("Need an observed total")
    x=tuple(Fraction(total+sum(A[i][j]*d[i] for i in range(3)),3) for j in range(3))
    if any(k.denominator!=1 or k not in CARRIER for k in x):
        raise ValueError("No admissible triple")
    y=tuple(map(int,x))
    if encode(y,[RULE]*3)!=d or sum(y)!=total:
        raise ValueError("Inconsistent data")
    return y


def run():
    if not __debug__: raise RuntimeError("Enable assertions")
    contract=json.loads(Path(__file__).with_name('contract.json').read_text('utf8'))
    assert tuple(contract[k] for k in ('field_id','mapping_version','scope','unit'))==RULE
    assert tuple(map(tuple,contract['rule']['matrix']))==A
    assert set(contract['meanings'])=={'-1','0','+1'}
    example=contract['example']
    assert example['valid']==[True]*3 and example['positive_direction']=='up'
    assert list(encode(example['input'],[RULE]*3))==example['difference']
    assert sum(example['input'])==example['total']
    groups=defaultdict(lambda:defaultdict(list))
    rows=[]
    for x in product(CARRIER,repeat=3):
        d=encode(x,[RULE]*3)
        s=sum(x)
        signs=tuple((a>0)-(a<0) for a in d)
        assert sum(d)==0 and recover(d,s)==x
        keys=dict(exact=d,sign_only=signs,exact_plus_total=(*d,s),
                  modulo_three_with_total=tuple(k%3 for k in (*d,s)),
                  modulo_three_with_lane=tuple(k%3 for k in (*d,x[2])))
        for name,key in keys.items():groups[name][key].append(x)
        rows.append(dict(x=list(x),d=list(d),s=s,sign=list(signs)))
    for i in range(3):
        for j in range(3):
            assert sum(A[t][i]*A[t][j] for t in range(3))==3*int(i==j)-1
    summary={name:dict(outputs=len(g),sizes={str(k):n for k,n in sorted(Counter(map(len,g.values())).items())})
             for name,g in groups.items()}
    assert summary["exact_plus_total"]["outputs"]==summary["modulo_three_with_lane"]["outputs"]==27
    tests=[lambda:encode((0,0,0),[RULE,RULE,('time','1','three matched probes','step')]),
           lambda:encode((0,0,None),[RULE]*3),lambda:encode((0,True,1),[RULE]*3),
           lambda:encode((1,2,1),[RULE]*3),lambda:recover((1,0,0),1),
           lambda:recover((0,0,0),1),lambda:recover((0,0,0),6),
           lambda:recover((0,0,0),None),lambda:encode((0,0,0),[RULE,RULE,(RULE[0],'2',*RULE[2:])])]
    for test in tests:
        try:test()
        except ValueError:continue
        raise AssertionError("An invalid case was accepted")
    return dict(summary=summary,negative_controls=len(tests),rows=rows)


if __name__=='__main__':
    import sys
    d=run()
    p=Path(__file__).with_name("triples.json")
    if "--write" in sys.argv:
        p.write_text(json.dumps(d,indent=1)+'\n',encoding='utf8',newline='\n')
    else:
        assert json.loads(p.read_text('utf8'))==d
    print(d["summary"], d["negative_controls"])
