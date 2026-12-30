"""cloth4_faces.py <face> <out.npz>: seven quiet cloth faces (30 Dec 2026). One flat cloth, slim metal, one small detail at most.
It uses the loom and the jeweller of suit_make.py (the eight cloth faces that are in the app); suit_draw.py takes the picture. 480 wide, y goes UP, z comes to the eye."""
import math, sys
import numpy as np
from scipy import ndimage as nd
import suit_make as sm
from suit_make import Scene, lin, weave, plain, twill, fume, field, baton, hand, seconds, cap, turned, window, words, stitches, relief, grid, disc, soft, dauphine, spin, roof, poly, at, HD, MD, SD, rbox

DAY = 'WED 17'
LOW = dict(wins=[(0, -98, 78, 25)])                                             # the cloth has a small window for the date
STUFF = {k + s: dict(base=b, metal=1, rough=r + (.2 if s else 0)) for k, b, r in (('copper', '#d98a5c', .09), ('white', '#e9e4da', .07), ('old', '#d9b36c', .08), ('champ', '#ffefd0', .13)) for s in ('', '_satin')}
STUFF['pile'] = dict(base='#0c2c1e', rough=.95, sheen=.3)
lance = lambda L, w, t: [(0, L), (w / 2, L - w * 1.5), (w * .36, 0), (w * .30, -t), (-w * .30, -t), (-w * .36, 0), (-w / 2, L - w * 1.5)]              # a pencil that is a little wider at its point
leaf = lambda L, w, t: [(0, L), (w * .20, L * .86), (w * .42, L * .66), (w * .5, L * .46), (w * .40, L * .24), (w * .17, L * .06), (w * .15, -t)] + [(-x, y) for x, y in ((w * .15, -t), (w * .17, L * .06), (w * .40, L * .24), (w * .5, L * .46), (w * .42, L * .66), (w * .20, L * .86))]
alpha = lambda L, w, t: [(0, L), (w / 2, L * .27), (w * .16, L * .10), (w * .15, -t), (-w * .15, -t), (-w * .16, L * .10), (-w / 2, L * .27)]


def rim(sc, m, z): turned(sc, m, [(233.6, z - 6), (233.6, z + 1.2), (235, z + 3), (237.6, z + 3), (239.8, z)])


def bars(sc, m, z, r0, r1, w, big=0, taper=1., two=False, skip=()):
    for a in range(12):
        if a in skip: continue
        for dx in ((-w * .85, w * .85) if two and a == 0 else (0,)): baton(sc, a * 30, r0 - (big if a % 3 == 0 else 0), r1, w, m + '_satin' * (a == 0), z + .8, .62, dx, taper=taper)


def hands(sc, m, z, shape, h, mi, sec=None, s=True):
    hand(sc, HD, shape(*h), m, z + 8, step=.13); hand(sc, MD, shape(*mi), m, z + 13, step=.13)
    if s: seconds(sc, SD, 178, 44, sec or m, z + 18, 1.0)
    cap(sc, 5.6, m, z + (19 if s else 15))


def nap(sc, n, cols, top, L=(3, 7), r=.09, way=0., spread=3., up=.8, tone=None, dome=5., seed=5, share=None, drift=0., K=6, win=-98, spot=.07):
    """a brushed surface: many short hairs that lie the same way. way = angle, drift = how much the brush wandered"""
    g = np.random.default_rng(seed); a = g.uniform(0, 2 * np.pi, n); q = 237 * np.sqrt(g.random(n)); x, y = q * np.cos(a), q * np.sin(a); f = field(g, 520, 70); f2 = field(g, 520, 16); d = way + drift * f(x, y) + drift * .5 * f2(x, y) + g.normal(0, spread, n); l = g.uniform(*L, n) / (K - 1); b = g.normal(0, .12, n); X, Y = [x], [y]
    for _ in range(K - 1): x = x + l * np.cos(d); y = y + l * np.sin(d); d = d + b; X.append(x); Y.append(y)
    X, Y = np.stack(X, 1), np.stack(Y, 1); ok = ((np.hypot(X, Y) < 239) & ((np.abs(X) > 39) | (np.abs(Y - win) > 12.5))).all(1); t = np.linspace(0, 1, K)[None]; Z = top + up * g.random(n)[:, None] * (.3 + 1.6 * np.sin(np.pi * (t * .8 + .1))) - dome * (np.hypot(X, Y) / 240) ** 2
    C = np.stack([lin(c) for c in cols])[g.choice(len(cols), n, p=share)] * np.exp(g.normal(0, .16, (n, 1)) + spot * f2(X[:, 0], Y[:, 0])[:, None]); C = np.repeat(C[:, None], K, 1)
    if tone: C = C * tone(X, Y)[..., None]
    X, Y, Z, C = X[ok], Y[ok], Z[ok], C[ok]; m = len(X); sc.add('curves', ['fuzz'], n=np.full(m, K, np.int32), P=np.stack([X, Y, Z], -1).reshape(-1, 3).astype(np.float32), r=np.tile(r * np.linspace(1, .4, K), m).astype(np.float32), c=np.concatenate([C, np.ones((m, K, 1))], -1).reshape(-1, 4).astype(np.float32))


