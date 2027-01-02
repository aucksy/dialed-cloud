"""NIGHT SKY: a grand watch. Blue aventurine glass full of copper sparks, the true star figures of the north in gold, which turn over it once in a day, three silver dials, a pearl moon in gold clouds, white gold leaf hands."""
exec(open(os.path.join(HERE, 'info_b3kit.py'), encoding='utf8').read(), globals())
LEAN, SWING, GLOW, EXP = 7., 30., .16, 0.
APART = dict(live=('words', 'streak', 'twinkle'), base=dict(clear=True, w=(0, -1, 1), lean=False), layers=dict(plate=dict(parts=('plate',), clear=False, w=(0, -1, 1), lean=False), sky=dict(parts=('sky',)), pearl=dict(parts=('pearl',), behind=('clouds',))), turn=dict(hour=8, min=8, sec=8, power=8, dot=8))      # info_parts.py: for the watch
APARTED = 'At12' in globals()                                                          # True while info_parts.py draws
SPARK, GOLDY, WG, BLUED, PALE = [('#ffc98a', (1., .74, .42), (.93, .92, .90), '#1b3f9c', '#e9ebee'), ('#ffe0a0', (1., .76, .42), (.95, .80, .50), '#0a5a48', '#efe9da'), ('#ffb9a0', (.98, .66, .48), (.97, .74, .60), '#7a1846', '#f3e6e0'), ('#ffffff', (.9, .9, .92), (.93, .92, .90), '#16181d', '#e9ebee')][look]
SKY = {      # hours of right ascension, degrees north; then which star joins which
    'bear': ([(11.06, 61.75, 3), (11.03, 56.4, 2), (11.9, 53.7, 2), (12.26, 57, 1), (12.9, 56, 3), (13.4, 54.9, 2), (13.79, 49.3, 3)], '01 12 23 30 34 45 56'),
    'cub': ([(2.53, 89.3, 3), (17.54, 86.6, 1), (16.77, 82, 1), (15.73, 77.8, 1), (14.85, 74.2, 2), (15.35, 71.8, 2), (16.29, 75.8, 1)], '01 12 23 34 45 56 63'),
    'queen': ([(.15, 59.15, 2), (.675, 56.5, 2), (.945, 60.7, 3), (1.43, 60.2, 2), (1.91, 63.7, 1)], '01 12 23 34'),
    'swan': ([(20.69, 45.3, 3), (20.37, 40.3, 2), (20.77, 34, 2), (19.75, 45.1, 2), (19.51, 28, 2), (19.94, 35.1, 1)], '01 12 13 15 54'),
    'lyre': ([(18.62, 38.8, 4), (18.75, 37.6, 1), (18.91, 36.9, 1), (18.98, 32.7, 1), (18.83, 33.4, 1)], '01 12 23 34 41'),
    'eagle': ([(19.85, 8.9, 3), (19.77, 10.6, 1), (19.92, 6.4, 1), (19.09, 13.9, 1), (20.19, -.8, 1), (19.42, 3.1, 1), (19.1, -4.9, 1)], '10 02 13 24 35 56 50'),
    'lion': ([(10.14, 12, 4), (10.12, 16.8, 1), (10.33, 19.8, 2), (10.28, 23.4, 1), (9.88, 26, 1), (9.76, 23.8, 1), (11.82, 14.6, 3), (11.24, 15.4, 1), (11.24, 20.5, 1)], '01 12 23 34 45 07 76 68 82 87'),
    'hunter': ([(5.92, 7.4, 4), (5.42, 6.35, 2), (5.68, -1.9, 2), (5.6, -1.2, 2), (5.53, -.3, 2), (5.8, -9.7, 2), (5.24, -8.2, 4)], '01 02 23 34 41 25 46 56'),
    'twins': ([(7.58, 31.9, 3), (7.76, 28, 3), (6.63, 16.4, 2), (6.73, 25.1, 1), (6.38, 22.5, 1), (7.34, 22, 1)], '01 03 34 15 52'),
    'bull': ([(4.6, 16.5, 4), (4.33, 15.6, 1), (4.48, 19.2, 1), (5.44, 28.6, 2), (5.63, 21.1, 1), (4.01, 12.5, 1)], '01 12 23 04 15'),
    'driver': ([(5.28, 46, 4), (5.99, 44.9, 2), (5.99, 37.2, 1), (5.44, 28.6, 0), (4.95, 33.2, 1)], '01 12 23 34 40'),
    'hero': ([(3.41, 49.9, 3), (3.08, 53.5, 1), (3.72, 47.8, 1), (3.96, 40, 1), (3.9, 31.9, 1), (3.14, 41, 2)], '01 02 23 34 05'),
    'horse': ([(.14, 29.1, 3), (1.16, 35.6, 2), (2.07, 42.3, 2), (23.06, 28.1, 2), (23.08, 15.2, 2), (.22, 15.2, 2), (21.74, 9.9, 2)], '01 12 03 34 45 50 46'),
    'herd': ([(14.26, 19.2, 4), (14.75, 27.1, 2), (15.26, 33.3, 1), (15.03, 40.4, 1), (14.53, 38.3, 1), (14.53, 30.4, 1)], '01 12 23 34 45 50'),
    'crown': ([(15.55, 31.4, 1), (15.46, 29.1, 1), (15.58, 26.7, 2), (15.71, 26.3, 1), (15.83, 26.1, 1), (15.96, 26.9, 1)], '01 12 23 34 45'),
    'strong': ([(16.5, 21.5, 1), (16.69, 31.6, 1), (16.71, 38.9, 1), (17.25, 36.8, 1), (17, 30.9, 1), (17.25, 24.8, 1)], '01 12 23 34 41 45'),
    'maid': ([(13.42, -11.2, 4), (12.69, -1.4, 2), (13.04, 11, 1), (12.93, 3.4, 1)], '01 13 32'),
    'king': ([(21.31, 62.6, 2), (21.48, 70.6, 1), (23.66, 77.6, 1), (22.83, 66.2, 1), (22.18, 58.2, 1)], '01 12 23 34 40'),
    'dog': ([(7.65, 5.2, 4), (7.45, 8.3, 1)], '01')}
