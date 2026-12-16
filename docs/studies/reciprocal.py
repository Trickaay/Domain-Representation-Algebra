"""Synthetic, exact rational interactions. Only rows (u,v,r,s) reach the learner."""
from fractions import Fraction as Q
from itertools import product
from collections import Counter

FIT = tuple(product((-3, 2), (-4, 3)))
CHECK = tuple(product((-2, 0, 1, 4), (-1, 0, 1, 5)))
GAINS = (Q(-3), Q(-1, 2), Q(2, 3), Q(4))
BIASES = ((7, -4), (-2, 3), (5, 5))
UNITS = (Q(-2), Q(1, 3), Q(3))


def delta(x):
    a,b,c = x
    return b-c, c-a, a-b


def response(p, u, v):
    a,b,c,d = p
    return a*u*v+b*u+c*v+d


def fit(rows):
    # Four corners. Learn the raw constant, both slopes and the mixed term.
    if len(rows) != 4:
        return None
    U,V = (sorted(set(r[k] for r in rows)) for k in (0,1))
    if len(U) != 2 or len(V) != 2 or len(set(r[:2] for r in rows)) != 4:
        return None
    u,x = U
    v,y = V
    def coeff(k):
        t = {(r[0],r[1]):Q(r[k]) for r in rows}
        a = (t[x,y]-t[x,v]-t[u,y]+t[u,v])/((x-u)*(y-v))
        b = (t[x,v]-t[u,v])/(x-u)-a*v
        c = (t[u,y]-t[u,v])/(y-v)-a*u
        return a,b,c,t[u,v]-a*u*v-b*u-c*v
    return coeff(2),coeff(3)


def infer(rows):
    maps = fit(rows)
    if maps is None:
        return "missing", None, None
    (a,b,c,d),(e,f,g,h) = maps
    if a == e == 0:
        # Solve r=u and s=v together. Check consistency at a singular pencil.
        det = (b-1)*(g-1)-c*f
        if not det:
            if (b-1)*h != d*f or c*h != d*(g-1) or (b == g == 1 and c == f == 0 and (d or h)):
                return "inconsistent", None, maps
            return "free", None, maps
        zero = ((c*h-d*(g-1))/det, (d*f-h*(b-1))/det)
        return "fixed", zero, maps
    if a and e:
        u,v = -c/a, -b/a
        if (u,v) == (-g/e,-f/e) and (response(maps[0],u,v),response(maps[1],u,v)) == (u,v):
            return "unit", (u,v,u+1/e,v+1/a), maps
    return "inconsistent", None, maps


def faults(maps, row):
    u,v,r,s = row
    return [response(law,u,v) != z for law,z in zip(maps,(r,s))]


def consistent(maps, row, marks, op):
    # Third lane is a prediction, never a measurement of the absolute truth.
    u,v,r,s = row
    a,b,c,d = marks
    x,y = (u-a)/(c-a), (v-b)/(d-b)
    triple = ((r-a)/(c-a),(s-b)/(d-b),op(x,y))
    return not any(faults(maps,row)) and not any(delta(triple))


def avg(x,y):
    return (x+y)/2


def add(x,y):
    return x+y


def mul(x,y):
    return x*y


