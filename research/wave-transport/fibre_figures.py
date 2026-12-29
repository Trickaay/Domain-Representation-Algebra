"""Vector figures for Lifted paths, harmonics and resonance."""
import argparse
import csv
import json
from fractions import Fraction
from math import cos, sin, tau, pi, sqrt, log1p
from pathlib import Path

import figures as f
from figures import plate, label, line, box, dot, INK, SOFT, BG, RULE, SEA, FIRE
from ring_figures import curve
from reportlab.lib.colors import HexColor

PURPLE, LIGHT = '#6D54A4', '#FFFFFF'


def xy(x, y, radius, turn):
    return x+radius*cos(tau*turn), y+radius*sin(tau*turn)


def circ(c, x, y, radius, color=RULE, width=.7):
    c.setLineWidth(width)
    c.setStrokeColor(HexColor(color))
    c.circle(x, y, radius, stroke=1, fill=0)


def domains(data):
    """Common time law. The angular samples and the triangle have distinct roles."""
    c = plate('domains', 163)
    study = data['geometry9']['probe']
    record = study['winner']
    label(c, 66, 149, '9 + 7 angles', 10, INK, True, 'center')
    label(c, 285, 149, 'One drive period at n = 2', 10, INK, True, 'center')
    label(c, 442, 149, 'X', 10, INK, True, 'center')
    line(c, 141, 5, 141, 159, RULE, .8)
    x, y = 66, 82
    circ(c, x, y, 43)
    circ(c, x, y, 28)
    point = lambda i: xy(x, y, 43, .25+i/9)
    for a,b in zip(record['vertices'],record['vertices'][1:]):
        line(c, *point(a), *point(b), INK, 1.3)
    for j in range(9):
        dot(c, *point(j), 3.6, SEA)
        u,v = xy(x, y, 56, .25+j/9)
        label(c, u, v-2.9, j, 9.1, INK, j in record['vertices'], 'center')
    for j in range(7):
        dot(c, *xy(x, y, 28, .25+(j+.5)/7), 3, FIRE)
    label(c, 66, 4, 'Path   0 – 1 – 3 – 0', 9.5, INK, True, 'center')
    for j in range(5):
        u=194+52*j
        line(c,u,17,u,132,RULE,.55,[2,2])
    for j, (code, key, sign, den, color) in enumerate([
        ('−9', 'hyp', -1, 400, FIRE),('9', '', 0, 400, INK),('+9','sphere',1,400, SEA)
    ]):
        from math import atan2
        y=115-41*j
        label(c,166,y-3,code,11,color,True,'center')
        line(c,194,y,402,y,RULE,.55)
        delta = 2*record['order']*sum(
            atan2(81*sign*sin(tau*d/9), den+81*sign*cos(tau*d/9)) for d in record['steps'])
        value = record[key][0]/study['scale'] if key else 1.
        assert abs(cos(delta)-value)<1e-12
        label(c,461,y-3,('%+.3f'%value).replace('-', '−'),9.7,color,True,'right')
        for angle,stroke in [(0,SOFT),(delta,color)]:
            c.setStrokeColor(HexColor(stroke))
            c.setLineWidth(1.7 if angle==delta else .85)
            c.setDash([] if angle==delta else [3,2])
            path = c.beginPath()
            for i in range(241):
                (path.lineTo if i else path.moveTo)(194+208*i/240,y+14*cos(angle-2*tau*i/240))
            c.drawPath(path,stroke=1,fill=0)
            c.setDash([])
    label(c,297,4,'Input dashed   /   Return solid',8.9,SOFT,False,'center')
    c.showPage()
    c.save()


