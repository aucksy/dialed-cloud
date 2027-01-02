"""the glass for NIGHT SKY: blue aventurine with veils, its sparks in three groups (red, green, blue of one picture), a shooting star, a pearl.   python info_nightsky_prep.py <look> <folder>"""
import os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd
look, out = int(sys.argv[1]), sys.argv[2]; os.makedirs(out, exist_ok=True); N = 2000; rng = np.random.default_rng(4)
def fbm(beta, seed, n=N): f = np.fft.rfft2(np.random.default_rng(seed).standard_normal((n, n))); y, x = np.fft.fftfreq(n)[:, None], np.fft.rfftfreq(n)[None]; q = np.hypot(x, y); q[0, 0] = 1; g = q ** (-beta / 2); g[0, 0] = 0; a = np.fft.irfft2(f * g, (n, n)); return np.clip(.5 + a / a.std() * .2, 0, 1)
hexa = lambda s: np.array([int(s[i:i + 2], 16) / 255 for i in (1, 3, 5)]); A, B = fbm(3., 1), fbm(2.4, 2); lo, hi = [('#071338', '#17409a'), ('#02231f', '#0b6a55'), ('#23061f', '#7a1c4c'), ('#0b0b10', '#34343f')][look]; k = np.clip(.5 + (A * .7 + B * .3 - .5) * 1.5, .1, 1)[..., None]
y, x = np.mgrid[:N, :N] / N - .5; r = np.hypot(x, y) * 2; c = (hexa(lo) * (1 - k) + hexa(hi) * k) * (1.08 - .42 * r ** 3)[..., None]; Image.fromarray((c.clip(0, 1) * 255).astype(np.uint8)).save(os.path.join(out, 'glass.png'))
s = np.zeros((N, N, 3), np.float32); n = 170000; x, y = rng.integers(0, N, n), rng.integers(0, N, n); keep = rng.random(n) < .35 + .9 * k[y, x, 0]; x, y = x[keep], y[keep]; n = len(x); m = .10 + 1.5 * rng.random(n) ** 6; g = rng.integers(0, 3, n); np.maximum.at(s, (y, x, g), m); s = np.stack([nd.gaussian_filter(s[..., i], .62) for i in range(3)], -1) * 2.6; Image.fromarray((s.clip(0, 1) * 255).astype(np.uint8)).save(os.path.join(out, 'sparks.png'))
w, h = 800, 60; x, y = np.meshgrid(np.linspace(0, 1, w), np.linspace(-1, 1, h)); a = x ** 2.2 * np.exp(-(y / (.10 + .10 * x)) ** 2) + np.exp(-(((x - .97) / .016) ** 2 + (y / .3) ** 2)); a *= np.clip((1 - x) / .015, 0, 1); q = np.dstack([np.full((h, w, 3), 255.), a.clip(0, 1) * 255]); Image.fromarray(q.astype(np.uint8)).save(os.path.join(out, 'streak.png'))
n = 600; a, b = fbm(3.4, 6, n), fbm(3., 7, n); t = (a * 5 + b * 3) % 1. * 6.283; c = np.stack([.90 + .07 * np.cos(t), .885 + .06 * np.cos(t + 2.1), .87 + .08 * np.cos(t + 4.2)], -1); d = np.ones((n, n)); X, Y = np.meshgrid(np.linspace(-1, 1, n), np.linspace(1, -1, n))
for u, v, r in [(-.25, .3, .24), (.2, .34, .2), (.36, .0, .15), (-.42, -.05, .2), (-.1, -.42, .14), (.1, .02, .12)]: d -= .045 * np.exp(-(((X - u) ** 2 + (Y - v) ** 2) / r ** 2) ** 1.5)
Image.fromarray(((c * d[..., None]).clip(0, 1) * 255).astype(np.uint8)).save(os.path.join(out, 'moon.png'))
