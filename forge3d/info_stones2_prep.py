"""EIGHT STONES, second drawing: three great circles cut the dial into eight stones of four kinds: malachite, cream onyx, pale jade, black onyx.   python info_stones2_prep.py <look> <folder>"""
import json, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from skimage import measure
look, out = int(sys.argv[1]), sys.argv[2]; os.makedirs(out, exist_ok=True); N, K = 1800, 1800 / 480
y, x = np.mgrid[:N, :N].astype(np.float32); x = (x + .5) / K - 240; y = 240 - (y + .5) / K; R0 = 216.
C = lambda a, b, r: np.hypot(x - a, y - b) < r
def thin(P, e):
    """fewer points on the same line"""
    a, b = P[0], P[-1]; v = b - a; q = np.abs(v[0] * (P[:, 1] - a[1]) - v[1] * (P[:, 0] - a[0])) / (np.hypot(*v) + 1e-9); i = int(q.argmax()); return np.array([a, b]) if q[i] < e or len(P) < 3 else np.r_[thin(P[:i + 1], e)[:-1], thin(P[i:], e)]
a_, b_, c_ = C(-62, 60, 171), C(98, -44, 150), C(-40, -148, 141); T = a_ * 1 + b_ * 2 + c_ * 4                 # 0 .. 7: exactly eight kinds of place
KIND = {0: 'ink', 1: 'mal', 2: 'jade', 3: 'cream', 4: 'cream', 5: 'jade', 6: 'mal', 7: 'ink'}; S = {}
for i in range(8):
    d = nd.distance_transform_edt((T == i) & C(0, 0, R0 + 3)) / K; S[str(i)] = []
    for c in measure.find_contours(np.pad(nd.gaussian_filter(d, 1.2), 2), .85):
        c = c[:-1] - 2
        if len(c) > 260: p = np.r_[thin(c[:len(c) // 2 + 1], .12)[:-1], thin(np.r_[c[len(c) // 2:], c[:1]], .12)[:-1]]; S[str(i)].append([(round(float((b + .5) / K - 240), 2), round(float(240 - (a + .5) / K), 2)) for a, b in p])
json.dump(S, open(os.path.join(out, 'shapes.json'), 'w')); print({k: [len(q) for q in v] for k, v in S.items()})

h = lambda s: np.array([int(s[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32)
def fbm(beta, seed, sx=1., sy=1., low=0.): f = np.fft.rfft2(np.random.default_rng(seed).standard_normal((N, N)).astype(np.float32)); v, u = np.fft.fftfreq(N)[:, None] * sy, np.fft.rfftfreq(N)[None] * sx; q = np.hypot(u, v) * N; q[0, 0] = 1; g = np.maximum(q, low) ** (-beta / 2); g[0, 0] = 0; a = np.fft.irfft2(f * g, (N, N)); return (a / a.std()).astype(np.float32)
def ramp(t, P): p, c = zip(*P); c = np.stack([h(q) for q in c]); return np.stack([np.interp(t, p, c[:, i]) for i in range(3)], -1).astype(np.float32)
s1 = lambda a, b, t: np.clip((t - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((t - a) / (b - a), 0, 1))
mix = lambda a, b, k: a + (b - a) * (k[..., None] if np.ndim(k) else k)
one = lambda a: a / a.std(); smooth, mid, fine = fbm(3.4, 1, low=2.), fbm(3., 2, low=5.), fbm(1.4, 3, low=30.); gb = lambda a, r: one(nd.gaussian_filter(a, r, mode='wrap')); soft, soft2, wide, wide2 = gb(smooth, 26), gb(mid, 15), gb(smooth, 60), gb(mid, 42)
MAL = [[(0, '#01251a'), (.2, '#044232'), (.48, '#096347'), (.78, '#17875f'), (1., '#4db78c')], [(0, '#020c34'), (.2, '#08205c'), (.48, '#0f388a'), (.78, '#2458b4'), (1., '#7aa0dc')], [(0, '#3a0716'), (.2, '#641329'), (.48, '#8e2742'), (.78, '#b84c63'), (1., '#e39aa4')], [(0, '#17042a'), (.2, '#341150'), (.48, '#542379'), (.78, '#7f49a9'), (1., '#bb9adb')]][look]
CRM = [[(0, '#c9b083'), (.3, '#dfcda6'), (.62, '#efe3c6'), (1, '#fbf5e4')], [(0, '#c2b699'), (.3, '#dcd4be'), (.62, '#eee9da'), (1, '#fbf9f1')], [(0, '#d2ab8c'), (.3, '#e8cbb0'), (.62, '#f5e3d2'), (1, '#fdf6ee')], [(0, '#bdb3a2'), (.3, '#d6cfc2'), (.62, '#eae5db'), (1, '#f9f7f2')]][look]
JAD = [[(0, '#7f9a7c'), (.4, '#9fb897'), (.75, '#bdd0b1'), (1, '#dbe6cf')], [(0, '#7f9cb8'), (.4, '#a0b9d0'), (.75, '#c2d4e3'), (1, '#e2ecf3')], [(0, '#cf98a0'), (.4, '#e2b4b7'), (.75, '#efcfce'), (1, '#f9e7e3')], [(0, '#a08fb6'), (.4, '#bbadce'), (.75, '#d5cae1'), (1, '#ece5f3')]][look]
A, B2 = np.zeros((N, N, 3), np.float32), np.zeros((N, N, 3), np.float32)
def put(i, a, b): m = T == i; A[m] = a[m]; B2[m] = b[m]

def malachite(seeds, seed, big=1.75):
    """rings that grow round some points, each ring with its own green, and silk that runs across them"""
    wx, wy = x + 11 * wide + 7 * wide2 + 1.2 * soft2, y + 9 * np.roll(wide, 700, 1) + 7 * np.roll(wide2, 500, 0) + 1.2 * np.roll(soft2, 500, 0); Q = np.stack([(np.hypot((wx - a) * sx, (wy - b)) + o) for a, b, sx, o in seeds]); d = -14 * np.log(np.exp(-Q / 14).sum(0)); r = np.random.default_rng(seed); e = np.cumsum(r.choice([1.2, 2., 3.6, 6., 9., 13.], 90, p=[.24, .24, .22, .15, .10, .05]) * big); v = r.uniform(.14, .80, 91); v[::4] *= .2; k = np.searchsorted(e, d); lo = np.r_[0, e][k]; t = np.clip((d - lo) / 1.0, 0, 1); s = v[np.clip(k - 1, 0, 90)] * (1 - t) + v[k] * t; s += .10 * np.clip((d - lo) / 14, 0, 1); g = np.arctan2(*np.gradient(nd.gaussian_filter(d, 9))[::-1])
    s = s + .06 * np.sin(d * 2.3 + .4 * soft2) * (s > .14); silk = np.sin(g * 46 + 5 * soft2) * .5 + np.sin(g * 17 + 3 * soft) * .5; c = ramp(s, MAL); return c * (1 + .07 * silk + .025 * fine)[..., None], c * (1.05 + .95 * np.sin(g * 2 + d * .035))[..., None].clip(.12, 2.1)
put(1, *malachite([(-172, 96, 1, 0), (-40, 214, .9, 6), (10, 40, 1.15, 26)], 5)); put(6, *malachite([(78, -150, .9, 0), (20, -40, 1, 20)], 9))

# cream onyx: soft layers like still water, a few thin amber lines
for i, (ax, ay, o) in ((3, (.42, .91, 0.)), (4, (-.30, .95, 3.))):
    t = (x * ax + y * ay) + 15 * np.roll(soft, 400 + 200 * i, 1) + 4 * np.roll(soft2, 90 * i, 0); lay = .55 + .20 * np.sin(t / 21 + o) + .12 * np.sin(t / 8.3 + 1 + o) + .06 * np.sin(t / 3.1) + .035 * mid; c = ramp(lay, CRM); w = .5 + .5 * np.sin(x / 60 + y / 80 + i)
    for q, wd, k in ((-88, 1.5, .5), (-38, .9, .55), (14, 2.6, .30), (57, 1., .55), (104, 1.7, .4), (-141, 1.2, .5), (-176, 2.2, .35)): c = mix(c, h(CRM[0][1]) * np.array([.86, .72, .52]), (k * .75 * np.exp(-np.abs((t - q) / wd) ** 1.3) * (.35 + .65 * w)))
    put(i, c, ramp(lay * .8 + .3, CRM) * np.array([1.05, .98, .84]))

# pale jade: clouds of milk in green water
for i, r in ((2, 0), (5, 700)): c = ramp(.52 + .17 * np.roll(smooth, r, 1) + .10 * np.roll(mid, r, 0) + .018 * fine, JAD); v = np.exp(-(np.abs(np.roll(soft2, r, 1) + .3 * soft) / .05) ** 1.2) * .16; c = mix(c, h(JAD[3][1]), v); put(i, c, ramp(.75 + .2 * np.roll(mid, 300 + r, 0), JAD))

# black onyx with two milky lines
for i, q in ((0, 206.), (7, -62.)): t = x * .62 + y * .78 + 7 * soft + 1.5 * soft2; c = np.broadcast_to(h(('#0a0f0d', '#080a10', '#10090b', '#0b0c0e')[look]), (N, N, 3)) * (1 + .22 * mid)[..., None]; c = mix(c, h('#d8cfba'), .5 * np.exp(-((t - q) / 1.1) ** 2) + .22 * np.exp(-((t - q - 8) / .6) ** 2) + .10 * np.exp(-((t - q + 8) / 3.5) ** 2)); put(i, c, c * 1.5)
for f, a in (('stones_a', A), ('stones_b', B2)): Image.fromarray((a.clip(0, 1) * 255 + .5).astype(np.uint8)).save(os.path.join(out, f + '.png'))
