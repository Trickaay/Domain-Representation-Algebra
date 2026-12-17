"""Private parameters live here. No fitted model reads them."""
from cmath import exp
from math import pi,sqrt
from random import Random
from pathlib import Path
import sys
from observer import apply

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'curvature'))
from worlds import direct,quarter
sys.path.pop(0)

REPEATS = 24


def world(i):
    rng = Random(84000+i)
    frames = []
    for j in range(2):
        rot = exp(2j*pi*rng.random())
        m = (rot*rng.uniform(.72,1.32),
             rot*complex(rng.uniform(-.35,.35),rng.choice([-1,1])*rng.uniform(.72,1.32)))
        offset = complex(rng.uniform(-2,2),rng.uniform(-2,2))
        frames.append((m,offset,rng.uniform(.6,1.9),rng.uniform(-1,1),
                       rng.uniform(.6,1.9),rng.uniform(-1,1),rng.uniform(.0015,.0038)))
    values = [rng.uniform(.05,.13),-rng.uniform(.05,.13)]
    if i%3==0:
        values[(i//3)%2] = 0.
    if i%2:
        values.reverse()
    if i>=1000:
        pair = ((i-1000)//2)%9
        values = [sign*rng.uniform(.05,.13) for sign in (pair//3-1,pair%3-1)]
    return frames,values


def frame_read(frame,rng,strength):
    m,offset,_,_,_,_,sigma = frame
    def read(z):
        return offset+apply(m,z)+strength*sigma*complex(rng.gauss(0,1),rng.gauss(0,1))
    return read


def handoff(i,frames,strength):
    rng = Random(140000+i)
    points = []
    for _ in range(2):
        u = exp(2j*pi*rng.random())
        z = complex(rng.uniform(-.5,.5),rng.uniform(-.5,.5))
        points.extend((z,z+1.2*u,z+(.24+1.15j)*u))
    points.extend(exp(2j*pi*rng.random()) for _ in range(4))
    logs = []
    for frame in frames:
        read = frame_read(frame,rng,strength)
        logs.append([sum(read(v) for _ in range(REPEATS))/REPEATS for v in points])
    return logs


def visit(i,j,step,frame,x,mode,strength):
    site = step^j
    rng = Random(160000+4*i+step*2+j)
    m,offset,g,b,g2,b2,sigma = frame
    if mode=='remount' and step and j==0:
        frame = ((m[0],-m[1]),*frame[1:])
    read = frame_read(frame,rng,strength)
    s,h = direct(x,1.)
    outer = direct(x,2.)[0]
    # A quadratic error on the ring encoder grows with total length.
    if (mode=='reader' and j==i%2) or (mode=='site' and site==i%2):
        s,outer = s+.061*s*s,outer+.061*outer*outer
    chord = quarter(0. if mode=='partial' else x,2.)
    phase = exp(2j*pi*h)
    # Site-specific directions in a reproducible frame, no direction labels sent.
    u = exp(1j*(site+.03*i))
    targets = (0j,u,(-.16+.95j)*u)
    def scalar(z,g,b):
        return b+g*(z+sigma*strength*rng.gauss(0,1))
    rows = []
    for _ in range(REPEATS):
        sizes = tuple(scalar(v,g,b) for v in (0.,s,outer))
        transport = tuple(tuple(read(turn*z) for z in targets)
                          for turn in (phase,phase.conjugate(),1))
        cross = tuple(scalar(v,g2,b2) for v in (0.,2.,chord))
        rows.append((sizes,transport,cross))
    return rows


def record(i,mode='clean'):
    frames,x = world(i)
    strength = 4 if mode=='noisy' else 1
    anchors = handoff(i,frames,strength)
    # A complete copy uses a flat apparatus with a programmed observation map.
    # Its output is exactly the same as the curved record, including noise.
    data = [[visit(i,j,step,frames[j],x[step^j],mode,strength)
             for j in range(2)] for step in range(2)]
    truth = [0.,0.] if mode in ('partial','copy') else x
    return anchors,data,truth
