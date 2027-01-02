"""wow_prep2.py: shapes and prints for the second set of "never seen" faces (wow2.py). Called by wow_prep.py"""
from wow_prep import *

SPEC = ['#5b1bff', '#2b4bff', '#00b4ff', '#00e0a0', '#8cf000', '#ffe600', '#ff8a00', '#ff2a2a']
from wow_bars import bars


def prism(out, look):
    n = 1600; v, u = np.mgrid[0:n, 0:n].astype(np.float32); x, y = (u + .5) / n * 480 - 240, 240 - (v + .5) / n * 480; C = np.zeros((n, n, 3), np.float32); sp = np.stack([rgb(h) for h in SPEC]) / 255; g = np.random.default_rng(3)
    kit = os.environ.get('KIT') == '1'
    for i, (p, q, k) in enumerate(bars()):                                             # the light always falls to the side the hand comes from: so the rainbow can turn with the hand
        d = np.array(q) - p; D = d / np.linalg.norm(d); A = math.radians(108); L = np.array([D[0] * math.cos(A) - D[1] * math.sin(A), D[0] * math.sin(A) + D[1] * math.cos(A)]); det = d[0] * -L[1] + d[1] * L[0]; X, Y = x - p[0], y - p[1]; s = (X * -L[1] + Y * L[0]) / det; t = (d[0] * Y - d[1] * X) / det; far = (84 if i > 11 else 74) * k; w = t / far; c = np.clip(w, 0, .999) * 7; j = c.astype(int); m = (c - j)[..., None]; m = m * m * (3 - 2 * m); col = sp[j] * (1 - m) + sp[np.minimum(j + 1, 7)] * m; e = .035 + .085 * np.clip(w, 0, 1); q1 = np.interp(np.clip(s, -.2, 1.2), np.linspace(-.2, 1.2, 90), nd.gaussian_filter1d(g.normal(0, 1, 90), 1.6)); a = smooth(-e, e, s) * (1 - smooth(1 - e, 1 + e, s)) * smooth(.0, .16, w) * (1 - smooth(.80, 1., w)) * np.clip(.92 + .30 * q1, .5, 1.3)
        if kit and i > 11: C = np.zeros((n, n, 3), np.float32)
        C += col * a[..., None]; C += (np.exp(-((w - .035) / .022) ** 2) * smooth(.02, .10, s) * (1 - smooth(.90, .98, s)) * .8)[..., None]
        if kit and i > 10: save(out, {11: 'rainbow.png', 12: 'rainbow-hour.png', 13: 'rainbow-minute.png'}[i], np.clip(C, 0, 1) * 255)
    if kit: return
    save(out, 'rainbow.png', np.clip(C, 0, 1) * 255)


def melt(out, look):
    from skimage import measure
    n = 480; d = nd.gaussian_filter(sdf(nd.gaussian_filter(words(sheet('melt', [('10', 0, 84), ('08', 0, -84)]), n, 'outfit_600', 200, 12), 2.2)), 1.6)[None].astype(np.float32) + 4; H = 33.; z = np.arange(-34, 35, dtype=np.float32)[:, None, None]; V = np.sqrt(np.maximum(H - np.minimum(d, H), 0) ** 2 + (z * 1.2) ** 2) - H; Y, X = np.mgrid[0:n, 0:n].astype(np.float32); g = np.random.default_rng(6)
    drops = [(-150, 128, 17), (-168, 92, 8), (152, 150, 11), (170, 60, 15), (-158, -30, 11), (166, -46, 8), (-142, -160, 14), (150, -168, 17), (0, 206, 9), (24, -214, 12), (-196, 20, 7), (198, 8, 9), (-96, 186, 7), (98, -196, 6), (-20, 4, 8)]
    if SHEET: drops = [(0, 0, 17)] if SHEET == 'none' else []
    for x, y, r in drops: D = np.sqrt((X - 240 - x) ** 2 + ((Y - 240 + y) * .96) ** 2 + z ** 2) - r; k = 15.; h = np.clip(.5 + .5 * (V - D) / k, 0, 1); V = mix(V, D, h) - k * h * (1 - h)
    V = V + 1.15 * np.sin(Y / 27. + .9 * np.sin(X / 31.) + 1.1) * np.clip((d - 9) / 8, 0, 1)                # it is liquid: the top is never flat
    v, t, _, _ = measure.marching_cubes(V, 0.); v = np.stack([v[:, 2] - 240 + .5, 240 - .5 - v[:, 1], v[:, 0] - 34], 1); np.savez(os.path.join(out, 'melt.npz'), V=v.astype(np.float32), F=t[:, ::-1].astype(np.int32))


def sequin(out, look):
    n = 960; m = nd.gaussian_filter(words([('10', 0, 80), ('08', 0, -80)], n, 'outfit_600', 184, 8), 3.); f = fbm(n, 5, 3, 3); g = np.random.default_rng(2); P = []; dx, dy = 11.4, 8.6
    for j in range(-29, 30):
        for i in range(-22, 23):
            x, y = (i + (j % 2) / 2) * dx, j * dy
            if math.hypot(x, y) < 246: a, w = (look_up(q, [(x + 240) * n / 480], [(240 - y) * n / 480])[0] for q in (m, f)); P.append((x, y, a > .5, a, w, g.normal(), g.normal()))
    np.save(os.path.join(out, 'sequin.npy'), np.array(P, np.float32))


def orrery(out, look):
    n = 2000; g = np.random.default_rng(5); c = mix(rgb(['#050a22', '#1c0526', '#031a1c', '#0b0b0e'][int(look)])[None, None], rgb(['#142a66', '#5a1650', '#0c5250', '#3a3a44'][int(look)])[None, None], np.clip(.4 + .30 * fbm(n, 3, 2, 6), 0, 1)[..., None]); sp = nd.gaussian_filter((g.uniform(0, 1, (n, n)) > .9975).astype(np.float32), .8) * 5; c = c + np.minimum(sp, 1.4)[..., None] * mix(rgb('#ffdf9a'), rgb('#9ac4ff'), (g.uniform(0, 1, (n, n)) > .5)[..., None]); save(out, 'night.png', c)


def knot(out, look): pass
def lock(out, look): pass
def acryl(out, look): pass
