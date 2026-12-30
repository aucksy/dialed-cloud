"""JEWEL BOX: a round box of green velvet with thin gold walls. In each bed lies one jewel, and each jewel means one number. In the middle the time: hands set with diamonds over dark mother of pearl. One diamond runs round a gold rail: the seconds."""
exec(open(os.path.join(HERE, 'info_b3kit.py'), encoding='utf8').read(), globals())
LEAN, SWING, GLOW, EXP, GLASS = 6., 40., .12, .28, True
VEL, GOLDC, IVORY, INKC = [('#0a4232', (1., .75, .42), '#f8f1df', '#0b3026'), ('#5c1230', (1., .70, .54), '#fff3ea', '#4d0f28'), ('#14235c', (.95, .94, .92), '#f2f4f8', '#111c48'), ('#4a3a66', (1., .78, .48), '#fbf3ea', '#33264a')][look]
STONES, SPARKS, JIG = [], [], {}


def stone(n, c, ior=2.0, glow=.10): m = mat(n, c, .0, 0., Transmission_Weight=1., IOR=ior); p = psh(m); p.inputs['Emission Color'].default_value = hexc(c); p.inputs['Emission Strength'].default_value = glow; return m


ROUND = lambda a: (math.sin(a), math.cos(a))
def PEAR(a): r = 1.; x, y = math.sin(a), math.cos(a); return (.78 * x * (1 - .52 * max(0, y) ** 1.6), y * (1.18 if y > 0 else .86) - .1)
def HEARTS(a): return (.98 * math.sin(a) ** 3, (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) / 15.5 + .12)


def gem(n, shape, x, y, z, r, m, k=16, table=.56, high=.34, deep=.62, foil=True, c0=(0, 0)):
    """a cut stone: table, star and kite facets, girdle, pavilion with two rows of facets, point. z = the height of its girdle"""
    f = 2 * math.pi / k; R = lambda s, h, o: [((shape((i + o) * f)[0] - c0[0]) * s + c0[0], (shape((i + o) * f)[1] - c0[1]) * s + c0[1], h) for i in range(k)]
    rows = [R(1., .03, 0), R((1 + table) / 2 + .04, high * .62, .5), R(table, high, 0)]; low = [R(1., -.03, 0), R(.56, -deep * .52, .5)]; V = [p for q in rows + low for p in q] + [(c0[0], c0[1], high), (c0[0], c0[1], -deep)]; F = []
    ix = lambda q, i: q * k + i % k
    for q in (0, 1):
        for i in range(k):
            if q == 0: F += [(ix(0, i), ix(0, i + 1), ix(1, i)), (ix(1, i), ix(0, i + 1), ix(1, i + 1))]
            else: F += [(ix(1, i), ix(1, i + 1), ix(2, i + 1)), (ix(1, i), ix(2, i + 1), ix(2, i))]
    for i in range(k): F += [(ix(2, i), ix(2, i + 1), 5 * k), (ix(3, i + 1), ix(3, i), ix(4, i)), (ix(3, i + 1), ix(4, i), ix(4, i + 1)), (ix(4, i + 1), ix(4, i), 5 * k + 1), (ix(0, i + 1), ix(0, i), ix(3, i)), (ix(0, i + 1), ix(3, i), ix(3, i + 1))]
    o = mesh(n, np.array(V) * r + (x, y, z), np.array(F)[:, ::-1], m, 0); o.data.shade_flat() if hasattr(o.data, 'shade_flat') else o.data.polygons.foreach_set('use_smooth', [False] * len(o.data.polygons))
    if foil: plate('foil', [[(x + ((shape(t)[0] - c0[0]) * .97 + c0[0]) * r, y + ((shape(t)[1] - c0[1]) * .97 + c0[1]) * r) for t in np.linspace(0, 2 * math.pi, 48, endpoint=False)]], z - deep * r - 1.2, .8, FOIL, .1)
    return o


def soft(P):
    Q = np.array(P)
    for _ in range(6): Q = (np.roll(Q, 1, 0) + 2 * Q + np.roll(Q, -1, 0)) / 4
    return [tuple(q) for q in Q]


