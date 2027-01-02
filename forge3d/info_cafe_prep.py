"""white marble with fine grey veins, and the crema of a coffee.   python info_cafe_prep.py <look> <folder>"""
import os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd
look, out = int(sys.argv[1]), sys.argv[2]; os.makedirs(out, exist_ok=True); g = np.random.default_rng(12); N = 1400
def cloud(s, seed, n=N): r = nd.gaussian_filter(np.random.default_rng(seed).normal(size=(n, n)), s, mode='wrap'); return r / r.std()
save = lambda a, f: Image.fromarray((a.clip(0, 1) * 255).astype(np.uint8)).save(os.path.join(out, f)); col = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])
y, x = np.mgrid[:N, :N] / N; wx, wy = .055 * cloud(90, 1) + .018 * cloud(28, 2) + .005 * cloud(9, 3), .055 * cloud(90, 4) + .018 * cloud(28, 5) + .005 * cloud(9, 6)
V = np.zeros((N, N))
for k, (f, a, w, s) in enumerate(((2.1, 38, .028, .75), (4.3, 52, .02, .36), (7.7, 20, .016, .2))):
    r = np.radians(a); u = ((x + wx * (1 + k * .3)) * np.cos(r) + (y + wy * (1 + k * .3)) * np.sin(r)) * f; d = np.abs((u + .31 * k) % 1 - .5); V += s * (np.exp(-(d / w) ** 1.1) + .30 * np.exp(-(d / (w * 5)) ** 1.3)) * np.clip(.55 + .5 * cloud(60, 20 + k), .05, 1.3)
base, vein = [(col('#f4f1ec'), col('#8f8f92')), (col('#24362f'), col('#dfe6dc')), (col('#efe0d6'), col('#a86f5c')), (col('#2b2b2e'), col('#d9d3c8'))][look]; C = base * (1 - .035 * np.clip(cloud(110, 31), 0, 2)[..., None]); V = V.clip(0, .8)[..., None]; save(C * (1 - V) + vein * V + .006 * cloud(.8, 40)[..., None], 'marble.png')
n = 700; y, x = np.mgrid[:n, :n] / n * 2 - 1; r, a = np.hypot(x, y), np.arctan2(y, x); q = nd.map_coordinates(nd.zoom(g.random((26, 26)), 27, order=3)[:n, :n], [((r * .55 * np.sin(a + 2.6 * r ** 1.2) + .5) * n).clip(0, n - 1), ((r * .55 * np.cos(a + 2.6 * r ** 1.2) + .5) * n).clip(0, n - 1)], order=1); q = (q - q.mean()) / q.std()
m = np.clip(.16 * q + .30 * np.clip(1 - r / .5, 0, 1) ** .7, 0, .9)[..., None]; C = col('#bd7a3c') * (1 - m) + col('#5a2a10') * m + .10 * np.clip(q - .8, 0, 1)[..., None] * col('#ffdf9f'); C *= (1 - .5 * np.exp(-((r - 1.) / .05) ** 2))[..., None]; C += (.16 * np.exp(-((r - .93) / .03) ** 2) * (.5 + .5 * np.sin(a * 40 + 6 * np.sin(a * 7))))[..., None] * col('#f4d08f')
for _ in range(260): b, t, s = g.uniform(.6, .95) ** .6, g.uniform(0, 6.3), g.uniform(.004, .014); d = np.hypot(x - b * np.cos(t), y - b * np.sin(t)); C += ((np.exp(-((d - s) / .003) ** 2) * .16) - (d < s) * .07)[..., None]
save(C, 'crema.png')
