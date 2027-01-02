"""HERBARIUM: wild flowers pressed under glass on old paper, in a thin brass frame, in window light. The flower of the month stands in the middle and its stem parts the hour from the minutes (look 0 = June, a poppy; 1 = April, a tulip; 2 = October, a maple leaf; 3 = January, a snowdrop). Facts are written beside small plants in the hand of a collector."""
exec(open(os.path.join(HERE, 'info_w5kit.py'), encoding='utf8').read(), globals())
LEAN, SWING, GLOW, EXP = 9., 12., 0., .1
AZ, EL = 300., 44.
V3 = lambda a: np.asarray(a, float)
STUFF = {}


def petal(n, c, a, R, half, colour, m, z=1., seed=1, wave_=1.6, crisp=.05, notch=0., base=.02, power=.5):
    """a broad thin petal from the point c in the direction a: its edge is uneven, its skin has waves and fine veins"""
    w1, w2, w3, w4 = wave(seed, 7, 2, 9), wave(seed + 1, 8, 14, 46), wave(seed + 2, 6, 2, 6), wave(seed + 3, 9, 30, 110)
    def f(u, v):
        t = np.radians(a + u * half * (1 - .25 * (1 - v))); r = R * (base + (1 - base) * v) * np.where(True, (1 - np.abs(u) ** 3.2 * .55) ** power, 1) * (1 + v ** 2 * (crisp * w1(u * 2) + crisp * .45 * w2(u)) - notch * v ** 6 * np.exp(-(u / .18) ** 2)); P = np.stack([c[0] + r * np.sin(t), c[1] + r * np.cos(t), z + wave_ * v * (.9 + .6 * w3(u * 2.2 + .7 * v) + .25 * w2(u * .6) * v)], -1); return P, colour(u, v, w4(u + .03 * np.sin(v * 7)), w2(u * .7 + v))
    return sheet(n, f, 150, 70, m)


def blade(n, P, width, colour, m, lobes=0, z=.8, seed=1, sweep=.9, deep=.7, nu=31, nv=260, tip=.8):
    """a pressed leaf along the line P (x, y): smooth, or cut into lobes that sweep forward"""
    L = line([(*p[:2], 0.) for p in P], nv); T = unit(np.gradient(L[:, :2], axis=0)); S = np.column_stack([T[:, 1], -T[:, 0]]); w3 = wave(seed, 5, 2, 7); span = np.linalg.norm(np.diff(L[:, :2], axis=0), axis=1).sum()
    def f(u, v):
        i = np.clip((v * (nv - 1)).round().astype(int), 0, nv - 1); env = np.sin(np.pi * np.clip(v, 0, 1) ** tip) ** .8; s = np.sign(u); ph = v * lobes + .5 * (s > 0) * (lobes > 0); saw = ph % 1.; cut = 1 - deep * (1 - np.clip(np.sin(np.pi * saw ** .8), 0, 1) ** .7) if lobes else 1.; w = width * env * cut * np.abs(u); fwd = sweep * w * (lobes > 0); P = np.column_stack([L[i, :2] + S[i] * (s * w)[:, None] + T[i] * fwd[:, None], z + .5 * np.abs(u) * (1 + w3(v * 6 + u)) + .15]); return P, colour(u, v, np.abs(u) < .06, saw if lobes else v * 9 % 1)
    return sheet(n, f, nu, nv, m)


def stem(P, r, color, z=1.4, hairs=0, seed=3, n=70):
    L = line([(*p[:2], 0.) for p in P], n); Q = np.column_stack([L[:, :2], np.full(n, z)]); g = np.random.default_rng(seed); q = np.linspace(0, 1, n); o = tube('stem', Q, r * (1 + .07 * np.sin(q * 23)) * (1.08 - .2 * q), STUFF['stem'], 12); o.data.materials.clear(); m = STUFF.setdefault('s' + color, grain(matte('s' + color, color, .7), 60, .2)); o.data.materials.append(m)
    if hairs: k = g.integers(2, n - 2, hairs); T = unit(np.gradient(Q, axis=0))[k]; S = np.column_stack([T[:, 1], -T[:, 0], 0 * k]) * np.where(g.random(hairs) < .5, 1, -1)[:, None]; C = np.broadcast_to(rgb(color) * .8, (hairs, 3)); leaves('hair', Q[k] + S * r * .8, np.broadcast_to([0, 0, 1.], (hairs, 3)), S + T * g.uniform(-.2, .6, hairs)[:, None], g.uniform(3, 5.5, hairs), C, STUFF['leaf'], ((0, 1., .045),))
    return Q


