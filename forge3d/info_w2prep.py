"""info_w2prep.py: numpy tools for the pictures of batch w2 (rain, nighttrain, viewfinder, lift): noise, mountains, clouds."""
import numpy as np
from scipy import ndimage as nd


def value(x, y, seed):
    """smooth noise 0..1 with its slopes"""
    T = np.random.default_rng(seed).random((256, 256)); i, j = np.floor(x).astype(int), np.floor(y).astype(int); u, v = x - i, y - j; g = lambda q: q * q * q * (q * (q * 6 - 15) + 10); dg = lambda q: 30 * q * q * (q * (q - 2) + 1); i &= 255; j &= 255; i1, j1 = (i + 1) & 255, (j + 1) & 255
    a, b, c, d = T[i, j], T[i1, j], T[i, j1], T[i1, j1]; U, V = g(u), g(v); k1, k2, k4 = b - a, c - a, a - b - c + d
    return a + k1 * U + k2 * V + k4 * U * V, dg(u) * (k1 + k4 * V), dg(v) * (k2 + k4 * U)


def fbm(x, y, seed, oct=6, gain=.5):
    s, a, t = 0., 1., 0.
    for o in range(oct): s = s + a * value(x, y, seed + o)[0]; t += a; a *= gain; x, y = 1.6 * x + 1.2 * y + 7.3, -1.2 * x + 1.6 * y + 3.1
    return s / t


def alps(x, y, seed, oct=11):
    """heights like washed-out mountains: each finer step is weaker where it is already steep"""
    s, b, dx, dy = 0., 1., 0., 0.
    for o in range(oct): n, a, c = value(x, y, seed + o); dx, dy = dx + a, dy + c; s = s + b * n / (1 + dx * dx + dy * dy); b *= .5; x, y = 1.6 * x + 1.2 * y, -1.2 * x + 1.6 * y
    return s


rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float) / 255
lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.clip(c, 0, None) ** (1 / 2.4) - .055)
step = lambda a, b, x: (lambda q: q * q * (3 - 2 * q))(np.clip((x - a) / (b - a), 0, 1))
lerp = lambda a, b, k: a + (b - a) * k


def ramp(x, *stops):
    """colours over a field x: (place, '#colour') ..."""
    p = [s[0] for s in stops]; C = np.array([lin(rgb(s[1])) for s in stops]); return np.stack([np.interp(x, p, C[:, i]) for i in range(3)], -1)


def disc_blur(a, r):
    """out of focus: each point becomes a round spot with the radius r"""
    n = int(r) + 2; y, x = np.mgrid[-n:n + 1, -n:n + 1]; k = np.clip(r + .5 - np.hypot(x, y), 0, 1); k /= k.sum(); from_ = np.pad(a, ((n, n), (n, n), (0, 0)), 'edge'); S = [s + 2 * n for s in from_.shape[:2]]; F = np.fft.rfft2(k, S)
    o = np.stack([np.fft.irfft2(np.fft.rfft2(from_[..., c], S) * F, S) for c in range(a.shape[2])], -1); return np.clip(o[2 * n:2 * n + a.shape[0], 2 * n:2 * n + a.shape[1]], 0, None)