def move(sc, k, x, y):
    for it in sc.items[k:]: n = it['key'] + ('V' if it['kind'] == 'mesh' else 'P'); sc.a[n][:, 0] += x; sc.a[n][:, 1] += y


# ================================================================ the seven
def linen(sc):
    """sky blue linen, blue steel hands, one tiny pearl button at 12"""
    top = weave(sc, plain, lambda i: (i * 7 + i // 5) % 3 % 2, lambda j: 2 + (j * 5 + j // 4) % 3 % 2, ['#6a9ec6', '#7cadd0', '#a0c0d9', '#8fb5d1'], p=2.15, q=2.15, fibres=6, twist=3.4, slub=.26, wander=.20, melange=.13, seed=21, fuzz=5000, fuzz_len=(4, 11), fuzz_r=.07, dome=5, tone=fume(120, 246, .50), back='#1b3a55', **LOW)
    rim(sc, 'steel', top); bars(sc, 'steel', top, 192, 216, 4.4, 6, skip=(0,)); k = len(sc.items); X, Y = grid((-15, -15, 15, 15), .15); R = np.hypot(X, Y); hole = np.minimum(disc(X, Y, 1.5, -3.1, 0), disc(X, Y, 1.5, 3.1, 0)); relief(sc, 'mop', np.maximum(R - 12.6, -hole), X, Y, soft(2, 2.2), top + .2, H=1.0 * np.exp(-((R - 9.6) / 1.9) ** 2) - .5 * np.exp(-(R / 5) ** 4))
    t = np.linspace(-1, 1, 20); P = np.concatenate([np.stack([t * 3.1, 0 * t + o, top + 3.3 + .9 * np.sqrt(np.clip(1 - t ** 4, 0, 1)) - 1.5 * t ** 8], 1) for o in (-.7, 0, .7)]); sc.add('curves', ['silk'], n=np.full(3, 20, np.int32), P=P.astype(np.float32), r=np.full(60, .45, np.float32), c=np.tile([*lin('#1f3f86'), 1], (60, 1)).astype(np.float32)); move(sc, k, 0, 203)
    window(sc, DAY, 0, -98, 78, 25, top, 'steel', '#e9eef2', '#14264f', 17.5, b=1.9); hands(sc, 'blue', top, lance, (112, 10, 26), (174, 8, 30))


def corduroy(sc):
    """bottle green cord, straight ribs, slim gold"""
    p = 9.2; g = np.random.default_rng(3); tone = fume(110, 246, .40); H = lambda x: 5. * np.abs(np.cos(np.pi * x / p)) ** .95; bend = field(g, 520, 120); wob = lambda x, y: x + .5 * bend(x, y)
    s = nd.gaussian_filter(g.standard_normal((520, 520)), (14, 1.2)); s /= s.std(); b = nd.gaussian_filter(g.standard_normal((520, 520)), (2.2, 1.6)); b /= b.std(); s = .75 * s + .6 * b
    X, Y = grid((-240, -240, 240, 240), .5); relief(sc, 'pile', np.hypot(X, Y) - 238.5, X, Y, lambda d: 0 * d, -5.3, H=H(wob(X, Y)) * ((np.abs(X) > 38.5) | (np.abs(Y + 98) > 12)) - 5 * (np.hypot(X, Y) / 240) ** 2)
    n, K = 1700000, 3; a, r = g.uniform(0, 2 * np.pi, n), 238 * np.sqrt(g.random(n)); x, y = r * np.cos(a), r * np.sin(a); u = wob(x, y); c = np.round(u / p) * p; e = (u - c) / (p / 2); keep = (np.abs(e) < .93) & ((np.abs(x) > 39) | (np.abs(y + 98) > 12.5)); x, y, u, e, r = (v[keep] for v in (x, y, u, e, r)); n = len(x)
    D = np.stack([e * 1.3 + g.normal(0, .22, n), -.42 + g.normal(0, .22, n), np.full(n, 1.)], 1); D /= np.linalg.norm(D, axis=1)[:, None]; tip = np.stack([x, y, -4.8 + H(u) - 5 * (r / 240) ** 2 + g.normal(0, .22, n)], 1); t = np.linspace(1, 0, K)[None, :, None]; P = tip[:, None] - D[:, None] * t * 2.4
    C = np.stack([lin(v) for v in ('#2b6a4b', '#24583e', '#3a7c5a')])[g.integers(0, 3, n)] * (np.exp(g.normal(0, .18, n) + .13 * nd.map_coordinates(s, [y + 260, x + 260], order=1)) * tone(x, y) * (1 - .55 * np.abs(e) ** 3) * (1 - .30 * e))[:, None]; C = C[:, None] * np.array([.35, .7, 1.])[None, :, None]
    sc.add('curves', ['fuzz'], n=np.full(n, K, np.int32), P=P.reshape(-1, 3).astype(np.float32), r=np.tile([.13, .13, .08], n).astype(np.float32), c=np.concatenate([C, np.ones((n, K, 1))], -1).reshape(-1, 4).astype(np.float32)); turned(sc, 'back', [(.01, -14), (240, -14)], 180)
    top = .6; rim(sc, 'gold', top); bars(sc, 'gold', top, 178, 216, 4.6, 0); window(sc, DAY, 0, -98, 78, 25, top, 'gold', '#06170f', '#f6dfb0', 17.5, b=1.9); hands(sc, 'gold', top, dauphine, (110, 13.5, 26), (170, 11, 30))


def denim(sc):
    """raw indigo twill, copper, one line of copper stitches near the edge"""
    rnd = np.random.default_rng(8).integers(0, 3, 2000)
    top = weave(sc, lambda i, j: (i - j) % 4 != 0, lambda i: rnd[i % 2000], lambda j: 0 * j + 3, ['#171f37', '#121930', '#1d2743', '#8b92a2'], p=1.9, q=1.75, fibres=6, twist=3.4, slub=.20, wander=.10, melange=.20, seed=22, fuzz=9000, fuzz_len=(3, 8), fuzz_r=.06, dome=5, tone=fume(110, 246, .42), **LOW)
    rim(sc, 'copper', top); stitches(sc, 225.5, 176, 5.2, '#b9683a', top - .3, .8); bars(sc, 'copper', top, 186, 212, 5.0, 8)
    window(sc, DAY, 0, -98, 78, 25, top, 'copper', '#0b1228', '#f6cfb4', 17.5, b=1.9); hands(sc, 'copper', top, lance, (110, 11, 26), (168, 9, 30))


def camel(sc):
    """soft camel wool, brushed; pale gold"""
    tone = fume(100, 246, .42); top = weave(sc, twill, lambda i: 0 * i, lambda j: 0 * j + 1, ['#b48d68', '#bd9770'], p=1.9, fibres=6, twist=4, melange=.12, slub=.08, seed=23, dome=5, tone=tone, back='#3a2614', **LOW); nap(sc, 420000, ['#cba47e', '#d8b491', '#bc946d', '#e5c8a8'], top - .5, (4, 9), .085, -1.15, .34, .7, tone, drift=.035, spot=.012, share=[.4, .3, .2, .1])
    top += .5; rim(sc, 'champ', top); bars(sc, 'champ', top, 184, 215, 5.6, 0, .55, True); window(sc, DAY, 0, -98, 78, 25, top, 'champ', '#24140b', '#ffeed0', 17.5, b=1.9); hands(sc, 'champ', top, dauphine, (110, 14, 26), (170, 11.5, 30))


def flannel(sc):
    """grey flannel, white gold, a small seconds dial pressed into the cloth"""
    c, R0 = -104, 38; q = lambda x, y: np.hypot(x, y - c); f = fume(110, 246, .46); tone = lambda x, y: f(x, y) * (1 - .22 * np.clip((44 - q(x, y)) / 8, 0, 1)); press = lambda x, y: -5. * (lambda t: t * t * (3 - 2 * t))(np.clip((47 - q(x, y)) / 11, 0, 1))
    top = weave(sc, twill, lambda i: 0 * i, lambda j: 0 * j + 1, ['#6a6e78', '#8a8f99'], p=2.1, fibres=6, twist=4, melange=.30, slub=.10, seed=24, dome=5, tone=tone, sink=6, wins=[(0, 96, 78, 25)]); nap(sc, 190000, ['#878c96', '#a3a8b1', '#666b76', '#c6cad1'], top - .5, (5, 14), .085, 0, 3., .7, tone, share=[.40, .28, .20, .12], win=96, spot=.02)
    for it in sc.items:
        if it['kind'] == 'curves': P = sc.a[it['key'] + 'P']; P[:, 2] += press(P[:, 0], P[:, 1]).astype(np.float32)
    top += .4; rim(sc, 'white', top); bars(sc, 'white', top, 194, 216, 4.6, 6, two=True)
    k = len(sc.items); z = top - 3.4; turned(sc, 'white_satin', [(R0 - 1.2, z - 4), (R0 - 1, z + .7), (R0, z + 1.6), (R0 + 1, z + .7), (R0 + 1.2, z - 4)], 360)
    for a in range(12): X, Y = grid((-2, 27, 2, 35), .2); i = len(sc.items); relief(sc, 'white_satin', rbox(X, Y, .9, 4.4 if a % 3 == 0 else 2.6, 0, 33.4 - (2.2 if a % 3 == 0 else 1.3)), X, Y, roof(.8, .5, .3), z - 1, deep=2); spin(sc, i, a * 30)
    hand(sc, SD, [(0, 31), (1.4, 0), (1.1, -10), (-1.1, -10), (-1.4, 0)], 'white_satin', z + 2.2, edge=.5); cap(sc, 2.4, 'white_satin', z + 2.6); move(sc, k, 0, c)
    window(sc, DAY, 0, 96, 78, 25, top, 'white', '#15161a', '#f6f4ee', 17.5, b=1.9); hands(sc, 'white', top, leaf, (110, 13, 26), (172, 10.5, 30), s=False)


def tartan(sc):
    """a large calm check of our own: green, midnight, one thin line of old gold. The order does not mirror, so it is no clan check"""
    sett = [0] * 44 + [1] * 8 + [0] * 6 + [2] * 32 + [3] + [2] * 7; n = len(sett); s = np.array(sett); a = lambda i: s[(i + 57) % n]; b = lambda j: s[(j + 65) % n]
    top = weave(sc, lambda i, j: ((i + j) % 4 < 2) & (b(j) != 3) | (a(i) == 3) & ((i + j) % 8 > 0) | (b(j) == 3) & ((i + j) % 8 == 0), a, b, ['#153a30', '#15343a', '#162a42', '#6b6040'], p=1.85, fibres=6, twist=4, melange=.15, slub=.08, seed=25, fuzz=22000, fuzz_len=(4, 11), fuzz_r=.07, dome=5, tone=fume(115, 246, .44), **LOW)
    rim(sc, 'old', top); bars(sc, 'old', top, 188, 216, 5.0, 0, two=True); window(sc, DAY, 0, -98, 78, 25, top, 'old', '#0a1426', '#f3deb0', 17.5, b=1.9); hands(sc, 'old', top, alpha, (110, 15, 26), (170, 12, 30))


def silk(sc):
    """midnight navy silk twill with a soft shine, a few hair-thin gold lines"""
    f = fume(120, 246, .40); band = lambda x, y: .50 + 2.0 * np.exp(-((x * .5 + y * .87 - 54) / 82) ** 2) + .35 * np.exp(-((x * .5 + y * .87 + 150) / 46) ** 2); line = lambda x, y: np.abs(((x - y) / 1.4142 + 50) % 160 - 160 * (((x - y) / 1.4142 + 50) % 160 > 80)) < .6
    top = weave(sc, lambda i, j: (i - j) % 5 > 0, lambda i: 0 * i + 1, lambda j: 0 * j + 2, ['#a5854a', '#1a2140', '#182040'], p=1.15, fibres=4, twist=16, melange=.02, slub=.015, wander=.02, loose=.03, seed=26, dome=5, mats=('silk',), tone=lambda x, y: f(x, y) * np.where(line(x, y), 1., band(x, y)), plain_at=line, **LOW)
    rim(sc, 'gold', top); bars(sc, 'gold', top, 190, 218, 4.8, 0, .25); window(sc, DAY, 0, -98, 78, 25, top, 'gold', '#070d24', '#f6dfb0', 17.5, b=1.9); hands(sc, 'gold', top, dauphine, (112, 11, 26), (174, 9, 30))


EXPOSURE = dict(linen=.2, corduroy=.35, denim=.3, camel=.15, flannel=.3, tartan=.35, silk=.35)
if __name__ == '__main__': name, out = sys.argv[1:3]; sc = Scene(); globals()[name](sc); sc.save(out, back=sc.mats.get('back', '#050506'), exposure=EXPOSURE[name], stuff=STUFF); print('##', name, len(sc.items), 'parts,', sum(v.nbytes for v in sc.a.values()) // 2 ** 20, 'MB', flush=True)
