"""Candidate search. Inputs are summary readings and estimated standard errors."""
from itertools import combinations
from math import gcd,hypot,sqrt
from statistics import fmean

PILOT = 16
GRID = (32,128,512,2048)


def library():
    for p in range(5):
        for a in range(5):
            for b in range(-4,5):
                if gcd(a,b)==1 and (a>0 or b>0):
                    yield (a,b,p)


def evaluate(law,row):
    a,b,p = law
    s,h,ds,dh = row
    u = (a*h+b*h*h)/(s**p)
    du = hypot(p*u*ds/s,(a+2*b*h)*dh/(s**p))
    return u,du


def drift(law,groups):
    changes = []
    for group in groups:
        points = [evaluate(law,row) for row in group]
        for (x,dx),(y,dy) in combinations(points,2):
            changes.append((x-y)**2/(dx*dx+dy*dy))
    return fmean(changes)


def search(groups):
    ranked = sorted((drift(law,groups),law) for law in library())
    best,law = ranked[0]
    accepted = best<=3 and ranked[1][0]-best>=.25
    return dict(selected=list(law) if accepted else None,count=len(ranked),
                leading=[dict(law=list(w),score=round(v,6)) for v,w in ranked[:5]])


def choose(law,pilot):
    options = []
    for r,row in pilot.items():
        _,err = evaluate(law,row)
        for n in GRID:
            width = 3*err*sqrt(PILOT/n)
            options.append((n,width,r))
    feasible = [x for x in options if x[1]<=.003]
    n,_,r = min(feasible) if feasible else min(options,key=lambda x:x[1])
    return r,n
