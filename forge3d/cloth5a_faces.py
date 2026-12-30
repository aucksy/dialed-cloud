"""cloth5a_faces.py <face>[.<moment>] <out.npz>: four cloth faces, "the middle" (30 Dec 2026): one fine cloth, one clever thing that does a job, one rich second material.
linen.<second> (gold thread sews the hem), corduroy.<minute> (the ribs are brushed to the light), denim.<left|mid|right> (the time is washed out), flannel (tailor's chalk and a pin).
480 wide, y goes UP, z comes to the eye. suit_draw.py takes the picture."""
import math, sys
import numpy as np
from scipy import ndimage as nd
import suit_make as sm
from suit_make import Scene, lin, weave, plain, twill, fume, field, baton, hand, seconds, cap, turned, words, relief, grid, disc, soft, spin, roof, at, ball, rbox, text, smooth_noise
from cloth4_faces import STUFF as OLD, rim, leaf, lance, alpha, nap, move

DAY = 'WED 17'
STUFF = dict(OLD, ink=dict(base='#122a5c', metal=1, rough=.12), thread=dict(base='#16296a', rough=.7, sheen=.2), ink_satin=dict(base='#16336e', metal=1, rough=.3), velvet=dict(base='#360d08', rough=.95, sheen=.3), glass=dict(base='#c40d1c', rough=.05, coat=1.), dark=dict(base='#06101c', rough=.95),
             hands=dict(base='#ffe8bd', metal=.85, rough=.24), champ=dict(base='#ffe6b8', metal=1, rough=.11), copper=dict(base='#e89a6c', metal=1, rough=.17), copper_satin=dict(base='#ffc7a4', metal=1, rough=.42))
step3 = lambda t: (lambda t: t * t * (3 - 2 * t))(np.clip(t, 0, 1))


