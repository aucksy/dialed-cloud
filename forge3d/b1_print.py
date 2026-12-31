"""b1_print.py: MORNING PAPER for the watch: what the printing press makes and the lamp does not need: ten rough figures, the living picture in layers, signs, the shadow of the olive branch.
Writes into forge/art/morningpaper/0 (kept once for all looks: white or paper-white, the face gives them their colour) and adds them to its art.json. Run it after info_take.py.   python forge3d/b1_print.py"""
import sys
from info_b5_draw import *
OUT = os.path.join(HERE, '..', 'forge', 'art', 'morningpaper', '0'); Q = 4; ART = json.load(open(OUT + '/art.json')); ART = {k: v for k, v in ART.items()}; B, S, S4 = 'bodonimoda_600', 'oldstandard_700', 'oldstandard_400'; total = 0


def put(name, rgba, x, y, q=88, big=1):
    """rgba 0 .. 1; x, y = the left upper corner, y goes down, 0,0 = the middle. big = how many units one dot is"""
    global total
    a = rgba[..., 3]; ys, xs = np.where(a > .012); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    im = Image.fromarray((np.clip(rgba[y0:y1, x0:x1], 0, 1) * 255 + .5).astype(np.uint8)); f = f'{OUT}/{name}.webp'; im.save(f, quality=q, method=6, alpha_quality=90, exact=False); total += os.path.getsize(f); ART['art'][name] = [int(x + x0 * big), int(y + y0 * big), im.width * big, im.height * big, 'webp']


def mean(a, k): h, w = a.shape[0] // k * k, a.shape[1] // k * k; return a[:h, :w].reshape(h // k, k, w // k, k, *a.shape[2:]).mean((1, 3))
def ink(name, I, seed, worn=.0, q=88, dx=0, dy=0, rough=.18):
    """a plate of ink as a white picture: rough edge, small holes where the paper did not take the ink"""
    m = bite(I.out(), seed, rough); n = m.shape; wear = np.clip(.95 + .05 * cloud(n, 5, seed + 9, n=2) - .10 * np.clip(cloud(n, 260, seed + 5), 0, 1) - .55 * (cloud(n, 4, seed + 7, n=2) > 1.75), 0, 1); a = mean(m * wear, I.q); put(name, np.dstack([np.ones(a.shape + (3,)), a]), I.cx - I.w / 2 + dx, -I.cy - I.h / 2 + dy, q)


# ---------- the figures: the size of the headline ----------
F = font(B, 141 * 8); wide = {c: F.getlength(c) / 8 for c in '0123456789:'}; print('advance', {c: round(v, 1) for c, v in wide.items()})
for d in '0123456789:': I = Ink(Q, 128, 150); I.text(d, 0, 0, 141, B, fat=1.1); ink('dots' if d == ':' else 'n' + d, I, 20 + ord(d))
ART['wide'] = wide
# ---------- words and signs that the press sets, not the watch ----------
for name, t in (('beat', 'still beating'), ('wait', 'listening')): I = Ink(Q, 136, 40); I.text(t, 0, 0, 21, S4, fat=.15); ink(name, I, 71)
I = Ink(Q, 60, 60); I.sign('heart', 0, 0, 38); ink('heart', I, 5)
I = Ink(Q, 60, 60); x = y = 0; I.oval(x, y, 9.5); I.oval(x, y, 8, v=0)
for i, d in enumerate(np.arange(-6.5, 7, 2.1)): h = math.sqrt(max(0, 58 - d * d)); I.line([(x + d, y - h), (x + d, y + h * (d * .16))], .8)
for i in range(16): a = i * math.pi / 8; r = 20.5 if i % 2 == 0 else 16.5; c, s = math.cos(a), math.sin(a); I.poly([(x + c * r, y + s * r), (x + c * 11.8 - s * 1.9, y + s * 11.8 + c * 1.9), (x + c * 11.8 + s * 1.9, y + s * 11.8 - c * 1.9)])
ink('sky_sun', I, 6)
for n in ('moon', 'cloud', 'umbrella', 'snow', 'bolt', 'air', 'thermometer'):      # the other weathers in the same hand: an outline, and fine lines inside
    I, J = Ink(Q, 60, 60), Ink(Q, 60, 60); I.sign(n, 0, 0, 36); m = I.out(); [J.line([(d, -30), (d, 30)], .8) for d in np.arange(-29.5, 30, 2.1)]; inner = np.clip(1 - blur(1 - m, 1.5 * Q) * 9, 0, 1) if n in ('cloud', 'moon', 'umbrella') else 0 * m
    k = m * (1 - inner) + J.out() * inner * m; g = Ink(Q, 60, 60); g.out = lambda k=k, *a: k; ink('sky_' + n, g, 7)

