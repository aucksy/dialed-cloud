"""chrono_make.py <name> <out.npz>: ultra real chronographs. The small dials are the watch's own data (or what the owner picks).
Uses the shapes of suit_make.py. Sizes in dial units (480 wide, the middle is 0,0, y goes UP). A plate = metal or paint with a PRINT on it: a picture of
all scales and words, so that they are as sharp as real print. Words of data are flat print too: that is how the watch draws them."""
import sys
import numpy as np
from suit_make import *

SC, SM = 'sairasemicondensed_600', 'barlow_condensed_semibold'
FINE = .5 if os.environ.get('PRINT') == '4' else .2                               # how fine a shape is cut: rough on the laptop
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
        elif name == 'sun': s.dot(x, y, z * .24, c); [s.d.polygon([s.P(x + math.sin(a) * q + math.cos(a) * u, y + math.cos(a) * q - math.sin(a) * u) for u, q in ((-z * .05, z * .34), (z * .05, z * .34), (z * .05, z * .54), (-z * .05, z * .54))], fill=c) for a in np.arange(8) * math.pi / 4]
        elif name == 'calendar': D.rounded_rectangle((*P(-.46, .40), *P(.46, -.46)), .12 * z * s.px, fill=c); D.rectangle((*P(-.34, .14), *P(.34, -.34)), fill=(0, 0, 0, 0)); [D.rectangle((*P(u - .05, .56), *P(u + .05, .34)), fill=c) for u in (-.24, .24)]; D.rectangle((*P(.04, -.06), *P(.26, -.26)), fill=c)
        elif name == 'sunset': [D.rectangle((*P(-.52 + .1 * k, -.12 - .16 * k), *P(.52 - .1 * k, -.20 - .16 * k)), fill=c) for k in range(3)]; D.pieslice((*P(-.32, .30), *P(.32, -.34)), 180, 360, fill=c); [D.line([P(math.sin(a) * .40, math.cos(a) * .40 - .02), P(math.sin(a) * .56, math.cos(a) * .56 - .02)], fill=c, width=int(z * .09 * s.px)) for a in (-1.0, -.5, 0, .5, 1.0)]
        elif name == 'message': D.rounded_rectangle((*P(-.50, .40), *P(.50, -.24)), .16 * z * s.px, fill=c); D.polygon([P(-.30, -.20), P(-.02, -.20), P(-.30, -.50)], fill=c)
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


def glow_hand(sc, a, pts, metal, z, lume=None, edge=2.0, y0=0., y1=1e9, slope=.5, top=None, h=1.5, hole=False):
    """a hand with a flat top and a long window of glow paint"""
    x, y = np.array(pts).T; X, Y = grid((x.min() - 2, y.min() - 2, x.max() + 2, y.max() + 2), .24); sd = poly(X, Y, pts); i = len(sc.items); sd = np.maximum(sd, -np.maximum(np.maximum(sd + edge, y0 - Y), Y - y1)) if hole else sd; relief(sc, metal, sd, X, Y, roof(slope * 1.6, h, .9), z, deep=2.2, top=top)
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
    s = Print(65); scale(s, 62, ink, 10, 5, marks=['0', '2', '4', '6', '8', '10'], size=13.5, rr=47, w=1.4, L=8, soft=soft_); data(s, 'steps', '6.4K', ink, 24, z=15, soft='#8fd0e8')
    for nm, q, (x, y, r) in (('fh', h, W3[0]), ('fb', b, W3[1]), ('fs', s, W3[2])): stuff(sc, nm, '#1a1b1e', q, **fl); well(sc, x, y, r, nm, 'steel', 6.)
    frame(sc, 104, -36, 44, 27, 'steel', '#0b0b0d'); d = Print(24); d.text('27', 0, 0, 23, ink, SC); stuff(sc, 'fd', '#0b0b0d', d, rough=.5); i = len(sc.items); turned(sc, 'fd', [(.01, -2.2), (12, -2.2)], 90); put(sc, i, 104, -36)
    needle(sc, *W3[0][:2], RANGE(32 / 160), 42, 12, 3.0, '#e8321f', 1.0); needle(sc, *W3[1][:2], RANGE(.84), 33, 9, 2.6, '#eef0e6', 1.0); needle(sc, *W3[2][:2], RANGE(.64), 48, 14, 3.2, '#eef0e6', 1.0)
    glow_hand(sc, 356.4, sword(108, 19, 24), 'steel', 9, G, 2.6, 26, 98, top='steel_satin'); glow_hand(sc, 317, sword(184, 15, 28, .46, .80), 'steel', 14, G, 2.4, 30, 172, top='steel_satin'); seconds(sc, 132, 196, 48, '#e8321f', 19, 1.7, 7.5); cap(sc, 7.4, 'steel', 20.5)


