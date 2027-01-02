"""GOING UP: the lift of a small grand hotel. Ivory lacquer, fine brass, the hour on the left door and the minutes on the right one, twelve floors on a half round dial. At the new minute the doors open for two seconds, and each time there is another small surprise behind them."""
exec(compile(open(os.path.join(HERE, 'info_w2kit.py'), encoding='utf8').read(), 'info_w2kit.py', 'exec'), globals())
LEAN, SWING, GLOW, EXP = 7., 26., .16, .30
W = {}; DW, Y0, Y1 = 138., -140., 68.; OPEN = ('dog', 'balloons', 'snow', 'garden', 'sunrise')
which = lambda t: int((36480 + t) / 60 + .5) % 60 % 5                                 # the surprise of the minute that is near; 10:09 = the dog? see SHIFT
SHIFT = 1


def trees(k, N=14000): leaf, bark = leafmat('leaf', .25), mat('bark', '#2a1e16', .9); return tree(f't{k}', leaf, bark, 'round', N, (.014, .038, .014), (.10, .18, .045), k)
def lawn(k, x, y, y1, h=(3, 7), c=(.075, .15, .032), end=4000): g = np.random.default_rng(5); X, Y = g.uniform(-x, x, k), y + (y1 - y) * g.random(k) ** 1.5; mesh('lawn', [(-4 * x, y - 40, -.5), (4 * x, y - 40, -.5), (4 * x, end, -.5), (-4 * x, end, -.5)], [(0, 1, 2, 3)], matte('lawn', '#3f5f24', .9), 0); blades('grass', X, Y, 0 * X, g.uniform(*h, k), 1., np.array([c]) * g.uniform(.6, 1.45, (k, 1)), leafmat('grass', .35))


