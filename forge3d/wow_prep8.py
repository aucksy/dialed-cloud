"""wow_prep8.py: shapes and prints for the third round (wow8.py). Called by wow_prep.py"""
from wow_prep7 import *


FILM = bool(os.environ.get('FILM')); FT = float(os.environ.get('FILM') or 0); FW = 2 * math.pi * FT      # wowf.sh: the place in a looping film, 0..1
def drift(f):
    """film: a soft field passes once from left to right; its two ends are clear sky"""
    n = len(f); u = np.arange(n) / n; w = smooth(0, .16, u) * smooth(0, .16, 1 - u); g = w * f - .5 * (1 - w); s = FT * n; a = int(s); return np.roll(g, a, 1) * (1 - s + a) + np.roll(g, a + 1, 1) * (s - a)
def polar(P, a, t): w = np.concatenate([P, P[:, :2]], 1); return nd.map_coordinates(w, [np.clip(t, 0, 1) * (P.shape[0] - 1), (a % 360) / 360 * P.shape[1]], order=1, mode='nearest')          # a table (how far out, angle) laid round the middle
def waves(rows, cols, ks, fall, drift, seed):
    """a table of streaks: smooth round the circle, slowly changing on the way out"""
    g = np.random.default_rng(seed); a = np.linspace(0, 2 * np.pi, cols, endpoint=False, dtype=np.float32)[None]; t = np.linspace(0, 1, rows, dtype=np.float32)[:, None]; o = np.zeros((rows, cols), np.float32)
    for k in ks: o += k ** -fall * np.cos(k * a + g.uniform(0, 6.28) + drift * k ** .35 * g.normal() * t).astype(np.float32) * (1 + .5 * np.cos(g.uniform(2, 9) * t + g.uniform(0, 6)))
    return o / o.std()
def seal(out, z, h): np.save(os.path.join(out, 'z.npy'), z.astype(np.float32)); np.save(os.path.join(out, 'half.npy'), np.array([h], np.float32))


def openwork(out, look):
    p = Print(); [p.tick(i * 6, 226, 233, .8) for i in range(60) if i % 5]; p.save(out, 'ink.png')


def sextant(out, look):
    """a court of pale stone: rings of cut stones round a flat middle"""
    n = int(1900 * QK); h = 242.; x, y = grid(n, h); r = np.hypot(x, y); a = np.degrees(np.arctan2(x, y)) % 360; J = np.full((n, n), 9., np.float32); idc = np.zeros((n, n)); g = np.random.default_rng(3); E = [0, 40, 78, 116, 160, 172, 226, 262]; N = [1, 12, 24, 24, 36, 120, 60, 72]
    for k in range(len(E) - 1):
        b = (r >= E[k]) & (r < E[k + 1]); m = N[k]; off = 0 if k in (4, 5) else 180 / m; q = (a + off) / 360 * m; d = np.minimum(q % 1, 1 - q % 1) / m * 2 * math.pi * r if m > 1 else 9 + 0 * r; d = np.minimum(d, np.minimum(r - E[k] if k else 9 + 0 * r, E[k + 1] - r)); J = np.where(b, d, J); idc = np.where(b, k * 200 + np.floor(q % m), idc)
    t = g.uniform(-1, 1, 2000)[idc.astype(int)]; f1, f2, f3 = fbm(n, 5, 21, 4), fbm(n, 40, 22, 4), fbm(n, 180, 23, 2); band = ((r > 160) & (r < 172)); z = -.9 * (1 - smooth(.25, .9, J)) + .05 * f2 + .05 * f3 + .06 * t; z += 2.2 * smooth(226, 227.5, r); seal(out, nd.gaussian_filter(z, .7), h)
    c = mix(rgb('#faf3e6'), rgb('#ecdfc8'), np.clip(.40 + .26 * t + .20 * f1 + .10 * f2, 0, 1)[..., None]); c = mix(c, rgb('#46618a'), (band * .92 * (.85 + .1 * f2))[..., None]); c *= (1 + .025 * f3 - .30 * (1 - smooth(.2, .9, J)))[..., None]; save(out, 'stone.png', c)