def salmon(sc):
    """Salmon: the doctor's watch. A brushed copper dial, two silver small dials, hands of blue steel, a scale for the pulse."""
    ink, B = '#1b2440', '#e6a385'; W2 = [(-86, 0, 55), (86, 0, 55)]
    p = Print(240); p.ticks(60, 206, 212, 1.1, ink, skip=5); p.ticks(12, 203, 212, 1.9, ink); p.ticks(300, 208.5, 212, .6, ink, skip=5); p.arc(212.4, .9, 0, 360, ink); p.arc(197, .7, 0, 360, ink)
    g = Print(240)
    for v in (200, 180, 160, 140, 120, 110, 100, 90, 80, 75, 70, 65, 60, 55, 50, 45, 40, 35, 30): a = 900 / v * 6; g.tick(a, 212, 215.5, 1.3, '#a3181d'); g.round(str(v), a, 221.6, 10, '#a3181d', SM, .3) if v not in (110, 180) else None
    g.round('PULSE: COUNT 15 BEATS', 270, 221.6, 10, '#1b2440', SM, 1.2); stuff(sc, 'ring', '#dcddda', g, metal=.8, rough=.34, aniso=.8, brush='round'); turned(sc, 'ring', [(213.2, -.2), (213.8, .8), (214.4, 1.0), (228, 1.0)])
    stuff(sc, 'dial', B, p, fume(150, 240, .80), metal=1., rough=.36, aniso=.7, brush='line', coat=.25); plate(sc, 'dial', 228, [(x, y, r + 2) for x, y, r in W2], windows=[(0, -106, 78, 26, 3)]); stuff(sc, 'rehaut', '#c9ccd0', metal=1., rough=.28); flange(sc, 'rehaut', 1, 227.4)
    fl = dict(rough=.34, metal=.85, aniso=.8, brush='round'); S = '#d9dad8'
    h = Print(55); scale(h, 52, ink, 8, 5, marks=['40', '', '80', '', '120', '', '160', '', '200'], size=11.5, rr=39); data(h, 'heart', '72', ink, 20, soft='#a3262a')
    b = Print(55); scale(b, 52, ink, 10, 5, marks=['0', '2', '4', '6', '8', '10'], size=11.5, rr=39.5); data(b, 'steps', '6.4K', ink, 18, z=13)
    for nm, q, (x, y, r) in (('fh', h, W2[0]), ('fb', b, W2[1])): stuff(sc, nm, S, q, **fl); well(sc, x, y, r, nm, 'steel', 5.)
    frame(sc, 0, -106, 78, 26, 'steel', '#d9dad8'); d = Print(40); d.text('SAT 27', 0, 0, 18.5, ink, SC, track=.8); stuff(sc, 'fd', '#e4e3de', d, rough=.5); i = len(sc.items); X, Y = grid((-39, -13, 39, 13), .5); relief(sc, 'fd', rbox(X, Y, 78, 26), X, Y, lambda q: 0 * q, -2.2, deep=1); put(sc, i, 0, -106)
    for a in range(12):
        if a in (3, 9): continue
        for dx in ((-5, 5) if a == 0 else (0,)): baton(sc, a * 30, 168, 194, 6.2, 'steel', .4, .7, dx) if a else stick(sc, 0, 158, 194, 6.6, 'steel', .2, top='steel_satin', dx=dx)
    needle(sc, *W2[0][:2], RANGE(32 / 160), 40, 11, 2.8, 'blue', 1.0, 'blue'); needle(sc, *W2[1][:2], RANGE(.64), 40, 11, 2.8, 'blue', 1.0, 'blue')
    hand(sc, HD, leaf(112, 17, 22), 'blue', 9); hand(sc, MD, leaf(186, 14, 26), 'blue', 14); seconds(sc, SD, 206, 50, 'blue', 19, 1.5, 7); cap(sc, 6.6, 'steel', 20.5)


def emerald(sc):
    """Emerald: sun rays in deep green, three small dials, everything else gold."""
    ink, B = '#f3dba6', '#0a6a45'; W3 = [(-88, 0, 49), (88, 0, 49), (0, -88, 49)]
    p = Print(240); p.ticks(60, 205, 212, 1.2, ink, skip=5); p.ticks(300, 208.5, 212, .6, ink, skip=5); p.text('SAT 27', 0, 92, 21, ink, SC, track=1.6)
    stuff(sc, 'dial', B, p, fume(70, 236, .30), metal=1., rough=.30, aniso=.85, brush='sun', coat=.4); plate(sc, 'dial', 228, [(x, y, r + 2) for x, y, r in W3])
    q = Print(240); q.ticks(60, 229, 236, 1.1, '#0a2a1e', skip=5); q.ticks(12, 228, 237, 2.2, '#0a2a1e'); stuff(sc, 'rehaut', '#e6bd74', q, metal=1., rough=.24); flange(sc, 'rehaut', 0, 227, edge='gold')
    fl = dict(rough=.32, metal=.9, aniso=.85, brush='round', coat=.3, fume=fume(15, 52, .55))
    h = Print(49); scale(h, 46, ink, 8, 5, marks=['40', '', '80', '', '120', '', '160', '', '200'], size=10.8, rr=34); data(h, 'heart', '72', ink, 18, z=11.5)
    b = Print(49); scale(b, 46, ink, 10, 5, marks=['0', '2', '4', '6', '8', '10'], size=10.8, rr=34.5); data(b, 'steps', '6.4K', ink, 17, z=12)
    e = Print(49); scale(e, 46, ink, 4, 5, marks=['0', '', '50', '', '100'], size=10.8, rr=33.5); data(e, 'power', '84', ink, 18, z=11.5)
    for nm, u, (x, y, r) in (('fh', h, W3[0]), ('fb', b, W3[1]), ('fe', e, W3[2])): stuff(sc, nm, '#0b5e3f', u, **fl); well(sc, x, y, r, nm, 'gold', 5.5)
    for a in range(12):
        if a in (3, 9): baton(sc, a * 30, 184, 200, 6.4, 'gold', .4, .7); continue
        for dx in ((-5.4, 5.4) if a == 0 else (0,)): baton(sc, a * 30, 184 if a == 6 else 162, 200, 6.6, 'gold', .4, .7, dx) if a else stick(sc, 0, 160, 200, 7, 'gold', .2, top='gold_satin', dx=dx)
    needle(sc, *W3[0][:2], RANGE(32 / 160), 36, 10, 2.8, 'gold', 1.2, 'gold'); needle(sc, *W3[1][:2], RANGE(.64), 36, 10, 2.8, 'gold', 1.2, 'gold'); needle(sc, *W3[2][:2], RANGE(.84), 36, 10, 2.8, 'gold', 1.2, 'gold')
    hand(sc, HD, dauphine(112, 15, 24), 'gold', 9); hand(sc, MD, dauphine(184, 12.5, 28), 'gold', 14); seconds(sc, SD, 204, 48, 'gold', 19, 1.5, 7); cap(sc, 6.8, 'gold', 20.5)


