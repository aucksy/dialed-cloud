"""prints for WIND ROSE: the cream card with its fine sea chart lines, and the net of light that waves throw on the floor of a bowl (true: light through a moving surface), without seams.   python info_windrose_prep.py <look> <folder>"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw
look, out = int(sys.argv[1]), sys.argv[2]; os.makedirs(out, exist_ok=True); hexa = lambda s: np.array([int(s[i:i + 2], 16) / 255 for i in (1, 3, 5)])
CREAM, LINE, INK = [('#f3ead6', '#8fb3c4', '#13264a'), ('#eef2f4', '#a5b6c8', '#3b1230'), ('#0f2342', '#4b6f9a', '#e9d9b0'), ('#e8efe4', '#94b79e', '#123a34')][look]
N, S = 2880, 6.; im = Image.new('L', (N, N), 0); d = ImageDraw.Draw(im); ik = Image.new('L', (N, N), 0); e = ImageDraw.Draw(ik); T = lambda a, r: (N / 2 + r * S * np.sin(np.radians(a)), N / 2 - r * S * np.cos(np.radians(a)))
for i in range(32): d.line([T(i * 11.25, 130), T(i * 11.25, 194)], fill=150 if i % 2 == 0 else 90, width=4)
# a chart: from each of 16 points on the ring thin lines run to other points
for i in range(16):
    for j in (5, 7): d.line([T(i * 22.5, 194), T((i + j) * 22.5, 194)], fill=62, width=3)
for r, w, f in ((131.5, 5, 255), (134, 3, 255), (194, 5, 255), (206, 6, 255)): e.ellipse([N / 2 - r * S, N / 2 - r * S, N / 2 + r * S, N / 2 + r * S], outline=f, width=w)
for i in range(180): e.line([T(i * 2, 194), T(i * 2, 206 if i % 5 == 0 else 200)], fill=255, width=7 if i % 5 == 0 else 4)
for i in range(36):
    if i % 2 == 0: e.polygon([T(i * 10 + q, r) for q, r in ((0, 200.5), (10, 200.5), (10, 206), (0, 206))], fill=255)
A = np.asarray(im.resize((N // 2, N // 2), Image.LANCZOS), float)[..., None] / 255; B = np.asarray(ik.resize((N // 2, N // 2), Image.LANCZOS), float)[..., None] / 255
rng = np.random.default_rng(3); g = rng.standard_normal((N // 2, N // 2, 1)); g = (g + np.roll(g, 1, 0) + np.roll(g, 1, 1)) / 3; c = hexa(CREAM) * (1 + .012 * g); c = c * (1 - A) + hexa(LINE) * A; c = c * (1 - B) + hexa(INK) * B; Image.fromarray((c.clip(0, 1) * 255).astype(np.uint8)).save(os.path.join(out, 'card.png'))
# the net of light: rays go down through a wavy surface; where many meet it is bright
def net(seed, n=1024, m=3):
    r = np.random.default_rng(seed); f = np.fft.fft2(r.standard_normal((n, n))); q = np.hypot(np.fft.fftfreq(n)[:, None], np.fft.fftfreq(n)[None]) * n; h = np.fft.ifft2(f * np.exp(-((q - 6.5) / 2.6) ** 2)).real; h /= h.std(); y, x = np.mgrid[:n * m, :n * m] / m; up = np.asarray(Image.fromarray(np.pad(h, 8, mode='wrap').astype(np.float32)).resize(((n + 16) * m, (n + 16) * m), Image.BICUBIC)); gy, gx = [v[8 * m:-8 * m, 8 * m:-8 * m] for v in np.gradient(up)]; k = n / 6.5 / 2 / np.pi; s = m * k * k * 1.15
    X, Y = (x + gx * s) % n, (y + gy * s) % n; H = np.histogram2d(Y.ravel(), X.ravel(), n, [[0, n], [0, n]])[0] / m ** 2; F = np.fft.fft2(H); H = np.fft.ifft2(F * np.exp(-(q / 100.) ** 2)).real; H = np.clip(H - .55, 0, 5); return (H / 3.0).clip(0, 1) ** .85
for i in (1, 2): Image.fromarray((net(i) * 255).astype(np.uint8)).save(os.path.join(out, f'net{i}.png'))
