"""the dark mother of pearl for JEWEL BOX.   python info_jewel_prep.py <look> <folder>"""
import colorsys, os, sys
import numpy as np
from PIL import Image
look, out = int(sys.argv[1]), sys.argv[2]; os.makedirs(out, exist_ok=True); N = 900
def fbm(beta, seed, sx=1., n=N): f = np.fft.rfft2(np.random.default_rng(seed).standard_normal((n, n))); y, x = np.fft.fftfreq(n)[:, None], np.fft.rfftfreq(n)[None] * sx; q = np.hypot(x, y); q[0, 0] = 1; g = q ** (-beta / 2); g[0, 0] = 0; a = np.fft.irfft2(f * g, (n, n)); return .5 + a / a.std() * .2
A, B, C = fbm(3.4, 1, 2.6), fbm(3., 2), fbm(2.2, 3, 4.); t = A * 3.6 + B * 1.8; w = .5 + .5 * np.sin(t * 2.2); P = [('#0b2f3c', '#1f7a78', '#7a5a9a', '#b7d6c8'), ('#3a1230', '#8a3f6e', '#4f6aa8', '#f0c8cf'), ('#0c1a3a', '#2f5aa0', '#5a8f9a', '#c8d8f0'), ('#241a12', '#7a5a3a', '#5a7a68', '#f0dcc0')][look]; h = lambda s: np.array([int(s[i:i + 2], 16) / 255 for i in (1, 3, 5)])
c = h(P[0]) * (1 - w[..., None]) + h(P[1]) * w[..., None]; k = np.clip(np.sin(t * 1.3 + 1.7), 0, 1)[..., None] ** 2; c = c * (1 - .6 * k) + h(P[2]) * .6 * k; k = np.clip(np.sin(t * 5 + C * 4), 0, 1)[..., None] ** 6; c = c + h(P[3]) * .10 * k; c *= (.85 + .3 * C)[..., None]; m_ = c.mean((0, 1)); c = m_ + (c - m_) * .55; g_ = c.mean(-1, keepdims=True); c = (g_ + (c - g_) * .62) * 1.12; Image.fromarray((c.clip(0, 1) * 255).astype(np.uint8)).save(os.path.join(out, 'pearl.png'))