def tachy(p, r, size, c, font=SM, vs=(400, 300, 240, 200, 180, 160, 140, 130, 120, 110, 100, 90, 80, 75, 70, 65, 60), mark=None):
    for v in vs: a = 3600 / v * 6; p.text(str(v), *at(a, r), size, c, font, a); mark and p.tick(a, *mark, 1.6, c)


def regatta(sc):
    """Regatta: deep sea blue. Five race dots at the top: each one is 20 % of the battery."""
    ink, B, O = '#f2f5f7', '#0a4c92', '#ff6a13'; big, left = (0, -86, 69), (-110, 4, 43); dots = [at(a, 122) for a in (-37, -18.5, 0, 18.5, 37)]
    p = Print(240); p.ticks(60, 206, 213, 1.4, ink, skip=5); p.ticks(12, 204, 213, 2.6, ink); p.icon('power', 0, 92, 12, '#9fc4ea'); p.text('84', 0, 74, 19, ink)
    stuff(sc, 'dial', B, p, fume(60, 238, .26), metal=1., rough=.31, aniso=.85, brush='sun', coat=.45); plate(sc, 'dial', 228, [(*big[:2], 71), (*left[:2], 45)] + [(x, y, 12) for x, y in dots], windows=[(118, 0, 62, 27, 3)])
    q = Print(240); q.arc(233, 14, 0, 90, O); q.ticks(60, 229, 238, 1.1, ink, skip=5); [q.text(f'{k * 5:02d}' if k else '60', *at(k * 30, 233), 9.6, ink, SM, k * 30 + (180 if 3 < k < 9 else 0)) for k in range(12)]; stuff(sc, 'rehaut', '#0a2d5c', q, rough=.4, coat=.6); flange(sc, 'rehaut', 0, 227)
    fl = dict(rough=.34, metal=.8, aniso=.8, brush='round'); D = '#12264a'
    b = Print(69); scale(b, 66, D, 10, 5, marks=['0', '', '2', '', '4', '', '6', '', '8', '', '10'], size=15, rr=49, w=1.4, L=9); data(b, 'steps', '6.4K', D, 24, z=15, soft='#e2570a'); stuff(sc, 'fb', '#dfe3e6', b, **fl); well(sc, *big, 'fb', 'steel', 6.)
    h = Print(43); scale(h, 40, ink, 4, 5, marks=['40', '', '120', '', '200'], size=10.5, rr=28.5); data(h, 'heart', '72', ink, 16.5, y=-.62, z=10.5, soft=O); stuff(sc, 'fh', '#0a3a72', h, **{**fl, 'metal': 1.}); well(sc, *left, 'fh', 'steel', 5.)
    for k, (x, y) in enumerate(dots):                                              # a small dome of colour in a ring
        i = len(sc.items); turned(sc, 'steel', [(9.4, -5), (9.8, -.5), (11, 1.6), (12.2, 1.8), (13.5, .9), (13.7, -2)], 360); r = np.linspace(.01, 9.6, 14); turned(sc, O if k < 4 else '#0b2140', [(a, -3.2 + 3.2 * math.sqrt(max(0, 1 - (a / 10.4) ** 2))) for a in r], 180); put(sc, i, x, y)
    frame(sc, 118, 0, 62, 27, 'steel', '#dfe3e6'); d = Print(33); d.text('SAT 27', 0, 0, 16.5, D, SC, track=.3); stuff(sc, 'fd', '#e6e9ea', d, rough=.5); i = len(sc.items); X, Y = grid((-31, -14, 31, 14), .5); relief(sc, 'fd', rbox(X, Y, 62, 27), X, Y, lambda q: 0 * q, -2.2, deep=1); put(sc, i, 118, 0)
    for a in range(12):
        for dx in ((-6, 6) if a == 0 else (0,)): stick(sc, a * 30, dict([(0, 170), (6, 188), (3, 184), (9, 184)]).get(a, 170), 200, 8.4, 'steel', .3, 'lume_white', 1.8, 'steel_satin', dx=dx)
    needle(sc, *big[:2], RANGE(.64), 52, 14, 4.0, O, 1.2, 'steel', 4.6); needle(sc, *left[:2], RANGE(.2), 31, 9, 2.6, ink, 1.2, 'steel')
    glow_hand(sc, HD, sword(106, 22, 24, .40, .66), 'steel', 10, 'lume_white', 2.8, 24, 96, top='steel_satin'); glow_hand(sc, MD, sword(188, 16, 28, .46, .78), 'steel', 15, 'lume_white', 2.5, 30, 176, top='steel_satin'); seconds(sc, SD, 202, 50, O, 20, 1.8, 7.5); cap(sc, 7.4, 'steel', 21.5)


