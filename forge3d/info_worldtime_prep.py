"""the earth for WORLD TIME, seen from above the north pole, as cell enamel: colours, the hollow of each cell, gold wires, the shade of the night.   python info_worldtime_prep.py <look> <folder>
Outlines: Natural Earth (public domain). India (82.5 east) is on top, east goes to the left."""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
from skimage import measure
look, out = int(sys.argv[1]), sys.argv[2]; os.makedirs(out, exist_ok=True); HERE = os.path.dirname(os.path.abspath(__file__)); N, F = 1800, 252.; RM, LOW = 121., -32.; S = N / F
hexa = lambda s: np.array([int(s[i:i + 2], 16) / 255 for i in (1, 3, 5)])
def fbm(beta, seed, n=N): f = np.fft.rfft2(np.random.default_rng(seed).standard_normal((n, n))); y, x = np.fft.fftfreq(n)[:, None], np.fft.rfftfreq(n)[None]; q = np.hypot(x, y); q[0, 0] = 1; g = q ** (-beta / 2); g[0, 0] = 0; a = np.fft.irfft2(f * g, (n, n)); return np.clip(.5 + a / a.std() * .2, 0, 1)
K = 12; im = Image.new('L', (360 * K, 180 * K), 0); d = ImageDraw.Draw(im); g = json.load(open(os.path.join(HERE, 'info_b3_land.json'))); q = lambda P: [((a + 180) * K, (90 - b) * K) for a, b in P]
for P in g['land']: d.polygon(q(P), fill=255)
for P in g['lakes']: d.polygon(q(P), fill=0)
E = np.asarray(im, np.float32) / 255; y, x = np.mgrid[:N, :N]; X, Y = (x + .5) / S - F / 2, F / 2 - (y + .5) / S; r = np.hypot(X, Y); th = np.degrees(np.arctan2(X, Y)); lat = 90 - r / RM * (90 - LOW); lon = (82.5 - th + 180) % 360 - 180
m = nd.map_coordinates(E, [(90 - np.clip(lat, -89, 90)) * K, (lon + 180) * K % (360 * K - 1)], order=1); m = nd.gaussian_filter(m, .62 * S) ; land = m > .47
lab, n = nd.label(land); size = np.bincount(lab.ravel()); land &= size[lab] > 8 * S * S; lab, n = nd.label(~land); size = np.bincount(lab.ravel()); land |= size[lab] < 9 * S * S
# which colour a land has: anchors all over the world
DRY = [(45, 24, 1.), (55, 21, 1.), (52, 31, .9), (65, 29, .9), (72, 27, .8), (25, 25, 1.), (5, 23, 1.), (-8, 22, 1.), (15, 15, .8), (83, 40, 1.), (105, 43, .95), (60, 42, .95), (70, 47, .75), (46, 6, .8), (78, 17, .45), (80, 26, .35), (90, 25, 0.), (100, 18, 0.), (112, 26, .05), (115, 36, .35), (125, 47, .1), (110, 0, 0.), (135, -24, 1.), (122, -27, 1.), (146, -30, .6), (148, -22, .4), (20, 0, 0.), (32, -5, .3), (22, -24, .95), (30, 50, .15), (10, 48, .1), (-4, 40, .5), (60, 57, .05), (100, 60, .05), (140, 62, .1), (-112, 35, .98), (-105, 28, .9), (-110, 43, .7), (-100, 42, .5), (-88, 40, .12), (-80, 33, .05), (-100, 55, .08), (-125, 55, .05), (-75, 50, .05), (-90, 17, .1), (-60, -5, 0.), (-70, 5, .05), (-45, -10, .4), (-55, -18, .3), (-70, -24, 1.), (-60, -30, .5), (-150, 65, .1)]
u, v = np.radians(lon), np.radians(lat); V = np.stack([np.cos(v) * np.cos(u), np.cos(v) * np.sin(u), np.sin(v)], -1)[::6, ::6]; num = den = 0.
for a, b, w in DRY: a, b = np.radians(a), np.radians(b); c = V @ np.array([np.cos(b) * np.cos(a), np.cos(b) * np.sin(a), np.sin(b)]); q = 1 / (np.arccos(np.clip(c, -1, 1)) ** 2 + .008) ** 2; num, den = num + w * q, den + q
dry = np.asarray(Image.fromarray((num / den).astype(np.float32)).resize((N, N), Image.BICUBIC)); ice = ((lat > 60) & (lon > -58) & (lon < -18) & (lat > 60)) | (lat > 74.5) | ((lat > 69.5) & (lon > -125) & (lon < -60)); sand, pale = dry > .62, (dry > .30) & (dry <= .62); kind = np.where(~land, 0, np.where(ice, 4, np.where(sand, 3, np.where(pale, 2, 1))))
for i in (1, 2, 3, 4):      # no crumbs: a small cell takes the colour round it
    lab, n = nd.label(kind == i); size = np.bincount(lab.ravel()); bad = (size[lab] < 34 * S * S) & (kind == i)
    if bad.any(): ok = land & ~bad; idx = nd.distance_transform_edt(~ok, return_distances=False, return_indices=True); kind[bad] = kind[idx[0][bad], idx[1][bad]]
