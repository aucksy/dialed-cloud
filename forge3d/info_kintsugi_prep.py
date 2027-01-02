"""the mended plate as maps: height, gold, the way of the light through the seams, and the blue brush figures.   python info_kintsugi_prep.py <look> <folder>"""
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy import ndimage as nd
look, out = int(sys.argv[1]), sys.argv[2]; H = os.path.dirname(os.path.abspath(__file__)); os.makedirs(out, exist_ok=True); K = 4; N = 480 * K; g = np.random.default_rng(5); S = json.load(open(os.path.join(H, 'info_data', 'signs.json')))
v = (np.arange(N) + .5) / K - 240; X, Y = np.meshgrid(v, -v); R = np.hypot(X, Y)
soft = lambda s, seed: (lambda q: q / q.std())(nd.gaussian_filter(np.random.default_rng(seed).normal(size=(N // 4, N // 4)), s / 4 * K, mode='wrap'))
big = lambda q: nd.zoom(q, 4, order=1)
wx, wy = 8 * big(soft(18, 1)) + .8 * big(soft(4, 2)), 8 * big(soft(18, 3)) + .8 * big(soft(4, 4))
#        x     y    weight
SEEDS = [(-6, 176, 0), (112, 122, 0), (176, 10, 0), (128, -112, 0), (18, -168, 0), (-96, -138, 0), (-168, -28, 0), (-128, 104, 0), (30, 52, 26), (-44, -34, 20), (214, -84, 30), (-60, 212, 34)]
D = np.stack([np.hypot(X + wx - x, Y + wy - y) + w for x, y, w in SEEDS]); o = np.sort(D, 0); L = D.argmin(0); d = (o[1] - o[0]) / 2; wide = 2.5 + .8 * big(soft(9, 6)) .clip(-1.6, 1.6)
gold = np.clip((wide - d) * K / 2 + .5, 0, 1) * (R < 231); body = np.where(d < wide, np.sqrt(np.clip(1 - (d / wide) ** 2, 0, 1)), 0)
z = 13 * (R / 231) ** 4
for i in range(len(SEEDS)): a, b, c = g.normal(0, .010), g.normal(0, .010), g.normal(0, .5); z += (L == i) * (a * (X - SEEDS[i][0]) + b * (Y - SEEDS[i][1]) + c)
z = nd.gaussian_filter(z, 2.2); z -= .9 * np.exp(-np.clip(d - wide, 0, 99) / 1.6) * (d >= wide); z += body * (1.9 + .25 * big(soft(2.2, 8))); z += .10 * big(soft(14, 7)); edge = np.clip((R - 228) / 9, 0, 1); z -= 9 * edge ** 2
np.save(os.path.join(out, 'z.npy'), z[::2, ::2].astype(np.float32)); rim = np.clip(1.4 - np.abs(R - 229.5), 0, 1); gold = np.maximum(gold, rim); Image.fromarray((gold * 255).astype(np.uint8)).save(os.path.join(out, 'gold.png'))
# how far each point of the seams is from the place where the plate was hit
m = nd.zoom((d < wide + .4) & (R < 231), .25, order=0); far = np.zeros(m.shape); yy, xx = np.nonzero(m); k = np.argmin((xx - 234) ** 2 + (yy - 226) ** 2); w = np.zeros_like(m); w[yy[k], xx[k]] = True
for i in range(900):
    q = nd.binary_dilation(w, np.ones((3, 3)) if i % 2 else None, mask=m); far[q & ~w] = i + 1
    if (q == w).all(): break
    w = q
i = nd.distance_transform_edt(~w, return_distances=False, return_indices=True); far = nd.gaussian_filter(far[tuple(i)], 1.); print('longest way', far.max()); Image.fromarray((far / far.max() * 65535).astype(np.uint16)).save(os.path.join(out, 'way.png'))
# the glaze and the brush
base = np.array([(246, 243, 236), (28, 30, 34), (206, 224, 214), (240, 226, 222)][look], float); ink = [(28, 62, 134), (214, 190, 140), (34, 74, 72), (132, 44, 62)][look]; a = np.ones((N, N, 3)) * base; a += (big(soft(30, 9))[..., None] * 1.6 + np.random.default_rng(10).normal(0, .8, (N, N, 1)))
im = Image.new('L', (N, N)); dr = ImageDraw.Draw(im); P = lambda x, y: ((x + 240) * K, (240 - y) * K); F = lambda s: ImageFont.truetype(os.path.join(H, 'fonts', 'mincho_700.ttf'), int(s * K))
def write(t, x, y, s): dr.text(P(x, y), t, font=F(s), fill=255, anchor='mm', stroke_width=2, stroke_fill=255)
def sign(n, x, y, s):
    q = np.zeros((N, N), bool)
    for u in S[n]: t = Image.new('1', (N, N)); ImageDraw.Draw(t).polygon([P(x + s * p[0], y + s * p[1]) for p in u], fill=1); q ^= np.asarray(t)
    im.paste(255, mask=Image.fromarray((q * 255).astype(np.uint8)))
KIT = 'kit' in sys.argv or os.environ.get('GITHUB_REF_NAME', '').startswith('model/b1')      # for the watch: the glaze with its rings, no words
for s, t, x, y in () if KIT else (('sun', '21°', -2, 168), ('steps', '6432', 112, 122), ('heart', '68', 178, 12), ('mail', '2', 128, -112), ('event', '12:30', 20, -158), ('drop', '10%', -96, -134), ('battery', '78', -172, -24)): sign(s, x, y + 17, 25); write(t, x, y - 15, 32 if len(t) > 4 else 36)
if not KIT: write('WED', -124, 118, 27); write('17', -124, 88, 38)
for r_, w_ in ((221, 1.5), (217, .7)): q = np.asarray(im, float); q = np.maximum(q, 255 * np.clip((w_ - np.abs(R - r_)) * K / 2 + .5, 0, 1)); im = Image.fromarray(q.astype(np.uint8)); dr = ImageDraw.Draw(im)
q = np.asarray(im.filter(ImageFilter.GaussianBlur(1.6)), float) / 255; q = np.clip(q * (1.06 + .10 * big(soft(5, 12)) + .05 * big(soft(1.2, 13))), 0, 1)[..., None]; halo = np.asarray(im.filter(ImageFilter.GaussianBlur(9)), float)[..., None] / 255 * .10; q = np.clip(q * .95 + halo, 0, 1); a = a * (1 - q) + np.array(ink, float) * q; Image.fromarray(a.clip(0, 255).astype(np.uint8)).save(os.path.join(out, 'glaze_kit.png' if KIT else 'glaze.png'))