DAY, DATE, POWER, MOON = (-105., 0.), (105., 0.), (0., 105.), (0., -105.); RS = 48.


def ring(n, prof, m, p, seg=240, sharp=30): o = lathe(n, prof, m, seg, sharp); o.location = (p[0] * U, p[1] * U, 0); return o


def small(p, r=RS):
    """a silver dial: a polished edge, a fine turned ring, a smooth hollow middle"""
    ring('foot', [(r + 3.4, -14), (r + 3.4, -1), (r + 2.4, .6), (r + .8, .9), (r, .2), (r - .4, -2.6)], WGM, p); ring('turned', [(r, -2.6), (r - 11, -2.6)], TURN, p); ring('step', [(r - 11, -2.6), (r - 11.6, -3.6), (0, -3.6)], SILK, p)


def rays(n, c, k):
    """silver with cut rays (k = how many) or with fine turned rings (k = 0), round the middle of its own dial"""
    m = mat(n, c, .36, .6); x, s = node(m, 'TexCoord'), node(m, 'Math', operation='SINE'); u = node(m, 'Math', operation='MULTIPLY')
    if k: p, a = node(m, 'SeparateXYZ'), node(m, 'Math', operation='ARCTAN2'); link(m, x.outputs['Object'], p.inputs[0]); link(m, p.outputs[0], a.inputs[0]); link(m, p.outputs[1], a.inputs[1]); link(m, a.outputs[0], u.inputs[0]); u.inputs[1].default_value = k
    else: a = node(m, 'VectorMath', operation='LENGTH'); link(m, x.outputs['Object'], a.inputs[0]); link(m, a.outputs['Value'], u.inputs[0]); u.inputs[1].default_value = 210.
    link(m, u.outputs[0], s.inputs[0]); bump(m, s.outputs[0], .010 if k else .003, .6 if k else .16); return m


