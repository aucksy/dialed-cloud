"""wow_prep9.py: shapes and prints for the fourth round (wow9.py): real water, sound that you can see, an open chronograph. Called by wow_prep.py"""
from wow_prep8 import *
from scipy import special


def swell(n, h, waves_, seed, slope, t=0.):
    """a quiet water surface: the slope in x and y (many soft waves from all sides). waves_ = (shortest, longest, how many)"""
    x, y = grid(n, h); g = np.random.default_rng(seed); sx, sy = np.zeros((n, n), np.float32), np.zeros((n, n), np.float32)
    for _ in range(waves_[2]): L = math.exp(g.uniform(math.log(waves_[0]), math.log(waves_[1]))); a = g.uniform(0, 6.283); k = 6.283 / L; c = np.cos(k * (x * math.cos(a) + y * math.sin(a)) + g.uniform(0, 6.283) - 2 * math.pi * t * (1 if L > 75 else 2)).astype(np.float32) * g.uniform(.5, 1); sx += c * math.cos(a); sy += c * math.sin(a)
    s = slope / math.sqrt((sx ** 2 + sy ** 2).mean()); return x, y, sx * s, sy * s


# ---------- 1 one drop in black still water ----------
def stillwater(out, look):
    n = int(2000 * QK); h = 242.; x, y = grid(n, h); f0, f1 = fbm(n, 2.2, 14, 2), fbm(n, 2.6, 15, 2); r = np.hypot(x, y) + 1e-3; q = r + 1.5 * f0 * smooth(20, 120, r); z = np.zeros((n, n))
    W_ = ((40, 13., 19, .30), (104, 17., 27, .21), (176, 23., 34, .135))
    if FILM: W_ = [[np.interp((FT - .35) % 1 + j, (0, .15, 1, 2, 3, 4, 5), c) for c in ((4, 10, 40, 104, 176, 250, 326), (8, 9, 13, 17, 23, 29, 35), (6, 9, 19, 27, 34, 42, 50), (0, .42, .30, .21, .135, .07, 0))] for j in range(5)]      # the drop falls in at .35; each ring runs to the place of the next one in a second
    for r0, lam, w, s in W_: u = q - r0; z += s * lam / 6.283 * np.cos(u * 6.283 / lam) * np.exp(-(np.abs(u) / w) ** 1.8) * (1 + .22 * f1)
    z += .16 * fbm(n, 5, 31, 2) + .03 * fbm(n, 22, 32, 2); seal(out, z, h); np.save(os.path.join(out, 'z.npy'), z.astype(np.float32))
    f = fbm(n, 3, 12, 4); d = np.hypot(x + 10, y + 40); L = (np.exp(-(d / 150) ** 2) * (.8 + .22 * f))[..., None]; c = np.array([.003, .066, .080]) * L + np.array([.0006, .0050, .0075]); save(out, 'deep.png', np.clip(c, 0, 1) ** (1 / 2.2) * 255)
    u, v = np.meshgrid((np.arange(1024) + .5) / 1024, 1 - (np.arange(512) + .5) / 512); az = np.pi / 2 - (.5 - u) * 2 * np.pi; el = np.degrees((v - .5) * np.pi); k = np.cos(az - math.radians(318)); b = np.exp(-(np.maximum(el - 58, 0) / 15) ** 2 - (np.maximum(58 - el, 0) / 30) ** 2) * (el > 0); L = b * (.05 + 1.0 * np.clip(k, 0, 1) ** 2.2 + .30 * np.clip(-k, 0, 1) ** 4); c = L[..., None] * np.array([.70, .95, 1.]) + .004; np.save(os.path.join(out, 'env.npy'), c.astype(np.float32))      # moonlight: a soft glow in the sky, no hard edge