def rope(path, rad, col, n=8, twist=5., rng=None, vary=.12):
    """one thread of n fibres in two strands along a path (K x 3): n fibres as arrays"""
    P = np.asarray(path, float); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9; A = np.cross(T, [0, 0, 1.]); A /= np.linalg.norm(A, axis=1)[:, None] + 1e-9; B = np.cross(A, T); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    ph = 2 * np.pi * s / (twist * 2 * rad) + rng.uniform(0, 6.28); out = []
    for b in range(n):
        a = ph + (b % 2) * np.pi; rho = rad * .5 * math.sqrt((b // 2 + .35) / (n / 2)); a2 = b // 2 * 2.4 - ph * 1.6; u, v = rad * .44 * np.cos(a) + rho * np.cos(a2), rad * .44 * np.sin(a) + rho * np.sin(a2); out.append((P + A * u[:, None] + B * v[:, None], np.full(len(P), rad * .32), np.tile(col * np.exp(rng.normal(0, vary)), (len(P), 1))))
    return out


def threads(sc, mat, items):
    sc.add('curves', [mat], n=np.array([len(p) for p, _, _ in items], np.int32), P=np.concatenate([p for p, _, _ in items]).astype(np.float32), r=np.concatenate([r for _, r, _ in items]).astype(np.float32), c=np.concatenate([np.c_[c, np.ones(len(c))] for _, _, c in items]).astype(np.float32))


def satin(sc, s, font, size, x, y, z, color, track=2.2, fat=.0, slant=24, pitch=.80, h=1.4):
    """words sewn with satin stitch: thin threads side by side, from edge to edge"""
    rng = np.random.default_rng(4); w = size * .42 * len(s) + 24; X, Y = grid((x - w, y - size, x + w, y + size), .15); sd = text(X, Y, s, font, size, x, y, track, fat); ca, sa = math.cos(math.radians(slant)), math.sin(math.radians(slant)); u = np.arange(-w * 1.05, w * 1.05, .12); out = []
    for v in np.arange(-size * 2.6, size * 2.6, pitch):
        px, py = x + u * ca - v * sa, y + u * sa + v * ca; d = nd.map_coordinates(sd, [(Y[0, 0] - py) / .15, (px - X[0, 0]) / .15], order=1, cval=9); e = np.diff(np.r_[0, (d < 0).astype(int), 0]); a, b = np.where(e == 1)[0], np.where(e == -1)[0] - 1
        for i, j in zip(a, b):
            L = (j - i) * .12
            if L < .5: continue
            t = np.linspace(-1, 1, 12); m = (u[i] + u[j]) / 2 + t * (L / 2 + .25); q = np.stack([x + m * ca - v * sa, y + m * sa + v * ca, z - .1 + (h + .1) * np.sqrt(np.clip(1 - t ** 4, 0, 1)) * min(1, .55 + L / 12) + rng.normal(0, .08) + 0 * t], 1); out.append((q, np.full(12, pitch * .50), np.tile(lin(color) * np.exp(rng.normal(.1, .20)), (12, 1))))
    relief(sc, 'thread', sd - .15, X, Y, soft(1.3, .7), z - .2, deep=2); threads(sc, 'silk', out)


def painter(sc, m, cols, keep=.55, grain=None, only=('wool', 'fuzz')):
    """colour goes INTO the threads: m(x, y, z) = how much; cols = the new colour as a function of the old lightness"""
    for it in sc.items:
        if it['kind'] == 'curves' and it['mat'][0] in only:
            P, C = sc.a[it['key'] + 'P'], sc.a[it['key'] + 'c']; w = m(P[:, 0], P[:, 1], P[:, 2]); on = w > .003; w = w[on][:, None]; C[on, :3] = C[on, :3] * (1 - w) + cols(C[on, :3]) * w


def sampler(a, step=.5, R=242): return lambda x, y: nd.map_coordinates(a, [(R - y) / step, (x + R) / step], order=1, mode='nearest')


# ================================================================ 1. linen
def linen(sc, s=36):
    """white summer linen with a drawn-thread hem; one blue thread sews round it, one stitch each second"""
    R0, W = 214.5, 6.4; f = fume(120, 250, .72); g = np.random.default_rng(5)
    top = weave(sc, plain, lambda i: (i * 7 + i // 5) % 3 % 2, lambda j: 2 + (j * 5 + j // 4) % 3 % 2, ['#eae2d2', '#f3ede0', '#fbf7ee', '#f7f2e6'], p=1.8, q=1.8, fibres=6, twist=3.4, slub=.24, wander=.17, melange=.12, seed=21, fuzz=4000, fuzz_len=(4, 10), fuzz_r=.06, dome=5, R=237, tone=f, back='#8d7f6a', sink=7, hole=lambda x, y: np.abs(np.hypot(x, y) - R0) < W)
    z = top - 4.1; rim(sc, 'steel', top); strands, edge, gold = [], [], []
    for k in range(60):                                                            # the threads that stay, in sixty small bundles; the gold draws each one together
        a0 = math.radians(k * 6 + 3); sewn = k < s; v = np.linspace(-1.16, 1.16, 16); pin = 1 - (.34 if sewn else .12) * np.exp(-(v / .55) ** 2); col = f(*at(k * 6 + 3, R0))
        for i, o in enumerate(np.linspace(-1, 1, 13)):
            t = o * 8.5 * pin + g.normal(0, .12); r = R0 + v * W; a = a0 + t / R0; h = z - 1.2 + (1 - o * o) * (1.6 if sewn else .5) * np.exp(-(v / .7) ** 2) + g.normal(0, .15) - .8 * (i % 2); strands += rope(np.stack([r * np.sin(a), r * np.cos(a), h], 1), .66, lin(('#f5efe2', '#fbf7ee', '#ece3d2')[g.integers(3)]) * col, 6, 3.2, g)
    for r1 in (R0 - W, R0 + W):                                                    # two fine rolled edges
        n = int(2 * math.pi * r1 / 1.15); t = np.linspace(-1, 1, 9)
        for k in range(n): a = 2 * math.pi * k / n + t * .0035; r = r1 + t * 1.7; edge.append((np.stack([r * np.sin(a), r * np.cos(a), z - 1.6 + 2.7 * np.sqrt(np.clip(1 - t ** 4, 0, 1))], 1), np.full(9, .42), np.tile(lin('#fbf7ee') * f(r1, 0) * np.exp(g.normal(0, .10)), (9, 1))))
    threads(sc, 'wool', strands); threads(sc, 'silk', edge)
    if s:
        u = np.arange(0, s, 1 / 22); w = u % 1; a = np.radians(u * 6); r = R0 - .8 * np.sin(2 * np.pi * w); h = z - 3.4 + 5.6 * np.sin(np.pi * w) ** .5; threads(sc, 'silk', rope(np.stack([r * np.sin(a), r * np.cos(a), h], 1), 1.30, lin('#2348b4'), 12, 4.6, g, .10)); sc.items[-1]['quiet'] = True
    for a in range(12): baton(sc, a * 30, 166 if a % 3 == 0 else 174, 192, 4.6, 'steel' + '_satin' * (a == 0), top - 1.6, .62)
    satin(sc, DAY, 'outfit_600', 22, 0, -96, top, '#1d3a98')
    hand(sc, HD, leaf(106, 13, 24), 'ink', top + 8, step=.09); hand(sc, MD(), leaf(162, 11, 28), 'ink', top + 13, step=.09); cap(sc, 5.8, 'ink', top + 15)


# ================================================================ 2. corduroy
def corduroy(sc, m=8.6):
    """sixty ribs of velvet cord run out from the middle; from 12 to the minute hand they are brushed to the light"""
    g = np.random.default_rng(3); q = 46; Y0 = -114; f = fume(120, 248, .46); D6 = math.radians(6); hd = (10 + m / 60) * 30; md = m * 6
    b = nd.gaussian_filter(g.standard_normal((1040, 1040)), 1.5); b /= b.std(); b2 = nd.gaussian_filter(g.standard_normal((520, 520)), 9); b2 /= b2.std(); fine = lambda x, y: nd.map_coordinates(b, [(y + 260) * 2, (x + 260) * 2], order=1); spot = lambda x, y: nd.map_coordinates(b2, [y + 260, x + 260], order=1)
    pill = lambda x, y: rbox(x, y, 86, 27, 0, Y0, 13.5)
    def shape(x, y): r = np.hypot(x, y); u = (np.arctan2(x, y) % (2 * np.pi)) / D6; k = np.floor(u).astype(int) % 60; e = (u - np.floor(u)) * 2 - 1; w = r * D6; flat = step3((r - q) / 16) * step3((pill(x, y)) / 5); return r, k, e, w, np.minimum(11., .50 * w) * np.sqrt(np.clip(1 - (np.abs(e) * 1.02) ** 2.2, 0, 1)) * flat + 2.6 * (1 - flat) - 5 * (r / 240) ** 2, flat
    X, Y = grid((-240, -240, 240, 240), .5); relief(sc, 'velvet', np.hypot(X, Y) - 238.5, X, Y, lambda d: 0 * d, -6.6, H=shape(X, Y)[4])
    n, K = 2100000, 3; a, r = g.uniform(0, 2 * np.pi, n), 236.5 * np.sqrt(g.random(n)); x, y = r * np.cos(a), r * np.sin(a); r, k, e, w, h, flat = shape(x, y); keep = (np.abs(e) < 1 - np.clip(.55 / w, 0, .3) * (flat > .5)); x, y, r, k, e, h, flat = (v[keep] for v in (x, y, r, k, e, h, flat)); n = len(x)
    fz = fine(x, y); th = np.degrees(np.arctan2(x, y)) % 360; lit = (th + g.normal(0, 20, n) / np.maximum(r, 20) < md) & (r > q) & (pill(x, y) > 0); way = np.where(lit, .55, -.55) * (r > q); rx, ry = x / np.maximum(r, .1), y / np.maximum(r, .1); tl = e * 1.25 * flat; D = np.stack([ry * tl + rx * way, -rx * tl + ry * way, np.ones(n)], 1) + np.c_[g.normal(0, .32, (n, 2)), np.zeros(n)]; D /= np.linalg.norm(D, axis=1)[:, None]
    tip = np.stack([x, y, -4.6 + h + (.20 * fz + g.normal(0, .26, n)) * (.35 + .65 * flat)], 1); t = np.linspace(1, 0, K)[None, :, None]; P = tip[:, None] - D[:, None] * t * 2.5
    deep, light = np.stack([lin(v) for v in ('#8c3a22', '#80321c', '#98452a')]), np.stack([lin(v) for v in ('#dd9258', '#d2854b', '#e8a56c')]); i = g.integers(0, 3, n); C = np.where(lit[:, None], light[i], deep[i]) * (np.exp(g.normal(0, .17, n) + .05 * spot(x, y) + .085 * fz) * f(x, y) * (1 - flat + flat * (1.42 - .72 * np.abs(e) ** 1.6 - .52 * np.abs(e) ** 6)) * np.where(flat < .5, .80, 1))[:, None]; C = C[:, None] * np.array([.35, .7, 1.])[None, :, None]
    sc.add('curves', ['fuzz'], n=np.full(n, K, np.int32), P=P.reshape(-1, 3).astype(np.float32), r=np.tile([.13, .13, .08], n).astype(np.float32), c=np.concatenate([C, np.ones((n, K, 1))], -1).reshape(-1, 4).astype(np.float32)); turned(sc, 'back', [(.01, -16), (240, -16)], 180)
    top = .6; rim(sc, 'champ', top); turned(sc, 'champ', [(q - 1.6, -6), (q - 1.5, -.6), (q - .6, .5), (q + .6, .5), (q + 1.5, -.6), (q + 1.6, -6)])
    for a in range(4): c = at(a * 90, 221); i = len(sc.items); turned(sc, 'champ', [(.01, 3.6), (1.2, 3.4), (2.6, 2.7), (4, 1.4), (5, -.4), (5.2, -6)], 240, top); sc.items[-1]['quiet'] = True; move(sc, i, *c)
    X, Y = grid((-50, Y0 - 20, 50, Y0 + 20), .2); relief(sc, 'champ', np.abs(pill(X, Y)) - .8, X, Y, soft(.8, 1.1), -1.4, deep=5); words(sc, DAY, 'outfit_600', 18.5, 0, Y0, -2.6, 'champ', 1.6, .25, .8)
    hand(sc, hd, lance(112, 9.5, 24), 'hands', top + 8, step=.09); hand(sc, md, lance(172, 7.6, 28), 'hands', top + 13, step=.09); cap(sc, 6.2, 'champ', top + 15)


# ================================================================ 3. denim
FONT, SIZE, FAT = 'barlow_condensed_medium', 195, -1.5
PLACE = [('1', -137), ('0', -61), ('0', 61), ('8', 138)]
CY = 14


def figures(t='1008'):
    X, Y = grid((-242, -242, 242, 242), .5); sd = np.full(X.shape, 99.)
    for s, x in zip(t, (-137 if t[0] == '1' else -138, -61, 61 if t[2] != '1' else 62, 138)): sd = np.minimum(sd, text(X, Y, s, FONT, SIZE, x, CY, 0, FAT))
    return sd


def denim(sc, t='1008'):
    """raw indigo twill; the time is washed out of the cloth; one copper rivet"""
    rnd = np.random.default_rng(8).integers(0, 3, 2000)
    top = weave(sc, lambda i, j: (i - j) % 4 != 0, lambda i: rnd[i % 2000], lambda j: 0 * j + 3, ['#1a2547', '#151f3e', '#202d54', '#7f8aa3'], p=2.3, q=2.05, fibres=6, twist=3.6, slub=.20, wander=.10, melange=.18, seed=22, fuzz=9000, fuzz_len=(3, 8), fuzz_r=.06, dome=4, tone=fume(120, 246, .42), back='#070b18', ds=.8)
    sd = figures(t); g = np.random.default_rng(6); n1 = field(g, 520, 5); fade = sampler(step3(.5 - nd.gaussian_filter(sd, 2.4) / 7.5)); f = fume(150, 250, .62)
    def m(x, y, z): h = (z - top + 4 * (x * x + y * y) / 240 ** 2) / 1.6; w = fade(x, y); return np.clip(w * 1.25 + w * (1 - w) * 2.2 * (.45 * np.clip(h + .7, -1, 1) + .22 * n1(x, y)), 0, 1) * .97
    def pale(c): L = c.mean(1, keepdims=True); k = np.clip((L - .02) / .16, 0, 1); return (lin('#a9c0dd') * (1 - k) + lin('#eef3f8') * k) * np.clip(.80 + 5 * (L - .022), .62, 1.12)
    painter(sc, m, pale)
    k = len(sc.items); turned(sc, 'copper', [(.01, 6.6), (2, 6.55), (4, 6.3), (6, 5.8), (7.6, 5.1), (8.6, 4.4), (9.1, 3.5), (9.6, 3.3), (10.1, 3.7), (10.9, 4.1), (11.9, 3.9), (12.8, 3.1), (13.3, 1.8), (13.4, -3)], 720, top - .8); move(sc, k, 0, CY)
    words(sc, DAY, 'outfit_600', 27, 0, -112, top + .1, 'copper', 3.6, .3, 1.0)


# ================================================================ 4. flannel
C5 = {'1': [[(.06, .76), (.20, .86), (.35, 1.02)], [(.35, 1.02), (.29, .5), (.23, -.02)]], '2': [[(.05, .74), (.11, .93), (.30, 1.01), (.49, .89), (.47, .66), (.27, .33), (-.02, .01)], [(-.02, .01), (.16, .065), (.36, .0), (.58, .05)]],
      '3': [[(.08, .86), (.23, 1.0), (.43, .93), (.45, .73), (.32, .58), (.17, .535)], [(.17, .535), (.40, .50), (.51, .30), (.40, .07), (.18, -.02), (-.01, .10)]], '6': [[(.50, 1.02), (.26, .82), (.07, .47), (.04, .18), (.19, -.01), (.39, .06), (.49, .28), (.38, .47), (.20, .44), (.06, .27)]],
      '9': [[(.47, .80), (.36, .98), (.17, .96), (.04, .75), (.11, .54), (.29, .52), (.44, .69), (.49, .88)], [(.49, .88), (.45, .52), (.33, .20), (.13, -.03)]], '7': [[(.02, .97), (.26, .985), (.53, 1.0)], [(.53, 1.0), (.32, .5), (.20, -.02)]],
      'W': [[(.04, 1.), (.09, .5), (.16, 0)], [(.16, 0), (.30, .4), (.42, .78)], [(.42, .78), (.46, .4), (.54, 0)], [(.54, 0), (.72, .5), (.88, 1.02)]], 'E': [[(.12, 1.), (.06, .5), (.0, 0)], [(.12, 1.), (.3, 1.), (.50, 1.03)], [(.06, .52), (.2, .52), (.40, .55)], [(0, 0), (.2, -.01), (.44, .03)]], 'D': [[(.12, 1.), (.06, .5), (.0, 0)], [(.02, .99), (.34, .98), (.58, .72), (.54, .32), (.30, .05), (-.06, 0)]], ' ': []}
WIDE = {'1': .44, '2': .62, '3': .56, '6': .54, '9': .54, '7': .54, 'W': .92, 'E': .52, 'D': .66, ' ': .36}


def curve(p, n=26):
    """a smooth pen line through the points (a natural cubic spline)"""
    p = np.array(p, float); t = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T) ** .75)]; h = np.diff(t); m = len(t); A = np.eye(m); B = np.zeros((m, 2))
    for i in range(1, m - 1): A[i, i - 1:i + 2] = h[i - 1], 2 * (h[i - 1] + h[i]), h[i]; B[i] = 6 * ((p[i + 1] - p[i]) / h[i] - (p[i] - p[i - 1]) / h[i - 1])
    M = np.linalg.solve(A, B); q = np.linspace(0, t[-1], n * m); i = np.clip(np.searchsorted(t, q, 'right') - 1, 0, m - 2); u, v, k = (q - t[i])[:, None], (t[i + 1] - q)[:, None], h[i][:, None]
    return (M[i] * v ** 3 + M[i + 1] * u ** 3) / (6 * k) + (p[i] / k - M[i] * k / 6) * v + (p[i + 1] / k - M[i + 1] * k / 6) * u


def chalkmap(step=.4, R=242):
    """how far to the chalk: numbers, strokes, the circle, the date; all by one hand"""
    N = int(2 * R / step) + 1; sd = np.full((N, N), 99.); g = np.random.default_rng(12)
    def line(p, w0, w1, nib=None):
        """a stroke; nib = the chalk is flat, so the line is wide in one way and thin in the other"""
        p = np.asarray(p); m = 6; x0, x1, y0, y1 = p[:, 0].min() - m, p[:, 0].max() + m, p[:, 1].min() - m, p[:, 1].max() + m; j0, j1, i0, i1 = max(0, int((x0 + R) / step)), int((x1 + R) / step) + 1, max(0, int((R - y1) / step)), int((R - y0) / step) + 1; X, Y = np.meshgrid(np.arange(j0, j1) * step - R, R - np.arange(i0, i1) * step); d = np.full(X.shape, 99.)
        for a, b in zip(p[:-1], p[1:]):
            e = b - a; L = np.hypot(*e) + 1e-9; w = w0 + (w1 - w0) * abs(math.sin(math.atan2(e[1], e[0]) - nib)) if nib is not None else w0; t = np.clip(((X - a[0]) * e[0] + (Y - a[1]) * e[1]) / L ** 2, 0, 1); d = np.minimum(d, np.hypot(X - a[0] - e[0] * t, Y - a[1] - e[1] * t) - w / 2)
        sd[i0:i1, j0:j1] = np.minimum(sd[i0:i1, j0:j1], d)
    def write(s, x, y, h, w0, w1, gap=.10):
        W = sum(WIDE[c] + gap for c in s) - gap; u = x - W * h / 2
        for c in s: [line(np.array([u, y - h / 2]) + (lambda c_: c_ + np.c_[.13 * (c_[:, 1] - .5), 0 * c_[:, 1]])(curve(p)) * h, w0, w1, math.radians(38)) for p in C5[c]]; u += (WIDE[c] + gap) * h
    [write(q, x, y, 38, .95, 3.5, .05) for q, x, y in (('12', 0, 156), ('3', 160, 0), ('6', 0, -156), ('9', -160, 0))]; write(DAY, 0, -86, 16.5, 1.1, 2.2, .24)
    for a in range(12): t = np.linspace(0, 1, 12); r = 196 + 28 * t + g.normal(0, .8); q = np.radians(a * 30 + g.normal(0, .16) + .05 * np.sin(3 * t)); p = np.stack([r * np.sin(q), r * np.cos(q)], 1); [line(p[i:i + 2], 2.7 + 1.5 * i / 10, 0) for i in range(11)]
    X, Y = np.meshgrid(np.arange(N) * step - R, R - np.arange(N) * step); a = np.arctan2(X, Y); ring = np.abs(np.hypot(X, Y) - 189.5 - .35 * np.sin(3 * a + 1) - .25 * np.sin(7 * a)) - .38
    return sd, ring


def flannel(sc, _=0):
    """soft grey flannel, marked with tailor's chalk; a pin with a red glass head counts the seconds"""
    f = fume(110, 248, .50); g = np.random.default_rng(9)
    top = weave(sc, twill, lambda i: 0 * i, lambda j: 0 * j + 1, ['#666970', '#7c7f86'], p=2.1, fibres=6, twist=4, melange=.22, slub=.10, seed=24, dome=5, R=237, tone=f)
    nap(sc, 300000, ['#83868d', '#96999f', '#6f727a', '#afb2b8'], top - .7, (4, 10), .07, -1.2, .75, .6, f, share=[.42, .30, .20, .08], win=900, spot=.02, drift=.10)
    sd, ring = chalkmap(); body = np.maximum(np.clip(.5 - sd / 1.1, 0, 1), .62 * np.clip(.5 - ring / 1.1, 0, 1)); a1, a2 = field(g, 520, 2.2), field(g, 520, 11); den = sampler(body, .4)
    painter(sc, lambda x, y, z: np.clip(den(x, y) * (1.0 + .34 * a1(x, y) + .14 * a2(x, y)), 0, .96), lambda c: lin('#fffcf3') * np.clip(.80 + 1.6 * c.mean(1, keepdims=True), .7, 1.05))
    n = 1500000; x, y = g.uniform(-230, 230, n), g.uniform(-230, 230, n); p = den(x, y) * .50 + .05 * sampler(np.exp(-np.clip(sd, 0, 20) / 1.6), .4)(x, y) * (sampler(sd, .4)(x, y) < 6); on = g.random(n) < p * np.clip(.75 + .4 * a1(x, y), .1, 1.4); x, y = x[on], y[on]; n = len(x); q = g.uniform(0, 6.28, n); L = g.uniform(.15, .5, n); z = top - .1 + g.uniform(-.4, .55, n) - 5 * (x * x + y * y) / 240 ** 2
    P = np.stack([np.stack([x - L * np.cos(q), y - L * np.sin(q), z], 1), np.stack([x + L * np.cos(q), y + L * np.sin(q), z], 1)], 1); C = np.repeat((lin('#fbf8ef') * np.exp(g.normal(-.06, .06, (n, 1))))[:, None], 2, 1); sc.add('curves', ['fuzz'], n=np.full(n, 2, np.int32), P=P.reshape(-1, 3).astype(np.float32), r=np.repeat(g.uniform(.10, .24, n), 2).astype(np.float32), c=np.concatenate([C, np.ones((n, 2, 1))], -1).reshape(-1, 4).astype(np.float32))
    top += .4; rim(sc, 'white', top); hand(sc, HD, alpha(104, 13, 24), 'white', top + 8, step=.09); hand(sc, MD(), alpha(166, 10.5, 28), 'white', top + 13, step=.09); cap(sc, 5.6, 'white', top + 15)
    k = len(sc.items); X, Y = grid((-3, -52, 3, 186), .1); t = np.clip((Y + 50) / 234, 0, 1); relief(sc, 'white', np.maximum(np.abs(X) - .95 * np.clip((1 - t) * 7, 0.02, 1), np.maximum(-50 - Y, Y - 184)), X, Y, soft(.95, 1.1), top + 20, deep=1.); spin(sc, k, SD); ball(sc, 'glass', 6.6, *at(SD + 180, 52), top + 20, 96); sc.items[-1]['quiet'] = True; cap(sc, 2.6, 'white', top + 18.6)


HD, SD = sm.HD, sm.SD; NOW = [sm.MD]; MD = lambda: NOW[0]
FILM = ['0915', '1008', '1130', '1245', '1420', '1634', '1856', '2107']
EXPOSURE = dict(linen=.62, corduroy=.38, denim=.38, flannel=.36)
if __name__ == '__main__':
    name, out = sys.argv[1:3]; name, _, k = name.partition('.'); sc = Scene(); more = {}; film = k[:1] == 'f'
    if film: i = int(k[1:]); k = FILM[i] if name == 'denim' else str(2 * i + (name != 'flannel') * 2)   # f00, f01 ...: the pictures of a short film
    if name == 'linen': s = int(k or 36); NOW[0] = 48 + s / 10; linen(sc, s)
    elif name == 'corduroy': corduroy(sc, float(k) if k else 8.6)
    elif name == 'denim': denim(sc, k or '1008'); more = dict(swing=45 * i + 1 if film else {'0630': -48, '1245': 132}.get(k, 42), bring=.62) if k else {}
    else:
        if k: SD = int(k) * 6
        flannel(sc)
    sc.save(out, back=sc.mats.get('back', '#050506'), exposure=EXPOSURE[name], stuff=STUFF, **more); print('##', name, k, len(sc.items), 'parts,', sum(v.nbytes for v in sc.a.values()) // 2 ** 20, 'MB', flush=True)