def experiment(ga,gb,A,B,k):
    # Raw input controls. The simulator alone holds their external interpretation.
    def interact(op, u, v, t=0, scale=1, shifted=0):
        # In the twin, an external x becomes t+scale*x, so raw gains and offsets change.
        a,b = ga/scale, gb/scale
        p,q = A-a*t, B-b*t
        x,y = (u-p)/a, (v-q)/b
        h,K = t+shifted, scale*k
        z = h+K*op((x-h)/K,(y-h)/K)
        return u,v,p+a*z,q+b*z
    def rows(op, pairs, **kw):
        return [interact(op,A+ga*k*x,B+gb*k*y,**kw) for x,y in pairs]
    def train(op, **kw):
        return infer(rows(op,FIT,**kw))
    levels = (A,B,A+ga*k,B+gb*k)
    counts = Counter(worlds=1)
    world = {}
    for op in (avg,add,mul):
        kind,marks,maps = train(op)
        world[kind] = (marks,maps)
        counts[kind] += 1
        for row in rows(op,CHECK):
            bad = faults(maps,row)
            assert not any(bad)
            counts["held_out_pairs"] += 1
            counts["held_out_returns"] += len(bad)
    z,sm = world["fixed"]
    unit,pm = world["unit"]
    assert "free" in world and z == unit[:2] and unit == levels
    # Each observer receives the two raw inputs and ONLY its own return.
    # The unused return is erased before fitting, even during calibration.
    training = rows(mul,FIT)
    for j in (0,1):
        local = [row[:2]+((row[2],0) if j == 0 else (0,row[3])) for row in training]
        mixed,left,right,_ = fit(local)[j]
        assert (-right/mixed,-left/mixed) == z
        assert z[1-j]+1/mixed == levels[3-j]
        counts["partner_unit_from_one_return_channel"] += 1
    assert infer(rows(mul,FIT)[:3])[0] == "missing"
    assert infer(rows(mul,FIT[:2]*2))[0] == "missing"
    counts["deficient_refusals"] += 2
    # Choose fresh absorb/identity interventions in inferred local coordinates.
    a,b,c,d = unit
    probes = [(a,b+2*(d-b)),(a+3*(c-a),b),(c,b+2*(d-b)),(a+3*(c-a),d)]
    for u,v in probes:
        assert consistent(pm, interact(mul,u,v), unit, mul)
        counts["chosen_probes"] += 1
    # Same absorbing element and agreement across three normalized lanes.
    for op, law in [(mul,pm),(add,sm),(avg,world["free"][1])]:
        for row in rows(op,CHECK):
            assert consistent(law,row,unit,op)
    # Pinocchio controls. An adversarial displaced addition still has a fixed point.
    changed,wrong,_ = train(add,shifted=k)
    assert changed == "fixed" and wrong != z
    counts["cross_law_conflicts"] += 1
    u,v,r,s = interact(mul,c,d)
    for test,tag in [((u,v,r+1,s),"drift"), ((u,v,r+Q(1,100),s-Q(1,100)),"jitter")]:
        assert not consistent(pm,test,unit,mul)
        counts[tag+"_rejected"] += 1
    # Higher-degree impostor matches all training probes, fails the fresh unit test.
    def fake(x,y):
        return x*y+(x+3)*(x-2)
    assert rows(fake,FIT) == rows(mul,FIT)
    assert not consistent(pm,interact(fake,c,d),unit,mul)
    counts["false_law_rejected"] += 1
    # Stronger rival passes EVERY scheduled synthetic check.
    def masked(x,y):
        error = Q(1)
        for i in (-3,-2,0,1,2,3,4):
            error *= (x-i)
        return x*y+error
    assert rows(masked,FIT+CHECK) == rows(mul,FIT+CHECK)
    assert all(interact(masked,u,v) == interact(mul,u,v) for u,v in probes)
    assert not consistent(pm,interact(masked,a+5*(c-a),d),unit,mul)
    counts["masked_law_passed_schedule"] += 1
    counts["masked_law_caught_extra_probe"] += 1
    # Conjugate worlds preserve every row, including feedback chosen from prior returns.
    for t,scale in [(5,1),(0,-1),(7,-2)]:
        twin = dict(t=t,scale=scale)
        for op in (avg,add,mul):
            assert rows(op,FIT+CHECK,**twin) == rows(op,FIT+CHECK)
        u,v = a+2*(c-a), b-3*(d-b)
        for op in (mul,avg,add,mul,add,avg):
            row = interact(op,u,v)
            assert row == interact(op,u,v,**twin)
            counts["identical_feedback_steps"] += 1
            u,v = row[2],v+row[3]-b
        counts["indistinguishable_twins"] += 1
        assert (t,t+scale*k) != (0,k)
        def external(x):
            return A+ga*x
        def outside_twin(x):
            return A+ga*(Q(x)-t)/scale
        # A single point can be fixed, the ordered pair distinguishes all three twins.
        counts["zero_alone_misses"] += int(external(0) == outside_twin(0))
        assert any(external(x) != outside_twin(x) for x in (0,1))
        counts["outside_pairs_resolve"] += 1
    return counts


def noise():
    result = {}
    for eps in (Q(1,100),Q(1),Q(2)):
        score = Counter(certified=0,abstained=0,wrong_certified=0,naive_reversed=0)
        for ga,gb,(a,b),k in product(GAINS,GAINS,BIASES,UNITS):
            raw = sorted((a+ga*k*x,b+gb*k*y,a+ga*k*x*y,b+gb*k*x*y) for x,y in FIT)
            for j,truth in [(2,gb*k),(3,ga*k)]:
                vals = [row[j] for row in raw]
                pure = vals[0]-vals[1]-vals[2]+vals[3]
                assert pure*truth > 0
                for signs in product((-1,1), repeat=4):
                    observed = pure+eps*(signs[0]-signs[1]-signs[2]+signs[3])
                    score["naive_reversed"] += int(observed*truth < 0)
                    if abs(observed) > 4*eps:
                        score["certified"] += 1
                        score["wrong_certified"] += int(observed*truth <= 0)
                    else:
                        score["abstained"] += 1
        assert score["wrong_certified"] == 0 and score["certified"]+score["abstained"] == 4608
        result[str(eps)] = dict(score)
    assert result["1/100"]["abstained"] == 0 and result["1"]["abstained"] > 0
    assert result["2"]["naive_reversed"] > 0
    return result


def run():
    total = Counter()
    for ga,gb,(a,b),k in product(GAINS,GAINS,BIASES,UNITS):
        total.update(experiment(ga,gb,a,b,k))
    n = total["worlds"]
    assert n == 144 and all(total[t] == n for t in ("free","fixed","unit","zero_alone_misses"))
    assert total["held_out_returns"] == n*96 and total["indistinguishable_twins"] == 3*n
    return dict(total)


if __name__ == "__main__":
    print(run())
