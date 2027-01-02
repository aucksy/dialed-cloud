"""Paddock 2: the leather of the wheel (colour and height, over the whole dial) and the thin carbon ring.   python info_paddock2_prep.py <look> <folder>"""
import math, os, sys
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as blur
from scipy.spatial import cKDTree
look, out = int(sys.argv[1]), sys.argv[2]; os.makedirs(out, exist_ok=True); Q = 5; N = 480 * Q; exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'info_paddock_prep.py'), encoding='utf8').read(), 'weave', 'exec'), dict(__name__='weave'))
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255
HIDE, MARK = [('#8e532b', '#c41808'), ('#7a4526', '#f2efe6'), ('#23262b', '#ffc21a'), ('#1f4a38', '#e9e2cf')][look]
v = (np.arange(N, dtype=np.float32) + .5) / Q - 240; X, Y = np.meshgrid(v, -v); R = np.hypot(X, Y); A = np.degrees(np.arctan2(X, Y)) % 360; on = (R > 201) & (R < 242)
r = np.random.default_rng(3); M = 26000; a, q = r.uniform(0, 2 * np.pi, M), np.sqrt(r.uniform(199 ** 2, 243 ** 2, M)); d = cKDTree(np.column_stack([q * np.sin(a), q * np.cos(a)])).query(np.column_stack([X[on], Y[on]]).astype(np.float32), k=2)[0]
h = np.ones((N, N), np.float32); h[on] = np.clip((d[:, 1] - d[:, 0]) / .75, 0, 1) ** .6; h = blur(h, 1.0); soft = blur(r.standard_normal((N, N)).astype(np.float32), 40); soft /= soft.std()
C = np.broadcast_to(rgb(HIDE), (N, N, 3)).copy(); C *= (.86 + .14 * h + .018 * soft)[..., None]; H = .55 + .22 * h
arc = lambda c: np.abs((A - c + 180) % 360 - 180)                                                          # degrees away from c
hole = np.zeros((N, N), np.float32)                                                                       # fine holes where the hands lie, at 3 and 9
for c in (90, 270):
    rows = [212.5 + 4.1 * i for i in range(6)]
    for i, ro in enumerate(rows):
        s = math.degrees(4.6 / 222); k = np.round((A - c - (i % 2) * s / 2) / s); n = np.abs(k * s + (i % 2) * s / 2) < 24.5; da = np.radians(A - c - k * s - (i % 2) * s / 2) * ro; hole = np.maximum(hole, n * np.clip(1.35 - np.hypot(da, R - ro) / .85, 0, 1))
hole = np.clip(hole * 2.2, 0, 1); C *= (1 - .86 * hole)[..., None]; H -= .55 * hole
for c in (32, 148, 212, 328): g = np.radians(arc(c)) * R; H -= .5 * np.exp(-(g / .9) ** 2); H += .10 * np.exp(-((g - 3.4) / 2.) ** 2); C *= (1 - .55 * np.exp(-(g / .7) ** 2))[..., None]      # where two pieces of leather meet
g = np.radians(arc(0)) * R; k = np.clip((7.4 - g) * 2.5, 0, 1)[..., None]; C = C * (1 - k) + rgb(MARK) * (.80 + .20 * h[..., None]) * k; e = np.exp(-((g - 7.6) / .8) ** 2); H -= .5 * e; C *= (1 - .5 * e)[..., None]      # the mark at 12
Image.fromarray((C.clip(0, 1) * 255).astype(np.uint8)).save(os.path.join(out, 'hide.png'), compress_level=2); Image.fromarray((H.clip(0, 1) * 255).astype(np.uint8)).save(os.path.join(out, 'hide_h.png'), compress_level=2)
