"""Revised RFR lattice, the uniform solution and small driven perturbations.

Unit of time is one update. All rows are simulated. Coordinates [y,x].
The cross operation is used only as tabulated. No automorphism is assumed.
"""
from functools import lru_cache
from math import atan2, sin, cos, sqrt, pi, tau
import numpy as np

from coordinates import check
from dynamics import TRIPLES

N = 36
RATE = .14
RHO = sqrt(.94)

U = np.array([0, 1, -1, 0, 0, 0, 0, 0])/sqrt(2)
V = np.array([0, -1, -1, 2, 0, 0, 0, 0])/sqrt(6)
W = np.array([0, -1, -1, -1, 0, 0, 0, 0])/sqrt(3)
X = np.arange(N)-N//2
AREA = N*N/2


def peak(a):
    return float(np.max(abs(a)))


def rel(x, y):
    return float(np.sqrt(np.sum(abs(x-y)**2)/np.sum(abs(y)**2)))


@lru_cache(None)
def phase(angle=RATE):
    a = sqrt(3)*angle
    delta = 0
    for _ in range(90):
        delta = a+atan2(sin(delta), 2-cos(delta))
    check(abs(delta-a-atan2(sin(delta), 2-cos(delta))) < 1e-14, 'phase lock')
    return delta


@lru_cache(None)
def rotor(angle=RATE):
    j = np.zeros((8, 8))
    for a, b, c in [(1,2,3),(4,-6,5)]:
        for x, y in [(a,b),(b,c),(c,a)]:
            j[abs(x),abs(y)] = 1 if x*y>0 else -1
    j = j-j.T
    w = angle*sqrt(3)
    m = np.eye(8) + sin(w)*j/sqrt(3) + (1-cos(w))*(j@j)/3
    check(peak(m@U-cos(w)*U-sin(w)*V)<1e-14 and peak(m@W-W)<1e-14, 'rotor')
    return m


def clip(a):
    r = np.einsum('i...,i...->...', a, a)
    return a*np.sqrt(.94/np.maximum(r, .94))


