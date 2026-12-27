"""chrono_make.py <name> <out.npz>: ultra real chronographs. The small dials are the watch's own data (or what the owner picks).
Uses the shapes of suit_make.py. Sizes in dial units (480 wide, the middle is 0,0, y goes UP). A plate = metal or paint with a PRINT on it: a picture of
all scales and words, so that they are as sharp as real print. Words of data are flat print too: that is how the watch draws them."""
import sys
import numpy as np
from suit_make import *

SC, SM = 'sairasemicondensed_600', 'barlow_condensed_semibold'
RANGE = lambda f: (225 + 270 * f) % 360                                            # a small dial: 270 degrees, the gap is at the bottom, there stands the number


class Print:
    """a picture of the print on a plate of radius r"""
    def __init__(s, r, px=int(os.environ.get('PRINT', 8))): s.r, s.px = r, px; n = int(2 * r * px); s.im = Image.new('RGBA', (n, n), (0, 0, 0, 0)); s.d = ImageDraw.Draw(s.im)

    def P(s, x, y): return ((x + s.r) * s.px, (s.r - y) * s.px)

    def tick(s, a, r0, r1, w, c, w1=None):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a)); w1 = w if w1 is None else w1; s.d.polygon([s.P(u * ca + v * sa, -u * sa + v * ca) for u, v in ((-w / 2, r0), (w / 2, r0), (w1 / 2, r1), (-w1 / 2, r1))], fill=c)

    def ticks(s, n, r0, r1, w, c, a0=0, sweep=360, skip=None, end=False):
        for k in range(n + end):
            if not (skip and k % skip == 0): s.tick(a0 + sweep * k / n, r0, r1, w, c)

    def dot(s, x, y, r, c): (a, b), (e, f) = s.P(x - r, y + r), s.P(x + r, y - r); s.d.ellipse((a, b, e, f), fill=c)

    def arc(s, r, w, a0, a1, c, r1=None):
        """r1: the radius at the end (a spiral)"""
        n = max(8, int(abs(a1 - a0) * 2)); t = np.linspace(0, 1, n); a = np.radians(a0 + (a1 - a0) * t); R = r + ((r if r1 is None else r1) - r) * t; q = [s.P(x, y) for x, y in zip((R + w / 2) * np.sin(a), (R + w / 2) * np.cos(a))] + [s.P(x, y) for x, y in zip(((R - w / 2) * np.sin(a))[::-1], ((R - w / 2) * np.cos(a))[::-1])]; s.d.polygon(q, fill=c)

    def text(s, t, x, y, size, c, font=SC, rot=0., track=0.):
        f = ImageFont.truetype(os.path.join(HERE, 'fonts', font + '.ttf'), int(size * s.px)); w = [f.getlength(q) + track * s.px for q in t]; W = sum(w) - track * s.px; b = f.getbbox('0' if any(q.isdigit() for q in t) else 'H'); h = b[3] - b[1]; n = int(max(W, h) * 1.5 + 40); L = Image.new('L', (n, n), 0); g = ImageDraw.Draw(L); px = n / 2 - W / 2
        for q, k in zip(t, w): g.text((px, n / 2 - (b[1] + b[3]) / 2), q, font=f, fill=255); px += k
        if rot: L = L.rotate(-rot, Image.BICUBIC)
        X, Y = s.P(x, y); s.im.paste(Image.new('RGBA', (n, n), c if isinstance(c, tuple) else tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) + (255,)), (int(X - n / 2), int(Y - n / 2)), L)

    def round(s, t, a, r, size, c, font=SC, track=.6, inward=False):
        """words that follow a circle; inward = the feet stand outside (for the lower half)"""
        f = ImageFont.truetype(os.path.join(HERE, 'fonts', font + '.ttf'), 200); w = [f.getlength(q) * size / 200 + track for q in t]; k = -1 if inward else 1; b = a - k * math.degrees(sum(w) / 2 / r)
        for q, v in zip(t, w): m = b + k * math.degrees(v / 2 / r); s.text(q, *at(m, r), size, c, font, m + (180 if inward else 0)); b += k * math.degrees(v / r)

    def icon(s, name, x, y, z, c):
        D = s.d; P = lambda u, v: s.P(x + u * z, y + v * z)
        if name == 'heart': t = np.linspace(0, 2 * np.pi, 90); D.polygon([P(a, b) for a, b in zip(.52 * np.sin(t) ** 3, .42 * np.cos(t) - .165 * np.cos(2 * t) - .065 * np.cos(3 * t) - .03 * np.cos(4 * t) + .03)], fill=c)
        elif name == 'power': D.polygon([P(*q) for q in ((.10, .56), (-.34, -.08), (-.04, -.08), (-.12, -.56), (.34, .12), (.04, .12))], fill=c)
        elif name == 'steps':                                                      # two feet
            for u, v in ((-.24, -.14), (.24, .16)): D.ellipse((*P(u - .17, v + .40), *P(u + .17, v - .10)), fill=c); D.ellipse((*P(u - .12, v - .15), *P(u + .12, v - .42)), fill=c)

    def on(s, base, fume=None):
        """-> the picture on the colour of the plate; the 4th channel = where there is paint"""
        a = np.asarray(s.im); n = a.shape[0]; out = np.empty_like(a); b = np.array([int(base[i:i + 2], 16) for i in (1, 3, 5)], np.float32); u = ((np.arange(n) + .5) / n * 2 * s.r - s.r).astype(np.float32)
        for k in range(0, n, 256):                                                 # in strips: a laptop has little room
            c = a[k:k + 256].astype(np.float32); m = c[..., 3:] / 255; g = b if not fume else b * fume(u[None, :], -u[k:k + 256, None])[..., None].astype(np.float32); out[k:k + 256, :, :3] = np.clip(c[..., :3] * m + g * (1 - m), 0, 255); out[k:k + 256, :, 3] = a[k:k + 256, :, 3]
        return out


