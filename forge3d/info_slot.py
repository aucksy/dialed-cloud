"""SLOT RACE: a slot car track of the 1960s on a light oak floor in the afternoon sun. One long loop round the dial, a red and a pale blue racing car chase each other, once round in fifteen seconds; they slide out a little in the curves. Inside it is quiet: the time as standing enamel figures, the facts as small tin signs, the lap counter counts the steps. At the new minute the chequered flag waves and the winner changes. The wrist is the gas."""
exec(compile(open(os.path.join(HERE, 'info_w3_kit.py'), encoding='utf8').read(), 'info_w3_kit.py', 'exec'), globals())
LEAN, SWING, GLOW, EXP = 6., 26., 0., .1
Q = [dict(fig='#13294b', tin='#f8f0dc', ink='#14233c', red='#d3261c', blue='#8fc3dc', track='#2d3036', curb='#d3261c'), dict(fig='#7a1c18', tin='#f5ecd6', ink='#3a1512', red='#e8a51e', blue='#2d6a5a', track='#33302e', curb='#e8a51e'), dict(fig='#1f3d33', tin='#fbf6ea', ink='#1a3029', red='#e0702c', blue='#4f7ea8', track='#3a3e42', curb='#e0702c'), dict(fig='#f6ead0', tin='#f6ead0', ink='#3a2416', red='#c9281e', blue='#f0c040', track='#22252a', curb='#c9281e')][look]
LANE, F = 10.5, {}
_K = np.array([(0, 197), (35, 199), (75, 196), (110, 200), (138, 196), (160, 166), (180, 153), (200, 166), (222, 196), (250, 200), (285, 196), (325, 199), (360, 197)], float)
_t = np.arange(0, 360, .5); _r = np.interp(_t, _K[:, 0], _K[:, 1]); _g = np.exp(-.5 * (np.arange(-60, 61) * .5 / 8.) ** 2); _g /= _g.sum(); _r = np.convolve(np.concatenate([_r[-60:], _r, _r[:60]]), _g, 'valid'); PT = np.column_stack([_r * np.sin(np.radians(_t)), _r * np.cos(np.radians(_t))])
_d = np.roll(PT, -1, 0) - np.roll(PT, 1, 0); TG = _d / np.linalg.norm(_d, axis=1, keepdims=True); NO = np.column_stack([-TG[:, 1], TG[:, 0]]); LEN = np.concatenate([[0], np.cumsum(np.linalg.norm(np.roll(PT, -1, 0) - PT, axis=1))]); _h = np.unwrap(np.arctan2(TG[:, 0], TG[:, 1])); CUR = np.gradient(_h) / np.gradient(LEN[:-1])      # + = it turns clockwise. NO looks outward


def on(s, d=0.):
    """the place s (0 .. 1 round the loop) on the line d outside the middle: x, y, angle, how sharp the curve is"""
    L = (s % 1.) * LEN[-1]; f = lambda a: float(np.interp(L, LEN, np.append(a, a[0]))); x, y = f(PT[:, 0]) + d * f(NO[:, 0]), f(PT[:, 1]) + d * f(NO[:, 1]); tx, ty = f(TG[:, 0]), f(TG[:, 1]); return x, y, math.degrees(math.atan2(tx, ty)), f(CUR)


def sweep(n, prof, m, pick=None):
    """a long piece with the cross section prof [(distance outward, z), ...] all along the loop; pick(i) = only where this is true, or the stuff number there"""
    k, q = len(PT), len(prof); V = np.concatenate([np.column_stack([PT + NO * d, np.full(k, z)]) for d, z in prof]); i, j = np.meshgrid(np.arange(q - 1), np.arange(k), indexing='ij'); j2 = (j + 1) % k; Fc = np.stack([i * k + j, i * k + j2, (i + 1) * k + j2, (i + 1) * k + j], -1).reshape(-1, 4); sl = None
    if pick: sl = np.array([pick(int(x)) for x in j.ravel()]); ok = sl >= 0; Fc, sl = Fc[ok], sl[ok]
    return mesh(n, V, Fc, m, 30, sl)