def dog():
    """a good dog with a straw hat sits by the sea in the last warm light and looks at you"""
    lawn(26000, 260, 120, 520, end=540); mesh('sea', [(-6000, 560, -14), (6000, 560, -14), (6000, 30000, -14), (-6000, 30000, -14)], [(0, 1, 2, 3)], (lambda m: (noise(m, 1.6, 3., (.35, 2.4, 1), .03, .4), m)[1])(mat('sea', '#1f86ad', .4, 0., Specular_IOR_Level=.25)), 0)
    fur = lambda n, c: (lambda m: (noise(m, 38, 4., (1, 1, .35), .01, .45), m)[1])(mat(n, c, .62, 0., Sheen_Weight=.35)); f, f2, cr = fur('coat', '#b8692c'), fur('ears', '#7a3d18'), fur('cream', '#f3dfbf'); dk = gloss('nose', '#17100d', .08); y = 250; A, B = [], []
    b = lambda p, r, s=(1, 1, 1), m=f, G=A: G.append(ball('d', p, r, m, s, None, 64))
    V = [(0, 0), (20, 0), (27, 7), (28.5, 18), (27, 32), (23.5, 48), (20, 62), (17.5, 74), (16, 84), (14, 93), (0, 98)]; a = np.linspace(0, 2 * np.pi, 96, endpoint=False); q = np.interp(np.linspace(0, 10, 70), range(11), [v[0] for v in V]); h = np.interp(np.linspace(0, 10, 70), range(11), [v[1] for v in V]); k = np.ones(9) / 9; q, h = [np.concatenate([e[:4], np.convolve(e, k, 'valid'), e[-4:]]) for e in (q, h)]
    P = np.stack([np.outer(q, np.cos(a)), y + np.outer(q, np.sin(a)) - .06 * h[:, None] + 4, np.repeat(h[:, None], 96, 1)], -1).reshape(-1, 3); i, j = np.meshgrid(np.arange(69), np.arange(96), indexing='ij'); j2 = (j + 1) % 96; A.append(mesh('body', P, np.stack([i * 96 + j, i * 96 + j2, (i + 1) * 96 + j2, (i + 1) * 96 + j], -1).reshape(-1, 4), f, 0))
    b((0, y - 14, 58), 15, (.86, .62, 1.55), cr)                                # the chest
    for s in (-1, 1):
        A.append(tube('leg', [(s * 10.5, y - 15, 58), (s * 11.5, y - 20, 34), (s * 11.5, y - 22, 6)], [8.5, 7, 6.2], f, 24)); b((s * 11.5, y - 26, 4.5), 8, (1, 1.3, .68), cr); b((s * 25, y - 3, 15), 18, (.85, 1.1, .98)); b((s * 28, y - 21, 4), 8, (1, 1.45, .62), cr)
    A.append(tube('tail', [(18 + 34 * q, y + 14 - 6 * q, 6 + 40 * q ** 1.7) for q in np.linspace(0, 1, 24)], [5.5 * (1 - .55 * q) for q in np.linspace(0, 1, 24)], f, 20)); b((52, y + 8, 46), 3.6, m=cr)
    A.append(tube('collar', [(17.6 * math.cos(t), y - 1 + 16.6 * math.sin(t), 84 + 2 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 60, endpoint=False)], 2.5, gloss('collar', '#d2321f'), 12, True)); b((0, y - 20, 78), 3.6, m=metal('tag', (.95, .74, .36), .2))
    b((0, y - 6, 109), 22, (1.04, .98, .94), G=B); b((0, y - 26, 101), 12.5, (1.1, 1.05, .78), cr, B); b((0, y - 24, 113), 7, (.55, .6, 1.5), cr, B); b((0, y - 39, 105.5), 4.4, (1.3, .8, .9), dk, B); b((0, y - 33.5, 93), 5.2, (.82, .7, 1.15), gloss('tongue', '#e8707a', .2), B)
    for s in (-1, 1): b((s * 9.2, y - 25.4, 113.5), 4., (.95, .7, 1.1), dk, B); b((s * 9.2 - 1.3, y - 28.1, 115.2), 1.05, m=light('spark', '#ffffff', 2.), G=B); b((s * 23.5, y - 6, 103), 13, (.46, .72, 1.45), f2, B); B.append(tube('lip', [(0, y - 39.5, 101.5), (s * 2.5, y - 38.6, 98), (s * 7.5, y - 35.5, 97.6)], .55, dk, 8))
    st = mat('straw', '#ecc878', .6); noise(st, 60, 3., (1, 1, 5), .006, .5)
    for n, p, m in (('hat', [(0, 21), (12, 20.4), (16, 18.5), (17.6, 14), (18.6, 3), (20, 1.2), (30, .2), (35, 1.2), (35.4, .4), (34, -.6), (20, -.8), (0, -.8)], st), ('band', [(18.8, 2), (19.5, 2.2), (19., 7.6), (18.3, 7.8)], matte('band', '#d2321f', .6))): o = lathe(n, p, m, 120); o.matrix_world = Matrix.Translation(Vector((2, y - 3, 123)) * U) @ Matrix.Rotation(math.radians(7), 4, 'Y') @ Matrix.Rotation(math.radians(-9), 4, 'X') @ o.matrix_world; B.append(o)
    R = lambda z, t, l: Matrix.Translation(Vector((0, y, z)) * U) @ Matrix.Rotation(math.radians(t), 4, 'Z') @ Matrix.Rotation(math.radians(l), 4, 'Y') @ Matrix.Translation(Vector((0, -y, -z)) * U)
    for o in A: o.matrix_world = R(0, 30, 0) @ o.matrix_world
    for o in B: o.matrix_world = R(92, 10, -7) @ o.matrix_world
    heaven('#ffd6a0', '#ffb892', '#7f9ed0', 1.15, (0., .12, .55)); sun(212, 24, 5., (1, .80, .56), 1.2)


