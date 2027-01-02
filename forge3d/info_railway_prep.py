"""Railway: the track of the marble run as a true curve in space, and where the ball is at each moment (its speed comes from its height, as in the real world).   python info_railway_prep.py <look> <folder>  -> track.json"""
import json, math, os, sys
import numpy as np
look, out = int(sys.argv[1]), sys.argv[2]; os.makedirs(out, exist_ok=True)
RT, RHO, CREST, LOW, TOP = 203., 44.5, 48., 15., 92.                                         # reach of the outer track, radius of a loop, the second when the ball is on the crest, lowest and highest rail
N = 4000


def quarter(k0, sc, lp, S):
    """from 12 o'clock to 3 o'clock: nearly the big circle, and one full small loop inside it"""
    s = np.linspace(0, S, N); w = 13.; b = .5 * (np.tanh((s - sc + lp / 2) / w) - np.tanh((s - sc - lp / 2) / w)); k = k0 + (1 / RHO - k0) * b; d = s[1] - s[0]; h = np.concatenate([[0], np.cumsum((k[1:] + k[:-1]) / 2) * d]); x = np.concatenate([[0], np.cumsum((np.cos(h)[1:] + np.cos(h)[:-1]) / 2) * d]); y = np.concatenate([[0], np.cumsum((-np.sin(h)[1:] - np.sin(h)[:-1]) / 2) * d]); return s, x, y - y[-1], h


K0 = 1 / 235.                                                                               # how round the outer track is between two loops
def full(S): lp = (2.5 * math.pi - K0 * S) / (1 / RHO - K0); return (K0, S / 2, lp, S)
lo, hi = 300., 900.
for _ in range(50): mid = (lo + hi) / 2; lo, hi = (mid, hi) if quarter(*full(mid))[2][0] < RT else (lo, mid)
p = full(lo); s, x, y, h = quarter(*p); S = p[3]; print('curve', np.round(p, 3), 'ends', x[-1].round(2), y[0].round(2), math.degrees(h[-1]))
X = np.concatenate([x[:-1], x[::-1][:-1], -x[:-1], -x[::-1][:-1]]); Y = np.concatenate([y[:-1], -y[::-1][:-1], -y[:-1], y[::-1][:-1]])          # clockwise: 12, 3, 6, 9
L = 4 * S; a = np.arange(len(X)) / len(X) * L; loops = [p[1], 2 * S - p[1], 2 * S + p[1], 4 * S - p[1]]; ease = lambda q: (lambda q: q ** 3 * (q * (6 * q - 15) + 10))(np.clip(q, 0, 1)); half = p[2] * .56; step = (TOP - LOW - 8) / 2
Z = LOW + 0 * a
for c, d in zip(loops, (1, 1, -1, -1)): Z += d * step * ease((a - c + half) / (2 * half))
Z += 8 * np.exp(-((a - 2 * S) / 95) ** 2) + 3 * np.exp(-((a - S) / 60) ** 2)                                                          # a soft crest at 6, a small hill at 3
E = Z.max() + 1.7; v = np.sqrt(E - Z); T = np.concatenate([[0], np.cumsum(1 / v)]); T *= 60 / T[-1]; a = np.append(a, L); X, Y, Z = (np.append(q, q[0]) for q in (X, Y, Z)); tc = np.interp(2 * S, a, T)
t = np.arange(0, 60, .05); at = np.interp((t - CREST + tc) % 60, T, a); B = [np.interp(at, a, q).round(3).tolist() for q in (X, Y, Z)]
m = int(L / 3.2); u = np.arange(m) / m * L; C = [np.interp(u, a, q) for q in (X, Y, Z)]; spd = np.hypot(np.diff(B[0]), np.diff(B[1])) * 20
c = (x[np.argmin(np.abs(s - p[1]))], ) ; i = (np.abs(s - p[1]) < p[2] / 2); mid = (float(x[i].mean()), float(y[i].mean())); json.dump(dict(P=np.stack(C, 1).round(3).tolist(), ball=B, loop=mid, L=L), open(os.path.join(out, 'track.json'), 'w'))
print('length', round(L), 'loop at', np.round(mid, 1), 'speed', spd.min().round(1), 'to', spd.max().round(1), 'at 36:', [round(q[720]) for q in B], 'at 57/60/61/62/63', [[round(q[int(k * 20) % 1200]) for q in B] for k in (57, 60, 61, 62, 63)])
# the ground: rays and waves cut into metal by an old engine, under clear deep enamel
from PIL import Image
Q = 4; n = 480 * Q; v = (np.arange(n, dtype=np.float32) + .5) / Q - 240; GX, GY = np.meshgrid(v, -v); R = np.hypot(GX, GY); A = np.arctan2(GX, GY); W = 112
g = .5 + .5 * np.cos(W * (A + .022 * np.sin(R / 5.2))); g = g ** .8 * np.clip(R / 40, 0, 1); hexa = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255
MID, RIM = [tuple(hexa(q) for q in w) for w in (('#c01a1c', '#4c060c'), ('#0e6a68', '#042a2c'), ('#ffc02c', '#b86a08'), ('#24386e', '#080f24'))][look]
k = np.clip((R / 232) ** 2.1, 0, 1)[..., None]; EN = (MID * (1 - k) + RIM * k) * (.93 + .07 * g[..., None])
Image.fromarray((EN.clip(0, 1) * 255).astype(np.uint8)).save(os.path.join(out, 'enamel.png')); Image.fromarray((g.clip(0, 1) * 255).astype(np.uint8)).save(os.path.join(out, 'engraved.png'))
if len(sys.argv) > 3:
    from PIL import Image, ImageDraw; im = Image.new('RGB', (480, 480), '#7a1016'); d = ImageDraw.Draw(im); P = np.stack(C, 1)
    for q in np.argsort(P[:, 2]): r = 6.5; d.ellipse((240 + P[q, 0] - r, 240 - P[q, 1] - r, 240 + P[q, 0] + r, 240 - P[q, 1] + r), fill=(int(120 + P[q, 2]), int(90 + P[q, 2]), 60))
    d.rectangle((240 - 150, 190, 240 + 150, 290), outline='white'); im.save(sys.argv[3])
