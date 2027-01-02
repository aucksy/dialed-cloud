"""canvas with sewn badges: each thread is drawn. Three layers (base, old = the 8, new = the 9): colour, height, and for the digits which stitch comes when.   python info_badges_prep.py <look> <folder>"""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy import ndimage as nd
look, out = int(sys.argv[1]), sys.argv[2]; BARE = os.path.basename(out) == 'bare'; HERE = os.path.dirname(os.path.abspath(__file__)); os.makedirs(out, exist_ok=True); K = 6; N = 480 * K; g = np.random.default_rng(4)
import json; S = json.load(open(os.path.join(HERE, 'info_data', 'signs.json')))
P = lambda x, y: ((x + 240) * K, (240 - y) * K); F = lambda f, s: ImageFont.truetype(os.path.join(HERE, 'fonts', f + '.ttf'), int(s * K)); rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)
Y, X = np.mgrid[0:N, 0:N].astype(np.float32); x, y = X / K - 240, 240 - Y / K
CANVAS, WHITE = [('#46523c', '#fbf5e6'), ('#22304d', '#f7f2e6'), ('#d8c7a2', '#3a2a22'), ('#1d1d20', '#f1e6cf')][look]
C = np.zeros((N, N, 3), np.float32); H = np.zeros((N, N), np.float32)
# the canvas: threads over and under each other
p = 2.5; i, j = np.floor(x / p), np.floor(y / p); u, v = (x / p - i) * 2 - 1, (y / p - j) * 2 - 1; over = (i + j) % 2 == 0; a, b = np.sqrt(np.clip(1 - (u * .95) ** 2, 0, 1)) * (.55 + .45 * np.cos(v * math.pi / 2)), np.sqrt(np.clip(1 - (v * .95) ** 2, 0, 1)) * (.55 + .45 * np.cos(u * math.pi / 2)); r1, r2 = g.normal(0, 1, 400), g.normal(0, 1, 400); H += np.where(over, a, b) * 1.1; slub = np.where(over, r1[(i + 200).astype(int)], r2[(j + 200).astype(int)]); C[:] = rgb(CANVAS); C *= (1 + .045 * slub + .10 * (np.where(over, a, b) - .7))[..., None]


def poly(Q): m = Image.new('L', (N, N)); ImageDraw.Draw(m).polygon([P(*q) for q in Q], fill=255); return np.asarray(m) > 127
def words(t, X0, Y0, s, f='manrope_800', wide=1.):
    q = Image.new('L', (N, N)); ImageDraw.Draw(q).text((N / 2, N / 2), t, font=F(f, s), fill=255, anchor='lm'); b = q.getbbox(); c = q.crop(b); c = c.resize((int(c.width * wide), c.height), Image.LANCZOS); m = Image.new('L', (N, N)); px, py = P(X0, Y0); m.paste(c, (int(px - c.width / 2), int(py - c.height / 2))); return np.asarray(m) > 127


def satin(m, color, tall=2.2, thread=1.0, longest=30, order=None, down=True, seed=1, way=None):
    """fills a shape with shining stitches that go across it from edge to edge; gives colour, height, mask"""
    r = np.random.default_rng(seed); box = np.nonzero(m); y0, y1, x0, x1 = box[0].min() - 12, box[0].max() + 13, box[1].min() - 12, box[1].max() + 13; q = m[y0:y1, x0:x1]; f = q.astype(np.float32); s = nd.gaussian_filter(f, 2.6 * K / 2); gy, gx = np.gradient(s); e = q & ~nd.binary_erosion(q); ey, ex = np.nonzero(e); k = r.permutation(len(ey)); used = set(); L = []
    for t in k:
        Y_, X_ = int(ey[t]), int(ex[t]); c = (int(Y_ / (thread * K * .52)), int(X_ / (thread * K * .52)))
        if c in used: continue
        used.add(c); dx, dy = gx[Y_, X_], gy[Y_, X_]; n = math.hypot(dx, dy) + 1e-9; dx, dy = way or (dx / n, dy / n); d = 2.
        while d < longest * K and 0 <= int(Y_ + dy * d) < q.shape[0] and 0 <= int(X_ + dx * d) < q.shape[1] and q[int(Y_ + dy * d), int(X_ + dx * d)]: d += 1.5
        if d < longest * K and d > 3.5: L.append((X_ - dx * 2, Y_ - dy * 2, X_ + dx * (d + 1), Y_ + dy * (d + 1)))
    if longest == 23:                                                                   # below the big stitches lies an even layer, so no corner stays open
        for Y_ in np.arange(0, q.shape[0], thread * K * .8):
            z = q[int(Y_)].astype(int); a_ = np.nonzero(np.diff(np.concatenate([[0], z, [0]])))[0]; L = [(u_ - 2, Y_, v_ + 2, Y_, 9 * K * (1 if down else -1)) for u_, v_ in zip(a_[::2], a_[1::2])] + L
    if order is not None: L.sort(key=lambda t: (t[1] + t[3] - (t[4] if len(t) > 4 else 0)) * (1 if down else -1))
    L = [t[:4] for t in L]
    h, c, o = Image.new('L', (q.shape[1], q.shape[0]), 60), Image.new('L', (q.shape[1], q.shape[0]), 128), Image.new('L', (q.shape[1], q.shape[0])); dh, dc, do = ImageDraw.Draw(h), ImageDraw.Draw(c), ImageDraw.Draw(o); w = thread * K
    for n, t in enumerate(L):
        for ww, z in ((1.0, 95), (.72, 165), (.40, 215), (.16, 240)): dh.line(t, fill=z, width=max(1, round(w * ww)))
        dc.line(t, fill=int(128 + r.normal(0, 12)), width=round(w)); order is not None and do.line(t, fill=int(1 + 253 * n / len(L)), width=round(w * 1.15))
    full = nd.binary_dilation(q, iterations=2); puff = np.sqrt(np.clip(nd.distance_transform_edt(full) / (4.2 * K), 0, 1)); hh = puff * tall + (np.asarray(h, np.float32) / 255 - .5) * .75; cc = rgb(color)[None, None] * (1 + (np.asarray(c, np.float32)[..., None] / 128 - 1) * .55 + (np.asarray(h, np.float32)[..., None] / 255 - .7) * .22); al = nd.gaussian_filter(full.astype(np.float32), 1.0)
    return (slice(y0, y1), slice(x0, x1)), cc, hh, al, (np.asarray(o) if order is not None else None)


