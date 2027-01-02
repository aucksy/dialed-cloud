"""the evening sky and the branch that lie in the water.   python info_still_prep.py <look> <folder>"""
import sys
from info_b6prep import *
from scipy import ndimage as nd
look, out = int(sys.argv[1]), sys.argv[2]; os.makedirs(out, exist_ok=True); st = lambda a, b, x: (lambda q: q * q * (3 - 2 * q))(np.clip((x - a) / (b - a), 0, 1))
P = [dict(sky=('#0a1433', '#1c3468', '#56619c', '#c9849c', '#ffc6a4'), dark='#070914'), dict(sky=('#04120f', '#0d3330', '#2f6660', '#a9c0a0', '#f1e2b6'), dark='#030a08'), dict(sky=('#120a1e', '#33204c', '#6d4a80', '#cf8fa0', '#ffd0b0'), dark='#08040c'), dict(sky=('#0b1622', '#1f3a50', '#54788a', '#d09a7c', '#ffd2a0'), dark='#050506')][look]
# the sky: deep blue at the upper left, rose at the lower right, soft clouds that catch the last light from below
n = 1000; y, x = np.mgrid[0:n, 0:n].astype(np.float32) / n * 2 - 1; y = -y; g = x * .5 - y * .86; a = cloudy(n, 3.2, 21); b = nd.zoom(cloudy(n, 3.0, 27)[:, : n // 3 + 1], (1, 3), order=1)[:, :n]; f = cloudy(n, 2.3, 24); u = np.clip(.44 + .50 * g + .02 * a, 0, 1); c = np.array([rgb(v) for v in P['sky']])
def ramp(u): k = np.interp(u, (0, .26, .50, .72, .95), range(5)); i = np.minimum(k.astype(int), 3); f = (k - i)[..., None]; return c[i] * (1 - f) + c[i + 1] * f
im = ramp(u); d = .75 * b + .45 * a + .22 * f; m = st(.35, 1.7, d); lit = st(-.02, .05, nd.gaussian_filter(d, 5) - nd.gaussian_filter(np.roll(d, (-16, -9), (0, 1)), 5)); cl = ramp(np.clip(u + .10 + .20 * lit, 0, 1)); im = im * (1 - .8 * m[..., None]) + cl * .8 * m[..., None]; save(im, out, 'sky.png')
# one branch from the right, already soft, as the water shows it
n = 1440; from PIL import ImageDraw, ImageFilter; q = Image.new('L', (n, n), 0); d = ImageDraw.Draw(q); g = np.random.default_rng(15); X = lambda p: ((p[0] + 240) * n / 480, (240 - p[1]) * n / 480)
def leaf(p, a, L): t = np.linspace(0, np.pi, 14); w = L * .17 * np.sin(t); s = L * (1 - np.cos(t)) / 2; c_, s_ = np.cos(a), np.sin(a); o = [(p[0] + s[i] * c_ - k * w[i] * s_, p[1] + s[i] * s_ + k * w[i] * c_) for k, r in ((1, range(14)), (-1, range(13, -1, -1))) for i in r]; d.polygon([X(v) for v in o], fill=235)
def twig(p, a, L, w, deep):
    k = int(L / 2); p = np.array(p, float); bend = g.normal(0, .006)
    for i in range(k):
        f = i / k; a += bend + g.normal(0, .035); e = p + 2 * np.array([np.cos(a), np.sin(a)]); r = w * (1 - .75 * f) * n / 480 / 2; x0, y0 = X(e); d.line([X(p), X(e)], fill=255, width=max(2, int(r * 2))); d.ellipse((x0 - r, y0 - r, x0 + r, y0 + r), fill=255); p = e
        if deep and i > 8 and i % 13 == 6: twig(p, a + g.choice((-1, 1)) * g.uniform(.45, .8), L * g.uniform(.25, .42) * (1.1 - .4 * f), w * .5 * (1 - .4 * f), deep - 1)
        if deep < 2 and i > 4 and i % 5 == 2: leaf(p, a + g.choice((-1, 1)) * g.uniform(.5, .9), g.uniform(11, 17))
    leaf(p, a, 15)
twig((236, -52), np.radians(226), 250, 7.5, 2); al = np.asarray(q.filter(ImageFilter.GaussianBlur(1.5 * n / 480)), np.float32) / 255; o = np.zeros((n, n, 4), np.float32); o[..., :3] = rgb(P['dark']); o[..., 3] = al * .96; Image.fromarray((o * 255).astype(np.uint8), 'RGBA').save(os.path.join(out, 'branch.png'))