def eclipse(out, look):
    n = int(2400 * QK); x, y = grid(n, 240.); r = np.hypot(x, y) + 1e-3; a = np.degrees(np.arctan2(x, y)) % 360; R = 104.; t = np.clip((r - R) / (252 - R), 0, 1); rows, cols = 320, 6000; g = np.random.default_rng(8)
    big = waves(rows, cols, range(2, 12), .8, .6, 1); mid = waves(rows, cols, range(14, 90), .55, 1.1, 2); fine = waves(rows, cols, range(90, 700, 2), .45, 1.5, 3); bend = polar(waves(rows, cols, range(2, 9), 1., .8, 4), a, t) * 3.2 * t ** 1.2 + polar(waves(rows, cols, range(9, 30), 1., .8, 5), a, t) * 1.0 * t; A = a + bend; B, M, F = polar(big, A, t), polar(mid, A, t), polar(fine, A, t)
    reach = .30 + .24 * np.clip(B, -1.0, 2.4); I = np.exp(-(r - R) / (120 * np.clip(reach, .12, 1))) * (1 + .20 * M * smooth(0, .12, t) + .11 * F * smooth(0, .06, t) * (1 - .3 * t)); I = np.clip(I, 0, None) * (r > R - 3); I *= (1 - smooth(165, 234, r)) ** 1.3; inner = np.exp(-(np.maximum(r - R, 0)) / 7.)
    C = [('#ffffff', '#f6efe4', '#cfd6ea', '#6a7cb0'), ('#ffffff', '#cfe4ff', '#7aa8ff', '#1f3a9a'), ('#fff2dc', '#ffc070', '#ff7a30', '#7a1c10')][min(int(look), 2)]; q = np.clip(t * 1.25, 0, .999) * 3; i = q.astype(int); P = np.stack([rgb(c) / 255 for c in C]) ** 2.2; col = P[i] * (1 - (q - i))[..., None] + P[np.minimum(i + 1, 3)] * (q - i)[..., None]; L = col * (I ** 1.25)[..., None] * .80 + inner[..., None] * np.array([1., .93, .82]) * (r > R - 2)[..., None] * .8
    for k, (pa, s, q_) in enumerate(((112, 9, 1.), (121, 5, .8), (205, 7, .9), (262, 11, 1.), (271, 4, .8), (338, 6, .9))[:3]):              # rose flames on the edge
        X, Y = (a - pa) * math.pi / 180 * r, r - R; loop = np.exp(-((np.hypot(X, Y * 1.0) - s) / (s * .22)) ** 2) + .8 * np.exp(-((np.hypot(X + s * .5, Y) - s * .5) / (s * .18)) ** 2) + .5 * np.exp(-(X / s) ** 2 - (Y / (s * .5)) ** 2); L += (loop * q_ * (Y > -2))[..., None] * np.array([1., .10, .22]) * .9
    st = g.uniform(0, 1, (n, n)); sky_ = nd.gaussian_filter((st > 1 - 260 / (n * n)).astype(np.float32) * g.uniform(.2, 1, (n, n)) ** 2, 1.0 * QK + .3) * 6; L += (sky_ * (r > 170) * (I < .12))[..., None] * np.array([.9, .95, 1.]); L += np.random.default_rng(1).uniform(-.5, .5, L.shape) / 400
    m = 1000; X, Y = grid(m, 150.); q = np.hypot(X, Y) + 1e-3; b = np.arctan2(X, Y) + math.radians(20); fl = 1.6 * np.exp(-(q / 5.) ** 2) + .50 * np.exp(-q / 9.) + .05 * np.exp(-q / 26.)
    for k, (L_, wd) in enumerate(((95, 1.), (60, .8), (95, 1.), (60, .8), (95, 1.), (60, .8))): A_ = k * math.pi / 6; u_, v_ = X * math.sin(A_) + Y * math.cos(A_), X * math.cos(A_) - Y * math.sin(A_); fl += .55 * np.exp(-np.abs(u_) / (L_ * .22)) * np.exp(-(v_ / (wd * (1 - np.clip(np.abs(u_) / L_, 0, .9)))) ** 2)
    fl *= 1 - smooth(50, 146, q); save(out, 'flare.png', np.clip(fl[..., None] * np.array([1., .95, .86]), 0, 1) ** (1 / 2.2) * 255)
    save(out, 'corona.png', np.clip(L, 0, 1) ** (1 / 2.2) * 255)
    # the moon: seas and hundreds of round holes
    n = int(1300 * QK); h = 130.; x, y = grid(n, h); r = np.hypot(x, y); z = 1.3 * fbm(n, 4, 9, 6, .55)
    for k in range(520):
        s = min(3. / (g.uniform(.02, 1) ** .62) * .55, 21); b = 124 * math.sqrt(g.uniform(0, 1)); c = g.uniform(0, 6.283); sq = max(math.sqrt(max(1 - (b / 127) ** 2, .02)), .2); X, Y = x - b * math.cos(c), y - b * math.sin(c); u = X * math.cos(c) + Y * math.sin(c); v = -X * math.sin(c) + Y * math.cos(c); d = np.hypot(u / sq, v) / s; w = d < 2.2
        z[w] += (s * .16 * (np.where(d < 1, 1.5 * d ** 2 - 1.05, .45 * np.exp(-((d - 1) / .32) ** 1)) + (.35 * np.exp(-(d / .16) ** 2) if s > 8 else 0)))[w]
    seal(out, z * .75 * np.sqrt(np.clip(1 - (r / 128) ** 2, 0, 1)) + 26 * (np.sqrt(np.clip(1 - (r / 128) ** 2, 0, 1)) - 1) + 4, h)