green = lambda a, b, vein='#b9bd85': lambda u, v, mid, saw: np.where(mid[:, None], rgb(vein), rgb(a) + (rgb(b) - rgb(a)) * (.35 * np.abs(u) + .3 * np.sin(v * 40 + np.abs(u) * 9) ** 2 * .5 + .35 * v)[:, None])
def strip(x, y, a, w=26): plate('strip', [shift(rr(w, 6, .4), x, y, a)], 2.7, .5, STUFF['strip'], .15)


def poppy():
    def red(u, v, fine, slow): k = np.clip(.5 + .35 * slow + .45 * (v - .5), 0, 1)[:, None]; C = rgb('#c22a12') * (1 - k) + rgb('#f0562a') * k; C = C * (1 - .26 * np.clip(fine, 0, 2) * np.clip(1.1 - v, .15, 1))[:, None]; b = np.clip((.30 + .05 * np.cos(u * 5) - v) / .06, 0, 1)[:, None] * np.clip((.8 - np.abs(u)) / .2, 0, 1)[:, None]; e = np.clip((v - .95) / .05, 0, 1)[:, None] * .25; return (C * (1 - e) + rgb('#a53a1e') * e) * (1 - b * .93) + rgb('#1a0d18') * b * .93
    c = (2, 131); m = painted('poppy', .55, .22, .30, 0, .2)
    for i, (a, R, h) in enumerate(((-88, 66, 74), (94, 68, 72), (4, 61, 78), (184, 60, 80))): (part('turn') if i == 2 else part('')); petal('petal', c, a, R, h, red, m, 1.6 + 1.1 * i, 11 + 7 * i, 1.5, .055)
    part(''); g = np.random.default_rng(6); N = 96; a = g.uniform(0, 6.283, N); r = g.uniform(11, 21, N); dark = matte('anther', '#1c1420', .7); V = [np.array([[c[0] + 6 * math.sin(t), c[1] + 6 * math.cos(t), 8.5], [c[0] + q * math.sin(t + .1), c[1] + q * math.cos(t + .1), 9.3]]) for t, q in zip(a, r)]; [tube('fil', p, .32, dark, 5) for p in V]; [ball('anther', p[1], 1.25, dark, (1.3, .8, .6), None, 10) for p in V]
    ov = matte('ovary', '#8a9a5a', .6); lathe('ovary', [(9.6, 7), (10, 9), (8.6, 10.6), (0, 11.2)], ov, 60, 0, c); ray = matte('ray', '#3a2a30', .7); [tube('ray', [(c[0], c[1], 11.4), (c[0] + 8.4 * math.sin(t), c[1] + 8.4 * math.cos(t), 10.9)], .7, ray, 6) for t in np.linspace(0, 2 * math.pi, 10, endpoint=False)]
    stem([(1, 122), (-3, 70), (2, 10), (5, -50), (-2, -110), (0, -172)], 2.3, '#5f6b35', 1.8, 420)
    G = green('#4f6130', '#77853f'); blade('leaf', [(3, -84), (-22, -76), (-46, -92), (-60, -122)], 17, G, STUFF['leaf'], 7, 1., 4); blade('leaf', [(0, -100), (22, -88), (46, -98), (58, -124)], 16, G, STUFF['leaf'], 7, 1., 8)
    stem([(3, -66), (14, -72), (20, -74)], 1.4, '#5f6b35', 1.6, 50)
    strip(4, -60, 3, 22); strip(-1, -142, -2, 22)