def put(q, base=0.): s, cc, hh, al, _ = q; C[s] = C[s] * (1 - al[..., None]) + cc * al[..., None]; H[s] = H[s] * (1 - al) + (hh + base) * al


def badge(Q, fill, edge, a=0., tall=2.4):
    """a badge: a field of even stitches and a thick sewn edge"""
    m = poly(Q); d = nd.distance_transform_edt(m) / K - nd.distance_transform_edt(~m) / K; sh = np.exp(-np.clip(-d - 3, 0, 50) / 3.) * (d < 0); C[:] *= (1 - .35 * sh)[..., None]; t = math.radians(a); s, l = x * math.cos(t) + y * math.sin(t), -x * math.sin(t) + y * math.cos(t); row = np.floor(l / .95); f = l / .95 - row; n = ((s / 7.5 + row * .37) % 1); h = np.sqrt(np.clip(1 - (2 * f - 1) ** 2, 0, 1)) * (1 - .55 * np.exp(-((n - .5) / .05) ** 2)); jit = g.normal(0, 1, 2000)[(row + 1000).astype(int) % 2000]; al = np.clip(d * K / 2 + .5, 0, 1)
    C[:] = C * (1 - al[..., None]) + al[..., None] * rgb(fill) * (1 + .05 * jit + .16 * (h - .7))[..., None]; H[:] = H * (1 - al) + al * (tall + .45 * h)
    ring = nd.binary_dilation(m, iterations=int(2.4 * K)) & ~nd.binary_erosion(m, iterations=int(2.6 * K)); put(satin(ring, edge, 2.6, 1.25, 9, seed=int(abs(Q[0][0]) + 7)), tall - .3)