def aviator(sc):
    """Aviator: big figures of cream glow paint on matt black. One big eye, one small eye."""
    ink, B, G = '#efe0b8', '#17181a', 'lume_cream'; R_, L_ = (82, 0, 63), (-92, 0, 45)
    p = Print(240); p.ticks(60, 204, 214, 1.6, ink, skip=5); p.ticks(12, 200, 214, 3.4, ink)
    stuff(sc, 'dial', B, p, fume(110, 240, .6), rough=.66, grain=(420, .32)); plate(sc, 'dial', 228, [(*R_[:2], 65), (*L_[:2], 47)], windows=[(0, -146, 72, 27, 3)])
    q = Print(240); [q.text(f'{k * 5:02d}' if k else '60', *at(k * 30, 233), 10.5, ink, SM, k * 30 + (180 if 3 < k < 9 else 0)) for k in range(12)]; q.ticks(60, 230, 236, 1., '#9a9076', skip=5); stuff(sc, 'rehaut', '#101113', q, rough=.5); flange(sc, 'rehaut', 0, 227)
    for k in (1, 2, 4, 5, 7, 8, 10, 11):
        x, y = at(k * 30, 170); X, Y = grid((x - 34, y - 28, x + 34, y + 28), .25); relief(sc, G, text(X, Y, str(k), SC, 47, x, y, 0, .3), X, Y, soft(1.6, 1.3), .1, deep=1)
    X, Y = grid((-30, 150, 30, 202), .25); relief(sc, G, np.minimum(np.minimum(poly(X, Y, [(-13, 194), (13, 194), (0, 168)]), disc(X, Y, 3.6, -20, 190)), disc(X, Y, 3.6, 20, 190)), X, Y, soft(1.6, 1.3), .1, deep=1)
    fl = dict(rough=.5, metal=.25, aniso=.7, brush='round', fume=fume(20, 70, .65))
    b = Print(63); scale(b, 60, ink, 10, 5, marks=['0', '', '2', '', '4', '', '6', '', '8', '', '10'], size=14, rr=44.5, w=1.4, L=9); data(b, 'steps', '6.4K', ink, 22, z=14)
    h = Print(45); scale(h, 42, ink, 4, 5, marks=['40', '', '120', '', '200'], size=11, rr=30); data(h, 'heart', '72', ink, 17, y=-.62, z=11, soft='#e4572e')
    stuff(sc, 'fb', '#1b1c1f', b, **fl); well(sc, *R_, 'fb', 'steel', 6.); stuff(sc, 'fh', '#1b1c1f', h, **fl); well(sc, *L_, 'fh', 'steel', 5.)
    frame(sc, 0, -146, 72, 27, 'steel', '#0b0b0d'); d = Print(38); d.text('SAT 27', 0, 0, 18.5, ink, SC, track=.6); stuff(sc, 'fd', '#0c0c0e', d, rough=.5); i = len(sc.items); X, Y = grid((-36, -14, 36, 14), .5); relief(sc, 'fd', rbox(X, Y, 72, 27), X, Y, lambda q: 0 * q, -2.2, deep=1); put(sc, i, 0, -146)
    needle(sc, *R_[:2], RANGE(.64), 47, 13, 3.6, ink, 1.2, 'steel', 4.4); needle(sc, *L_[:2], RANGE(.2), 32, 9, 2.8, ink, 1.2, 'steel')
    glow_hand(sc, HD, sword(108, 23, 24, .34, .62), 'steel', 10, G, 2.6, 22, 98, top='steel_satin'); glow_hand(sc, MD, sword(190, 17, 30, .40, .72), 'steel', 15, G, 2.4, 30, 180, top='steel_satin'); seconds(sc, SD, 200, 50, '#e4572e', 20, 1.8, 7.5); cap(sc, 7.4, 'steel', 21.5)


def enamel(sc):
    """Enamel: white as milk, with the red and blue speed spiral of the 1930s."""
    K, RED, BLU, B = '#1a1a1e', '#c3202b', '#1c4fa8', '#f6f1e5'; W2 = [(-84, 0, 51), (84, 0, 51)]
    p = Print(240); p.arc(217, 1.1, 0, 360, K); p.arc(210, .8, 0, 360, K); p.ticks(300, 210, 217, .6, K, skip=5); p.ticks(60, 210, 217, 1.3, K); p.ticks(12, 208, 219, 3., K)
    p.arc(203, 1.3, 0, 360, RED, 186); p.arc(186, 1.3, 360, 720, BLU, 169)
    for v in (300, 200, 150, 120, 100, 90, 80, 70, 65): a = 3600 / v * 6; r = 203 - 17 * a / 360; p.tick(a, r - 5, r, 1.4, RED); p.text(str(v), *at(a, r - 9.5), 9.8, RED, SM, a)
    for v in (60, 55, 50, 45, 40, 38, 36, 34, 32, 31): a = 3600 / v * 6; r = 186 - 17 * (a - 360) / 360; p.tick(a, r - 5, r, 1.4, BLU); p.text(str(v), *at(a, r - 9.5), 9.8, BLU, SM, a) if v != 31 else None
    for k in (12, 1, 2, 4, 5, 6, 7, 8, 10, 11): p.text(str(k), *at(k * 30, 137 if k != 12 else 135), 31, K, 'bodonimoda_600')
    p.text('SAT 27', 0, -88, 17, K, SM, track=1.2)
    stuff(sc, 'dial', B, p, rough=.35, coat=1.); plate(sc, 'dial', 228, [(x, y, r + 1.4) for x, y, r in W2]); stuff(sc, 'rehaut', '#d6d8da', metal=1., rough=.22); flange(sc, 'rehaut', 0, 227); fl = dict(rough=.35, coat=1.)
    h = Print(51); scale(h, 47, K, 8, 5, marks=['40', '', '80', '', '120', '', '160', '', '200'], size=11, rr=34.5); h.arc(48.5, .8, 0, 360, K); data(h, 'heart', '72', K, 19, z=12, soft=RED, font=SM)
    b = Print(51); scale(b, 47, K, 10, 5, marks=['0', '2', '4', '6', '8', '10'], size=11, rr=35); b.arc(48.5, .8, 0, 360, K); data(b, 'steps', '6.4K', K, 18, z=12.5, soft=BLU, font=SM)
    for nm, q, (x, y, r) in (('fh', h, W2[0]), ('fb', b, W2[1])): stuff(sc, nm, '#f8f4ea', q, **fl); well(sc, x, y, r, nm, 'steel', 3., 1.6, amp=0.)
    needle(sc, *W2[0][:2], RANGE(.2), 37, 11, 2.6, 'blue', 1.4, 'blue'); needle(sc, *W2[1][:2], RANGE(.64), 37, 11, 2.6, 'blue', 1.4, 'blue')
    hand(sc, HD, leaf(110, 15, 22), 'blue', 9); hand(sc, MD, leaf(184, 12.5, 26), 'blue', 14); seconds(sc, SD, 208, 52, 'blue', 19, 1.4, 7); cap(sc, 6.2, 'blue', 20.5)


