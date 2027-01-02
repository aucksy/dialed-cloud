"""a page of a passport: the security print, the stamps of the day, the big time stamp (two states), and the hologram bird for each moment of the film.   python info_passport_prep.py <look> <folder>"""
import colorsys, sys
from info_b5_draw import *
look, out = int(sys.argv[1]), sys.argv[2]; os.makedirs(out, exist_ok=True); Q = 4; N = 480 * Q
KIT = 'kit' in sys.argv or os.environ.get('GITHUB_REF_NAME', '').startswith('model/b1')      # only what the parts for the watch need
v = (np.arange(N) + .5) / Q - 240; X, Y = np.meshgrid(v, -v); RR, AA = np.hypot(X, Y), np.arctan2(X, Y)
IRIS = [('#f58fa6', '#fcdcc8', '#c2ecd4', '#7fcbd6'), ('#a7bdf0', '#c3b2ee', '#efb0cf', '#f6c7a8'), ('#f2d08a', '#f0b48c', '#e79a9f', '#b79bd2'), ('#9fd9cf', '#a5cbe8', '#bcb7ea', '#e7b6d6')][look]
f1, f2 = fibres(N, 3, 1500), fibres(N, 5, 1100)


def iris(t, k=1.): t = np.clip(t, 0, 1) * 3; i = np.minimum(t.astype(int), 2); f = (t - i)[..., None]; C = np.array([rgb(c) for c in IRIS]) ** k; return C[i] * (1 - f) + C[i + 1] * f


# ---------- security print ----------
a = .5 + (.9 * X - .55 * Y) / 520 + .05 * np.sin(Y / 40); paper = .78 * iris(a) + .22 * np.array((1., .985, .94)); page = paper * (1 + .016 * cloud((N, N), 8, 2, n=3)[..., None] + .02 * cloud((N, N), 300, 3)[..., None]) - .05 * f1[..., None] * (.4, 1, .8)
stripe = lambda f, gap, w: np.clip((w - np.abs((f / gap) % 1 - .5) * gap) * 1.6 + .5, 0, 1)
w1 = stripe(Y + 9 * np.sin(X / 26) + 5 * np.sin(X / 61 + 1) + 7 * np.sin(Y / 50 + X / 90), 5., .55); w2 = stripe(Y * .5 + X * .86 + 10 * np.sin((X * .5 - Y * .86) / 23) + 6 * np.sin(Y / 44), 6.4, .55)
page = lay(page, 0, w1 * 0); page = page * (1 - .46 * w1[..., None] * (1 - iris(a, 3.6))) ; page = page * (1 - .20 * w2[..., None] * (1 - iris(1 - a, 3.)))
def rosette(x, y, r, n, m, k):                                                                             # guilloche flowers, as an old engine turned them
    global page; I = Ink(Q); u = np.linspace(0, 2 * np.pi, 900)
    for i in range(m): p = i / m * 2 * np.pi / n; q = r * (.62 + .30 * np.sin(n * (u + p)) + .08 * np.sin(3 * n * u + p)); I.line(list(zip(x + q * np.sin(u), y + q * np.cos(u))), .5)
    page = page * (1 - k * I.out()[..., None] * (1 - iris(a, 4.)))
rosette(0, 0, 226, 12, 9, .26); rosette(0, 0, 118, 8, 8, .16)
page *= 1 - .30 * np.clip(RR - 205, 0, 30)[..., None] / 30 * np.array((.5, .8, .6)); tex = .5 + .05 * cloud((N, N), 7, 8, n=3) + .10 * f1 - .05 * f2; save(page, f'{out}/page.png')
if KIT: save(tex, f'{out}/page_h.png'); sys.exit()

# ---------- stamps ----------
INKS = dict(green='#0c6b3c', violet='#64219a', black='#23262e', blue='#0b5fb4', red='#c3122c', orange='#c9500b', navy=('#0d1f6b', '#3a0f6e', '#7a0f2a', '#0b3f4a')[look]); F, F2 = 'barlowsemicondensed_700', 'barlowsemicondensed_700'
stamps = np.ones((N, N, 3), np.float32)


def worn(m, seed, dry=1.):
    """ink from a rubber stamp: more at the edges, a little less in the middle, small dry places"""
    m = bite(m, seed, .16, 5); edge = np.clip(m - blur(m, 5) * .9, 0, 1); p = .80 + .30 * edge + .07 * cloud(m.shape, 160, seed + 1) - .10 * dry * np.clip(cloud(m.shape, 90, seed + 2, n=5) - .35, 0, 1.2) - .5 * dry * (cloud(m.shape, 3.4, seed + 3, n=2) > 1.75); return np.clip(m * np.clip(p, 0, 1), 0, 1)


def stamp(ink, x, y, a, seed, draw):
    global stamps; I = Ink(Q, 150, 150); draw(I); m = np.zeros((N, N), np.float32); s = I.out(a); k = s.shape[0]; X0, Y0 = int((x + 240) * Q - k / 2), int((240 - y) * Q - k / 2); m[Y0:Y0 + k, X0:X0 + k] = s; w = worn(m, seed)[..., None]; stamps = stamps * (1 - w * (1 - rgb(INKS[ink]) * .98))


