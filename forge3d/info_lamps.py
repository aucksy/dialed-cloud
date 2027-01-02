"""TWELVE LAMPS: a dark stone courtyard on a festive evening, from above. Twelve clay oil lamps in a circle; as many burn as the hour. In the middle a wide bronze bowl of water with a few petals; the time lies on the water in gold. The facts are engraved in the rim. Each second one flame bends as if somebody walks by; at the new minute a petal falls and rings run over the water; the wrist makes all flames and shadows lean."""
exec(open(os.path.join(HERE, 'info_w4kit.py'), encoding='utf8').read(), globals())
LEAN, SWING, GLOW, EXP = 6., 0., .45, .1
STONE, AIR, BRONZE, WATER, PETAL = [('#565a68', ('#2c3a68', '#6f86c4'), (.50, .29, .15), '#0a1c26', ('#f28a12', '#d6265a')), ('#7a6652', ('#3a3050', '#9a86b0'), (.74, .74, .76), '#101a30', ('#fff4e0', '#e0668a')), ('#3e4a44', ('#1c3a3c', '#5f9a90'), (.62, .42, .16), '#0c2018', ('#f4c21a', '#ffffff')), ('#6b4a44', ('#3c2450', '#a070a8'), (.40, .22, .16), '#1a1026', ('#e23a2a', '#f6a31c'))][look]
R0, RIM0, RIM1, LZ = 207., 129., 177., 15.
TOP = 17.
FACTS = [(0, None, 'WED 17'), (45, 'sun', '21°'), (90, 'heart', '68'), (135, 'battery', '78%'), (180, 'steps', '6,432'), (225, 'drop', '10%'), (270, 'mail', '2'), (315, 'event', '12:30')]
FX, FY = 8., 88.                                                                        # where the petal falls


def tear(d=0., k=1., n=96): th = np.linspace(0, 2 * np.pi, n, endpoint=False); r = (17.5 * (1 + .50 * np.exp(-((np.angle(np.exp(1j * (th - np.pi / 2)))) / .30) ** 2)) - d) * k; return [(a * math.cos(t), a * math.sin(t) - 2.5) for a, t in zip(r, th)]


def turnto(o, a, r, z=0.):
    """a thing made round 0,0 that looks along +y: at the angle a on the circle r, looking at the middle"""
    o.data.transform(Matrix.Translation(Vector((*at(a, r)[:2], z)) * U) @ Matrix.Rotation(math.radians(180 - a), 4, 'Z')); return o


def flower(x, y, z, r, m, g, n=4):
    for k in range(n):
        q = 1 - k / n; c = max(6, int(17 * q)); V, F = [], []
        for i in range(c):
            a = i * 360 / c + k * 11 + g.uniform(-5, 5); L = r * q * g.uniform(.9, 1.08); w = 360 / c * .62; h = z + 1.2 * k
            for rr_, ww, dz in ((.12, .5, 0), (.6, 1., 1.1), (.94, .95, 1.5), (1., .5, .9)): V += [(x + at(a - w * ww, L * rr_)[0], y + at(a - w * ww, L * rr_)[1], h + dz * (1 + .5 * k)), (x + at(a + w * ww, L * rr_)[0], y + at(a + w * ww, L * rr_)[1], h + dz * (1 + .5 * k) + .3)]
            b = i * 8; F += [(b + j, b + j + 2, b + j + 3, b + j + 1) for j in (0, 2, 4)]
        mesh('flower', V, F, m, 0)


def petal(n, x, y, z, r, a, m, cup=2.2):
    u, v = np.meshgrid(np.linspace(-1, 1, 15), np.linspace(-1, 1, 15), indexing='ij'); X, Y = u * np.sqrt(1 - v * v / 2), v * np.sqrt(1 - u * u / 2); w = .78 + .22 * Y; X = X * w; h = cup * (X * X * 1.3 + .7 * Y * Y) + .25 * np.sin(6 * X + 2 * Y); A = math.radians(-a); V = np.stack([x + r * (X * math.cos(A) - Y * math.sin(A)), y + r * (X * math.sin(A) + Y * math.cos(A)), z + h], -1).reshape(-1, 3); i, j = np.meshgrid(np.arange(14), np.arange(14), indexing='ij'); return mesh(n, V, np.stack([i * 15 + j, (i + 1) * 15 + j, (i + 1) * 15 + j + 1, i * 15 + j + 1], -1).reshape(-1, 4), m, 0)


