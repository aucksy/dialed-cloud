"""watercolour paper with the time, painted wet: base (10:0), old (8), new (9), the way of the brush in the 9, and the grain of the paper.   python info_paintbox_prep.py <look> <folder>"""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy import ndimage as nd
look, out = int(sys.argv[1]), sys.argv[2]; H = os.path.dirname(os.path.abspath(__file__)); os.makedirs(out, exist_ok=True); W = 290; K = 7; N = W * K      # the field 260 x 260 round the middle
def soft(s, seed): q = nd.gaussian_filter(np.random.default_rng(seed).normal(size=(N // 2, N // 2)), s * K / 2, mode='wrap'); return nd.zoom(q / q.std(), 2, order=1)
Y, X = np.mgrid[0:N, 0:N] / K - W / 2; PAINT = [((38, 74, 168), (118, 52, 156)), ((206, 26, 74), (238, 122, 18)), ((16, 140, 150), (206, 84, 160)), ((168, 62, 20), (62, 44, 92))][look]
paper = 246 + 2.2 * soft(.5, 1) + 1.2 * soft(3, 2); paper = np.stack([paper, paper * .99, paper * .955], -1); Image.fromarray(paper.clip(0, 255).astype(np.uint8)).save(os.path.join(out, 'paper.png')); grain = 128 + 30 * soft(.55, 1) + 18 * soft(1.4, 3); Image.fromarray(grain.clip(0, 255).astype(np.uint8)).save(os.path.join(out, 'grain.png'))
F = ImageFont.truetype(os.path.join(H, 'fonts', 'outfit_600.ttf'), int(131 * K)); XS = (-98, -41.5, 40, 95.5)


def wash(items, seed):
    """how much light comes back through the paint: 1 = white paper"""
    im = Image.new('L', (N, N)); d = ImageDraw.Draw(im)
    for t, x in items:
        if t == ':': [d.ellipse([(x - 7 + W / 2) * K, (y - 6.5 + W / 2) * K, (x + 7 + W / 2) * K, (y + 6.5 + W / 2) * K], fill=255) for y in (-22, 22)]
        else:
            q = Image.new('L', (N, N)); ImageDraw.Draw(q).text(((x + W / 2) * K, N / 2), t, font=F, fill=255, anchor='mm'); b = q.getbbox(); c = q.crop(b); w = int(c.width * (.80 if t != '1' else .95)); c = c.resize((w, c.height), Image.LANCZOS); im.paste(255, (int((x + W / 2) * K - w / 2), b[1]), c)
    m = np.asarray(im, float) / 255; dx, dy = .8 * soft(3.2, seed) + .28 * soft(.8, seed + 1), .8 * soft(3.2, seed + 2) + .35 * soft(.8, seed + 3); m = nd.map_coordinates(m, [np.arange(N)[:, None] + dy * K * .8, np.arange(N)[None] + dx * K * .8], order=1); m = np.clip((nd.gaussian_filter(m, .5 * K) - .5) * 5 + .5, 0, 1)
    deep = nd.distance_transform_edt(m > .5) / K; dark = .74 + .55 * np.exp(-deep / .9) + .20 * np.exp(-deep / 3.5) + .17 * soft(7, seed + 4) + .10 * soft(2.2, seed + 5) + .055 * soft(.55, 1); bloom = np.zeros_like(m)
    g = np.random.default_rng(seed)
    for t, x in items:
        if t != ':': cx, cy, r = x + g.normal(0, 14), g.choice((-26, 28)) + g.normal(0, 8), g.uniform(11, 17); q = np.hypot(X - cx + 2.2 * soft(2.5, seed + 6), Y - cy + 2.2 * soft(2.5, seed + 7)); dark = dark * (1 - .42 * np.clip((r - q) / 7, 0, 1)) + .30 * np.exp(-((q - r) / 1.1) ** 2)      # where a drop of clean water pushed the colour away
    mixc = np.clip(.5 + Y / 95 + .30 * soft(14, seed + 8), 0, 1)[..., None]; A, B = [np.log(np.array(c, float) / 255 + .02) for c in PAINT]; back = np.exp((A * (1 - mixc) + B * mixc) * (np.clip(dark, .12, 1.7) * m)[..., None]); return back.clip(0, 1), m


for n, items, seed in (('base', [('1', XS[0]), ('0', XS[1]), (':', 0), ('0', XS[2])], 20), ('old', [('8', XS[3])], 40), ('new', [('9', XS[3])], 60)):
    b, m = wash(items, seed); Image.fromarray((b * 255).astype(np.uint8)).save(os.path.join(out, n + '.png'))
    if n == 'new':
        s = nd.zoom(m > .3, 1 / 7, order=0); yy, xx = np.nonzero(s); k = np.argmin((xx - (XS[3] + 20 + W / 2)) ** 2 + (yy - (W / 2 - 34)) ** 2); w = np.zeros_like(s); w[yy[k], xx[k]] = True; far = np.zeros(s.shape); u = np.argmin(xx * 0 + np.hypot(xx - (XS[3] + 14 + W / 2), yy - (W / 2 - 2)))      # the way: the loop first, then the tail
        for i in range(600):
            q = nd.binary_dilation(w, np.ones((3, 3)) if i % 2 else None, mask=s); far[q & ~w] = i + 1
            if (q == w).all(): break
            w = q
        i = nd.distance_transform_edt(~w, return_distances=False, return_indices=True); far = nd.gaussian_filter(nd.zoom(far[tuple(i)], 7, order=1), 6); far = far / far.max() * .8 + .1 + .035 * soft(1.5, 71); Image.fromarray((far.clip(0, 1) * 65535).astype(np.uint16)).save(os.path.join(out, 'way.png'))
