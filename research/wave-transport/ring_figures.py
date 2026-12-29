"""Vector plates for Radial currents and their phase lifts. No external data."""
import argparse
from fractions import Fraction as F
from math import sin, cos, tau, sqrt
from pathlib import Path
import figures as f
from figures import plate, label, line, box, dot, SEA, FIRE, INK, SOFT, BG, RULE
from reportlab.lib.colors import HexColor


def curve(c, xy, color=SEA, w=1.6, dash=None):
    path = c.beginPath()
    for i, (x, y) in enumerate(xy):
        (path.lineTo if i else path.moveTo)(x, y)
    c.setLineWidth(w)
    c.setStrokeColor(HexColor(color))
    c.setDash(dash or [])
    c.drawPath(path)
    c.setDash([])


def lift():
    c = plate('lift', 167)
    x, y, r = 83, 84, 54
    label(c, 5, 150, '01   Common sphere data', 10.2, INK, True)
    label(c, 192, 150, '02   Two radial phase gradients', 10.2, INK, True)
    c.setLineWidth(.85)
    c.setStrokeColor(HexColor(RULE))
    c.circle(x, y, r, stroke=1, fill=0)
    c.ellipse(x-18, y-r, x+18, y+r)
    c.ellipse(x-r, y-14, x+r, y+14)
    line(c, x, y-60, x, y+60)
    line(c, x-62, y, x+62, y)
    # Orthographic view in the X,Z plane with 15-degree tilt.
    tilt = tau/24
    px, py = x+r*8/9, y+r*(-cos(tilt)-4*sin(tilt))/9
    line(c, x, y, px, py, INK, 1.45)
    dot(c, px, py, 5, '#FFFFFF')
    dot(c, px, py, 3, SEA)
    label(c, 145, py-2, 'b', 11, SEA, True, 'left')
    label(c, x, 9, '(8/9, 4/9, -1/9)', 9.5, SOFT, False, 'center')
    for u, txt in [(204, 'Phase slope'), (316, 'Normal stress'), (417, 'Energy flux')]:
        label(c, u, 120, txt, 9, SOFT, False, 'center')
    for u, a, b, d, color in [(90, '-1/3', '-1/6', '-3/4', FIRE),
                               (52, '+1/3', '+7/6', '+3/4', SEA)]:
        line(c, px+5, py, 164, u, color, 1.2)
        dot(c, 164, u, 2, color)
        for z, t in [(204, a), (316, b), (417, d)]:
            label(c, z, u-4, t, 12.5, color, True, 'center')
    line(c, 170, 107, 462, 107)
    line(c, 170, 71, 462, 71)
    line(c, 170, 33, 462, 33)
    label(c, 316, 9, 'Same density 9/4 and outward current 2', 9.5, SOFT, False, 'center')
    c.save()


def pulses():
    c = plate('pulses', 165)
    label(c, 3, 150, 'Radial contributions over one interband beat', 10.2, INK, True)
    y0 = 81
    for v in (-6, -3, 0, 3, 6):
        y = y0+8.3*v
        line(c, 28, y, 316, y, RULE if v else SOFT, .55)
        label(c, 20, y-3, str(v), 8.6, SOFT, False, 'right')
    for i, mark in enumerate(['0', '1/4', '1/2', '3/4', '1']):
        x = 28+72*i
        line(c, x, 29, x, 133, RULE, .55)
        label(c, x, 12, mark, 8.7, SOFT, False, 'center')
    for v, name, color, width, dash, index in [
        (4, 'Convection', SEA, 1.8, None, 0), (-6, 'Tensor term', FIRE, 1.8, [4, 2], 1),
        (-2, 'Total current', INK, 2.1, None, 2), (0, 'Energy flux', SOFT, .9, [2, 2], 3)]:
        curve(c, [(28+i, y0+8.3*v*sin(tau*i/288)) for i in range(289)], color, width, dash)
        line(c, 336, 119-index*24, 360, 119-index*24, color, width, dash)
        label(c, 367, 116-index*24, name, 9.6, color, True)
    label(c, 461, 12, 'Time / period', 8.6, SOFT, False, 'right')
    c.save()


def timing():
    c = plate('timing', 167)
    label(c, 5, 151, 'A    Two turning points', 10.3, INK, True)
    label(c, 197, 151, 'B    Independent timings across four factors', 10.3, INK, True)
    r, x0, y0 = 56, 86, 76
    line(c, x0, y0-r-2, x0, y0+r+2)
    c.setStrokeColor(HexColor(RULE))
    c.circle(x0, y0, r, stroke=1, fill=0)
    t = tau/28
    for z, text, sign, color in [(3/5, '3/5', -1, SEA), (-5/13, '-5/13', 1, FIRE)]:
        w, y = sqrt(1-z*z)*r, y0+z*r*cos(t)
        c.setStrokeColor(HexColor(color))
        c.ellipse(x0-w, y-w*sin(t), x0+w, y+w*sin(t))
        for j in range(3):
            a = tau*j/3
            px = x0-sign*w*sin(a)
            py = y-sign*w*cos(a)*sin(t)
            dot(c, px, py, 3, color)
        label(c, 7, y-3, text, 8.7, color, True)
    label(c, 87, 4, 'Clock positions 0, 3, 6', 8.8, SOFT, False, 'center')
    ranks = [81, 108, 135, 144, 171, 180, 189, 192, 219, 228, 237, 240, 249, 252, 255, 256]
    for i, value in enumerate([0, 81, 189, 256]):
        y = 24+value*.406
        line(c, 221, y, 461, y, FIRE if value == 189 else RULE, .65, [3, 2] if value == 189 else [])
        label(c, 215, y-3, str(value), 8.6, FIRE if value == 189 else SOFT, False, 'right')
    for i, v in enumerate(ranks):
        box(c, 224+14.9*i, 24, 9, .406*v, SEA)
        if i in (0, 3, 7, 11, 15):
            label(c, 229+14.9*i, 10, str(i+1), 8.5, SOFT, False, 'center')
    label(c, 455, 134, 'Rank after each setting', 8.4, SOFT, False, 'right')
    c.save()


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', type=Path, default=f.DEFAULT)
    f.DEST = ap.parse_args().out
    f.DEST.mkdir(exist_ok=True, parents=True)
    f.PAPER = 'Radial currents and their phase lifts'
    lift()
    pulses()
    timing()