# ---------- always-on: the name of the paper and the lines ----------
K = Ink(Q); K.text('The Daily Dial', 0, 176, 47, 'fraktur_700', gap=.6)
for y, w in ((149, 1.4), (119.5, .8)): r = 212 if y < 130 else 178; L = min(r, math.sqrt(229 ** 2 - y * y)); K.line([(-L, y), (L, y)], w)
for y, w in ((-26, 1.2), (-137, .9), (-194, .9)): L = math.sqrt(226 ** 2 - y * y) - 2; K.line([(-L, y), (L, y)], w)
K.line([(-76.5, -130), (76.5, -130), (76.5, -35), (-76.5, -35)], .9, close=True); K.line([(-22, -36), (-22, -113)], .8); K.line([(-76, -113), (26, -113)], .8)      # the window at night: only the cat still sits there
g = lambda p: [(x, y - 82.5) for x, y in p]; c_ = [(29.5, -36), (28, -28), (30, -17), (34, -8), (37, -2), (49, -2), (52, -8), (56, -17), (58, -28), (56.5, -36)]; K.poly(g(c_), 150); [K.oval(x, y - 82.5, a_, b_, 150) for x, y, a_, b_ in ((43, -30, 15.2, 8.5), (43, -13, 10.5, 12), (42, 5, 9.6, 8.6))]; [K.poly(g([(42 + d * 5.6 - 4, 9), (42 + d * 7.2, 19.5), (42 + d * 5.6 + 4, 9)]), 150) for d in (-1, 1)]
a = mean(K.out(), Q); put('rest', np.dstack([np.ones((480, 480, 3)), a]), -240, -240, 60)

# ---------- the shadow of the olive branch: the drawing's own branch, seen from the sun ----------
def leaf(x, y, a, L, w): t = np.linspace(0, 1, 14); q = [(w * math.sin(math.pi * v ** .8), L * v) for v in t] + [(-w * math.sin(math.pi * v ** .8), L * v) for v in t[::-1][1:-1]]; c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); return [(x + u * c + v * s, y - u * s + v * c) for u, v in q]
SUN = 1.28; Z = lambda p, z: [(x + SUN * z * .7071, y - SUN * z * .7071) for x, y in p]; W = 760; sh = np.zeros((W, W), np.float32); X = SUN * 165 * .7071
def branch(x, y, a, L, turn, k):
    global sh
    n, P, O = 13, [], []
    for i in range(n): P.append((x, y)); s = L / n; O.append((i, x, y, a)); x += s * math.sin(math.radians(a)); y += s * math.cos(math.radians(a)); a += turn / n
    def one(q, z, line=None):
        global sh
        I = Ink(1, W); I.line(Z(q, z), line) if line else I.poly(Z(q, z)); m = blur(I.out(), z * SUN * 1.27 * math.tan(math.radians(4.4 / 2)) * .28); sh = 1 - (1 - sh) * (1 - m)      # the sun is a small disc: the higher the leaf, the softer its edge
    [one([P[i], P[i + 1]], 150 + 3 * i, 5.4 - .36 * i) for i in range(n - 1)]
    for i, X_, Y, A in O[1:]: [one(leaf(X_, Y, A + d * (52 - 2 * i), (52 - 1.6 * i) * k, 7.5 * k), 146 + 4 * i + 5 * d) for d in (-1, 1)]
    one(leaf(x, y, a, 40 * k, 7 * k), 190)
branch(-276 - X, 250 + X, 134, 330, 38, 1.15); branch(262 - X, -10 + X, 205, 260, -30, 1.); branch(-262 - X, -90 + X, 150, 200, -40, .9)
a = mean(sh, 2); put('leaves', np.dstack([np.full(a.shape, .05), np.full(a.shape, .06), np.full(a.shape, .10), a]), -W / 2, -W / 2, 60, 2)

