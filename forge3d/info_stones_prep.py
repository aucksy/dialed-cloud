"""the eight stones of EIGHT STONES: their outlines and their pictures.   python info_stones_prep.py <look> <folder>"""
import json, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from skimage import measure
look, out = int(sys.argv[1]), sys.argv[2]; os.makedirs(out, exist_ok=True); N, K = 1800, 1800 / 480
y, x = np.mgrid[:N, :N].astype(np.float32); x = (x + .5) / K - 240; y = 240 - (y + .5) / K; R0 = 214.
C = lambda a, b, r: np.hypot(x - a, y - b) < r
NAMES = ['mal', 'mar', 'car', 'tur', 'ros', 'lap', 'tig', 'ony', 'mal2']
L = np.zeros((N, N), int); D, B = C(112, -10, 148), C(-42, -214, 152)
L[(x > -70) & (y > 0)] = 1; L[(y < -8) & (x < -70)] = 4; L[(x > -70) & (y < 94) & (x < 40)] = 7; L[(x > 60) & (y < -10)] = 8; L[D] = 2; L[D & (y < -10)] = 3; L[B] = 5; L[B & (y < -142)] = 6
S = {}
for i, n in enumerate(NAMES):
    d = nd.distance_transform_edt((L == i) & C(0, 0, R0 + 3)) / K; lab, q = nd.label(d > .5); S[n] = []
    for c in measure.find_contours(np.pad(nd.gaussian_filter(d, 1.5), 2), 1.35):
        c = c[:-1] - 2
        if len(c) > 300: p = measure.approximate_polygon(np.r_[c, c[:1]], .22)[:-1]; S[n].append([(round(float((b + .5) / K - 240), 2), round(float(240 - (a + .5) / K), 2)) for a, b in p])
    print(n, [len(q) for q in S[n]])
json.dump(S, open(os.path.join(out, 'shapes.json'), 'w'))