def balloons():
    """a room full of balloons"""
    g = np.random.default_rng(11); wall = matte('wall', '#f2c9b8', .8); P = [(-330, 560, 0), (330, 560, 0), (330, 560, 400), (-330, 560, 400)]; mesh('back', P, [(0, 1, 2, 3)], wall, 0); mesh('side', [(-330, 0, 0), (-330, 560, 0), (-330, 560, 400), (-330, 0, 400), (330, 0, 0), (330, 560, 0), (330, 560, 400), (330, 0, 400)], [(0, 1, 2, 3), (4, 7, 6, 5)], wall, 0); mesh('floor', [(-400, 0, 0), (400, 0, 0), (400, 560, 0), (-400, 560, 0)], [(0, 1, 2, 3)], wood('fl', '#8a5a34', '#c99461', 90, .5), 0)
    C = [gloss(f'b{i}', c, .06) for i, c in enumerate(('#e8402c', '#f5b32e', '#2f86c9', '#f27fa0', '#3fae8c', '#fff2de'))]; L = [(-95, 300, 120, 34), (-28, 340, 168, 37), (52, 300, 130, 36), (118, 350, 175, 35), (-150, 380, 190, 36), (6, 270, 82, 31), (-64, 420, 70, 33), (88, 420, 75, 34), (-140, 290, 45, 32), (150, 300, 78, 33), (30, 440, 210, 36), (-90, 440, 232, 34), (100, 250, 32, 27), (-20, 470, 130, 35)]
    for i, (x, y, z, r) in enumerate(L):
        a = np.linspace(0, np.pi, 40); R = r * np.sin(a); h = -r * np.cos(a) * np.where(a < np.pi / 2, 1.35, 1.02); R[0] = .6; m = C[i % 6]; o = lathe('bal', [(R[k], h[k] + z) for k in range(40)], m, 64, 0, (x, y)); lathe('knot', [(.6, z - r * 1.34), (2.6, z - r * 1.43), (0, z - r * 1.43)], m, 20, 30, (x, y)); tube('string', [(x + 5 * math.sin(q * 5 + i), y, z - r * 1.4 - q * 90) for q in np.linspace(0, 1, 30)], .35, matte('s', '#ffffff'), 5)
    sky('#e8e2da', '#ffffff', .9); sun(222, 42, 3.6, (1, .9, .74), 1.5)


def snow():
    """a small street in the snow, lamps are on"""
    g = np.random.default_rng(3); sn = matte('snow', '#e8eef8', .7, .2); X, Y = np.meshgrid(np.linspace(-400, 400, 160), np.linspace(40, 1400, 200), indexing='ij'); Z = 1.5 * np.sin(X / 17 + np.sin(Y / 60)) + 10 * np.clip((abs(X) - 52) / 40, 0, 1) ** 2; land('ground', X, Y, Z, np.ones((*X.shape, 3)) * np.array([.80, .84, .92]), painted('ground', .7)); lit = light('lit', '#ffb257', 5.); walls = [matte(f'w{i}', c, .9) for i, c in enumerate(('#a8563f', '#c9a877', '#5f7f8c', '#b9ab98', '#7f4a52'))]; fr = matte('fr', '#f3ece0', .7)
    for s in (-1, 1):
        y = 190.
        for i in range(6):
            w, h = g.uniform(95, 130), g.uniform(105, 150); x = s * 92; x2 = s * 260; m = walls[(i * 2 + (s > 0)) % 5]; facet('h', [(x, y, 0), (x, y + w, 0), (x, y + w, h), (x, y, h), (x2, y, 0), (x2, y + w, 0), (x2, y + w, h), (x2, y, h), (x, y + w / 2, h + 46), (x2, y + w / 2, h + 46)], [(0, 1, 2, 3), (0, 3, 7, 4), (1, 5, 6, 2), (3, 2, 8, 8)], m, 1); mesh('roof', [(x - s * 9, y - 5, h - 5), (x - s * 9, y + w / 2, h + 52), (x - s * 9, y + w + 5, h - 5), (x2, y - 5, h - 5), (x2, y + w / 2, h + 52), (x2, y + w + 5, h - 5)], [(0, 1, 4, 3), (1, 2, 5, 4)], sn, 1)
            for r in range(3):
                for c in range(3):
                    a, b = y + w * (c + .5) / 3, 22 + r * (h - 24) / 3; mesh('f', [(x - s * .6, a - 10, b - 2), (x - s * .6, a + 10, b - 2), (x - s * .6, a + 10, b + 23), (x - s * .6, a - 10, b + 23)], [(0, 1, 2, 3)], fr, 1); mesh('l', [(x - s * 1.2, a - 8, b), (x - s * 1.2, a + 8, b), (x - s * 1.2, a + 8, b + 21), (x - s * 1.2, a - 8, b + 21)], [(0, 1, 2, 3)], lit if g.random() < .62 else mat('dk', '#1c2a40', .15), 1)
            y += w + 2
    for s, y in ((-1, 210), (1, 330), (-1, 470), (1, 640)): d = mat('iron', '#15181c', .4); tube('post', [(s * 56, y, 0), (s * 56, y, 92)], 1.7, d, 10); ball('lamp', (s * 56, y, 99), 7.5, light('bulb', '#ffcf86', 16.)); lathe('cap', [(0, 110), (9, 106), (9, 104.5), (0, 105)], sn, 30, 30, (s * 56, y)); p = bpy.data.lights.new('p', 'POINT'); p.energy, p.color, p.shadow_soft_size = 9, (1, .66, .32), .08; o = bpy.data.objects.new('p', p); o.location = (s * .5, y * U, .98); col.objects.link(o)
    k = 420; P = np.column_stack([g.uniform(-170, 170, k), g.uniform(90, 560, k), g.uniform(0, 260, k)]); leaves('flakes', P, 1.3, np.ones((k, 3)) * .95, leafmat('fl', .5)); heaven('#8fa6cf', '#5f7fb8', '#223a70', .8, (0., .2, .7))