def steps(I): I.ring(0, 0, 55, 3.2, ry=38); I.ring(0, 0, 50, 1., ry=33); I.sign('steps', -23, 17, 20); I.text('STEPS', 9, 17, 17.5, F2, gap=.6); I.text('6,432', 0, -8, 37, F)
def heart(I):
    q = [at_(i * 60, 53) for i in range(6)]; I.line(q, 3.2, close=True); I.line([at_(i * 60, 47.5) for i in range(6)], 1., close=True); I.sign('heart', 0, 24, 22); I.text('68', 0, -4, 42, F); I.text('HEART', 0, -30, 17, F2, gap=.5)
def weather(I):
    P = [(-46, -44)] + [(46 * math.cos(t), 4 + 42 * math.sin(t)) for t in np.linspace(math.pi, 0, 50)] + [(46, -44)]; I.line(P, 3.2, close=True); I.line([(x * .885, -39 if y < -40 else 4 + (y - 4) * .88) for x, y in P], 1., close=True); I.sign('sun', 0, 22, 29); I.text('21°', 3, -9, 40, F); I.text('SUNNY', 0, -31.5, 15.5, F2, gap=.6)
def rain(I): I.line([(-52, -31), (52, -31), (52, 31), (-52, 31)], 3.2, close=True); I.line([(-52, 8), (52, 8)], 1.4); I.sign('drop', -26, 19.5, 18); I.text('RAIN', 8, 19.5, 18, F2, gap=1.2); I.text('10%', 0, -11.5, 38, F)
def date(I): I.ring(0, 0, 49, 3.2); I.ring(0, 0, 44, 1.); I.text('WED', 0, 26, 21, F2, gap=1); I.line([(-41, 14.5), (41, 14.5)], 1.2); I.text('17', 0, -.5, 40, F); I.line([(-41, -15.5), (41, -15.5)], 1.2); I.text('JUN', 0, -26.5, 21, F2, gap=1)
def battery(I): q = [at_(22.5 + i * 45, 52) for i in range(8)]; I.line(q, 3.2, close=True); I.line([at_(22.5 + i * 45, 46.5) for i in range(8)], 1., close=True); I.sign('bolt', 0, 27, 22); I.text('78%', 0, 0, 37, F); I.text('ENERGY', 0, -26.5, 16, F2, gap=.4)
at_ = lambda a, r: (r * math.sin(math.radians(a)), r * math.cos(math.radians(a)))
stamp('green', -122, 124, -9, 11, steps); stamp('violet', 116, 127, 8, 12, heart); stamp('black', 0, 156, 3, 13, weather); stamp('blue', -114, -124, 7, 14, rain); stamp('red', 0, -160, -6, 15, date); stamp('orange', 117, -122, -8, 16, battery); save(stamps, f'{out}/stamps.png')


def big(t, a, seed):
    I = Ink(Q); w, h = 186, 77; r = lambda d: [(x * (w - d - 14) + 14 * math.cos(q) * x * sx, y * (h - d - 14) + 14 * math.sin(q) * y * sy) for x, y, q0, sx, sy in ((1, 1, 0, 1, 1), (-1, 1, 90, -1, 1), (-1, -1, 180, -1, -1), (1, -1, 270, 1, -1)) for q in np.radians(np.linspace(q0, q0 + 90, 10))]
    I.line(r(0), 4.6, close=True); I.line(r(7), 1.3, close=True)
    for y, s in ((h - 3.5, 'REPUBLIC OF NOW'), (-h + 3.5, 'ARRIVED ON TIME')):
        L = {'REPUBLIC OF NOW': 84, 'ARRIVED ON TIME': 80}[s]; I.poly([(-L, y - 9), (L, y - 9), (L, y + 9), (-L, y + 9)], 0); I.text(s, 0, y, 19, F2, gap=.9)
    I.text(t, 0, 0, 156, F, gap=1.5, wide=1.03, fat=.6); return np.clip(worn(I.out(a), seed, .25) * 1.18, 0, .985)
for t, a, n in (('10:08', -3.2, 'old'), ('10:09', 2.4, 'new')): save(big(t, a, 40 if n == 'old' else 60), f'{out}/time_{n}.png')
allk = np.maximum(1 - stamps.min(-1), 0); save(tex - .10 * blur(allk, 2), f'{out}/page_h.png')

