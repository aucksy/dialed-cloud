"""Top Plate: the strip of a figure wheel (0 to 9), the paper of the heart meter.   python info_topplate_prep.py <look> <folder>"""
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw
look, out = int(sys.argv[1]), sys.argv[2]; os.makedirs(out, exist_ok=True); H = os.path.dirname(os.path.abspath(__file__)); L = json.load(open(os.path.join(H, 'info_data', 'b1_fonts.json')))['din']
W, R, K = 66, 160, 12; h = round(2 * math.pi * R * K); INK, BACK = [('#fffdf4', '#0e0e0f'), ('#141414', '#efe9da'), ('#ffd9a0', '#101418'), ('#fbf7ec', '#3a0d10')][look]; im = Image.new('RGB', (W * K, h), BACK); d = ImageDraw.Draw(im)
for v in range(10):
    w, O = L[str(v)]; y0 = h / 2 + v * h / 10
    for y in ((y0, y0 - h) if y0 > h / 2 else (y0,)):
        for p in O:
            A = np.array(p); big = any(np.all(A.min(0) > np.array(o).min(0)) and np.all(A.max(0) < np.array(o).max(0)) for o in O if o is not p); xs = [x for q in O for x, _ in q]; m = (min(xs) + max(xs)) / 2 if v != 1 else (min(xs) + max(xs)) / 2 + .02
            d.polygon([(W * K / 2 + (x - m) * 89 * K, y - (b - .5) * 89 * K) for x, b in p], fill=BACK if big else INK)
im.resize((W * 5, h * 5 // K), Image.LANCZOS).save(os.path.join(out, 'wheel.png'))
