"""the two sails (time, rain, messages; the day) and the deck of WINDWARD.   python info_wind_prep.py <look> <folder>"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from info_w4kit import fog, soft, rgb
import json
look, out = int(sys.argv[1]), sys.argv[2]; os.makedirs(out, exist_ok=True); HERE = os.path.dirname(os.path.abspath(__file__)); K = 4                     # 4 points for each unit
SIGNS = json.load(open(os.path.join(HERE, 'info_data', 'signs.json')))
CLOTH, INK, RED = [('#f7f5ef', '#141821', '#d8342a'), ('#f4ead6', '#1d2a44', '#e08a1c'), ('#22262e', '#f4f1e8', '#e7b23c'), ('#eef4f6', '#0f3d5c', '#18a0a0')][look]
font = lambda f, s: ImageFont.truetype(os.path.join(HERE, 'fonts', f + '.ttf'), s)


def word(t, f, w, h):
    """the words as a mask, w x h points exactly"""
    q = font(f, 600); b = q.getbbox(t); i = Image.new('L', (b[2] - b[0], b[3] - b[1]), 0); ImageDraw.Draw(i).text((-b[0], -b[1]), t, font=q, fill=255); print(t, 'wider than drawn:', round(w / h / (i.width / i.height), 2)); return i.resize((int(w), int(h)), Image.LANCZOS)


def sign(s, h, wide):
    i = Image.new('L', (400, 400), 0); d = ImageDraw.Draw(i); M = np.zeros((400, 400), bool)
    for P in SIGNS[s]: q = Image.new('L', (400, 400), 0); ImageDraw.Draw(q).polygon([(200 + 380 * x, 200 - 380 * y) for x, y in P], fill=1); M ^= np.array(q) > 0
    return Image.fromarray((M * 255).astype('uint8')).resize((int(h * wide), int(h)), Image.LANCZOS)


# sail picture: across = height over the boom (z 0 .. 500), up = forwards (y -170 .. 190). words are drawn WIDE = 1 / sin(35) because you see the sail from the side
Z1, Y0, Y1, WIDE = 500, -170, 190, 1 / .574
def sail(name, time, day, flip=False):
    at_ = (lambda z: Z1 - z) if flip else (lambda z: z)
    W, H = Z1 * K, (Y1 - Y0) * K; i = Image.new('RGB', (W, H), CLOTH); d = ImageDraw.Draw(i); px = lambda z, y: (z * K, (Y1 - y) * K); a = np.asarray(i).astype(float) / 255; n = fog(900, 4, 2, 60, 2.); n = np.asarray(Image.fromarray(n.astype(np.float32)).resize((W, H), Image.BICUBIC)); a = np.clip(a * (1 + .012 * n[..., None]), 0, 1); i = Image.fromarray((a * 255).astype('uint8')); d = ImageDraw.Draw(i)
    seam = tuple(int(v * 255 * (.80 if look != 2 else 1.7)) for v in rgb(CLOTH)); dark = tuple(int(v * 255 * (.66 if look != 2 else 2.2)) for v in rgb(CLOTH))
    for z in range(26, 500, 38): d.line([px(z, 60), px(z + 10, -170)], fill=seam, width=3); d.line([px(z + 1.2, 60), px(z + 11.2, -170)], fill=seam, width=2)
    for b in range(5): z = 84 + 86 * b; d.line([px(z, 44), px(z + 16, -170)], fill=dark, width=3); d.line([px(z + 5, 44), px(z + 21, -170)], fill=dark, width=3)
    for z in np.arange(26, 481, 9.): d.line([px(z, 41.5), px(z + 5, 41.5)], fill=dark, width=3)
    ink = Image.new('L', (W, H), 0)
    def put(m, z, y): ink.paste(255, (int(at_(z) * K - m.width / 2), int((Y1 - y) * K - m.height / 2)), m)
    put(word(time, 'bigshouldersdisplay_800', 404 * K, 94 * K), 262, -14)
    row = [(sign('steps', 21 * K, WIDE), 21), (word('6,432', 'barlowsemicondensed_700', 47 * WIDE * K, 18.5 * K), 47), None, (sign('heart', 19 * K, WIDE), 19), (word('68', 'barlowsemicondensed_700', 20 * WIDE * K, 18.5 * K), 20), None, (sign('sun', 22 * K, WIDE), 22), (word('21°', 'barlowsemicondensed_700', 25 * WIDE * K, 18.5 * K), 25)]; wide = sum(12 if r is None else r[1] + 3 for r in row) - 3; c0 = 60 * .574 if not flip else (Z1 - 60) * .574 - wide; x = c0
    for r in row:
        if r: m, w_ = r; ink.paste(255, (int(x * WIDE * K), int((Y1 + 86) * K - m.height / 2)), m); x += w_ + 3
        else: x += 12
    print('row', wide)
    put(word(day, 'barlowsemicondensed_700', 88 * WIDE * K, 21 * K), 140, 88)
    k = (np.asarray(ink).astype(float) / 255 * (.95 + .03 * n))[..., None]; a = np.asarray(i).astype(float) / 255; a = a[:, ::-1] if flip else a; z = at_(np.arange(W) / K); band = ((z > 462) & (z < 474)).astype(float)[None, :, None] * ((np.arange(H)[:, None, None] / K) > Y1 - 46); a = a * (1 - band) + rgb(RED) * band; a = a * (1 - k) + rgb(INK) * k; Image.fromarray((np.clip(a, 0, 1) * 255).astype('uint8')).save(os.path.join(out, name + '.png'))


sail('sail0', '10:08', 'WED 17'); sail('sail1', '10:09', 'WED 17', True)
# teak: narrow planks that follow the middle line, dark seams
W, H = 200 * K, 400 * K; X, Y = np.meshgrid((np.arange(W) + .5) / K - 100, 200 - (np.arange(H) + .5) / K); p = np.abs(X) * (1 + .00045 * np.maximum(Y + 20, 0) ** 1.35 / 8) / 6.4; j = np.floor(p).astype(int); e = np.abs(p - np.round(p)) * 6.4; g = np.random.default_rng(3); off = g.uniform(0, 90, 80); col = np.floor((Y + 300 + off[j % 80]) / 95).astype(int); t = g.uniform(-1, 1, (80, 12))[j % 80, col % 12]
grain = np.asarray(Image.fromarray(fog(900, 9, 4, 300, 1.2, 1., 16.).astype(np.float32)).resize((W, H))); a = rgb(('#c89b64', '#b98b58', '#8a6a4c', '#d2aa78')[look]) * (1 + .10 * t[..., None] + .055 * grain[..., None]); joint = np.abs(((Y + 300 + off[j % 80]) % 95) - 1) < .5; k = np.clip(1.25 - e / .55, 0, 1)[..., None]; a = a * (1 - k) + rgb('#2a211b') * k; a[joint] = rgb('#3a2d22'); Image.fromarray((np.clip(a, 0, 1) * 255).astype('uint8')).save(os.path.join(out, 'teak.png'))