def stuff(sc, name, base, prt=None, fume=None, **kw):
    """a new material: metal 0..1, rough, aniso, brush = sun | round | line, coat, grain, wrinkle"""
    if prt is not None: sc.a['P' + name] = prt.on(base, fume); kw.update(print='P' + name, r=prt.r)
    sc.mats.setdefault('stuff', {})[name] = dict(base=base, **kw); return name


def put(sc, i, x, y):
    for it in sc.items[i:]: it['org'] = [float(x), float(y)]


def plate(sc, mat, R, holes=(), z=0., step=.5, deep=4., windows=()):
    X, Y = grid((-R - 1, -R - 1, R + 1, R + 1), step); sd = np.hypot(X, Y) - R
    for x, y, r in holes: sd = np.maximum(sd, r - np.hypot(X - x, Y - y))
    for x, y, w, h, r in windows: sd = np.maximum(sd, -rbox(X, Y, w, h, x, y, r))
    relief(sc, mat, sd, X, Y, lambda d: 0 * d, z, deep=deep)


def well(sc, x, y, r, floor, rim='steel', deep=5., lip=2.6, groove=1.3, amp=.07, z=0.):
    """a small dial: a polished slope down to a floor with fine turned rings"""
    i = len(sc.items); n = int(r / groove * 6); q = np.linspace(.01, r, n); turned(sc, floor, list(zip(q, -deep + amp * np.sin(2 * np.pi * q / groove) * np.clip((q - 9) / 3, 0, 1))), 720, z)
    turned(sc, rim, [(r - .6, -deep - .5), (r - .2, -deep + .6), (r + .9, -deep + 1.4), (r + lip, .3), (r + lip + .7, .9), (r + lip + 1.9, .9), (r + lip + 2.5, .2), (r + lip + 2.5, -2)], 1440, z); put(sc, i, x, y)


