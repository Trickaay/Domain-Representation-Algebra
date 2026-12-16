"""A declared Möbius ball and its origin tangent coordinates. No clipping."""
from math import atanh, sqrt, tanh

R = .35


def dot(x, y):
    return sum(a*b for a,b in zip(x,y,strict=True))


def scale(x, k):
    return tuple(k*v for v in x)


def norm(x):
    return sqrt(dot(x,x))


def gap(x, y):
    return norm([i-j for i,j in zip(x,y,strict=True)])


def mobius(x, y, c=1.):
    xx, yy, xy = dot(x,x), dot(y,y), dot(x,y)
    if c <= 0 or max(xx,yy)*c >= 1:
        raise ValueError('Expected interior points and curvature −c with c positive')
    d = 1+2*c*xy+c*c*xx*yy
    return tuple(((1+2*c*xy+c*yy)*u+(1-c*xx)*v)/d for u,v in zip(x,y))


def exp0(x):
    r = norm(x)
    return scale(x,tanh(r)/r) if r else x


def log0(x):
    r = norm(x)
    return scale(x,atanh(r)/r) if r else x


def read(y, chart):
    """Optimised (0,R,0,0) ⊕ exp0((y,0,0,0)) at c=1 and its inverse."""
    if chart == 'flat':
        return y
    u = tanh(y)
    d = 1+R*R*u*u
    x0 = (1-R*R)*u/d
    if chart == 'raw':
        return x0
    if chart != 'ball':
        raise ValueError(chart)
    x1 = (1+u*u)*R/d
    back = (1-R*R)*x0/(1-2*R*x1+R*R*(x0*x0+x1*x1))
    return atanh(back)


def witness():
    base = (0.,R,0.,0.)
    for i in range(-40,41):
        t = i/10
        point = mobius(base, exp0((t,0.,0.,0.)))
        assert abs(read(t,'raw')-point[0]) < 1e-14
        assert abs(read(t,'ball')-t) < 1e-11
        assert gap(log0(mobius(scale(base,-1),point)),(t,0.,0.,0.)) < 1e-11
    x,y = (.3,0,0,0),(0,.2,0,0)
    plain = tuple(u+v for u,v in zip(x,y))
    order = gap(mobius(x,y),mobius(y,x))
    limit = gap(mobius(x,y,1e-9),plain)
    reverse = gap(mobius(scale(x,-1),mobius(x,y)),y)
    assert order > .01 and reverse < 1e-14 and limit < 1e-9
    # Return the same five inputs to a linear shear and its ball lift.
    basis = [tuple(.25*int(i==j) for i in range(4)) for j in range(4)]
    fifth = tuple(sum(col) for col in zip(*basis))
    def shear(v):
        return (v[0]-2*v[2],v[1]+v[3],v[2],v[3])
    def lift(v):
        return exp0(shear(log0(v)))
    # Dependence of the *input ball coordinates*. Fit its scalar weight directly.
    pts = [exp0(x) for x in basis+[fifth]]
    weight = pts[-1][0]/pts[0][0]
    raw = [lift(u) for u in pts]
    error = gap(raw[-1], scale(tuple(map(sum,zip(*raw[:4]))),weight))
    tangent = [log0(p) for p in raw]
    recovered = gap(tangent[-1], tuple(map(sum,zip(*tangent[:4]))))
    assert error > .01 and recovered < 1e-12
    return dict(order_gap=round(order,10), flat_limit_error=round(limit,12),
                inverse_error_below_1e_minus_12=reverse<1e-12,
                raw_relation_gap=round(error,10), log_relation_gap_below_1e_minus_12=recovered<1e-12)
