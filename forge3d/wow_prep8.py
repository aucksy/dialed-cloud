"""wow_prep8.py: shapes and prints for the third round (wow8.py). Called by wow_prep.py"""
from wow_prep7 import *


def polar(P, a, t): w = np.concatenate([P, P[:, :2]], 1); return nd.map_coordinates(w, [np.clip(t, 0, 1) * (P.shape[0] - 1), (a % 360) / 360 * P.shape[1]], order=1, mode='nearest')          # a table (how far out, angle) laid round the middle
def waves(rows, cols, ks, fall, drift, seed):
    """a table of streaks: smooth round the circle, slowly changing on the way out"""
    g = np.random.default_rng(seed); a = np.linspace(0, 2 * np.pi, cols, endpoint=False, dtype=np.float32)[None]; t = np.linspace(0, 1, rows, dtype=np.float32)[:, None]; o = np.zeros((rows, cols), np.float32)
    for k in ks: o += k ** -fall * np.cos(k * a + g.uniform(0, 6.28) + drift * k ** .35 * g.normal() * t).astype(np.float32) * (1 + .5 * np.cos(g.uniform(2, 9) * t + g.uniform(0, 6)))
    return o / o.std()
def seal(out, z, h): np.save(os.path.join(out, 'z.npy'), z.astype(np.float32)); np.save(os.path.join(out, 'half.npy'), np.array([h], np.float32))


def openwork(out, look):
    # the ground plate: rows of round polished spots, each lies on the one before
    n = int(2000 * QK); x, y = grid(n, 240.); s = 11.; R = 8.4; best = np.full((n, n), -1.); d0 = np.zeros((n, n), np.float32); a0 = np.zeros((n, n), np.float32); j0 = np.round(y / (s * .87)).astype(int)
    for dj in (-1, 0, 1):
        j = j0 + dj; off = (j % 2) * s / 2; i0 = np.round((x - off) / s).astype(int)
        for di in (-1, 0, 1): i = i0 + di; X, Y = x - i * s - off, y - j * s * .87; d = np.hypot(X, Y); idx = -j * 1000. + i + 1e6; hit = (d < R) & (idx > best); best = np.where(hit, idx, best); d0 = np.where(hit, d, d0); a0 = np.where(hit, np.arctan2(X, Y), a0)
    v = .5 + .18 * np.sin(d0 * 7.) + .30 * np.cos(2 * a0 + 1.2) * (d0 / R) ** .5 - .3 * smooth(R - .9, R, d0); save(out, 'perl.png', np.repeat(np.clip(v, 0, 1)[..., None], 3, 2) * 255)
    p = Print(); [p.tick(i * 6, 226, 233, 1.0) for i in range(60) if i % 5]; p.save(out, 'ink.png')


def sextant(out, look):
    p = Print(); [p.put(str(i or 12), i * 30, 199, 25, 'jost_600', up=True) for i in range(12)]
    for i in range(60): p.tick(i * 6, 219, 233 if i % 5 == 0 else 228, 2. if i % 5 == 0 else 1.)
    for i in range(300): i % 5 and p.tick(i * 1.2, 219, 223.5, .45)
    p.ring(218.6, .7); p.save(out, 'ink.png')
    # blue enamel over an engraved sea: rings of waves that cross
    n = int(1700 * QK); h = 242.; x, y = grid(n, h); r = np.hypot(x, y); a = np.degrees(np.arctan2(x, y)); row = np.floor(r / 5.2); f = r / 5.2 - row; w = np.sin(np.radians(a * 48) + row * math.pi); z = 1.0 * np.sin(np.pi * np.clip(f + .30 * w * np.sin(np.pi * f), 0, 1)) ** .7; seal(out, z - 1.2, h)


