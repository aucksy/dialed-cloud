"""Monobloc 2: figures that ONE round cutter mills in one pass (a line in the middle, a constant width, round ends). Run once on the laptop: python info_monobloc2_font.py -> info_data/r2_cutter.json   {name: {letter: [width, outlines]}}, cap height 1"""
import json, math, os
import numpy as np
from shapely.geometry import LineString
from shapely.ops import unary_union
H = os.path.dirname(os.path.abspath(__file__)); arc = lambda x, y, rx, ry, a, b, n=48: [(x + rx * math.cos(t), y + ry * math.sin(t)) for t in np.radians(np.linspace(a, b, n))]


def glyph(c, s, W=.62):
    a = s / 2; r = W / 2 - a; m = W / 2; t = 1 - a; L = lambda *p: list(p)
    if c == '0': return W, [arc(m, t - r, r, r, 0, 180) + arc(m, a + r, r, r, 180, 360) + [(W - a, t - r)]]
    if c == '1': x = .27 + a; return x + a, [L((a, t - .185), (x, t), (x, a))]
    if c == '2': q = 2.45; e = (a + .01, a); th = -38; P = arc(m, t - r, r, r, 172, th); return W, [P + [e, (W - a, a)]]
    if c == '3': h = (1 - s) / 4; return W, [arc(m, t - h * .94, r * .92, h * .94, 158, -90), arc(m, a + h * 1.06, r, h * 1.06, 90, -160)]
    if c == '4': x = W * .70; return W + .02, [L((x, a), (x, t), (a, .30), (W + .02 - a, .30))]
    if c == '5': h = .325 - a * .3; return W, [[(W - a - .03, t), (a + .05, t), (a + .015, .545)] + arc(m, a + h, r, h, 138, -152)]
    if c in '69':
        cy = a + r; tx, ty = m + .13, t; d = math.hypot(tx - m, ty - cy); b = math.degrees(math.atan2(ty - cy, tx - m)) + math.degrees(math.acos(r / d)); P = [arc(m, cy, r, r, 0, 360, 90), L((tx, ty), (m + r * math.cos(math.radians(b)), cy + r * math.sin(math.radians(b))))]
        return W, P if c == '6' else [[(W - x, 1 - y) for x, y in q] for q in P]
    if c == '7': return W - .02, [L((a, t), (W - .02 - a, t), (W * .30, a))]
    if c == '8': h = (1 - s) / 4; return W, [arc(m, t - h * .95, r * .88, h * .95, 0, 360, 90), arc(m, a + h * 1.05, r, h * 1.05, 0, 360, 90)]
    if c == '%': q = .135; return .86, [arc(a + q, t - q, q, q, 0, 360, 60), arc(.86 - a - q, a + q, q, q, 0, 360, 60), L((.86 - a - .14, t), (a + .14, a))]
    if c == '°': q = .115; return .30, [arc(a + q, t - q, q, q, 0, 360, 60)]
    if c == 'W': return .98, [L((a, t), (.27, a), (.49, t - .1), (.71, a), (.98 - a, t))]
    if c == 'E': return .52, [L((.52 - a, t), (a, t), (a, a), (.52 - a, a)), L((a, .5), (.47 - a, .5))]
    if c == 'D': R = .5 - a; return .64, [[(a, a), (a, t)] + arc(.64 - a - .34, .5, .34, R, 90, -90) + [(a, a)]]
    if c == ' ': return .22, []


out = {}
for n, s in (('bold', .160), ('text', .142)):
    out[n] = {}
    for c in '0123456789%° WED':
        w, L = glyph(c, s); g = unary_union([LineString(p).buffer(s / 2, 12) for p in L]) if L else None; R = []
        for p in ([] if g is None else list(g.geoms) if g.geom_type == 'MultiPolygon' else [g]): R += [[(round(x, 4), round(y, 4)) for x, y in k.simplify(.0012).coords[:-1]] for k in (p.exterior, *p.interiors)]
        out[n][c] = [w, R]
json.dump(out, open(os.path.join(H, 'info_data', 'r2_cutter.json'), 'w'))
if __name__ == '__main__':
    from PIL import Image, ImageDraw; im = Image.new('L', (1500, 260), 30); d = ImageDraw.Draw(im); x = 20
    for c in '0123456789%°WED':
        w, R = out['bold'][c]
        for i, p in enumerate(R): d.polygon([(x + a * 130, 200 - b * 130) for a, b in p], fill=30 if i else 230)
        x += w * 130 + 16
    im.save(os.path.join(os.environ['TMP'], 'cutter.png'))
