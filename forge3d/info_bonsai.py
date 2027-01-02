"""BONSAI: one old small tree in a grey bowl before a plaster wall, in morning light. It lives with the year (look 0 = June, 1 = April, 2 = November, 3 = January). The time stands as thin dark metal before the wall, the tree throws its true shadow there. Each minute one leaf falls."""
exec(open(os.path.join(HERE, 'info_w5kit.py'), encoding='utf8').read(), globals())
LEAN, SWING, GLOW, EXP = 6., 16., 0., .1
AZ, EL = 58., 36.
T = 30.                                                                             # the table and the bowl lean so far to the eye
WALL = ('#e6dccb', '#e7d9d2', '#e4d6bf', '#dfe2e4')[look]
GREEN = [['#2f5a24', '#3d6f2b', '#4f8534', '#264a20', '#6a9a3e'], ['#f3b9c6', '#f8d3da', '#fbe6e8', '#eaa0b3', '#f6c6d0'], ['#b3261a', '#cc3a1c', '#dd5a22', '#8e1a18', '#e0802c'], ['#8a7a62', '#8a7a62', '#8a7a62', '#8a7a62', '#8a7a62']][look]
TRUNK = [(84, -106, 74, 21), (71, -84, 76, 15.5), (56, -52, 80, 13), (62, -20, 82, 11.5), (88, 8, 82, 10), (100, 38, 80, 8.6), (88, 68, 78, 7), (74, 94, 77, 5.4), (82, 124, 78, 3)]
#       middle x, y, z    half w, h, d    joint at the trunk (0 .. 1)
PADS = [(8, -16, 96, 41, 20, 32, .30), (160, -10, 90, 47, 21, 34, .36), (34, 40, 70, 43, 22, 30, .52), (158, 44, 76, 46, 22, 32, .55), (100, 20, 124, 33, 17, 22, .46), (40, 92, 84, 37, 20, 28, .74), (134, 92, 86, 41, 21, 30, .70), (88, 64, 112, 34, 18, 22, .66), (82, 128, 80, 46, 29, 34, 1.)]
PADS = [(x, y + 13, *q) for x, y, *q in PADS]
UP = 13.
TRUNK = [(x, y + UP, z, r) for x, y, z, r in TRUNK]
LOBES = [((0, 1., .2), (48, .8, .17), (-48, .8, .17)), tuple((a, .62, .26) for a in (0, 72, 144, 216, 288)), ((0, 1., .18), (48, .85, .15), (-48, .85, .15)), ((0, 1., .2),)][look]
JOINT = {}


def lean(o, x, y, z): bpy.context.view_layer.update(); o.matrix_world = Matrix.Translation(Vector((x, y, z)) * U) @ Matrix.Rotation(math.radians(-(90 - T)), 4, 'X') @ o.matrix_world; return o
def ground(y, k=-105.): return (k - y) / math.tan(math.radians(T))                 # how far the table stands out at the height y