# ---------- 2 from deep water you look up at the round window of light ----------
def lightwell(out, look):
    n = int(2400 * QK); f = 134.; x, y, sx, sy = swell(n, 240., (13, 120, 60), 21, .066); X, Y = x / f, y / f
    A = math.radians(48); bx, by = 112 * math.sin(A), 112 * math.cos(A); u, v = (x - bx) * math.cos(A) - (y - by) * math.sin(A), (x - bx) * math.sin(A) + (y - by) * math.cos(A)      # the wake of the boat
    wk = np.exp(-(np.abs(v) - .30 * np.maximum(-u, 0)) ** 2 / 26) * (u < 10) * np.exp(u / 60) * .16; sx = sx + wk * np.sign(v) * math.sin(A); sy = sy + wk * np.sign(v) * math.cos(A)
    q = 1 / np.sqrt(X ** 2 + Y ** 2 + 1); dx, dy, dz = X * q, Y * q, q; m = 1 / np.sqrt(sx ** 2 + sy ** 2 + 1); nx, ny, nz = -sx * m, -sy * m, m; ci = dx * nx + dy * ny + dz * nz; e = 1.333; k = 1 - e * e * (1 - ci ** 2); t = np.sqrt(np.maximum(k, 0)); tx, ty, tz = (e * dx + (t - e * ci) * nx, e * dy + (t - e * ci) * ny, e * dz + (t - e * ci) * nz)
    rs = ((e * ci - t) / (e * ci + t)) ** 2; rp = ((ci - e * t) / (ci + e * t)) ** 2; F = np.where(k > 0, (rs + rp) / 2, 1.); up = np.clip(tz, 0, 1); S = np.array([-.36, .40, .84]); S /= np.linalg.norm(S); g = tx * S[0] + ty * S[1] + tz * S[2]; ang = np.arccos(np.clip(g, -1, 1))
    skyc = np.stack([np.interp(up, [0, .25, .6, 1], c) for c in ((.95, .74, .46, .34), (.98, .88, .74, .66), (.92, .94, .93, .92))], -1); skyc += (np.exp(-(ang / .10) ** 2) * 9 + np.exp(-ang / .26) * .9)[..., None] * np.array([1., .95, .80]); skyc = np.where((k > 0)[..., None], skyc, 0)
    rz = dz - 2 * ci * nz; low = np.exp(-np.hypot(x + 40, y - 60) / 210); deep = np.stack([.002 + .008 * low, .030 + .130 * low, .048 + .150 * low], -1) * np.clip(1.25 + 1.2 * rz, .25, 1.4)[..., None]; C = skyc * (1 - F)[..., None] + deep * F[..., None]
    path = np.exp(-(1 / q - 1)[..., None] * np.array([1.5, .55, .42])) * np.array([.80, .97, 1.]); C = C * path
    px, py = S[0] / 1.333 / math.sqrt(1 - (1 - S[2] ** 2) / 1.777) * f, S[1] / 1.333 / math.sqrt(1 - (1 - S[2] ** 2) / 1.777) * f; print('## sun', px, py)
    lum = np.clip(C.mean(-1) - .62, 0, 2.2) + .55 * np.clip(nd.gaussian_filter(C.mean(-1), 3) - nd.gaussian_filter(C.mean(-1), 26 * QK), 0, 1); R = nd.zoom(lum, .5 / 1., order=1).astype(np.float32); m_ = len(R); gx, gy = np.meshgrid(np.arange(m_), np.arange(m_)); cx, cy = (px + 240) / 480 * m_, (240 - py) / 480 * m_; s = .0045
    for _ in range(7): R = .5 * R + .5 * nd.map_coordinates(R, [cy + (gy - cy) * (1 - s), cx + (gx - cx) * (1 - s)], order=1, mode='nearest'); s *= 2
    R = nd.zoom(R, n / m_, order=1)[:n, :n]; a = np.arctan2(x - px, y - py); G = np.random.default_rng(5); b = np.zeros_like(a)
    for kk in range(3, 40): b += kk ** -.5 * np.cos(kk * a + G.uniform(0, 6.283))
    b = np.clip(.55 + .55 * b / b.std(), 0, 2.4); far = np.hypot(x - px, y - py); R = R * (.35 + .65 * b) + .085 * b ** 1.5 * np.exp(-far / 150); C = C + R[..., None] * np.array([.10, .62, .70]) * 1.8; C = 1 - np.exp(-1.25 * C); C += G.uniform(-.5, .5, C.shape) / 300; save(out, 'up.png', np.clip(C, 0, 1) ** (1 / 2.2) * 255)


