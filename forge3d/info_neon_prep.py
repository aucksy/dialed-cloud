"""the brick wall for NEON ALLEY.   python info_neon_prep.py <look> <folder>"""
import os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd
look, out = int(sys.argv[1]), sys.argv[2]; os.makedirs(out, exist_ok=True); N = 2000; S = N / 640.
def fbm(beta, seed, n=N): f = np.fft.rfft2(np.random.default_rng(seed).standard_normal((n, n))); y, x = np.fft.fftfreq(n)[:, None], np.fft.rfftfreq(n)[None]; q = np.hypot(x, y); q[0, 0] = 1; g = q ** (-beta / 2); g[0, 0] = 0; a = np.fft.irfft2(f * g, (n, n)); return np.clip(.5 + a / a.std() * .2, 0, 1)
st = lambda a, b, x: (lambda q: q * q * (3 - 2 * q))(np.clip((x - a) / (b - a), 0, 1)); y, x = np.mgrid[:N, :N] / S; A, B, C = fbm(2.6, 1), fbm(1.6, 2), fbm(3.2, 3); y, x = y + (A - .5) * .9, x + (C - .5) * .9
W, H = 30., 11.; r = np.floor(y / H); t = x / W + .5 * (r % 2); j = np.floor(t); e = np.minimum(np.minimum(y - r * H, (r + 1) * H - y), np.minimum(t - j, 1 - (t - j)) * W); b = st(.45, 1.5, e); h = ((r * 7919 + j * 104729) % 9973) / 9973.
hexa = lambda s: np.array([int(s[i:i + 2], 16) / 255 for i in (1, 3, 5)]); lo, hi, mo = [('#26304e', '#46557f', '#141a2c'), ('#3b2a2a', '#6a4840', '#1b1414'), ('#1f3a3a', '#3e6664', '#101e1e'), ('#33304a', '#5b547c', '#181626')][look]
c = hexa(lo) + (hexa(hi) - hexa(lo)) * h[..., None]; c = c * (.7 + .6 * (A * .5 + B * .5))[..., None]; c = c * b[..., None] + hexa(mo) * (1 - b[..., None]); Image.fromarray((c.clip(0, 1) * 255).astype(np.uint8)).save(os.path.join(out, 'brick.png')); q = b * (.72 + .28 * h) + .22 * B; Image.fromarray((q / q.max() * 255).astype(np.uint8)).save(os.path.join(out, 'brick_h.png'))
# a ring of a drop: bright on the near side, dark on the far side, soft
n = 500; X, Y = np.meshgrid(np.linspace(-1, 1, n), np.linspace(1, -1, n)); R = np.hypot(X, Y); T = .5 - .5 * Y / np.maximum(R, .02); a = np.zeros((n, n)); v = np.zeros((n, n, 3))
for r, k in ((.86, 1.), (.56, .6)):
    g = np.exp(-((R - r) / .030) ** 2) * k * (.18 + .82 * T ** 1.5); d_ = np.exp(-((R - r + .055) / .035) ** 2) * k * .40; a = np.maximum(a, np.maximum(g, d_)); v += g[..., None] * np.array([1., .72, .80])
v = v / np.maximum(a, .02)[..., None]; Image.fromarray((np.dstack([v, a]).clip(0, 1) * 255).astype(np.uint8)).save(os.path.join(out, 'ring.png'))
