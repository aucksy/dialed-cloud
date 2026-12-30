"""cloth5c_faces.py <face>[.<moment>] <out.npz>: two cloth faces, drawn again (30 Dec 2026).
denim[.<hhmm>]: raw indigo that is worn during the day.  flannel[.<hhmm>[t|s|p]]: grey flannel over a wine silk lining; t = the wrist is turned, s = with a chalk stripe, p = no pattern in the silk.  .fNN = the pictures of the film.
480 wide, y goes UP, z comes to the eye. suit_draw.py takes the picture."""
import math, sys
import numpy as np
import suit_make as sm
from suit_make import Scene, lin, weave, twill, fume, baton, cap, turned, window, words, relief, grid, disc, soft, spin, poly, at, ball, rbox
from cloth4_faces import nap, move
from cloth5a_faces import STUFF as OLD, rope, threads
from cloth5b_faces import noise, ease

DAY = 'WED 17'
STUFF = dict(OLD, white=dict(base='#e2e1df', metal=1, rough=.09), white_satin=dict(base='#e6e3de', metal=1, rough=.34), ruby=dict(base='#7d0a22', rough=.12, coat=1.), dark=dict(base='#1c1b1e', rough=.95), copper=dict(base='#f0a27a', metal=1, rough=.13), copper_satin=dict(base='#ffbd98', metal=1, rough=.36))


def rim(sc, m, z, deep=6): turned(sc, m, [(233.2, z - deep), (233.2, z + 1.2), (234.7, z + 3), (237.6, z + 3), (239.8, z)])


def pointer(sc, a, L, w, tail, mat, z, tip=.9, narrow=1., slope=.8, high=1.7, ridge=0., inlay=None, step=.09):
    """a slim cut hand: sloped sides, a flat brushed top; then a fine ridge or a line of enamel along the middle"""
    X, Y = grid((-w / 2 - 2, -tail - 2, w / 2 + 2, L + 2), step); b = w / 2 * narrow; sd = poly(X, Y, [(0, L), (w / 2 * tip, L - w * .95), (b, -tail), (-b, -tail), (-w / 2 * tip, L - w * .95)]); H = -.028 * L * (Y / L - .42) ** 2; k = len(sc.items)
    f = lambda d: 1.1 + np.minimum(d * slope, high)
    f.crease = high / slope; relief(sc, mat, sd, X, Y, f, z, deep=2.2, top=mat + '_satin', H=H)
    if ridge: relief(sc, mat, np.maximum(np.abs(X) - ridge, sd + high / slope + .3), X, Y, lambda d: np.minimum(d, ridge) * .85, z + 1.1 + high, deep=.6, H=H)
    if inlay: relief(sc, inlay[0], np.maximum(np.abs(X) - inlay[1], np.maximum(sd + high / slope + .55, inlay[2] - Y)), X, Y, soft(1.2, .45), z + 1.1 + high, deep=.6, H=H)
    spin(sc, k, a)


# ================================================================ denim
OLDER = ['#0d1433', '#223a78', '#476aa6', '#83a3cc', '#c0d3e8']; AT = [0, .25, .50, .75, 1.]
RS, NS = 217, 92                                                                 # the seam: its middle, its stitches