# ---------- 3 a round pool in the evening, the time lies in tiles on its floor ----------
def nightpool(out, look):
    n = int(2400 * QK); h = 240.; x, y, sx, sy = swell(n, h, (38, 170, 60), 8, 1., FT); D = 2.3; g = np.random.default_rng(3); r = np.hypot(x, y)
    hist = np.zeros((n, n))
    for s, w in ((15., 1.), (15.8, 1.), (16.7, 1.)):                # light goes through the waves and meets on the floor: a real caustic
        for ox in (0, .5): X = x + sx * s + ox * 480 / n; Y = y + sy * s; ix = ((X + h) / (2 * h) * n).astype(int); iy = ((h - Y) / (2 * h) * n).astype(int); ok = (ix >= 0) & (ix < n) & (iy >= 0) & (iy < n); hist += np.bincount(iy[ok] * n + ix[ok], minlength=n * n).reshape(n, n)
    ca = nd.gaussian_filter(hist / 6, 2.6 * QK); ca = np.clip(ca / np.median(ca), 0, 6) ** .75
    ink = words([('10:08', 0, 6)], n, 'jost_600', 128); d = sdf(ink) * 480 / n; small = words([('WED 30', 0, -70)], n, 'jost_600', 23, 1); d2 = sdf(small) * 480 / n
    def tiles(t, seed): q = np.random.default_rng(seed).uniform(-1, 1, (400, 400)); i, j = np.floor(x / t).astype(int) + 200, np.floor(y / t).astype(int) + 200; fx, fy = np.abs((x / t) % 1 - .5), np.abs((y / t) % 1 - .5); return q[j, i], smooth(.5 - .55 / t, .5 - .12 / t, np.maximum(fx, fy))
    v, gr = tiles(9.6, 1); w, gw = tiles(4.8, 2); c = mix(rgb('#0c7f90'), rgb('#129aa6'), np.clip(.5 + .32 * v, 0, 1)[..., None]); c = mix(c, rgb('#0a5f6c'), (.75 * gr)[..., None]); ed = 1 - smooth(1.0, 1.9, np.abs(d)); C2 = mix(rgb('#fff6e2'), rgb('#f3dfb8'), np.clip(.45 + .4 * w, 0, 1)[..., None]); C2 = mix(C2, rgb('#d3bd93'), (.42 * gw)[..., None]); c = mix(c, C2, smooth(-.4, .4, d)[..., None]); c = mix(c, rgb('#0a5f6c'), (ed * .55 * (d < .2))[..., None]); c = mix(c, rgb('#fff0d0'), smooth(-.4, .4, d2)[..., None])
    c = (c / 255) ** 2.2; pull = np.clip(1 - .35 * smooth(150, 190, r), 0, 1); U_, V_ = (x - sx * D * pull + h) / (2 * h) * n, (h - (y - sy * D * pull)) / (2 * h) * n; c = np.stack([nd.map_coordinates(c[..., i], [V_, U_], order=1, mode='nearest') for i in range(3)], -1); ca = nd.map_coordinates(ca, [V_, U_], order=1, mode='nearest')
    ls = np.hypot(x + 128, y - 128); L = .20 + 1.25 * np.exp(-ls / 105) + .34 * np.exp(-np.hypot(x - 90, y + 110) / 120); L *= .52 + .48 * ca; L = L * (1 - .62 * smooth(150, 197, r)); c = c * L[..., None] * np.array([.86, 1.02, 1.05]) * 1.25
    sl = np.clip(sx * -.5 + sy * .6, -3, 3); gl = np.exp(-((sl - 1.75) / .16) ** 2) * .10 + np.exp(-((sl - 1.2) / .5) ** 2) * .030; c += gl[..., None] * np.array([.70, .74, 1.]); save(out, 'pool.png', np.clip(1 - np.exp(-1.3 * c), 0, 1) ** (1 / 2.2) * 255)
    m = int(1500 * QK); X, Y = grid(m, 262.); f1, f2 = fbm(m, 7, 21, 5), fbm(m, 70, 23, 3); a = np.degrees(np.arctan2(X, Y)) % 360; q = (a + 15) / 30; t = np.random.default_rng(6).uniform(-1, 1, 14)[np.floor(q).astype(int) % 12]; R = np.hypot(X, Y); jo = np.minimum(q % 1, 1 - q % 1) * math.radians(30) * R; s = mix(rgb('#efe3cf'), rgb('#d9c7ab'), np.clip(.45 + .22 * t + .2 * f1 + .08 * f2, 0, 1)[..., None]) * (1 - .55 * (1 - smooth(.35, 1.1, jo)))[..., None]; save(out, 'stone.png', s)


