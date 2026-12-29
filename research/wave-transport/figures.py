"""Regenerate vector figures from the adjacent study. Requires ReportLab."""
from pathlib import Path
from math import atan2, cos, sin, tau
import argparse
import csv
import json
import reportlab
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from reportlab.pdfgen import canvas

HERE = Path(__file__).resolve().parent
STUDY = HERE.parents[1]/'experiments/wave-transport'
FONTS = Path(reportlab.__file__).parent/'fonts'
for name, file in [('Vera', 'Vera.ttf'), ('Vera-Bold', 'VeraBd.ttf')]:
    pdfmetrics.registerFont(TTFont(name, str(FONTS/file)))
PAPER = 'Four wave channels and the limits of transport'
INK, SEA, FIRE, SOFT = '#172E42', '#007366', '#A84220', '#435C69'
RULE, BG = '#C9D9DC', '#EDF4F4'
DEFAULT = HERE/'figures'


def plate(name, height):
    c = canvas.Canvas(str(DEST/(name+'.pdf')), pagesize=(464, height), invariant=1,
                      bottomup=1, pageCompression=1, initialFontName='Vera')
    c.setTitle(PAPER+' | '+name)
    c.setAuthor('Richard Cross · Cross Dynamics')
    c.setCreator('Cross Dynamics / figures.py')
    c.setLineCap(1)
    c.setLineJoin(1)
    return c


def label(c, x, y, value, size=9, color=INK, bold=False, align='left', mono=False):
    font = 'Vera-Bold' if bold else 'Vera'
    size = size if mono else size*.94
    width = pdfmetrics.stringWidth(str(value), font, size)
    low = x - width*{'left': 0, 'center': .5, 'right': 1}[align]
    if not 0 <= low <= 464-width:
        raise ValueError((value, low, width))
    c.setFont(font, size)
    c.setFillColor(HexColor(color))
    {'left': c.drawString, 'right': c.drawRightString,
     'center': c.drawCentredString}[align](x, y, str(value))


def line(c, x, y, x1, y1, color=RULE, w=.6, dash=None):
    c.setStrokeColor(HexColor(color))
    c.setLineWidth(w)
    c.setDash(dash or [])
    c.line(x, y, x1, y1)
    c.setDash([])


def box(c, x, y, w, h, color):
    c.setFillColor(HexColor(color))
    c.rect(x, y, w, h, fill=1, stroke=0)


def dot(c, x, y, r, color):
    c.setFillColor(HexColor(color))
    c.circle(x, y, r, fill=1, stroke=0)


