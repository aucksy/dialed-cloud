"""b1_fan.py: after info_take.py colourfan. The cards were drawn under their ring: cut at the edge of the picture, with the shade of the ring on them. A card that swings needs its whole length and no shade of its own from the ring.
forge/art/colourfan/fan/card<k>.webp = the whole card (the drawing inside, its light carried on outside), rim.webp = the shade of the ring, which rests over all cards, deep<k>.webp = the drawn shade on the table, half as large. + art.json"""
import json, math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
A = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'forge', 'art', 'colourfan'); O = os.path.join(A, 'fan'); os.makedirs(O, exist_ok=True); J = json.load(open(os.path.join(A, '0', 'art.json')))['art']; art = {}
ANG, ORDER, P, Q = (-58, -37.5, -20, 20, 37.5, 58), (0, 5, 1, 4, 2, 3), 120, 4; N = 480 + 2 * P
def full(name):
    x, y, w, h, kind = J[name]; im = Image.new('RGBA', (N, N)); im.paste(Image.open(os.path.join(A, '0', f'{name}.{kind}')).convert('RGBA'), (x + 240 + P, y + 240 + P)); return np.asarray(im, np.float32) / 255
def put(name, a, q=88):
    im = Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8), 'RGBA'); b = [v // 2 * 2 for v in im.getchannel('A').point(lambda v: 255 if v > 2 else 0).getbbox()]; b[2] += 2; b[3] += 2
    im.crop(b).save(os.path.join(O, name + '.webp'), quality=q, alpha_quality=92, method=6); art[name] = [b[0] - 240 - P, b[1] - 240 - P, b[2] - b[0], b[3] - b[1], 'webp']
yy, xx = np.mgrid[:N, :N] - (N - 1) / 2; r = np.hypot(xx, yy); th = np.degrees(np.arctan2(yy, xx)) % 360; pol, wt = np.zeros((360, 30)), np.zeros((360, 30))
for k, a in enumerate(ANG):
    c = full(f'card{k}'); z = -27 + 3.4 * ORDER.index(k) + 2.2; s = 2400 / (2400 - z); best = None
    for sc in (s, s + .004, s - .004):
        for dx in (-1, 0, 1):
            m = Image.new('L', (N * Q,) * 2, 0); t = Image.new('L', m.size, 0); W, B, T = 52 * sc * Q, -26 * sc * Q, 406 * sc * Q; px, py = (N / 2 + dx) * Q, (N / 2 + 196 * sc) * Q
            ImageDraw.Draw(t).rounded_rectangle([px - W, py - T, px + W, py - B], 9 * sc * Q, fill=255); m = np.asarray(t.rotate(-a, Image.BICUBIC, center=(px, py)).resize((N, N), Image.BOX), np.float32) / 255
            e = np.abs(m - c[..., 3])[r < 225].sum()
            if best is None or e < best[0]: best = e, m, sc, dx
    e, m, sc, dx = best; ok = (c[..., 3] > .99) & (np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(7))) > 250); fit = ok & (r < 205); F = lambda q: np.stack([np.ones(q.sum()), xx[q] / 240, yy[q] / 240], 1); al = m > 0; col = np.zeros_like(c[..., :3])
    for i in range(3): w_ = np.linalg.lstsq(F(fit), c[..., i][fit], rcond=None)[0]; v = np.zeros((N, N)); v[al] = F(al) @ w_; col[..., i] = v
    rim = ok & (r > 206) & (r < 236); np.add.at(pol, (th[rim].astype(int) % 360, (r[rim] - 206).astype(int)), (c[..., :3].mean(-1) / col.mean(-1).clip(.05))[rim]); np.add.at(wt, (th[rim].astype(int) % 360, (r[rim] - 206).astype(int)), 1)
    g = np.clip((204 - r) / 40, 0, 1)[..., None] * (c[..., 3:] > .9); put(f'card{k}', np.dstack([c[..., :3] * g + col * (1 - g), m])); print(k, 'off by', round(float(e)), 'scale', round(sc, 4), dx)
    d = Image.fromarray((m * 255).astype(np.uint8)).resize((N // 2, N // 2), Image.BOX).filter(ImageFilter.GaussianBlur(4)); d = np.roll(np.asarray(d, np.float32) / 255, (8, 7), (0, 1)) * .52; P, N = P // 2, N // 2; put(f'deep{k}', np.dstack([np.zeros((N, N, 3)), d]), 70); P, N = 2 * P, 2 * N      # as wide as it was drawn: 15 right, 16 down
    b = art[f'deep{k}']; art[f'deep{k}'] = [2 * (b[0] + 240) - 240, 2 * (b[1] + 240) - 240, 2 * b[2], 2 * b[3], 'webp']
w = np.exp(-(np.arange(-30, 31) / 9.) ** 2 / 2); roll = lambda q: sum(np.roll(q, i, 0) * v for i, v in zip(range(-30, 31), w)); R = np.clip(roll(pol) / np.maximum(roll(wt), 1e-3), .36, 1); R[:, 26:] = R[:, 25:26]      # beyond: only the black joint of the ring
i = np.clip(r - 206, 0, 29); al = 1 - R[th.astype(int) % 360, i.astype(int)]; al = np.asarray(Image.fromarray((np.clip(al, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.6)), np.float32) / 255 * np.clip((r - 206) / 6, 0, 1) * (r < 238); put('rim', np.dstack([np.zeros((N, N, 3)), al]), 80)
print(R[::30, ::5].round(2).tolist()); json.dump(dict(name='colourfan', look='fan', art=art), open(os.path.join(O, 'art.json'), 'w')); print({k: os.path.getsize(os.path.join(O, k + '.webp')) // 1024 for k in art})
