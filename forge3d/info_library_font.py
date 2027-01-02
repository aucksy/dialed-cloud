"""the letters of the Library drawing: Bodoni Moda 600 with a line round each letter (the gold print of the spines was drawn with a stroke). Gives forge/fonts/bodonimoda_stamp.ttf. Needs shapely."""
import math, os
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from shapely.geometry import Polygon
from shapely.ops import unary_union
D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'forge', 'fonts'); f = TTFont(os.path.join(D, 'bodonimoda_600.ttf')); S = f.getGlyphSet(); FAT = 31; new = {}
for g in f.getGlyphOrder():
    p = DecomposingRecordingPen(S); S[g].draw(p); loops, c = [], []
    for op, a in p.value:
        if op == 'moveTo': c = [a[0]]
        elif op == 'lineTo': c.append(a[0])
        elif op == 'qCurveTo':
            a = list(a)
            if a[-1] is None: a = a[:-1]; c = [((a[-1][0] + a[0][0]) / 2, (a[-1][1] + a[0][1]) / 2)]; a.append(c[0])
            q0 = c[-1]
            for i in range(len(a) - 1):
                m = a[i]; e = a[i + 1] if i == len(a) - 2 else ((a[i][0] + a[i + 1][0]) / 2, (a[i][1] + a[i + 1][1]) / 2); c += [tuple((1 - t) ** 2 * u + 2 * t * (1 - t) * v + t * t * w for u, v, w in zip(q0, m, e)) for t in [k / 6 for k in range(1, 7)]]; q0 = e
        elif op in ('closePath', 'endPath') and len(c) > 2: loops.append(c)
    area = lambda P: sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(P, P[1:] + P[:1])) / 2
    solid = unary_union([Polygon(P).buffer(0) for P in loops if area(P) < 0]) if loops else None; pen = TTGlyphPen(None)
    if solid is not None and not solid.is_empty:
        holes = [Polygon(P).buffer(0) for P in loops if area(P) > 0]; solid = solid.difference(unary_union(holes)) if holes else solid; o = solid.buffer(FAT, quad_segs=4).simplify(2.5)
        for q in getattr(o, 'geoms', [o]):
            for r, way in [(q.exterior, -1)] + [(h, 1) for h in q.interiors]:
                P = list(r.coords)[:-1]; P = P if (area(P) > 0) == (way > 0) else P[::-1]; pen.moveTo((round(P[0][0]), round(P[0][1]))); [pen.lineTo((round(x), round(y))) for x, y in P[1:]]; pen.closePath()
    new[g] = pen.glyph()
for g, q in new.items(): f['glyf'][g] = q; q.recalcBounds(f['glyf']); f['hmtx'][g] = (f['hmtx'][g][0], getattr(q, 'xMin', 0))
for t in ('fpgm', 'prep', 'cvt ', 'gasp', 'hdmx'): f.__contains__(t) and f.__delitem__(t)
for n in f['name'].names:
    if n.nameID in (1, 4, 6): n.string = 'bodonimoda_stamp'
f.save(os.path.join(D, 'bodonimoda_stamp.ttf')); print(os.path.getsize(os.path.join(D, 'bodonimoda_stamp.ttf')) // 1024, 'KB')