def scale(p, r, ink, n=10, sub=5, w=1.2, L=7., l=4., marks=None, size=11.5, rr=None, font=SM, soft=None, a0=225, sweep=270):
    p.ticks(n * sub, r - l, r, w * .7, soft or ink, a0, sweep, end=True); p.ticks(n, r - L, r, w * 1.35, ink, a0, sweep, end=True)
    for k, t in enumerate(marks or []):
        if t: p.text(t, *at(a0 + sweep * k / (len(marks) - 1), rr or r - L - size * .52), size, ink, font)


def data(p, icon, words, ink, size=19, y=-.60, iy=.30, z=12.5, font=SC, soft=None):
    """what the watch writes: the sign over the pin, the number in the gap"""
    p.icon(icon, 0, p.r * iy, z, soft or ink); p.text(words, 0, p.r * y, size, ink, font)


def needle(sc, x, y, a, L, tail, w, mat, z, pin='steel', r=3.6, slope=.4):
    i = len(sc.items); hand(sc, a, [(-.5, L), (.5, L), (w / 2, 0), (w * .75, -tail), (-w * .75, -tail), (-w / 2, 0)], mat, z, slope, .2, .7); cap(sc, r, pin, z + 1.2); put(sc, i, x, y)


def stick(sc, a, r0, r1, w, metal, z, lume=None, edge=1.5, top=None, taper=1., h=2.4, dx=0.):
    """an hour mark with a flat top, and glow paint in it"""
    X, Y = grid((-w, r0 - 2, w, r1 + 2), .22); sd = poly(X, Y, [(-w / 2 * taper, r0), (w / 2 * taper, r0), (w / 2, r1), (-w / 2, r1)]); i = len(sc.items); relief(sc, metal, sd, X, Y, roof(1.1, h - .8, .8), z, top=top)
    if lume: relief(sc, lume, sd + edge, X, Y, soft(1.2, .5), z + h - .35, deep=.6)
    spin(sc, i, a, dx)


def glow_hand(sc, a, pts, metal, z, lume=None, edge=2.0, y0=0., y1=1e9, slope=.5, top=None, h=1.5):
    """a hand with a flat top and a long window of glow paint"""
    x, y = np.array(pts).T; X, Y = grid((x.min() - 2, y.min() - 2, x.max() + 2, y.max() + 2), .24); sd = poly(X, Y, pts); i = len(sc.items); relief(sc, metal, sd, X, Y, roof(slope * 1.6, h, .9), z, deep=2.2, top=top)
    if lume: relief(sc, lume, np.maximum(np.maximum(sd + edge, y0 - Y), Y - y1), X, Y, soft(1.4, .5), z + .9 + h - .3, deep=.6)
    spin(sc, i, a)


sword = lambda L, w, tail, neck=.42, wide=.70: [(0, L), (w / 2, L * wide), (w * neck / 2, 14), (w * neck / 2, -tail), (-w * neck / 2, -tail), (-w * neck / 2, 14), (-w / 2, L * wide)]
bar_hand = lambda L, w, tail, tip=8: [(0, L), (w / 2, L - tip), (w / 2, -tail), (-w / 2, -tail), (-w / 2, L - tip)]
leaf = lambda L, w, t: [(0, L), (w * .16, L * .90), (w * .38, L * .72), (w * .5, L * .50), (w * .42, L * .28), (w * .20, L * .10), (w * .15, -t), (-w * .15, -t), (-w * .20, L * .10), (-w * .42, L * .28), (-w * .5, L * .50), (-w * .38, L * .72), (-w * .16, L * .90)]


def flange(sc, mat, z=0., r0=226, r1=239.8, h=9., edge='steel'):
    """the slope between the dial and the glass"""
    turned(sc, mat, [(r0, z - .4), (r0 + .4, z + .3), (r1, z + h)]); turned(sc, edge, [(r0 - 1.2, z - .5), (r0 - 1.0, z + .7), (r0 - .2, z + 1.0), (r0 + .5, z + .5)])