def rally(sc):
    """Rally: the dashboard of an old racing car. Fuel = the battery, engine speed = the heart."""
    ink, O = '#f4f1e8', '#ff7a1a'; W3 = [(-83, 32, 60), (83, 32, 60), (0, -98, 54)]
    p = Print(240); p.text('SAT 27', 0, 108, 19, ink, SC, track=1.4); stuff(sc, 'dial', '#121213', p, fume(120, 240, .7), rough=.46, wrinkle=44); plate(sc, 'dial', 203, [(x, y, r + 2) for x, y, r in W3])
    q = Print(240); tachy(q, 224, 12.5, '#15161a', mark=(208, 212.5)); q.round('TACHYMETER', 33, 219, 8.8, '#15161a', SM, 1.2); stuff(sc, 'bezel', '#d3d6da', q, metal=.55, rough=.42, aniso=.85, brush='round'); turned(sc, 'bezel', [(205.5, 5.2), (236, 3.0)]); turned(sc, 'steel', [(202, -1), (202.2, 2.6), (204, 5.6), (205.6, 5.4)]); turned(sc, 'steel', [(235.6, 3.2), (237, 3.6), (239, 2.0), (239.8, -1)])
    fl = dict(rough=.5, coat=.4)
    b = Print(60); scale(b, 56, ink, 4, 4, w=2., L=12, l=7); b.text('E', *at(228, 37), 17, O, SM); b.text('F', *at(132, 37), 17, ink, SM); b.text('1/2', 0, 38, 14, ink, SM); b.arc(57.6, 2.4, 225, 252, O); data(b, 'power', '84', ink, 21, z=13, y=-.58, iy=.24)
    h = Print(60); scale(h, 56, ink, 8, 4, marks=['40', '', '80', '', '120', '', '160', '', '200'], size=13.5, rr=39, w=1.8, L=9, l=5); h.arc(57.6, 2.4, RANGE(.75), 135, '#e3261b'); data(h, 'heart', '72', ink, 21, z=13, y=-.58, iy=.26)
    s = Print(54); scale(s, 50, ink, 10, 4, marks=['0', '2', '4', '6', '8', '10'], size=12.5, rr=36, w=1.7, L=8, l=4.6); data(s, 'steps', '6.4K', ink, 19, z=13)
    for nm, u, (x, y, r) in (('fb', b, W3[0]), ('fh', h, W3[1]), ('fs', s, W3[2])):
        stuff(sc, nm, '#0d0d0f', u, **fl); well(sc, x, y, r, nm, 'steel', 6., 1.4, amp=0.); i = len(sc.items); turned(sc, 'steel', [(r + 1.0, 0), (r + 1.6, 2.6), (r + 3.4, 4.6), (r + 5.8, 4.9), (r + 7.8, 3.6), (r + 8.3, -1)], 1440); put(sc, i, x, y)
    for a in range(12):
        if a not in (2, 3, 9, 10): stick(sc, a * 30, 184 if a % 3 else 172, 199, 6 if a % 3 else 7.5, O, .2, None)
    for (x, y, r), v in zip(W3, (.84, .2, .64)): needle(sc, x, y, RANGE(v), r - 14, 12, 4.0, O, 1.4, '#0a0a0b', 6.0)
    glow_hand(sc, HD, bar_hand(108, 15, 24), '#f6f3ea', 11, None, 3.4, 26, 88, slope=.35, hole=True); glow_hand(sc, MD, bar_hand(182, 12.5, 28), '#f6f3ea', 16, None, 3.1, 30, 156, slope=.35, hole=True); seconds(sc, SD, 198, 50, O, 21, 1.8, 7.5); cap(sc, 8, '#0a0a0b', 22.5)


def stroke(X, Y, pts, w):
    d = np.full(X.shape, 1e9)
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]): ex, ey = x1 - x0, y1 - y0; t = np.clip(((X - x0) * ex + (Y - y0) * ey) / (ex * ex + ey * ey), 0, 1); d = np.minimum(d, np.hypot(X - x0 - ex * t, Y - y0 - ey * t))
    return d - w / 2


