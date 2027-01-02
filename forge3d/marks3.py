"""marks3.py: eight signs for Dialed that say "watch". Exact flat shapes (shapely), 480 wide, 0,0 = the middle, y goes UP.
parts(name) gives the named pieces for Blender, flat(name) the sign in one colour. `python marks3.py` writes marks3.json, which wow_logo3.py and logo_sheet3.py read."""
import json, math, os
import numpy as np
from shapely.geometry import Polygon, Point, LineString, MultiPolygon, box
from shapely.affinity import rotate, translate, scale
from shapely.ops import unary_union as U

H, M = 304., 48.                                                         # 10:08
at = lambda a, r: (r * math.sin(math.radians(a)), r * math.cos(math.radians(a)))
disc = lambda r, x=0., y=0.: Point(x, y).buffer(r, quad_segs=90)
ring = lambda a, b, x=0., y=0.: disc(b, x, y) - disc(a, x, y)
turn = lambda g, a: rotate(g, -a, origin=(0, 0))
rnd = lambda g, r: g.buffer(-r, quad_segs=16).buffer(r, quad_segs=16)     # round the outer corners
fil = lambda g, r: g.buffer(r, quad_segs=24).buffer(-r, quad_segs=24)     # fill the inner corners
bar = lambda x0, y0, x1, y1, r: box(x0 + r, y0 + r, x1 - r, y1 - r).buffer(r, quad_segs=16)
wedge = lambda a0, a1, r: Polygon([(0, 0)] + [at(a, r) for a in np.linspace(a0, a1, 200)])


def lozenge(L, w, tail, at_=.26, tip=2.2, r=1.4):
    """a hand like a long cut diamond; the point is a little flat"""
    return rnd(Polygon([(-tip, L), (tip, L), (w / 2, L * at_), (tip * 1.6, -tail), (-tip * 1.6, -tail), (-w / 2, L * at_)]), r)


def baton(L, w0, w1, tail, r=2.):
    """a hand that grows to its end"""
    return rnd(Polygon([(-w1 / 2, L), (w1 / 2, L), (w0 / 2, -tail), (-w0 / 2, -tail)]), r)


def sword(L, w, w0=9., tail=0., neck=.62):
    return rnd(Polygon([(0, L), (w / 2, L * neck), (w0 / 2, 0), (w0 / 2, -tail), (-w0 / 2, -tail), (-w0 / 2, 0), (-w / 2, L * neck)]), 1.2)


def case(R=128., h=158., a=50., b=82., c=.80, r=5., f=14.):
    """a round case with four lugs"""
    lug = Polygon([(a, 0), (b + 14, 0), (b + 10, h * .55), (b, h), (a, h)]); L = [scale(lug, sx, sy, origin=(0, 0)) for sx in (-1, 1) for sy in (-1, 1)]
    return rnd(fil(U([disc(R)] + L), f), r)


def crown(x=128., w=20., h=46., r=5., stem=6., sh=26.): return U([box(x - 6, -sh / 2, x + stem + 3, sh / 2), bar(x + stem, -h / 2, x + stem + w, h / 2, r)])



def pencil(L, w0, w1, r=2.): return rnd(Polygon([(-w0 / 2, 0), (w0 / 2, 0), (w1 / 2, L - w1 * .62), (0, L), (-w1 / 2, L - w1 * .62)]), r)


def m_ten():
    t = 158.; h, m = turn(pencil(106, 26, 40), H), turn(pencil(154, 22, 34), M); hub = disc(27); hole = disc(9.5)
    twelve = U([bar(-29, t - 42, -5, t, 3), bar(5, t - 42, 29, t, 3)]); six = bar(-13, -t, 13, -t + 60, 3); nine = bar(-t, -13, -t + 42, 13, 3); c = U([bar(t - 30, -36, t, 36, 7), box(t - 46, -15, t - 20, 15)])
    return dict(hour=h, minute=m, hub=hub - hole, twelve=twelve, six=six, nine=nine, crown=c), lambda p: U([U([h, m, hub]) - hole, twelve, six, nine, c])


def m_case():
    b = case(126, 156, 48, 80); c = crown(126, 20, 46); r = 108.; h, m = turn(baton(70, 9, 9, 0), H), turn(baton(r + 2, 9, 9, 0), M); day = wedge(H - 360, M, r) & disc(r)
    return dict(case=b - disc(r), crown=c, day=day, night=disc(r) - day, hour=h, minute=m), lambda p: U([b - disc(r), c, day.buffer(-9)])


def m_new():
    R = 130.; e = 16.; b = disc(R + e); c = crown(R + e - 2, 20, 52); half = box(-300, -300, 0, 300)
    L = U([turn(bar(-7, R - 40, 7, R - 11, 2.5), k * 30) for k in (7, 8, 9, 10, 11)]); Rr = U([disc(8.6, *at(k * 30, R - 22)) for k in (1, 2, 3, 4, 5)]); h, m = turn(baton(66, 13, 24, 0), H), turn(baton(97, 11, 21, 0), M)
    return dict(case=ring(R, R + e), crown=c, left=disc(R) & half, right=disc(R) - half, lmarks=L, rmarks=Rr, hour=h, minute=m), lambda p: U([(b & half) - L - h, (ring(R, R + e) - half), c, Rr, m & box(0, -300, 300, 300)])