def tulip():
    def pink(u, v, fine, slow): k = np.clip(.35 + .3 * slow + .6 * np.abs(u) ** 2, 0, 1)[:, None]; C = (rgb('#d8336a') * (1 - k) + rgb('#f79ab0') * k) * (1 - .16 * np.clip(fine, 0, 2))[:, None]; b = np.clip((.16 - v) / .1, 0, 1)[:, None]; return C * (1 - b) + rgb('#e9d27a') * b
    c, m = (0, 78), painted('tulip', .5, .22, .22, 0, .2); [petal('petal', c, a, R, h, pink, m, 1.5 + .9 * i, 31 + 5 * i, 1.3, .03, 0, .02, 1.1) for i, (a, R, h) in enumerate(((-26, 112, 24), (27, 113, 24), (-9, 117, 22), (12, 116, 22), (0, 105, 26)))]
    stem([(0, 84), (3, 20), (-2, -60), (0, -172)], 3., '#7d9150', 1.8); G = green('#5f7f4a', '#8fa867', '#a9bf86'); blade('leaf', [(0, -170), (-24, -120), (-40, -84), (-62, -66)], 11, G, STUFF['leaf'], 0, 1., 4); blade('leaf', [(1, -160), (20, -118), (36, -90), (60, -76)], 10, G, STUFF['leaf'], 0, 1., 5); strip(3, -62, 0, 24); strip(-1, -142, -2, 22)


def maple():
    m = painted('maple', .6, .2, .15)
    def gold(u, v, mid, saw): k = np.clip(.3 + .7 * v + .25 * np.sin(v * 17 + u * 6), 0, 1)[:, None]; return np.where(mid[:, None], rgb('#e9c07a'), (rgb('#d9861f') * (1 - k) + rgb('#a8281a') * k) * (1 - .2 * (np.abs(np.sin(v * 60 - np.abs(u) * 14)) < .12))[:, None])
    for a, L, w in ((0, 104, 21), (46, 92, 18), (-46, 92, 18), (98, 62, 13), (-98, 62, 13)): p = [(shift([(0, t * L)], 0, 88, a)[0]) for t in (0, .35, .7, 1)]; blade('lobe', p, w * 1.25, gold, m, 4, 1. + .3 * (a % 7), 6, .75, .42, 41, 260, .72)
    stem([(0, 90), (3, 30), (-3, -50), (0, -172)], 1.7, '#8a3b24', 2.); strip(2, -62, 0, 20); strip(-2, -142, -2, 20)


def snowdrop():
    def white(u, v, fine, slow): k = np.clip(.10 + .22 * np.clip(fine, 0, 2) * (1 - v), 0, .6)[:, None]; g = np.clip((v - .80) / .12, 0, 1)[:, None] * np.clip((.55 - np.abs(u)) / .2, 0, 1)[:, None] * .6; C = rgb('#fbfaf2') * (1 - k) + rgb('#a9b48a') * k; return C * (1 - g) + rgb('#6f8f4a') * g
    m = painted('snowdrop', .5, .15, .05); c = (0, 160); [petal('petal', c, a, R, h, white, m, 1.5 + i, 41 + 5 * i, 1., .02, 0, .02, 1.2) for i, (a, R, h) in enumerate(((150, 84, 20), (210, 84, 20), (180, 92, 21)))]; ball('cap', (0, 162, 4), 9, STUFF.setdefault('cap', matte('cap', '#6f8a46', .6)), (.8, 1.2, .5))
    stem([(0, 168), (10, 192), (24, 180), (22, 120), (6, 30), (-3, -60), (0, -172)], 2.2, '#7c9152', 1.2, 0, 3, 110); G = green('#6a8a5a', '#93ab78', '#b9c79a'); blade('leaf', [(0, -170), (-20, -120), (-34, -90), (-46, -66)], 6, G, STUFF['leaf'], 0, 1., 4); blade('leaf', [(1, -165), (18, -118), (30, -90), (44, -68)], 6, G, STUFF['leaf'], 0, 1., 5); strip(-2, -66, 0, 20); strip(-1, -142, -2, 22)


