"""mist.py <out.png> [look] [n]: a window in the rain at night. A finger wrote the time in the mist. Drops run down.
The city behind is one layer (it moves with the wrist), the mist is the second, the drops are the third."""
import math, sys
import numpy as np, cv2
from wow_prep import words, fbm, rgb, smooth, mix, sdf, look_up
from scipy import ndimage as nd
out = sys.argv[1]; look = int(sys.argv[2]) if len(sys.argv) > 2 else 0; n = int(sys.argv[3]) if len(sys.argv) > 3 else 960; s = n / 480; g = np.random.default_rng(21)
LOOK = [dict(sky=('#050a1c', '#1a2148', '#6b2f4e'), mist='#8fa0c4', k=.50, L=['#ffb347', '#ff7a2e', '#ff4d4d', '#ffe2a8', '#3fd0c9', '#7f8cff', '#ff5fa2']),
        dict(sky=('#02110f', '#0a3b38', '#c96f2a'), mist='#9fc4bb', k=.48, L=['#ffc861', '#ff9a3c', '#fff0c4', '#43e0b0', '#ff6b4a', '#8ff0e0']),
        dict(sky=('#14071f', '#4a1552', '#e0526b'), mist='#c5a5cf', k=.50, L=['#ff7ab8', '#ffb25c', '#ff4f7b', '#b58bff', '#ffe0c0', '#5fc6ff']),
        dict(sky=('#0a0c10', '#262c36', '#77828f'), mist='#c4ccd6', k=.52, L=['#ffffff', '#ffe9c9', '#dfe9f5', '#ffd08a', '#cfd8e2'])][look]
v, u = np.mgrid[0:n, 0:n].astype(np.float32); y = v / n
lin = lambda c: (c / 255.) ** 2.2
# ---------- the city: far lights that the eye does not see sharp ----------
c0, c1, c2 = (lin(rgb(h)) for h in LOOK['sky']); t = y[..., None]; sky = np.where(t < .55, mix(c0, c1, t / .55), mix(c1, c2 * .55, (t - .55) / .45)); B = (sky * .42).astype(np.float32); S = B.copy()
def disc(img, x, yy, r, col, a, edge=.22):
    x0, x1, y0, y1 = (int(max(0, x - r - 3)), int(min(n, x + r + 3)), int(max(0, yy - r - 3)), int(min(n, yy + r + 3)))
    if x1 <= x0 or y1 <= y0: return
    U, V = u[y0:y1, x0:x1] - x, v[y0:y1, x0:x1] - yy; th = np.arctan2(V, U); R = np.hypot(U, V) * (1 + .018 * np.cos(7 * th)); q = (1 - smooth(r - 1.6 * s, r, R)) * (.62 + .38 * smooth(r * .55, r * .97, R)); img[y0:y1, x0:x1] += (q * a)[..., None] * col
for i in range(230):
    depth = g.uniform(0, 1); x = g.uniform(-20, 500) * s; yy = np.clip(g.normal(.50, .19), .08, 1.02) * n; r = (3.5 + 13 * depth ** 2.2) * s; c = lin(rgb(LOOK['L'][g.integers(len(LOOK['L']))])); disc(B, x, yy, r, c, g.uniform(.12, 1.) ** 1.6 * (1.25 - .85 * depth)); disc(S, x, yy, 2.2 * s, c, 4.)
for i in range(9):                                                                     # the street: lamps in a row that comes near
    f = i / 8; x = (240 + (-1) ** i * (34 + 200 * f ** 1.4)) * s; yy = (262 + 60 * f) * s; disc(B, x, yy, (6 + 11 * f) * s, lin(rgb(LOOK['L'][0])), .9); disc(S, x, yy, 3 * s, lin(rgb(LOOK['L'][0])), 6.)
