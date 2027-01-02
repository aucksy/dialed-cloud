"""the gold print of all book spines (foil0 = 10:08, foil1 = 10:09) and the small painting with the weather.   python info_library_prep.py <look> <folder>"""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
look, out = int(sys.argv[1]), sys.argv[2]; H = os.path.dirname(os.path.abspath(__file__)); K = 5; N = 480 * K; S = json.load(open(os.path.join(H, 'info_data', 'signs.json'))); os.makedirs(out, exist_ok=True)
P = lambda x, y: ((x + 240) * K, (240 - y) * K)
F = lambda f, s: ImageFont.truetype(os.path.join(H, 'fonts', f + '.ttf'), int(s * K))


def write(d, t, x, y, cap, f='bodonimoda_600', a='mm', fill=255):
    """words with this height of a big letter, the middle of the letters at x,y"""
    q = F(f, 100); b = q.getbbox('H'); q = F(f, 100 * cap * K / (b[3] - b[1])); b = q.getbbox('0' if t[:1].isdigit() else 'H'); w = q.getlength(t); X, Y = P(x, y); X -= {'m': w / 2, 'l': 0, 'r': w}[a[0]]; d.text((X, Y - (b[1] + b[3]) / 2), t, font=q, fill=fill, stroke_width=round(cap * K * .012 + .6), stroke_fill=fill)


def sign(im, n, x, y, size):
    m = np.zeros((N, N), bool)
    for q in S[n]: t = Image.new('1', (N, N)); ImageDraw.Draw(t).polygon([P(x + size * p[0], y + size * p[1]) for p in q], fill=1); m ^= np.asarray(t)
    im.paste(255, mask=Image.fromarray((m * 255).astype(np.uint8)))


for v, digits in enumerate(('1008', '1009')):
    im = Image.new('L', (N, N)); d = ImageDraw.Draw(im); line = lambda x0, x1, y, h: d.rectangle([*P(x0, y + h / 2), *P(x1, y - h / 2)], fill=255)
    for i, c in enumerate(digits):
        x = -91.5 + 61 * i; t = Image.new('L', (N, N)); write(ImageDraw.Draw(t), c, x, 5, 88); b = t.getbbox(); g = t.crop(b); g = g.resize((int(min(g.width, g.width * .78 if c != '1' else g.width)), g.height), Image.LANCZOS); im.paste(g, (int(P(x, 0)[0] - g.width / 2), b[1]))
        for y, h in ((61, 1.2), (57.5, 2.6), (-48.5, 2.6), (-52, 1.2)): line(x - 25, x + 25, y, h)
    for i, (s, t) in enumerate((('steps', '6432'), ('heart', '68'), ('battery', '78'), ('drop', '10%'))): y = 46.5 - 31 * i; sign(im, s, -197, y, 22); write(d, t, -157, y, 18)
    sign(im, 'mail', -34, -99.5, 24); write(d, '2 new', 14, -99.5, 18)
    sign(im, 'event', -62, -133.5, 21); write(d, 'Lunch 12:30', 13, -133.5, 16.5)
    write(d, 'WED 17 JUN', 0, -168, 18.5)
    for y in (-99.5, -168):
        for x in (-76, 76) if y > -140 and y < -110 else (-69, 69) if y > -110 else (-84, 84): d.rectangle([*P(x - .8, y + 13), *P(x + .8, y - 13)], fill=255)
    im.filter(ImageFilter.GaussianBlur(.8)).save(os.path.join(out, f'foil{v}.png'))

im = Image.new('L', (N, N)); d = ImageDraw.Draw(im); line = lambda x0, x1, y, h: d.rectangle([*P(x0, y + h / 2), *P(x1, y - h / 2)], fill=255)      # for the watch: the lines without the words, and each figure alone
for x in (-91.5, -30.5, 30.5, 91.5):
    for y, h in ((61, 1.2), (57.5, 2.6), (-48.5, 2.6), (-52, 1.2)): line(x - 25, x + 25, y, h)
for y, q in ((-99.5, 69), (-133.5, 76), (-168, 84)):
    if q != 76: [d.rectangle([*P(x - .8, y + 13), *P(x + .8, y - 13)], fill=255) for x in (-q, q)]
im.filter(ImageFilter.GaussianBlur(.8)).save(os.path.join(out, 'foilp.png'))
for c in '0123456789':
    im, t, x = Image.new('L', (N, N)), Image.new('L', (N, N)), -30.5; write(ImageDraw.Draw(t), c, x, 5, 88); b = t.getbbox(); g = t.crop(b); g = g.resize((int(min(g.width, g.width * .78 if c != '1' else g.width)), g.height), Image.LANCZOS); im.paste(g, (int(P(x, 0)[0] - g.width / 2), b[1])); im.filter(ImageFilter.GaussianBlur(.8)).save(os.path.join(out, f'cut{c}.png'))

# the painting: a warm evening sky, a sun, two hills, the number
w, h = 72 * 8, 92 * 8; y = np.linspace(0, 1, h)[:, None, None]; top, low = np.array((92, 150, 178.)), np.array((250, 214, 160.)); a = np.repeat(top + (low - top) * np.clip(y / .62, 0, 1) ** .8, w, 1); im = Image.fromarray(a.astype(np.uint8)); d = ImageDraw.Draw(im); d.ellipse([w * .5 - 120, 80, w * .5 + 120, 320], fill=(255, 190, 74)); X = np.arange(0, w + 8, 8)
for base, amp, ph, c in ((.50, 34, .6, (120, 158, 132)), (.60, 26, 2.4, (58, 104, 92)), (.70, 20, 4., (29, 62, 60))): d.polygon([(0, h)] + [(x, h * base + amp * np.sin(x / 130 + ph)) for x in X] + [(w, h)], fill=c)
bare = im.copy(); q = ImageFont.truetype(os.path.join(H, 'fonts', 'bodonimoda_600.ttf'), 260); d.text((w * .54, h * .84), '21°', font=q, fill=(255, 244, 222), anchor='mm', stroke_width=4, stroke_fill=(255, 244, 222)); g = np.random.default_rng(3).normal(0, 5, (h // 2, w // 2, 1)).repeat(2, 0).repeat(2, 1); [Image.fromarray((np.asarray(q, float) + g).clip(0, 255).astype(np.uint8)).save(os.path.join(out, f)) for q, f in ((im, 'view.png'), (bare, 'viewp.png'))]
