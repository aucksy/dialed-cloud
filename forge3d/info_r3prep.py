"""info_r3prep.py: helpers for the pictures of batch R3 (dome, observatory, shutter, cargo): noise, colours, clouds with true volume and light, a true sea."""
import os, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
hexa = lambda s: np.array([int(s[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32)
st = lambda a, b, x: (lambda q: q * q * (3 - 2 * q))(np.clip((x - a) / (b - a), 0, 1))
mix = lambda a, b, k: a + (b - a) * k
lin = lambda c: np.where(c < .04045, c / 12.92, ((np.maximum(c, 0) + .055) / 1.055) ** 2.4)
srgb = lambda c: np.where(c < .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055)


def save(a, f, out): Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(os.path.join(out, f))
def grid(n, half): y, x = np.mgrid[:n, :n].astype(np.float32); return (x + .5) / n * 2 * half - half, half - (y + .5) / n * 2 * half


def fbm(n, beta, seed, lo=0, h=None):
    """even noise 0 .. 1 without seams, spectrum 1 / f^beta, nothing larger than 1 / lo of the picture"""
    h = h or n; f = np.fft.rfft2(np.random.default_rng(seed).standard_normal((h, n))); y, x = np.fft.fftfreq(h)[:, None] * h / n, np.fft.rfftfreq(n)[None]; q = np.hypot(x, y); q[0, 0] = 1; g = np.maximum(q, lo / n) ** (-beta / 2); g[0, 0] = 0; a = np.fft.irfft2(f * g, (h, n)); return np.clip(.5 + a / a.std() * .2, 0, 1).astype(np.float32)


def noise3(shape, cells, seed):
    """soft value noise in a box; cells = how many lumps along the first axis"""
    s = [max(4, int(round(cells * q / shape[0])) + 3) for q in shape]; a = np.random.default_rng(seed).random(s).astype(np.float32); o = a
    for ax, q in enumerate(shape): u = np.linspace(1, 1 + cells * q / shape[0], q) % (s[ax] - 3) + 1 if s[ax] > 4 else np.linspace(.5, 2.5, q); i = np.clip(u.astype(int), 0, s[ax] - 2); f = u - i; f = (f * f * (3 - 2 * f)).astype(np.float32).reshape([-1 if k == ax else 1 for k in range(3)]); o = np.take(o, i, ax) * (1 - f) + np.take(o, i + 1, ax) * f
    return o


def puffs(shape, cells, seed):
    """round lumps like a cauliflower: 1 in the middle of a lump, 0 between them (a grid of points, only the nearest counts)"""
    c, r = shape[0] / cells, 2; k = [int(np.ceil(q / c)) + 3 for q in shape]; J = np.random.default_rng(seed).random((*k, 3)).astype(np.float32); X = [np.arange(0, q, r, dtype=np.float32) / c + 1 for q in shape]; I = [q.astype(int) for q in X]; F = [q - i for q, i in zip(X, I)]; d = np.full([len(q) for q in X], 9., np.float32)
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            for e in (-1, 0, 1): p = J[np.ix_(I[0] + a, I[1] + b, I[2] + e)]; d = np.minimum(d, (p[..., 0] + a - F[0][:, None, None]) ** 2 + (p[..., 1] + b - F[1][None, :, None]) ** 2 + (p[..., 2] + e - F[2][None, None]) ** 2)
    d = np.sqrt(d)
    d = np.repeat(np.repeat(np.repeat(d, r, 0), r, 1), r, 2)[:shape[0], :shape[1], :shape[2]]; return np.clip(1 - nd.uniform_filter(d, 3), 0, 1)


def clouds(n, blobs, seed=3, deep=64, sun_z=.35, sigma=.16, rough=.62, warm="#fff3df", blue='#7fa6d6', sun_az=315., detail=1.):
    """clouds with volume. blobs = (x, y, rx, ry, height) in -1 .. 1 of the picture. The sun comes from the side sun_az. Gives (colour in light values, cover 0 .. 1)."""
    # the box is turned so that the sun comes from its first row
    x, y = grid(n, 1.); t = np.radians(sun_az); ex, ey = np.sin(t), np.cos(t); m = 1.42; X, Y = grid(int(n * m), m); wx, wy = -Y * -ex + X * ey, Y * ey - X * ex; N = len(X); cov = np.zeros((N, N), np.float32); w1, w2 = fbm(N, 3., seed + 1) - .5, fbm(N, 3., seed + 2) - .5
    for bx, by, rx, ry, h in blobs: cov = np.maximum(cov, h * np.clip(1 - np.hypot((wx - bx + .35 * w1) / rx, (wy - by + .35 * w2) / ry) ** 2, 0, 1) ** .5)
    z = np.linspace(-1, 1, deep, dtype=np.float32)[None, None]; body = cov[..., None] - np.abs(z) * .95 - .02
    sh = (N, N, deep); q = .50 * puffs(sh, 9 * detail, seed + 5) + .30 * puffs(sh, 20 * detail, seed + 6) + .20 * noise3(sh, 48 * detail, seed + 7) + .10 * noise3(sh, 110 * detail, seed + 8); d = np.clip((body - rough * (1 - q) + .16 * rough) * 5., 0, 1) * (cov[..., None] > .01); del body, q
    L = np.zeros_like(d); a = np.zeros((N, deep), np.float32); k = sun_z * 1.; zi = np.clip(np.arange(deep, dtype=np.float32) + k, -1e6, deep); i0 = np.clip(zi.astype(int), 0, deep - 1); i1 = np.clip(i0 + 1, 0, deep - 1); f = zi - np.floor(zi)
    for i in range(N): a = a[:, i0] * (1 - f) + a[:, i1] * f; L[i] = a + d[i] * .5; a = a + d[i]
    s = sigma * 400 / n; lit = .62 * np.exp(-s * L) + .30 * np.exp(-s * .22 * L) + .16 * np.exp(-s * .05 * L); del L
    T = np.cumsum(d, 2); tr = np.exp(-s * 1.7 * (T - d)); w = tr * (1 - np.exp(-s * 1.7 * d)); up = np.linspace(1.05, .7, deep, dtype=np.float32); A = w.sum(2); S = (w * lit).sum(2); B = (w * up * (.45 + .55 * np.exp(-s * .5 * T))).sum(2)
    c = 1.18 * S[..., None] * lin(hexa(warm)) + .42 * B[..., None] * lin(hexa(blue)); im = np.dstack([c, A])
    # back into the frame of the picture
    u, v = x * ex + y * ey, x * ey - y * ex; row = (m - u) / (2 * m) * N - .5; colm = (v + m) / (2 * m) * N - .5; o = np.dstack([nd.map_coordinates(im[..., j], [row, colm], order=1, mode='nearest') for j in range(4)]); return o[..., :3], np.clip(o[..., 3], 0, 1)