def bezel(shape, x, y, z, r, m, w=2., c0=(0, 0)):
    t = np.linspace(0, 2 * math.pi, 96, endpoint=False); O = lambda s: [(x + ((shape(a)[0] - c0[0]) * s + c0[0]) * r, y + ((shape(a)[1] - c0[1]) * s + c0[1]) * r) for a in t]; plate('bezel', [soft(O(1 + w / r)), soft(O(.955))], z - r * .5, r * .5 + 1.6, m, .8, 3)
    for a in np.linspace(0, 2 * math.pi, 6, endpoint=False) + .5: p = shape(a); ball('claw', (x + p[0] * r * .97, y + p[1] * r * .97, z + 1.6), 1.25, m, seg=12)


def spark(p, x, y, z, s, home=None):
    """a small star of light on a stone"""
    global TAG; old = TAG; q = f's{len(SPARKS)}'; TAG = q; m = beam(q, '#fffaf0', 2.6); plate('spark', [[(x + r * math.sin(a), y + r * math.cos(a)) for j in range(16) for a, r in [(j * math.pi / 8, (s if j % 4 == 0 else s * .42 if j % 4 == 2 else s * .10))]]], z, .2, m, .02); SPARKS.append((q, m, (x, y), home, len(SPARKS) * 2.399)); TAG = old


def card(x, y, t, w=62, size=25, t2=None):
    global TAG; old = TAG; TAG = 'words'
    if t2: text(t, x, y + 11, -13, 22, PAPER, 'jost_600', .7, .10); text(t2, x, y - 11, -13, 26, PAPER, 'jost_600', .7, .10)
    else: text(t, x, y - .3, -13, size + (5 if len(t) < 6 else 2), PAPER, 'jost_600', .7, .10)
    TAG = old


