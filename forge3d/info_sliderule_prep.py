"""the printed rings of One Line, all in one picture (the axis is its middle).   python info_sliderule_prep.py <look> <folder>"""
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw
look, out = int(sys.argv[1]), sys.argv[2]; os.makedirs(out, exist_ok=True); H = os.path.dirname(os.path.abspath(__file__)); L = json.load(open(os.path.join(H, 'info_data', 'b1_fonts.json')))
K, R = 5, 480; W = 2 * R * K
C = json.load(open(os.path.join(H, 'info_data', 'b1_rule.json'))); INK, RED = C['ink'][look], C['red'][look]; im = Image.new('RGB', (W, W), '#888'); d = ImageDraw.Draw(im); c = W / 2
P = lambda a, r: (c + r * K * math.sin(math.radians(a)), c - r * K * math.cos(math.radians(a)))
def tick(a, r0, r1, w, col): (x0, y0), (x1, y1) = P(a, r0), P(a, r1); d.line((x0, y0, x1, y1), fill=col, width=max(1, round(w * K)))
def words(t, a, r, h, col, back, font='show'):
    pen = 0; W_ = sum(L[font][q][0] + .03 for q in t) - .03; b = math.radians(a - 90); X, Y = P(a, r)
    for q in t:
        w, O = L[font][q]
        for p in O:
            A = np.array(p); big = any(np.all(A.min(0) > np.array(o).min(0)) and np.all(A.max(0) < np.array(o).max(0)) for o in O if o is not p)
            d.polygon([(X + ((pen + x - W_ / 2) * math.cos(b) + (y - .5) * math.sin(b)) * h * K, Y + ((pen + x - W_ / 2) * math.sin(b) - (y - .5) * math.cos(b)) * h * K) for x, y in p], fill=back if big else col)
        pen += w + .03
for k, (r0, r1, n, step, sub, h, col, first) in reversed(list(C['rings'].items())):
    back = C['tone'][look][col]; ink = C['on'][look][col]; d.ellipse((c - r1 * K, c - r1 * K, c + r1 * K, c + r1 * K), fill=back); m = (r0 + r1) / 2; q = 360 / n
    for i in range(n * sub):
        a = 90 + i * q / sub; major = i % sub == 0; half = sub % 2 == 0 and i % sub == sub // 2; l = 7 if major else 5 if half else 3; w = 1.0 if major else .6
        tick(a, r1 - .8 - l, r1 - .8, w, ink); 
        if major: tick(a, r0 + .8, r0 + 4.5, w, ink)
    for i in range(n):
        v = C['say'].get(k, {}).get(str(i)) or str(first + i * step); v = v.zfill(2) if k in ('min', 'sec') else v; words(v, 90 + i * q, m - 1.5, h, RED if (k == 'min' and i % 5 == 0) or (k == 'hour' and i % 3 == 0) else ink, back)
im.resize((W * 3 // 5, W * 3 // 5), Image.LANCZOS).save(os.path.join(out, 'rule.png'))
