"""gravel for STONE GARDEN: about 40,000 true grains that lie on raked waves (rings round the middle and round each stone), as a height field and a colour picture; the outlines of the eight stones.   python info_stonegarden_prep.py <look> <folder>"""
import json, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd
look, out = int(sys.argv[1]), sys.argv[2]; os.makedirs(out, exist_ok=True); rng = np.random.default_rng(7); W, N = 500., 1440; PITCH, AMP = 10.6, 3.3
# angle, distance, width, height of each stone: free, but in balance
ST = [(2, 175, 122, 68), (47, 176, 88, 80), (91, 176, 84, 86), (135, 178, 88, 78), (179, 173, 128, 80), (224, 176, 80, 74), (269, 173, 104, 80), (315, 177, 88, 80)]
P2 = lambda a, r: np.array([r * np.sin(np.radians(a)), r * np.cos(np.radians(a))]); OUT = []
for i, (a, r, w, h) in enumerate(ST):
    t = np.linspace(0, 2 * np.pi, 160, endpoint=False); g = np.random.default_rng(20 + i); wob = 1 + sum(g.normal() * .042 / k ** .8 * np.cos(k * t + g.random() * 6.3) for k in (1, 2, 3, 4)); e = (2.25, 2.1, 2.5, 2.15, 2.3, 2.05, 2.4, 2.2)[i]; q = (np.abs(np.cos(t)) ** e + np.abs(np.sin(t)) ** e) ** (-1 / e) * wob
    s = np.radians(g.uniform(-5, 5)); x, y = q * np.cos(t) * w / 2, q * np.sin(t) * h / 2; c = P2(a, r); OUT.append(np.stack([c[0] + x * np.cos(s) - y * np.sin(s), c[1] + x * np.sin(s) + y * np.cos(s)], -1))
json.dump([o.round(3).tolist() for o in OUT], open(os.path.join(out, 'stones.json'), 'w'))
ALL = np.concatenate(OUT)
def rake(p):
    """the height of the raked waves at the points p"""
    r = np.hypot(p[:, 0], p[:, 1]); d = np.sqrt(np.concatenate([((q[:, None] - ALL[None]) ** 2).sum(-1).min(1) for q in np.array_split(p, 40)])); st = lambda a, b, x: (lambda q: q * q * (3 - 2 * q))(np.clip((x - a) / (b - a), 0, 1))
    near = d < PITCH * 2.5; u = np.where(near, d, r - 132.); wave = 1 - np.abs(np.sin(np.pi * u / PITCH + np.where(near, np.pi / 2 * 0, 0))); wave = wave ** .9
    track = st(110.5, 113.5, r) * (1 - st(131, 134.5, r)); lone = r < 111; wave = np.where(lone, 1 - np.abs(np.sin(np.pi * (r - 111) / PITCH)), wave); return AMP * (wave * (1 - track) + .30 * track)
s = 1.72; j, i = np.mgrid[:int(W / s / .866) + 2, :int(W / s) + 2]; c = np.stack([(i + .5 * (j % 2)) * s - W / 2, j * s * .866 - W / 2], -1).reshape(-1, 2); c = c + rng.normal(size=c.shape) * .33; c = c[np.hypot(c[:, 0], c[:, 1]) < 249]
R = np.clip(rng.lognormal(.07, .17, len(c)), .75, 1.7); Z = rake(c) + rng.uniform(-.32, .25, len(c)) - R * .35
cell = W / N; f = rng.uniform(.72, 1.1, len(c)); base = np.floor((c + W / 2) / cell).astype(int); H = np.full((N, N), -1.6); G = np.zeros((N, N), int)
for second in (0, 1):
    for oy in range(-6, 7):
        for ox in range(-6, 7):
            ix, iy = base[:, 0] + ox, base[:, 1] + oy; ok = (ix >= 0) & (iy >= 0) & (ix < N) & (iy < N); X, Y = (ix + .5) * cell - W / 2, (iy + .5) * cell - W / 2; d2 = (X + .16 * np.sin(Y * 2.9 + np.sin(X * 1.7)) - c[:, 0]) ** 2 + (Y + .16 * np.sin(X * 3.1 + np.sin(Y * 2.1)) - c[:, 1]) ** 2; ok &= d2 < R ** 2; z = Z + np.sqrt(np.maximum(R ** 2 - d2, 0)) * f; q = np.flatnonzero(ok)
            if second: q = q[z[q] >= H[iy[q], ix[q]] - 1e-9]; G[iy[q], ix[q]] = q
            else: np.maximum.at(H, (iy[q], ix[q]), z[q])
low = nd.gaussian_filter(np.maximum(H, -1), 3.) - .75; hole = H < low; H = np.maximum(H, low); H, g, hole = H.ravel(), G.ravel(), hole.ravel()
np.save(os.path.join(out, 'gravel.npy'), H.reshape(N, N).astype(np.float32))
PAL = np.array([[int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)] for h in [['#f4efe5', '#ebe5d9', '#fbf8f1', '#dcd5c8', '#cbc3b5', '#a79f93'], ['#4a4d52', '#565a60', '#3c3f44', '#666a70', '#7b7f86', '#2c2e32'], ['#f0dfc6', '#e6d2b4', '#f7ead6', '#d6bf9e', '#c2a985', '#9c8465'], ['#e2e6ea', '#d3d9df', '#f0f3f5', '#c2cad2', '#aab4be', '#8792a0']][look]])
kind = rng.choice(6, len(c), p=[.36, .28, .22, .11, .025, .005]); col = PAL[kind] * rng.uniform(.95, 1.04, len(c))[:, None]; C = col[g]; C[hole] = PAL[3] * .86; Image.fromarray((C.reshape(N, N, 3)[::-1].clip(0, 1) * 255).astype(np.uint8)).save(os.path.join(out, 'gravel.png')); print(len(c), 'grains', H.min(), H.max())