def build():
    global WGM, TURN, SILK, SP, TW, STREAK
    WGM = metal('wg', WG, .11); TURN = rays('turn', (.93, .94, .96), 60); SILK = rays('silk', (.97, .975, .985), 0); au = metal('gold', GOLDY, .16); ink = gloss('ink', ('#0c2266', '#07392d', '#570f32', '#0c0d11')[look], .15); dark = matte('dark', ('#101a3a', '#06251f', '#30091f', '#16181d')[look], .5); handm = metal('handm', WG, .13); psh(handm).inputs['Emission Color'].default_value = hexc('#dfe4ee'); psh(handm).inputs['Emission Strength'].default_value = .42; psh(au).inputs['Emission Color'].default_value = hexc('#ffbf6a'); psh(au).inputs['Emission Strength'].default_value = .30
    g = mat('glass', '#0a1a48', .4, 0., Coat_Weight=.4, Coat_Roughness=.22); picture(g, 'glass.png', 430); i = image(g, 'sparks.png', 430, data=True); s = node(g, 'SeparateColor'); link(g, i.outputs[0], s.inputs[0]); SP = []; last = None
    for c in range(3): u = node(g, 'Math', operation='MULTIPLY'); u.inputs[1].default_value = 1.; link(g, s.outputs[c], u.inputs[0]); SP.append(u); last = u.outputs[0] if last is None else (lambda a: (link(g, last, a.inputs[0]), link(g, u.outputs[0], a.inputs[1]), a.outputs[0])[2])(node(g, 'Math', operation='ADD'))
    psh(g).inputs['Emission Color'].default_value = hexc(SPARK); u = node(g, 'Math', operation='MULTIPLY'); u.inputs[1].default_value = 2.1; link(g, last, u.inputs[0]); link(g, u.outputs[0], psh(g).inputs['Emission Strength']); part('plate'); plate('glass', [disc(214)], -22, 4, g, .2)
    part('sky'); f = lambda q: at(q[0] * 15 - 57, (90 - q[1]) * 1.90, -13.)      # as you see it when you look north: the hours run clockwise, 3.8 h stands on top at 10:08 on 17 June (the first picture had the sky as in a mirror)
    for st, li in SKY.values():
        P = [f(q) for q in st]
        for a, b in li.split(): p, q = np.array(P[int(a)]), np.array(P[int(b)]); d = (q - p) / np.linalg.norm(q - p); e = lambda k: st[k][2] * .55 + 1.6; tube('line', np.linspace(p + d * e(int(a)), q - d * e(int(b)), 3), .66, au, 6)
        for p, q in zip(P, st):
            if q[2]: r = 1.15 + .62 * q[2]; k = 10; o = [(p[0] + (r if j % 2 == 0 else r * .52) * math.sin(j * math.pi / k), p[1] + (r if j % 2 == 0 else r * .52) * math.cos(j * math.pi / k)) for j in range(2 * k)]; loft('star', [(o, -13.6), (o, -12.6)], au, -1., 1, 1)
    part('twinkle'); TW = beam('tw', '#fff2d8', 3.); q = f(SKY['lyre'][0][0]); plate('tw', [[(q[0] + r * math.sin(a), q[1] + r * math.cos(a)) for j in range(16) for a, r in [(j * math.pi / 8, (9 if j % 4 == 0 else 4 if j % 4 == 2 else 1.3))]]], -11.4, .3, TW, .05)
    part('streak'); STREAK = decal('streak', 'streak.png', 130, 9, 3.4); plate('streak', [rr(130, 9, .5)], -10.8, .1, STREAK, .02)
    part('dials')
    small(DAY); small(DATE); small(POWER); part('words'); T = lambda t, p, dx, dy, s, f='jost_600': text(t, p[0] + dx, p[1] + dy, -3.4, s, ink, f, .12, .04)
    T('WED', DAY, 0, .5, 29); T('17', DATE, 0, 7, 40); T('JUN', DATE, 0, -20, 19)
    sign('bolt', POWER[0] - 15, POWER[1] - 23.5, -3.4, 16, ink, .3, .05); T('78', POWER, 5, -23.5, 24); part('dials')
    for i in range(7): x, y = at(i * 360 / 7, RS - 5.5)[:2]; ball('dot', (DAY[0] + x, DAY[1] + y, -2.4), 2.2, ink, (1, 1, .6), seg=16)
    for i in range(31): a = i * 360 / 31; p0, p1 = at(a, RS - 9)[:2], at(a, RS - (2.4 if i % 5 == 0 else 5))[:2]; tube('t', [(DATE[0] + p0[0], DATE[1] + p0[1], -2.4), (DATE[0] + p1[0], DATE[1] + p1[1], -2.4)], .5 if i % 5 else .85, ink, 6)
    for i in range(21): a = -120 + i * 12; p0, p1 = at(a, RS - 9)[:2], at(a, RS - (2.4 if i % 5 == 0 else 5))[:2]; tube('t', [(POWER[0] + p0[0], POWER[1] + p0[1], -2.4), (POWER[0] + p1[0], POWER[1] + p1[1], -2.4)], .5 if i % 5 else .95, ink, 6)
    part('dot'); ball('dot', (0, RS - 5.5, -2.2), 3.7, au, (1, 1, .6), seg=24)
    if not APARTED: part('dot2'); ball('dot', (0, RS - 5.5, -2.2), 3.7, au, (1, 1, .6), seg=24)
    part('power'); o = leaf('pw', 38, 2.3, ink, 1.8, 11, 0, 1.1); lathe('cap', [(3.8, 0), (3.8, 2.4), (2.6, 3.2), (0, 3.4)], WGM, 48); 
    part('moon'); ring('foot', [(RS + 3.4, -14), (RS + 3.4, -1), (RS + 2.4, .6), (RS + .8, .9), (RS, .2), (RS - .4, -13), (0, -14)], WGM, MOON); deep = gloss('deep', ('#050c26', '#021510', '#17040f', '#060609')[look], .03); ring('deep', [(RS - .3, -11), (0, -11)], deep, MOON); [ball('st', (MOON[0] + x, MOON[1] + y, -10.6), r, au, seg=10) for x, y, r in ((-33, 12, 1.4), (-25, 28, 1.), (-38, -3, .9), (33, 16, 1.2), (24, 31, 1.5), (38, 0, 1.), (-12, 39, 1.1), (10, 40, .9))]
    part('pearl'); pearl = gloss('pearl', '#f2eee6', .06); picture(pearl, 'moon.png', 54, 54, MOON[0], MOON[1] + 6); psh(pearl).inputs['Emission Color'].default_value = hexc('#fff3da'); psh(pearl).inputs['Emission Strength'].default_value = .16; ball('moon', (MOON[0], MOON[1] + 6, -12), 25.5, pearl, (1, 1, .42), seg=96)
    part('clouds'); cl = metal('cloud', GOLDY, .24); psh(cl).inputs['Emission Color'].default_value = hexc('#ffb45a'); psh(cl).inputs['Emission Strength'].default_value = .10; RR = RS - .7
    for z, B in ((-10.5, [(-37, -13, 12), (-20, -14, 13), (-2, -20, 12), (15, -15, 13), (35, -12, 13)]), (-8., [(-40, -22, 11), (-26, -23, 11), (-9, -27, 12), (8, -26, 11), (25, -23, 12), (40, -22, 11)]), (-5.5, [(-30, -34, 11), (-15, -34, 10), (1, -36, 11), (17, -34, 11), (31, -33, 10)])):
        X = np.linspace(-RR + .3, RR - .3, 200); top = np.max([np.where(np.abs(X - a) < r, b + np.sqrt(np.maximum(r * r - (X - a) ** 2, 0)), -99) for a, b, r in B], 0); low = -np.sqrt(RR * RR - X * X); ok = np.where(top > low + .8)[0]; ok = ok[(top[ok] < -low[ok])]; O = lambda d: [(MOON[0] + X[i], MOON[1] + max(top[i] - d, low[i] + .3)) for i in ok] + [(MOON[0] + X[i], MOON[1] + low[i]) for i in ok[::-1]]
        plate('cloud', [O(0)], z, 2.2, cl, .7, 3); plate('cloud', [O(2.6)], z + 1.2, 1.9, cl, .6, 3)
    part('windows')
    for x, s, t, dx in ((-106, 'steps', '6,432', 9), (106, 'heart', '68', 9)):
        w = 88 if x < 0 else 66; plate('frame', [rr(w, 32, 16, x, -110), rr(w - 6, 26, 13, x, -110)], -14, 14, WGM, 1.2, 4); plate('in', [rr(w - 5, 27, 13, x, -110)], -14, 9, SILK, .2); part('words'); sign(s, x - (28 if x < 0 else 16), -110, -4.9, 17, ink, .3, .05); text(t, x + dx, -110, -4.9, 24, ink, 'jost_600', .12, .04); part('windows')
    part('rim'); blue = gloss('chapter', ('#0c1c4d', '#05332a', '#3a0c2a', '#1a1b20')[look], .04); lathe('chapter', [(197, -14), (197, -2), (198, -.8), (199.6, -.6), (199.8, -1.2), (229.8, 1.6), (230, 2)], blue, 360, 20); lathe('wire', [(196.4, -14), (196.4, -1), (197.4, .4), (199, .5), (199.9, -.8)], WGM, 360, 30); lathe('rim', [(229.6, 0), (229.6, 7), (231, 9), (233, 9.6), (233.6, 8.4), (234.4, 8.4), (235, 10.6), (238, 12), (241, 9), (242, -14)], WGM, 360, 25)
    for i in range(60):
        if i % 5: ball('min', (*at(i * 6, 222)[:2], .9), 1.35, WGM, (1, 1, .6), seg=12)
        else:
            for dx in ((-4.3, 4.3) if i == 0 else (0,)): w = 3.1 if i else 2.7; P = [shift([p], *at(i * 6, 214)[:2], i * 6)[0] for p in [(dx - w, -13), (dx - w, 11), (dx, 14), (dx + w, 11), (dx + w, -13), (dx, -15)]]; Q = [shift([p], *at(i * 6, 214)[:2], i * 6)[0] for p in [(dx - .15, -10.5), (dx - .15, 10), (dx, 10.6), (dx + .15, 10), (dx + .15, -10.5), (dx, -11)]]; loft('mark', [(P, -.6), (P, 2.2), (Q, 5.2)], handm, 0., 1, 1)
    part('hour'); leaf('h', 118, 9.6, handm, 4.2, 27, 6, 3.); lathe('b', [(9.5, 5), (9.5, 10), (8, 11.4), (0, 11.4)], WGM, 96)
    part('min'); leaf('m', 192, 7.8, handm, 3.8, 32, 12.5, 2.6); lathe('b', [(8, 11.4), (8, 16), (6.6, 17.2), (0, 17.2)], WGM, 96)
    part('sec'); tube('s', [(0, -52, 19.5), (0, -20, 19.5), (0, 205, 19.5)], [.9, 1.1, .42], au, 10); lathe('b', [(5, 17), (5, 20.5), (3.8, 21.8), (0, 22.2)], au, 64); k = 5; o = [((8 if j % 2 == 0 else 3.6) * math.sin(j * math.pi / k), -56 + (8 if j % 2 == 0 else 3.6) * math.cos(j * math.pi / k)) for j in range(2 * k)]; loft('star', [(o, 18.3), (o, 19.8)], au, -2.2, 1, 1)
    studio(1.02, 13.5, (1, .97, .925), 43)


def pose(n):
    w = n.w * 2.2 + .25 * math.sin(n.t * .9)
    for c, u in enumerate(SP): u.inputs[1].default_value = .55 + .62 * math.cos(2.1 * w + c * 2.094) + .75 * abs(n.w) * max(0, math.cos(2.1 * w + c * 2.094))
    if APARTED: [setattr(u.inputs[1], 'default_value', 0.) for u in SP]
    sw = 7. * late(n, .12)
    for p in ('sky', 'twinkle'): move(p, sw)
    fade(TW, max(0., math.sin(n.t * math.pi * .5)) ** 6); k = (n.new - .02) / .95; move('streak', 118, -150 + 250 * k, 178 - 133 * k, show=0 < k < 1); fade(STREAK, math.sin(max(0., min(1., k)) * math.pi) ** .6)
    move('streak', 28, -165 + 260 * k, 172 - 138 * k, show=0 < k < 1)
    move('power', 0 if APARTED else -120 + 240 * D['battery'] / 100, *POWER, -1.6); move('dot', 0 if APARTED else 2 * 360 / 7, *DAY)
    if not APARTED: move('dot2', 16 * 360 / 31, *DATE)
    a = n.new; move('hour', n.hour); move('min', n.minute); move('sec', n.second, show=True)
