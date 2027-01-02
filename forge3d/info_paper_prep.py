"""the front page: two editions (10:08, 10:09) as colour and height, the back of the sheet, and the moving halftone picture for each moment of the film.   python info_paper_prep.py <look> <folder>"""
import sys
from info_b5_draw import *
look, out = int(sys.argv[1]), sys.argv[2]; os.makedirs(out, exist_ok=True); Q = 4; N = 480 * Q; R = np.random.default_rng(4)
KIT = 'kit' in sys.argv or os.environ.get('GITHUB_REF_NAME', '').startswith('model/b1')      # only what the parts for the watch need
PAPER, INK, RED = [(rgb(a), rgb(b), rgb(c)) for a, b, c in (('#efe5cf', '#16120f', '#c2281c'), ('#f3c9ad', '#1b1311', '#8c1d2c'), ('#e9edf0', '#13213f', '#d0352a'), ('#20211f', '#efe6d0', '#e0a03a'))][look]
B, S = 'bodonimoda_600', 'oldstandard_700'


def letters(seed, cols, q=2):
    """columns of small text without words you can read (the other side of the sheet)"""
    I = Ink(q); r = np.random.default_rng(seed)
    for x0, x1, y0, y1 in cols:
        for y in np.arange(y1, y0, -6.2):
            x = x0; end = x1 if r.random() > .16 else x0 + (x1 - x0) * r.uniform(.3, .8)
            while x < end - 3: w = min(r.uniform(4, 17), end - x); [I.line([(u, y + r.uniform(-.5, .5)), (u + 1.1, y + r.uniform(-.7, 1.6))], .9) for u in np.arange(x, x + w, 2.1)]; x += w + 2.6
    return I


def page(t, words):
    K, C = Ink(Q), Ink(Q)
    if KIT:                                                                          # only what never changes: the name of the paper and the lines
        K.text('The Daily Dial', 0, 176, 47, 'fraktur_700', gap=.6)
        for y, w in ((149, 2.6), (145, .8), (119.5, .8)): r = 212 if y < 130 else 178; L = min(r, math.sqrt(229 ** 2 - y * y)); K.line([(-L, y), (L, y)], w)
        for y, w in ((-24, 1.8), (-28, .8), (-137, .9), (-194, .9)): L = math.sqrt(226 ** 2 - y * y) - 2; K.line([(-L, y), (L, y)], w)
        for u in (-82, 82): K.line([(u, -32), (u, -133)], .7)
        K.line([(0, -144), (0, -189)], .7); return K.out(), C.out()
    K.text('The Daily Dial', 0, 176, 47, 'fraktur_700', gap=.6)
    for y, w in ((149, 2.6), (145, .8), (119.5, .8)): r = 212 if y < 130 else 178; L = min(r, math.sqrt(229 ** 2 - y * y)); K.line([(-L, y), (L, y)], w)
    K.text('WEDNESDAY 17 JUNE', 0, 132.3, 20.5, S, gap=1.1)
    K.text(t, 0, 60.5, 141, B, fat=1.1, gap=3)
    for y, w in ((-24, 1.8), (-28, .8), (-137, .9), (-194, .9)): L = math.sqrt(226 ** 2 - y * y) - 2; K.line([(-L, y), (L, y)], w)
    K.text(words, 0, -10.5, 20.5, S, gap=.6)
    K.text('WEATHER', -145, -43, 17.5, S, gap=.8); K.text('21°', -122, -78, 47, B, fat=.3); K.text('Rain 10%', -143, -114, 23.5, S)
    x, y = -179, -78; K.oval(x, y, 9.5); K.oval(x, y, 8, v=0)                                        # the sun as an old engraving: fine lines on one side, long and short rays
    for i, d in enumerate(np.arange(-6.5, 7, 2.1)): h = math.sqrt(max(0, 58 - d * d)); K.line([(x + d, y - h), (x + d, y + h * (d * .16))], .8)
    for i in range(16): a = i * math.pi / 8; r = 20.5 if i % 2 == 0 else 16.5; c, s = math.cos(a), math.sin(a); K.poly([(x + c * r, y + s * r), (x + c * 11.8 - s * 1.9, y + s * 11.8 + c * 1.9), (x + c * 11.8 + s * 1.9, y + s * 11.8 - c * 1.9)])
    K.text('YOUR HEART', 145, -43, 17.5, S, gap=.1); C.sign('heart', 115, -78, 38); K.text('68', 163, -78, 47, B, fat=.3); K.text('still beating', 141, -114, 21, 'oldstandard_400', fat=.15)
    for a, b in ((-82, 82),): [K.line([(u, -32), (u, -133)], .7) for u in (a, b)]
    K.line([(0, -144), (0, -189)], .7); K.text('STEPS', -66, -149, 17.5, S, gap=.8); K.text('6,432', -66, -175, 36, B, fat=.3); K.text('LUNCH', 66, -149, 17.5, S, gap=.8); K.text('12:30', 66, -175, 36, B, fat=.3)
    K.text('Battery 78%', 0, -209, 23.5, S); return K.out(), C.out()


