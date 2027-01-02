"""old cream paper with fibres and a few brown spots.   python info_herbarium_prep.py <look> <folder>"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as nd
look, out = int(sys.argv[1]), sys.argv[2]; os.makedirs(out, exist_ok=True); g = np.random.default_rng(5); N = 1440
def cloud(s, seed): r = nd.gaussian_filter(np.random.default_rng(seed).normal(size=(N, N)), s, mode='wrap'); return r / r.std()
col = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]); y, x = np.mgrid[:N, :N] / N * 2 - 1; r = np.hypot(x, y)
C = np.broadcast_to(col('#f1e7d0'), (N, N, 3)).copy(); C *= (1 + .010 * cloud(70, 1) + .007 * cloud(14, 2) + .008 * cloud(1.1, 3))[..., None]; b = (np.clip((r - .70) / .32, 0, 1) ** 1.8 * (.8 + .18 * cloud(40, 4)))[..., None].clip(0, 1) * .34; C = C * (1 - b) + C * col('#c79a5c') * b
F = Image.new('L', (N, N), 0); d = ImageDraw.Draw(F)
for _ in range(1500): p, a, L = g.uniform(0, N, 2), g.uniform(0, 6.3), g.uniform(8, 42); q = [(p[0] + t * L * np.cos(a + t * g.uniform(-.5, .5)), p[1] + t * L * np.sin(a)) for t in np.linspace(0, 1, 6)]; d.line(q, fill=int(g.uniform(20, 110)), width=1)
f = np.asarray(F.filter(ImageFilter.GaussianBlur(.7)), float)[..., None] / 255 * .30; C = C * (1 - f) + col('#a98a5e') * f
S = np.zeros((N, N))
for _ in range(46): a, q, s = g.uniform(0, 6.3), g.uniform(.25, 1) ** .5, g.uniform(1.5, 8) ** 1.; S += g.uniform(.05, .28) * np.exp(-(((x - q * np.cos(a)) ** 2 + (y - q * np.sin(a)) ** 2) * (N / 2) ** 2 / (2 * s * s)))
S = S.clip(0, .5)[..., None]; C = C * (1 - S) + C * col('#b67c40') * S; Image.fromarray((C.clip(0, 1) * 255).astype(np.uint8)).save(os.path.join(out, 'sheet.png'))
