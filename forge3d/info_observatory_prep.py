"""stone for OBSERVATORY: the pavement of pink sandstone in rings, the marble of the bowl with its engraved lines, a marble for the slabs, water.   python info_observatory_prep.py <look> <folder>"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
look, out = int(sys.argv[1]), sys.argv[2]; os.makedirs(out, exist_ok=True); N = 2000; S = N / 484; rng = np.random.default_rng(5)
hexa = lambda s: np.array([int(s[i:i + 2], 16) / 255 for i in (1, 3, 5)]); st = lambda a, b, x: (lambda q: q * q * (3 - 2 * q))(np.clip((x - a) / (b - a), 0, 1))
def fbm(beta, seed, n=N): f = np.fft.rfft2(np.random.default_rng(seed).standard_normal((n, n))); y, x = np.fft.fftfreq(n)[:, None], np.fft.rfftfreq(n)[None]; q = np.hypot(x, y); q[0, 0] = 1; g = q ** (-beta / 2); g[0, 0] = 0; a = np.fft.irfft2(f * g, (n, n)); return np.clip(.5 + a / a.std() * .2, 0, 1)
save = lambda a, f: Image.fromarray((a.clip(0, 1) * 255).astype(np.uint8)).save(os.path.join(out, f)); y, x = np.mgrid[:N, :N]; X, Y = (x + .5) / S - 242, 242 - (y + .5) / S; r = np.hypot(X, Y); a = np.degrees(np.arctan2(X, Y)) % 360; A, B, C = fbm(2.6, 1), fbm(1.7, 2), fbm(3.2, 3)
PINK = [['#c98a70', '#d2957a', '#c48369', '#d79e84'], ['#8f99a6', '#a3adb8', '#7f8a98', '#b5bec8'], ['#c9ab7a', '#d8bd8e', '#bb9c6a', '#e2caa0'], ['#6f6a78', '#827c8c', '#625d6b', '#938d9d']][look]
R = np.array([136, 148, 162, 177, 193, 209, 225, 243]); i = np.clip(np.searchsorted(R, r) - 1, 0, 6); w = 360 / np.array([48, 52, 58, 64, 70, 76, 82])[i]; t = (a / w + .5 * (i % 2)); j = np.floor(t).astype(int); h = ((i * 7919 + j * 104729) % 9973) / 9973.; e = np.minimum(np.minimum(r - R[i], R[i + 1] - r), np.minimum(t - j, 1 - (t - j)) * w * np.pi / 180 * r); joint = 1 - st(.25, .75, e)
c = np.stack([hexa(q) for q in PINK])[(h * 3.999).astype(int)] * (.96 + .08 * ((h * 37) % 1))[..., None]; c = c * (.84 + .32 * (A * .6 + B * .4))[..., None]; c = c * (1 - .42 * joint[..., None]); save(c, 'pave.png'); save((1 - joint) * .8 + .2 * B, 'pave_h.png')
vein = np.exp(-(np.abs(fbm(2.9, 7) - .5) / .012) ** 1.1) * st(.35, .75, C); base = hexa(['#f1ece2', '#eef1f3', '#f6efdf', '#e6e4ea'][look]); m = base * (1 - .10 * (A - .3))[..., None] * (1 - .26 * vein)[..., None]; save(m, 'marble.png')
# the bowl: rings and hour lines, with the hours as roman figures would be too much: long, middle and short lines
q = 4; im = Image.new('L', (N * 2, N * 2), 0); d = ImageDraw.Draw(im); T = lambda p: ((p[0] + 242) * S * 2, (242 - p[1]) * S * 2); P = lambda a_, r_: (r_ * np.sin(np.radians(a_)), r_ * np.cos(np.radians(a_)))
for k in range(60): d.line([T(P(k * 6, 98 if k % 5 else 34)), T(P(k * 6, 109))], fill=150 if k % 5 else 235, width=int((.42 if k % 5 else .75) * S * 2))
for rr, w_ in ((34, .8), (54, .45), (76, .45), (98, .7)): d.line([T(P(k, rr)) for k in np.linspace(0, 360, 400)], fill=210, width=int(w_ * S * 2), joint='curve')
L = np.asarray(im.resize((N, N), Image.LANCZOS), float) / 255; b = m * (1 - .72 * L[..., None] * (1 - hexa(['#5a3a30', '#22344a', '#4a3a20', '#3a2f55'][look]))); save(b, 'bowl.png'); save(1 - L * .9, 'bowl_h.png')
