"""wow_prep_prism.py: the rainbows for wow_prism.py, for a lamp in three places. The same light as suncatcher() in wow_prep7.py"""
from wow_prep7 import *


def rays(n, turn=0.):
    x, y = grid(n, 240.); L = np.zeros((n, n, 3), np.float32); w1, w2 = fbm(n, 5, 71, 3), fbm(n, 2.5, 72, 3); g = np.random.default_rng(4)
    spec = lambda t: np.stack([np.exp(-((t - .20) / .17) ** 2) + .28 * np.exp(-((t - .97) / .10) ** 2), .92 * np.exp(-((t - .45) / .165) ** 2), 1.05 * np.exp(-((t - .74) / .175) ** 2)], -1)
    for i in range(12):
        a = i * 30; p = np.array([186 * math.sin(math.radians(a)), 186 * math.cos(math.radians(a))]); A = 128 + g.uniform(-9, 9) + turn; T = np.array([math.sin(math.radians(A)), math.cos(math.radians(A))]); N = np.array([T[1], -T[0]]); X, Y = x - p[0], y - p[1]; s = X * T[0] + Y * T[1]; q = X * N[0] + Y * N[1]; S = s + 3 * w2; w = 13 + .115 * np.maximum(s, 0); t = (q + 1.2 * w1) / (2 * w) + .5; len_ = 150 + g.uniform(-15, 20)
        f = smooth(2, 34, S) * np.exp(-np.maximum(S - 26, 0) / (len_ * .42)) * (1 - smooth(len_ * .85, len_ * 1.5, S)); stripes = 1 + .13 * np.sin(t * 34 + i) + .07 * np.sin(t * 71 + 2 * i); env = smooth(-.12, .10, t) * (1 - smooth(.92, 1.14, t)); L += spec(t) * (f * env * stripes * g.uniform(.85, 1.1))[..., None]
        c = np.exp(-(q / 2.2) ** 2) * smooth(1, 8, s) * np.exp(-np.maximum(s - 6, 0) / 16) * .5; L += c[..., None] * np.array([1., .95, .85])
    return L


def prismface(out, look):
    for d in ('', -40, 0, 40):
        L = rays(int(2000 * QK), float(d or 0)); save(out, f'light{d}.png', np.clip(L * .80, 0, 1) ** (1 / 2.2) * 255 + np.random.default_rng(1).uniform(-.5, .5, L.shape))