def m_strap():
    R = 103.; w = 47.; e = 164.; s = rnd(Polygon([(-w - 5, -20), (w + 5, -20), (w - 2, e), (-w + 2, e)]), 9); s = U([s, scale(s, 1, -1, origin=(0, 0))]); h, m = turn(baton(58, 11, 21, 0), H), turn(baton(84, 10, 19, 0), M); c = crown(R - 2, 18, 44)
    tw = U([LineString([(-90, k - 63), (90, k + 63)]).buffer(3.1, cap_style=2) for k in range(-200, 201, 25)]); q = s - disc(R + 8)
    return dict(strap=q, body=disc(R), hour=h, minute=m, crown=c), lambda p: U([q - tw, disc(R) - h - m - disc(11), c])


def push(a, R, w=24., L=22., cap=34., s=9.): return turn(U([box(-w / 2, R - 8, w / 2, R + s + 2), bar(-cap / 2, R + s, cap / 2, R + L, 4)]), a)


def m_chrono():
    R = 134.; P = U([push(55, R, 28, 25, 42, 9), push(125, R, 28, 25, 42, 9)]); c = crown(R - 2, 22, 40, sh=24); h, m = turn(baton(76, 11, 24, 0), H), turn(baton(112, 10, 21, 0), M); a, b = disc(47, -34, -58), disc(29, 57, -35); q, z = translate(turn(baton(38, 6, 9, 0, 1), 60), -34, -58), translate(turn(baton(22, 5, 8, 0, 1), 330), 57, -35)
    return dict(body=disc(R), push=P, crown=c, a=a, b=b, sa=q, sb=z, hour=h, minute=m), lambda p: U([U([disc(R), P, c]) - h - m - disc(12) - a - b, q, disc(5.5, -34, -58), z, disc(4.5, 57, -35)])


def m_cut():
    R = 150.; h, m = turn(baton(84, 14, 30, 34, 2), H), turn(baton(128, 12, 26, 40, 2), M); n = bar(-8, R - 30, 8, R + 20, 1); c = crown(R - 3, 17, 48, stem=5)
    d = disc(R); return dict(disc=d - h - m, crown=c), lambda p: U([d - h - m, c])


def m_many():
    """three watches, one behind the other; each has its own marks, so they stay dials and never look like a moon"""
    R = 112.; q = 50.; x = 41.; D = [disc(R, x - q * i, 0) for i in range(3)]; g = 7.; at0 = lambda a, i, x=x: translate(a, x - q * i, 0); h, m = at0(turn(baton(60, 12, 24, 0), H), 0), at0(turn(baton(88, 11, 21, 0), M), 0); c = at0(crown(R - 2, 18, 44), 0)
    f = U([at0(turn(bar(-5, R - 30, 5, R - 10, 2), a), 0) for a in (0, 90, 180, 270)]); b1 = U([at0(disc(7, *at(a, R - 22)), 1) for a in (225, 247.5, 270, 292.5, 315)]); b2 = U([at0(turn(bar(-4.5, R - 34, 4.5, R - 11, 2), a), 2) for a in (225, 247.5, 270, 292.5, 315)])
    A = [D[1] - D[0].buffer(g) - b1, D[2] - D[1].buffer(g) - b2]; return dict(crown=c), lambda p: U([D[0] - h - m - at0(disc(12), 0) - f, c] + A)


def m_bezel(n=72):
    R = 146.; r = 93.; T = 5.; a = np.linspace(0, 2 * math.pi, n * 48, endpoint=False); e = R - T / 2 + T / 2 * np.tanh(2.2 * np.cos(a * n)) / math.tanh(2.2); o = Polygon([(x * math.sin(q), x * math.cos(q)) for q, x in zip(a, e)])
    dot = disc(15, *at(M, (R - T + r) / 2)); tr = [turn(bar(-5, r + 11, 5, R - T - 11, 2), M + k * 30) for k in range(1, 12)]; h, m = turn(baton(58, 12, 25, 0), H), turn(baton(85, 11, 22, 0), M)
    return dict(bezel=o - disc(r), dot=dot, marks=U(tr), hour=h, minute=m, hub=disc(14), crown=crown(R - 2, 18, 48)), lambda p: U([(o - disc(r)) - dot.buffer(6.5), dot, h, m, disc(14), crown(R - 2, 18, 48)])


NAMES = ['ten', 'case', 'new', 'cut', 'strap', 'chrono', 'many', 'bezel']
SHIFT = dict(case=-8, new=-8, cut=-8, strap=-6, chrono=-10, bezel=-8)         # the crown stands out on the right: the sign goes a little to the left


def lines(g):
    """a shape as a list of pieces; a piece is its outline and then its holes"""
    g = g.simplify(.015); return [[[[round(x, 3), round(y, 3)] for x, y in q.coords[:-1]] for q in (p.exterior, *p.interiors)] for p in sorted(g.geoms if hasattr(g, 'geoms') else [g], key=lambda p: -p.envelope.area) if p.area > .5]


def make(n): p, f = globals()['m_' + n](); return dict(flat=lines(translate(f(p), SHIFT.get(n, 0))), **{k: lines(v) for k, v in p.items()})


if __name__ == '__main__': json.dump({n: make(n) for n in NAMES}, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'marks3.json'), 'w'), separators=(',', ':'))
