"""the sea of clouds before sunrise for ABOVE THE CLOUDS: real volume, walked through ray by ray.   python info_headup_prep.py <look> <folder> [points a unit]
Gives sky.png and three layers far / mid / near (colour + what is there), each 620 x 620 units round the middle of the dial; the horizon lies at y = HOR."""
import math, os, sys, time
import numpy as np
from PIL import Image
from scipy import ndimage as nd
look, out = int(sys.argv[1]), sys.argv[2]; K = float(sys.argv[3]) if len(sys.argv) > 3 else 2.; os.makedirs(out, exist_ok=True); W = 620.; n = int(W * K); HOR, FOC, EYE = -66., 400., 1.95; t0 = time.time(); R = np.random.default_rng(4)
SUNX, EL = [88., -96., 60., 70.][look], 8.
st = lambda a, b, x: (lambda q: q * q * (3 - 2 * q))(np.clip((x - a) / (b - a), 0, 1)); hexa = lambda s: np.array([int(s[i:i + 2], 16) / 255 for i in (1, 3, 5)]) ** 2.2


def domes(k, N, L, seed, dim=2):
    """round heaps, k of them on a tile of length L with N points a side; 1 on top, 0 in the creases"""
    r = np.random.default_rng(seed); P = r.random((k, dim)) * N; m = (k / N ** dim) ** (-1 / dim); s = r.uniform(.72, 1.15, k) * m * 1.05; A = np.zeros((N,) * dim, np.float32)
    for p, q in zip(P, s): I = [np.arange(math.ceil(c - q), math.floor(c + q) + 1) for c in p]; D = sum(np.meshgrid(*[(i - c) ** 2 for i, c in zip(I, p)], indexing='ij', sparse=True)); J = np.ix_(*[i % N for i in I]); A[J] = np.maximum(A[J], 1 - D / q ** 2)
    return A


def soft(N, L, beta, seed):
    r = np.random.default_rng(seed); f = np.fft.rfft2(r.standard_normal((N, N))); q = np.hypot(np.fft.fftfreq(N)[:, None] * N, np.fft.rfftfreq(N)[None] * N); q[0, 0] = 1; g = q ** (-beta / 2); g[0, 0] = 0; a = np.fft.irfft2(f * g, (N, N)); return (a / a.std()).astype(np.float32)


