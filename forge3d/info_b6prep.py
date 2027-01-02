"""info_b6prep.py: drawing helpers for the prep scripts of batch 6 (numbers and PIL only)"""
import json, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); SIGNS = json.load(open(os.path.join(HERE, 'info_data', 'signs.json')))
rgb = lambda s: np.array([int(s[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32)


class Sheet:
    """a drawing board of 480 x 480 units with K dots for each unit; every mask is 0 .. 1"""
    def __init__(s, K=5): s.K, s.n = K, int(480 * K)
    def px(s, P): return [((240 + p[0]) * s.K, (240 - p[1]) * s.K) for p in P]
    def new(s): return Image.new('L', (s.n, s.n), 0)
    def out(s, im): return np.asarray(im, np.float32) / 255
    def poly(s, L, im=None):
        """even and odd: an outline inside another one is a hole"""
        from PIL import ImageChops
        im = im or s.new()
        for P in L: q = s.new(); ImageDraw.Draw(q).polygon(s.px(P), fill=255); im = ImageChops.difference(im, q)
        return im
    def sign(s, name, x, y, size, im=None): return s.poly([[(x + p[0] * size, y + p[1] * size) for p in P] for P in SIGNS[name]], im)
    def words(s, t, x, y, high, font, im=None, align='C', gap=0.):
        """words whose capitals are `high` units high, middle at x, y"""
        f = ImageFont.truetype(os.path.join(HERE, 'fonts', font + '.ttf'), 1000); b = f.getbbox('H'); f = ImageFont.truetype(os.path.join(HERE, 'fonts', font + '.ttf'), 1000 * high * s.K / (b[3] - b[1])); im = im or s.new(); d = ImageDraw.Draw(im); h = f.getbbox('H'); w = [f.getlength(c) + gap * s.K for c in t] if gap else [f.getlength(t)]; W = sum(w) - gap * s.K; X = (240 + x) * s.K - {'C': W / 2, 'L': 0, 'R': W}[align]; Y = (240 - y) * s.K - (h[1] + h[3]) / 2
        for c, q in zip(t if gap else [t], w): d.text((X, Y), c, fill=255, font=f); X += q
        return im


def cloudy(n, beta=2., seed=0, low=0):
    """an even noise that fits its own edges, middle 0, spread 1"""
    f = np.fft.rfft2(np.random.default_rng(seed).standard_normal((n, n))); y, x = np.fft.fftfreq(n)[:, None], np.fft.rfftfreq(n)[None]; q = np.hypot(x, y); q[0, 0] = 1; g = q ** (-beta / 2) * (q > low / n); g[0, 0] = 0; a = np.fft.irfft2(f * g, (n, n)); return (a / a.std()).astype(np.float32)


def mixin(im, mask, color, k=1.): m = (mask * k)[..., None]; return im * (1 - m) + np.asarray(color, np.float32) * m
def save(im, out, f): Image.fromarray((np.clip(im, 0, 1) * 255 + .5).astype(np.uint8)).save(os.path.join(out, f))
