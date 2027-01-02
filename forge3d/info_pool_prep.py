"""the pool of LANES: three nets of light (real bent light: rays through a waving surface, counted on the floor), the floor with its stone mosaic, the deck.   python info_pool_prep.py <look> <folder>"""
import sys
from info_b6prep import *
from scipy import ndimage as nd
look, out = int(sys.argv[1]), sys.argv[2]; os.makedirs(out, exist_ok=True); s = Sheet(5); n = s.n; y, x = np.mgrid[0:n, 0:n].astype(np.float32); x, y = x / s.K - 240, 240 - y / s.K; rng = np.random.default_rng(3)
P = [dict(floor='#6fd3dc', fig='#041a44', deck='#e9dfcd', ink='#0c2f57', cor='#e8492e'), dict(floor='#e8a98f', fig='#5b1230', deck='#f0e6d8', ink='#5b1230', cor='#f0b23a'), dict(floor='#2a6fb8', fig='#fff3da', deck='#d9d3c8', ink='#123', cor='#ffb52e'), dict(floor='#8fd8b0', fig='#0d3b2e', deck='#efe9dc', ink='#0d3b2e', cor='#e8492e')][look]; P['ink'] = P['ink'] if len(P['ink']) == 7 else '#112233'
# ---------- the nets of light: a tile of 240 units that fits its own edges
N, L = 800, 240.
for k in range(3):
    f = np.fft.rfft2(np.random.default_rng(20 + k).standard_normal((N, N))); fy, fx = np.fft.fftfreq(N)[:, None] * N, np.fft.rfftfreq(N)[None] * N; q = np.hypot(fx, fy); g = np.exp(-((q - (6.2 + k * .8)) / 2.6) ** 2) + .16 * np.exp(-((q - 15) / 5.) ** 2); g[0, 0] = 0; F = f * g; gx, gy = [np.fft.irfft2(2j * np.pi * w / L * F, (N, N)) for w in (fx, fy)]; m = np.sqrt((gx ** 2 + gy ** 2).mean()); o = 3; D = 10.5 / m
    big = lambda a: nd.zoom(a, o, order=1, mode='grid-wrap', grid_mode=True); i, j = np.mgrid[0:N * o, 0:N * o] / o; u, v = (j + D * big(gx) / L * N * .42) % N, (i + D * big(gy) / L * N * .42) % N
    a, b = u.astype(int), v.astype(int); p, r = u - a, v - b; H = np.zeros(N * N)
    for da, db, w in ((0, 0, (1 - p) * (1 - r)), (1, 0, p * (1 - r)), (0, 1, (1 - p) * r), (1, 1, p * r)): H += np.bincount((((b + db) % N) * N + (a + da) % N).ravel(), w.ravel(), N * N)
    H = nd.gaussian_filter(H.reshape(N, N) / o ** 2, .9, mode='wrap'); H /= H.mean(); Image.fromarray((np.clip(H / 5, 0, 1) ** .5 * 255).astype(np.uint8)).save(os.path.join(out, f'net{k}.png'))
# ---------- the floor: small stones of 5.25 units (16 in a lane), the figures cut from dark glass stones
c = 5.25; i, j = np.floor(x / c).astype(int) + 60, np.floor(y / c).astype(int) + 60; tone = rng.standard_normal((130, 130)).astype(np.float32)[j, i]; t2 = rng.standard_normal((130, 130)).astype(np.float32)[j, i]
base = np.ones((n, n, 3), np.float32) * rgb(P['floor']); base *= (1 + .045 * tone)[..., None]; base[..., 0] *= 1 + .05 * t2; dark = np.ones((n, n, 3), np.float32) * rgb(P['fig']) * (1 + .20 * tone)[..., None] + .012 * np.maximum(t2, 0)[..., None] * np.array([.2, .8, 1.6], np.float32)
gr = np.clip((.36 - np.minimum(np.abs(x % c - c * (x % c > c / 2)), np.abs(y % c - c * (y % c > c / 2)))) * s.K + .5, 0, 1)
for v in ('old', 'new', 'none'):      # none: for the watch, it writes the figures itself
    m = s.new()
    for ch, xx in zip(dict(old='1008', new='1009', none='')[v], (-126, -42, 42, 126)): m = s.words(ch, xx, 0, 138, 'bigshouldersdisplay_800', m)
    m = s.out(m); im = mixin(base, m, 0) + dark * m[..., None]; edge = np.clip(1 - np.abs(nd.distance_transform_edt(m > .5) - nd.distance_transform_edt(m <= .5)) / 2.2, 0, 1); im = mixin(im, gr * (1 - .4 * m), rgb('#d9f4f3') * (.9 - .55 * m[..., None]), .5); im = mixin(im, edge * (v != 'none'), rgb('#e8fbfa'), .55); save(im, out, f'floor_{v}.png')
# ---------- the deck: pale stone slabs, the date let in as dark stone
g, h = cloudy(n, 2.4, 1), cloudy(n, 1.2, 2); a, b = np.floor(x / 42).astype(int) + 9, np.floor((np.abs(y) - 111) / 26).astype(int) + 9; im = np.ones((n, n, 3), np.float32) * rgb(P['deck']) * (1 + .022 * rng.standard_normal((30, 30)).astype(np.float32)[b % 30, a % 30] + .018 * g + .022 * h)[..., None]
d = np.minimum(np.abs((x + 21) % 42 - 21), np.abs((np.abs(y) - 111 + 13) % 26 - 13)); im = mixin(im, np.clip(1.1 - d / .5, 0, 1), rgb('#a4977f'), .6); save(im, out, 'deck.png')
if len(sys.argv) > 3:      # a quick look at the light
    A, B, C = [np.tile((np.asarray(Image.open(os.path.join(out, f'net{k}.png')), np.float32) / 255) ** 2, (3, 3)) for k in range(3)]; zz = lambda A, dx: nd.zoom(A[dx:dx + 1600, 200:1800], n / 1600, order=1)[:n, :n]; q = np.minimum(zz(A, 0), zz(B, 300)); f = np.asarray(Image.open(os.path.join(out, 'floor_old.png')), np.float32) / 255; print(q.mean(), q.max(), np.percentile(q, 90)); save((f ** 2.2 * (.62 + 3.2 * q)[..., None]) ** (1 / 2.2), out, 'try.png')
