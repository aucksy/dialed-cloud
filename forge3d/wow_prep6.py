"""wow_prep6.py: shapes for the sixth set (wow6.py). Called by wow_prep.py"""
from wow_prep import *

ROWS = [('10', -2, 80), ('08', 2, -80)]


def even(P, step=1.6, close=True):
    """a line with points at the same distance, a little smooth"""
    P = np.asarray(P, float); Q = np.vstack([P, P[:1]]) if close else P; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; m = max(8, int(s[-1] / step)); t = np.linspace(0, s[-1], m, endpoint=not close); O = np.stack([np.interp(t, s, Q[:, k]) for k in (0, 1)], 1); return np.stack([nd.gaussian_filter1d(O[:, k], 1.1, mode='wrap' if close else 'nearest') for k in (0, 1)], 1)


def coil(x, y, size, a, kind, turns=5, seed=0):
    """a strip of paper rolled up and pressed: drop = one point, leaf = two points, roll = round, curl = an open scroll"""
    t = np.linspace(0, 1, 90 * turns); b = t * turns * 2 * math.pi; s = .10 + .90 * t ** .85
    if kind == 'curl': s = .06 + .94 * t ** 1.5; X, Y = s * np.cos(b), s * np.sin(b); e = np.linspace(0, 1, 60); X, Y = np.r_[X, 1 + .10 * np.sin(e * 3) * 0 + e * .25], np.r_[Y, e * 2.6]; X[-60:] = 1 + .55 * e ** 2; 
    elif kind == 'roll': X, Y = s * np.cos(b), s * np.sin(b)
    else:
        c, n = np.cos(b), np.sin(b)
        if kind == 'drop': w = np.where(c > 0, (1 - c ** 2.2 * (c > 0)), 1.) if False else 1 - .62 * np.clip(c, 0, 1) ** 1.3; X, Y = s * c * (1 + .55 * np.clip(c, 0, 1) ** 2) - .28 * (1 - s) * -1, s * n * w * .70
        else: X, Y = s * c * 1.5, s * n * np.abs(n) ** .45 * .74
    X, Y = X * size, Y * size; A = math.radians(90 - a); return np.stack([x + X * math.cos(A) - Y * math.sin(A), y + X * math.sin(A) + Y * math.cos(A)], 1)


def quill(out, look):
    from skimage import measure
    n = 1440; k = n / 480; f = words(sheet('quill', ROWS), n, 'outfit_600', 190, 11); d = nd.gaussian_filter(sdf(f) / k, 1.8); L = {}; i = 0
    for q, lev in enumerate((-3.6, -.5, 2.6, 5.7, 8.8, 11.9)):
        for P in measure.find_contours(d, lev):
            if len(P) < 40: continue
            P = np.stack([P[:, 1] / k - 240, 240 - P[:, 0] / k], 1); L[f's{i}'] = even(P[:-1]).astype(np.float32); L[f'c{i}'] = q; L[f'o{i}'] = 0; i += 1
    who = -1; spots = []
    def add(P, c, h=1): nonlocal i; L[f's{i}'] = P.astype(np.float32); L[f'c{i}'] = 10 + c; L[f'o{i}'] = h; L[f'w{i}'] = who; i += 1
    def flower(x, y, r, m, c, c2, a0=0): nonlocal who; who = len(spots); spots.append((x, y, r)); [add(coil(*(np.array([x, y]) + r * .98 * np.array([math.sin(math.radians(a0 + j * 360 / m)), math.cos(math.radians(a0 + j * 360 / m))])), r * .60, a0 + j * 360 / m + 180, 'drop', 5), c) for j in range(m)]; add(coil(x, y, r * .30, 0, 'roll', 6), c2, 2); who = -1
    if SHEET.isdigit(): np.savez(os.path.join(out, 'quill.npz'), n=i, spots=np.zeros((0, 3)), **L); return
    A = lambda a, r: (r * math.sin(math.radians(a)), r * math.cos(math.radians(a)))
    flower(*A(66, 194), 28, 8, 0, 1); flower(*A(88, 202), 19, 6, 2, 0, 20); flower(*A(41, 206), 18, 6, 1, 3, 10); flower(*A(246, 194), 28, 8, 3, 1, 12); flower(*A(268, 202), 19, 6, 0, 1, 20); flower(*A(221, 206), 18, 6, 2, 0)
    for a, r, s_, t, kd in ((102, 206, 11, 185, 'leaf'), (111, 214, 8, 200, 'leaf'), (76, 224, 7, 165, 'leaf'), (52, 224, 7, 325, 'leaf'), (27, 209, 11, 300, 'leaf'), (18, 216, 8, 285, 'leaf'), (282, 206, 11, 5, 'leaf'), (291, 214, 8, 20, 'leaf'), (256, 224, 7, 345, 'leaf'), (232, 224, 7, 145, 'leaf'), (207, 209, 11, 120, 'leaf'), (198, 216, 8, 105, 'leaf')): add(coil(*A(a, r), s_, t, kd, 4), 4)
    for a, r, s_ in ((119, 218, 4.5), (126, 220, 3.2), (10, 220, 4.5), (3, 221, 3.2), (299, 218, 4.5), (306, 220, 3.2), (190, 220, 4.5), (183, 221, 3.2)): add(coil(*A(a, r), s_, 0, 'roll', 5), 1 if s_ > 4 else 0)
    np.savez(os.path.join(out, 'quill.npz'), n=i, spots=np.array(spots), **L)


def party(out, look): np.save(os.path.join(out, 'seed.npy'), np.random.default_rng(5).uniform(0, 1, (400, 6)))
