"""frost ferns and the sun's flare for ALL WEATHER.   python info_allweather_prep.py <look> <folder>"""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
look, out = int(sys.argv[1]), sys.argv[2]; os.makedirs(out, exist_ok=True); N = 1600; K = N / 480
if look == 1:
    R = np.random.default_rng(5); im = Image.new('L', (N * 2, N * 2)); d = ImageDraw.Draw(im); q = lambda p: ((p[0] + 240) * K * 2, (240 - p[1]) * K * 2)

    def fern(x, y, a, L, w, deep):
        """a stem that bends a little, with leaves on both sides that get shorter to its tip"""
        n = max(4, int(L / 2.9)); bend = R.normal(0, .5) / n; P = [(x, y)]
        for i in range(n): a += bend + R.normal(0, .012); x += L / n * math.cos(a); y += L / n * math.sin(a); P.append((x, y))
        for i in range(n): t = i / n; d.line([q(P[i]), q(P[i + 1])], fill=int((105 + 50 * deep) * (.75 + .25 * (1 - t))), width=max(1, int(w * (1 - .75 * t) * K * 2)))
        if deep:
            for i in range(1, n):
                t = i / n; l = L * .36 * (1 - t) ** .8 * (.35 + .65 * min(1, t * 5)) * R.uniform(.75, 1.1)
                if l > 1.2:
                    for s in (1, -1): fern(*P[i], a - bend * (n - i) + s * 1.0, l, w * .5, deep - 1)
    for i in range(38):
        t = i / 38 * 2 * math.pi + R.normal(0, .05); low = .5 - .5 * math.sin(t + .5); side = abs(math.cos(t)) ** 2; L = R.uniform(18, 34) + R.uniform(.2, 1) * (70 * side + 22 * low); a = t + math.pi + R.normal(0, .42); fern(221 * math.cos(t), 221 * math.sin(t), a, L, 1.5, 3 if L > 40 else 2)
    y, x = np.mgrid[0:N, 0:N] / K - 240; r = np.hypot(x, y); a = np.asarray(im.resize((N, N), Image.LANCZOS), np.float32) / 255; soft = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(5 * K)), np.float32) / 255; g = np.asarray(Image.fromarray((R.random((N // 2, N // 2)) * 255).astype(np.uint8)).resize((N, N), Image.BICUBIC), np.float32) / 255
    a = np.clip(a * .95 + soft * .55 + np.clip((r - 188) / 34, 0, 1) ** 1.5 * .55 * (.6 + .6 * g), 0, .96); Image.fromarray((a * 255).astype(np.uint8)).save(f'{out}/frost.png')
if look in (0, 2):
    n = 960; y, x = np.mgrid[0:n, 0:n] / 2 - 240.; y = -y; c = np.zeros((n, n, 3)); sx, sy = -150, 168; r = np.hypot(x - sx, y - sy); t = np.arctan2(y - sy, x - sx)
    c += np.array([1, .78, .46]) * (np.exp(-r / 15) * 1. + np.exp(-r / 62) * .34)[..., None]; c += np.array([1, .7, .38]) * (np.exp(-r / 80) * .28 * np.abs(np.cos(t * 6 + .4)) ** 40)[..., None]
    for k, rr, v, col in ((.62, 15, .05, (1, .6, .25)), (1.25, 26, .05, (1, .75, .4)), (1.5, 9, .09, (.6, .9, .8)), (1.85, 38, .045, (1, .55, .3))):
        q = np.hypot(x - sx * (1 - k), y - sy * (1 - k)); c += np.array(col) * (v * np.clip((rr - q) / 1.5, 0, 1) * (.45 + .55 * (q / rr) ** 3))[..., None]
    Image.fromarray((np.clip(c, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)).save(f'{out}/flare.png')