def build():
    global WV, WO, WM, WR, LIT, GLOWM; g = np.random.default_rng(12)
    # the floor: twelve large slabs, one to each lamp
    n = 620; X, Y = net(n, 500); R, A = np.hypot(X, Y), np.degrees(np.arctan2(X, Y)); w = 1.1 * fog(n, 6, 3, 20, 2.); j1 = np.abs(((A + w * .5) % 30) - 15) * np.pi / 180 * R; Z = .8 * fog(n, 2, 2, 14, 2.2) + .30 * fog(n, 3, 20, 120, 1.) + .9 * fog(n, 19, 1, 3, 2.) ; Z = Z - 3.6 * (1 - soft(j1, .5, 2.2)); s = mat('stone', STONE, .62, 0., Coat_Weight=.12, Coat_Roughness=.4); C = rgb(STONE) * (1 + .13 * fog(n, 41, 3, 90, 1.5) + .05 * fog(n, 42, 60, None, .5))[..., None] * (.45 + .55 * soft(j1, .3, 2.))[..., None]; i, _ = lay(s, paint('stone', np.clip(C, 0, 1)), 500); link(s, i.outputs[0], psh(s).inputs['Base Color']); noise(s, 34., 9., (1, 1, 1), .010, .5); part('floor'); land('floor', Z, 500, s, R > 120)
    # white powder: a small drawing between the lamps, a row of dots round the bowl
    po = matte('powder', '#f6f1ea', 1.); part('powder'); wob = lambda P: [(x + g.normal() * .16, y + g.normal() * .16, 1.3) for x, y in P]
    for k in range(12):
        a = 15 + 30 * k; c = lambda da, r: at(a + da, r)[:2]
        for s_ in (-1, 1): t = np.linspace(0, 1, 30); tube('line', wob([c(s_ * (.4 + 5.6 * math.sin(math.pi * q) ** .8 * (1 - .35 * q)), 191 + 33 * q) for q in t]), [1.15 + .25 * math.sin(9 * q) for q in t], po, 8)
        for r, q in ((199, 1.9), (207, 2.3), (215, 1.9)): ball('dot', (*c(0, r), 1.2), q, po, (1, 1, .6), seg=14)
    for k in range(96): ball('dot', (*at(k * 3.75, 183.5)[:2], 1.2), 1.25, po, (1, 1, .6), seg=10)
    # the bowl
    br = mat('bronze', BRONZE, .30, 1.); noise(br, 16., 4., (1, 1, 1), .012, .35); edge = metal('edge', (.80, .50, .24), .2); part('bowl'); lathe('bowl', [(150, -4), (168, 4), (176.5, 13), (177.6, 15.6), (176.6, 17.6), (174, 18.3), (171.6, 17.6), (170.6, TOP)], edge, 360, 40); lathe('rim', [(170.6, TOP), (136, TOP)], br, 360, 40); lathe('lip', [(136, TOP), (134.8, 18), (132.5, 18.4), (130, 17.4), (129, 14), (127, 5), (110, -5), (0, -8)], edge, 360, 40)
    gold = metal('gold', (1., .78, .38), .24); psh(gold).inputs['Emission Color'].default_value = hexc('#ffc659'); psh(gold).inputs['Emission Strength'].default_value = .62; line = matte('cut', '#1d0f08', .8); mid = 153.3
    for a, sg, t in FACTS:
        low = 95 < a < 265
        if a in (90, 270): x, y, _ = at(a, mid); O = [[(x + p, y + q) for p, q in o] for o in fact(sg, t, 0, 0, 0, None, 28, 17)]
        else: O = bent(fact(sg, t, 0, 0, 0, None, 27, 19, 'barlowsemicondensed_700', 5, row=True), a, mid, low)
        plate('fact', O, TOP - .3, 1., gold, .25, 2)
    for a in range(0, 360, 45): b = a + 22.5; x, y, _ = at(b, mid); plate('dot', [disc(2.2, x, y, 24)], TOP - .3, 1., gold, .4)
    # the water: real rings run over it
    wm = mat('water', WATER, .04, 0., IOR=1.33, Coat_Weight=.5, Coat_Roughness=.02); q = 700; x, y = net(q, 264); r, a = np.hypot(x, y), np.degrees(np.arctan2(x, y)) % 360; E = np.zeros((q, q, 3)); w = fog(q, 15, 4, 30, 1.8)
    for k in range(1, 11): d = np.abs(np.angle(np.exp(1j * np.radians(a - 30 * k + 1.6 * w)))) * r; E += (np.exp(-(d / (4.5 + .05 * (130 - r).clip(0))) ** 2) * soft(r, 76, 127) ** 1.6 * (.7 + .3 * np.sin(r / 2.1 + 3 * w)))[..., None] * np.array([1., .52, .16])
    i, _ = lay(wm, paint('shine', np.clip(E, 0, 1)), 264); link(wm, i.outputs[0], psh(wm).inputs['Emission Color']); psh(wm).inputs['Emission Strength'].default_value = .8; WM = wm; part('water'); rr1, aa = np.linspace(0, 129.5, 150), np.linspace(0, 2 * np.pi, 260, endpoint=False); WV = np.stack([np.outer(rr1, np.sin(aa)), np.outer(rr1, np.cos(aa)), np.full((150, 260), 11.)], -1).reshape(-1, 3); i, j = np.meshgrid(np.arange(149), np.arange(260), indexing='ij'); j2 = (j + 1) % 260; WO = mesh('water', WV, np.stack([i * 260 + j, (i + 1) * 260 + j, (i + 1) * 260 + j2, i * 260 + j2], -1).reshape(-1, 4)[:, ::-1], wm, 0); WR = np.hypot(WV[:, 0] - FX, WV[:, 1] - FY)
    # the time
    tm = mat('time', '#ffcf7a', .28, .6); psh(tm).inputs['Emission Color'].default_value = hexc('#ffc862'); psh(tm).inputs['Emission Strength'].default_value = 1.05; GLOWM = tm
    F = 'bigshouldersdisplay_800'; whole = glyphs('10:08', 0, 0, 100, F); P = np.array([q for o in whole for q in o]); lo, hi = P.min(0), P.max(0); K, Kx = 95 / (hi[1] - lo[1]), 221 / (hi[0] - lo[0]); print('time stretched', Kx / K)
    for p, t in (('same', '10:0'), ('old', '8'), ('new', '9')): O = glyphs(t, 0, 0, 100, F, 'LEFT' if p == 'same' else 'RIGHT'); xs = [q[0] for o in O for q in o]; s_ = -110.5 - min(xs) * Kx if p == 'same' else 110.5 - max(xs) * Kx; part(p); plate('time', [[(a * Kx + s_, (b - (lo[1] + hi[1]) / 2) * K) for a, b in o] for o in O], 11.2, 1.5, tm, .5, 3)
    # petals
    mg, rose = matte('marigold', PETAL[0], .6, .4), matte('rose', PETAL[1], .5, .4); part('petals'); flower(-38, 84, 11.4, 12.5, mg, g); flower(44, -88, 11.4, 12.5, mg, g); flower(61, -80, 11.4, 8, mg, g, 3); petal('petal', -60, 76, 11.6, 8, 40, rose); petal('petal', -14, -84, 11.6, 8.5, 110, rose); petal('petal', -30, -92, 11.6, 7, 200, rose); petal('petal', 66, 70, 11.6, 7.5, 330, rose); part('falls'); petal('petal', 0, 0, 0, 8.5, 20, rose)
    # the lamps
    clay = [mat(f'clay{k}', c, .72, 0.) for k, c in enumerate(('#a8552e', '#b4603a', '#9a4a28'))]; [noise(c, 40., 4., (1, 1, 1), .006, .4) for c in clay]; oil = mat('oil', '#5a2a08', .05, 0., Coat_Weight=1.); wick = matte('wick', '#e9dcc0', .9); burnt = matte('burnt', '#1a100a', .9); LIT = []
    for k in range(12):
        a = 30 * (k + 1); part('lamps'); o = loft('lamp', [(tear(7), 0), (tear(5.5), .6), (tear(1.5), 5.5), (tear(0), 9.6), (tear(.3), 10.8), (tear(1.2), 11.3), (tear(2.6), 10.9), (tear(3.6), 9.4), (tear(5.), 6.4)], clay[k % 3], 0, 4, 60); turnto(o, a, R0); turnto(plate('oil', [tear(3.9)], 7.4, 1.2, oil, .1, 1), a, R0); turnto(tube('wick', [(0, 2, 8.9), (0, 12, 9.4), (0, 19, 10.6), (0, 22.5, 13.4)], [1.1, 1.2, 1.3, 1.1], wick, 8), a, R0); turnto(ball('burnt', (0, 22.4, 13.2), 1.55, burnt, seg=12), a, R0)
        if k > 9: continue
        h = np.linspace(0, 1, 26); w = np.sin(np.pi * h ** .62) ** .9 * (1 - .35 * h); part(f'flame{k}'); m1, _ = veil(f'outer{k}', (1., .36, .04), k=.5); m1.node_tree.nodes['Emission'].inputs[1].default_value = 5.; m2 = light(f'inner{k}', (1., .74, .34), 9.); m3 = light(f'lamp{k}', (1., .50, .17), 300.); LIT.append((m1, m2, m3)); O = [lathe('outer', [(4.1 * b, 24 * c) for b, c in zip(w, h)], m1, 28, 0), lathe('inner', [(2.3 * b, 1.5 + 16 * c) for b, c in zip(w, h)], m2, 24, 0)]; no_shadow(*O); part(f'ball{k}'); b = ball('ball', (0, 0, 11), 3., m3, seg=12); b.visible_camera = b.visible_glossy = False
    part(''); sky(*AIR, .62); lamp(330, 50, (5, 5), .9, (.62, .74, 1.)); lamp(325, 60, (5, 2), 2.2, (.8, .88, 1.), see='shine')


