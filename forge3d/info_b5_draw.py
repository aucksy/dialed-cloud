"""the printing shop of batch 5 (paper, passport, blueprint, barograph): ink masks in dial units (0,0 = the middle, y goes up, 480 wide), rough ink, paper fibres. Used only by the prep files."""
import json, math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy.ndimage import gaussian_filter as blur, map_coordinates, zoom
HERE = os.path.dirname(os.path.abspath(__file__)); SIGNS = json.load(open(os.path.join(HERE, 'info_data', 'signs.json')))
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255
_f = {}
def font(n, s): return _f.setdefault((n, round(s, 1)), ImageFont.truetype(os.path.join(HERE, 'fonts', n + '.ttf'), s))


class Ink:
    """one plate of ink: a mask 0 .. 1, w x h units round cx,cy with q points for one unit (drawn 2 times finer)"""
    def __init__(s, q=4, w=480, h=None, cx=0, cy=0): s.q, s.w, s.h, s.cx, s.cy, s.k = q, w, h or w, cx, cy, q * 2; s.im = Image.new('L', (int(s.w * s.k), int(s.h * s.k)), 0); s.d = ImageDraw.Draw(s.im)
    def P(s, p): return [((x - s.cx + s.w / 2) * s.k, (s.h / 2 - y + s.cy) * s.k) for x, y in p]
    def poly(s, p, v=255): s.d.polygon(s.P(p), fill=v)
    def line(s, p, w=1., v=255, close=False):
        p = list(p); q = s.P(p + [p[0]] if close else p); s.d.line(q, fill=v, width=max(1, round(w * s.k)), joint='curve'); r = w * s.k / 2
        if w > .8: [s.d.ellipse((a - r, b - r, a + r, b + r), fill=v) for a, b in ((q[0], q[-1]) if len(q) > 1 else q[:1])]
    def oval(s, x, y, rx, ry=None, v=255): s.poly([(x + rx * math.cos(a), y + (ry or rx) * math.sin(a)) for a in np.linspace(0, 2 * np.pi, 160)], v)
    def ring(s, x, y, r, w=1., v=255, a0=0, a1=360, ry=None): s.line([(x + r * math.sin(a), y + (ry or r) * math.cos(a)) for a in np.radians(np.linspace(a0, a1, max(3, int(abs(a1 - a0) * .8))))], w, v)
    def sign(s, n, x, y, size, v=255):
        m = np.zeros((s.im.height, s.im.width), bool)
        for c in SIGNS[n]: j = Image.new('1', s.im.size); ImageDraw.Draw(j).polygon(s.P([(x + a * size, y + b * size) for a, b in c]), fill=1); m ^= np.asarray(j)
        s.im.paste(v, mask=Image.fromarray((m * 255).astype(np.uint8)))
    def text(s, t, x, y, size, f, v=255, align='m', gap=0., a=0., wide=1., fat=0.):
        """y = the middle of the capital letters; wide = how broad, fat = extra weight in units"""
        F = font(f, size * s.k); L = [F.getlength(c) for c in t]; K = [F.getlength(t[:i + 1]) - F.getlength(t[:i]) for i in range(len(t))]; W = sum(K) + gap * s.k * (len(t) - 1); b = F.getbbox('H', anchor='ls'); m = int(size * s.k * .5); im = Image.new('L', (int(W) + 2 * m, int(size * s.k * 1.7)), 0); d = ImageDraw.Draw(im); X, Y = m, int(size * s.k * 1.15)
        for c, k in zip(t, K): d.text((X, Y), c, font=F, fill=255, anchor='ls', stroke_width=round(fat * s.k)); X += k + gap * s.k
        if wide != 1: im = im.resize((int(im.width * wide), im.height), Image.LANCZOS); m *= wide; W *= wide
        ox = {'m': m + W / 2, 'l': m, 'r': m + W}[align]; oy = Y + b[1] / 2; (px, py), = s.P([(x, y)])
        if a: c_, s_ = math.cos(math.radians(a)), math.sin(math.radians(a)); im2 = Image.new('L', s.im.size); im = im.transform(s.im.size, Image.AFFINE, (c_, s_, ox - c_ * px - s_ * py, -s_, c_, oy + s_ * px - c_ * py), Image.BICUBIC); s.im.paste(v, (0, 0), im)
        else: s.im.paste(v, (int(px - ox), int(py - oy)), im)
        return W / s.k
    def out(s, a=0.):
        im = s.im.rotate(-a, Image.BICUBIC) if a else s.im
        return np.asarray(im.resize((int(s.w * s.q), int(s.h * s.q)), Image.LANCZOS), np.float32) / 255


def cloud(shape, size, seed, stretch=(1, 1), n=4):
    """soft noise, mean 0, about -1 .. 1; size = points of its largest patches"""
    R = np.random.default_rng(seed); z = np.zeros(shape, np.float32)
    for i in range(n): c = [max(2, int(math.ceil(d * 2 ** i / size / s)) + 3) for d, s in zip(shape, stretch)]; g = R.standard_normal(c).astype(np.float32); y, x = np.meshgrid(np.linspace(1, c[0] - 2, shape[0]), np.linspace(1, c[1] - 2, shape[1]), indexing='ij'); z += map_coordinates(g, [y, x], order=1 if i > 2 else 3, mode='nearest') / 1.7 ** i
    return z / z.std() / 1.6


def fibres(N, seed, count, length=60, wide=1):
    """the threads that you see in rough paper"""
    R = np.random.default_rng(seed); im = Image.new('L', (N, N), 0); d = ImageDraw.Draw(im)
    for _ in range(count):
        p = R.uniform(0, N, 2); a = R.uniform(0, 7); q = [tuple(p)]
        for _ in range(6): a += R.normal(0, .35); p = p + length / 6 * np.array((math.cos(a), math.sin(a))) * R.uniform(.4, 1.4); q.append(tuple(p))
        d.line(q, fill=int(R.uniform(60, 255)), width=wide)
    return blur(np.asarray(im, np.float32) / 255, .7)


def bite(m, seed, rough=.18, size=5):
    """ink that runs a little into the fibres: the edge is no longer sharp"""
    s = blur(m, 1.1) + rough * cloud(m.shape, size, seed, n=2) * np.clip(blur(m, 2.2) * 4, 0, 1); return np.clip((s - .5) * 3.2 + .5, 0, 1)


def save(a, f): Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(f, compress_level=2)
lay = lambda base, ink, k: base * (1 - k[..., None]) + np.asarray(ink, np.float32) * k[..., None]