base = 1 + .022 * cloud((N, N), 500, 1)[..., None] + .020 * cloud((N, N), 7, 2, n=3)[..., None]; f1, f2 = fibres(N, 3, 2600), fibres(N, 4, 1500); specks = fibres(N, 6, 500, 7, 2)
paper = PAPER * base - .10 * f1[..., None] * (1, 1.05, 1.2) + .05 * f2[..., None]; paper = lay(paper, (.45, .36, .26), specks * .5)
cols = [(a, a + 72, -230, 118) for a in (-232, -154, -76, 2, 80, 158)]; thru = letters(5, cols, 4); thru.text('NEWS', 0, 170, 90, B); through = blur(thru.out()[:, ::-1], 2.2)
tex = .5 + .05 * cloud((N, N), 9, 8, n=3) + .10 * f1 - .05 * f2
for t, words, name in (('', '', 'kit'),) if KIT else (('10:08', 'ALL AGREE: IT IS EIGHT PAST TEN', 'old'), ('10:09', 'ALL AGREE: IT IS NINE PAST TEN', 'new')):
    k, c = [bite(m, 20 + i) for i, m in enumerate(page(t, words))]; wear = np.clip(.95 + .05 * cloud((N, N), 5, 31, n=2) - .10 * np.clip(cloud((N, N), 260, 32), 0, 1) - .55 * (cloud((N, N), 4, 33, n=2) > 1.75), 0, 1)
    a = lay(paper, PAPER * .62, through * .13); a = lay(a, INK, k * wear); a = lay(a, RED, c * wear); save(a, f'{out}/page_{name}.png'); h = tex - .34 * blur(np.maximum(k, c), 1.6); save(h, f'{out}/page_{name}_h.png')
b = letters(9, [(a, a + 72, -230, y) for a, y in zip((-232, -154, -76, 2, 80, 158), (40, 40, 40, 60, 60, 60))], 4); b.text('SPORT', -108, 82, 64, B, fat=.6); b.text('CHESS', 122, 96, 44, B); k = bite(b.out(), 7); save(lay(paper, INK, k * .9), f'{out}/back.png')
if KIT: save(np.zeros((8, 8, 4)), f'{out}/pic_kit.png'); sys.exit()          # the picture is made for the watch by forge3d/b1_print.py

# ---------- the picture that moves ----------
q, W, HH = 6, 154, 96; X, Y = np.meshgrid((np.arange(W * q) + .5) / q - W / 2, HH / 2 - (np.arange(HH * q) + .5) / q); u, v = (X + Y) / 2 ** .5, (X - Y) / 2 ** .5; P = 2.5; screen = .5 + .25 * (np.cos(2 * np.pi * u / P) + np.cos(2 * np.pi * v / P)); R = np.random.default_rng(8)
town = [(x, R.uniform(7, 11), R.uniform(6, 15), R.integers(0, 3)) for x in np.arange(-110, 110, 8.5)]; flock = [(R.uniform(-26, 26), R.uniform(-9, 9), R.uniform(3.4, 5.2), R.uniform(0, 6)) for _ in range(9)]