def tree():
    bark = mat('bark', '#6b5a48', .85); c, n1, r = node(bark, 'TexCoord'), node(bark, 'TexNoise'), node(bark, 'ValToRGB'); q = node(bark, 'Mapping'); q.inputs['Scale'].default_value = (9, 3.2, 6); link(bark, c.outputs['Object'], q.inputs[0]); link(bark, q.outputs[0], n1.inputs['Vector']); n1.inputs['Scale'].default_value, n1.inputs['Detail'].default_value = 2.2, 9.; e = r.color_ramp.elements; e[0].position, e[1].position, e[0].color, e[1].color = .36, .66, hexc('#33271d'), hexc('#a08c74'); link(bark, n1.outputs[0], r.inputs[0]); link(bark, r.outputs[0], psh(bark).inputs['Base Color']); bump(bark, n1.outputs[0], .05, .9)
    L = line(TRUNK, 90); g = np.random.default_rng(3); t = np.linspace(0, 1, 90); L[:, 3] *= 1 + .05 * np.sin(t * 31) + .04 * np.sin(t * 57 + 1); tube('trunk', L[:, :3], L[:, 3], bark, 40)
    for a, k in ((-172, 1.1), (-140, .8), (-100, 1.), (-55, .9), (-12, 1.15), (28, .7)):      # roots
        x, y, z = TRUNK[0][:3]; ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a)); tube('root', line([(x + 7 * ca, y + 10, z, 9 * k), (x + 20 * ca, y - 1 + 3 * sa, z + 3 - 8 * sa, 6.5 * k), (x + 36 * ca * k, y - 4 + 6 * sa, z + 1 - 16 * sa, 2.5)], 16)[:, :3], np.linspace(9, 2.2, 16) * k, bark, 16)
    leaf = painted('leaf', .5, .32, 0., .12); snow = painted('snow', .7, 0., 0., 0., .3)
    for i, (x, y, z, w, h, d, j) in enumerate(PADS):
        part(f'p{i}'); s = L[min(89, int(j * 89))]; JOINT[i] = s[:3]; side = np.sign(x - s[0]) or 1.; b = np.array([x, y - h * .45, z]); m = (s[:3] + b) / 2 + (0, 5, 4); R = line([(*s[:3], s[3] * .62), (*m, s[3] * .45), (*b, 1.9), (x + side * w * .5, y - h * .25, z, .8)], 30); i > 7 or tube('branch', R[:, :3], R[:, 3], bark, 12)
        g = np.random.default_rng(50 + i); TW = []
        for q in range(14):                                                           # twigs
            p = R[g.integers(13, 30), :3]; a = g.uniform(0, 6.28); e = np.array([x + w * .8 * math.cos(a) * g.uniform(.5, 1), y + h * g.uniform(-.1, .75), z + d * .8 * math.sin(a)]); k = (p + e) / 2 + g.normal(size=3) * 3; Q = line([(*p, 1.1), (*k, .8), (*e, .35)], 9); tube('twig', Q[:, :3], Q[:, 3], bark, 6); TW.append(Q)
            for _ in range(3): p = Q[g.integers(3, 8), :3]; e = p + g.normal(size=3) * (10, 5, 7) + (0, 5, 0); tube('twig', line([(*p, .5), (*((p + e) / 2 + (0, -1, 0)), .4), (*e, .25)], 5)[:, :3], .36, bark, 5); TW.append(line([(*p, .5), (*((p + e) / 2), .4), (*e, .25)], 5))
        if look == 3:                                                                  # snow lies on the branches
            A = np.concatenate([R[4:]] + TW); A = A[g.random(len(A)) < .8]; V = []; F = []; u, v = np.meshgrid(np.linspace(0, 2 * np.pi, 10, endpoint=False), np.linspace(0, np.pi, 6)); B = np.stack([np.sin(v) * np.cos(u), np.cos(v), np.sin(v) * np.sin(u)], -1).reshape(-1, 3); fi, fj = np.meshgrid(np.arange(5), np.arange(10), indexing='ij'); f = np.stack([fi * 10 + fj, (fi + 1) * 10 + fj, (fi + 1) * 10 + (fj + 1) % 10, fi * 10 + (fj + 1) % 10], -1).reshape(-1, 4)
            for o, p in enumerate(A): r = (1.5 + p[3] * .75) * g.uniform(.8, 1.3); V.append(B * (r * 1.35, r * .75, r) + p[:3] + (0, p[3] * .8 + .5, 0)); F.append(f + o * 60)
            V = np.concatenate(V); cmesh('snow', V, np.concatenate(F), np.broadcast_to(rgb('#f2f6fb'), V.shape), snow, 0); continue
        N = int((1500 if look != 1 else 950) * w * h / 720); sub = np.column_stack([g.uniform(-.72, .72, 9), g.uniform(-.25, .3, 9), g.uniform(-.6, .6, 9)]); sub[0] = 0, .15, 0; rad = g.uniform(.42, .66, 9); rad[0] = .6
        k = g.integers(0, 9, N); v = unit(g.normal(size=(N, 3))); v[:, 1] = np.where(v[:, 1] < -.25, -v[:, 1] * .6, v[:, 1]); rr_ = g.uniform(.72, 1.06, N)[:, None]; off = sub[k] + v * rad[k][:, None] * rr_; P = np.array([x, y, z]) + off * (w, h * 1.1, d)
        up = unit(v * (1, 1, 1) + (0, .55, .75) + g.normal(size=(N, 3)) * .35); D = unit(v * (1, .2, 1) + (0, -.55, .25) + g.normal(size=(N, 3)) * .6); Cc = np.array([rgb(q) for q in GREEN]); C = Cc[g.choice(5, N, p=[.3, .3, .17, .15, .08])] * (.45 + .85 * np.clip(off[:, 1:2] * .7 + .5, 0, 1)) * g.uniform(.85, 1.15, N)[:, None]
        leaves('leaves', P, up, D, g.uniform(5.6, 8.6, N) * (1, .95, 1.05, 1)[look], C, leaf, LOBES)
    part(''); return leaf


