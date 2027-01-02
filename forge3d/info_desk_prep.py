"""the lit paper of the desk: the scale of the two round meters and the window of the time.   python info_desk_prep.py <look> <folder>"""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import scipy.ndimage as nd
look, out = int(sys.argv[1]), sys.argv[2]; os.makedirs(out, exist_ok=True); H = os.path.dirname(os.path.abspath(__file__)); K = 10
def paper(w, h, cx, cy, wide, low=.62, seed=1):
    y, x = np.mgrid[0:int(h * K), 0:int(w * K)] / K; d = np.hypot((x - cx) / wide, (y - cy) / wide); L = low + (1 - low) * np.exp(-d ** 2); g = nd.gaussian_filter(np.random.default_rng(seed).normal(size=L.shape), 2.2); L = L + .012 * g / g.std(); C = np.array([[255, 226, 158]]) / 255.; dark = np.array([1., .93, .78]); q = (1 - L) / (1 - low); return Image.fromarray((255 * np.clip(L[..., None] * C * (1 - (1 - dark) * q[..., None]), 0, 1)).astype('uint8'))
INK, RED = (38, 24, 16), (196, 40, 22); F = lambda n, s: ImageFont.truetype(os.path.join(H, 'fonts', n + '.ttf'), int(s * K))
def meter(f, marks, hot, name):
    w, h = 126, 78; im = paper(w, h, w / 2, h * .95, 62, .60, len(name)); d = ImageDraw.Draw(im); px, py, R = w / 2, 78 - 9., 49.5; A = 46; P = lambda a, r: ((px + r * math.sin(math.radians(a))) * K, (py - r * math.cos(math.radians(a))) * K)
    line = lambda q, c, t: d.line([P(a, r) for a, r in q], fill=c, width=int(t * K), joint='curve'); a = np.linspace(-A, A, 90); cut = -A + 2 * A * hot; line([(t, R) for t in a if t <= cut + 1], INK, .9); hot <= 1 and line([(t, R + .9) for t in a if t >= cut], RED, 2.7)
    for i in range(21): t = -A + 2 * A * i / 20; big = i % 5 == 0; line([(t, R), (t, R + (6 if big else 3.4))], RED if t > cut else INK, 1.3 if big else .7)
    for i, m in enumerate(marks): t = -A + 2 * A * i / (len(marks) - 1); X, Y = P(t, R + 12.5); d.text((X, Y), m, font=F('jost_600', 9.6), fill=RED if t > cut else INK, anchor='mm')
    im.save(os.path.join(out, f))
meter('heart.png', ['40', '80', '120', '160'], .70, 'HEART'); meter('goal.png', ['0', '25', '50', '75', '100'], .985, 'GOAL %'); meter('plain.png', [], 2., 'HEART'); paper(400, 112, 200, 60, 190, .74, 5).save(os.path.join(out, 'time.png'))