def axes():
    c = plate('paths', 157)
    data = {'tri': [], 'kag': []}
    with (STUDY/'inputs/routes.csv').open(encoding='ascii', newline='') as stream:
        for r in csv.DictReader(stream):
            data[r['route']].append(int(r['phaseClass']))
    for j, (key, readings) in enumerate(data.items()):
        x0 = 25+232*j
        w = 187
        label(c, x0, 143, ['Triangle', 'Kagome'][j], 10, INK, True)
        label(c, x0+w, 143, f'{len(readings)-1} steps', 9, SOFT, align='right')
        y = lambda v: 70+112*v
        for k in [-.25, 0, .25, .5]:
            label(c, x0-5, y(k)-2, '0' if not k else f'{k:.2f}'.replace('0.', '.'), 8,
                  SOFT, align='right')
            line(c, x0, y(k), x0+w, y(k), RULE, .6)
        for i in range(10):
            x = x0+i*w/9
            line(c, x, 29, x, y(.5), RULE, .35)
            label(c, x, 17, i, 8, SOFT, align='center')
        for k, col in [(1, SEA), (0, SOFT), (-1, FIRE)]:
            phases = [0.]
            for a, b in zip(readings, readings[1:]):
                t = tau*(b-a)/9
                phases.append(phases[-1]+2*atan2(k*81*sin(t), 400+k*81*cos(t))/tau)
            path = c.beginPath()
            for i, ph in enumerate(phases):
                xx = x0+i*w/(len(phases)-1)
                (path.lineTo if i else path.moveTo)(xx, y(ph))
                if i % ((len(phases)-1)//9) == 0:
                    dot(c, xx, y(ph), 1.55, col)
            c.setStrokeColor(HexColor(col))
            c.setLineWidth(1.0 if k else .8)
            c.setDash([] if k else [2, 2])
            c.drawPath(path, stroke=1)
            c.setDash([])
            label(c, x0+w+4, y(phases[-1])-3, {1:'+1', 0:'0', -1:'-1'}[k], 8.5, col, True)
    label(c, 232, 2, 'Shared interval number', 8.5, SOFT, align='center')
    c.save()


def weights():
    c = plate('weights', 145)
    levels = REPORT['hom']['levels']
    dims = levels[-1]['source_weights']
    visible = levels[0]['source_weights']
    label(c, 1, 132, 'Dimension at each weight', 10, INK, True)
    for x, col, value in [(238, SEA, 'Power only'), (341, '#D69669', 'Direction needed')]:
        box(c, x, 132, 7, 7, col)
        label(c, x+13, 132, value, 9, SOFT)
    for tick in [0, 20, 40, 60]:
        label(c, 16, 20+tick*1.26, tick, 8, SOFT, align='right')
        line(c, 22, 22+tick*1.26, 462, 22+tick*1.26)
    for j, (full, part) in enumerate(zip(dims, visible)):
        x = 49+48*j
        box(c, x-14, 22, 28, part*1.26, SEA)
        box(c, x-14, 22+part*1.26, 28, (full-part)*1.26, '#D69669')
        label(c, x, 26+full*1.26, full, 9, INK, True, 'center')
        if part > 7:
            label(c, x, 18.8+part*.63, part, 8.5, '#FFFFFF', True, 'center')
        label(c, x, 8, j-4, 9, SOFT, align='center')
    c.save()


def regimes():
    c = plate('scales', 113)
    f = lambda s: 9 + 444*s/.65
    label(c, 8, 99, 'Isotropic calibration', 10, INK, True)
    label(c, 454, 99, 'Pair moment  s = 1 / scale²', 9, SOFT, align='right')
    for a, b, color, val, col in [(0, 1/3, '#DCEFE8', 'Full overlap possible', SEA),
                                  (1/3, 1/2, '#FAEBCB', 'Power overlap only', '#77450A'),
                                  (1/2, .65, '#F5DFD5', 'Power excludes', FIRE)]:
        box(c, f(a), 44, f(b)-f(a), 25, color)
        label(c, (f(a)+f(b))/2, 53, val, 8.7, col, True, 'center')
    for a, v in [(0,'0'), (1/3, '1/3'), (.5, '1/2'), (.65, '0.65')]:
        line(c, f(a), 41, f(a), 72, SOFT, .7)
        label(c, f(a), 78, v, 8.8, INK, align='center')
    for a, t, j in [(1/4, 'Scale 2', 0), (121/361, '19/11', 1), (4/9, '3/2', 2)]:
        x = f(a)
        line(c, x, 34, x, 44, INK, .75)
        dot(c, x, 44, 2.3, INK)
        label(c, x, 22, t, 9, INK, True, 'center')
        label(c, x, 9, ['s = 1/4','s = 121/361','s = 4/9'][j], 8, SOFT, align='center')
    c.save()


def menu():
    c = plate('seven', 149)
    left, right = REPORT['collisions']['minimal']
    assert left[-1] == right[-1] == 'ZZZZ'
    label(c, 1, 136, 'A common reading', 9.5, INK, True)
    label(c, 140, 136, 'Then all six readings from one row', 9.5, INK, True)
    x = [161+55*i for i in range(6)]
    line(c, 75, 82, 115, 82, INK)
    line(c, 115, 55, 115, 109, INK)
    for words, y, color in [(left, 109, SEA), (right, 55, FIRE)]:
        line(c, 115, y, 138, y, color)
        for xx, w in zip(x, words):
            for j, v in enumerate(w):
                box(c, xx-21+11*j, y-8, 10, 16, INK if v == 'Z' else color)
                label(c, xx-16+11*j, y-3, v, 9, '#ffffff', True, 'center', True)
    for xx in x:
        line(c, xx, 66, xx, 98, SOFT, .8, [1.5, 2])
    box(c, 12, 71, 63, 22, INK)
    label(c, 43.5, 78.3, 'ZZZZ', 12, '#FFFFFF', True, 'center', True)
    label(c, 1, 19, 'Why a full row?', 9.3, INK, True)
    label(c, 104, 19, 'An omitted X word and an omitted Y word can hide a rival together.', 9, SOFT)
    label(c, 104, 5, 'Dashes show six disjoint examples among the 36 possible pairs.', 9, SOFT)
    c.save()


if __name__ == '__main__':
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument('--out', type=Path, default=DEFAULT)
    DEST = args.parse_args().out
    DEST.mkdir(parents=True, exist_ok=True)
    REPORT = json.loads((STUDY/'results/exact.json').read_bytes())
    axes()
    weights()
    regimes()
    menu()
