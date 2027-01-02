"""CARGO seen from the air: the concrete of the yard with its joints, tyre marks and lanes, the ring road, and the painted roofs of the big containers.   python info_cargo_prep.py <look> <folder>"""
import sys
from info_b6prep import *
from scipy import ndimage as nd
look, out = int(sys.argv[1]), sys.argv[2]; os.makedirs(out, exist_ok=True); s = Sheet(5); n = s.n; y, x = np.mgrid[0:n, 0:n].astype(np.float32); x, y = x / s.K - 240, 240 - y / s.K; R = np.hypot(x, y); rng = np.random.default_rng(5)
P = [dict(yard='#d3cbbd', road='#3a3d42', line='#f4f0e6', mark='#e9b03a')] * 4; P = P[look]
g, h, f = cloudy(n, 2.4, 1), cloudy(n, 1.1, 2), cloudy(n, 1.8, 3)
# ---------- the yard: slabs of 24, each a little other, dark joints
im = np.ones((n, n, 3), np.float32) * rgb(P['yard']); i, j = np.floor(x / 24).astype(int) + 20, np.floor((y + 12) / 24).astype(int) + 20; im *= (1 + .035 * rng.standard_normal((44, 44)).astype(np.float32)[j, i] + .030 * g + .016 * h)[..., None]
q = np.minimum(np.abs((x + 12) % 24 - 12), np.abs((y) % 24 - 12)); im = mixin(im, np.clip(1.1 - q / .45, 0, 1), rgb('#8f877a'), .55)
im = mixin(im, np.clip((nd.gaussian_filter(f, 6) - 1.1) * 1.4, 0, 1), rgb('#8b8377'), .35)      # old oil
# tyre marks along the lanes between the rows
for yy in (-60.5, 60.5, 104, -104): im = mixin(im, np.exp(-((np.abs(y - yy) - 2.6) / 1.1) ** 2) * np.clip(.55 + .3 * nd.gaussian_filter1d(h, 60, 1) * 6, 0, 1), rgb('#6d675e'), .42)
for xx in (-60, 60, -181, 181): im = mixin(im, np.exp(-((np.abs(x - xx) - 2.6) / 1.1) ** 2) * (np.abs(y) > 58), rgb('#6d675e'), .30)
# painted bays: thin yellow frames
def frame(x0, x1, y0, y1, w=.9): d = np.maximum(np.maximum(x0 - x, x - x1), np.maximum(y0 - y, y - y1)); return np.clip(1.2 - np.abs(d) / w * 1.2, 0, 1)
worn = np.clip(.95 - .25 * np.maximum(h, 0), .3, 1)
for bx in (-120, 0, 120):
    for by in (82.5, -82.5) + ((125.5,)): im = mixin(im, frame(bx - 56.5, bx + 56.5, by - 20, by + 20) * worn, rgb(P['mark']), .8)
im = mixin(im, frame(170, 194, -46, 46) * worn, rgb(P['mark']), .8)
# ---------- the ring road
road = np.ones((n, n, 3), np.float32) * rgb(P['road']) * (1 + .05 * g + .05 * h)[..., None]; road = mixin(road, np.exp(-((np.abs(R - 224.5) - 3.4) / 1.6) ** 2), rgb('#22242a'), .35); k = np.clip((R - 210.5) * s.K, 0, 1); im = im * (1 - k[..., None]) + road * k[..., None]
im = mixin(im, np.clip(1.1 - np.abs(R - 212.8) / .6, 0, 1) * worn, rgb(P['line']), .9); im = mixin(im, np.clip(1.1 - np.abs(R - 210.6) / .8, 0, 1), rgb('#8d8a84'), .9)
a = np.degrees(np.arctan2(x, y)) % 360; d5 = np.abs((a + 15) % 30 - 15) * R * np.pi / 180; d1 = np.abs((a + 3) % 6 - 3) * R * np.pi / 180
im = mixin(im, np.clip((1.3 - d1) * s.K + .5, 0, 1) * np.clip((3.4 - np.abs(R - 235.2)) * s.K, 0, 1) * worn, rgb(P['line']), .85); im = mixin(im, np.clip((2.6 - d5) * s.K, 0, 1) * np.clip((5.2 - np.abs(R - 234)) * s.K, 0, 1) * worn, rgb(P['line']))
save(im, out, 'yard.png')
# ---------- the painted roofs
W, N = rgb('#f3efe6'), rgb('#123b4a'); BOX = json.load(open(os.path.join(HERE, 'info_cargo.json'))); im = np.zeros((n, n, 3), np.float32) + .5; COL = dict(white=(W, N), petrol=(rgb('#0f5563'), W), ochre=(rgb('#e8a02c'), rgb('#1b2a33')), coral=(rgb('#e5452c'), W), sea=(rgb('#7fb7b4'), N))
for b in BOX:
    bg, ink = COL[b['c']]; x0, y0, w, hh = b['x'], b['y'], b['w'], b['h']; m = ((np.abs(x - x0) < w / 2) & (np.abs(y - y0) < hh / 2)).astype(np.float32); im = mixin(im, m, bg); u = None
    if b.get('sign'): u = s.sign(b['sign'], x0 + b['sx'], y0, 22, u)
    u = s.words(b['t'], x0 + b['tx'], y0, b.get('high', 21), 'barlowsemicondensed_700', u); im = mixin(im, s.out(u) * np.clip(1.02 - .10 * np.maximum(h, 0), 0, 1), ink)
im *= (1 + .025 * g + .02 * h)[..., None]; im = mixin(im, np.clip((nd.gaussian_filter1d(cloudy(n, 1.2, 8), 9, 0) * 3 - 2.) * .5, 0, 1), rgb('#7a5a40'), .30); save(im, out, 'roofs.png')