def denim(sc, minute=608, face=None):
    """deep raw indigo at midnight; during the day it is worn pale, first where the cloth is high. Copper hands, copper rivets, a double row of copper thread"""
    age = np.interp(minute, [0, 10, 1430, 1440], [.5, 0., 1., .5]) if face is None else np.interp(minute, [0, 10, 1335, 1440], [0, 0, .933, 0]); rnd = np.random.default_rng(8).integers(0, 3, 2000); g = np.random.default_rng(6); hx, hy = 91, -91
    top = weave(sc, lambda i, j: (i - j) % 4 != 0, lambda i: rnd[i % 2000], lambda j: 0 * j + 3, ['#202020', '#1a1a1a', '#262626', '#a8a8a8'], p=2.15, q=1.95, fibres=6, twist=3.6, slub=.20, wander=.10, melange=.15, seed=22, fuzz=9000, fuzz_len=(3, 8), fuzz_r=.06, dome=4, back='#070b18', ds=.8, wins=[(hx, hy, 62, 23)])
    studs = [at(q * 90, 188) for q in range(4)]; n1, n2, n3, streak = noise(5, 46, 46), noise(6, 13, 13), noise(7, 3.2, 3.2), noise(9, 90, 1.6); tone = fume(140, 246, .50)
    def seam(x, y): r = np.hypot(x, y); a = np.arctan2(x, y); return np.exp(-((r - RS) / 7.5) ** 4), np.cos(NS * a + .20 * (r - RS) + .9 * n2(x, y))
    for it in sc.items:
        if it['kind'] != 'curves': continue
        P, C = sc.a[it['key'] + 'P'], sc.a[it['key'] + 'c']; x, y, z = P.T.copy(); r = np.hypot(x, y); h = np.clip((z - top + 4 * (r / 240) ** 2 + 1.1) / 1.3, -1.2, 1.2); win, puck = seam(x, y); near = np.min([np.hypot(x - a, y - b) for a, b in studs], 0)
        s = .92 - .50 * ease((r - 60) / 165) + .045 * n1(x, y) + .012 * n2(x, y) + .040 * streak(x, y) + win * (.08 + .30 * puck) + .38 * np.exp(-((near - 13) / 3.) ** 2)
        lost = np.clip(age * np.clip(s, .12, 1.3) * (.84 + .24 * h) + age * .05 * n3(x, y), 0, 1); L = C[:, :3].mean(1); weft = ease((L - .045) / .12)[:, None]; rel = np.where(weft[:, 0] > .5, L / .39, L / .0144)[:, None] ** .8
        dye = np.stack([np.interp(lost, AT, [lin(c)[k] for c in OLDER]) for k in range(3)], 1); core = lin('#8494b4') * (1 - lost[:, None]) + lin('#f4f7fb') * lost[:, None]
        C[:, :3] = (dye * (1 - weft) + core * weft) * np.clip(rel, .5, 1.7) * (tone(x, y) * (1 - .30 * win * np.clip(-puck, 0, 1)) * (1 - .45 * np.exp(-((near - 9.3) / 1.6) ** 2)))[:, None]
        P[:, 2] += (win * (.9 * puck + .8) - 1.5 * np.exp(-((near - 9.5) / 2.6) ** 2)).astype(np.float32)
    top -= .2; out = []
    for r0 in (RS - 5.2, RS + 5.2):                                               # two rows, side by side; each stitch goes down into the cloth at its ends
        for k in range(NS):
            t = np.linspace(-1, 1, 26); a = 2 * np.pi * (k + .5 + .41 * t) / NS + g.normal(0, .0008); zz = top - 4 * (r0 / 240) ** 2 + .7 + 2.3 * np.sqrt(np.clip(1 - np.abs(t) ** 3.2, 0, 1)) - 1.6 * np.abs(t) ** 6; r = r0 + g.normal(0, .12); out += rope(np.stack([r * np.sin(a), r * np.cos(a), zz], 1), 1.32, lin('#c96f34') * g.uniform(.9, 1.12), 8, 3.4, g, .10)
    threads(sc, 'silk', out); rim(sc, 'copper', top)
    for q in range(12):
        if q % 3: baton(sc, q * 30, 175, 200, 4.2, 'copper', top + .3, .62, step=.15)
        else:
            k = len(sc.items); turned(sc, 'copper', [(a * .70, b * .66) for a, b in [(.01, 6.6), (2, 6.55), (4, 6.3), (6, 5.8), (7.6, 5.1), (8.6, 4.4), (9.1, 3.3), (9.6, 3.0), (10.1, 3.6), (10.9, 4.1), (11.9, 3.9), (12.8, 3.1), (13.3, 1.8), (13.4, -3)]], 720, top - 1.6); move(sc, k, *at(q * 30, 188))
    window(sc, DAY, hx, hy, 62, 23, top - .9, 'copper', '#0a1028', '#ffd9c0', 14.5, b=1.7)
    hd = minute / 2 % 360; md = minute * 6 % 360 + 3.6 if face is None else face
    pointer(sc, hd, 106, 12., 25, 'copper', top + 8, .86, .66, .9, 1.9, ridge=.9); pointer(sc, md, 165, 9.8, 31, 'copper', top + 13, .84, .70, .9, 1.7, ridge=.8); sm.seconds(sc, sm.SD, 180, 44, 'copper', top + 18, 1.35); cap(sc, 6., 'copper', top + 19)


# ================================================================ flannel
RF, SLOT = 214, (0, 90, 71, 25, 8.)
WINE = ['#1f0107', '#6d0820', '#f2808c']


def flower(x, y, p=15.):
    """a small woven figure on a diamond net: (four petals, the dot in their middle)"""
    u, v = x / p, y / p; k = np.round(v); u = u - .5 * (k % 2); dx, dy = (u - np.round(u)) * p, (v - k) * p; r = np.hypot(dx, dy); a = np.arctan2(dy, dx); petal = np.clip(1.5 - np.abs(r - 3.4) / 1.0, 0, 1) * np.clip(np.abs(np.cos(2 * a)) * 3.2 - 1.5, 0, 1); return petal, np.clip(1.9 - r / .62, 0, 1)