# ---------- the finger ----------
def thinning(pts, w0, w1, bead=0):
    """the way of a drop: thin at the start, it grows, and small beads stay behind"""
    m = np.zeros((n, n), np.float32); k = len(pts)
    for i, (x, yy) in enumerate(pts):
        w = (w0 + (w1 - w0) * (i / (k - 1)) ** .7) * s / 2; x, yy = x * s, yy * s; x0, x1, y0, y1 = int(max(0, x - w - 2)), int(min(n, x + w + 3)), int(max(0, yy - w - 2)), int(min(n, yy + w + 3))
        if x1 > x0 and y1 > y0: m[y0:y1, x0:x1] = np.maximum(m[y0:y1, x0:x1], np.clip(w + .5 - np.hypot(u[y0:y1, x0:x1] - x, v[y0:y1, x0:x1] - yy), 0, 1))
    return m
def stroke(lines, w):
    """each figure as the path of a finger"""
    m = np.zeros((n, n), np.uint8)
    for p in lines: q = np.round(np.array(p) * s * 16).astype(np.int32); cv2.polylines(m, [q.reshape(-1, 1, 2)], False, 255, int(w * s), cv2.LINE_AA, 4)
    return m.astype(np.float32) / 255
def oval(cx, cy, a, b, a0=-80, a1=292, lean=.06): t = np.radians(np.linspace(a0, a1, 60)); return [(cx + a * math.cos(q) - lean * b * math.sin(q), cy + b * math.sin(q)) for q in t]
def fig(d, cx, cy, h=66, w=35):
    if d == '0': return [oval(cx, cy, w * .92, h)]
    if d == '1': return [[(cx - 22, cy - h + 25), (cx + 5, cy - h), (cx + 1, cy + h)]]
    if d == '8': t = np.linspace(0, 1, 90) * 2 * math.pi; return [[(cx + w * (.80 if math.cos(q) > 0 else .98) * math.sin(2 * q) * (1.0) , cy - h * math.cos(q)) for q in t]]
    if d == ':': return [[(cx, cy - 24), (cx + .5, cy - 23)], [(cx - 1, cy + 24), (cx, cy + 25)]]
L = []; [L.extend(fig(d, x, yy)) for d, x, yy in (('1', 92, 232), ('0', 172, 230), (':', 240, 232), ('0', 306, 231), ('8', 394, 230))]
W = 21; wob = 1.1 * s; m = stroke(L, W); a, b = fbm(n, 14, 1, 3), fbm(n, 14, 2, 3); m = look_up(m, u + wob * a, v + wob * b); m = cv2.GaussianBlur(m, (0, 0), .9 * s)
runs = [(93, 296, 62, 4.6), (172, 298, 96, 5.2), (318, 296, 48, 4.4), (394, 298, 112, 5.4), (143, 262, 40, 3.6), (424, 268, 56, 3.8), (241, 262, 72, 4.2)]; drops = []
for x, yy, l, w in runs:                                                                # water that ran down from a figure
    q = np.linspace(0, 1, 130); px = x + 3.2 * np.sin(q * 5 + x) * q; m = np.maximum(m, thinning(list(zip(px, yy + l * q)), w * 1.5, w * .85)); drops.append((px[-1], yy + l + 2, w * .92))