def disco(out, look):
    """a pale plaster wall in the shade; the ball throws small spots of sun on it"""
    n = int(2000 * QK); x, y = grid(n, 240.); r = np.hypot(x, y - 74); f = fbm(n, 5, 3, 4); f2 = fbm(n, 60, 9, 3); base = [('#6a86a2', '#4a6480'), ('#aebccb', '#93a5b8'), ('#c4c0b4', '#aaa699')][min(int(look), 2)]; save(out, 'wall.png', mix(rgb(base[0]), rgb(base[1]), smooth(-200, 260, x * .6 - y + 40 * f)[..., None]) * (1 + .02 * f2)[..., None]); L = np.zeros((n, n), np.float32); g = np.random.default_rng(6)
    for k, R in enumerate((112, 134, 158, 184, 212, 242, 275, 310)):
        m = 15 + 3 * k
        for i in range(m):
            if g.random() < .58: continue
            a = math.radians(360 / m * (i + .5 * (k % 2) + g.uniform(-.12, .12)) + 6 + 5 * k); px, py = R * math.sin(a), R * math.cos(a)
            if abs(px) < 128 and -262 < py < -118: continue
            u, v = (x - px) * math.sin(a) + (y - 74 - py) * math.cos(a), (x - px) * math.cos(a) - (y - 74 - py) * math.sin(a); d = (np.abs(u / (4.6 + .014 * R)) ** 2.6 + np.abs(v / (3.9 + .006 * R)) ** 2.6) ** (1 / 2.6); L += (1 - smooth(.55, 1.35, d)) * g.uniform(.35, 1.)
    save(out, 'spots.png', np.clip(L[..., None] * np.array([1., .80, .48]), 0, 1) ** (1 / 2.2) * 255)


def giant(out, look):
    n = int(2600 * QK); H = 440.; x, y = grid(n, H); r = np.hypot(x, y); g = np.random.default_rng(5); q = np.linspace(0, 450, 9000); w = np.zeros(9000)
    for sd, k in ((160, .30), (50, .26), (16, .22), (5, .16)): f = nd.gaussian_filter(g.standard_normal(9000), sd); w += k * f / f.std()
    env = np.interp(q, [212, 222, 268, 274, 276, 330, 348, 350, 362, 364, 392, 396, 398, 418, 424], [0, .22, .40, .55, .82, 1., .92, .04, .04, .62, .72, .55, .05, .30, 0]); d = np.clip(env * (.86 + .32 * w), 0, 1); D = np.interp(r, q, d); T = np.interp(r, q, np.clip(.5 + .5 * w, 0, 1)); P = [('#cdb592', '#fff3dc'), ('#9ab0cc', '#f2f8ff')][min(int(look), 1)]; save(out, 'ring.png', mix(rgb(P[0]), rgb(P[1]), T[..., None])); save(out, 'alpha.png', np.repeat(D[..., None], 3, 2) * 255)


def sector(out, look):
    p = Print(); p.ring(224.5, .9); p.ring(215.5, .9); [p.tick(i * 6, 215.5, 224.5, 1.0 if i % 5 else 3.4) for i in range(60)]; [p.put(t, i * 30, 231.6, 9.5, 'jost_600', up=False, flip=90 < i * 30 < 270) for i, t in enumerate(('60', '5', '10', '15', '20', '25', '30', '35', '40', '45', '50', '55'))]
    for i in range(12):
        if i in (0, 3, 9): p.put(str(i or 12), i * 30, 180, 45, 'jost_400', up=True)
    p.save(out, 'ink.png'); q = Print(); [q.tick(i * 90, 0, 140, .7) for i in range(4)]; q.ring(118, .7)
    X, Y = q.C(180, 98); k = q.k; q.g.ellipse((X - 47 * k, Y - 47 * k, X + 47 * k, Y + 47 * k), fill=0); w = Print(); 
    for i in range(60): A = math.radians(i * 6); r0, r1 = 34.5, (40.5 if i % 5 else 42.5); c = lambda r: (X + r * k * math.sin(A), Y - r * k * math.cos(A)); w.g.line((*c(r0 + (0 if i % 5 else -1)), *c(r1)), fill=255, width=int((.8 if i % 5 else 1.7) * k))
    for t, i in (('60', 0), ('15', 15), ('30', 30), ('45', 45)): A = math.radians(i * 6); f = fontf('jost_600', 9.5 * k); b = f.getbbox('0'); cx, cy = X + 25.5 * k * math.sin(A), Y - 25.5 * k * math.cos(A); w.g.text((cx - f.getlength(t) / 2, cy - (b[1] + b[3]) / 2), t, font=f, fill=255)
    e = np.maximum(p.a(), np.maximum(q.a() * .55, w.a() * .95)); n = e.shape[0]; f = fbm(n, 9, 4, 3); c = mix(rgb('#f6f3ec'), rgb('#efeae0'), np.clip(.5 + .3 * f, 0, 1)[..., None]); c = mix(c, rgb('#101216'), e[..., None]); save(out, 'dial.png', c); save(out, 'ink.png', np.repeat(e[..., None], 3, 2) * 255)
    n = int(1900 * QK); h = 242.; x, y = grid(n, h); r = np.hypot(x, y); d = np.hypot(x, y + 98); z = 4.5 * smooth(206, 200.5, r) * 1. + 0 * r; z = np.where(r < 146, 4.5 - 3.2 * smooth(146, 142.5, r), z); s = 3.4 * smooth(47.5, 44, d) + 1.6 * smooth(32.5, 30.5, d); z = z - s; z += .06 * fbm(n, 22, 7, 2); z = np.where(r > 236, 1.6 * smooth(236, 241, r), z); seal(out, nd.gaussian_filter(z, .8), h)