def small():
    """the small plants at the edge, all follow the round frame"""
    m = painted('small', .6, .2, .18); G = green('#566a34', '#7f8f4a'); pol = lambda a, r: at(a, r)[:2]
    # fern, lower left
    S = [pol(a, 203 - 4 * math.sin((a - 207) / 47 * 3.1)) for a in (207, 219, 231, 243, 254)]; L = line([(*p, 0.) for p in S], 60); stem(S, 1.1, '#6a5a34', 1.4)
    for i in range(3, 57, 2): t = unit(L[min(59, i + 1)] - L[i - 1])[:2]; s = np.array([t[1], -t[0]]); k = 15.5 * math.sin(math.pi * (i / 60) ** .75) ** .7 + 1.5; [blade('pinna', [L[i, :2], L[i, :2] + d * s * k * .5 + t * k * .12, L[i, :2] + d * s * k + t * k * .42], 2.9, G, STUFF['leaf'], 6, 1.1, i, .3, .45, 9, 40, .6) for d in (-1, 1)]
    # cornflower, upper left
    c = pol(302, 186); blue = lambda u, v, fine, slow: (rgb('#26359a') * (1 - v)[:, None] + rgb('#4f74e0') * v[:, None]) * (1 - .15 * np.clip(fine, 0, 2))[:, None]; g = np.random.default_rng(8)
    for i, a in enumerate(np.linspace(0, 360, 11, endpoint=False)):
        for d in (-15, 0, 15): petal('floret', pol_add(c, a, 7), a + d + g.uniform(-4, 4), g.uniform(17, 21), 9, blue, m, 1.2 + .2 * (i % 3), 60 + i, .8, .02, .25, .02, .8)
    for a in np.linspace(0, 360, 22, endpoint=False): p = pol_add(c, a + g.uniform(-8, 8), g.uniform(3, 10)); tube('inner', [(*c, 2.5), (*p, 3.6)], .8, STUFF.setdefault('violet', matte('violet', '#4a2a78', .6)), 6)
    stem([pol(302, 180), pol(292, 190), pol(283, 196), pol(276, 200)], 1.3, '#6a7448', 1.); blade('leaf', [pol(290, 191), pol(287, 180), pol(281, 172)], 2.6, G, STUFF['leaf'], 0, .9, 3, nv=60)
    # buttercup, upper right
    c = pol(57, 187); yel = lambda u, v, fine, slow: (rgb('#e39a10') * (1 - v)[:, None] + rgb('#ffd43a') * v[:, None]) * (1 - .13 * np.clip(fine, 0, 2) * (1.1 - v))[:, None]
    for i, a in enumerate(np.linspace(10, 370, 5, endpoint=False)): petal('yellow', pol_add(c, a, 3), a, 20, 42, yel, m, 1.1 + .35 * i, 80 + i, .9, .03)
    for a in np.linspace(0, 360, 30, endpoint=False): p = pol_add(c, a + g.uniform(-6, 6), g.uniform(4, 9)); ball('pollen', (*p, 4.2), .95, STUFF.setdefault('pollen', matte('pollen', '#b8780e', .7)), (1, 1, 1), None, 8)
    ball('eye', (*c, 3), 3.6, STUFF.setdefault('eye', matte('eye', '#8f9a3a', .6)), (1, 1, .6), None, 16); stem([pol(57, 184), pol(67, 190), pol(76, 196), pol(83, 200)], 1.2, '#6f7b40', 1.); b = pol(77, 183); stem([pol(70, 191), pol(74, 186), b], .9, '#6f7b40', 1.); petal('bud', b, 10, 10, 30, yel, m, 1.5, 90, .5, .02); petal('bud', b, -30, 9, 30, yel, m, 1.9, 91, .5, .02)
    # quaking grass and a daisy, lower right
    S = [pol(a, 203 - 4 * math.sin((153 - a) / 47 * 3.1)) for a in (153, 141, 129, 117, 106)]; L = line([(*p, 0.) for p in S], 60); stem(S, 1., '#8c7a44', 1.2); ear = painted('ear', .7, .2)
    for i in range(14, 60, 5):
        t = unit(L[min(59, i + 1)] - L[i - 1])[:2]; s = np.array([t[1], -t[0]]); d = -1 if (i // 5) % 2 else 1; k = 15 - 6 * i / 60; e = L[i, :2] + d * s * k + t * 9; stem([L[i, :2], L[i, :2] + d * s * k * .6 + t * 7, e], .45, '#8c7a44', 1.2, 0, 3, 14); u = unit(d * s * .5 + t); q = np.linspace(0, 1, 9); z = np.array([[u[1], -u[0]]]); P = np.concatenate([e + u * (q * 11)[:, None] + z * (w * 3. * np.sin(np.pi * q ** .8 * .96 + .1))[:, None] for w in (-1, 1)]); leaves('ear', np.column_stack([P, np.full(18, 1.6) + np.tile(q, 2)]), np.tile([0, 0, 1.], (18, 1)), np.column_stack([np.concatenate([u * .9 + z[0] * w * .6 for w in (-1, 1) for _ in q]).reshape(-1, 2), np.zeros(18)]), 5.6, np.tile(rgb('#a98a4a'), (18, 1)) * np.random.default_rng(i).uniform(.8, 1.2, 18)[:, None], ear, ((0, 1., .34),))


pol_add = lambda c, a, r: (c[0] + r * math.sin(math.radians(a)), c[1] + r * math.cos(math.radians(a)))


def build():
    global WIN; STUFF.update(stem=matte('stem', '#5f6b35', .7), leaf=painted('leafs', .65, .22, .10), strip=grain(matte('strip', '#f8f1de', .8), 80, .2)); sheet_ = mat('sheet', '#f1e7d0', .85); picture(sheet_, 'sheet.png', 480); grain(sheet_, 70, .22, .006); plate('sheet', [disc(240)], -4, 4, sheet_, .1)
    brass = brushed('brass', (.86, .64, .33), .22, True, .12); lathe('frame', [(229, 0), (229, 13), (230, 15), (233, 17), (237, 17), (240, 14), (242, 0)], brass, 360)
    (poppy, tulip, maple, snowdrop)[look](); part(''); small(); part('')
    F, H, Z = 'oldstandard_700', 112, .05; ink = matte('print', '#1c2a22', .7)
    for s, x in (('1', -160), ('0', -84), ('0', 84)): put(s, x, 1, H, Z, ink, F, .12, .03)
    for v in '89': STUFF[v] = matte('ink' + v, '#1c2a22', .7); part('t' + v); put(v, 166, 1, H, Z, STUFF[v], F, .12, .03)
    part(''); pen = matte('pen', '#3a2a1e', .7); W = lambda t, x, y, h, a=0.: put(t, x, y, h, .05, pen, 'handwriting_700', .08, .02, a)
    for a, b, x, y in (('Heart', '68', -103, 120), ('Sun', '21°', 106, 120), ('Steps', '6,432', -118, -82), ('Battery', '78 %', -98, -137), ('Rain', '10 %', 116, -82), ('Lunch', '12:30', 100, -137)): W(a, x, y, 15.5, -2); W(b, x + 1, y - 24, 20.5, -2)
    plate('card', [rr(118, 32, 1.2, 0, -192)], .6, .8, STUFF['strip'], .2); W('Wed 17 June', 0, -192, 16)
    for o in list(col.objects)[-1:]: o.location.z += 1.5 * U
    part('glass'); plate('glass', [disc(229.5, n=240)], 13, .8, pane('glass', '#ffffff', 1.6), .1).visible_shadow = False; part('')
    v = sunway(AZ, EL); z = 620.; cx, cy = high(-6, 14, z, AZ, EL); part('window'); q = shift([(0, 0)], 0, 0)[0]; holes = [shift(rr(176, 214, 2, sx * 97, sy * 116), cx, cy, 14) for sx in (-1, 1) for sy in (-1, 1)]; unseen(plate('window', [rr(4200, 4200, 2, cx, cy)] + holes, z, 3, matte('shade', '#000000'), .1)); part('')
    sun(AZ, EL, 3.9, (1, .94, .82), 1.7); sky('#b7b2a6', '#eef2f6', .85); panes(312, 76, .95, 1.25, .16, 9.)


def pose(n):
    w = n.w; move('window', SWING * w, x=2.5 * math.sin(n.t * .8), y=1.5 * math.sin(n.t * .55))
    k = ease((n.new + .35) / .8); fade(STUFF['8'], 1 - k); fade(STUFF['9'], k)
    if look == 0: q = n.new; flip = ease((q - .1) / 1.3); move('turn', 2.2 * late(n, .12) + .5 * spring(n.f, 3, 4) , z=34 * math.sin(math.pi * flip), about=(2, 131, 4), tip=-38 * math.sin(math.pi * flip), toward=180)