# ---------- the living picture, one layer for each depth; paper-white, the face gives it the colour of its paper ----------
q, W, HH = 6, 200, 96; X, Y = np.meshgrid((np.arange(W * q) + .5) / q - W / 2, HH / 2 - (np.arange(HH * q) + .5) / q); u, v = (X + Y) / 2 ** .5, (X - Y) / 2 ** .5; P = 2.5; screen = .5 + .25 * (np.cos(2 * np.pi * u / P) + np.cos(2 * np.pi * v / P)); R = np.random.default_rng(8); DARK = np.array((.115, .100, .092))
town = [(x, R.uniform(7, 11), R.uniform(6, 15), R.integers(0, 3)) for x in np.arange(-110, 110, 8.5)]; flock = [(R.uniform(-26, 26), R.uniform(-9, 9), R.uniform(3.4, 5.2), R.uniform(0, 6)) for _ in range(9)]
def M(fn, soft=0.): I = Ink(q, W, HH); fn(I); m = I.out(); return blur(m, soft) if soft else m
def layer(name, tone, alpha, crop=None, q_=88):
    tone = np.clip(tone + 0 * X, 0, 1) ** 1.15; k = np.clip((.06 + .94 * screen * .98 - tone) * 5.5 + .5, 0, 1) * .94; alpha = alpha + 0 * X; c = lay(np.ones(X.shape + (3,)), DARK, k); al = mean(alpha, q); c = mean(c * alpha[..., None], q) / np.maximum(al, 1e-3)[..., None]; r = np.dstack([c, al])
    if crop: r[:, :round(W / 2 - crop)] = 0; r[:, round(W / 2 + crop):] = 0
    put(name, r, -W / 2, 82.5 - HH / 2 + .5, q_)
im = .60 - .16 * np.clip((Y - 5) / 45, -1, 1); s = np.hypot(X + 8, Y - 6); im = np.maximum(im, np.clip(1.08 - s / 62, 0, 1)); im = np.where(s < 10, 1., im)
m = M(lambda I: I.poly([(-100, -50)] + [(x, -8 + 5 * math.sin(x / 17 + 1) + 2 * math.sin(x / 7)) for x in range(-100, 101, 3)] + [(100, -50)])); layer('p_sky', im * (1 - m) + .62 * m, 1, 77)
def houses(I):
    for x, a, h, k in town: I.poly([(x, -40), (x, h - 26), (x + a / 2, h - 26 + (5 if k else 0)), (x + a, h - 26), (x + a, -40)])
    x = 4; I.poly([(x, -40), (x, 0), (x + 4.5, 15), (x + 9, 0), (x + 9, -40)]); I.line([(x + 4.5, 12), (x + 4.5, 19)], .8)
layer('p_town', .27 + .12 * np.clip((Y + 30) / 30, 0, 1), M(houses))
for f_ in range(4):
    def birds(I):
        for a, b, s_, p in flock: f = math.sin(f_ / 4 * 2 * math.pi + p); x, y = a * 1.25, b; I.poly([(x - s_, y + 2.8 * f), (x - s_ * .4, y + 1.3 * f + 1.2), (x, y + .5), (x + s_ * .4, y + 1.3 * f + 1.2), (x + s_, y + 2.8 * f), (x + s_ * .4, y + 1.3 * f - .5), (x, y - 1.3), (x - s_ * .4, y + 1.3 * f - .5)])
    layer(f'p_bird{f_}', 0, M(birds))