def build():
    global AU, FOIL, PAPER, INK; AU = metal('gold', GOLDC, .12); aub = metal('goldb', GOLDC, .17); psh(aub).inputs['Emission Color'].default_value = hexc('#ffb84a'); psh(aub).inputs['Emission Strength'].default_value = .04; FOIL = metal('foil', (.97, .97, .97), .22); PAPER = metal('letters', GOLDC, .3); psh(PAPER).inputs['Emission Color'].default_value = hexc('#ffe2a6'); psh(PAPER).inputs['Emission Strength'].default_value = .55; psh(AU).inputs['Emission Color'].default_value = hexc('#ffb84a'); psh(AU).inputs['Emission Strength'].default_value = .07; INK = matte('ink', INKC, .5); wg = metal('white', (.94, .94, .95), .1)
    dia, ruby, saph, cit, eme = stone('dia', '#ffffff', 2.4, .10), stone('ruby', '#ff3355', 1.77, .06), stone('saph', '#4f86ff', 1.77, .06), stone('cit', '#ffd860', 1.8, .05), stone('eme', '#3fe08e', 1.7, .06)
    v = mat('velvet', VEL, .95, 0., Sheen_Weight=1., Sheen_Roughness=.35); psh(v).inputs['Sheen Tint'].default_value = hexc(('#8fe0bd', '#ff9fb8', '#a3b8ff', '#d8c0ff')[look]); noise(v, 170., 2., (1, 1, 1), .006, .35); global NAP
    c, q, w, a = node(v, 'TexCoord'), node(v, 'Mapping'), node(v, 'TexNoise'), node(v, 'MapRange'); q.inputs['Rotation'].default_value = (0, 0, .6); q.inputs['Scale'].default_value = (1., .32, 1.); link(v, c.outputs['Object'], q.inputs[0]); link(v, q.outputs[0], w.inputs['Vector']); w.inputs['Scale'].default_value = 2.6; w.inputs['Detail'].default_value = 3.; w.noise_dimensions = '4D'; NAP = w; a.inputs[1].default_value, a.inputs[2].default_value, a.inputs[3].default_value, a.inputs[4].default_value = .36, .64, .62, 1.55; link(v, w.outputs[0], a.inputs[0])
    x = node(v, 'VectorMath', operation='SCALE'); x.inputs[0].default_value = hexc(VEL)[:3]; link(v, a.outputs[0], x.inputs['Scale']); link(v, x.outputs[0], psh(v).inputs['Base Color'])
    # the box: soft beds between gold walls
    part('box'); B = lambda a, g: cell(a, 22.5, 113 + g, 229 - g, 7 + 2 * g, 12, 20)
    plate('floor', [disc(231)], -40, 6, v, .2)
    for a in range(0, 360, 45): c = np.array(B(a, 0)).mean(0); loft('bed', [(B(a, -1.), -36), (B(a, 0), -15), (B(a, 3), -12.6), (B(a, 7), -14), (B(a, 12), -19), (B(a, 18), -25), (B(a, 26), -28)], v, 0., 10, 0)
    plate('walls', [disc(233, n=240), disc(108, n=200)] + [B(a, -1.6) for a in range(0, 360, 45)], -14, 12, aub, 1.4, 4); lathe('rim', [(231, -4), (231, 1.5), (233, 4), (237, 4.6), (240, 2.6), (242, -10)], aub, 360, 25)
    B1 = [ball('bead', (*at(i * 2.25, 111.6)[:2], -1.6), 1.45, AU, seg=10) for i in range(160)] + [ball('bead', (*at(i * 1.6, 231.2)[:2], .6), 1.7, AU, seg=10) for i in range(225)]
    for i in range(8): x, y = at(i * 45 + 22.5, 221)[:2]; gem('wall', ROUND, x, y, 1.2, 4.6, dia, 12); bezel(ROUND, x, y, 1.2, 4.6, AU, 1.3)
    # the middle: dark mother of pearl, a gold rail
    part('dial'); pe = mat('pearl', '#1f6a70', .22, .35, Coat_Weight=1., Coat_Roughness=.03); picture(pe, 'pearl.png', 200); plate('pearl', [disc(97, n=200)], -12, 5, pe, .2); lathe('rail', [(97, -10), (97, -1.6), (98.2, -.4), (99.6, -.4), (100.4, -2.6), (105.6, -2.6), (106.4, -.4), (107.8, .4), (109, -.4)], AU, 300, 25)
    for i in range(12):
        x, y = at(i * 30, 87)[:2]
        if i % 3 == 0: gem('hour', ROUND, x, y, -3.6, 5., dia, 12); bezel(ROUND, x, y, -3.6, 5., AU, 1.2); spark('', x, y, 1., 13)
        else: P = lambda s, l: [shift([p], x, y, i * 30)[0] for p in [(-s, -l), (0, -l - 1), (s, -l), (s, l), (0, l + 1), (-s, l)]]; loft('bar', [(P(1.8, 5.5), -7.4), (P(1.8, 5.5), -5.6), (P(.5, 4.6), -4)], AU, 0., 1, 1)
    # 0 the sun brooch = weather
    part('sun'); x, y = 0, 187
    for i in range(16): a = i * 22.5; L = 29 if i % 2 == 0 else 22; w = 3.4 if i % 2 == 0 else 2.6; P = [shift([p], x, y, a)[0] for p in [(-w, 12), (w, 12), (w * .8, L * .72), (0, L), (-w * .8, L * .72)]]; Q = [shift([p], x, y, a)[0] for p in [(-.2, 13), (.2, 13), (.2, L * .7), (0, L - 2), (-.2, L * .7)]]; loft('ray', [(P, -16), (P, -12), (Q, -9.2)], AU, 0., 1, 1)
    gem('sun', ROUND, x, y, -7, 12.5, cit, 16); bezel(ROUND, x, y, -7, 12.5, AU, 2.2); spark('', x - 4, y + 5, 1, 22); card(0, 136, '21°')
    # 45 the ring = battery: twelve of sixteen seats are full
    part('ring'); x, y = 131, 136; tube('band', [(x + 23 * math.sin(t), y + 23 * math.cos(t), -14) for t in np.linspace(0, 2 * np.pi, 97)[:-1]], 4.6, AU, 16, True)
    for i in range(16):
        q = at(i * 22.5, 23)[:2]; ball('seat', (x + q[0], y + q[1], -10.6), 3.5, AU if i < 13 else metal('empty', (.25, .2, .14), .4) if i == 13 else bpy.data.materials['empty'], (1, 1, .4), seg=16)
        if i < 13: gem('st', ROUND, x + q[0], y + q[1], -8.6, 4.1, eme if i % 2 == 0 else dia, 10, foil=False)
        if i in (2, 9): spark('', x + q[0], y + q[1], -4, 15)
    card(113, 86, '78%', 60)
    # 90 the ruby heart = the heart
    part('heart'); x, y = 170, 18; gem('heart', HEARTS, x, y, -8, 25, ruby, 20, .55, .34, .6, c0=(0, .05)); bezel(HEARTS, x, y, -8, 25, AU, 2., (0, .05)); spark('', x - 11, y + 10, 1, 24); spark('', x + 9, y - 3, 1, 14); card(170, -35, '68')
    # 135 the locket = messages
    part('mail'); x, y = 124, -106; plate('body', [rr(56, 38, 5, x, y)], -20, 10, aub, 2., 4); [plate('flap', [[(x - 26, y + s * 17), (x + 26, y + s * 17), (x + 2, y + (-1.5 if s > 0 else -4)), (x - 2, y + (-1.5 if s > 0 else -4))]], -10.6, 2. if s > 0 else 1., AU, .6, 3) for s in (-1, 1)]; gem('seal', ROUND, x, y - 2, -7, 5.4, ruby, 12); bezel(ROUND, x, y - 2, -7, 5.4, AU, 1.3); spark('', x, y - 1, -2, 14); lathe('loop', [(4.5, -14), (4.5, -12), (3, -12), (3, -14)], AU, 32, xy=(x, y + 22)); card(118, -152, '2', 46)
    # 180 the shoe = steps
    part('shoe'); x, y = 0, -147; S_ = [(-27, -13), (-26, -16.5), (-8, -17), (2, -12), (12, -1), (19, 6), (21.5, 3), (22.5, -17), (25.5, -17), (27, 6), (27.5, 17), (25, 19), (21, 15), (12, 9), (2, -1), (-7, -6), (-17, -7), (-24, -9)]; S_ = [(x + a, y + b) for a, b in S_]; plate('shoe', [roundpoly(S_, 2.4)], -20, 8, AU, 1.8, 4)
    for q in np.linspace(0, 1, 7): a, b = np.interp(q, [0, .4, 1], [-20, 0, 22.5]), np.interp(q, [0, .4, 1], [-11.6, -7.6, 10.5]); gem('sh', ROUND, x + a, y + b, -11.4, 2.7 if q > .1 else 3.2, dia, 10, foil=False)
    gem('toe', ROUND, x - 11, y - 11.6, -10.6, 4.4, saph, 12, foil=False); spark('', x - 11, y - 11, -5, 13); spark('', x + 22, y + 10, -5, 12); card(0, -197, '6,432', 76)
    # 225 the drop earring = rain
    part('fix'); card(-118, -154, '10%', 60); part('ear'); x, y = -124, -76; gem('top', ROUND, x, y, -8, 5.6, dia, 12); bezel(ROUND, x, y, -8, 5.6, wg, 1.4); part('drop'); tube('hook', [(x, y - 6, -9), (x, y - 11, -9)], 1.1, wg, 8); gem('drop', PEAR, x, y - 33, -9, 19.5, saph, 20, .54, .34, .6); bezel(PEAR, x, y - 33, -9, 19.5, wg, 1.8); spark('', x - 5, y - 28, 0, 20, 'drop'); JIG['drop'] = (x, y - 6)
    # 270 the pearl moon with its cloud = the day
    part('moon0'); card(-170, -33, 'WED 17', 82, 22); part('moon'); pr = mat('sea', '#fff1ea', .12, 0., Coat_Weight=1., Coat_Roughness=.05, Subsurface_Weight=.2); psh(pr).inputs['Emission Color'].default_value = hexc('#ffe9e0'); psh(pr).inputs['Emission Strength'].default_value = .22; ball('moon', (-170, 20, -8), 20, pr, seg=64)
    part('cloud'); C_ = [(-183, 4, 9), (-171, 6, 11), (-157, 3, 9), (-148, -1, 6), (-192, -1, 6)]; X = np.linspace(-198, -142, 120); top = np.max([np.where(np.abs(X - a) < r, b + np.sqrt(np.maximum(r * r - (X - a) ** 2, 0)), -9) for a, b, r in C_], 0); ok = top > -5.5; plate('cloud', [[(a, b) for a, b in zip(X[ok], top[ok])] + [(X[ok][-1], -7), (X[ok][0], -7)]], 6, 5, aub, 1.6, 4); [gem('cd', ROUND, a, b, 12.2, r, dia, 10, foil=False) for a, b, r in ((-183, 3, 3), (-171, 5, 4), (-158, 2, 3))]; spark('', -171, 6, 15, 15)
    # 315 the key = what comes next
    part('fix2'); card(-112, 91, 'Lunch', 70, 20, '12:30'); part('key'); x, y = -140, 146; a = 52; T = lambda p: shift([p], x, y, a)[0]; lathe('bow', [(12.5, -16), (12.5, -12), (11.4, -10.4), (8.6, -10.4), (7.4, -12), (7.4, -16)], AU, 64, 25, T((0, -0))); gem('kd', ROUND, *T((0, 0)), -9, 6.4, eme, 12); bezel(ROUND, *T((0, 0)), -9, 6.4, AU, 1.2)
    tube('stem', [(*T((0, 12)), -13), (*T((0, 50)), -13)], 2.2, AU, 12); [plate('bit', [shift(rr(*q[2:], .8, q[0], q[1]), x, y, a)], -15, 4, AU, .7) for q in ((6, 47, 9, 4), (5, 40, 7, 4), (0, 15, 9, 3))]; spark('', *T((1, 2)), -2, 15)
    # the hands
    def hd(p, L, w, z, r, n0, tail):
        part(p); O = [(-w * .55, -tail), (-w, 0), (-w * .82, L * .8), (0, L), (w * .82, L * .8), (w, 0), (w * .55, -tail)]; plate('hand', [O], z, 2.6, wg, .7, 3)
        for i in range(n0): q = 11 + (L - 20) * i / (n0 - 1); gem('hd', ROUND, 0, q, z + 3.4, r * (1 - .25 * i / n0), dia, 10, foil=False)
        lathe('b', [(w + 3, z), (w + 3, z + 3), (w + 1.6, z + 4.2), (0, z + 4.2)], wg, 64)
    hd('hour', 56, 6.6, 1, 4.6, 6, 14); hd('min', 90, 5.4, 7, 3.7, 11, 18); part('hub'); gem('hub', ROUND, 0, 0, 13, 6, dia, 14); bezel(ROUND, 0, 0, 13, 6, AU, 1.6)
    part('sec'); gem('sec', ROUND, 0, 103, .6, 5.4, dia, 14, foil=True); bezel(ROUND, 0, 103, .6, 5.4, AU, 1.2); spark('sec', 0, 103, 5, 18, 'sec')
    studio(.9, 13., (1, .97, .93), 44); lamp(312, 24, (2.4, 2.4), 13., (1, .95, .86), see='matt'); lamp(130, 14, (9, 2), 1.6, (1, .9, .75), see='shine'); lamp(225, 16, (7, 2), 1.4, (1, .9, .75), see='shine')
    for a, e in ((20, 66), (75, 58), (140, 64), (215, 60), (265, 68), (310, 76)): lamp(a, e, (.55, .55), 26., (1, .97, .92), see='shine'); lamp(318, 58, (7, .35), 16., (1, .97, .9), see='shine'); lamp(150, 52, (7, .3), 9., (1, .95, .88), see='shine')