for x, y0, y1, w in ((44, 150, 262, 4.4), (268, 40, 128, 4), (452, 180, 330, 4.6), (208, 350, 446, 4.2), (350, 20, 120, 3.6), (120, 20, 104, 3.8)): q = np.linspace(0, 1, 160); px = x + 3.2 * np.sin(q * 7 + x); m = np.maximum(m, thinning(list(zip(px, y0 + (y1 - y0) * q)), .5, w * .82) * (.55 + .45 * smooth(y0 * s, y1 * s, v))); drops.append((px[-1], y1 + 2, w * 1.15))
clear = np.clip(m, 0, 1); d = sdf(m) / s
# ---------- the mist ----------
soft = cv2.GaussianBlur(B, (0, 0), 15 * s); far = cv2.GaussianBlur(B, (0, 0), 34 * s); mist = lin(rgb(LOOK['mist'])); cloud = np.clip(.5 + .28 * fbm(n, 3, 7, 5), 0, 1); fine = fbm(n, 230, 9, 2, .7); fog = (.95 * soft + .8 * far) + mist * (LOOK['k'] * (.72 + .30 * cloud) + .012 * fine)[..., None]
fog *= (1 - .10 * np.exp(-((d + 3.5) / 3.) ** 2))[..., None]; fog += mist * (.10 * np.exp(-((d + 1.6) / 1.5) ** 2) * (.6 + .4 * np.clip(a, -1, 1)))[..., None]   # the finger pushed the mist to the side
glass = B * 1.35 + (.035 + .05 * np.clip(fine, 0, 1) * smooth(2.5, 0, d))[..., None] * mist; thin = np.clip(smooth(.35, .75, clear), 0, 1)[..., None]; C = fog * (1 - thin) + glass * thin
# ---------- the drops ----------
for i in range(1500):
    x, yy = g.uniform(6, 474), g.uniform(6, 474); r = g.choice([.55, .8, 1.2, 1.7, 2.4], p=[.42, .28, .17, .09, .04]); k = clear[int(yy * s), int(x * s)]
    if k < .1 or g.uniform() < .22: drops.append((x, yy, r))
for i in range(26): x, yy = g.uniform(20, 460), g.uniform(20, 460); clear[int(yy * s), int(x * s)] < .1 and drops.append((x, yy, g.uniform(2.6, 4.6)))
Sb = cv2.GaussianBlur(S, (0, 0), 1.2 * s)
for x, yy, r in drops:
    R = r * s; x, yy = x * s, yy * s; h = 1.18 if r > 2.5 else 1.; x0, x1, y0, y1 = int(max(0, x - R * 1.6)), int(min(n, x + R * 1.6 + 2)), int(max(0, yy - R * 2)), int(min(n, yy + R * 2 + 2))
    if x1 - x0 < 2 or y1 - y0 < 2: continue
    U, V = (u[y0:y1, x0:x1] - x) / R, (v[y0:y1, x0:x1] - yy) / (R * h); tail = np.clip(-V, 0, 1); U = U * (1 + .28 * tail ** 2 * (r > 2.5)); rr = np.hypot(U, V); a = 1 - smooth(1 - 1.2 / R, 1 + .5 / R, rr)
    nz = np.sqrt(np.clip(1 - rr ** 2, 0, 1)); sx, sy = np.clip(x - U * (1.2 - .6 * nz) * 120 * s, 0, n - 1), np.clip(yy - V * (1.2 - .6 * nz) * 150 * s, 0, n - 1); D = np.stack([nd.map_coordinates(Sb[..., k], [sy, sx], order=1) for k in range(3)], -1) * 1.15 + mist * .05
    D *= (.30 + .70 * smooth(1.02, .62, rr))[..., None]; D += (.55 * smooth(.35, .95, V * .8 + .5 * nz) * smooth(1, .7, rr))[..., None] * mist; D += (1.1 * np.exp(-(((U + .34) / .20) ** 2 + ((V + .42) / .16) ** 2)))[..., None]
    sh = np.exp(-np.clip(np.hypot(U, V - .16) - .9, 0, 9) ** 2 / .06)[..., None] * .28 * (r > 1.4); T = C[y0:y1, x0:x1] * (1 - sh); C[y0:y1, x0:x1] = T * (1 - a[..., None]) + D * a[..., None]
C *= (1 - .42 * smooth(.62, 1.02, np.hypot(u - n / 2, v - n / 2) / (n / 2)))[..., None]
glow = cv2.GaussianBlur(np.clip(C - .55, 0, 2), (0, 0), 7 * s); C = C + .35 * glow; C = C / (1 + .16 * C); C = np.clip(C, 0, 1) ** (1 / 2.2); C[np.hypot(u - n / 2 + .5, v - n / 2 + .5) > n / 2] = 0
cv2.imwrite(out, (np.clip(C[..., ::-1], 0, 1) * 255).astype(np.uint8))