rr = lambda w, h, r, X0, Y0, n=10: [(X0 + sx * (w / 2 - r) + r * math.cos(t), Y0 + sy * (h / 2 - r) + r * math.sin(t)) for sx, sy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for t in np.radians(np.linspace(a0, a0 + 90, n))]
T = np.linspace(0, 2 * math.pi, 160, endpoint=False); disc = lambda r, X0, Y0: [(X0 + r * math.cos(t), Y0 + r * math.sin(t)) for t in T]
RED, YEL, BLU, GRN, CRM, ORA, INK, TEA = '#c93a32', '#f2b134', '#2f6fae', '#3f8f5c', '#f3e8cf', '#e2743a', '#26303c', '#1f7f82'
badge([(-122 + (43 + 6 * math.cos(10 * t)) * math.cos(t), 116 + (43 + 6 * math.cos(10 * t)) * math.sin(t)) for t in T], YEL, ORA, 20); BARE or put(satin(words('21°', -119, 116, 40), INK, 1.5, .95), 2.6)
badge([(122 + 2.95 * 16 * math.sin(t) ** 3, 119 + 2.95 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))) for t in T], RED, '#8f1f22', -20); BARE or put(satin(words('68', 122, 122, 38), WHITE if look != 2 else '#fff6e6', 1.5, .95), 2.6)
badge(rr(94, 78, 12, 0, 152), CRM, RED, 0); m = poly(rr(82, 20, 3, 0, 175)); put(satin(m, RED, 1.0, 1., 99, seed=9, way=(0., 1.)), 2.5); BARE or put(satin(words('WED', 0, 175, 19), CRM, 1.2, .8), 3.7); BARE or put(satin(words('17', 0, 143, 44), INK, 1.5, .95), 2.6)
badge(rr(80, 56, 5, -160, -92), CRM, BLU, 0); put(satin(poly([(-194, -72), (-160, -99), (-126, -72), (-126, -76), (-160, -104), (-194, -76)]), BLU, 1., .9), 2.5)
put(satin(poly(disc(15, -132, -112)), RED, 1.4, 1., 34, seed=12), 2.6); BARE or put(satin(words('2', -132, -112, 25), '#fff6e6', 1.2, .85), 3.9)
hexa = [(-56 + 50 * math.sin(math.radians(t)), -147 + 50 * math.cos(math.radians(t))) for t in range(0, 360, 60)]; badge(hexa, TEA, YEL, 30)
for q, c in (([(-92, -140), (-66, -112), (-56, -122), (-44, -108), (-20, -140)], CRM),): put(satin(poly(q), c, 1.2, 1., 99, seed=14, way=(0., 1.)), 2.6)
BARE or put(satin(words('6432', -56, -158, 31), '#fff6e6', 1.4, .85), 2.7)
badge([(54 - 33, -183), (54 - 33, -121), (54 - 24, -112), (54 - 13, -112), (54 - 13, -104), (54 + 13, -104), (54 + 13, -112), (54 + 24, -112), (54 + 33, -121), (54 + 33, -183), (54 + 24, -192), (54 - 24, -192)], GRN, CRM, 90); BARE or put(satin(words('78', 54, -150, 40), '#fff6e6', 1.5, .95), 2.6)
dq = [(158 + 33 * math.sin(t) * (1 if math.cos(t) < .25 else max(0., (1 - (math.cos(t) - .25) / .75)) ** .62), -104 + (33 * math.cos(t) if math.cos(t) < .25 else 8 + 46 * (math.cos(t) - .25) / .75)) for t in T]; badge(dq, BLU, '#bfe0ee', 60); BARE or put(satin(words('10%', 158, -107, 25), '#fff6e6', 1.3, .85), 2.6)
# the time, sewn into the canvas
XS = (-128, -48, 48, 128)
for t, X0 in zip('' if BARE else '100', XS): put(satin(words(t, X0, 8, 122, 'manrope_800', .95), WHITE, 3.6, 1.25, 23, seed=30 + int(abs(X0))), .6)
for Y0 in () if BARE else (30, -14): put(satin(poly(disc(7.6, 0, Y0)), WHITE, 2.8, 1.1, 30, seed=50), .6)


def save(n, c, h):
    Image.fromarray(((nd.gaussian_filter(h, 2) > 1.5) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2)).save(os.path.join(out, n + '_r.png'))
    c = Image.fromarray(c.clip(0, 255).astype(np.uint8)); c.save(os.path.join(out, n + '.png')); low = nd.gaussian_filter(h, .8 * K); np.save(os.path.join(out, n + '_z.npy'), nd.zoom(low, 1 / 3, order=1).astype(np.float32)); Image.fromarray(((h - low) * 60 + 128).clip(0, 255).astype(np.uint8)).save(os.path.join(out, n + '_h.png'))


save('basep' if BARE else 'base', C, H)
for n, t, down in [(f'dig{t}', t, True) for t in '0123456789'] if BARE else (('old', '8', False), ('new', '9', True)):
    s, cc, hh, al, o = satin(words(t, XS[3], 8, 122, 'manrope_800', .95), WHITE, 3.6, 1.25, 23, True, down, 77); c, h, w = np.zeros((N, N, 3), np.float32) + rgb(WHITE), np.zeros((N, N), np.float32), np.zeros((N, N), np.uint8); c[s] = cc; h[s] = hh + .6; o = np.where(al > .5, np.maximum(o, 1), 0); w[s] = o; save(n, c, h); Image.fromarray(w).save(os.path.join(out, n + '_o.png'))
if BARE:                                                                                # for the watch: no words, each figure alone, the two dots alone
    c, h, w = np.zeros((N, N, 3), np.float32) + rgb(WHITE), np.zeros((N, N), np.float32), np.zeros((N, N), np.uint8)
    for Y0 in (30, -14): s, cc, hh, al, _ = satin(poly(disc(7.6, 0, Y0)), WHITE, 2.8, 1.1, 30, seed=50); c[s] = cc; h[s] = hh + .6; w[s] = np.where(al > .5, 255, 0)
    save('dots', c, h); Image.fromarray(w).save(os.path.join(out, 'dots_o.png'))
else: del C, H; import subprocess; subprocess.run([sys.executable, __file__, str(look), os.path.join(out, 'bare')], check=True)
