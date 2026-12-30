"""the painted field of PINBALL "Night Swim": deep blue, rings of waves round a moon, small stars.   python info_pinball_prep.py <look> <folder>"""
import sys
from info_b6prep import *
from scipy import ndimage as nd
look, out = int(sys.argv[1]), sys.argv[2]; os.makedirs(out, exist_ok=True); s = Sheet(5); n = s.n; y, x = np.mgrid[0:n, 0:n].astype(np.float32); x, y = x / s.K - 240, 240 - y / s.K; R = np.hypot(x, y); a = np.arctan2(x, y); rng = np.random.default_rng(11)
P = [dict(n0='#071233', n1='#0c2a66', n2='#134a94', n3='#1c78b8', cor='#f2573c', cr='#ffe9c4'), dict(n0='#1c0b26', n1='#3d1247', n2='#6d1f63', n3='#a8386f', cor='#ffb03b', cr='#ffe9c4'), dict(n0='#06241f', n1='#0b4338', n2='#12695a', n3='#2a9a80', cor='#ff7a4d', cr='#fff0cf'), dict(n0='#120f12', n1='#2b2024', n2='#4f2a2c', n3='#8e3b32', cor='#ffb03b', cr='#ffe9c4')][look]; C = {k: rgb(v) for k, v in P.items()}
soft = lambda d, w=.35: np.clip(.5 - d / w * .5, 0, 1); im = np.ones((n, n, 3), np.float32) * C['n0']
# scallops of water: rows of round scales, bigger and paler to the edge
for k in range(9):
    r = 214 - k * 13.5; m = 20; wave = r - 7.5 * np.abs(np.sin(a * m + (k % 2) * np.pi / 2)); top = [C['n2'], C['n1']][k % 2] * (1 - .075 * k) + C['n0'] * .06 * k; ln = [C['n3'], C['n2']][k % 2] * (1 - .08 * k) + C['n0'] * .08 * k
    im = mixin(im, soft(R - wave), ln); im = mixin(im, soft(R - wave + 1.5), top)
# the quiet middle for the time: a wide smooth lens with a fine coral and cream frame
def lens(w, h, r): q = np.stack([np.abs(x) - w + r, np.abs(y) - h + r]); return np.hypot(np.maximum(q[0], 0), np.maximum(q[1], 0)) + np.minimum(np.maximum(q[0], q[1]), 0) - r
L = lens(177, 68, 64); im = mixin(im, soft(L), C['cr']); im = mixin(im, soft(L + 1.8), C['n0']); im = mixin(im, soft(L + 4.4), C['cor']); im = mixin(im, soft(L + 7.4), C['n0'])
# stars in the quiet field and rays round the caps
for X, Y in ((-104, 117), (104, 117), (-104, -117), (104, -117)):
    q = np.hypot(x - X, y - Y); b = np.arctan2(x - X, y - Y); im = mixin(im, soft(q - 53), C['n0']); im = mixin(im, soft(q - 51) * (np.abs(((b / (2 * np.pi) * 24) % 1) - .5) < .25), C['cor']); im = mixin(im, soft(q - 45), C['n0'])
im = mixin(im, soft(R - 224) * (R > 199), C['n0'], 1.); im = mixin(im, soft(np.abs(R - 198.5) - .9), C['cr'], .9)
save(im * (1 + .02 * cloudy(n, 1.5, 2))[..., None], out, 'field.png')