# ---------- 5 gold dust on a drum shows its sound ----------
def drumhead(out, look):                                            # one pure tone of a round skin: 2 still rings and 12 still lines; the dust lies there
    g = np.random.default_rng(12); R = 184.; m = 6; zz = special.jn_zeros(m, 3); rings = R * zz[:2] / zz[2]; P = []; N = 26000
    while len(P) < N:
        r = R * np.sqrt(g.uniform(0, 1, 80000)); a = g.uniform(0, 360, 80000); t = (a / 30 + .5) % 1 - .5; dl = r * np.abs(np.sin(np.radians(t * 30))); dr = np.min([np.abs(r - q) for q in rings], 0); d = np.minimum(dr, np.where(r > 42, dl, 99)); w = (np.exp(-(d / 1.2) ** 2) + .03 * np.exp(-d / 3.5)) * (r < 181); s = g.uniform(size=80000) < w; b = np.radians(a[s]); P += list(np.stack([r[s] * np.sin(b), r[s] * np.cos(b)], 1))
    np.save(os.path.join(out, 'dust.npy'), np.array(P[:N], np.float32))


# ---------- 8 a ball that goes from cup to cup ----------
def ballrun(out, look):
    n = int(2400 * QK); h = 242.; x, y = grid(n, h); r = np.hypot(x, y); a = np.degrees(np.arctan2(x, y)) % 360; z = np.zeros((n, n))
    for R, N, c, dp in ((206., 60, 7.9, 4.6), (164., 12, 17.0, 9.5)):
        s = 360 / N; da = (a + s / 2) % s - s / 2; d = np.sqrt(np.maximum(R * R + r * r - 2 * R * r * np.cos(np.radians(da)), 0)); q = np.clip(d / c, 0, 1); z -= dp * (1 - q ** 2) ** .85; z += .5 * np.exp(-((d - c - .5) / .9) ** 2)
    z += 2.4 * smooth(134, 128, r) * -1; z += 3.2 * smooth(224, 230, r); seal(out, nd.gaussian_filter(z, 1.1 * QK + .3), h)


# ---------- 9 the open chronograph ----------
def openchrono(out, look):
    p = Print(); [p.tick(i * 6, 219, 231, 1.1) for i in range(60) if i % 5]; [p.tick(i * 1.5, 226, 231, .6) for i in range(240) if i % 4]; p.save(out, 'ink.png')
    for f, L, t in (('sub9', ('0', '50', '100'), '78'), ('sub3', ('0', '5', '10'), '6.4K')):
        q = Print(1200); q.n = 1200                                  # one small dial over the whole picture (5 x as large)
        for i in range(41): q.tick(-120 + i * 6, 206 if i % 5 else 190, 224, 3.2 if i % 5 else 7)
        for i, s in enumerate(L): q.put(s, -120 + 120 * i, 152, 46, 'jost_600', up=True)
        im = np.maximum(np.asarray(q.im, np.float32) / 255, words([(t, 0, -128)], 1200, 'jost_600', 78)); save(out, f + '.png', np.repeat(im[..., None], 3, 2) * 255)


def metronome(out, look):
    n = 1200; im = Image.new('L', (n, n)); g = ImageDraw.Draw(im); k = n / 480                      # the scale behind the arm: fine lines, wider at the bottom
    for i in range(31):
        y = 104 - i * 5.4; w = 13 + (104 - y) * .118; L = 9 if i % 5 == 0 else 5.; ww = 1.5 if i % 5 == 0 else .8
        for s in (-1, 1): g.line(((240 + s * w) * k, (240 - y) * k, (240 + s * (w - L)) * k, (240 - y) * k), fill=255, width=int(round(ww * k)))
    save(out, 'scale.png', np.repeat(np.asarray(im, np.float32)[..., None], 3, 2))


def swing(out, look):
    n = int(1600 * QK); x, y = grid(n, 262.); f, f2 = fbm(n, 2.4, 61, 6, .55), fbm(n, 6, 62, 6, .55); t = np.clip((y - 90) / 160, 0, 1); C = mix(rgb('#bfe3f4'), rgb('#4fa6de'), (t ** .8)[..., None]); c = smooth(.35, 1.2, .7 * f + .55 * f2); save(out, 'sky.png', mix(C, rgb('#ffffff'), (.9 * c)[..., None]))


def deskfan(out, look): pass
