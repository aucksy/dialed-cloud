"""cloth5b_faces.py <face>[.<moment>] <out.npz>: three cloth faces, one fine cloth and one clever thing each (30 Dec 2026).
tartan.0 .1 .2 = 10:08, 10:35, 11:00 (the middle turns with the minutes).  silk.0 .1 .2 and camel.0 .1 .2 = three positions of the wrist."""
import math, sys
import numpy as np
from scipy import ndimage as nd
import suit_make as sm
from suit_make import Scene, lin, weave, twill, fume, field, baton, hand, seconds, cap, turned, window, words, relief, grid, soft, dauphine, spin, roof, poly, at, rbox, ball
from cloth4_faces import nap, leaf, lance

DAY = 'WED 17'
STUFF = {k + s: dict(base=b, metal=1, rough=r + (.2 if s else 0)) for k, b, r in (('old', '#efca88', .20), ('champ', '#ffe9c4', .11), ('fine', '#f0c987', .08)) for s in ('', '_satin')}
ease = lambda t: (lambda t: t * t * (3 - 2 * t))(np.clip(t, 0, 1))


def rim(sc, m, z): turned(sc, m, [(233.4, z - 6), (233.4, z + 1.2), (234.8, z + 3), (237.6, z + 3), (239.8, z)])


def noise(seed, sy, sx, n=1000):
    """a soft wave over the dial, sy and sx = its size up and across. A function of x, y"""
    a = nd.gaussian_filter(np.random.default_rng(seed).standard_normal((n, n)), (sy, sx), mode='wrap'); a /= a.std(); return lambda x, y: nd.map_coordinates(a, [np.asarray(y) + n / 2, np.asarray(x) + n / 2], order=1, mode='wrap')


# ---------------------------------------------------------------- tartan
# a sett of our own; it does not mirror. 0 slate, 1 heather, 2 plum, 3 gold
SETT = np.array([0] * 46 + [2] * 5 + [0] * 9 + [1] * 44 + [3] + [1] * 8 + [2] * 33); YARN = ['#515f73', '#685c70', '#40344b', '#cdb380']
RC = 148


def tartan(sc, k):
    h, m = (10, 2 * (k - 100)) if k > 99 else ((10, 8.6), (10, 35), (11, 0))[k]; n = len(SETT); a = lambda i: SETT[(i + 12) % n]; b = lambda j: SETT[(j + 83) % n]
    draft = lambda i, j: ((i + j) % 4 < 2) & (b(j) != 3) | (a(i) == 3) & ((i + j) % 4 > 0) | (b(j) == 3) & ((i + j) % 4 == 0) & (a(i) != 3)
    cloth = lambda hole, tilt: weave(sc, draft, a, b, YARN, p=1.7, fibres=6, twist=4, melange=.13, slub=.08, seed=25, fuzz=16000, fuzz_len=(3, 8), fuzz_r=.065, dome=5, tone=fume(150, 250, .50), hole=hole, tilt=tilt, back='#120b18', wins=[(0, -190, 74, 23)])
    top = cloth(lambda x, y: np.hypot(x, y) < RC + 1.4, 0); cloth(lambda x, y: np.hypot(x, y) > RC - 1.4, -m * 6)
    rim(sc, 'old', top); z = top - 5 * (RC / 240) ** 2; turned(sc, 'old', [(RC - 1.7, z - 5), (RC - 1.6, z + .8), (RC - .9, z + 1.9), (RC + .9, z + 1.9), (RC + 1.6, z + .8), (RC + 1.7, z - 5)])
    i = len(sc.items); X, Y = grid((-9, RC - 11, 9, RC + 11), .15); relief(sc, 'old', poly(X, Y, [(0, RC + 9), (5.4, RC), (0, RC - 9), (-5.4, RC)]), X, Y, roof(.75, 99, 1), z + 1.2, deep=4); spin(sc, i, m * 6)
    for q in range(12):
        if q != 6: baton(sc, q * 30, 184 if q % 3 == 0 else 194, 218, 5.2 if q % 3 == 0 else 4.2, 'old', top + .4, .62)
    window(sc, DAY, 0, -190, 74, 23, top - 1.6, 'old', '#1c1024', '#f6e2b8', 16.5, b=1.7)
    hand(sc, (h + m / 60) * 30, lance(94, 13, 24), 'old', top + 7, step=.13); hand(sc, m * 6, lance(132, 10.5, 28), 'old', top + 12, step=.13); cap(sc, 5.8, 'old', top + 14)