def highglass(out, look):
    """a pale morning sky with a few soft clouds; the sun stands behind the glass, top left"""
    n = int(1800 * QK); x, y = grid(n, 262.); f = fbm(n, 2.2, 41, 6, .55); f2 = fbm(n, 5, 42, 6, .55); f, f2 = [drift(q) for q in (f, f2)] if FILM else (f, f2); c = np.clip(.5 + .55 * f + .22 * f2, 0, 1); cl = smooth(.56, .95, c); s_ = np.exp(-np.hypot(x + 105, y - 110) / 120); b = mix(rgb('#5f97d6'), rgb('#bcd8f2'), np.clip(.35 + (x - y) * -.0016 + .55 * s_, 0, 1)[..., None]); b = mix(b, rgb('#fffaf2'), (cl * .88)[..., None]); b = mix(b, rgb('#fff2d8'), np.clip(s_ * .75, 0, 1)[..., None]); save(out, 'sky.png', b)


def shutter(out, look):
    """a blue morning sea with one small white sail"""
    n = int(2000 * QK); x, y = grid(n, 240.); hz = -42.; f = fbm(n, 3, 51, 6, .5); f2 = fbm(n, 7, 57, 6, .55); t = np.clip((y - hz) / 170, 0, 1); C = np.stack([rgb(c) for c in ('#c4dcec', '#a4cae6', '#7aafdc', '#5c98d0', '#4a88c4')]); q = np.clip(t * 1.05, 0, .999) * 4; i = q.astype(int); sky_ = C[i] * (1 - (q - i))[..., None] + C[np.minimum(i + 1, 4)] * (q - i)[..., None]
    st = nd.gaussian_filter1d(.6 * f + .6 * f2, 16 * QK, axis=1); cl = smooth(.05, .9, st) * np.exp(-((y - hz - 17) / 13) ** 2); sky_ = mix(sky_, rgb('#ffffff'), (.75 * cl)[..., None])
    dep = np.clip((hz - y) / 100, 0, 1); wv = np.sin(4 * math.pi * FT + 900 / (dep * 26 + 1.6) + 2.4 * fbm(n, 9, 52, 4)) * .5 + .5 * fbm(n, 60, 53, 2) * dep ** .5; sea = mix(rgb('#3f82b4'), rgb('#2f8fa6'), (dep ** .7)[..., None]) * (1 + .09 * wv)[..., None]; gl = np.exp(-((x + 46) / (14 + 60 * dep)) ** 2) * np.clip(.15 + 1.0 * wv, 0, 1) * (1 - .3 * dep); sea = mix(sea, rgb('#ffffff'), np.clip(.8 * gl, 0, 1)[..., None]); c = np.where((y > hz)[..., None], sky_, sea)
    X, Y = x - (46 if not FILM else (166 - 240 * FT) % 240 - 120), y - (hz - 3); e = lambda d: np.clip(d * n / 480 + .5, 0, 1); s1 = e(np.minimum.reduce([X + .4 - .04 * Y, (Y - 2.4), (9.5 - X * 1.0) - (Y - 2.4) * .37]) * 1.); s1 = s1 * (X > 0) ; s2 = e(np.minimum.reduce([-X - .5, Y - 3.4, X + 6.8 - (Y - 3.4) * .34])); hull = e(np.minimum.reduce([Y + 1.0 - .02 * X ** 2 * .3, 1.6 - Y, 8.6 + X - (1.6 - Y) * .8, 9.6 - X - (1.6 - Y) * .8])); c = mix(c, rgb('#ffffff'), s1[..., None]); c = mix(c, rgb('#e6edf2'), s2[..., None]); c = mix(c, rgb('#24405e'), hull[..., None]); save(out, 'sea.png', c)