def flannel(sc, hd, md, wrist=0., stripe=False, pattern=True):
    """a round grey flannel lies a little off the middle on a wine silk: the silk shows most at the hour; the wrist slides it a little more"""
    g = np.random.default_rng(9); sx, sy, sw, sh, sr = SLOT; box = lambda x, y: rbox(x, y, sw, sh, sx, sy, sr); off = 13 + 17 * wrist; fold = noise(15, 26, 60); swing = 46 * wrist
    def sheet(x, y): a = np.degrees(np.arctan2(x, y)); lobe = lambda c, w: np.exp(-(((a - c - swing + 180) % 360 - 180) / w) ** 2); return np.clip(.08 + 1.0 * lobe(292, 24) + .75 * lobe(116, 22) + .34 * lobe(22, 13) + .36 * lobe(214, 15) + .13 * fold(x + 40 * wrist, y), 0, 1)
    st = weave(sc, lambda i, j: (i + j) * 0 > 1, lambda i: 0 * i, lambda j: 0 * j + 1, ['#ffffff', '#ffffff'], p=1.25, q=.72, fibres=4, twist=600, melange=.05, slub=.02, wander=.02, loose=.04, seed=26, dome=3, mats=('silk',), back='#120106')
    c = [lin(v) for v in WINE]
    for it in sc.items:
        if it['kind'] != 'curves': continue
        P, C = sc.a[it['key'] + 'P'], sc.a[it['key'] + 'c']; x, y = P[:, 0], P[:, 1]; m = (.20 + .74 * sheet(x, y))[:, None]; col = (c[0] * (1 - ease(m * 1.4)) + c[1] * ease(m * 1.4)) * (1 - .62 * ease(m * 1.7 - .75)) + c[2] * .62 * ease(m * 1.7 - .75)
        if pattern: petal, dot = (v[:, None] for v in flower(x, y)); col = col * (1 - .8 * petal) + (col * 1.5 + c[1] * .8) * .8 * petal; col = col * (1 - dot) + lin('#f2c880') * (.6 + .7 * m) * dot
        C[:, :3] = C[:, :3] ** .1 * (col * np.where(box(x - at(hd, -off)[0], y - at(hd, -off)[1]) < 3, .42, 1.)[:, None]).astype(np.float32)
    k0 = len(sc.items); soft_, cloud = noise(61, 26, 40), noise(66, 15, 34); f = lambda x, y: fume(90, 226, .58)(x, y) * (1 + .07 * np.sin(2 * np.pi * (.80 * x - .60 * y + 1.1 * soft_(y, x)) / 5.6)) * (1 + .26 * np.exp(-((x + 58) ** 2 + (y - 66) ** 2) / 92 ** 2)) * np.exp(.05 * soft_(x, y) + .035 * cloud(.8 * x - .6 * y, .6 * x + .8 * y))
    ft = weave(sc, twill, lambda i: 0 * i, lambda j: 0 * j + 1, ['#636164', '#7d7a7b'], p=2.0, fibres=6, twist=4, melange=.22, slub=.10, seed=24, dome=2.5, R=RF, tone=f, z=st + 6.4, hole=lambda x, y: box(x, y) < 1.); sc.items.pop()
    X, Y = grid((-RF, -RF, RF, RF), .6); relief(sc, 'dark', np.maximum(disc(X, Y, RF - 1.5), -box(X, Y)), X, Y, lambda d: 0 * d, ft - 4.6, deep=2)
    j = len(sc.items); nap(sc, 430000, ['#8a8688', '#9e9a9a', '#747173', '#c4bfbb'], ft - .75, (4, 9), .064, -1.05, .50, .6, f, share=[.40, .30, .20, .10], win=900, spot=.022, drift=.26, dome=2.5 * (240 / RF) ** 2)
    h = sc.items[j]['key']; P, C, W = sc.a[h + 'P'].reshape(-1, 6, 3), sc.a[h + 'c'].reshape(-1, 6, 4), sc.a[h + 'r'].reshape(-1, 6); ok = ((box(P[..., 0], P[..., 1]) > .8) & (np.hypot(P[..., 0], P[..., 1]) < RF - .6)).all(1)
    sc.a.update({h + 'P': P[ok].reshape(-1, 3), h + 'c': C[ok].reshape(-1, 4), h + 'r': W[ok].ravel(), h + 'n': sc.a[h + 'n'][ok]}); roll = lambda d, w, deep: deep * (1 - np.sqrt(np.clip(1 - np.clip(1 - d / w, 0, 1) ** 2, 0, 1))); rough = noise(77, 5, 1.2)
    for it in sc.items[k0:]:                                                      # the edges are turned in: the cloth rolls down
        if it['kind'] != 'curves': continue
        P, C = sc.a[it['key'] + 'P'], sc.a[it['key'] + 'c']; x, y = P[:, 0].copy(), P[:, 1].copy(); P[:, 2] -= (roll(RF - np.hypot(x, y), 8, 4.2) + roll(box(x, y) - .8, 4, 2.4)).astype(np.float32)
        if stripe: w = (np.clip(1.15 - np.abs(x % 60 - 30), 0, 1) * np.clip(.40 + .20 * rough(x, y), 0, .75))[:, None]; C[:, :3] = C[:, :3] * (1 - w) + lin('#f2ece2') * f(x, y)[:, None] * w
    a = np.linspace(0, 2 * np.pi, 2600); r = RF + .7; threads(sc, 'silk', rope(np.stack([r * np.sin(a), r * np.cos(a), 0 * a + ft - 5.1], 1), 1.75, lin('#86102b'), 12, 2.6, g, .10))      # the silk cord
    q = np.linspace(0, 2 * np.pi, 700); vx, vy = np.cos(q), np.sin(q); path = np.stack([sx + (sw / 2 - sr) * np.sign(vx) + sr * vx, sy + (sh / 2 - sr) * np.sign(vy) + sr * vy], 1); s = np.r_[0, np.cumsum(np.hypot(*np.diff(path, axis=0).T))]; u = np.linspace(0, s[-1], 700); path = np.stack([np.interp(u, s, path[:, i]) for i in (0, 1)], 1)
    threads(sc, 'silk', rope(np.c_[path, 0 * u + ft - 1.7], 1.15, lin('#86102b'), 10, 2.6, g, .10)); out = []
    for k in range(120): t = np.linspace(-1, 1, 12); b = 2 * np.pi * (k + .5) / 120 + t * 1.7 / (RF - 9) + g.normal(0, .001); r = RF - 9 + g.normal(0, .15); out += rope(np.stack([r * np.sin(b), r * np.cos(b), ft - 2.6 + 1.9 * np.sqrt(np.clip(1 - t ** 4, 0, 1))], 1), .62, lin('#a02c44'), 4, 3, g)
    threads(sc, 'silk', out); words(sc, DAY, 'outfit_600', 16, sx, sy, st + 4.4, '#fff3ea', 1.3, .25, .7)
    move(sc, k0, *at(hd, -off)); rim(sc, 'white', ft - .5, 14)
    for q in range(12): baton(sc, q * 30, 184 if q % 3 == 0 else 202, 228, 4.8 if q % 3 == 0 else 3.8, 'white', ft + 1.6, .62, step=.15)
    pointer(sc, hd, 107, 13., 25, 'white', ft + 8, .84, .62, .95, 1.6, inlay=('ruby', 2.3, 18)); pointer(sc, md, 168, 10.6, 31, 'white', ft + 13, .82, .68, .95, 1.5, inlay=('ruby', 1.8, 24)); cap(sc, 6., 'white', ft + 15)
    k = len(sc.items); X, Y = grid((-3, -52, 3, 186), .1); t = np.clip((Y + 50) / 234, 0, 1); relief(sc, 'white', np.maximum(np.abs(X) - .95 * np.clip((1 - t) * 7, 0.02, 1), np.maximum(-50 - Y, Y - 184)), X, Y, soft(.95, 1.1), ft + 20, deep=1.); spin(sc, k, sm.SD); ball(sc, 'glass', 6.2, *at(sm.SD + 180, 52), ft + 20, 96); sc.items[-1]['quiet'] = True; cap(sc, 2.6, 'white', ft + 18.6)


