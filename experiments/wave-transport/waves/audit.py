"""Independent exact check of unnamed menus, using integer matrices only.

This module does not use the observer, its pivot list or its basis routines.
Recompute dimensions from each available lane, then check the independence of
accepted products in reverse order, from the opposite end of the matrix.
"""
from itertools import product
from math import prod,gcd,isfinite
from collections import Counter
from fractions import Fraction
from pathlib import Path
import json,sys

def check(ok,reason):
    if not ok:
        raise ValueError(reason)

def rank(integer_rows):
    """Fraction-free cross multiplication. Primitive signed rows suffice."""
    cols={}
    for row in reversed(integer_rows):
        r=list(row)
        for i in reversed(range(len(r))):
            if not r[i]:
                continue
            if i not in cols:
                g=gcd(*r)
                cols[i]=[x//g for x in r[:i+1]]
                break
            p=cols[i]
            # After cancellation the term in column i has disappeared.
            r=[p[-1]*x-r[i]*y for x,y in zip(r,p)]
    return len(cols)

def polynomial(degrees):
    """Coefficient j counts the choices of j non-baseline factors."""
    out=[1]
    for a,b in degrees:
        out=[a*y+b*x for x,y in zip([0]+out,out+[0])]
    return out

def matrix(mode,case):
    maximum=3 if mode=='triple' else 4
    menu=case['ports']
    check(len(menu)==4,'lanes')
    dim=[];qty=[]
    for ports in menu:
        check(len({s['socket'] for s in ports})==len(ports),'duplicate address')
        for s in ports:
            check(len(s['row'])==4 and all(type(a)is int and abs(a)<=1 for a in s['row']),'law')
            check(isfinite(s['gain']) and s['gain']>=.2-1e-12 and type(s['extra'])is bool,'bad gain or flag')
        baseline=[s['row']for s in ports if not s['extra']]
        b=rank(baseline)
        dim.append((b,rank([s['row']for s in ports])-b))
        qty.append((len(baseline),len(ports)-len(baseline)))
    check(sum(polynomial(qty)[:maximum+1])==case['menu'],'menu size')
    upper=polynomial(dim)
    check(case['base']==upper[0],'baseline dimension')
    # Pick a basis of each lane's old span and extend it to a basis of the
    # full local span. A product of <= cap new ports is in the sum of tensor
    # blocks of degree <= cap. This gives an upper bound *even before* loss.
    ceiling=sum(upper[:maximum+1])
    socket=[{p['socket']:p for p in lane}for lane in menu]
    rows=[];cost=[];count=Counter()
    for ids,_,n in case['chosen']:
        check(len(ids)==4,'width')
        parts=[d[i] for d,i in zip(socket,ids)]
        check(sum(p['extra']for p in parts)==n<=maximum,'cap')
        cost.append((n,sum(x['effort']for x in parts),ids))
        count[n]+=1
        rows.append([prod(entry) for entry in product(*(p['row']for p in parts))])
    check(cost==sorted(cost),'priority order')
    check(all(sum(count[j] for j in range(i+1))==sum(upper[:i+1]) for i in range(maximum+1)),'prefix rank')
    r=rank(rows)
    check(r==len(rows)==ceiling==case['rank'],'selected rank or menu ceiling')
    check((r==256)==(case['witness']is None),'ambiguity status')
    if r<256:
        # Check the supplied null vector on every offered address tuple, including duplicates.
        null=[(tuple((int(k)//s)%4 for s in (64,16,4,1)),Fraction(v)) for k,v in case['witness'].items()]
        check(all(0<=int(k)<256 for k in case['witness'])and any(s for _,s in null),'nonzero witness')
        for t in product(*menu):
            if sum(s['extra']for s in t)>maximum:
                continue
            check(sum(u*prod(p['row'][j] for p,j in zip(t,idx)) for idx,u in null)==0,'visible witness')
    return r

def run(data, extended=False):
    ranks=Counter()
    for m,stats in data.items():
        for test in stats['tests']:
            seed=test['seed']; mode=test['mode']
            if seed==9122:
                case=stats['examples'][mode]
            elif extended:
                from blind import experiment
                case=experiment(m,'normal'if mode=='blend' else mode,seed,'dense',mode=='blend')
            else:
                continue
            n=matrix(mode,case)
            check(n==test['rank'],'summary rank')
            ranks[n]+=1
    check(ranks==Counter({n:c*(3 if extended else 1) for n,c in [(256,12),(255,2),(192,4),(81,2)]}),'case counts')
    # Negative controls must fail by dependence or by a visible witness.
    import copy
    for tag,why in [('normal','selected rank or menu ceiling'),('power','visible witness')]:
        case=copy.deepcopy(data['light']['examples'][tag])
        if tag=='normal':case['chosen'][1]=case['chosen'][0]
        else:case['witness']={str(case['chosen'][0][1]):'1'}
        try:matrix(tag,case)
        except ValueError as e:
            check(str(e)==why,'unexpected negative case '+str(e))
        else:raise ValueError('false control passed')
    print('Exact independent matrix checks',sum(ranks.values()),dict(sorted(ranks.items())),'and 2 negative controls')