a, b = M(lambda I: I.line([(-22, 60), (-22, -34)], 2.6)), M(lambda I: I.line([(-20.4, 60), (-20.4, -34)], .7)); layer('p_bar', .98 * (1 - b) + .2 * b, np.maximum(a, b))
sill = .86 - .10 * np.clip((X - 10) / 60, -1, 1); m = M(lambda I: I.poly([(-100, -30), (100, -30), (100, -32), (-100, -32)])); sill = sill * (1 - m) + m; layer('p_sill', sill, (Y < -30) * 1., 77)
im = np.where(Y < -30, sill, .6); al = np.zeros(X.shape); cx2 = -47
def add(m, tone, k=1.): global im, al; im = im * (1 - m * k) + tone * m * k; al = np.maximum(al, np.clip(m * k * 1.6, 0, 1))
add(M(lambda I: I.oval(cx2 + 7, -42, 28, 4), 5), .35); add(M(lambda I: I.oval(cx2, -40.5, 26, 4.4)), 1.); add(M(lambda I: I.ring(cx2, -40.5, 26, .6, ry=4.4)), .3); add(M(lambda I: I.oval(cx2 + 2, -40, 15, 2.2), 2), .45); add(M(lambda I: I.ring(cx2 + 18.5, -24, 6.4, 3., ry=6.2)), .75)
cup = [(cx2 + 18 * c_ * (1 - .40 * max(0, -s_) ** 2.4), -15.5 + 24 * s_) for c_, s_ in [(math.cos(a), math.sin(a)) for a in np.linspace(math.pi, 2 * math.pi, 60)]]; add(M(lambda I: I.poly(cup)), np.clip(1. - .035 * np.clip(X - cx2 + 3, 0, 30), .2, 1)); add(M(lambda I: I.line(cup, .7)), .15); add(M(lambda I: I.oval(cx2, -15.5, 18.2, 3.8)), 1.); add(M(lambda I: I.ring(cx2, -15.5, 18.2, .6, ry=3.8)), .2); add(M(lambda I: I.oval(cx2, -16, 15.8, 2.7)), .04)
layer('p_cup', im, al)
for f_ in range(20):
    t = f_ / 10; al = 0 * X
    for i, dx in enumerate((-7, 6)):
        y = np.linspace(-13, 44, 40); q_ = (y + 13) / 57; xs = cx2 + dx + (1.5 + 8 * q_) * np.sin(q_ * 6.6 - t * math.pi + i * 2.2); wd = 1.6 + 3.2 * q_; m = M(lambda I: I.poly([(a - b, c) for a, b, c in zip(xs, wd, y)] + [(a + b, c) for a, b, c in zip(xs, wd, y)][::-1]), 5) * np.clip(1.15 - (Y + 13) / 60, 0, 1); al = 1 - (1 - al) * (1 - m)
    layer(f'p_steam{f_}', 1, al, q_=60)
k = 43
def body(I): b = [(k - 13.5, -36), (k - 15, -28), (k - 13, -17), (k - 9, -8), (k - 6, -2), (k + 6, -2), (k + 9, -8), (k + 13, -17), (k + 15, -28), (k + 13.5, -36)]; u = np.linspace(0, 9, 90); I.poly([(np.interp(a, range(10), [p[0] for p in b]), np.interp(a, range(10), [p[1] for p in b])) for a in u]); I.oval(k, -30, 15.2, 8.5); I.oval(k, -13, 10.5, 12)
def head(I):
    h, hx = 0, k - 1; I.oval(hx, 5, 9.6, 8.6)
    for d in (-1, 1): e = hx + d * 5.6; I.poly([(e - 4, 9), (e + d * 1.6, 19.5), (e + 4, 9)]); I.line([(hx + d * 9, 3), (hx + d * 16, 4.5)], .5); I.line([(hx + d * 9, 1.6), (hx + d * 15.5, .5)], .5)
layer('p_cat', .02, M(body)); layer('p_head', .02, M(head))
for f_ in range(20):
    tail = math.sin(f_ / 10 * math.pi)
    def T(I):
        z = np.linspace(0, 1, 30); X_ = k + 11 + 13 * np.sin(z * 2.3) + 7 * tail * z ** 2; Y_ = -34 - 5.5 * np.sin(z * 3.1) + 13 * z ** 3 * (1 + .3 * tail)
        for a, b, c in zip(X_, Y_, z): I.oval(a, b, 2.9 - .9 * c)
    layer(f'p_tail{f_}', .02, M(T), q_=60)
W, L = 480, None; I = Ink(4); I.line([(-76.5, -82.5 - 47.5), (76.5, -82.5 - 47.5), (76.5, -82.5 + 47.5), (-76.5, -82.5 + 47.5)], 1.1, close=True); ink('p_frame', I, 3, rough=.1)

# ---------- small places where the ink did not take: lies over the live words, in the colour of the paper ----------
n = (960, 960); a = mean(np.clip((cloud(n, 5, 33, n=2) - 1.45) * 2.5, 0, 1) * .42, 2); a = np.round(a * 10) / 10; put('worn', np.dstack([np.ones((480, 480, 3)), a]), -240, -240, 60)
# ---------- the tooth of the paper: a tile of 160, nine times, over everything: also the live letters lie in the paper ----------
g = np.random.default_rng(7).standard_normal((160, 160)); g = blur(g, .95, mode='wrap') * 2. + blur(g, 1.7, mode='wrap') * 2.; g = g - np.roll(g, (1, 1), (0, 1)); g = np.round(g / g.std() * .02 / .015) * .015; put('grain', np.dstack([(g > 0) * 1.] * 3 + [np.maximum(np.clip(np.abs(g), 0, .09), .0125)]), -240, -240, 40)
json.dump(ART, open(OUT + '/art.json', 'w')); print('print', total // 1024, 'KB')