TL, TN = 24., 1200; big = soft(TN, TL, 3.4, 1); H = .80 * domes(44, TN, TL, 2) ** .8 + .42 * domes(190, TN, TL, 3) ** .8 + .20 * domes(900, TN, TL, 4) + .075 * domes(4200, TN, TL, 5) + .38 * big; H -= np.percentile(H, 97); H = np.maximum(H, -.95 + .35 * (H + .95)); H = H.astype(np.float32); BN, BL = 120, 2.4; B3 = .6 * domes(260, BN, BL, 6, 3) + .4 * domes(2200, BN, BL, 7, 3); B3 = (B3 - B3.mean()).astype(np.float32); print('fields', round(time.time() - t0), flush=True)
az = math.atan2(SUNX, FOC); el = math.radians(EL); sx, sy = math.sin(az), math.cos(az)
# how high a point must be to see the sun (the heaps before it throw long shadows), and how open the sky is over it
Ls = np.full((TN, TN), -9., np.float32); px = TN / TL
for d in np.concatenate([np.arange(.06, 1., .06), np.arange(1., 5., .16)]): Ls = np.maximum(Ls, nd.shift(H, (-d * sx * px, -d * sy * px), order=1, mode='grid-wrap') - d * math.tan(el))
Ls = nd.gaussian_filter(Ls, 1.5, mode='wrap'); Hm = nd.gaussian_filter(H, .42 * px, mode='wrap'); gx, gy = np.gradient(nd.gaussian_filter(H, 1.3, mode='wrap'), 1 / px); G3 = np.stack(np.gradient(B3, BL / BN)).astype(np.float32)
two = lambda A, x, y: nd.map_coordinates(A, [x * px, y * px], order=1, mode='grid-wrap', prefilter=False)
tri = lambda A, x, y, z: nd.map_coordinates(A, [x * BN / BL, y * BN / BL, z * BN / BL], order=1, mode='grid-wrap', prefilter=False)
Y, X = np.mgrid[0:n, 0:n]; X = (X + .5) / K - W / 2; Y = W / 2 - (Y + .5) / K; V = Y - HOR
PAL = [dict(sun='#ffc27a', rim='#ffd9a2', amb='#5263a6', deep='#1f2a5c', haze='#f2a58c'), dict(sun='#ffb0a0', rim='#ffe0c8', amb='#5f86b8', deep='#20406e', haze='#f5b8a8'), dict(sun='#ffe9c8', rim='#ffffff', amb='#7fa4d8', deep='#3d5f9c', haze='#cfe0f2'), dict(sun='#9fb4ff', rim='#dfe6ff', amb='#26345f', deep='#0d1430', haze='#4a5a94')][look]; P = {k: hexa(v) for k, v in PAL.items()}
# the sky
e = V / FOC; c = np.zeros((n, n, 3)); stops = [[(-.2, '#f2a58c'), (0, '#ffc08a'), (.045, '#f09a86'), (.11, '#b57a98'), (.19, '#5f629f'), (.30, '#34498a'), (.5, '#1d2f66'), (.8, '#12204a')], [(-.2, '#f5b8a8'), (0, '#ffd0b0'), (.05, '#f0a8a0'), (.12, '#9a90b8'), (.2, '#4f78ac'), (.32, '#28558e'), (.5, '#153c70'), (.8, '#0d2850')], [(-.2, '#cfe0f2'), (0, '#e6eef6'), (.06, '#a8c8ea'), (.15, '#5f96d6'), (.3, '#2e68b4'), (.5, '#1b4a92'), (.8, '#123670')], [(-.2, '#4a5a94'), (0, '#5a6aa4'), (.06, '#3a4a86'), (.15, '#202c5e'), (.3, '#111a40'), (.8, '#070b20')]][look]
for i in range(3): c[..., i] = np.interp(e, [s[0] for s in stops], [hexa(s[1])[i] for s in stops])
a = soft(1024, 1, 3.2, 21); u = (X / (np.maximum(V, 2) + 60) * 420) % 1024; v = (6200 / (np.maximum(V, 2) + 34) * 3.2) % 1024; q = nd.map_coordinates(a, [v, (u * .32 + 350) % 1024], order=1, mode='grid-wrap'); veil = st(.2, 2.2, q) * st(8, 60, V) * (1 - st(150, 330, V)) * .30; c = c * (1 - veil[..., None]) + (hexa('#f7b3a0') * .8)[None, None] * veil[..., None]
ds = np.hypot(X - SUNX, (V - 9) * 1.25); c += P['sun'] * (.85 * np.exp(-ds / 30) + .30 * np.exp(-np.hypot(X - SUNX, (V - 4) * 2.6) / 95))[..., None]; c += np.array([1, .93, .78]) * (1.5 * st(10.5, 8.5, np.hypot(X - SUNX, V - 9)))[..., None]
save = lambda f, a: Image.fromarray((np.clip(a, 0, 1) ** (1 / 2.2) * 255 + R.uniform(-.5, .5, a.shape)).clip(0, 255).astype(np.uint8)).save(f'{out}/{f}.png'); save('sky', c)
# the clouds
below = V < 11; ii = np.nonzero(below.ravel())[0]; dx, dz = X.ravel()[ii] / FOC, V.ravel()[ii] / FOC; len_ = np.sqrt(1 + dx * dx + dz * dz); near_sun = np.exp(-np.hypot(X.ravel()[ii] - SUNX, V.ravel()[ii] * .55) / 150)


