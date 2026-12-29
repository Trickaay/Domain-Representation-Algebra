"""Direct angular × depth evaluation vs the matrix lift and held-out wave tests."""
import cmath
from itertools import product
from math import pi, sqrt, comb, cos, sin
import numpy as np
import depth
from coordinates import check
from harmonic_trials import frames, peak
from paths import phase_steps, visits


def unit(q):
    return q/np.linalg.norm(q,axis=1)[:,None]


def lift(q):
    """No divisions by the horizontal radius, including at the poles."""
    x,y,z,w = q.T
    r = x*x+y*y+z*z
    cols = []
    for l,m,_,_ in depth.trace_rows():
        b = abs(m)
        a = sum(float(c)*z**j*r**((l-j-b)//2) for j,c in depth.legendre(l,m).items())
        d = sum(c*w**k for k,c in depth.gegen(8,l).items())
        c = depth.norm2(8,l)*(2*l+1)*depth.fac(l-b)/depth.fac(l+b)
        cols.append(1j**l*(-1)**max(0,m)*sqrt(c)*a*d*(x+1j*y*np.sign(m))**b)
    return np.array(cols).T


def matrix(q, frame):
    x,y,z,w = q.T
    a,b,c,d = w-1j*z,y+1j*x,-y+1j*x,w+1j*z
    columns = []
    for j in range(81):
        u,v = divmod(j,9)
        p = sum(comb(8-v,k)*comb(v,u-k)*a**(8-v-k)*c**k*b**(v-u+k)*d**(u-k)
                for k in range(max(u-v,0),min(8-v,u)+1))
        columns.append(p*3*sqrt(depth.weight(j)/280))
    return np.array(columns).T@frame.T


def full():
    settings = depth.setting_catalogue()
    keys = list(product(range(3),range(len(settings))))
    q = unit(np.array([depth.turn(settings[j],i) for i,j in keys],float))
    return keys,q,lift(q)


def repair():
    """Greedy pivots, then exchange only new rows to increase the volume."""
    keys,q,basis = full()
    chosen = [i for i,key in enumerate(keys) if depth.tied(key)]
    chosen.remove(keys.index((2,0)))
    candidates = [i for i,key in enumerate(keys) if not depth.tied(key)]
    while len(chosen)<81:
        mat = np.linalg.qr(basis[chosen].T)[0]
        scores = np.sum(abs(basis[candidates]@mat.conj())**2,axis=1)
        ix = int(scores.argmin())
        chosen.append(candidates.pop(ix))
    for _ in range(100):
        gain = abs(basis[candidates]@np.linalg.inv(basis[chosen]))[:,66:]
        i,j = np.unravel_index(gain.argmax(),gain.shape)
        if gain[i,j]<1.00001:
            break
        candidates[i],chosen[66+j] = chosen[66+j],candidates[i]
    return [keys[i] for i in chosen[66:]], float(np.linalg.cond(basis[chosen]))


def smith(q):
    x,y,z,w = q.T
    f,g = w+1j*z,x+1j*y
    a = 2*f.conj()*g
    return np.stack([abs(f)**2+abs(g)**2,a.real,a.imag,abs(f)**2-abs(g)**2],axis=1)

def orbit(p,j,k):
    a = np.exp(1j*np.pi*k/9)
    f,g = sqrt(p)*a,-1j*sqrt(1-p)*a*np.exp(2j*pi*j/9)
    return g.real,g.imag,f.imag,f.real


def scans(frame):
    design = depth.phase_scan()
    result = {}
    q = np.array([orbit(.48,j,k) for j,k in product(range(9),repeat=2)])
    cube = lift(q)@frame
    gram = cube.conj().T@cube/81
    check(peak(gram-np.diag(list(map(float,depth.strengths(depth.F(48,100))))))<1.e-10,
          'common and differential phase')
    result['best_condition'] = float(np.linalg.cond(cube))
    for key,r in design['repairs'].items():
        p = int(key)/100
        b = lift(np.array([orbit(p,j,k) for j,k in product(range(9),repeat=2)]))
        gains = lift(np.array([orbit(.48,j,k) for j,k in r['extra']]))
        data = np.vstack([b,gains])
        check(np.linalg.matrix_rank(data,tol=1.e-9)==81,'additional phase settings')
        result[key] = float(np.linalg.cond(data))
    return result


def physical(p):
    """Find a coherent realization at fixed w for the symmetric design."""
    z,h,t = map(float,depth.visible_cap(depth.F(p)**2))
    w = float(p)
    r = []
    for a,b in [(1,0),(z,0),(z,2*pi/3),(z,4*pi/3)]:
        f = w+1j*sqrt(max(0,(1+a)/2-w*w))
        g = sqrt((1-a)/2)*cmath.exp(1j*(b+cmath.phase(f)))
        r.append((g.real,g.imag,f.imag,f.real))
    vec = smith(np.array(r))
    gram = vec.T@np.diag([1-h,h/3,h/3,h/3])@vec
    check(abs(np.linalg.eigvalsh(gram)[0]-t)<1.e-12, 'available Smith directions')
    return vec


def test():
    rng = np.random.default_rng(8409)
    keys,points,basis = full()
    rows = [keys.index(tuple(x)) for x in depth.fresh()['order']]
    frame = frames()[0]
    q = unit(rng.normal(size=(220,4)))
    col = lift(q)
    matrix_error = peak(col-matrix(q,frame))
    mirror = q.copy()
    mirror[:,3] *= -1
    parity = peak(lift(mirror)-col*[(-1)**l for l,m,_,_ in depth.trace_rows()])
    check(matrix_error<2e-12 and parity<1.e-12 and peak(lift(-q)-col)<1.e-12,'lift formula')
    modes = rng.normal(size=(81,8))+1j*rng.normal(size=(81,8))
    out = col@np.linalg.solve(basis[rows],basis[rows]@modes)
    error = peak(out-col@modes)
    check(error<1.e-9, 'held out')
    q0 = points[np.sum(points[:,:3]**2,axis=1)>0].copy()
    q0[:,3]=0
    flat = int(np.linalg.matrix_rank(lift(unit(q0)),tol=1.e-9))
    check(flat==39,'throwing out the lift')
    xyz = unit(np.array([v for i,v in depth.directions()],float))
    conditions, ranked = [], []
    def angular(w):
        return lift(np.column_stack([sqrt(1-w*w)*xyz,np.full(81,w)]))
    for j in range(51):
        p = depth.surface(depth.F(j,20))[0]
        w = float(p)
        a = angular(w)
        r = int(np.linalg.matrix_rank(a,tol=1.e-9))
        check(depth.level(p)['rank']==r or (j==1 and r==64),'finite tolerance')
        ranked.append(r)
        conditions.append(float(np.linalg.cond(a)) if r==81 else None)
    split = np.vstack([angular(float(depth.surface(depth.F(j,20))[0])) for j in [32,49]])
    path_err=0.
    for name,rev,k,step,g,_ in phase_steps(visits()):
        if step==0:
            continue
        # Rotation of R by the unit chart link product. F stays fixed.
        u = q[step%len(q)]
        x,y,z,w = u
        a = g*complex(x,y)
        test_q = np.array([[a.real,a.imag,z,w]])
        expected = col[step%len(q)]*np.array([g**m for l,m,_,_ in depth.trace_rows()])
        path_err = max(path_err,peak(matrix(test_q,frame)-expected))
    check(path_err<1.e-10,'path transport')
    directions = []
    for j in [0,20,24,26,30,37,50]:
        w = depth.surface(depth.F(j,20))[0]
        g = physical(w)
        rank = int(np.linalg.matrix_rank(g,tol=1.e-10))
        directions.append([j,rank**4])
    return dict(conditions=conditions, ranks=ranked, best_condition=
                min(j for j in range(1,51) if conditions[j]==min(x for x in conditions if x)),
                two_condition=float(np.linalg.cond(split)), settings=directions,
                full_condition=float(np.linalg.cond(basis)),
                repair_condition=float(np.linalg.cond(basis[rows])), flat=flat,
                lift_error=matrix_error, parity=parity, path_error=path_err, held_out=error,
                phase=scans(frame))