BIG = dict(sun=(0, 187, 1.16), ring=(131, 136, 1.18), heart=(170, 17, 1.2), mail=(124, -106, 1.14), shoe=(0, -147, 1.22), drop=(-124, -82, 1.07), moon=(-170, 16, 1.14), cloud=(-170, 14, 1.14), key=(-134, 144, 1.2))


def pose(n):
    NAP.inputs['W'].default_value = 1.7 + .55 * n.w
    move('hour', n.hour); move('min', n.minute); move('sec', n.tick * 6 + 6 * ease((n.f - .0) / .35) - 6 if n.i is not None else n.second); sa = n.tick * 6 + 6 * ease(n.f / .35) - 6 if n.i is not None else n.second
    dr = 15 * late(n, .16) + 1.2 * math.sin(n.t * 2.1); [move(p, dict(drop=dr, key=7 * late(n, .1), sun=9 * late(n, .05), ring=10 * late(n, .1)).get(p, 0.), 3.2 * late(n, .12) if p == 'moon' else 0., about=q[:2], k=q[2]) for p, q in BIG.items()]
    for q, m, (x, y), home, ph in SPARKS:
        v = max(0., math.cos(2.6 * n.w * 2.2 + ph + n.t * .35)) ** 14 * (.35 + .65 * min(1., abs(n.w) * 2)); r = math.hypot(x, y)
        if n.new > -.05: v = max(v, math.exp(-((n.new * 230 - r - 5) / 34) ** 2))
        if home == 'sec': v = max(v * 0, .45 + .4 * math.sin(n.t * 5.)); move(q, sa)
        elif home == 'drop': move(q, dr, about=JIG['drop'])
        else: c = min(BIG.values(), key=lambda c: math.hypot(c[0] - x, c[1] - y)); near = math.hypot(c[0] - x, c[1] - y) < 40; move(q, 0, (x - c[0]) * (c[2] - 1) * near, (y - c[1]) * (c[2] - 1) * near)
        fade(m, min(1., v)); [setattr(o, 'hide_render', v < .02) for o in of(q)]