def build():
    az, el = (AZ, EL); wall = mat('wall', WALL, .88); noise(wall, 2.2, 8., (1, 1.6, 1), .05, .42); noise_ = None
    plate('wall', [rr(900, 900, 2)], -6, 6, wall, .1)
    tab = wood('table', '#c39a6b', '#e3c397', 0, .8, .25); o = plate('table', [rr(900, 560, 4, 0, -262)], -12, 12, tab, 1.5); lean(o, 0, -105, 0)
    stone = mat('stone', '#7f8481', .5, 0., Coat_Weight=.25, Coat_Roughness=.35); grain(stone, 46, .5, .012); bx, by, bz = 78, -139, ground(-139)
    o = lathe('bowl', [(0, 6), (70, 6), (76, 8), (84, 20), (89, 36), (93, 38), (94, 41), (92.5, 43), (87, 43), (84.5, 40), (82, 34), (0, 34)], stone, 200, 50); o.scale = (.92, .5, 1); bpy.context.view_layer.update(); lean(o, bx, by, bz)
    for sx in (-50, 50): o = plate('foot', [rr(26, 30, 4, sx, 0)], 0, 8, stone, 1.); lean(o, bx, by, bz)
    g = np.random.default_rng(9); N = 15000; r = np.sqrt(g.random(N)); a = g.uniform(0, 6.283, N); wv = wave(4, 6, 1, 4); hz = 35 + 13 * (1 - r ** 2) + 2.6 * wv(r * np.cos(a) * 3) + 2. * wv(r * np.sin(a) * 4 + 2); P = np.column_stack([77.3 * r * np.cos(a), 84 * .5 * r * np.sin(a), hz]); ct, st = math.cos(math.radians(90 - T)), math.sin(math.radians(90 - T)); M = np.array([[1, 0, 0], [0, ct, st], [0, -st, ct]]); nm = np.column_stack([r * np.cos(a) * .35, r * np.sin(a) * .5, np.ones(N)]); W = lambda q: q @ M.T
    mossc = np.array([rgb(q) for q in (['#4c6b22', '#67852c', '#809c3a', '#3a5520'] if look != 3 else ['#eef3f9', '#f7fafd', '#e3eaf3', '#dfe8f2'])]); moss = painted('moss', .8, .2); patch = .8 + .35 * wv(P[:, 0] * .06) * wv(P[:, 1] * .1 + 3); leaves('moss', W(P) + (bx, by, bz), W(nm + g.normal(size=(N, 3)) * .5), W(g.normal(size=(N, 3)) + (0, 0, .7)), g.uniform(2.4, 4., N), mossc[g.integers(0, 4, N)] * patch[:, None].clip(.55, 1.25), moss, ((0, 1., .33),))
    q = [84 * np.sin(np.radians(0)), 0]; o = lathe('soil', [(0, 46), (30, 44), (60, 39), (84, 33)], matte('soil', '#39451f' if look != 3 else '#e8eef5', .9), 90); o.scale = (.92, .5, 1); bpy.context.view_layer.update(); lean(o, bx, by, bz)
    leaf = tree()
    # the time: thin dark metal before the wall
    dark = mat('dark', '#2a2622', .42, .85); F = 'marcellus_400'; zt = 7
    def bold(t, x, y, w): [put(t, x + dx, y + dy, 102, zt, dark, F, 1.6, .35, wide=w) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))]      # four times a hair beside itself = a stronger figure (a grown outline breaks the 9)
    for s, x, y in (('1', -166, 90), ('0', -104, 90), ('0', -161, -30)): bold(s, x, y, .76)
    for v in '89': part('t' + v); bold(v, -79, -30, .80)
    part('')
    # clay tags on the table
    clay = mat('clay', '#3c3f3e', .62); grain(clay, 60, .35, .008); cream = matte('cream', '#f4ead6', .6)
    for s, t, x, y, w, a in (('sun', '21°', -102, -129, 60, 0), ('heart', '68', -39, -129, 58, 0), ('steps', '6,432', -86, -167, 92, 0), ('battery', '78%', 2, -167, 74, 0)):
        z = ground(y - 16) + 8; plate('tag', [shift(rr(w, 31, 7), x, y, a)], z, 7, clay, 2.); i = 19; r = math.radians(-a); wd = wide_of(t, 16); u0 = -(i + 4 + wd) / 2; X = lambda u: (x + u * math.cos(r), y + u * math.sin(r)); p = X(u0 + i / 2); sign(s, p[0], p[1], z + 6.7, i, cream, .7, .1, a); p = X(u0 + i + 4 + wd / 2); put(t, p[0], p[1], 16, z + 6.8, cream, 'jost_600', .25, .08, a)
    # the paper strip that hangs from the low branch
    part('strip'); paper = matte('paper', '#fbf4e4', .8); grain(paper, 90, .2); plate('strip', [rr(58, 52, 1.5, 176, -50)], 96, .9, paper, .3); ink = matte('ink', '#2b2420', .7); put('WED', 176, -39, 13.5, 97, ink, 'jost_600', .1, .03); put('17', 176, -59.5, 20, 97, ink, 'jost_600', .1, .03); tube('thread', [(176, -27, 97), (176, -18, 97), (174, -4, 95)], .6, matte('thread', '#b0402c', .8), 6); tube('knot', [(173, -31, 97.4), (176, -27, 97.6), (179, -31, 97.4)], .8, matte('thread2', '#b0402c', .8), 6)
    # the leaf of the last minute, and the one that falls now
    def one(p, P, N, D, s, dark_=1.): part(p); leaves('leaf', [P], [N], [D], s, [rgb(GREEN[2]) * dark_ if look != 3 else rgb('#f4f8fd')], leaf, LOBES)
    nt = (0, math.cos(math.radians(T)), math.sin(math.radians(T)))
    for x, y, a, s in ((66, -182, 20, 13), (182, -138, 140, 12)): one('', (x, y, ground(y) + 1.5), nt, (math.cos(a), -.3, math.sin(a)), s)
    one('fall', (0, 0, 0), (.2, .5, 1), (.3, -1, 0), 17); one('tremble', (-20, -20, 124), (0, .5, 1), (-.5, -1, .1), 11.5)
    part('')
    # morning sun, a soft bright room
    sun(az, el, (3.6, 3.5, 3.7, 2.9)[look], ((1, .92, .78), (1, .94, .86), (1, .87, .68), (.93, .96, 1))[look], 2.2); sky(('#8f8a80', '#94888a', '#8c7f6c', '#7f8894')[look], '#eef1f4', .55); lamp(300, 50, (8, 8), .5, (.9, .95, 1), see='matt')


def pose(n):
    for i, (x, y, z, *_) in enumerate(PADS): a = 1.5 * late(n, .05 + .035 * (i % 4)) * (.5 + z / 110) * (-1 if y < JOINT[i][1] else 1) + .3 * math.sin(n.t * 1.15 + i * 1.3); move(f'p{i}', a, x=1.5 * late(n, .08) * z / 90, about=JOINT[i])
    move('strip', -5 * late(n, .22) + 1.1 * math.sin(n.t * 1.7), x=1.2 * late(n, .1), about=(174, -4, 95)); move('tremble', 24 * spring(n.f, 4.5, 5), about=(-20, -20, 124), tip=10 * spring(n.f, 3, 5))
    k = ease((n.new + .15) / .5); move('t8', z=-14 * k, show=k < 1); move('t9', z=-14 * (1 - k), show=k > 0)
    q = min(1., max(0., (n.new - .02) / 2.5)); s = math.sin(q * 9) * (1 - q); y0, y1 = 33, -105; y = y0 + (y1 - y0) * q; move('fall', 40 + 300 * q + 40 * s, x=mix(28, 34, q) + 26 * s, y=y, z=mix(118, 112, q), tip=55 * math.sin(q * 11) * (1 - q), toward=60, show=n.new > 0)