def frame(sc, x, y, w, h, metal, plate_, z=0., r=3.5, b=3.):
    X, Y = grid((x - w / 2 - 6, y - h / 2 - 6, x + w / 2 + 6, y + h / 2 + 6), .22); sd = rbox(X, Y, w, h, x, y, r); relief(sc, plate_, sd - 1, X, Y, lambda d: 0 * d, z - 2.4, deep=1.5); relief(sc, metal, np.maximum(sd - b, -sd), X, Y, lambda d: .9 + np.minimum(d * .8, 1.2), z, deep=5)


# ================================================================ the watches
def night(sc):
    """Night Watch: matt black, three wells of different size, green glow, one red hand."""
    ink, soft_, G, B = '#eef0e6', '#8f948c', 'lume_green', '#141517'; W3 = [(52, 74, 58), (-88, 12, 46), (-4, -92, 65)]
    p = Print(240); p.ticks(60, 216, 223, 1.3, soft_, skip=5); p.ticks(240, 219.5, 223, .7, '#5c605a', skip=4)
    for k in range(1, 13): p.text(f'{k * 5:02d}', *at(k * 30, 207.5), 11.5, ink if k % 3 == 0 else soft_, SM, k * 30 + (180 if 3 < k < 9 else 0))
    p.text('SAT', 104, -13, 13.5, soft_, SC, track=1.4)
    stuff(sc, 'dial', B, p, fume(90, 240, .55), rough=.62, grain=(420, .30)); wins = [(104, -36, 44, 27, 3)]; plate(sc, 'dial', 197, [(x, y, r + 2) for x, y, r in W3], windows=wins)
    stuff(sc, 'chapter', '#1b1c1f', p, rough=.5, metal=.0, grain=(420, .2)); turned(sc, 'chapter', [(197.5, 2.0), (198.4, 3.4), (199.4, 3.8), (226, 3.8)]); turned(sc, 'steel', [(195.6, -1), (196.0, 1.6), (197.4, 2.4), (198.2, 2.2)]); stuff(sc, 'rehaut', '#101113', rough=.35, metal=.6); flange(sc, 'rehaut', 3.8)
    for a in range(12): stick(sc, a * 30, 166 if a % 3 == 0 else 172, 192, 10 if a % 3 == 0 else 7.5, 'steel', .0, G, 1.7, 'steel_satin') if a not in (1, 6, 7) else stick(sc, a * 30, 184, 192, 7.5, 'steel', 0., G, 1.7, 'steel_satin')
    fl = dict(rough=.42, metal=.35, aniso=.75, brush='round', fume=fume(20, 66, .6))
    h = Print(58); scale(h, 55, ink, 8, 5, marks=['40', '', '80', '', '120', '', '160', '', '200'], size=12.5, rr=41); h.arc(56.4, 2.2, RANGE(.75), RANGE(1) + 360 if RANGE(1) < RANGE(.75) else RANGE(1), '#d8321f'); data(h, 'heart', '72', ink, 21, soft='#d8321f')
    b = Print(46); scale(b, 43, ink, 4, 5, marks=['0', '', '50', '', '100'], size=11, rr=31); data(b, 'power', '84', ink, 17, y=-.62, z=11, soft='#a9d884')
    s = Print(65); s.ticks(60, 57, 62, .9, soft_, skip=5); s.ticks(12, 53.5, 62, 1.8, ink); [s.text(t, *at(a, 44), 14, ink, SM) for t, a in (('60', 0), ('15', 90), ('30', 180), ('45', 270))]
    for nm, q, (x, y, r) in (('fh', h, W3[0]), ('fb', b, W3[1]), ('fs', s, W3[2])): stuff(sc, nm, '#1a1b1e', q, **fl); well(sc, x, y, r, nm, 'steel', 6.)
    frame(sc, 104, -36, 44, 27, 'steel', '#0b0b0d'); d = Print(24); d.text('27', 0, 0, 23, ink, SC); stuff(sc, 'fd', '#0b0b0d', d, rough=.5); i = len(sc.items); turned(sc, 'fd', [(.01, -2.2), (12, -2.2)], 90); put(sc, i, 104, -36)
    needle(sc, *W3[0][:2], RANGE(32 / 160), 42, 12, 3.0, '#e8321f', 1.0); needle(sc, *W3[1][:2], RANGE(.84), 33, 9, 2.6, '#eef0e6', 1.0); needle(sc, *W3[2][:2], SD, 50, 15, 3.0, '#eef0e6', 1.0)
    glow_hand(sc, HD, sword(108, 19, 24), 'steel', 9, G, 2.6, 26, 98, top='steel_satin'); glow_hand(sc, MD, sword(184, 15, 28, .46, .80), 'steel', 14, G, 2.4, 30, 172, top='steel_satin'); seconds(sc, 12, 196, 48, '#e8321f', 19, 1.7, 7.5); cap(sc, 7.4, 'steel', 20.5)