def eclipse(out, look):
    n = int(2400 * QK); x, y = grid(n, 240.); r = np.hypot(x, y) + 1e-3; a = np.degrees(np.arctan2(x, y)) % 360; R = 126.; t = np.clip((r - R) / (252 - R), 0, 1); rows, cols = 320, 6000; g = np.random.default_rng(8)
    big = waves(rows, cols, range(2, 12), .8, .6, 1); mid = waves(rows, cols, range(14, 90), .55, 1.1, 2); fine = waves(rows, cols, range(90, 700, 2), .45, 1.5, 3); bend = polar(waves(rows, cols, range(2, 9), 1., .8, 4), a, t) * 3.2 * t ** 1.2 + polar(waves(rows, cols, range(9, 30), 1., .8, 5), a, t) * 1.0 * t; A = a + bend; B, M, F = polar(big, A, t), polar(mid, A, t), polar(fine, A, t)
    reach = .36 + .22 * np.clip(B, -1.2, 2.4); I = np.exp(-(r - R) / (126 * np.clip(reach, .12, 1))) * (1 + .34 * M * smooth(0, .12, t) + .24 * F * smooth(0, .06, t) * (1 - .3 * t)); I = np.clip(I, 0, None) * (r > R - 3); I *= 1 - .75 * smooth(205, 240, r); inner = np.exp(-(np.maximum(r - R, 0)) / 7.)
    C = [('#fff6e6', '#ffd9a0', '#c98bff', '#3a4fc0'), ('#ffffff', '#cfe4ff', '#7aa8ff', '#1f3a9a'), ('#fff2dc', '#ffc070', '#ff7a30', '#7a1c10')][min(int(look), 2)]; q = np.clip(t * 1.25, 0, .999) * 3; i = q.astype(int); P = np.stack([rgb(c) / 255 for c in C]) ** 2.2; col = P[i] * (1 - (q - i))[..., None] + P[np.minimum(i + 1, 3)] * (q - i)[..., None]; L = col * (I ** 1.25)[..., None] * 1.05 + inner[..., None] * np.array([1., .93, .82]) * (r > R - 2)[..., None] * .8
    for k, (pa, s, q_) in enumerate(((112, 9, 1.), (121, 5, .8), (205, 7, .9), (262, 11, 1.), (271, 4, .8), (338, 6, .9))):              # rose flames on the edge
        X, Y = (a - pa) * math.pi / 180 * r, r - R; loop = np.exp(-((np.hypot(X, Y * 1.0) - s) / (s * .22)) ** 2) + .8 * np.exp(-((np.hypot(X + s * .5, Y) - s * .5) / (s * .18)) ** 2) + .5 * np.exp(-(X / s) ** 2 - (Y / (s * .5)) ** 2); L += (loop * q_ * (Y > -2))[..., None] * np.array([1., .10, .22]) * .9
    st = g.uniform(0, 1, (n, n)); sky_ = nd.gaussian_filter((st > 1 - 260 / (n * n)).astype(np.float32) * g.uniform(.2, 1, (n, n)) ** 2, 1.0 * QK + .3) * 6; L += (sky_ * (r > 170) * (I < .12))[..., None] * np.array([.9, .95, 1.]); L += np.random.default_rng(1).uniform(-.5, .5, L.shape) / 400
    save(out, 'corona.png', np.clip(L, 0, 1) ** (1 / 2.2) * 255)
    # the moon: seas and hundreds of round holes
    n = int(1300 * QK); h = 130.; x, y = grid(n, h); r = np.hypot(x, y); z = 1.3 * fbm(n, 4, 9, 6, .55)
    for k in range(520):
        s = min(3. / (g.uniform(.02, 1) ** .62) * .55, 21); b = 124 * math.sqrt(g.uniform(0, 1)); c = g.uniform(0, 6.283); sq = max(math.sqrt(max(1 - (b / 127) ** 2, .02)), .2); X, Y = x - b * math.cos(c), y - b * math.sin(c); u = X * math.cos(c) + Y * math.sin(c); v = -X * math.sin(c) + Y * math.cos(c); d = np.hypot(u / sq, v) / s; w = d < 2.2
        z[w] += (s * .16 * (np.where(d < 1, 1.5 * d ** 2 - 1.05, .45 * np.exp(-((d - 1) / .32) ** 1)) + (.35 * np.exp(-(d / .16) ** 2) if s > 8 else 0)))[w]
    seal(out, z * .75 * np.sqrt(np.clip(1 - (r / 128) ** 2, 0, 1)) + 26 * (np.sqrt(np.clip(1 - (r / 128) ** 2, 0, 1)) - 1) + 4, h)


def disco(out, look): pass
def iris(out, look): pass