EXPOSURE = dict(denim=.38, flannel=.36)
FILM = dict(denim=96, turn=12, hours=48)
if __name__ == '__main__':
    name, out = sys.argv[1:3]; name, _, k = name.partition('.'); sc = Scene(); film = k[:1] == 'f'; i = int(k[1:]) if film else 0
    if name == 'denim':
        if film: denim(sc, (i + .5) * 1440 / FILM['denim'], 48.)                     # the long hand rests; the short hand goes round twice
        else: denim(sc, int(k[:2]) * 60 + int(k[2:4]) if k else 608)
    else:
        d = k.strip('stp') or '1008'; h, m = (10, 8) if film else (int(d[:-2]), int(d[-2:])); hd, md, t = (h % 12 + m / 60) * 30, m * 6 + 3.6, float('t' in k)
        if film: t = float(ease(i / (FILM['turn'] - 1))) if i < FILM['turn'] else 0.; hd += 360 * max(0, i - FILM['turn']) / FILM['hours']
        flannel(sc, hd, md, t, 's' in k, 'p' not in k)
    sc.save(out, back=sc.mats.get('back', '#050506'), exposure=EXPOSURE[name], stuff=STUFF); print('##', name, k, len(sc.items), 'parts,', sum(v.nbytes for v in sc.a.values()) // 2 ** 20, 'MB', flush=True)