def source():
    def lobe(c):
        xx = (X[None,:]-c+N//2)%N-N//2
        return .65*np.exp(-(X[:,None]**2+xx**2)/10)
    f = np.zeros((8, N, N))
    a, b = lobe(-5), lobe(5)
    f[0], f[1], f[2], f[4], f[5] = a, .5*a, -.4*a, b, .5*b
    return f


def cross(a, b):
    cc = np.zeros_like(b, dtype=np.result_type(a,b))
    for i, j, k in TRIPLES:
        for _ in range(3):
            cc[k] += a[i]*b[j]-a[j]*b[i]
            i, j, k = j, k, i
    return cc


def update(t, s, angle=RATE, comm=1, pre=0, post=0):
    n = np.roll(t,1,-1)+np.roll(t,-1,-1)+np.roll(t,1,-2)+np.roll(t,-1,-2)
    c = .5*cross(t,n) if comm else 0
    a = 2*t-s+.18*(n-4*t+c)+pre
    b = rotor(angle)@clip(a).reshape(8,-1)
    return clip(b.reshape(a.shape)+post)


def unit(t):
    return U*cos(t)+V*sin(t)


def tangent(t):
    return -U*sin(t)+V*cos(t)


@lru_cache(None)
def prepare(start=1280, angle=RATE):
    u = v = source()
    centres = []
    for _ in range(start):
        v, u = u, update(u, v, angle)
        centres.append((U+1j*V)@u[:,N//2,N//2])
    return u, v, np.array(centres)


def profile(u, v):
    m = u.mean(axis=(1,2))
    q = v.mean(axis=(1,2))
    angle = float(np.angle((U+1j*V)@m))
    return dict(length=float(np.linalg.norm(m)), spread=rel(u, np.broadcast_to(
        m[:,None,None], u.shape)), carrier=float(np.angle(((U+1j*V)@m)*
        np.conj((U+1j*V)@q))/tau), phase=angle, mean=m.tolist())


def mode(n, angle=RATE, comm=1):
    delta = phase(angle)
    d = 5-4*cos(delta)
    a, b = (2-cos(delta))/d, (2*cos(delta)-1)/d
    mu = 4*sin(pi*n/N)**2
    g, h = 2-.18*mu, .09*comm*RHO*mu
    check(abs(2*a-b-1)<1e-14, 'neutral mode')
    return np.array([[a*g,a*h,-b,0],[-h/sqrt(d),g/sqrt(d),0,-1/sqrt(d)],
                     [1,0,0,0],[0,1,0,0]])


def transfer(m, frequencies, angle=RATE):
    """Pre-cap drive, compensated for the rotation, in the local tangent."""
    z = np.exp(-1j*tau*np.atleast_1d(frequencies))
    m1 = np.eye(4)-z[:,None,None]*m
    return np.linalg.inv(m1)[:,:2,0]/sqrt(5-4*cos(phase(angle)))


def linear(m, freq, length, active, angle=RATE):
    a = np.zeros(4, complex)
    out = []
    for j in range(length):
        a = m@a
        if j < active:
            a[0] += np.exp(1j*tau*freq*j)/sqrt(5-4*cos(phase(angle)))
        out.append(a[:2].copy())
    return np.array(out)

def spatial(n):
    s = np.sin(tau*n*X/N)
    return s[None,:]+0*X[:,None], s[:,None]+0*X[None,:]


def measure(n, freq, t0=None, length=144, active=96, amp=1e-6, angle=RATE,
            chirality=1, comm=1):
    """Run two independent fields at opposite amplitudes. No linearization."""
    delta = phase(angle)
    x, y = spatial(n)
    y *= -chirality
    if t0 is None:
        start = 0.
        u = np.broadcast_to(RHO*U[:,None,None], (8,N,N))
        v = np.broadcast_to(RHO*unit(-delta)[:,None,None], u.shape)
    else:
        u, v, _ = prepare(t0, angle)
        start = profile(u, v)['phase']
    u, v = np.stack([u,u], axis=1), np.stack([v,v], axis=1)
    trace, change = [], []
    for j in range(length):
        a = tangent(start+(j+1)*delta)
        g = tau*freq*j
        pattern = x*cos(g)+y*sin(g)
        applied = (rotor(angle).T@a)[:,None,None,None]*(amp*pattern)[None,None,:,:]
        applied = np.concatenate([applied,-applied],axis=1) if j<active else 0
        v, u = u, update(u,v,angle,comm,pre=applied)
        dif = (u[:,0]-u[:,1])/(2*amp)
        obs = np.stack((a,W))@dif.reshape(8,-1)
        trace.append(obs@((x+1j*y)/AREA).ravel())
        change.append(peak(dif)*amp)
    return np.array(trace), max(change)


def mixed_state(u, angle=RATE):
    """Calibrate with the average *unperturbed* field in the two rotor planes."""
    j = (rotor(angle)-rotor(angle).T)/(2*sin(sqrt(3)*angle))
    p = -j@j@u.mean(axis=(1,2))
    p = p/np.linalg.norm(p)
    return p, j@p


def frozen(n, freq, start, length, active, angle=RATE, comm=1):
    """Retain the full two-plane polarization. No fit on the driven records."""
    a, b = mixed_state(prepare(start,angle)[0], angle)
    d = phase(angle)
    phi = float(np.angle((U+1j*V)@a))
    scale = 1/sqrt(5-4*cos(d))
    mu = 4*sin(pi*n/N)**2
    u = v = np.zeros(8,complex)
    trace = []
    for j in range(length):
        t = a*cos(j*d)+b*sin(j*d)
        dest = a*cos((j+1)*d)+b*sin((j+1)*d)
        probe = tangent(phi+(j+1)*d)
        post = rotor(angle)@((2-.18*mu)*u-v-.09*mu*RHO*comm*cross(t,u))
        if j<active:
            post += probe*np.exp(1j*tau*freq*j)
        v, u = u, scale*(post-dest*(post@dest))
        trace.append([probe@u,W@u])
    return np.array(trace)


def gain(a, freq, start=48, end=96):
    return (np.exp(-1j*tau*freq*np.arange(start,end))@a[start:end])/(end-start)

def impulse_table(n, start, length=144, active=96, angle=RATE, comm=1):
    """All injection columns for a possibly time-varying polarization."""
    a,b = mixed_state(prepare(start,angle)[0], angle)
    d = phase(angle)
    phi = float(np.angle((U+1j*V)@a))
    scale = 1/sqrt(5-4*cos(d))
    mu = 4*sin(pi*n/N)**2
    u = v = np.zeros((8,active))
    trace = []
    for j in range(length):
        t = a*cos(j*d)+b*sin(j*d)
        dest = a*cos((j+1)*d)+b*sin((j+1)*d)
        probe = tangent(phi+(j+1)*d)
        post = rotor(angle)@((2-.18*mu)*u-v-.09*mu*RHO*comm*cross(t,u))
        if j<active:
            post[:,j] += probe
        v, u = u, scale*(post-np.outer(dest,dest@post))
        trace.append([probe@u,W@u])
    return np.array(trace)


def bank(h, size=4096, first=48, end=96):
    """Finite driven response along the time diagonals of a causal table."""
    d = np.zeros((size,2))
    for i in range(first,end):
        d[:i+1] += h[i,:,i::-1].T
    return np.fft.rfft(d,axis=0)/(end-first)

def switch(record, active=96):
    y = record[active:,0]
    ft = np.fft.fft(y,4096)
    j = int(np.argmax(abs(ft)))
    return dict(peak_bin=(j if j<2048 else j-4096),
                late_over_first=float(np.linalg.norm(y[-12:])/np.linalg.norm(y[:12])),
                amplitudes=[float(np.sqrt(np.mean(abs(x)**2))) for x in np.split(y,4)])


def trial(n, t0):
    h = impulse_table(n,t0)
    g = bank(h)
    maxima = np.argmax(abs(g),axis=0).tolist()
    j = maxima[0]
    k = j/4096
    one = mode(n)
    old = int(np.argmax(abs(transfer(one,np.arange(2049)/4096)[:,0])))
    indices = sorted({0, max(0,j-64), j, min(j+64,2048), old})
    rows = []
    for ix in indices:
        f = ix/4096
        y, diff = measure(n, f, t0)
        x = h@np.exp(1j*tau*f*np.arange(96))
        b = linear(one,f,144,96)
        check(peak(gain(x,f)-g[ix])<3e-12, 'causal table')
        rows.append(dict(bin=ix, observed=abs(gain(y,f)).tolist(), predicted=abs(g[ix]).tolist(),
                         one=abs(gain(b,f)).tolist(), err=rel(x,y), err_one=rel(b,y),
                         switch_err=rel(x[96:],y[96:]), max_change=diff))
        if ix == j:
            data = dict(ring=switch(y), predicted_ring=switch(x),
                        drive_phase=float(np.angle(gain(y,f)[0])/tau),
                        predicted_phase=float(np.angle(g[ix,0])/tau))
            big, _ = measure(n,f,t0,amp=1.e-5)
            other, _ = measure(n,f,t0,chirality=-1)
            longer, _ = measure(n,f,t0,length=240,active=192)
            longer_prediction = frozen(n,f,t0,240,192)
            data.update(dose=rel(big,y), mirror=rel(other,y),
                        long_gain=abs(gain(longer,f,144,192)).tolist(),
                        long_error=rel(longer_prediction,longer), long_ring=switch(longer,192))
    data.update(order=n, start=t0, maxima=maxima, uniform=old, rows=rows,
                spectrum=abs(g[::8,:]).T.tolist())
    return data


def compare():
    return [trial(n,t) for n,t in [(11,1280),(16,1280),(11,2560),(16,2560),
                                    (1,1920),(8,1920),(14,1920)]]

def factors(angle=RATE):
    d = phase(angle)
    c = sqrt(3)*angle
    r, s = np.exp(1j*np.array([c-d, c-2*d]))
    return sqrt(5-4*cos(d)), [(r.real, s.real), (r, s), (r.conjugate(), s.conjugate())]


def blocks(n, freq, angle=RATE, comm=1):
    b, modes = factors(angle)
    mu = 4*sin(pi*n/N)**2
    g, h = 2-.18*mu, .09*RHO*mu*comm
    x = np.exp(-1j*tau*freq)
    v = b-g*x+x*x
    channels, roots = [], []
    for r, s in modes:
        den = v*(b-r*g*x+s*x*x)+h*h*r*x*x
        channels.append(np.stack([v/den, -h*x/den],axis=-1))
        p = np.convolve([b,-g,1], [b,-r*g,s])
        p[2] += h*h*r
        roots.append(np.roots(p))
    return np.array(channels), np.array(roots)


def combine(channels, eta):
    c, u, v = channels
    p = (u+v)/2
    t = eta**2
    return np.stack([t*c[...,0]+(1-t)*p[...,0],
                     eta*((2*t-1)*c[...,1]+2*(1-t)*p[...,1])],axis=-1)

def first_experiment():
    """Reconstruct the old post-rotor drive. Preserve the different injection point."""
    signal = prepare(640)[-1]
    spectrum = np.fft.fft(np.hanning(640)*signal, 2**17)
    freq = float(np.argmax(abs(spectrum))/len(spectrum))
    check(abs(freq-.1159520312)<1/2**17, 'centre carrier')
    loc = np.arange(256)+1
    p = np.broadcast_to(np.cos(tau*11*np.arange(N)/N), (N,N))
    scalar = np.arcsin(sqrt(.18)*sin(pi*11/N))/pi
    history = []
    for f in [scalar-1/64,scalar,.1159520312,scalar+1/64]:
        input_ = np.cos(tau*loc*f)
        u = v = np.repeat(source()[:,None], 2, axis=1)
        a = b = 0.
        m, q = [], []
        d = U[:,None,None,None]*np.array([1,-1])[None,:,None,None]*p*1.e-7
        for t in input_:
            b,a = a, (2-4*.18*sin(pi*11/N)**2)*a-b+t
            v,u = u,update(u,v,post=d*t)
            m.append(a)
            q.append(U@((u[:,0]-u[:,1]).reshape(8,-1)@p.ravel())/(2.e-7*AREA))
        w = np.exp(-1j*tau*loc[128:]*f)/64
        history.append([float(f),float(abs(w@m[128:])),float(abs(w@q[128:]))])
    check(peak(np.array(history)[:,1:]-[[8.30,1.70],[147.18,1.76],
                                       [70.27,1.78],[7.40,1.83]])<.005, 'previous forcing')
    return dict(centre=freq, locked=phase()/tau, drives=history)


def winding(n,s,r,count):
    theta = np.arange(count)*tau/count
    z = np.sin((tau*n/N)*r*np.cos(theta))+1j*s*np.sin((tau*n/N)*r*np.sin(theta))
    if min(abs(z))<1.e-7:
        return None
    jumps = np.angle(np.roll(z,-1)*z.conj())/tau
    if peak(jumps)>=.47 or abs(sum(jumps)-round(sum(jumps)))>1.e-9:
        return None
    return int(round(sum(jumps)))


def control():
    """Uniform-patch prediction vs a transient that does not satisfy the hypothesis."""
    out = []
    for n,f in [(11,.13306),(16,.15063)]:
        l = linear(mode(n),f,144,96)
        for j in [None,80,640,1280,2560]:
            y,_ = measure(n,f,j)
            x = frozen(n,f,j,144,96) if j else l
            out.append(dict(start=j, n=n, rate=f, one=rel(l,y), two=rel(x,y)))
            if not j:
                check(rel(l,y)<2e-8, 'tangent solution')
                for side in [-1,1]:
                    for a in (9,18,36,72):
                        check(winding(n,side,.5,a)==side, 'prepared winding')
                    check(winding(n,side,N/(2*n),36) is None, 'signal vanishes')
                for angle,comm in [(-RATE,1),(RATE,0)]:
                    u,_=measure(n,f,None,angle=angle,comm=comm)
                    check(rel(linear(mode(n,angle,comm),f,144,96,angle),u)<2.e-8,
                          'angle and cross controls')
                    if not comm:
                        check(peak(u[:,1])<1e-7, 'absent cross channel')
            if j==80:
                check(rel(x,y)>.4, 'do not erase the transient')
            if j==2560:
                check(rel(x,y)<.0004, 'late reduction')
    return out

def response(n, eta, f):
    h, poles = blocks(n, np.array(f))
    a = combine(h,eta)
    return a, poles


def auto(start):
    """Choose the gain reading with the largest difference between polarization limits."""
    frequencies = np.arange(2049)/4096
    grid = []
    for n in (8,11,14,16):
        values, _ = blocks(n,frequencies)
        parallel = values[0,:,0]
        transverse = combine(values,0)[:,0]
        j = int(abs(transverse-parallel).argmax())
        grid.append((abs(transverse[j]-parallel[j]),n,j,transverse[j],parallel[j]))
    gap,n,j,a,b = max(grid)
    f = j/4096
    y,_ = measure(n,f,start,288,240)
    obs = gain(y,f,192,240)[0]
    z = (obs-a)/(b-a)
    pred = float(z.real)
    check(0<pred<1, 'interior estimate')
    truth = float(abs((U+1j*V)@mixed_state(prepare(start)[0])[0])**2)
    check(abs(truth-pred)<.011, 'polarization from one line')
    return dict(n=n, bin=j, gap=float(gap), ratio=pred, residual=float(z.imag), reference=truth)


def test():
    previous = first_experiment()
    controls = control()
    samples = compare()
    freq = np.arange(2049)/4096
    calibrated = {str(start):auto(start) for start in (1280,1920,2560)}
    for row in samples:
        n,t0 = row['order'],row['start']
        e = calibrated[str(t0)]
        eta = sqrt(e['reference'])
        h,poles = blocks(n,freq)
        check(peak(h[0]-transfer(mode(n),freq))<1e-9 and peak(poles)<1, 'stable solutions')
        predicted = combine(h,eta)
        recovered = combine(h,sqrt(e['ratio']))
        long = impulse_table(n,t0,length=420,active=1)[:,:,0]
        if n>1:
            check(peak(np.fft.rfft(long,4096,axis=0)-predicted)<5e-8,
                  'analytic transfer from two modes')
        row['infinite'] = dict(
            bins=abs(predicted).argmax(axis=0).tolist(),
            maximal=abs(predicted).max(axis=0).tolist(),
            parallel=abs(h[0,::8,0]).tolist(), transverse=abs(combine(h,0)[::8,0]).tolist(),
            poles=[[[float(abs(x)),float(np.angle(x)/tau)] for x in
                    sorted(block,key=lambda y:-np.angle(y))] for block in poles[:2]])
        j = row['maxima'][0]
        best = max(row['rows'],key=lambda e:e['observed'][0])
        check(j==best['bin'] and row['mirror']<1e-7 and row['dose']<2e-6, 'direct trial')
        check(max(t['err'] for t in row['rows'])<.016 and row['long_error']<.02,'late response')
        row['from_one_gain'] = rel(recovered,predicted)
        check(row['from_one_gain']<.035,'calibrated spectrum')
        if n>1:
            check(abs(row['ring']['peak_bin']-j)<13 and row['ring']['late_over_first']<.25
                  and row['ring']['peak_bin']==row['long_ring']['peak_bin'],
                  'finite free transient')
        else:
            check(j==0 and row['ring']['late_over_first']>.6,'slow mode')
    return dict(previous=previous, control=controls, trials=samples, solve=calibrated,
                drive=96, tail=48, denominator=4096, paired_instruments=0)


if __name__ == '__main__':
    import json
    print(json.dumps(test(), indent=2))