def pose(n):
    T = n.t; w = late(n, .12); q = n.f; walker = (n.tick * 1 % 10)
    for k in range(10):
        a = 30 * (k + 1); x, y, _ = at(a, R0 - 22.6); f = .5 * math.sin(T * 11 + k * 2.3) + .3 * math.sin(T * 17.3 + k * 1.1) + .2 * math.sin(T * 6.1 + k); gust = math.exp(-((q - .35) / .2) ** 2) * (k == walker) + .5 * math.exp(-((q - .2) / .2) ** 2) * (k == (walker - 1) % 10); u = np.array([math.sin(math.radians(a + 180)), math.cos(math.radians(a + 180))]) * (.62 + .05 * f); v = np.array([math.cos(math.radians(a)), -math.sin(math.radians(a))]) * (.10 * f + .75 * gust); d = u + v + np.array([.95 * w, .12 * abs(w)]); L = math.hypot(*d); tip = math.degrees(math.atan(L * 1.25)); to = math.degrees(math.atan2(d[0], d[1]))
        size = 1 + .07 * f - .16 * gust
        for p in ('flame', 'ball'): move(f'{p}{k}', x=x, y=y, z=13.6, k=(1, 1, size) if p == 'flame' else 1., tip=tip, toward=to)
        m1, m2, m3 = LIT[k]; shine(m3, 300 * (1 + .09 * f - .25 * gust)); shine(m2, 9 * (1 + .06 * f))
    # the new minute: a petal comes down, the rings take the new figure with them
    fall = 0.; z = 0
    if n.i is None: move('falls', show=False); move('old', z=0); move('new', show=False); wave = np.zeros(len(WR))
    else:
        c = min(1, max(0, (T - 58.3) / 1.6)); move('falls', a=260 * (1 - c) ** 1.3, x=FX + 30 * math.sin((1 - c) * 5) * (1 - c), y=FY + 26 * (1 - c), z=11.7 + 150 * (1 - c) ** 1.4, tip=50 * math.sin((1 - c) * 9) * (1 - c), toward=70, show=T > 58.3); s = T - 59.9; wave = np.zeros(len(WR))
        for b in (0, .32, .68): r = WR - 105 * (s - b); wave += (1.5 - b) * np.exp(-(r / 9) ** 2) * np.cos(r / 4.2) * (math.exp(-1.0 * (s - b)) if s > b else 0)
        g = ease((n.new + .05) / .45); move('old', z=-4 * g, show=g < .99); move('new', z=-4 * (1 - g), show=g > .01); shine(GLOWM, 1.05 + .9 * math.exp(-((n.new - .25) / .3) ** 2))
    V = WV.copy(); V[:, 2] += wave + .12 * np.sin(V[:, 0] / 9 + T * 1.7) * np.sin(V[:, 1] / 11 - T * 1.3) - .010 * w * V[:, 0]; WO.data.vertices.foreach_set('co', (V * U).astype(np.float32).ravel()); WO.data.update()