def clock():
    c = plate('quarter', 192)
    x, y, r = 96, 94, 62
    circ(c, x, y, r)
    circ(c, x, y, 46)
    label(c, x, y+2, '36', 18, INK, True, 'center')
    label(c, x, y-11, 'addresses', 8.5, SOFT, False, 'center')
    for i in range(36):
        a = .25+i/36
        color = SEA if i % 4 == 0 else PURPLE if i % 2 == 0 else FIRE
        line(c, *xy(x, y, r-(7 if i % 4 == 0 else 3), a),
             *xy(x, y, r+2, a), color, 1.55 if i % 2 == 0 else 1)
        if i % 4 == 0:
            u, v = xy(x, y, 76, a)
            label(c, u, v-3.5, i//4, 10.5, color, True, 'center')
    for i, value in enumerate(['1', 'i', '−1', '−i']):
        a = .25+i/4
        color = [SEA, FIRE, PURPLE, FIRE][i]
        dot(c, *xy(x, y, 46, a), 3.6, color)
        u, v = xy(x, y, 32, a)
        label(c, u, v-3, value, 10.6, color, True, 'center')
    label(c, 209, 167, 'Same state, two ways to read it', 11.3, INK, True)
    for i, title in enumerate(['0°', '90°', '180°', '270°']):
        j = 303+43*i
        label(c, j, 138, title, 9, SOFT, False, 'center')
        for k, value in enumerate([1, [2, 0, 2, 4][i], [2, 4, 2, 0][i]]):
            y0 = 117-30*k
            shade = [INK, SEA, FIRE][k]
            if value:
                box(c, j-6.5, y0-3, 13, 3.7*value, shade)
            else:
                circ(c, j, y0, 2, shade, 1.1)
    for k, name in enumerate(['Alone', 'Forward i', 'Reverse −i']):
        y0 = 117-30*k
        label(c, 209, y0-3, name, 9.6, [INK, SEA, FIRE][k], True)
        line(c, 281, y0-4, 455, y0-4)
    label(c, 209, 25, 'A reference separates opposite quarter steps.', 8.9, SOFT)
    label(c, 209, 10, 'The isolated intensity is one in either case.', 8.9, SOFT)
    c.save()


def route():
    with (f.STUDY/'inputs/routes.csv').open(encoding='ascii', newline='') as fh:
        path = [(int(a['liftX']), int(a['liftY'])+1) for a in csv.DictReader(fh)
                if a['route'] == 'kag']
    assert path[0] == (0, 0) and path[-1] == (36, 54)
    return path


def lifts():
    c = plate('lifts', 199)
    pts = route()
    label(c, 3, 181, 'A    Same relative phase', 10, INK, True)
    label(c, 222, 181, 'B    Different forward windings', 10, INK, True)
    circ(c, 110, 94, 61)
    for k in range(18):
        a = .25-k/18
        u, v = xy(110, 94, 61, a)
        dot(c, u, v, 4 if k % 2 == 0 else 2.8, SEA)
        dot(c, u, v, 2 if k % 2 == 0 else 1.45, LIGHT)
        dot(c, u, v, 1.4, FIRE)
    line(c, 110, 94, 110, 155, INK, 1)
    label(c, 117, 139, 'start', 8.4, SOFT)
    for j in range(4):
        y = 38+38*j
        line(c, 241, y, 451, y)
        label(c, 233, y-3, str(j), 9, SOFT, align='right')
    for l, name in [(0, 'Saved'), (1, 'Graph')]:
        values = [(2*a+3*b)/234 if l else b/18 for a, b in pts]
        col = [SEA, FIRE][l]
        curve(c, [(241+i*210/99, 38+t*38) for i, t in enumerate(values)], col, 1.5)
        for k in range(0, 100, 11):
            dot(c, 241+210*k/99, 38+values[k]*38, 2.7, col)
        label(c, 450, 46+38*values[-1], name, 9, col, True, 'right')
    for k in (0, 3, 6, 9):
        label(c, 241+210*k/9, 23, k, 8.7, SOFT, False, 'center')
    label(c, 110, 4, 'Projected phase, one turn back', 9, SOFT, False, 'center')
    label(c, 343, 4, 'Common interval', 9, SOFT, False, 'center')
    c.save()


def queries(data):
    c = plate('queries', 123)
    label(c, 4, 107, 'When to ask for another phase', 10.4, INK, True)
    label(c, 459, 107, 'Unique readings', 9, SOFT, align='right')
    for i in range(10):
        x = 110+3*i*11
        line(c, x, 27, x, 96)
        label(c, x, 12, i, 8.2, SOFT, align='center')
    for r, (name, key, power) in enumerate([('Signed', 'saved', '1'),
                                             ('Graph, squared', 'graph', '2'),
                                             ('Saved, squared', 'saved', '2')]):
        height = 82-23*r
        line(c, 110, height, 407, height)
        label(c, 4, height-3, name, 9.5, INK, True)
        points = data['unwind']['kag']['lifts'][key][power]['asked']
        for t in points:
            dot(c, 110+3*t, height, 2.8, FIRE if t % 11 else SEA)
        circ(c, 407, height, 2.6, SEA)
        label(c, 457, height-3, len(points), 10.3, INK, True, 'right')
    c.save()


def gains(data):
    c = plate('gains', 186)
    label(c, 3, 169, 'A    Signed height on a radial profile', 10, INK, True)
    label(c, 235, 169, 'B    Squared gain by angular degree', 10, INK, True)
    line(c, 15, 86, 199, 86)
    line(c, 15, 147, 15, 25)
    line(c, 87, 28, 87, 146, SOFT, .7, [3, 2])
    for sign, col in ((1, SEA), (-1, FIRE)):
        pts = [(15+72*j/50, 86+sign*57*3/(3+(j/50)**2)) for j in range(126)]
        curve(c, pts, col)
        dot(c, *pts[50], 3.5, col)
    for x, txt in [(15, '0'), (87, '1'), (195, '2.5')]:
        label(c, x, 11, txt, 9, INK, align='center')
    label(c, 129, 11, 'radius', 8.2, SOFT)
    label(c, 95, 141, '+0.75', 9.5, SEA, True)
    label(c, 95, 25, '−0.75', 9.5, FIRE, True)
    grid = {r['height']: r for r in data['depth']['levels']}
    for j in range(9):
        label(c, 282+20*j, 139, j, 9, SOFT, align='center')
    for k, height in enumerate(['0', '1/4', '1/2', '3/4', '1']):
        y = 119-21*k
        label(c, 262, y-3, height, 9, SOFT, True, 'right')
        row = grid[height]
        for i, a in enumerate(row['gains_squared']):
            x = 282+20*i
            val = float(Fraction(a))
            box(c, x-9, y-9, 18, 18, BG)
            if val:
                dot(c, x, y, 1.4+7*sqrt(log1p(val)/log1p(81)), SEA)
            else:
                line(c, x-3, y-3, x+3, y+3, FIRE, 1.4)
                line(c, x-3, y+3, x+3, y-3, FIRE, 1.4)
    label(c, 235, 12, 'Height at left', 8.7, SOFT)
    label(c, 459, 12, 'Crosses mark exact zeros', 8.7, FIRE, True, 'right')
    c.save()


def triangles():
    c = plate('triangles', 161)
    for i, (name, steps) in enumerate([('Wide    0  3  6', [0, 3, 6]),
                                        ('Narrow    0  1  3', [0, 1, 3])]):
        x, y = 67+140*i, 74
        label(c, x, 146, name, 9.8, INK, True, 'center')
        circ(c, x, y, 42)
        for j in range(9):
            a = .25+j/9
            u, v = xy(x, y, 55, a)
            label(c, u, v-2.5, j, 8.8, INK if j in steps else SOFT,
                  j in steps, 'center')
        for sg, col in [(1, SEA), (0, SOFT), (-1, FIRE)]:
            for u, v in zip(steps, steps[1:]+steps[:1]):
                a, b = .25+u/9, .25+v/9
                x1, y1 = xy(x, y, 42, a)
                x2, y2 = xy(x, y, 42, b)
                if not sg:
                    line(c, x1, y1, x2, y2, SOFT, .8, [2, 2])
                    continue
                # The chart circle centre solves C.p=(|p|^2-k)/2.
                th = pi*(b-a)
                dist = 42*(1-sg/.45**2)/(2*cos(th))
                cx, cy = xy(x, y, dist, (a+b)/2)
                r = sqrt((x1-cx)**2+(y1-cy)**2)
                m = complex(x1-cx, y1-cy)
                n = complex(x2-cx, y2-cy)
                pts = [complex(cx, cy)+m*(n/m)**(i/60) for i in range(61)]
                curve(c, [(z.real, z.imag) for z in pts], col, 1.2)
        for j in range(9):
            dot(c, *xy(x, y, 42, .25+j/9), 2.7 if j in steps else 1.8,
                INK if j in steps else RULE)
    label(c, 289, 126, 'Three geodesic arcs', 10.3, INK, True)
    for i, (title, col) in enumerate([('Spherical', SEA), ('Flat', SOFT), ('Hyperbolic', FIRE)]):
        y = 100-20*i
        line(c, 289, y+2, 315, y+2, col, 1.5, [3, 2] if i == 1 else None)
        label(c, 325, y, title, 9.4, col, True)
    label(c, 289, 30, 'All nine stations lie at', 9, SOFT)
    label(c, 289, 17, 'chart radius 9/20.', 9, SOFT)
    c.save()


def resonance(sim):
    c = plate('spectra', 167)
    label(c, 3, 150, 'A    Response after 96 driven steps', 10, INK, True)
    label(c, 273, 150, 'B    After the drive stops', 10, INK, True)
    for j in range(4):
        y = 33+31*j
        line(c, 21, y, 246, y)
        label(c, 13, y-3, j, 8.8, SOFT, align='right')
    for j in (0, 128, 256, 384, 512):
        label(c, 21+225*j/512, 17, j, 8.7, SOFT, align='center')
    label(c, 129, 2, 'Drive bin, spacing 1/4096', 8.6, SOFT, align='center')
    for j in range(4):
        label(c, 313+j*44, 17, j+1, 8.7, SOFT, align='center')
    line(c, 292, 33, 454, 33)
    label(c, 374, 2, 'Window of twelve steps', 8.6, SOFT, align='center')
    for i, col in enumerate([SEA, FIRE]):
        t = sim['resonance']['trials'][i]
        pts = [(21+225*j/64, 33+31*u) for j, u in enumerate(t['spectrum'][0][:65])]
        curve(c, pts, col, 1.8, [4, 2] if i else None)
        label(c, 234, 132-i*14, 'n = '+str(t['order']), 9.2, col, True, 'right')
        yp = t['ring']['amplitudes']
        for k, v in enumerate(yp):
            box(c, 302+44*k+12*i, 34, 10, 86*v/yp[0], col)
    label(c, 374, 128, 'First window = 1', 8.5, SOFT, align='center')
    c.save()


def mixture(sim):
    c = plate('mixture', 167)
    q = sim['interaction']['records'][1]
    for j, (title, item, col) in enumerate([('A   Linear channel', 'first', SEA),
                                           ('B   Mixed radial channel', 'radial', FIRE)]):
        x = 5+238*j
        label(c, x, 148, title, 10, INK, True)
        a = q[item]['amplitudes']
        high = max(a)
        for h in range(3):
            line(c, x+21, 29+47*h, x+212, 29+47*h)
        for k, v in enumerate(a[:26]):
            pos = x+23+7.45*k
            box(c, pos-2.7, 29, 5.4, max(94*v/high, .3), col)
            if k % 6 == 0:
                label(c, pos, 15, k, 8.8, SOFT, align='center')
            if v > .25*high:
                label(c, pos, 32+94*v/high, k, 9.2, col, True, 'center')
        label(c, x+110, 0.5, 'Temporal bin, 128 steps', 8.5, SOFT, align='center')
    c.save()


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', type=Path, default=f.DEFAULT)
    f.DEST = ap.parse_args().out
    f.DEST.mkdir(exist_ok=True, parents=True)
    f.PAPER = 'Lifted paths, harmonics and resonance'
    data = json.loads((f.STUDY/'results/exact.json').read_bytes())
    sim = json.loads((f.STUDY/'results/simulation.json').read_bytes())
    clock()
    domains(data)
    lifts()
    queries(data)
    gains(data)
    triangles()
    resonance(sim)
    mixture(sim)