def salmon(sc):
    """Salmon: the doctor's watch. A brushed copper dial, two silver small dials, hands of blue steel, a scale for the pulse."""
    ink, B = '#1b2440', '#e6a385'; W2 = [(-86, 0, 55), (86, 0, 55)]
    p = Print(240); p.ticks(60, 206, 212, 1.1, ink, skip=5); p.ticks(12, 203, 212, 1.9, ink); p.ticks(300, 208.5, 212, .6, ink, skip=5); p.arc(212.4, .9, 0, 360, ink); p.arc(197, .7, 0, 360, ink)
    for v in (200, 180, 160, 140, 120, 110, 100, 90, 80, 75, 70, 65, 60, 55, 50, 45, 40, 35, 30): a = 900 / v * 6; p.tick(a, 212, 215, 1.3, '#a3262a'); p.round(str(v), a, 221.5, 9.6, '#a3262a', SM, .3) if v not in (110, 180) else None
    p.round('PULSE: COUNT 15 BEATS', 270, 221.5, 9.6, '#a3262a', SM, 1.2)
    stuff(sc, 'dial', B, p, fume(150, 240, .80), metal=1., rough=.36, aniso=.7, brush='line', coat=.25); plate(sc, 'dial', 228, [(x, y, r + 2) for x, y, r in W2], windows=[(0, -106, 78, 26, 3)]); stuff(sc, 'rehaut', '#c9ccd0', metal=1., rough=.28); flange(sc, 'rehaut', 0, 227)
    fl = dict(rough=.34, metal=.85, aniso=.8, brush='round'); S = '#d9dad8'
    h = Print(55); scale(h, 52, ink, 8, 5, marks=['40', '', '80', '', '120', '', '160', '', '200'], size=11.5, rr=39); data(h, 'heart', '72', ink, 20, soft='#a3262a')
    b = Print(55); scale(b, 52, ink, 10, 5, marks=['0', '2', '4', '6', '8', '10'], size=11.5, rr=39.5); data(b, 'steps', '6.4K', ink, 18, z=13)
    for nm, q, (x, y, r) in (('fh', h, W2[0]), ('fb', b, W2[1])): stuff(sc, nm, S, q, **fl); well(sc, x, y, r, nm, 'steel', 5.)
    frame(sc, 0, -106, 78, 26, 'steel', '#d9dad8'); d = Print(40); d.text('SAT 27', 0, 0, 18.5, ink, SC, track=.8); stuff(sc, 'fd', '#e4e3de', d, rough=.5); i = len(sc.items); X, Y = grid((-39, -13, 39, 13), .5); relief(sc, 'fd', rbox(X, Y, 78, 26), X, Y, lambda q: 0 * q, -2.2, deep=1); put(sc, i, 0, -106)
    for a in range(12):
        if a in (3, 9): continue
        for dx in ((-5, 5) if a == 0 else (0,)): baton(sc, a * 30, 168 if a else 158, 194, 6.2, 'steel', .4, .7, dx)
    needle(sc, *W2[0][:2], RANGE(32 / 160), 40, 11, 2.8, 'blue', 1.0, 'blue'); needle(sc, *W2[1][:2], RANGE(.64), 40, 11, 2.8, 'blue', 1.0, 'blue')
    hand(sc, HD, leaf(112, 17, 22), 'blue', 9); hand(sc, MD, leaf(186, 14, 26), 'blue', 14); seconds(sc, SD, 206, 50, 'blue', 19, 1.5, 7); cap(sc, 6.6, 'steel', 20.5)