h = lambda s: np.array([int(s[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32)
def fbm(beta, seed, sx=1., sy=1., low=0.): f = np.fft.rfft2(np.random.default_rng(seed).standard_normal((N, N)).astype(np.float32)); v, u = np.fft.fftfreq(N)[:, None] * sy, np.fft.rfftfreq(N)[None] * sx; q = np.hypot(u, v) * N; q[0, 0] = 1; g = np.maximum(q, low) ** (-beta / 2); g[0, 0] = 0; a = np.fft.irfft2(f * g, (N, N)); return (a / a.std()).astype(np.float32)
def ramp(t, P): p, c = zip(*P); c = np.stack([h(q) for q in c]); return np.stack([np.interp(t, p, c[:, i]) for i in range(3)], -1).astype(np.float32)
s1 = lambda a, b, t: np.clip((t - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((t - a) / (b - a), 0, 1))
mix = lambda a, b, k: a + (b - a) * (k[..., None] if np.ndim(k) else k)
smooth, mid, fine = fbm(3.4, 1, low=2.), fbm(3., 2, low=5.), fbm(1.4, 3, low=30.); one = lambda a: a / a.std(); soft, soft2 = one(nd.gaussian_filter(smooth, 26)), one(nd.gaussian_filter(mid, 15))
A, B2 = np.zeros((N, N, 3), np.float32), np.zeros((N, N, 3), np.float32); FX = np.zeros((N, N, 3), np.float32)
def put(i, a, b): m = L == i; A[m] = a[m]; B2[m] = b[m]

def malachite(seeds, seed):
    """rings that grow round some points, each ring with its own green, and silk that runs across them"""
    wx, wy = x + 5 * soft2 + 9 * soft, y + 5 * np.roll(soft2, 500, 0); Q = np.stack([(np.hypot((wx - a) * sx, (wy - b)) + o) for a, b, sx, o in seeds]); d = -9 * np.log(np.exp(-Q / 9).sum(0)); r = np.random.default_rng(seed); e = np.cumsum(r.choice([1.5, 2.2, 3.4, 5.5, 8., 11.], 90, p=[.25, .22, .2, .15, .12, .06])); v = r.uniform(0, 1, 91) ** 1.1; v[::5] *= .12; k = np.searchsorted(e, d); lo = np.r_[0, e][k]; t = np.clip((d - lo) / .8, 0, 1); s = v[np.clip(k - 1, 0, 90)] * (1 - t) + v[k] * t; g = np.arctan2(*np.gradient(nd.gaussian_filter(d, 9))[::-1])
    fib = nd.gaussian_filter1d(np.sin(g * 60 + 4 * soft2) * .35 + .3 * fine, 1.2, axis=0); s = s + .05 * np.sin(d * 5.2) * (s > .1); c = ramp(s, [(0, '#042c1f'), (.18, '#07503a'), (.45, '#0c7d52'), (.75, '#25ab76'), (1., '#7fd9ae')]); return c * (1 + .10 * fib)[..., None], c * (1. + .9 * np.sin(g * 2 + d * .05))[..., None].clip(.25, 2)
put(0, *malachite([(-196, 128, 1, 0), (-108, 176, .8, 14), (-88, 30, 1.1, 20), (-215, 10, .9, 8)], 5)); put(8, *malachite([(190, -210, 1, 0), (120, -150, 1, 22)], 9))

# marble: white, soft grey clouds, a few veins with a thin sharp heart
def vein(seed, w, a=0.): f = one(nd.gaussian_filter(fbm(2.9, seed, low=3.), 7)) + a * (x * .8 + y * .6) / 100; g = np.hypot(*np.gradient(f)) * K + 1e-4; return np.exp(-(np.abs(f) / g / w) ** 1.2)
s3, m3 = np.roll(soft, 640, 1), np.roll(soft2, 380, 0); f = (x * .75 + y * .66) + 17 * s3 + 5 * m3 + .8 * mid; f2 = (x * .95 - y * .30) + 14 * m3 + 6 * s3
def cut(f, P): return sum(k * np.exp(-(np.abs(f - q) / (w * (.35 + s1(-1.2, 1.6, np.roll(mid, 90 * i, 1))))) ** 1.15) for i, (q, w, k) in enumerate(P))
v1, v2 = cut(f, [(88, 2.4, 1.), (99, .7, .6), (141, 1.2, .8), (186, .8, .5), (52, .8, .5)]).clip(0, 1), cut(f2, [(-40, .8, .9), (92, .7, .8)]).clip(0, 1); pre = 1.; c = mix(ramp(.5 + .22 * smooth + .1 * mid, [(0, '#e4e1db'), (.5, '#f8f5ef'), (1, '#fffdf8')]), h('#8f8b88'), .72 * v1); c = mix(c, h('#b58f4e'), .7 * v2); put(1, c, c * np.array([1.05, 1., .92]))

# carnelian: clear orange red, with soft layers that lie one behind the other
t = (y * .55 - x * .35) / 17 + 1.5 * soft + .5 * soft2; lay = .5 + .5 * np.sin(t) * .6 + .2 * np.sin(t * 2.7 + 1) + .10 * np.sin(t * 9); c = ramp(lay * .72 + .10 + .07 * fine * .4, [(0, '#5c0f05'), (.3, '#a32408'), (.6, '#dc4612'), (.85, '#f57a2c'), (1, '#ffb066')]); put(2, c, ramp(.45 + .3 * mid + .2 * lay, [(0, '#7a1404'), (.5, '#ff5a18'), (1, '#ffb860')]))

# turquoise: a net of brown lines between soft islands
r = np.random.default_rng(12); pts = np.c_[r.uniform(-60, 260, 70), r.uniform(-240, 20, 70)]; from scipy.spatial import cKDTree
wx, wy = x + 7 * soft2 + .7 * fine, y + 7 * np.roll(soft2, 700, 1) + .7 * np.roll(fine, 99, 0); q, _ = cKDTree(pts).query(np.c_[wx.ravel(), wy.ravel()], k=2); e = (q[:, 1] - q[:, 0]).reshape(N, N); w = np.clip(.7 + .9 * np.roll(smooth, 200, 0), .0, 2.6); net = np.exp(-(e / (w * 1.15 + .05)) ** 1.5) * s1(.05, .5, w); halo = np.exp(-(e / (w * 5 + .1)) ** 1.2) * .35
c = ramp(.5 + .20 * smooth + .10 * mid + .03 * fine, [(0, '#138b91'), (.45, '#2cb3b2'), (.8, '#63d2c8'), (1, '#9ae6da')]); c = mix(c, h('#4c7f63'), halo); c = mix(c, h('#3a2415'), .92 * net); put(3, c, c * 1.12)

# rose quartz: milk in pink glass, some fine cracks inside
c = ramp(.5 + .24 * smooth + .13 * mid, [(0, '#bd5871'), (.4, '#e08a9b'), (.75, '#f7bcc3'), (1, '#ffe3e0')]); v = vein(31, .5, 1.2) * s1(-.2, 1., mid); c = mix(c, h('#fff2ee'), .75 * v); put(4, c, ramp(.6 + .3 * np.roll(mid, 400, 0), [(0, '#e88a9c'), (1, '#fff0ea')]))

# lapis: deep blue, clouds of violet, a breath of white, and gold dust that follows hidden cracks
c = ramp(.46 + .20 * smooth + .14 * mid + .07 * fine, [(0, '#060d3c'), (.35, '#11248a'), (.65, '#1f3fc4'), (1, '#4f74ea')]); c = mix(c, h('#a9b7e6'), .5 * vein(41, 1.1, .5) * s1(.3, 1.6, np.roll(mid, 250, 1))); r = np.random.default_rng(7); dens = .10 + 1.5 * vein(43, 5., .4) + .8 * vein(47, 3.5, -.5); m = np.zeros((N, N), np.float32); ph = np.zeros((N, N), np.float32)
for a, b, u in zip(r.integers(0, N, 60000), r.integers(0, N, 60000), r.uniform(0, 1, 60000)):
    if L[a, b] == 5 and u < dens[a, b] * .16: s = r.choice([1, 1, 2, 2, 3, 4]); g = r.uniform(.15, 1); m[a:a + s, b:b + s + r.integers(0, 2)] = 1; ph[a:a + s, b:b + s + 1] = g
c = mix(c, h('#f2bf5a'), nd.gaussian_filter(m, .5)); put(5, c, c); FX[..., 0] = nd.gaussian_filter(m, .5); FX[..., 1] = nd.grey_dilation(ph, 3)

# tiger's eye: silk threads lie side by side, dark and gold bands wave over them
t = (y + 8 * soft + 2.4 * soft2 + .3 * mid + .035 * x) / 5.6; band = .5 + .30 * np.sin(t) + .22 * np.sin(t * 2.3 + 2) + .12 * np.sin(t * 5.1); thread = nd.gaussian_filter1d(fbm(.9, 51, sx=9., low=20.), 2., axis=1); c = ramp(band * .8 + .09 + .06 * thread, [(0, '#1c0c04'), (.3, '#4a2409'), (.55, '#8a4d14'), (.8, '#c98a2e'), (1, '#f3c566')]); put(6, c, ramp(band * .55 + .45 + .10 * thread, [(0, '#5a2c08'), (.4, '#c07c22'), (.75, '#ffcf6a'), (1, '#fff0b8')])); FX[..., 2] = np.clip(.5 + (x + 42 + 9 * np.sin(t * 1.0) + 5 * mid) / 330, 0, 1)

# onyx: black, with two milky lines like a horizon
t = y + .35 * x + 6 * soft + 1.5 * soft2; c = np.broadcast_to(h('#07070a'), (N, N, 3)) * (1 + .3 * mid)[..., None]; c = mix(c, h('#cfc6b8'), .62 * np.exp(-((t + 52) / 1.3) ** 2) + .25 * np.exp(-((t + 45) / .7) ** 2) + .16 * np.exp(-((t + 61) / 3.5) ** 2)); put(7, c, c * 1.5)
for f, a in (('stones_a', A), ('stones_b', B2), ('stones_fx', FX)): Image.fromarray((a.clip(0, 1) * 255 + .5).astype(np.uint8)).save(os.path.join(out, f + '.png'))
