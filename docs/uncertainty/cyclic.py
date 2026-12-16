"""Exact signed and excess-variance identities for ideal, additive responses."""
from itertools import product


def cyclic(v):
    a,b,c = v
    return (b-c,c-a,a-b)


def model(reader,interaction,system,sign):
    return (reader+interaction+system,reader+sign*system,reader)


def recover(d,z,sign):
    # z anchors the common mode. d holds the three cyclic differences only.
    if sum(d) or sign not in (-1,1):
        raise ValueError('Invalid cycle or response type')
    system = sign*d[0]
    return z,-d[1]-system,system


def check():
    trials = 0
    for sign,values in [(-1,range(-2,3)),(1,range(3))]:
        for r,g,s in product(values,repeat=3):
            v = model(r,g,s,sign)
            d = cyclic(v)
            assert d == cyclic(model(r+1,g,s,sign))
            assert d == (sign*s,-g-s,g+(1-sign)*s)
            assert recover(d,v[2],sign)==(r,g,s)
            trials += 1
    assert cyclic((0,0,0)) == cyclic((1,1,1))
    # Two causes can mimic one with only live and reversed responses.
    assert model(0,2,0,-1)[:2] == model(1,0,1,-1)[:2]
    assert model(1,0,0,1)[:2] == model(0,0,1,1)[:2]
    return trials


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    print(f'Checked {check()} exact additive triples and common-mode collisions.')