def garden():
    """a formal garden in the morning"""
    lawn(20000, 240, 110, 900, (2, 4.5)); g = np.random.default_rng(4); gr = grain(matte('path', '#dcc6a0', .9), 40, .5, .01); mesh('path', [(-34, 20, .8), (34, 20, .8), (34, 760, .8), (-34, 760, .8)], [(0, 1, 2, 3)], gr, 0); leaf = leafmat('hedge', .2); N = 42000
    for s in (-1, 1):
        for y in (170, 300, 430, 560): P = g.uniform(-1, 1, (N // 8, 3)); a = np.argmax(abs(P) + g.uniform(0, .2, P.shape), 1); P[np.arange(len(P)), a] = np.sign(P[np.arange(len(P)), a]) * g.uniform(.9, 1, len(P)); P = P * (11, 46, 12) + (s * 50, y, 12); leaves('hedge', P, 1.7, np.array([.035, .085, .022]) * (.5 + .8 * np.clip(P[:, 2:3] / 24, 0, 1)) * g.uniform(.7, 1.4, (len(P), 1)), leaf)
        for y in (235, 365, 495):
            d = g.normal(size=(5200, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); P = d * g.uniform(21, 23.5, (5200, 1)) + (s * 50, y, 62); leaves('ball', P, 1.6, np.array([.05, .115, .028]) * (.45 + .6 * (d[:, 2:3] * .5 + .5)) * g.uniform(.7, 1.4, (5200, 1)), leaf); tube('tr', [(s * 50, y, 0), (s * 50, y, 45)], 2, mat('tr', '#4a3524', .9), 8); lathe('pot', [(0, 0), (9, 0), (12, 16), (13.5, 16.5), (13.5, 19), (0, 19)], gloss('pot', '#c96a43', .3), 48, 30, (s * 50, y))
        k = 900; P = np.column_stack([s * g.uniform(72, 190, k), g.uniform(150, 620, k), g.uniform(4, 15, k)]); c = np.array([[.80, .10, .12], [.85, .55, .60], [.9, .88, .8], [.85, .5, .05]])[g.integers(0, 4, k)]; leaves('fl', P, 2.9, c, leafmat('fl', .4))
    wh = matte('stone', '#efe8da', .6); lathe('basin', [(0, 2), (48, 2), (52, 8), (52, 18), (56, 20), (56, 23), (49, 23), (48, 18), (0, 18)], wh, 96, 30, (0, 690)); lathe('foot', [(7, 18), (5, 40), (8, 52), (26, 60), (28, 64), (5, 62), (3, 84), (0, 88)], wh, 64, 30, (0, 690)); T = trees(21); plant(T, [(x, y, 0, s, a) for x, y, s, a in ((-230, 900, 2.1, 0), (-90, 1000, 2., 2), (70, 1020, 2.2, 4), (220, 900, 2., 1), (-330, 760, 2., 3), (330, 740, 2.1, 5))])
    heaven('#e6f0f2', '#a9d2ea', '#3f8ccc', .95, (0., .15, .6)); sun(236, 34, 4.4, (1, .90, .70), 1.)


def sunrise():
    """the sea at the first minute of the day"""
    m = mat('sea', '#0b3350', .06); noise(m, 1.3, 4., (.30, 2.2, 1), .03, .55); mesh('sea', [(-9000, 40, 0), (9000, 40, 0), (9000, 40000, 0), (-9000, 40000, 0)], [(0, 1, 2, 3)], m, 0); ball('sun', (250, 9000, 430), 470, light('s', '#ffdf9a', 7.)); g = np.random.default_rng(6); rock = mat('rock', '#3a2c30', .8); noise(rock, 9, 5., (1, 1, 1), .06, .8)
    for x, y, r, h in ((-560, 1500, 170, 1.6), (-760, 1750, 220, 2.1), (-400, 1420, 90, .9)): ball('rock', (x, y, -20), r, rock, (1, 1, h))
    w = matte('sail', '#fff3e2', .7); h = gloss('hull', '#f4f0e8'); facet('sail', [(62, 620, 9), (62, 620, 84), (100, 622, 10)], [(0, 1, 2, 2)], w, 0); facet('jib', [(59, 620, 9), (59, 620, 74), (36, 618, 8)], [(0, 1, 2, 2)], w, 0); tube('hull', [(36, 620, 4), (60, 620, 2.6), (96, 620, 4)], [1.2, 5, 3], h, 12); tube('mast', [(60.5, 620, 2), (60.5, 620, 88)], .6, h, 6)
    heaven('#ffb066', '#ef8f86', '#3b5fa4', 1., (0., .13, .5)); sun(3, 4, 3., (1, .55, .28), 1.)


def door(s):
    """one door, s = -1 left, 1 right: its own half of a fan, of the colon, of the frame"""
    x0, x1 = (-DW, -.5) if s < 0 else (.5, DW); iv, br = W['iv'], W['br']; plate('door', [rr(x1 - x0, Y1 - Y0 + 8, 1.5, (x0 + x1) / 2, (Y0 + Y1) / 2)], -34, 14, iv, 1.1, 4); z = -19.8; mx = s * (DW / 2)
    def wire(P, r=.95, close=False): tube('wire', [(*p, z) for p in P], r, br, 8, close)
    def frame(d, k, r=.95): w, a, b = DW / 2 - d, Y0 + d + 2, Y1 - d - 1; c = [(-w, a + k), (-w + k, a + k), (-w + k, a), (w - k, a), (w - k, a + k), (w, a + k), (w, b - k), (w - k, b - k), (w - k, b), (-w + k, b), (-w + k, b - k), (-w, b - k)]; Q = [(mx + p[0], p[1]) for p in c]; [wire([Q[i], Q[(i + 1) % 12]], r) for i in range(12)]; [ball('k', (*q, z), r, br, seg=10) for q in Q]
    frame(4.5, 9)
    for a in (8, 24, 40, 56, 72): q = math.radians(a) * s; wire([(r * math.sin(q) + s * .5, -124 + r * math.cos(q)) for r in (10, 32 if (a // 16) % 2 == 0 else 26)], 1.)
    wire([(s * .8 + 10 * math.sin(s * t), -124 + 10 * math.cos(t)) for t in np.linspace(0.02, math.pi / 2, 20)], 1.1)
    for y in (-4, -52): plate('dot', [[(s * .6 + s * 7.6 * math.sin(t), y + 7.6 * math.cos(t)) for t in np.linspace(0, math.pi, 30)][::s]], -20, 3.4, br, .9, 4); plate('doti', [[(s * .6 + s * 5.4 * math.sin(t), y + 5.4 * math.cos(t)) for t in np.linspace(0, math.pi, 30)][::s]], -17.4, 1.2, W['dk'], .4)


def figure(t, x):
    """a raised figure: a brass body, a dark enamel face"""
    for c, dx in zip(t, (-29, 29)): text(c, x + dx * (1 if x > 0 else 1) + (3 if x > 0 else -3), -28, -18.5, 156, W['br'], 'bebas_400', 2.6, .8, 0.); text(c, x + dx + (3 if x > 0 else -3), -28, -15.2, 156, W['dk'], 'bebas_400', .9, .3, -1.5)


def build():
    want = sorted({(which(36. if q[0] in 'sw' else 60. if q[0] == 'f' else float(q[1:])) + SHIFT) % 5 for q in SHOTS}); W['cards'] = {}; fv = 2 * math.degrees(math.atan(145 / 330))
    for i in want: n = OPEN[i]; bake(f'lift_{n}.png', 1160, 880, 64, globals()[n], (0, 0, 62 if n != 'balloons' else 110), fv, .42 if n != 'balloons' else .5, False, .25 if n not in ('snow',) else .5)
    part(''); W['iv'] = iv = gloss('ivory', '#efe5d0', .09); psh(iv).inputs['Coat Weight'].default_value = .7; W['br'] = br = metal('brass', (.90, .66, .32), .17); W['dk'] = gloss('dark', '#0e2e29', .06); wall = gloss('wall', '#e9dcc2', .14); psh(wall).inputs['Coat Weight'].default_value = .5; bb = brushed('bb', BRASS, .24); ink = matte('ink', '#1d1a14', .5); mar = mat('marble', '#efe5d0', .25, 0., Coat_Weight=.8, Coat_Roughness=.05); picture(mar, 'lift_marble.png')
    for i in want: part(f'open{i}'); m, o = bare(f'o{i}'); im_, _ = image(m, f'lift_{OPEN[i]}.png', 306, 232, 0, (Y0 + Y1) / 2, -70); W['cards'][i] = shown(m, o, im_.outputs[0]); card('view', 306, 232, 0, (Y0 + Y1) / 2, -70, m)
    part('dark'); card('dark', 306, 232, 0, -36, -66, light('glow', '#ffd9a0', 1.))
    for s, p in ((-1, 'L'), (1, 'R')): part(p); door(s)
    part('L'); figure('10', -DW / 2)
    for v, t in (('old', '08'), ('new', '09')): part('R' + v); figure(t, DW / 2)
    part(''); hole = rr(2 * DW, Y1 - Y0, .5, 0, (Y0 + Y1) / 2); plate('wall', [disc(250, n=300), hole], -14, 14, wall, .8)
    for d, z, h, m in ((0, 0, 7, bb), (5, 0, 4.5, iv), (10.5, 0, 2.2, bb)):           # the frame steps back in three
        w = (5, 5.5, 1.6)[(0, 5, 10.5).index(d)]; a = d + w; plate('fr', [[(-DW - a, Y0 - 1), (-DW - a, Y1 + a), (DW + a, Y1 + a), (DW + a, Y0 - 1), (DW + d, Y0 - 1), (DW + d, Y1 + d), (-DW - d, Y1 + d), (-DW - d, Y0 - 1)]], -8 if d == 0 else 0, h + (8 if d == 0 else 0), m, .8, 4)
    # the half round dial of the floors
    cx, cy = 0, 90; half = lambda r, r0=None, e=6: [(r * math.sin(math.radians(a)), cy + r * math.cos(math.radians(a))) for a in np.linspace(-90, 90, 120)] + ([(r0 * math.sin(math.radians(a)), cy + r0 * math.cos(math.radians(a))) for a in np.linspace(90, -90, 120)] if r0 else [(r, cy - e), (-r, cy - e)])
    plate('dplate', [half(127)], 0, 7, bb, 1.4, 4); plate('dface', [half(121.5, None, 2)], 6, 2, iv, .6); plate('ring', [half(95, 93.4)], 7.6, 1.2, br, .4); plate('fanb', [half(56, None, 2)], 7.6, 1.2, br, .5)
    for i in range(12): a0, a1 = -90 + i * 15 + 1.1, -90 + (i + 1) * 15 - 1.1; plate('ray', [[(r * math.sin(math.radians(a)), cy + r * math.cos(math.radians(a))) for a, r in ((a0, 16), (a0, 53.5), ((a0 + a1) / 2, 54), (a1, 53.5), (a1, 16))]], 8.4, 2.4, iv, 1., 4)
    W['bulb'] = []
    for i in range(12): a = -82.5 + 15 * i; x, y, _ = at(a, 76); text(str(i + 1), x, cy + y, 8, 25, ink, 'jost_600', .5, .1); x, y, _ = at(a, 108); lathe('sock', [(0, 9), (5.6, 9), (6, 10.4), (5, 11), (0, 11)], br, 40, xy=(x, cy + y)); b = gloss(f'bulb{i}', '#f4e2bd', .05); psh(b).inputs['Emission Color'].default_value = hexc('#ff8410'); W['bulb'].append(b); ball('bulb', (x, cy + y, 11), 3.9, b, seg=24)
    part('arrow'); rd = gloss('red', '#c5301f', .06); plate('arrow', [[(-1.7, cy - 16), (1.7, cy - 16), (1.2, cy + 50), (5.6, cy + 50), (0, cy + 64), (-5.6, cy + 50), (-1.2, cy + 50)]], 14, 2., rd, .7, 4); part(''); lathe('hub', [(0, 21), (4, 20.6), (7, 18.5), (8.5, 15), (11, 13), (11.6, 11), (11.6, 8)], br, 96, xy=(cx, cy))
    # the buttons
    F_ = 'barlowsemicondensed_700'; W['btn'] = {}
    for k, (s, t, x, y) in dict(steps=('steps', '6432', -189, 16), heart=('heart', '68', -189, -66), battery=('battery', '78%', 189, 16), temp=('sun', '21°', 189, -66)).items(): lathe('bz', [(25.8, 1), (26.4, 7), (28, 8.4), (30.4, 8), (32.4, 5), (33, 0)], br, 128, xy=(x, y)); part('b_' + k); b = gloss(f'btn_{k}', '#f8efdc', .06); psh(b).inputs['Emission Color'].default_value = hexc('#ffb04a'); psh(b).inputs['Emission Strength'].default_value = 0.; W['btn'][k] = b; lathe('cap', [(0, 9.4), (14, 9.2), (22, 8.4), (24.6, 6.8), (25.2, 4), (25.2, 0)], b, 128, 0, (x, y)); sign(s, x, y + 12, 9.1, 19, ink if s != 'heart' else rd, .5, .1); text(t, x, y - 6.5, 9.3, 25.5 if k == 'steps' else 29, ink, F_, .4, .05); part('')
    # the foot: threshold, marble, two plates
    board = lambda w, h, y, z, t, m, r=2., b=1.: plate('bd', [rr(w, h, r, 0, y)], z, t, m, b, 4); board(310, 9, Y0 - 5, 0, 12, bb, 1.5, 1.2); [board(300, .8, Y0 - 5 + q, 11.6, .8, ink, .3, .1) for q in (-2, 0, 2)]; board(520, 120, Y0 - 71, 0, 5, mar, 1, 1.); board(520, 1.6, Y0 - 13.5, 4.6, 1.4, br, .5, .5)
    board(188, 35, -174, 5, 3.4, br, 7, 1.2); board(181, 28, -174, 7.4, 1.6, W['dk'], 5, .5); text('WED 17 JUN', 0, -174.5, 9, 29, matte('let', '#ffe9b8', .5), F_, .5, .1); board(146, 30, -210, 5, 3., br, 6, 1.1); board(140, 24, -210, 7., 1.5, iv, 4, .5); text('Lunch 12:30', 0, -210.5, 8.5, 25, ink, F_, .4, .05)
    studio(1.08, 17., (1, .95, .87), 46)


def pose(n):
    w, new = n.w, n.new; near = ((n.t + 30) % 60) - 30                                           # seconds from the nearest full minute
    o = ease((near + 2.3) / .9) * (1 - ease((near - 1.0) / .9)); gap = 127 * o + (1 - o) * (10 * max(0, abs(w)) ** 1.4 + .0); move('L', x=-gap); ok = near >= 0 if abs(near) < 5 else False; nw = n.t >= 60; move('Rold', x=gap, show=not nw); move('Rnew', x=gap, show=nw); move('R', x=gap)
    i0 = (which(n.t) + SHIFT) % 5
    for i, e in W['cards'].items(): move(f'open{i}', show=i == i0); e.inputs[1].default_value = 1.
    move('dark', show=False); h = n.h % 12; move('arrow', a=-82.5 + 15 * (h - 1) + .5 * math.sin(n.t * 19) * (.35 + math.exp(-6 * n.f)) + 9 * spring(near + 2.4, 2.4, 2.) * (near > -2.4), about=(0, 90)); k = (n.s / 5) % 12
    for i, b in enumerate(W['bulb']): d = (i - k + 6) % 12 - 6; psh(b).inputs['Emission Strength'].default_value = .03 + 1.5 * max(math.exp(-(d + .0) ** 2 / .35) , o * (.5 + .5 * math.sin(n.t * 12 + i)) * .8)
    for q, b in W['btn'].items(): psh(b).inputs['Emission Strength'].default_value = (.10 + .40 * n.pulse) if q == 'heart' else .75 * o * (q == 'steps')
    for q in W['btn']: move('b_' + q, z=-2.6 * o if q == 'steps' else -.9 * n.pulse * (q == 'heart'))