def emerald(sc):
    """Emerald: sun rays in deep green, three small dials, everything else gold."""
    ink, B = '#f3dba6', '#0a6a45'; W3 = [(-88, 0, 49), (88, 0, 49), (0, -88, 49)]
    p = Print(240); p.ticks(60, 205, 212, 1.2, ink, skip=5); p.ticks(300, 208.5, 212, .6, ink, skip=5); p.text('SAT 27', 0, 92, 21, ink, SC, track=1.6)
    stuff(sc, 'dial', B, p, fume(70, 236, .30), metal=1., rough=.30, aniso=.85, brush='sun', coat=.8); plate(sc, 'dial', 228, [(x, y, r + 2) for x, y, r in W3])
    q = Print(240); q.ticks(60, 229, 236, 1.1, '#0a2a1e', skip=5); q.ticks(12, 228, 237, 2.2, '#0a2a1e'); stuff(sc, 'rehaut', '#e6bd74', q, metal=1., rough=.24); flange(sc, 'rehaut', 0, 227, edge='gold')
    fl = dict(rough=.32, metal=.9, aniso=.85, brush='round', coat=.3, fume=fume(15, 52, .55))
    h = Print(49); scale(h, 46, ink, 8, 5, marks=['40', '', '80', '', '120', '', '160', '', '200'], size=10.8, rr=34); data(h, 'heart', '72', ink, 18, z=11.5)
    b = Print(49); scale(b, 46, ink, 10, 5, marks=['0', '2', '4', '6', '8', '10'], size=10.8, rr=34.5); data(b, 'steps', '6.4K', ink, 17, z=12)
    e = Print(49); scale(e, 46, ink, 4, 5, marks=['0', '', '50', '', '100'], size=10.8, rr=33.5); data(e, 'power', '84', ink, 18, z=11.5)
    for nm, u, (x, y, r) in (('fh', h, W3[0]), ('fb', b, W3[1]), ('fe', e, W3[2])): stuff(sc, nm, '#0b5e3f', u, **fl); well(sc, x, y, r, nm, 'gold', 5.5)
    for a in range(12):
        if a in (3, 9): baton(sc, a * 30, 184, 200, 6.4, 'gold', .4, .7); continue
        for dx in ((-5.4, 5.4) if a == 0 else (0,)): baton(sc, a * 30, 184 if a == 6 else 162, 200, 6.6, 'gold', .4, .7, dx)
    needle(sc, *W3[0][:2], RANGE(32 / 160), 36, 10, 2.8, 'gold', 1.2, 'gold'); needle(sc, *W3[1][:2], RANGE(.64), 36, 10, 2.8, 'gold', 1.2, 'gold'); needle(sc, *W3[2][:2], RANGE(.84), 36, 10, 2.8, 'gold', 1.2, 'gold')
    hand(sc, HD, dauphine(112, 15, 24), 'gold', 9); hand(sc, MD, dauphine(184, 12.5, 28), 'gold', 14); seconds(sc, SD, 204, 48, 'gold', 19, 1.5, 7); cap(sc, 6.8, 'gold', 20.5)


DIALS = dict(night=night, salmon=salmon, emerald=emerald)

if __name__ == '__main__':
    name, out = sys.argv[1:3]; sc = Scene(); DIALS[name](sc)
    for s in sc.mats.get('stuff', {}).values(): s.pop('fume', None)
    sc.save(out, back='#050506', stuff=sc.mats.get('stuff', {}), exposure=dict(night=.35).get(name, .05)); print(name, len(sc.items), 'parts,', sum(v.nbytes for v in sc.a.values()) // 2 ** 20, 'MB', flush=True)