def giant(out, look):
    n = int(2400 * QK); x, y = grid(n, 240.); r = np.hypot(x, y); a = np.degrees(np.arctan2(x, y)) % 360; g = np.random.default_rng(5); q = np.linspace(0, 245, 6000); w = np.zeros(6000)
    for s, k in ((120, .30), (40, .26), (12, .20), (4, .14), (1.5, .10)): w += k * nd.gaussian_filter(g.standard_normal(6000), s) * math.sqrt(s) * 1.9
    env = np.interp(q, [108, 114, 128, 137, 138.5, 163, 164.5, 172, 190, 198, 199, 201.5, 202.5, 213, 214, 217], [0, .30, .42, .55, .02, .02, .62, .95, 1., .85, .05, .05, .75, .60, .0, 0]); d = np.clip(env * (.80 + .5 * w), 0, 1.15); D = np.interp(r, q, d); T = np.interp(r, q, np.clip(.5 + .7 * nd.gaussian_filter(w, 25), 0, 1)); PAL = [('#8a6a4c', '#f4dcb4', '#d9a878'), ('#4a5a80', '#dfeaff', '#8aa4d8')][min(int(look), 1)]; c = mix(rgb(PAL[0]), rgb(PAL[1]), np.clip(D, 0, 1)[..., None]); c = mix(c, rgb(PAL[2]), (.55 * T)[..., None]); f = fbm(n, 180, 3, 2); c = c * (D * (1 + .07 * f))[..., None]; save(out, 'ring.png', c)
    # the planet from above its pole: belts of cloud round a six sided wind
    n = int(1700 * QK); h = 100.; x, y = grid(n, h); f1, f2, f3, f4 = fbm(n, 4, 31, 5), fbm(n, 4, 32, 5), fbm(n, 14, 33, 5), fbm(n, 14, 34, 5); X, Y = x + .55 * f1 + .7 * f3, y + .55 * f2 + .7 * f4; r = np.hypot(X, Y); a = np.arctan2(X, Y); hexa = r / (1 + .035 * np.cos(6 * a) * np.exp(-((r - 27) / 14) ** 2)); lat = np.degrees(np.arcsin(np.clip(hexa / 96, 0, 1))); swirl = np.sin(hexa * .9 + 3 * f3 + 5 * a * 0) ; g = np.random.default_rng(9); q = np.linspace(0, 90, 900); b = sum(k * nd.gaussian_filter(g.standard_normal(900), s) * math.sqrt(s) * 1.9 for s, k in ((30, .45), (11, .42), (4, .34), (1.6, .2))); t = np.interp(lat, q, .5 + .34 * b) + .10 * f3 * (.5 + .5 * f1) + .03 * swirl
    P = [('#8a4a22', '#d98c4a', '#f7dcaa', '#fff4dc'), ('#1c3a7a', '#3f7fd0', '#a8d4f4', '#f2fbff')][min(int(look), 1)]; N_ = [('#123a5c', '#2f7f9a', '#8fd0cc'), ('#241c6a', '#5a4ac0', '#b8a8f4')][min(int(look), 1)]; u = np.clip(t, 0, .999) * 3; i = u.astype(int); S = np.stack([rgb(c_) for c_ in P]); c = S[i] * (1 - (u - i))[..., None] + S[np.minimum(i + 1, 3)] * (u - i)[..., None]; u = np.clip(t * 1.1, 0, .999) * 2; i = u.astype(int); S = np.stack([rgb(c_) for c_ in N_]); p = S[i] * (1 - (u - i))[..., None] + S[np.minimum(i + 1, 2)] * (u - i)[..., None]; c = mix(p, c, smooth(20, 34, lat)[..., None]); c *= (1 - .35 * np.exp(-((hexa - 27) / 1.3) ** 2))[..., None]; save(out, 'planet.png', c); np.save(os.path.join(out, 'half.npy'), np.array([h], np.float32))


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


def dome_(out, look): pass
def highglass(out, look):
    n = int(1900 * QK); h = 242.; x, y = grid(n, h); r = np.hypot(x, y) + 1e-3; a = np.degrees(np.arctan2(x, y)); N = 36; z = np.zeros((n, n), np.float32)
    # a rose engine: rings that swing in and out, turned a little from ring to ring, so the light makes a flower
    ph = np.radians(a * N); R_ = r + 3.2 * np.sin(ph + r * .055) * smooth(16, 60, r) + 1.2 * np.sin(np.radians(a * 12)) * (r / 100); s = 3.1 + .012 * r; f = (R_ / s) % 1; z = 1.35 * (1 - np.abs(2 * f - 1) ** 1.7); z = np.where(r > 176, -.4, z); z += 13 * (r / 236) ** 2.6; seal(out, z, h)
    p = Print(); [p.dot(i * 6, 206, 1.1) for i in range(60) if i % 5]; p.save(out, 'ink.png')


def shutter(out, look):
    p = Print(); [p.tick(i * 6, 227, 234 if i % 5 else 231, 1. if i % 5 else 0) for i in range(60)]; p.save(out, 'ink.png')
