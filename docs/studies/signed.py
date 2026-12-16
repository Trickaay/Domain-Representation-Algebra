"""C9 normalized witness, invariance and reuse of the optional interval calculation."""
from hashlib import sha256
import json
import random
import sympy as sp
from marking import G, M, GA, C, R


def change(rng):
    P = sp.eye(4)
    for _ in range(8):
        i,j = rng.sample(range(4),2)
        P[:,i] += rng.choice((-2,-1,1,2))*P[:,j]
    assert P.det() == 1
    return P


def witness():
    # Left slot in W. Right slot in the product. Rows and columns numbered from 1.
    B = G*M
    assert M.T*G*M == GA and all(k.is_integer for k in B)
    assert (12*R)*(4*C) == 48*M and all(k.is_integer for k in 48*M)
    t,x = sp.eye(4)[:,1],sp.eye(4)[:,0]
    assert (t.T*B*x)[0] == 1 and B[0,0] == 0
    assert (-M).det() == M.det() and (-M).T*G*(-M) == GA
    mods = []
    for h in (1,48):
        values = [abs(int(k*h)) for k in B if k]
        assert min(values) == h
        mod = next(m for m in range(2, 2*h+2) if any(2*v%m for v in values))
        assert h%mod != -h%mod
        mods.append(dict(factor=h, least=mod, residues=[h%mod, -h%mod]))
    # Passive re-markings of both lattices, independently. Keep the same geometric probes.
    rng = random.Random(9319)
    for _ in range(32):
        P,Q = change(rng), change(rng)
        Gp = P.T*G*P
        Mp = P.inv()*M*Q
        assert Mp.T*Gp*Mp == Q.T*GA*Q
        assert ((P.inv()*t).T*Gp*Mp*Q.inv()*x)[0] == 1
    return dict(pairings=[list(map(int,row)) for row in B.tolist()],
                zeros=sum(1 for k in B if not k), units=sum(1 for k in B if abs(k)==1),
                moduli=mods, remarkings=32, plus=1, minus=-1)


def verify_record(files):
    data = files["orientation-input.json"]
    assert json.loads(data)["sha256"] == "43a6793c3834d36b52cf7b32d774eaebb1eb6033424260a6da882b4d5a4c7e38"
    record = json.loads(files["orientation.json"])
    assert record["input_sha256"] == sha256(data).hexdigest()
    assert record["bits"] == 512 and record["box_units"] == "1e-14"
    radius = record["box_radius_per_axis"]
    left, right = record["product_transport"], record["C_transpose_u"]
    assert len(left) == len(right) == 4 and radius == 2
    assert left[0][0] > radius and right[0][0] < -radius
    for l,r in zip(left,right):
        assert len(l) == len(r) == 2 and all(abs(a+b) <= 2*radius for a,b in zip(l,r))
        assert any(abs(a-b) > 2*radius for a,b in zip(l,r))
    rows = record["tests"]
    assert len(rows) == len({tuple(x["signs"]) for x in rows}) == 16
    for x in rows:
        assert len(x["signs"]) == 4 and set(x["signs"]) <= {-1,1}
        assert [x["plus"],x["minus"]] == ([0,4] if sp.prod(x["signs"]) == 1 else [4,0])
    return dict(choices=len(rows), plus=sum(x["plus"]==4 for x in rows),
                minus=sum(x["minus"]==4 for x in rows), stated_sign=-1)
