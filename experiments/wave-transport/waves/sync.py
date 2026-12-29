"""Validate and join by acquisition ID before computing any joint statistic.
A trusted shared clock and genuine metadata are external assumptions."""
from math import isfinite
from observe import require
def align(lanes,ledger,tolerance=.01):
    require(len(lanes)==4 and len(ledger)>0,'need four lanes and reference shots')
    require(isfinite(tolerance) and tolerance>=0,'invalid tolerance')
    grouped=[]
    for lane in lanes:
        d={}
        for key,stamp,value in lane:
            require(key in ledger and key not in d,'unknown or duplicated shot')
            require(isfinite(stamp) and abs(stamp-ledger[key])<=tolerance,'clock skew')
            d[key]=value
        require(d.keys()==ledger.keys(),'missing shot')
        grouped.append(d)
    return [[d[k] for d in grouped] for k in ledger]

def make(shotValues):
    ledger={f's{i}':float(i) for i in range(len(shotValues))}
    lanes=[[(k,t,shotValues[j][i])for j,(k,t) in enumerate(ledger.items())]for i in range(4)]
    return lanes,ledger
