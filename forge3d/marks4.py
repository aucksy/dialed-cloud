"""marks4.py: the logo "Many Faces" (his pick of 31 December 2026), better versions and variations. Same rules as marks3.py. `python marks4.py` writes marks4.json."""
import json, os
from shapely.affinity import rotate, translate, scale
from marks3 import *
import marks3

FIVE = (225, 247.5, 270, 292.5, 315)
mv = lambda g, x, y=0.: translate(g, x, y)
near = lambda g, d: g.buffer(d, quad_segs=48)
cross = lambda R, w=5., l=20., e=10., A=(0, 90, 180, 270): U([turn(bar(-w, R - e - l, w, R - e, 2), a) for a in A])
bars = lambda R, A, w=4.5, l=23., e=11.: U([turn(bar(-w, R - e - l, w, R - e, 2), a) for a in A])
beads = lambda R, A, r=7., e=22.: U([disc(r, *at(a, R - e)) for a in A])
hands = lambda R, k=1.: (turn(baton(.54 * R, .107 * R * k, .214 * R * k, 0), H), turn(baton(.80 * R, .098 * R * k, .188 * R * k, 0), M))


def m_close():
    """1: the same three dials, larger and closer; stronger hands"""
    R = 134.; q = 40.; x = 36.; D = [disc(R, x - q * i, 0) for i in range(3)]; g = 7.; h, m = (mv(k, x) for k in hands(R, 1.15)); c = mv(crown(R - 2, 21, 54), x); f = mv(cross(R, 6, 24, 12), x)
    b1 = mv(beads(R, (235, 252.5, 270, 287.5, 305), 7, 18), x - q); b2 = mv(bars(R, (235, 252.5, 270, 287.5, 305), 4.5, 20, 9), x - 2 * q)
    return dict(crown=c), lambda p: U([D[0] - h - m - disc(15, x) - f, c, D[1] - near(D[0], g) - b1, D[2] - near(D[1], g) - b2])


def m_stairs():
    """2: the dials step down from the upper left: the sign becomes a square and fills the icon"""
    R = 122.; q = 38.; x, y = 38., -38.; D = [disc(R, x - q * i, y + q * i) for i in range(3)]; g = 7.; h, m = (mv(k, x, y) for k in hands(R, 1.15)); c = mv(crown(R - 2, 20, 50), x, y); f = mv(cross(R, 5.5, 22, 11), x, y); A = (270, 292.5, 315, 337.5, 360)
    b1 = mv(beads(R, A, 7, 20), x - q, y + q); b2 = mv(bars(R, A, 4.5, 22, 10), x - 2 * q, y + 2 * q)
    return dict(crown=c), lambda p: U([D[0] - h - m - disc(13.5, x, y) - f, c, D[1] - near(D[0], g) - b1, D[2] - near(D[1], g) - b2])


def m_cases():
    """3: three whole watch cases with lugs, one behind the other: it says watch at once"""
    R = 112.; q = 46.; x = 40.; C = case(R, 150, 42, 72, .8, 5, 13); D = [mv(C, x - q * i) for i in range(3)]; g = 7.; r = R - 15; h, m = (mv(k, x) for k in hands(r, 1.2)); c = mv(crown(R - 2, 18, 44), x); b1 = mv(beads(R, FIVE, 6.5, 26), x - q); b2 = mv(bars(R, FIVE, 4.5, 20, 16), x - 2 * q)
    return dict(case=C - disc(r), crown=c), lambda p: U([(D[0] - disc(r, x)) | (disc(r - 6, x) - h - m - disc(12.5, x)), c, D[1] - near(D[0], g) - b1, D[2] - near(D[1], g) - b2])


def m_swipe():
    """5: one face in the middle, the next ones wait on both sides, as when you swipe"""
    R = 126.; r = 106.; q = 74.; g = 7.; D = disc(R); h, m = hands(R, 1.15); f = cross(R, 5.5, 22, 11); A = (240, 255, 270, 285, 300)
    L = disc(r, -q) - near(D, g); K = disc(r, q) - near(D, g); return dict(), lambda p: U([D - h - m - disc(14) - f, L - mv(bars(r, A, 4.2, 18, 8), -q), K - mv(beads(r, [360 - a for a in A], 6, 16), q)])


def m_fan():
    """6: three watches with straps in the hand like playing cards"""
    R = 76.; w = 38.; e = 168.; piv = (0, -250.); S = rnd(Polygon([(-w - 3, -20), (w + 3, -20), (w - 3, e), (-w + 3, e)]), 9); S = U([S, scale(S, 1, -1, origin=(0, 0))]); W = U([S, disc(R)]); T = lambda G, a: rotate(G, -a, origin=piv); D = [T(W, a) for a in (17, 0, -17)]; D = [T(W, 14), T(W, -7), T(W, -28)]; g = 7.; h, m = hands(R, 1.3); fr = U([S - disc(R + 6), disc(R) - h - m - disc(10), crown(R - 2, 14, 34, 4, 4, 18)])
    o = U([T(fr, 14), D[1] - near(D[0], g) - T(beads(R, (250, 270, 290, 310), 5.5, 16), -7), D[2] - near(D[1], g) - T(bars(R, (250, 270, 290, 310), 4, 16, 8), -28)]); b = o.bounds; return dict(), lambda p: mv(o, -(b[0] + b[2]) / 2, -(b[1] + b[3]) / 2)