def shot(t, w):
    """window, town, birds; the cup steams, a cat sits on the sill, follows the birds with its head and moves its tail. t = seconds, w = the wrist: near and far things shift against each other"""
    im = .60 - .16 * np.clip((Y - 5) / 45, -1, 1); s = np.hypot(X + 8 - 3 * w, Y - 6); im = np.maximum(im, np.clip(1.08 - s / 62, 0, 1)); im = np.where(s < 10, 1., im)
    def put(fn, tone, soft=0., k=1.):
        nonlocal im; I = Ink(q, W, HH); fn(I); m = I.out(); m = (blur(m, soft) if soft else m) * k; im = im * (1 - m) + tone * m
    put(lambda I: I.poly([(-90, -50)] + [(x, -8 + 5 * math.sin(x / 17 + 1) + 2 * math.sin(x / 7)) for x in range(-90, 91, 3)] + [(90, -50)]), .62)
    def houses(I):
        for x, a, h, k in town:
            x += 9 * w; I.poly([(x, -40), (x, h - 26), (x + a / 2, h - 26 + (5 if k else 0)), (x + a, h - 26), (x + a, -40)])
        x = 4 + 9 * w; I.poly([(x, -40), (x, 0), (x + 4.5, 15), (x + 9, 0), (x + 9, -40)]); I.line([(x + 4.5, 12), (x + 4.5, 19)], .8)
    put(houses, .27 + .12 * np.clip((Y + 30) / 30, 0, 1)); cx = (t * 30 + 58) % 230 - 115
    def birds(I):
        for a, b, s_, p in flock:
            f = math.sin(t * 2 * math.pi * 2.5 + p); x, y = cx + a * 1.25 + 13 * w, 31 + b + 3 * math.sin(t * 1.1); I.poly([(x - s_, y + 2.8 * f), (x - s_ * .4, y + 1.3 * f + 1.2), (x, y + .5), (x + s_ * .4, y + 1.3 * f + 1.2), (x + s_, y + 2.8 * f), (x + s_ * .4, y + 1.3 * f - .5), (x, y - 1.3), (x - s_ * .4, y + 1.3 * f - .5)])
    put(birds, 0.); put(lambda I: I.line([(-22 + 4 * w, 50), (-22 + 4 * w, -34)], 2.6), .98); put(lambda I: I.line([(-20.4 + 4 * w, 50), (-20.4 + 4 * w, -34)], .7), .2)
    put(lambda I: I.poly([(-90, -31), (90, -31), (90, -50), (-90, -50)]), .86 - .10 * np.clip((X - 10) / 60, -1, 1)); put(lambda I: I.poly([(-90, -30), (90, -30), (90, -32), (-90, -32)]), 1.)
    cx2 = -47 - 9 * w
    for i, dx in enumerate((-7, 6)):                                                                       # steam: ribbons that rise and get wider
        y = np.linspace(-13, 44, 40); q_ = (y + 13) / 57; xs = cx2 + dx + (1.5 + 8 * q_) * np.sin(q_ * 6.6 - t * 2 * math.pi * .5 + i * 2.2); wd = 1.6 + 3.2 * q_
        put(lambda I: I.poly([(a - b, c) for a, b, c in zip(xs, wd, y)] + [(a + b, c) for a, b, c in zip(xs, wd, y)][::-1]), 1., 5, np.clip(1.15 - (Y + 13) / 60, 0, 1))
    put(lambda I: I.oval(cx2 + 7, -42, 28, 4), .35, 5); put(lambda I: I.oval(cx2, -40.5, 26, 4.4), 1.); put(lambda I: I.ring(cx2, -40.5, 26, .6, ry=4.4), .3); put(lambda I: I.oval(cx2 + 2, -40, 15, 2.2), .45, 2); put(lambda I: I.ring(cx2 + 18.5, -24, 6.4, 3., ry=6.2), .75)
    cup = [(cx2 + 18 * c_ * (1 - .40 * max(0, -s_) ** 2.4), -15.5 + 24 * s_) for c_, s_ in [(math.cos(a), math.sin(a)) for a in np.linspace(math.pi, 2 * math.pi, 60)]]; put(lambda I: I.poly(cup), np.clip(1. - .035 * np.clip(X - cx2 + 3, 0, 30), .2, 1)); put(lambda I: I.line(cup, .7), .15); put(lambda I: I.oval(cx2, -15.5, 18.2, 3.8), 1.); put(lambda I: I.ring(cx2, -15.5, 18.2, .6, ry=3.8), .2); put(lambda I: I.oval(cx2, -16, 15.8, 2.7), .04)
    k = 43 - 7 * w; h = max(-1., min(1., cx / 55)); hx = k - 1 + 2.6 * h; tail = 1.0 * math.sin(t * 2 * math.pi * .5)                         # the cat
    def cat(I):
        body = [(k - 13.5, -36), (k - 15, -28), (k - 13, -17), (k - 9, -8), (k - 6, -2), (k + 6, -2), (k + 9, -8), (k + 13, -17), (k + 15, -28), (k + 13.5, -36)]; u = np.linspace(0, 9, 90); I.poly([(np.interp(a, range(10), [p[0] for p in body]), np.interp(a, range(10), [p[1] for p in body])) for a in u]); I.oval(k, -30, 15.2, 8.5); I.oval(k, -13, 10.5, 12); I.oval(hx, 5, 9.6, 8.6)
        for d in (-1, 1): e = hx + d * 5.6 + h * 1.2; I.poly([(e - 4 , 9), (e + d * 1.6, 19.5), (e + 4, 9)])
        z = np.linspace(0, 1, 30); X_ = k + 11 + 13 * np.sin(z * 2.3) + 7 * tail * z ** 2; Y_ = -34 - 5.5 * np.sin(z * 3.1) + 13 * z ** 3 * (1 + .3 * tail)
        for a, b, c in zip(X_, Y_, z): I.oval(a, b, 2.9 - .9 * c)
    put(cat, .02); put(lambda I: [I.line([(hx + d * 9, 3), (hx + d * 16, 4.5 + d * h)], .5) or I.line([(hx + d * 9, 1.6), (hx + d * 15.5, .5)], .5) for d in (-1, 1)], 0.)
    return im


def frame(name, t, w):
    tone = np.clip(shot(t, w), 0, 1) ** 1.15; k = np.clip((.06 + .94 * screen * .98 - tone) * 5.5 + .5, 0, 1); e = Ink(q, W, HH); L = [(-W / 2 + .5, -HH / 2 + .5), (W / 2 - .5, -HH / 2 + .5), (W / 2 - .5, HH / 2 - .5), (-W / 2 + .5, HH / 2 - .5)]; e.line(L, 1.1, close=True); k = np.maximum(k, e.out()); a = np.dstack([lay(np.ones((HH * q, W * q, 1)) * (PAPER * .985), INK, k * .94), np.ones((HH * q, W * q))]); save(a, f'{out}/pic_{name}.png')


way = lambda i: (lambda x: math.sin(2 * math.pi * (x - .55 * math.sin(2 * math.pi * x) / (2 * math.pi))))(min(1., max(0., (i - 62) / 50)))
for name, t, w in [('s', 1.05, 0), ('w1', 1.05, 1), ('w-1', 1.05, -1), ('w-0.5', 1.05, -.5)] + ([] if 'still' in sys.argv else [(f'{i:03d}', i / 20 + .4, way(i)) for i in range(120)]): frame(name, t, w)
