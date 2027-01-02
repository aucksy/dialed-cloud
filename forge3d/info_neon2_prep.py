"""the calm dark plaster behind the neon.   python info_neon2_prep.py <look> <folder>"""
import sys
from info_b6prep import *
from scipy import ndimage as nd
look, out = int(sys.argv[1]), sys.argv[2]; os.makedirs(out, exist_ok=True); n = 1600; y, x = np.mgrid[0:n, 0:n].astype(np.float32) / n * 640 - 320; y = -y
A, B, C = cloudy(n, 2.9, 1), cloudy(n, 2.1, 2), cloudy(n, 1.1, 3); base, hi = [('#33475a', '#5d7888'), ('#3a2430', '#5c3a48'), ('#14383a', '#2a5c5a'), ('#2a2648', '#453f70')][look]
rng = np.random.default_rng(5); h = np.zeros((n, n), np.float32)      # the hand of the plasterer: wide flat strokes, one over the other
for _ in range(420):
    cx, cy, a, L, W = rng.uniform(-330, 330), rng.uniform(-330, 330), rng.normal(20, 26), rng.uniform(35, 90), rng.uniform(12, 26); c, s = np.cos(np.radians(a)), np.sin(np.radians(a)); i0, i1, j0, j1 = [int(np.clip(v, 0, n)) for v in ((320 - cy - 100) * n / 640, (320 - cy + 100) * n / 640, (cx + 320 - 100) * n / 640, (cx + 320 + 100) * n / 640)]
    X, Y = x[i0:i1, j0:j1] - cx, y[i0:i1, j0:j1] - cy; u, v = X * c + Y * s, -X * s + Y * c + .0022 * (X * c + Y * s) ** 2; m = np.clip((1 - (np.abs(u) / L) ** 4 - (np.abs(v) / W) ** 6) * 3, 0, 1); q = rng.uniform(-.5, .5) + v / W * .32; h[i0:i1, j0:j1] = h[i0:i1, j0:j1] * (1 - m * .8) + q * m * .8
h = h + .10 * B + .05 * C; t = np.clip(.42 + .16 * A + .10 * B + .34 * h, 0, 1)[..., None]; im = rgb(base) * (1 - t) + rgb(hi) * t; im *= (1 + .03 * C)[..., None]; save(im, out, 'plaster.png'); q = nd.gaussian_filter(h, 1.); Image.fromarray((np.clip(.5 + q * .28, 0, 1) * 255).astype(np.uint8)).save(os.path.join(out, 'plaster_h.png'))