sea = nd.distance_transform_edt(~land) / S; smooth = nd.gaussian_filter(sea, 1.1 * S); wires = []
def add(f, lev, rad, short, k=.14, z=0.):
    for c in measure.find_contours(f, lev):
        if len(c) < 6: continue
        P = np.stack([(c[:, 1] + .5) / S - F / 2, F / 2 - (c[:, 0] + .5) / S], -1); closed = np.hypot(*(P[0] - P[-1])) < .5; L = np.hypot(*np.diff(P, axis=0).T); t = np.r_[0, np.cumsum(L)]
        if t[-1] < short: continue
        q = np.linspace(0, t[-1], max(6, int(t[-1] / .9))); P = np.stack([np.interp(q, t, P[:, i]) for i in (0, 1)], -1); P = nd.gaussian_filter1d(P, .9, axis=0, mode='wrap' if closed else 'nearest'); R = np.hypot(*P.T); cut = R < RM - .6
        for s, e in [(a[0], a[-1] + 1) for a in np.split(np.arange(len(P)), np.where(np.diff(cut.astype(int)) != 0)[0] + 1) if cut[a[0]] and len(a) > 5]: wires.append((P[s:e], rad))
add(nd.gaussian_filter(land.astype(float), .35 * S), .5, .78, 8); base = kind.copy(); base[~land] = 0
for i in (2, 3, 4):
    f = nd.gaussian_filter((kind == i).astype(float), .8 * S)
    f = np.where(nd.binary_erosion(land, iterations=int(.9 * S)), f, np.nan); add(f, .5, .55, 6)
kind = np.where(land, np.argmax(np.stack([nd.gaussian_filter((kind == i).astype(float), .8 * S) for i in (1, 2, 3, 4)]), 0) + 1, 0)
for lev, rad in ((4.2, .34), (8.6, .30), (14., .26)): add(np.where(sea > 1, smooth, 0), lev, rad, 16)
A, B, C = fbm(2.8, 1), fbm(1.8, 2), fbm(3.2, 3); PAL = [[('#07256b', '#1c63b8'), ('#0f6b4c', '#2fa36f'), ('#7fa53f', '#b5cc62'), ('#c98a35', '#efc877'), ('#dfe7ea', '#ffffff')], [('#0c5b66', '#33b0ae'), ('#7a2f3f', '#b9566a'), ('#c96f4a', '#eba37c'), ('#e2b95e', '#f7dc97'), ('#e9e4da', '#ffffff')], [('#101218', '#2c313d'), ('#2f4a42', '#58786c'), ('#77806a', '#a3ab91'), ('#a98d63', '#d3bb92'), ('#dcdcdc', '#ffffff')], [('#1b1464', '#4a49c4'), ('#157a7a', '#35b9b0'), ('#5fb05a', '#a2d886'), ('#e07a4d', '#ffb98a'), ('#f2e4ee', '#ffffff')]][look]
c = np.zeros((N, N, 3)); D = np.zeros((N, N))
for i, (a, b) in enumerate(PAL):
    k = kind == i
    if i: e = np.minimum(nd.distance_transform_edt(k) / S, 6)
    else: e = np.minimum(sea, 24)
    t = (np.clip(1 - e / 20, 0, 1) ** 1.6 * .95 if i == 0 else np.clip(e / 5, 0, 1) * .8) + (A - .5) * .55 + (B - .5) * .22; t = np.clip(t, 0, 1)[..., None]; c = np.where(k[..., None], hexa(a) * (1 - t) + hexa(b) * t, c); D = np.where(k, e, D)
bub = nd.gaussian_filter((np.random.default_rng(3).random((N, N)) > .99972).astype(float), .10 * S); c = c + (bub / bub.max())[..., None] * .16; Image.fromarray((c.clip(0, 1) * 255).astype(np.uint8)).save(os.path.join(out, 'map.png'))
W = np.ones((N, N), bool); im = Image.new('L', (N, N), 255); d = ImageDraw.Draw(im)
for P, rad in wires: d.line([((a + F / 2) * S, (F / 2 - b) * S) for a, b in P], fill=0, width=max(1, int(rad * 2 * S)))
w = nd.distance_transform_edt(np.asarray(im) > 127) / S; h = np.exp(-w / 1.5) * .75 + .25 * C; Image.fromarray((h / h.max() * 255).astype(np.uint8)).save(os.path.join(out, 'hollow.png'))
np.savez_compressed(os.path.join(out, 'wires.npz'), P=np.concatenate([p for p, _ in wires]).astype(np.float32), n=[len(p) for p, _ in wires], r=[q for _, q in wires]); print(len(wires), 'wires', sum(len(p) for p, _ in wires), 'points')
sl, sd = np.radians(82.5 + (12 - 10.143) * 15), np.radians(23.4); e = np.sin(v) * np.sin(sd) + np.cos(v) * np.cos(sd) * np.cos(u - sl); k = np.clip((.07 - e) / .26, 0, 1); k = k * k * (3 - 2 * k) * .43 * (r < RM); q = np.zeros((N, N, 4)); q[..., :3] = hexa('#0d2670'); q[..., 3] = k; Image.fromarray((q * 255).astype(np.uint8)).save(os.path.join(out, 'night.png'))
t = np.zeros((N, N))
for a, b, w_ in json.load(open(os.path.join(HERE, 'info_b3_towns.json'))):
    R_, A_ = (90 - b) / (90 - LOW) * RM, np.radians(82.5 - a)
    if R_ < RM - 2: t[int((F / 2 - R_ * np.cos(A_)) * S), int((F / 2 + R_ * np.sin(A_)) * S)] += w_
t = (nd.gaussian_filter(t, .30 * S) * 2 * np.pi * (.30 * S) ** 2 * 1.5 + nd.gaussian_filter(t, 1.3 * S) * 2 * np.pi * (1.3 * S) ** 2 * .13).clip(0, 1) * np.clip(k / .30, 0, 1); q[..., :3] = hexa('#ffcf7a'); q[..., 3] = t; Image.fromarray((q * 255).astype(np.uint8)).save(os.path.join(out, 'towns.png'))