def wheel(sc, x, y, r, n, mat, z, arms=5, rim=5., hub=6., depth=2.6, a0=0., thick=3.):
    """a wheel with teeth"""
    X, Y = grid((-r - 3, -r - 3, r + 3, r + 3), FINE); R, T = np.hypot(X, Y), np.arctan2(X, Y) + a0; sd = (R - r - depth * (np.clip(np.cos(n * T) * 1.6, -1, 1) * .5 - .5)) * .8
    if arms: T2 = (T % (2 * np.pi / arms)) - np.pi / arms; sd = np.maximum(sd, -np.maximum(np.maximum(R - (r - depth - rim), hub + 3 - R), 2.2 - (np.pi / arms - np.abs(T2)) * R))
    i = len(sc.items); relief(sc, mat, sd, X, Y, roof(1.0, .7, .5), z, deep=thick, top=mat + '_satin' if mat in ('gold', 'steel', 'rose') else None); jewel(sc, 0, 0, z + 1.4, hub * .62); put(sc, i, x, y)


def jewel(sc, x, y, z, r=4., gold='gold'):
    i = len(sc.items); turned(sc, gold, [(r, -1), (r + .3, .7), (r + 1.6, .9), (r + 2.0, .2), (r + 2, -2)], 240, z); turned(sc, 'ruby', [(.01, -.6), (r * .22, -.5), (r * .3, .35), (r * .8, .3), (r, -.4)], 240, z)
    if x or y: put(sc, i, x, y)


def stripes(w=14., a=38., lo=.66, hi=1.):
    """the broad stripes that a watchmaker polishes into a bridge: each one runs from dark to light"""
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    def f(x, y): u = (x * c + y * s) / w; k = u - np.floor(u); return lo + (hi - lo) * (.5 - .5 * np.cos(np.pi * k ** .85)) + .05 * np.sin((x * s - y * c) * 5 + 9 * np.sin(np.pi * k))
    return f


def pearls(d=7., r=5.3, lo=.42, hi=.92):
    """hundreds of small polished circles, one half over the next"""
    def f(x, y):
        x, y = np.broadcast_arrays(x, y); v = np.full(x.shape, .5, np.float32); j0 = np.floor(y / (d * .86))
        for j in (2, 1, 0, -1, -2):
            J = j0 + j; o = (J % 2) * .5; i0 = np.floor(x / d - o)
            for i in (-1, 0, 1, 2): dx, dy = x - (i0 + i + o) * d, y - J * d * .86; R = np.hypot(dx, dy); v = np.where(R < r, (lo + hi) / 2 + (hi - lo) / 2 * np.cos(2 * (np.arctan2(dy, dx) - 2.2)) * np.minimum(R / r * 1.6, 1) + .05 * np.sin(R * 8), v)
        return v
    return f


def screw(sc, x, y, z, r=5.2, a=30., mat='blue'):
    i = len(sc.items); turned(sc, 'steel', [(r + .4, -2), (r + .5, .1), (r + 1.5, .3), (r + 1.8, -1)], 240, z); turned(sc, mat, [(.01, 1.1), (r * .8, 1.0), (r, .5), (r, -2)], 240, z); X, Y = grid((-r, -1.4, r, 1.4), .15); c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); n = len(sc.items); relief(sc, '#050508', rbox(X, Y, 2 * r - 1, 1.5), X, Y, lambda d: 0 * d, z + 1.18, deep=.3); spin(sc, n, a); put(sc, i, x, y)


smin = lambda a, b, k=14.: np.minimum(a, b) - np.maximum(k - np.abs(a - b), 0) ** 2 / (4 * k)


