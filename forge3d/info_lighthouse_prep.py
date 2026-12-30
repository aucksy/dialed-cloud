"""prints for LIGHTHOUSE: the foam round the rock and the eight stones, the sea as a height field without seams, the beam, small rainbows from the prisms, the white paint of the stones.   python info_lighthouse_prep.py <look> <folder>"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
look, out = int(sys.argv[1]), sys.argv[2]; os.makedirs(out, exist_ok=True); N = 1500; hexa = lambda s: np.array([int(s[i:i + 2], 16) / 255 for i in (1, 3, 5)]); st = lambda a, b, x: (lambda q: q * q * (3 - 2 * q))(np.clip((x - a) / (b - a), 0, 1))
def fbm(beta, seed, n=N, lo=0): f = np.fft.rfft2(np.random.default_rng(seed).standard_normal((n, n))); y, x = np.fft.fftfreq(n)[:, None], np.fft.rfftfreq(n)[None]; q = np.hypot(x, y); q[0, 0] = 1; g = np.maximum(q, lo / n) ** (-beta / 2); g[0, 0] = 0; a = np.fft.irfft2(f * g, (n, n)); return np.clip(.5 + a / a.std() * .2, 0, 1)
save = lambda a, f: Image.fromarray((a.clip(0, 1) * 255).astype(np.uint8)).save(os.path.join(out, f)); y, x = np.mgrid[:N, :N]; X, Y = (x + .5) / N * 500 - 250, 250 - (y + .5) / N * 500; r = np.hypot(X, Y); a = np.degrees(np.arctan2(X, Y)) % 360
# the sea: short steep waves on long ones, wind from the north-west
def sea(seed, k0, n=1024):
    g = np.random.default_rng(seed); f = np.fft.fft2(g.standard_normal((n, n))); fy, fx = np.fft.fftfreq(n)[:, None] * n, np.fft.fftfreq(n)[None] * n; q = np.hypot(fx, fy) + 1e-6; c = np.abs((fx * .8 + fy * .6) / q); S = np.where(q > .5, q ** -3.4 * np.exp(-(k0 / q) ** 2), 0) * (.12 + c ** 4) * np.exp(-(q / 150) ** 2); h = np.fft.ifft2(f * np.sqrt(S)).real; h /= h.std(); y, x = np.mgrid[:n, :n]; gy, gx = np.gradient(h); L = n / k0 / 9
    X, Y = x - gx * L * 1.3, y - gy * L * 1.3; h = nd.map_coordinates(h, [Y, X], order=1, mode='grid-wrap'); return np.clip(.5 + h * .16, 0, 1)
save(sea(1, 7), 'sea1.png'); save(sea(5, 11), 'sea2.png')
# the outlines of rock and stones (the same as in the scene) as a distance to the nearest edge
M = np.zeros((N, N), bool); g = fbm(2.6, 11); rock = 125 + 11 * (g - .5) * 2; M |= r < rock; d8 = (a + 22.5) % 45 - 22.5; tan = r * np.sin(np.radians(d8)); rad = r * np.cos(np.radians(d8)); M |= (r > 143.5) & (r < 212) & (np.abs(tan) < r * np.sin(np.radians(22.5)) - 10)
d = nd.distance_transform_edt(~M) * 500 / N; A, B, C = fbm(1.9, 2), fbm(2.4, 3), fbm(1.2, 4); edge = 1 - st(1.0, 5.5 + 5 * (B - .4), d); line = np.exp(-((d - 7.5 - 7 * (B - .5)) / 1.0) ** 2) * st(.42, .62, A); lace = np.exp(-(np.abs(fbm(2.5, 8) - .5) / .02)) * (1 - st(3, 15, d)); al = np.clip(edge * (.62 + .5 * st(.35, .6, A)) + .7 * line + .55 * lace, 0, 1) * (~M | (d < 1)); al = nd.gaussian_filter(al, .8); im = np.dstack([np.full((N, N), 1.), np.full((N, N), 1.), np.full((N, N), 1.), al]); save(im, 'foam.png')
crest = np.exp(-(np.abs(fbm(2.3, 21) - .5) / .010)) * st(.60, .78, fbm(2.4, 22)) * st(4, 10, d); save(np.dstack([np.ones((N, N, 3)), nd.gaussian_filter(crest * .75, .6)[..., None]]), 'crest.png')
# the beam to the north: a hot middle, soft sides, weaker far away
da = (a + 180) % 360 - 180; hot = np.exp(-(da / 3.2) ** 2) * .85 + np.exp(-(da / 8.5) ** 2) * .42; k = hot * st(36, 52, r) * (1 - .35 * st(60, 250, r)) * (1 - .62 * st(126, 148, r) * (1 - st(206, 216, r))) * (.93 + .14 * fbm(2.2, 31)); W = hexa(['#ffc46a', '#fff0d0', '#ffd98a', '#ffb0a0'][look]); save(k[..., None] * W + (k ** 3)[..., None] * (1 - W) * .5, 'beam.png')
# rainbows: short bent bands of split light
R = np.zeros((N, N, 3)); hue = np.array([[1, .05, .05], [1, .45, 0], [1, .95, .05], [.1, .9, .2], [.05, .55, 1], [.35, .1, 1]])
for c, r0, w_, L in ((20, 158, 12, 8), (70, 196, 12, 7), (113, 156, 12, 9), (160, 200, 12, 6), (203, 157, 12, 8), (249, 198, 12, 7), (292, 156, 12, 9), (338, 199, 12, 6), (40, 88, 10, 11), (128, 84, 10, 12), (262, 86, 10, 11)):
    u = (r - r0 - .02 * (((a - c + 180) % 360 - 180) * 2.2) ** 2) / (w_ * .72) + .5; v = np.exp(-((((a - c + 180) % 360) - 180) / L) ** 4); i = np.clip(u * 5, 0, 5); j = np.floor(i).astype(int).clip(0, 4); t = (i - j)[..., None]; R += (hue[j] * (1 - t) + hue[j + 1] * t) * (v * st(0, .12, u) * (1 - st(.88, 1, u)))[..., None]
save(nd.gaussian_filter(R, (2.6, 2.6, 0)), 'rain.png')
P = hexa(['#f4f3ee', '#f1f5f6', '#f6efe2', '#f2eef4'][look]) * (.955 + .09 * (A * .4 + C * .3 + B * .3))[..., None]; dirt = st(.60, .80, fbm(2.2, 41)) * .035; save(P * (1 - dirt)[..., None], 'paint.png')