def march(name, y0, y1, k):
    """all between the distances y0 and y1, k steps"""
    D = y0 * (y1 / y0) ** np.linspace(0, 1, k + 1); T = np.ones(len(ii), np.float32); C = np.zeros((len(ii), 3), np.float32); J = R.random(len(ii)).astype(np.float32)
    for a, b in zip(D, D[1:]):
        y = a + (b - a) * J; z = EYE + dz * y; w = np.nonzero((T > .015) & (z < .30) & (z > -1.9))[0]
        if not len(w): continue
        yy, zz = y[w], z[w]; xx = dx[w] * yy + 3.; h = two(H, xx, yy); s = h - zz; u = np.nonzero(s > -.16)[0]
        if not len(u): continue
        w, xx, yy, zz, h, s = w[u], xx[u], yy[u], zz[u], h[u], s[u]; det = np.clip(1.5 - yy / 14, .12, 1); b3 = tri(B3, xx, yy, zz); s = s + .22 * b3 * det; edge = .045 + .006 * yy; rho = st(0, 1, s / edge); tau = rho * (b - a) * len_[w] * np.clip(26 / (1 + yy * .07), 4, 26); al = 1 - np.exp(-tau)
        light = st(-.10, .26, zz - two(Ls, xx, yy) + .12 * b3); N = np.stack([-two(gx, xx, yy), -two(gy, xx, yy), np.ones(len(u))]) - np.stack([tri(G3[i], xx, yy, zz) for i in range(3)]) * .24 * det; N /= np.linalg.norm(N, axis=0); ndl = N[0] * sx * math.cos(el) + N[1] * sy * math.cos(el) + N[2] * math.sin(el); wrap = np.clip((ndl + .55) / 1.55, 0, 1) ** 1.3; up = np.clip(.5 + .5 * N[2], 0, 1); ao = np.clip(.30 + .95 * (zz - two(Hm, xx, yy)) + .55 * b3 * det, .05, 1.15); rim = (1 - np.exp(-np.clip(s / edge, 0, 9) * .7)); ns = near_sun[w]
        col = P['deep'] * (.5 * (1 - ao))[:, None] + P['amb'] * (ao * (.30 + .62 * up))[:, None] + P['sun'] * (light * wrap * (1.35 + 1.5 * ns))[:, None] + P['rim'] * (light * (1 - rim) * (.5 + 1.5 * ns))[:, None] + P['haze'] * (.10 * ao * ns)[:, None]
        hz = (1 - np.exp(-(yy / 34) ** 1.3))[:, None]; col = col * (1 - hz) + (P['haze'] * (.62 + .75 * ns)[:, None]) * hz; q = T[w] * al; C[w] += (q[:, None] * col).astype(np.float32); T[w] *= (1 - al).astype(np.float32)
    A = 1 - T; A[A > .97] = 1; im = np.zeros((n * n, 3)); al = np.zeros(n * n); im[ii] = C / np.maximum(1 - T, 1e-3)[:, None]; al[ii] = A
    if name == 'far': fl = st(3, -6, V.ravel()); hz = P['haze'] * (.62 + .75 * np.exp(-np.hypot(X - SUNX, V * .55) / 150).ravel())[:, None]; q = st(-14, -60, V.ravel())[:, None]; hz = hz * (1 - q) + (P['amb'] * .45 + P['haze'] * .16) * q; im = im * al[:, None] + hz * (1 - al[:, None]); al = np.maximum(al, fl)
    im, al = im.reshape(n, n, 3), al.reshape(n, n); m = nd.gaussian_filter(al, 2.) + 1e-4; ext = np.stack([nd.gaussian_filter(im[..., i] * al, 2.) / m for i in range(3)], -1); im = np.where(al[..., None] > .3, im, ext); save(name, im); Image.fromarray((al * 255).astype(np.uint8)).save(f'{out}/{name}_a.png'); print(name, round(time.time() - t0), flush=True)


march('far', 15., 110., 110); march('mid', 5.6, 15.6, 110); march('near', 1.2, 5.9, 130)
# a soft dark breath behind the small words
q = lambda x, y, a, b: np.exp(-((np.abs(X - x) / a) ** 3 + (np.abs(Y - y) / b) ** 3)); Image.fromarray((np.clip(.34 * q(0, -142, 178, 52), 0, 1) * 255).astype(np.uint8)).save(f'{out}/halo.png')
