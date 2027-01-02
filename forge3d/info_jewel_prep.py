"""the dark mother of pearl for JEWEL BOX.   python info_jewel_prep.py <look> <folder>"""
import colorsys, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd
look, out = int(sys.argv[1]), sys.argv[2]; os.makedirs(out, exist_ok=True); N = 900
def fbm(beta, seed, sx=1., n=N): f = np.fft.rfft2(np.random.default_rng(seed).standard_normal((n, n))); y, x = np.fft.fftfreq(n)[:, None], np.fft.rfftfreq(n)[None] * sx; q = np.hypot(x, y); q[0, 0] = 1; g = q ** (-beta / 2); g[0, 0] = 0; a = np.fft.irfft2(f * g, (n, n)); return .5 + a / a.std() * .2
Y, X = np.mgrid[:N, :N] / N; norm = lambda a: .5 + (a - a.mean()) / a.std() * .2; A, B, C = norm(nd.gaussian_filter(fbm(3.6, 1), 34, mode='wrap')), norm(nd.gaussian_filter(fbm(3.2, 2), (9, 22), mode='wrap')), norm(nd.gaussian_filter(fbm(2.4, 3), (2, 12), mode='wrap'))
t = (X * .45 + Y * 1.25) * 7.5 + (A - .5) * 8 + (B - .5) * 1.6; h = lambda s: np.array([int(s[i:i + 2], 16) / 255 for i in (1, 3, 5)])
P = [['#17606a', '#2f9a86', '#7fae7c', '#c9a873', '#b56f86', '#5a5f9c'], ['#7a3a5c', '#b0647e', '#d8a08a', '#d9bf8a', '#8f9a9c', '#6a5a94'], ['#1c3f7a', '#3f77b0', '#7fb0b8', '#c9c79a', '#a88ab0', '#4a55a0'], ['#4a3d66', '#8a6a94', '#c79a8a', '#cfc08a', '#7fa08c', '#4f6a94']][look]; P = np.stack([h(q) for q in P] + [h(P[0])])
for k in (0, 1):
    q = ((t / 6.283 + k * .30 + (B - .5) * k * .5) % 1.) * 6; c = np.stack([np.interp(q, np.arange(7), P[:, i]) for i in range(3)], -1); f = .5 + .5 * np.sin(t * 9 + C * 3 + k); g = .5 + .5 * np.sin(t * 2.3 + k * 1.8); mean = c.mean((0, 1)); c = mean + (c - mean) * .72; c = c * (.64 + .13 * f + .16 * C + .30 * g ** 3)[..., None] + (.11 * g ** 5)[..., None]; Image.fromarray((c.clip(0, 1) * 255).astype(np.uint8)).save(os.path.join(out, f'shell{k}.png'))
