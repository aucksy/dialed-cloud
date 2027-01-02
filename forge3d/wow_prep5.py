"""wow_prep5.py: shapes for the logo ideas (wow5.py). Called by wow_prep.py"""
from wow_prep import *
from wow_prep3 import grid


def logoA(out, look): pass
def logoB(out, look): pass


def logoC(out, look):
    n = 2000; x, y = grid(n, 262.); r = np.hypot(x, y) + 1e-3; a = np.arctan2(x, y); p = 72 * a / 6.2832 + .46 * np.sin(r / 8.) ; w = 1 - np.abs((p % 1) - .5) * 2; h = nd.gaussian_filter(w, 1.4) ** .9 * smooth(6, 60, r) + .0; h = h * (1 - .25 * np.exp(-((r - 120) / 1.2) ** 2)); save(out, 'guil.png', np.repeat(h[..., None], 3, 2) * 255)


def logoD(out, look):
    """gold thread sewn over the letter: many short threads side by side, each goes over the stroke"""
    n = 960; k = n / 480; im = Image.new('L', (n, n)); g = ImageDraw.Draw(im); f = fontf('bodonimoda_600', 400 * k); b = f.getbbox('D'); g.text((n / 2 - (b[0] + b[2]) / 2, n / 2 - (b[1] + b[3]) / 2), 'D', font=f, fill=255); m = nd.gaussian_filter(np.asarray(im, np.float32) / 255, 2.2); m = nd.maximum_filter(m, 9); d = nd.gaussian_filter(sdf(m) / k, 1.5); T = []; ang = math.radians(24); u, v = np.array([math.cos(ang), math.sin(ang)]), np.array([-math.sin(ang), math.cos(ang)]); g = np.random.default_rng(4)
    for i, s in enumerate(np.arange(-230, 230, 1.55)):
        q = np.arange(-260, 260, .5); p = u * q[:, None] + v * s; e = look_up(d, (p[:, 0] + 240) * k, (240 - p[:, 1]) * k); on = (e > 0) & (np.abs(p) < 236).all(1); c = np.flatnonzero(np.diff(np.r_[0, on.astype(int), 0]))
        for a0, a1 in zip(c[::2], c[1::2]):
            L = (a1 - a0) * .5
            if L < 2: continue
            parts = max(1, int(round(L / 92))); cut = np.linspace(q[a0], q[a1 - 1], parts + 1); cut[1:-1] += g.uniform(-9, 9, parts - 1) + (i % 3 - 1) * 8
            for z0, z1 in zip(cut, cut[1:]): t = np.linspace(0, 1, 9); w = z0 + (z1 - z0) * t; ee = np.clip(look_up(d, ((u * w[:, None] + v * s)[:, 0] + 240) * k, (240 - (u * w[:, None] + v * s)[:, 1]) * k), 0, 22); T.append(np.column_stack([(u * w[:, None] + v * s) + g.normal(0, .12, 2), 1.2 + 5.4 * np.sqrt(ee / 22) - 1.3 * (np.abs(2 * t - 1) ** 6) + g.normal(0, .18)]))
    np.save(os.path.join(out, 'thread.npy'), np.array(T, np.float32)); print('## threads', len(T))


def logoE(out, look):
    n = 960; k = n / 480; im = Image.new('L', (n, n)); g = ImageDraw.Draw(im); C = lambda x, y: ((x + 240) * k, (240 - y) * k)
    g.rectangle([*C(-128, 150), *C(-78, -150)], fill=255); g.pieslice([*C(-78 - 150, 150), *C(-78 + 150 + 62, -150)], -90, 90, fill=255); g.ellipse([*C(-78 - 150 + 52, 98), *C(-78 + 150 + 62 - 54, -98)], fill=0); g.rectangle([*C(-128, 150), *C(-78, -150)], fill=255); m = np.asarray(im, np.float32) / 255; d = nd.gaussian_filter(sdf(m) / k, 1.); P = []; s = 15.2
    for j in range(-14, 15):
        for i in range(-18, 19):
            x, y = (i + (j % 2) / 2) * s, j * s * .866; e = look_up(d, [(x + 240) * k], [(240 - y) * k])[0]
            if e > 7.4: P.append((x, y))
    np.save(os.path.join(out, 'stones.npy'), np.array(P, np.float32)); print('## stones', len(P))