# ---------- the hologram: a swallow of cut foil ----------
q = 2; M = 480 * q; vv = (np.arange(M) + .5) / q - 240; x_, y_ = np.meshgrid(vv, -vv); rnd = np.random.default_rng(3).random((M // 3 + 1, M // 3 + 1)).repeat(3, 0).repeat(3, 1)[:M, :M]


def hsv(h, s, v_): h = (h % 1.) * 6; return np.stack([v_ * (1 - s * np.clip(1 - np.abs((h + o) % 6 - 3) + 1, 0, 1)) for o in (0, 4, 2)], -1)      # soft rainbow


def bird(cx, cy, turn, flap):
    """a swallow from above, wings of narrow pieces of foil: gives the number of the piece at each point (0 = none)"""
    I = Ink(q); up = .5 + .5 * flap; c_, s_ = math.cos(turn), math.sin(turn); pt = lambda x, y: (cx + x * c_ + y * s_, cy - x * s_ + y * c_); wide = .60 + .40 * up; u = np.linspace(0, 1, 97)
    cat = lambda P: np.array([np.interp(blur(np.pad(u, 12, 'reflect', reflect_type='odd'), 5)[12:-12], np.linspace(0, 1, len(P)), [p[k] for p in P]) for k in (0, 1)]).T
    lead = cat([(9, 46), (34, 70), (66, 80), (104, 70), (142, 40), (172, -6)]); trail = cat([(9, -2), (34, 14), (66, 26), (104, 27), (142, 14), (172, -6)])
    for P in (lead, trail): P[:, 0] *= wide; P[:, 1] += (P[:, 0] / 172) ** 1.5 * (46 * up - 30)
    for d in (-1, 1):
        for i in range(16):                                                                                  # each wing: 16 long feathers and a row of short ones over them
            j = np.arange(6) + i * 6; k = np.arange(7) + i * 6; T = trail[k] + np.outer(np.sin(np.linspace(0, np.pi, 7)), (.4, -1)) * 5; I.poly([pt(d * x, y) for x, y in lead[k]] + [pt(d * x, y) for x, y in T[::-1]], 40 + 10 * i + (5 if d < 0 else 0)); M_ = lead[k] * .62 + trail[k] * .38 - np.outer(np.sin(np.linspace(0, np.pi, 7)), (0, 3)); I.poly([pt(d * x, y) for x, y in lead[k]] + [pt(d * x, y) for x, y in M_[::-1]], 130 - 5 * i)
        t = np.linspace(0, 1, 24); X_ = 3 + 38 * t ** 1.8; Y_ = -44 - 98 * t; w = 7.5 * (1 - t) ** .8 + .6; I.poly([pt(d * (x - v), y) for x, y, v in zip(X_, Y_, w)] + [pt(d * (x + v), y) for x, y, v in zip(X_, Y_, w)][::-1], 205 + d * 8)
    t = np.linspace(0, 1, 50); wd = 17 * np.sin(np.pi * t ** .72) ** .75; yb = 88 - 146 * t; I.poly([pt(-a, b) for a, b in zip(wd, yb)] + [pt(a, b) for a, b in zip(wd, yb)][::-1], 236); I.poly([pt(-3.4, 84), pt(0, 98), pt(3.4, 84)], 250)
    return I.out() * 255


def holo(name, t, w):
    k = min(1, abs(w) * 1.6); n = bird(w * 46, -4 + 14 * abs(w), .22 * w, math.cos(2 * math.pi * w)); on = np.clip(n / 18, 0, 1); d = np.hypot(x_, y_); ang = np.arctan2(x_, y_)
    fine = .5 + .5 * np.sin((x_ * .6 + y_ * .8) * 2.2); hue = n / 90 + (x_ * .8 + y_ * .4) / 150 + 1.9 * w + .06 * fine; col = hsv(hue, .72, 1.); glint = (np.abs((rnd * 3 + 2.6 * w + n / 70) % 1 - .5) < .05) * 1.; band = np.exp(-((((x_ * .85 + y_ * .5) / 330 - 1.15 * w) % 1 - .5) / .16) ** 2)
    ray = np.clip(np.sin(ang * 36 + d / 9 + 9 * w) * 3 - 1.2, 0, 1) * (d < 214) * (d > 60); hr = hsv(ang / 2 / np.pi * 2 + d / 170 + 1.6 * w, .6, 1.)
    A = np.clip(on * (.05 + .85 * k * (.62 + .38 * band)), 0, .92); B = ray * k * .34 * (.25 + .75 * band) * (1 - on); alpha = A + B; C = (col * (A)[..., None] + hr * B[..., None]) / np.maximum(alpha, 1e-4)[..., None]; C = C * (.86 + .14 * fine[..., None]) + (glint * on * k)[..., None] * .45; rim = np.clip((blur(on, 1.6) - on * .0) * 4, 0, 1) * np.clip(1 - np.abs(blur(on, 1.2) - .5) * 2.4, 0, 1); edge = np.clip(np.hypot(*np.gradient(n)) / 12, 0, 1) * .5; C = C * (1 - rim[..., None] * k) + rim[..., None] * k + edge[..., None] * .25 * k; alpha = np.maximum(alpha, rim * (.08 + .88 * k)); alpha = np.clip(alpha + edge * (.05 + .15 * k), 0, 1); save(np.dstack([C, alpha]), f'{out}/holo_{name}.png')


way = lambda i: (lambda x: math.sin(2 * math.pi * (x - .55 * math.sin(2 * math.pi * x) / (2 * math.pi))))(min(1., max(0., (i - 62) / 50)))
for name, t, w in [('s', 0, 0), ('w1', 0, 1), ('w-0.5', 0, -.5)] + ([] if 'still' in sys.argv else [('w-1', 0, -1)] + [(f'{i:03d}', i / 20, way(i)) for i in range(61, 113)]): holo(name, t, w)