# ---------------------------------------------------------------- silk
def water(shift):
    """watered silk: two sheets of ribs, one a little bent. Where the ribs lie on each other the silk is bright. 0..1"""
    n1, n2, n3, w = noise(5, 36, 130), noise(8, 13, 70), noise(12, 50, 60), noise(3, 40, 80)
    def f(x, y):
        x = x + 58 * shift; y2 = y + 7 * w(x, y); d = .95 * n1(x, y2) + .24 * n2(x, y2) + .011 * y2; r = np.round(y / 1.15).astype(int); jig = np.random.default_rng(1).normal(0, .032, 600)[r % 600]
        c = .5 + .5 * np.cos(2 * np.pi * (d + shift + jig)); amp = .72 + .28 * np.tanh(n3(x, y)); return np.clip(c ** 1.25 * amp + .10 * (.5 + .5 * np.cos(6 * np.pi * (d + shift))), 0, 1)
    return f


SILK = ['#04382f', '#0c8a6e', '#a4ecca']


def silk_colour(m, x, y):
    c = [lin(v) for v in SILK]; m = m[..., None]; return (c[0] * (1 - ease(m * 1.5)) + c[1] * ease(m * 1.5)) * (1 - ease(m * 1.6 - .75) * .62) + c[2] * ease(m * 1.6 - .75) * .62


def silk(sc, k):
    f = water(1.25 * ease((k - 100) / 19) if k > 99 else (0, .5, 1.25)[k]); top = weave(sc, lambda i, j: (i + j) * 0 > 1, lambda i: 0 * i, lambda j: 0 * j + 1, ['#ffffff', '#ffffff'], p=1.9, q=1.15, fibres=4, twist=600, melange=.02, slub=.02, wander=.02, loose=.04, seed=26, dome=5, mats=('silk',), back='#021712', wins=[(176, 0, 62, 23)])
    g = fume(130, 250, .45)
    for it in sc.items:
        if it['kind'] == 'curves': P, C = sc.a[it['key'] + 'P'], sc.a[it['key'] + 'c']; x, y = P[:, 0], P[:, 1]; C[:, :3] *= (silk_colour(f(x, y), x, y) * g(x, y)[:, None]).astype(np.float32)
    rim(sc, 'fine', top)
    for q in range(12):
        if q != 3: baton(sc, q * 30, 142 if q % 3 == 0 else 200, 220, 4.6 if q % 3 == 0 else 3.6, 'fine', top + .8, .62, taper=.45 if q % 3 == 0 else 1)
    window(sc, DAY, 176, 0, 62, 23, top, 'fine', '#03201a', '#f8e4b6', 14.5, b=1.7)
    hand(sc, sm.HD, dauphine(108, 13.5, 26), 'fine', top + 8, step=.13); hand(sc, sm.MD, dauphine(172, 11, 30), 'fine', top + 13, step=.13); seconds(sc, sm.SD, 180, 44, 'fine', top + 18, 1.0); cap(sc, 5.6, 'fine', top + 19)


# ---------------------------------------------------------------- camel
R0, R1 = 189, 234


def horn(k, n=2400, R=240, bars=True):
    """tortoiseshell: (its colours, the light inside it). Three sheets of clouds, the deep ones soft"""
    v = (np.arange(n) + .5) / n * 2 * R - R; X, Y = np.meshgrid(v, -v); r = np.hypot(X, Y); w1, w2 = noise(31, 16, 16), noise(32, 16, 16); x, y = X + 12 * w1(X, Y), Y + 12 * w2(X, Y)
    deep = ease((noise(41, 20, 20)(x, y) + 1.0) / 2.2); mid = ease((noise(42, 11, 11)(x, y) - .0) / 1.5); fine = ease((noise(43, 4.5, 4.5)(x + 5 * w2(Y, X), y) - .7) / 1.1); grain = noise(44, 1.2, 6)(X, Y)
    dark = 1 - (1 - .82 * deep) * (1 - .84 * mid) * (1 - .5 * fine); c = [lin(h) for h in ('#a85d1a', '#5e2508', '#1a0803')]; t = dark[..., None]; col = np.where(t < .5, c[0] * (1 - 2 * t) + c[1] * 2 * t, c[1] * (2 - 2 * t) + c[2] * (2 * t - 1)) * (1 + .05 * grain[..., None])
    u = (r - R0) / (R1 - R0); edge = .45 + .55 * ease(u / .16) * ease((1 - u) / .16); a = np.degrees(np.arctan2(X, Y)); go = 15 * (k - 100) - 38 if k > 99 else (322, 72, 196)[k]; da = (a - go + 180) % 360 - 180; glow = np.exp(-(da / 34) ** 2) * np.exp(-((u - .52) / .30) ** 2) + .10 * np.exp(-(da / 60) ** 2)
    clear = (1 - dark) ** .8 * .92 + .08; light = np.stack([lin('#ffb24a')] * 1)[0] * (glow * clear)[..., None] * 1.9 + lin('#ff7a1c') * (glow * clear ** .4 * .16)[..., None]
    col = col * (edge * .46)[..., None]
    srgb = lambda a: (np.where(a <= .0031308, a * 12.92, 1.055 * np.clip(a, 1e-9, 1) ** (1 / 2.4) - .055).clip(0, 1) * 255).astype(np.uint8); one = np.full((n, n, 1), 255, np.uint8)
    return np.concatenate([srgb(col), one], -1), np.concatenate([srgb(light.clip(0, 1)), one], -1)


