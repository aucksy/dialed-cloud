"""Batch 1: the letters as plain outlines (cap height = 1), so that words can be milled, inlaid and measured without Blender. Run on the laptop once: python info_b1_fonts.py  -> info_data/b1_fonts.json"""
import json, os
import numpy as np
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
from shapely.geometry import Polygon
from shapely.ops import unary_union
H = os.path.dirname(os.path.abspath(__file__)); C = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789:.,%/°+-' "; out = {}
FONTS = dict(mill=('sairasemicondensed_600', .055, 0), saira=('sairasemicondensed_600', 0, 0), din=('barlowsemicondensed_700', 0, 0), tall=('barlow_condensed_semibold', 0, 0), show=('bigshouldersdisplay_600', 0, .011))      # file, round corners, fatter


def flat(font, g, k):
    p = DecomposingRecordingPen(font); font[g].draw(p); R, c = [], []
    for op, a in p.value:
        if op == 'moveTo': c = [a[0]]
        elif op == 'lineTo': c.append(a[0])
        elif op == 'qCurveTo':
            q = list(a)
            if q[-1] is None: q = q[:-1]; s = ((q[-1][0] + q[0][0]) / 2, (q[-1][1] + q[0][1]) / 2); c = [s]; q.append(s)
            p0 = c[-1]
            for i in range(len(q) - 1):
                b = q[i]; e = q[i + 1] if i == len(q) - 2 else ((q[i][0] + q[i + 1][0]) / 2, (q[i][1] + q[i + 1][1]) / 2)
                for u in (.2, .4, .6, .8, 1.): c.append(tuple((1 - u) ** 2 * p0[j] + 2 * u * (1 - u) * b[j] + u * u * e[j] for j in (0, 1)))
                p0 = e
        elif op == 'curveTo':
            p0 = c[-1]
            for u in np.linspace(0, 1, 8)[1:]: c.append(tuple((1 - u) ** 3 * p0[j] + 3 * (1 - u) ** 2 * u * a[0][j] + 3 * (1 - u) * u * u * a[1][j] + u ** 3 * a[2][j] for j in (0, 1)))
        elif op in ('closePath', 'endPath') and len(c) > 2: R.append([(x * k, y * k) for x, y in c]); c = []
    return R


def clean(R, r, fat=0):
    """overlaps joined, the corners made round like with a milling cutter"""
    area = lambda P: sum(P[i - 1][0] * P[i][1] - P[i][0] * P[i - 1][1] for i in range(len(P))); s = np.sign(max((area(P) for P in R), key=abs)); G = unary_union([Polygon(P).buffer(0) for P in R if area(P) * s > 0])
    for P in R:
        if area(P) * s < 0: G = G.difference(Polygon(P).buffer(0))
    if r: G = G.buffer(-r, 10).buffer(2 * r, 10).buffer(-r, 10)
    if fat: G = G.buffer(fat, 6)
    G = G.simplify(.0012); O = []
    for g in (G.geoms if hasattr(G, 'geoms') else [G]): O += [list(q.coords)[:-1] for q in (g.exterior, *g.interiors)]
    return [[(round(x, 4), round(y, 4)) for x, y in P] for P in O]


for n, (f, r, fat) in FONTS.items():
    F = TTFont(os.path.join(H, 'fonts', f + '.ttf')); cm, gs = F.getBestCmap(), F.getGlyphSet(); hh = max(y for P in flat(gs, cm[ord('H')], 1.) for x, y in P); k = 1 / hh; out[n] = {}
    for c in C:
        if ord(c) in cm: R = flat(gs, cm[ord(c)], k); out[n][c] = [round(gs[cm[ord(c)]].width * k, 4), clean(R, r, fat) if R else []]
json.dump(out, open(os.path.join(H, 'info_data', 'b1_fonts.json'), 'w'), separators=(',', ':')); print({n: len(v) for n, v in out.items()}, os.path.getsize(os.path.join(H, 'info_data', 'b1_fonts.json')) // 1024, 'KB')