def build():
    g = mat('floor', '#d9b07a', .40, 0., Coat_Weight=.35, Coat_Roughness=.22); picture(g, 'floor.png'); h = photo(g, 'height.png', True); bump(g, h.outputs[0], .02, .5); plate('floor', [disc(262)], -4, 4, g, .1)
    tr, pale, dark, steel = grain(gloss('track', Q['track'], .35), 90, .12, .003), gloss('line', '#f7f0dd', .25), matte('slot', '#08090b', .7), metal('rail', (.80, .80, .78), .28); curb = [gloss('curb', Q['curb'], .2), pale]
    sweep('track', [(-25, 0), (-25, 4.6), (-24.3, 5.3), (-22.8, 5.3), (-22.2, 4.6), (22.2, 4.6), (22.8, 5.3), (24.3, 5.3), (25, 4.6), (25, 0)], tr)
    for s in (-1, 1):
        sweep('edge', [(s * 20.6 + .7, 4.62), (s * 20.6 + .7, 4.75), (s * 20.6 - .7, 4.75), (s * 20.6 - .7, 4.62)], pale); sweep('slot', [(s * LANE - .95, 4.66), (s * LANE - .95, 4.7), (s * LANE + .95, 4.7), (s * LANE + .95, 4.66)], dark)
        for q in (-2.1, 2.1): sweep('rail', [(s * LANE + q - .5, 4.6), (s * LANE + q - .5, 5.), (s * LANE + q + .5, 5.), (s * LANE + q + .5, 4.6)], steel)
    sweep('mid', [(-.5, 4.62), (-.5, 4.74), (.5, 4.74), (.5, 4.62)], pale, lambda i: 0 if i % 20 < 9 else -1); sweep('curbi', [(-25.2, 4.), (-25.2, 6.2), (-22.6, 6.2), (-22.6, 4.)], curb, lambda i: (i // 5) % 2 if not 290 < i < 430 else -1); sweep('curbo', [(22.6, 4.), (22.6, 6.2), (25.2, 6.2), (25.2, 4.)], curb, lambda i: (i // 5) % 2 if 300 < i < 420 else -1)
    for k in range(14): x, y, a, _ = on((k + .5) / 14); plate('seam', [shift(rr(44, .7, .2), x, y, a)], 4.4, .36, dark, .05)
    x0, y0, a0, _ = on(.155)                                                                                                                       # the chequered line and the bridge over it
    for i in range(12):
        for j in range(2): u, v = (i - 5.5) * 3.5, (j - .5) * 3.5; c, s = math.cos(math.radians(a0)), math.sin(math.radians(a0)); plate('chk', [shift(rr(3.5, 3.5, .1), x0 + u * c + v * s, y0 - u * s + v * c, a0)], 4.6, .22, pale if (i + j) % 2 else dark, .03)
    x, y, a, _ = on(.118); redm, white, steel2 = gloss('red', Q['red'], .12), gloss('white', Q['tin'], .15), metal('steel', STEEL, .2); c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); plate('deck', [shift(rr(62, 15, 2), x, y, a)], 27, 2.6, redm, .8); [plate('railing', [shift(rr(62, 1.6, .5), x + q * 6.9 * s, y + q * 6.9 * c, a)], 29.4, 3.4, white, .5) for q in (-1, 1)]
    for q in (-1, 1):
        for p_ in (-1, 1): X, Y = x + q * 28.5 * c + p_ * 6 * s, y - q * 28.5 * s + p_ * 6 * c; tube('leg', [(X, Y, 0), (X, Y, 28)], 1.2, steel2, 10)
    fm, tin, ink = gloss('enamel', Q['fig'], .06), gloss('tin', Q['tin'], .12), gloss('ink', Q['ink'], .2); kw = dict(font='oswald_700', thick=6.4, bevel=1.3)                              # the time: thick enamel
    for t, X in (('1', -119), ('0', -60), ('0', 53)): word(t, X, 19, 7.8, 104, fm, **kw)
    [lathe('dot', [(0, 15.5), (6.5, 15.5), (7.8, 14.2), (7.8, 0)], fm, 48, xy=(-3, 19 + q)) for q in (-21, 21)]; part('old'); word('8', 120, 19, 7.8, 104, fm, **kw); part('new'); word('9', 120, 19, 7.8, 104, fm, **kw); part('')
    RED, BLU, SUNY = gloss('r2', Q['red'], .15), gloss('b2', '#2f6f9e', .15), gloss('y2', '#eba51c', .15)
    def sgn(P, P2, rim, z=5.): plate('rim', [P], 0, z, rim, 1.); plate('tin', [P2], .8, z + .4, tin, .6)
    W = lambda t, x, y, cap=20, al='C', z=5.9, wide=None: word(t, x, y, z, cap, ink, 'barlowsemicondensed_700', .25, .1, align=al, wide=wide)
    def round_(x, y, s, t, col_): sgn(disc(27.5, x, y), disc(24.5, x, y), col_); sign(s, x, y + 9.5, 5.6, 21, col_, .6, .15); W(t, x + (2 if '°' in t else 0), y - 9.5, 19, wide=42)
    round_(-92, 101, 'sun', '21°', SUNY); round_(92, 101, 'drop', '10%', BLU); round_(-119, -66, 'heart', '68', RED); round_(119, -66, 'battery', '78', gloss('g2', '#3b7d54', .15)); sgn(rr(116, 32, 6, 0, 104), rr(110.5, 26.5, 4, 0, 104), fm); W('WED 17 JUN', 0, 104, 18, wide=98)
    chrome = metal('chrome', STEEL, .12); plate('counter', [rr(150, 38, 7, 0, -62)], 0, 11, redm, 2.2); plate('well', [rr(92, 27, 3, 21, -62)], 10.6, 1.2, chrome, .5); plate('dark', [rr(88, 23.5, 2, 21, -62)], 11.2, .9, dark, .2); sign('steps', -47, -62, 11, 27, white, .8, .2); drum = matte('drum', '#f9f4e6', .4)                 # LAPS = steps: a counter with drums
    for i, d in enumerate('6432'):
        X = -12 + 22 * i; part(f'drum{i}'); lathe_x('drum', X, -62, 5., 9.4, 20.2, drum); word(d, X, -62, 14.5, 19, ink, 'barlowsemicondensed_700', .1, .05); part('')
    ball('knob', (79, -62, 7), 5, chrome, (1, 1, 1)); sgn(rr(122, 25, 5, 0, -101), rr(117, 20, 3.5, 0, -101), fm); sign('event', -45, -101, 5.6, 19, RED, .6, .15); W('Lunch 12:30', -31, -101, 15.5, 'L')
    cars(); stand()
    sun(318, 36, 4.7, (1, .91, .76), 1.3); sky('#a9b4c4', '#dfe3e8', .62); lamp(330, 60, (7, 1.), 3.2, (1, .96, .9), see='shine'); part('shade')
    for a, w in ((18, 24), (108, 20)):                                                                                                             # the bars of the window, high up: only their shadow is seen
        o = plate('bar', [shift(rr(w, 1400, 2), -276 + 128, 307 - 128, a)], 300, 4, matte('bar', '#000000')); o.visible_camera = o.visible_glossy = o.visible_diffuse = False
    part('')


def lathe_x(n, x, y, z, r, w, m): a = np.linspace(0, 2 * np.pi, 72, endpoint=False); pr = [(0, -w / 2), (r - .6, -w / 2), (r, -w / 2 + .6), (r, w / 2 - .6), (r - .6, w / 2), (0, w / 2)]; V = np.concatenate([np.column_stack([np.full(72, x + d), y + q * np.sin(a), z + q * np.cos(a)]) for q, d in pr]); i, j = np.meshgrid(np.arange(5), np.arange(72), indexing='ij'); j2 = (j + 1) % 72; return mesh(n, V, np.stack([i * 72 + j, i * 72 + j2, (i + 1) * 72 + j2, (i + 1) * 72 + j], -1).reshape(-1, 4), m, 40)


def cars():
    """two tin cars of the age of the cigars: open wheels, a small driver"""
    tyre, hub, chrome, glass, helm, skin = matte('tyre', '#17181a', .7), metal('hub', BRASS, .25), metal('pipe', STEEL, .12), gloss('screen', '#dff0f4', .05), gloss('helm', '#fbf6ea', .1), matte('face', '#d9a078', .5); num, ink = gloss('num', '#fdf8ea', .15), gloss('numi', '#14181f', .2)
    for c, col_, N_ in (('red', Q['red'], '7'), ('blue', Q['blue'], '4')):
        part(c); b = gloss(f'body{c}', col_, .05); R = []                                                                                          # it looks up (to +y), its middle is 0,0
        for y, w, h in ((-25, 2.6, 2.4), (-23, 4.6, 4.), (-16, 6.4, 5.8), (-6, 7., 6.4), (4, 6.5, 5.8), (14, 5.2, 4.6), (22, 3.7, 3.2), (26, 2.2, 2.)): a = np.linspace(0, 2 * np.pi, 40, endpoint=False); R.append(np.column_stack([w * np.cos(a), np.full(40, y), 8.2 + h * np.sin(a) * np.where(np.sin(a) > 0, 1, .7)]))
        u = np.linspace(0, len(R) - 1, 40); S = np.array(R); i0 = np.minimum(u.astype(int), len(R) - 2); f = (u - i0)[:, None, None]; p0, p1, p2, p3 = S[np.maximum(i0 - 1, 0)], S[i0], S[i0 + 1], S[np.minimum(i0 + 2, len(R) - 1)]; V = .5 * (2 * p1 + (p2 - p0) * f + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f ** 2 + (3 * p1 - p0 - 3 * p2 + p3) * f ** 3); i, j = np.meshgrid(np.arange(39), np.arange(40), indexing='ij'); j2 = (j + 1) % 40
        V = np.concatenate([V.reshape(-1, 3), [V[0].mean(0), V[-1].mean(0)]]); Fc = np.stack([i * 40 + j, i * 40 + j2, (i + 1) * 40 + j2, (i + 1) * 40 + j], -1).reshape(-1, 4); cap = [(1600, (q + 1) % 40, q, 1600) for q in range(40)]; mesh('body', V, Fc, b, 0); ball('nose', (0, 26, 8.2), 2.2, chrome, (1, .5, .9), seg=20); ball('tail', (0, -25, 8.2), 2.7, b, (1, .7, .9), seg=20)
        ball('pit', (0, -4.5, 12.6), 5., matte('pit', '#1a1512', .7), (.92, 1.35, .45), seg=28); ball('head', (0, -5.4, 16.6), 3.5, helm, seg=24); ball('goggle', (0, -3.3, 16.3), 2.3, ink, (1, .6, .6), seg=16); [ball('shoulder', (q * 2.8, -5.6, 13.3), 2.5, helm if c == 'red' else ink, (1, .9, .7), seg=16) for q in (-1, 1)]
        tube('wind', [(4.9 * math.sin(q), 1.6 + 2.6 * math.cos(q), 14.6) for q in np.linspace(-1.5, 1.5, 15)], .55, glass, 8); lathe('round', [(0, .9), (4.2, .9), (4.5, .5), (4.5, 0)], num, 40); q = of(c)[-1]; q.location = (0, 12.6 * U, 12.55 * U); q.rotation_euler = (math.radians(-9), 0, 0); word(N_, 0, 12.5, 13.55, 5.6, ink, 'barlowsemicondensed_700', .05, .03)
        for x in (-1, 1):
            for y, r, w in ((15.5, 5.0, 4.4), (-15.5, 5.8, 5.6)):
                X = x * (12. + w / 2 - 2.2); lathe_x('tyre', X, y, 4.7 + r, r, w, tyre); lathe_x('hub', X + x * .25, y, 4.7 + r, r * .58, w, hub); tube('axle', [(x * 4, y, 8.5), (X, y, 4.7 + r)], .6, chrome, 8); tube('wish', [(x * 4, y - 4, 8.5), (X - x * 1.5, y, 4.7 + r)], .45, chrome, 8)
            tube('pipe', [(x * 5.4, -3, 11), (x * 6.6, -9, 11.4), (x * 6.4, -22, 11), (x * 6., -27, 10.6)], .95, chrome, 10)
        part('')


def stand():
    """tin people behind the bend, and the man with the flag"""
    r = np.random.default_rng(5); cr = gloss('standm', Q['tin'], .2); rf = gloss('roof', Q['fig'], .15); cl = [gloss(f'c{k}', c, .25) for k, c in enumerate((Q['red'], Q['blue'], '#f7efd9', '#e9ac2e', Q['fig'], '#5b8f6a'))]; sk, hr = gloss('sk', '#d9a078', .3), gloss('hr', '#3a2418', .3)
    for k in range(3): plate('step', [rr(128 - 8 * k, 14, 1.5, 0, -192 - 13 * k)], 0, 7 + 6 * k, cr, .8)
    for k in range(3):
        for i in range(10 - k):
            x = (i - (9 - k) / 2) * 11.6; c = int(r.integers(6)); f = Fig('p', [sk, cl[c], cl[(c + 2) % 6], cl[int(r.integers(6))], hr, hr, sk, sk]); part(f'fan{(i * 3 + k) % 6}'); f.n = 'p'; f.put(body(x, -195 - 13 * k, r.uniform(-25, 25), 25, dict(pel=(0, 0, .06), chest=(0, 0, .36), head=(0, .01, .52), lf=(-.07, .24, -.12), rf=(.07, .24, -.12), lh=(-.11, .18, .16), rh=(.11, .18, .16)), 'brim' if r.random() < .4 else 'hair', z=7 + 6 * k)); part('')
    F['m'] = Fig('m', [sk, cl[2], cl[4], cl[0], hr, hr, sk, sk]); part('flag'); k, q = 8, 6; fl = [gloss('fw', '#fffaf0', .4), gloss('fb', '#14161a', .4)]; V = [(2.6 + 3.2 * i, 17 - 3.1 * j, 1.2 * math.sin(i * .9)) for i in range(k + 1) for j in range(q + 1)]; mesh('flag', V, [(i * (q + 1) + j, i * (q + 1) + j + 1, (i + 1) * (q + 1) + j + 1, (i + 1) * (q + 1) + j) for i in range(k) for j in range(q)], fl, 0, [(i + j) % 2 for i in range(k) for j in range(q)]); tube('stick', [(1.8, -6, 0), (1.8, 18.5, 0)], .7, cl[2], 8); part('')


def gas(n):
    """the way of the cars: even, and the wrist gives gas"""
    if n.i is None: return 0.
    i = min(max(n.i, 62), 112); return .36 * (1 - math.cos(2 * math.pi * wristway(i))) / 2 + .0


def pose(n):
    g = gas(n); sr = (n.t - 36.6) / 15. + .935 + g; sb = (n.t - 36.6) / 15.35 + .800 + g * .92
    for c, s, d in (('red', sr, LANE), ('blue', sb, -LANE)):
        x, y, a, k = on(s, d); _, _, _, k2 = on(s - .012, d); v = 1 + 3.5 * abs(n.w) * (n.i is not None); sl = (k2 * 640 + 1.2 * math.sin(n.t * 9 + d)) * min(1.7, .8 + .3 * v); move(c, a=a + max(-15, min(15, sl)), x=x, y=y, z=.25 * abs(math.sin(n.t * 23 + d)))
    for i in range(6): move(f'fan{i}', z=5 * max(0, math.sin(math.pi * min(1, max(0, (n.new - .1 * i) / .45)))) + .3 * math.sin(n.t * 3 + i * 1.7))
    q = ease((n.new + .5) / .3) * (1 - ease((n.new - 2.2) / .4)) if n.i is not None else 0.; wv = math.sin(n.new * 12) * q + .12 * math.sin(n.t * 2.2); fx, fy, fa, _ = on(.118); fa += 180; hd = (.26 + .07 * wv, .20, .70 + .22 * q); A = math.radians(fa); F['m'].put(body(fx, fy, fa, 30, dict(rh=hd, lh=(-.18, .04, .48), chest=(0, .02, .80)), 'cap', z=29.6))
    move('flag', a=fa + 38 * wv, x=fx + 30 * (hd[0] * math.cos(A) + hd[1] * math.sin(A)), y=fy + 30 * (-hd[0] * math.sin(A) + hd[1] * math.cos(A)), z=29.6 + 30 * hd[2], tip=-20 * q, toward=fa)
    k = ease((n.new + .05) / .22); dz = 30 * (1 - ease((n.new - .18) / .30)); move('old', z=-22 * k, show=n.new < .17); move('new', z=dz, show=n.new >= .17)
    for i in range(4): move(f'drum{i}', about=(0, -62, 5), tip=6 * spring(n.new - .05 * i, 3, 4), toward=0)
    move('shade', x=6 * math.sin(n.t * .3))