def openwork(sc):
    """Openwork: no dial. You look at the machine: striped bridges, wheels, a balance with a blue spring, red stones."""
    ink = '#eceff2'; W3 = [(-87, 0, 54), (87, 0, 54), (0, -92, 54)]
    stuff(sc, 'floor', '#b3aea4', Print(240), pearls(), metal=1., rough=.36); turned(sc, 'floor', [(.01, -17), (200, -17)], 360)
    stuff(sc, 'bridge', '#969aa3', Print(240), stripes(), metal=1., rough=.33, aniso=.5, brush='line'); X, Y = grid((-199, -199, 199, 199), FINE); C = lambda x, y, r: np.hypot(X - x, Y - y) - r
    holes = [C(0, 116, 53)] + [smin(C(s * 122, 92, 33), C(s * 152, 48, 22)) for s in (-1, 1)] + [smin(C(s * 106, -112, 37), C(s * 150, -62, 22)) for s in (-1, 1)] + [C(x, y, r + 1) for x, y, r in W3]; sd = np.hypot(X, Y) - 198
    for h in holes: sd = np.maximum(sd, -h)
    relief(sc, 'pale', sd, X, Y, roof(.72, 1.7, .5), -5, deep=9, top='bridge')
    for x, y, r, n, m, z, arms in ((-122, 94, 27, 40, 'gold', -14, 5), (-150, 52, 20, 28, 'rose', -10.5, 4), (-104, 68, 18, 24, 'gold', -11, 4), (152, 50, 21, 30, 'gold', -12, 4), (-106, -110, 33, 48, 'gold', -14, 5), (-148, -66, 21, 28, 'rose', -10.5, 4), (-76, -136, 17, 22, 'rose', -10.5, 4), (106, -110, 33, 48, 'gold', -14, 5), (148, -66, 21, 28, 'rose', -10.5, 4), (76, -136, 17, 22, 'rose', -10.5, 4)): wheel(sc, x, y, r, n, m, z, arms, rim=4.)
    i = len(sc.items); x1, y1 = grid((-49, -49, 49, 49), FINE); R, T = np.hypot(x1, y1), np.arctan2(x1, y1); rim = np.maximum(R - 46, 39.5 - R); arm = np.maximum(np.abs(x1 * math.cos(.5) - y1 * math.sin(.5)) - 2.6, R - 41); relief(sc, 'gold_satin', np.minimum(np.minimum(rim, arm), R - 7), x1, y1, roof(.7, 1.5, .4), -11, deep=3.5)   # the balance
    for k in range(14):
        if k % 7 not in (0,): a = k * 360 / 14 + 28.6; n = len(sc.items); turned(sc, 'pale', [(.01, 1.6), (2.0, 1.5), (2.6, .8), (2.6, -1)], 90, -9.6); [it.update(org=[float(v) for v in at(a, 42.8)]) for it in sc.items[n:]]
    u = (R - 9) / 3.0 - (T / (2 * np.pi)) % 1; relief(sc, 'blue', np.maximum(np.maximum(np.abs(u - np.round(u)) * 3.0 - .55, 9 - R), R - 31), x1, y1, roof(.7, .5, .3), -8.4, deep=1.2); [it.update(org=[it.get('org', [0, 0])[0], it.get('org', [0, 0])[1] + 116.]) for it in sc.items[i:]]
    x2, y2 = grid((-14, 108, 14, 176), .25); q = np.clip((y2 - 116) / 56, 0, 1); relief(sc, 'pale', np.minimum(np.maximum(np.abs(x2) - (6.5 + 5 * q), np.maximum(116 - y2, y2 - 174)), np.hypot(x2, y2 - 116) - 9), x2, y2, roof(.72, 1.7, .5), -5, deep=3, top='bridge'); jewel(sc, 0, 116, -2.6, 4.6)   # the cock over it
    i = len(sc.items); x3, y3 = grid((-27, -27, 27, 27), FINE); R, T = np.hypot(x3, y3), np.arctan2(x3, y3); relief(sc, 'steel', (R - 24 + 2.4 * ((T * 18 / (2 * np.pi)) % 1)) * .8, x3, y3, roof(.7, 1., .4), -13, deep=3, top='steel_satin'); relief(sc, 'blue', np.maximum(np.maximum(R - 18.5, 8 - R), 3.4 - np.abs(((T + .3) % (np.pi / 3)) - np.pi / 6) * R), x3, y3, roof(.75, 1.4, .5), -7, deep=6, top='blue'); screw(sc, 0, 0, -9, 4.4, 60, 'steel'); put(sc, i, 122, 93)   # the column wheel: it starts and stops a chronograph
    X, Y = grid((-130, 30, 130, 92), FINE * .8); LEV = [([(112, 72), (84, 76), (52, 62), (20, 34)], 7.5), ([(-112, 72), (-84, 76), (-52, 62), (-20, 34)], 7.5)]
    for pts, w in LEV: relief(sc, 'steel', np.minimum(stroke(X, Y, pts, w), np.hypot(X - pts[2][0], Y - pts[2][1]) - 8.5), X, Y, roof(.72, 1.4, .4), -1.6, deep=2, top='steel_satin'); screw(sc, *pts[2], .2, 4.2, 20)
    for x, y in ((0, 40), (-58, 150), (58, 150), (-172, 6), (172, 6), (-60, -172), (60, -172)): jewel(sc, x, y, -2.5, 5.2)
    for k, (x, y) in enumerate(((-84, 142), (84, 142), (-176, -28), (176, -28), (-36, -182), (36, -182), (0, 182))): screw(sc, x, y, -3.6, 5., 25 + 47 * k)
    c = Print(240); c.ticks(60, 212, 222, 1.4, ink, skip=5); c.ticks(12, 210, 222, 2.6, ink); stuff(sc, 'chapter', '#17181b', c, rough=.5, metal=.4, grain=(420, .2)); turned(sc, 'chapter', [(200, 1.2), (201, 2.4), (228, 2.4)]); turned(sc, 'steel', [(197.6, -8), (197.8, 1.4), (199, 2.8), (200.4, 2.4)]); stuff(sc, 'rehaut', '#121316', metal=.7, rough=.35); flange(sc, 'rehaut', 2.4)
    h = Print(54); scale(h, 51, ink, 8, 5, marks=['40', '', '80', '', '120', '', '160', '', '200'], size=11, rr=38.5); data(h, 'heart', '72', ink, 19, soft='#ff3b30'); b = Print(54); scale(b, 51, ink, 10, 5, marks=['0', '2', '4', '6', '8', '10'], size=11, rr=39); data(b, 'steps', '6.4K', ink, 18, z=13); e = Print(54); scale(e, 51, ink, 4, 5, marks=['0', '', '50', '', '100'], size=11, rr=38); data(e, 'power', '84', ink, 19)
    for nm, u, (x, y, r) in (('fh', h, W3[0]), ('fb', b, W3[1]), ('fe', e, W3[2])): stuff(sc, nm, '#141519', u, rough=.42, metal=.5, aniso=.7, brush='round', coat=.4); well(sc, x, y, r, nm, 'steel', 4.6, z=2.4); i = len(sc.items); turned(sc, 'steel', [(r + 5, 2.3), (r + 5.8, 1.2), (r + 5.8, -9)], 720); put(sc, i, x, y)
    for a in range(12): stick(sc, a * 30, 184, 208, 9 if a % 3 == 0 else 7, 'steel', 2.8, 'lume_white', 1.8, 'steel_satin') if a not in (3, 6, 9) else None
    for (x, y, r), v in zip(W3, (.2, .64, .84)): needle(sc, x, y, RANGE(v), r - 14, 11, 2.8, '#ff3b30', 3.6)
    glow_hand(sc, HD, sword(106, 19, 24), 'steel', 12, 'lume_white', 2.6, 26, 96, top='steel_satin'); glow_hand(sc, MD, sword(186, 15, 28, .46, .8), 'steel', 17, 'lume_white', 2.4, 30, 174, top='steel_satin'); seconds(sc, SD, 206, 50, '#ff3b30', 22, 1.7, 7.5); cap(sc, 7.4, 'steel', 23.5)


