"""the words of light for LAMPS: time.png (red = 10:08, green = 10:09), facts.png (red = six facts, green = the one that comes), halo.png = the same, soft.   python info_lamps_prep.py <look> <folder>"""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
out = sys.argv[2]; os.makedirs(out, exist_ok=True); HERE = os.path.dirname(os.path.abspath(__file__)); K = 4; S = 480 * K; SIGNS = json.load(open(os.path.join(HERE, 'info_data', 'signs.json')))
from info_w4kit import LAMPS
font = lambda f, s: ImageFont.truetype(os.path.join(HERE, 'fonts', f + '.ttf'), s)


def words(d, t, x, y, f, high):
    """capital height `high` in units, middle at x y"""
    q = font(f, 400); b = q.getbbox('0'); q = font(f, round(400 * high * K / (b[3] - b[1]))); b = q.getbbox(t); z = q.getbbox('0'); d.text((S / 2 + x * K - (b[0] + b[2]) / 2, S / 2 - y * K - (z[1] + z[3]) / 2), t, font=q, fill=255); return (b[2] - b[0]) / K


def sign(d, n, x, y, s):
    M = np.zeros((s * K, s * K), bool)
    for P in SIGNS[n]: i = Image.new('1', (s * K, s * K)); ImageDraw.Draw(i).polygon([((.5 + .96 * a) * s * K, (.5 - .96 * b) * s * K) for a, b in P], fill=1); M ^= np.array(i)
    d.bitmap((S / 2 + x * K - s * K / 2, S / 2 - y * K - s * K / 2), Image.fromarray((M * 255).astype('uint8')), fill=255)


new = lambda: Image.new('L', (S, S), 0); T = [new(), new()]; F = [new(), new()]
for i, t in zip(T, ('10:08', '10:09')): print('time wide', words(ImageDraw.Draw(i), t, 0, 2, 'manrope_600', 92))
for k, (x, y, turn, sg, t, dx, dy, *_) in enumerate(LAMPS):
    d = ImageDraw.Draw(F[k == len(LAMPS) - 1]); w = font('manrope_600', 100).getlength(t) / 100 * 29
    if sg: words(d, t, x + dx + 13, y + dy, 'manrope_600', 21); sign(d, sg, x + dx - w / 2 - 2, y + dy, 24)
    else: words(d, t, x + dx, y + dy, 'manrope_600', 21)
for n, P in (('time', T), ('facts', F)):
    Image.merge('RGB', (P[0], P[1], new())).filter(ImageFilter.GaussianBlur(2)).save(os.path.join(out, n + '.png')); Image.merge('RGB', [p.filter(ImageFilter.GaussianBlur(9 * K)) for p in P] + [new()]).resize((480, 480)).save(os.path.join(out, n + '-halo.png'))