def m_deck():
    """7: like a pile seen from the front: each face behind is a little higher"""
    R = 130.; q = 34.; y = -36.; D = [disc(R, 0, y + q * i) for i in range(3)]; g = 7.; h, m = (mv(k, 0, y) for k in hands(R, 1.15)); c = mv(crown(R - 2, 21, 52), 0, y); f = mv(cross(R, 6, 24, 12), 0, y); A = (325, 342.5, 360, 377.5, 395)
    return dict(crown=c), lambda p: U([D[0] - h - m - disc(14.5, 0, y) - f, c, D[1] - near(D[0], g) - mv(beads(R, A, 6, 15.5), 0, y + q), D[2] - near(D[1], g) - mv(bars(R, A, 4.5, 17, 7), 0, y + 2 * q)])


def m_four():
    """8: four faces, thin and close, like a paint fan"""
    R = 128.; q = 30.; x = 42.; D = [disc(R, x - q * i) for i in range(4)]; g = 6.; h, m = (mv(k, x) for k in hands(R, 1.15)); c = mv(crown(R - 2, 20, 52), x); f = mv(cross(R, 6, 23, 12), x)
    return dict(crown=c), lambda p: U([D[0] - h - m - disc(14.5, x) - f, c] + [D[i] - near(D[i - 1], g) for i in (1, 2, 3)])


def m_slide():
    """one watch; its hands stay, and the next faces slide in under them"""
    R = 156.; r = 138.; q = 36.; c = crown(R - 2, 21, 56); g = 6.; i = r - 7; F0 = disc(i) & disc(i, 2 * q); F1 = disc(i) & disc(i, q); h, m = hands(r, 1.2); hm = U([h, m, disc(16)]); A = (235, 252.5, 270, 287.5, 305)
    f = cross(i, 6, 24, 10, (90, 180)) & near(F0, -4)
    return dict(case=ring(r, R), crown=c, front=F0, second=F1, third=disc(i)), lambda p: U([ring(r, R), c, F0 - f - hm, F1 - near(F0, g) - mv(beads(i, A, 6.5, 15.5), q) - hm.buffer(5), disc(i) - near(F1, g) - bars(i, A, 4.5, 18, 8) - hm.buffer(5)])


def m_nest():
    """one watch, and inside it a smaller one, and one more: all touch at the crown"""
    R = 154.; g = 7.; rr = (R, 126., 98.); X = [0, R - rr[1] - 0, R - rr[2] - 0]; D = [disc(r, x) for r, x in zip(rr, X)]; c = crown(R - 2, 21, 54); x = X[2] - 8; D[2] = disc(98., x); D[1] = disc(126., X[1] - 4); h, m = (mv(k, x) for k in hands(98., 1.2)); A = (225, 247.5, 270, 292.5, 315)
    return dict(crown=c), lambda p: U([D[2] - h - m - disc(11.5, x) - mv(cross(98., 5, 18, 9), x), c, D[1] - near(D[2], g) - mv(beads(126., A, 6.5, 24), X[1] - 4), D[0] - near(D[1], g) - bars(R, A, 5, 23, 11)])


def m_straps():
    """three watches with straps, side by side as in a box, the first one on top"""
    R = 104.; w = 45.; e = 170.; q = 54.; x = 44.; s = rnd(Polygon([(-w - 3, -20), (w + 3, -20), (w - 1, e), (-w + 1, e)]), 9); s = U([s, scale(s, 1, -1, origin=(0, 0))]); W = U([s, disc(R)]); D = [mv(W, x - q * i) for i in range(3)]; g = 7.; h, m = (mv(k, x) for k in hands(R - 8, 1.2)); c = mv(crown(R - 2, 18, 44), x)
    return dict(strap=s, crown=c), lambda p: U([mv(s - disc(R + g), x), disc(R, x) - h - m - disc(12, x) - mv(cross(R, 5, 18, 10), x), c, D[1] - near(D[0], g) - mv(beads(R, FIVE, 6.5, 20), x - q), D[2] - near(D[1], g) - mv(bars(R, FIVE, 4.5, 20, 10), x - 2 * q)])


def m_steps():
    """stairs with four faces and no marks behind: colours only"""
    R = 116.; q = 30.; x, y = 45., -45.; D = [disc(R, x - q * i, y + q * i) for i in range(4)]; g = 6.; h, m = (mv(k, x, y) for k in hands(R, 1.2)); c = mv(crown(R - 2, 19, 48), x, y); f = mv(cross(R, 5.5, 21, 11), x, y)
    return dict(crown=c), lambda p: U([D[0] - h - m - disc(13.5, x, y) - f, c] + [D[i] - near(D[i - 1], g) for i in (1, 2, 3)])


NAMES = ['close', 'stairs', 'slide', 'nest', 'four', 'steps', 'straps', 'swipe', 'deck']
SHIFT = dict(slide=-9, nest=-8, deck=-8)


def make(n): p, f = globals()['m_' + n](); return dict(flat=lines(translate(f(p), SHIFT.get(n, 0))), **{k: lines(v) for k, v in p.items()})


if __name__ == '__main__': json.dump({n: make(n) for n in NAMES}, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'marks4.json'), 'w'), separators=(',', ':'))