def kinds(sc):
    """Not a watch: a board that shows one small dial with nine kinds of data."""
    ink, S = '#eef0e6', '#8f948c'; X, Y = grid((-242, -242, 242, 242), .5); p = Print(242); at9 = [(x, y + 9) for y in (150, 0, -150) for x in (-150, 0, 150)]; sd = rbox(X, Y, 484, 484)
    for (x, y), t in zip(at9, ('HEART', 'STEPS', 'BATTERY', 'WEATHER', 'NEXT EVENT', 'SUNSET', 'MESSAGES', 'A PICTURE', 'EMPTY')): p.text(t, x, y - 77, 11.5, S, SM, track=1.6); sd = np.maximum(sd, 62 - np.hypot(X - x, Y - y))
    stuff(sc, 'dial', '#141517', p, rough=.62, grain=(420, .30)); relief(sc, 'dial', sd, X, Y, lambda d: 0 * d, 0, deep=6); fl = dict(rough=.42, metal=.35, aniso=.75, brush='round', fume=fume(20, 66, .6))
    def words(icon, big, small, c, size=33): q = Print(60); q.ticks(60, 54, 57, .9, S, skip=5); q.ticks(12, 52, 57, 1.7, ink); q.icon(icon, 0, 29, 17, c); q.text(big, 0, -1, size, ink); small and q.text(small, 0, -27, 14.5, S, SM, track=.4); return q
    a, b, c = Print(60), Print(60), Print(60); scale(a, 57, ink, 8, 5, marks=['40', '', '80', '', '120', '', '160', '', '200'], size=13, rr=42.5); a.arc(58.4, 2.2, RANGE(.75), 135, '#d8321f'); data(a, 'heart', '72', ink, 23, z=14, soft='#d8321f'); scale(b, 57, ink, 10, 5, marks=['0', '2', '4', '6', '8', '10'], size=13, rr=43); data(b, 'steps', '6.4K', ink, 22, z=15, soft='#8fd0e8'); scale(c, 57, ink, 4, 5, marks=['0', '', '50', '', '100'], size=13, rr=42.5); data(c, 'power', '84', ink, 23, z=14, soft='#a9d884')
    e = Print(60); e.ticks(60, 54, 57, .9, '#5c605a', skip=5); e.ticks(12, 52, 57, 1.7, S)
    f = Print(60); n = f.im.width; v, u = np.mgrid[0:n, 0:n] / n; g = np.zeros((n, n, 4), np.uint8); sky = np.stack([np.interp(v, (0, .35, .62), k) for k in ((36, 214, 255), (52, 104, 190), (110, 96, 110))], -1); sun = np.hypot(u - .60, v - .50) < .11; h1 = v > .62 + .05 * np.sin(u * 9 + 1); h2 = v > .74 + .06 * np.sin(u * 7 + 3); g[..., :3] = sky; g[sun, :3] = (255, 236, 190); g[h1, :3] = (96, 46, 88); g[h2, :3] = (38, 24, 52); g[np.hypot(u - .5, v - .5) < 52 / 120, 3] = 255; f.im.paste(Image.fromarray(g), (0, 0)); f.ticks(60, 54, 57, .9, S, skip=5); f.ticks(12, 52.6, 57, 1.7, ink)
    for k, (q, (x, y)) in enumerate(zip((a, b, c, words('sun', '24°', 'SUNNY', '#f2c14e'), words('calendar', '9:30', 'DENTIST', '#8fd0e8', 30), words('sunset', '18:12', 'IN 2H', '#ff9a4d', 28), words('message', '3', 'NEW', '#a9d884', 36), f, e), at9)): stuff(sc, f'k{k}', '#1a1b1e', q, **fl); well(sc, x, y, 60, f'k{k}', 'steel', 6.)
    for k, v, m in ((0, .2, '#e8321f'), (1, .64, ink), (2, .84, ink)): needle(sc, *at9[k], RANGE(v), 44, 13, 3.2, m, 1.0)


DIALS = dict(kinds=kinds, night=night, salmon=salmon, emerald=emerald, regatta=regatta, aviator=aviator, enamel=enamel, rally=rally, openwork=openwork)

if __name__ == '__main__':
    name, out = sys.argv[1:3]; sc = Scene(); DIALS[name](sc)
    for s in sc.mats.get('stuff', {}).values(): s.pop('fume', None)
    sc.save(out, back='#050506', stuff=sc.mats.get('stuff', {}), exposure=dict(night=.35, kinds=.35, aviator=.35, rally=.35, openwork=.2, enamel=.42).get(name, .05)); print(name, len(sc.items), 'parts,', sum(v.nbytes for v in sc.a.values()) // 2 ** 20, 'MB', flush=True)