def camel(sc, k):
    soft_ = noise(61, 26, 40); cloud = noise(66, 15, 34); tone = lambda x, y: fume(90, 205, .74)(x, y) * (1 + (.13, .24)[k // 3 % 2 * (k < 99)] * np.sin(2 * np.pi * (.80 * x - .60 * y + 1.1 * soft_(y, x)) / 5.6)) * (1 + .16 * np.exp(-((x + 62) ** 2 + (y - 70) ** 2) / 95 ** 2)) * np.exp(.05 * soft_(x, y) + .085 * cloud(.8 * x - .6 * y, .6 * x + .8 * y)); sc.a['horn'], sc.a['glow'] = horn(k if k > 99 else k % 3); sc.a['hornd'] = np.concatenate([(sc.a['horn'][..., :3] * .62).astype(np.uint8), sc.a['horn'][..., 3:]], -1)
    STUFF['horn'] = dict(print='horn', lit='glow', r=240, power=1.0, rough=.35, coat=1.); STUFF['plate'] = dict(print='hornd', r=240, rough=.35, coat=1.)
    top = weave(sc, twill, lambda i: 0 * i, lambda j: 0 * j + 1, ['#a9743f', '#b5804a'], p=1.6, fibres=6, twist=4, melange=.14, slub=.10, seed=23, dome=4, R=192, tone=tone, back='#3a2614', hole=lambda x, y: rbox(x, y, 82, 26, 0, -98, 13) < 0)
    j = len(sc.items); nap(sc, 620000, ['#cf9a62', '#d8a771', '#c68f56', '#e6c396'], top - .6, (6, 13), .078, -1.05, .20, .7, tone, drift=.24, win=999, spot=.022, share=[.4, .3, .2, .1])
    h = sc.items[j]['key']; P, C, W = sc.a[h + 'P'].reshape(-1, 6, 3), sc.a[h + 'c'].reshape(-1, 6, 4), sc.a[h + 'r'].reshape(-1, 6); ok = ((rbox(P[..., 0], P[..., 1], 82, 26, 0, -98, 13) > .5) & (np.hypot(P[..., 0], P[..., 1]) < R0)).all(1); sc.a.update({h + 'P': P[ok].reshape(-1, 3), h + 'c': C[ok].reshape(-1, 4), h + 'r': W[ok].ravel(), h + 'n': sc.a[h + 'n'][ok]})   # no hair on the date
    q = np.linspace(0, 1, 40); turned(sc, 'horn', [(R0 - 1, top - 6)] + [(R0 + (R1 - R0) * u, top - 1.2 + 4.6 * (1 - abs(2 * u - 1) ** 2.6)) for u in q] + [(R1 + 1, top - 6)])
    turned(sc, 'champ', [(R0 - 2.4, top - 6), (R0 - 2.4, top + .6), (R0 - 1.2, top + 2), (R0 + .6, top + 2), (R0 + 1.6, top + .6), (R0 + 1.6, top - 6)]); rim(sc, 'champ', top)
    for a in range(12): baton(sc, a * 30, 196, 228, 5. if a % 3 == 0 else 3.4, 'champ', top + 2.8, .60)
    window(sc, DAY, 0, -98, 82, 26, top, 'champ', 'plate', '#ffe6bd', 17.5, r=13, b=1.8)
    hand(sc, sm.HD, leaf(108, 14, 25), 'champ', top + 8, step=.13); hand(sc, sm.MD, leaf(170, 11, 30), 'champ', top + 13, step=.13); seconds(sc, sm.SD, 176, 44, 'champ', top + 18, 1.0); cap(sc, 5.8, 'champ', top + 19)


EXPOSURE = dict(tartan=.35, silk=.3, camel=.35)
if __name__ == '__main__': face, out = sys.argv[1:3]; name, _, k = face.partition('.'); sc = Scene(); globals()[name](sc, 100 + int(k[1:]) if k[:1] == 'f' else int(k or 0)); sc.save(out, back=sc.mats.get('back', '#050506'), exposure=EXPOSURE[name], stuff=STUFF); print('##', face, len(sc.items), 'parts,', sum(v.nbytes for v in sc.a.values()) // 2 ** 20, 'MB', flush=True)
