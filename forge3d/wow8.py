# wow8.py: the third round (30 Dec 2026): themes of today, each as one true thing in natural light, calm and pale. wow.py reads this file, so all its tools are here.


FILM = bool(os.environ.get('FILM')); FT = float(os.environ.get('FILM') or 0); FW = 2 * math.pi * FT; FB = .5 - .5 * math.cos(FW)      # wowf.sh: the place in a looping film, 0..1; FB goes there and back with soft ends. The still picture is FT = 0
def about(objs, p, turn=0., to=None):
    """film: turn made parts clockwise round the point p, and carry that point to the place `to`"""
    for o in objs: o.matrix_basis = Matrix.Translation(Vector(to or p) * U) @ Matrix.Rotation(-math.radians(turn), 4, 'Z') @ Matrix.Translation(Vector(p) * -U) @ o.matrix_basis
def new(was): return [o for o in bpy.data.objects if o not in was]
def circ(r, n=240, x=0, y=0, a0=0): return [(x + r * math.sin(b), y + r * math.cos(b)) for b in np.linspace(0, 2 * math.pi, n, endpoint=False) + math.radians(a0)]
def put(o, x, y, turn=0.): o.location.x, o.location.y = x * U, y * U; o.rotation_euler.z = -math.radians(turn); return o


def wheel(x, y, r, n, z, th, m, arms=5, hub=7., rim=6., turn=0., bev=.5, s=5.):
    """a real gear: round teeth, a rim, arms, a hub with a hole"""
    p = 2 * math.pi / n; h = min(r * p * .36, 5); P = []
    for i in range(n): P += [((r + dr) * math.sin((i + f) * p), (r + dr) * math.cos((i + f) * p)) for f, dr in ((-.27, -h), (-.23, -.2 * h), (-.13, .8 * h), (0, h), (.13, .8 * h), (.23, -.2 * h), (.27, -h))]
    H = [circ(hub * .42, 40)]; r1, r2 = r - h - rim, hub + 1.5
    for i in range(arms):
        f = lambda q: (s / 2 + (.8 if q < r2 + 3 else 0)) / q; b0, b1 = 2 * math.pi * i / arms, 2 * math.pi * (i + 1) / arms; e = lambda q, b: (q * math.sin(b), q * math.cos(b)); H.append(soft([e(r1, b) for b in np.linspace(b0 + f(r1), b1 - f(r1), 26)] + [e(r2, b) for b in np.linspace(b1 - f(r2), b0 + f(r2), 10)], 2.2, 6))
    return put(plate('wheel', [P] + H, z, th / 2, bev, m, 3), x, y, turn)


def screw(x, y, z, r, m, a=30, dark=None):
    b = math.radians(a); w = r * .13; lathe('screw', [(0, z), (r * .84, z), (r, z - r * .16), (r, z - r * .9)], m, 48, 20, xy=(x, y)); d = np.array([math.sin(b), math.cos(b)]) * r * .84; e = np.array([d[1], -d[0]]) / r / .84 * w; mesh('slot', [(x + s * d[0] + t * e[0], y + s * d[1] + t * e[1], z + .06) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(3, 2, 1, 0)], dark or mat('slot', '#050506', .6), 0)


def jewel(x, y, z, r, go, red):
    """a ruby in a gold cup"""
    lathe('cup', [(r * .98, z - 3), (r * .98, z + .3), (r * 1.12, z + .9), (r * 1.34, z + .9), (r * 1.48, z + .2), (r * 1.48, z - 4)], go, 72, 25, xy=(x, y)); lathe('ruby', [(0, z - .5), (r * .22, z - .5), (r * .30, z + .1), (r * .72, z + .5), (r * .98, z - .3)], red, 64, 0, xy=(x, y)); lathe('pin', [(0, z + .35), (r * .15, z + .25), (r * .2, z - 1)], mat('pin', STEEL, .1, 1.), 24, 0, xy=(x, y))


def pane(R, z, h, ior=1.5):
    """the clean front glass: you see only what it mirrors"""
    g = bpy.data.materials.new('pane'); g.use_nodes = True; S, L = g.node_tree.nodes, g.node_tree.links; S.clear(); a, t, x, o = (S.new('ShaderNode' + s) for s in ('BsdfGlossy', 'BsdfTransparent', 'MixShader', 'OutputMaterial')); a.inputs['Roughness'].default_value = 0.; fr = S.new('ShaderNodeFresnel'); fr.inputs[0].default_value = ior; L.new(fr.outputs[0], x.inputs[0]); L.new(t.outputs[0], x.inputs[1]); L.new(a.outputs[0], x.inputs[2]); L.new(x.outputs[0], o.inputs[0]); q = np.linspace(0, 1, 60); o = lathe('pane', [(R * k, z + h * math.sqrt(max(1 - (k * .985) ** 2, 0))) for k in q], g, 256, 0); o.visible_shadow = False; globals()['GLASS'] = True; return o


def shine(n, c, k): return mat(n, '#000000', .5, 0., Emission_Color=c, Emission_Strength=k)
def picture(n, f, k, R, z, h=240., seg=256):
    """a picture that gives its own light"""
    m = mat(n, '#000000', 1., 0., Specular_IOR_Level=0.); paint(m, f, h, to='Emission Color'); psh(m).inputs['Emission Strength'].default_value = k; return lathe(n, [(0, z), (R, z)], m, seg, 0)


# ---------- 1 the open machine ----------
def openwork():
    gm = mat('ground', '#fbf8f2', .55, 0., Specular_IOR_Level=.3); noise(gm, 120, 3, dist=.003, k=.35); lathe('ground', [(0, -46), (206, -46)], gm, 256, 0)
    br = satin('bridge', (.93, .93, .94), 520.); go, st, ro = (mat(k, c, .22, 1.) for k, c in (('go', (1., .70, .33)), ('st', (.80, .82, .86)), ('ro', (.98, .58, .40)))); [turned(m, .7, .003, .3) for m in (go, st, ro)]; pol_ = mat('pol', STEEL, .07, 1.); blue = mat('blue', (.04, .13, .62), .16, 1., Coat_Weight=.4); red = mat('ruby', '#c00a34', .04, 0., Coat_Weight=1., Emission_Color='#ff1040', Emission_Strength=.16)
    # a ring of six wheels that turn one another
    C = [at(i * 60, 117)[:2] for i in range(6)]
    for i, (x, y) in enumerate(C):
        big = i % 2 == 0; r = 71 if big else 46; n = 71 if big else 46; i != 3 and wheel(x, y, r - 1.5, n, -34, 4, [go, st, ro, st, go, st][i] if big else st, 6 if big else 5, 9 if big else 7, 7 if big else 5, turn=i * 7.3 + (0 if big else 180 / n))
        if i == 3: continue
        if big: wheel(x, y, 24, 22, -28, 5, st if i != 2 else go, 4, 5, 4, turn=9 * i, s=3.4); wheel(x, y, 9.5, 12, -20, 8, pol_, 0, 5, 3)
        else: wheel(x, y, 29, 40, -27, 3, go, 4, 5, 3.6, turn=11 * i, s=3.); wheel(x, y, 8, 11, -22, 8, pol_, 0, 4, 3)
        tube('arbor', [(x, y, -46), (x, y, -9)], [2.2, 1.6], pol_, 20)
    # the spring house at 12: a drum with its spring
    x, y = C[0]; lathe('drum', [(41, -28), (41, -19), (42.5, -17.6), (46, -17.6), (47.5, -19), (47.5, -30)], go, 200, 25, xy=(x, y)); t = np.linspace(0, 1, 900); rr = 12 + 28 * t ** .9; b = t * 2 * math.pi * 9; tube('spring', np.stack([x + rr * np.sin(b), y + rr * np.cos(b), np.full(900, -22.)], 1), .85, blue, 8); lathe('core', [(0, -17), (9, -17), (11, -19), (11, -30)], pol_, 60, 25, xy=(x, y)); screw(x, y, -15.4, 6.4, blue, 40)
    # the balance at 6: it swings; a fine blue hair spring
    x, y = C[3]; put(plate('balance', [circ(50), circ(43.5)] , -25, 2.6, .9, go, 4), x, y); [put(plate('arm', [soft([(-2.6, -44), (2.6, -44), (3.6, 0), (2.6, 44), (-2.6, 44), (-3.6, 0)], 1)], -24.6, 1.6, .5, go, 3), x, y, a) for a in (28, 118)]; [lathe('weight', [(0, -16.5), (2.2, -16.7), (3., -17.5), (3., -22)], st, 32, 25, xy=(x + 46.8 * math.sin(math.radians(a)), y + 46.8 * math.cos(math.radians(a)))) for a in range(0, 360, 30)]
    t = np.linspace(0, 1, 1100); rr = 6 + 27 * t; b = t * 2 * math.pi * 12; tube('hair', np.stack([x + rr * np.sin(b), y + rr * np.cos(b), np.full(1100, -14.5)], 1), .42, mat('hair', (.10, .22, .85), .2, 1.), 6); lathe('staff', [(0, -9), (3, -9), (4.5, -11), (4.5, -26)], pol_, 40, 25, xy=(x, y))
    # six swinging arms from the middle to the rim, cut from one plate
    tw = lambda r: 34 * ((r - 26) / 170) ** 1.15; hw = lambda r: 3.3 + 2.6 * ((r - 40) / 150) ** 2 if r > 40 else 3.3 + (40 - r) * .10; e = lambda r, a: at(a, r)[:2]; W = []
    for i in range(6):
        q = np.linspace(36, 193, 50); a0, a1 = i * 60 + 12, i * 60 + 72; L = [e(r, a0 + tw(r) + math.degrees(hw(r) / r)) for r in q]; T = [e(193, v) for v in np.linspace(a0 + tw(193) + math.degrees(hw(193) / 193), a1 + tw(193) - math.degrees(hw(193) / 193), 40)][1:-1]; R_ = [e(r, a1 + tw(r) - math.degrees(hw(r) / r)) for r in q[::-1]]; W.append(soft(L + T + R_, 9, 10))
    plate('bridge', [circ(204, 360), *W, circ(12, 90)], -12, 2.4, 1.3, br, 6)
    for i in range(6): a = i * 60 + 12 + tw(117); x, y, _ = at(a, 117); jewel(x, y, -3.7, 4.6, go, red); x, y, _ = at(i * 60 + 12 + tw(180), 183); screw(x, y, -4.4, 4.0, blue, 40 + 77 * i)
    lathe('hub', [(11.5, -9), (11.5, -2.4), (13, -1), (18, -1), (19.5, -2.4), (19.5, -7)], pol_, 160, 25)
    ring = mat('ring', '#f6f3ec', .25, 0., Coat_Weight=1., Coat_Roughness=.04); inked(ring, 'ink.png', '#14161c'); lathe('step', [(203, -12), (203, 2), (204.4, 3.6), (207, 4.2), (208.6, 3.2)], pol_, 720, 25); lathe('ring', [(208, 0), (209, 3), (236, 3), (238, 4.6), (262, 4.6)], ring, 720, 25)
    nv = mat('nv', (.012, .045, .30), .12, 1., Coat_Weight=.6, Coat_Roughness=.03); [put(plate('i', [soft([(-1.7 if q % 3 else -2.9, 212), (1.7 if q % 3 else 2.9, 212), (1.7 if q % 3 else 2.9, 233), (-1.7 if q % 3 else -2.9, 233)], .8)], 3.2, .9, .5, nv, 3), 0, 0, q * 30) for q in range(12)]
    part('hour'); hand('h', HA, 136, 9.6, 12, nv, 30, 4.6); part('minute'); hand('m', MA, 206, 7.8, 20, nv, 36, 4.2); part('second'); tube('s', [at(SA, -44, 27), at(SA, 206, 27)], .8, go, 12); part('cap'); lathe('cap', [(0, 30), (5.4, 29.6), (8, 28), (8.4, 25), (8.4, 8)], go, 96, 30); part(); global EXP; EXP = .62; dome(.9); sky('#34363c', '#ffffff', .62); lamp(316, 37, (1.3, 1.3), 84, (1, .955, .89), see='matt'); lamp(130, 60, (8, 8), 1.6, (.84, .91, 1), see='matt'); lamp(320, 44, (4.6, 4.4), 4.6, (1, .97, .92), see='shine'); lamp(330, 64, (6, .6), 10, see='shine'); lamp(104, 38, (4.6, 2.4), 1.8, (.86, .93, 1), see='shine'); lamp(190, 40, (5, 2), 2.2, (1, .92, .82), see='shine')


def over(n, f, k, x, y, h, z):
    """light that lies over the picture (a flare)"""
    m = bpy.data.materials.new(n); m.use_nodes = True; S, L = m.node_tree.nodes, m.node_tree.links; S.clear(); c, a, i, e, t, d, o = (S.new('ShaderNode' + q) for q in ('TexCoord', 'Mapping', 'TexImage', 'Emission', 'BsdfTransparent', 'AddShader', 'OutputMaterial')); w = 2 * h * U; a.inputs['Scale'].default_value, a.inputs['Location'].default_value = (1 / w, 1 / w, 1), (.5, .5, 0); i.extension = 'CLIP'; i.image = bpy.data.images.load(os.path.abspath(os.path.join(prep, f))); e.inputs[1].default_value = k; L.new(c.outputs['Object'], a.inputs[0]); L.new(a.outputs[0], i.inputs[0]); L.new(i.outputs[0], e.inputs[0]); L.new(e.outputs[0], d.inputs[0]); L.new(t.outputs[0], d.inputs[1]); L.new(d.outputs[0], o.inputs[0]); q = mesh(n, [(-h, -h, 0), (h, -h, 0), (h, h, 0), (-h, h, 0)], [(0, 1, 2, 3)], m, 0); q.location = (x * U, y * U, z * U); q.visible_shadow = q.visible_diffuse = q.visible_glossy = False; return q


# ---------- 2 the wind rose in a stone court ----------
def sextant():
    global EXP; EXP = .34; h = float(load('half.npy')[0]); st = mat('stone', '#ffffff', .86, 0., Specular_IOR_Level=.2); paint(st, 'stone.png', h); noise(st, 70, 4, dist=.004, k=.45); field('court', m=st, keep=262)
    pale, slate = mat('pale', '#f6ecdb', .70, 0., Specular_IOR_Level=.25), mat('slate', '#dcc9a8', .70, 0., Specular_IOR_Level=.25); [noise(m, 60, 4, dist=.0035, k=.4) for m in (pale, slate)]; go = mat('go', (1., .70, .32), .16, 1.)
    def star(n, off, R, r_in, hz, z):
        for i in range(n): A = i * 360 / n + off; t, l, r, c = at(A, R, z), at(A - 180 / n, r_in, z), at(A + 180 / n, r_in, z), (0, 0, z + hz); mesh('p', [t, c, l], [(0, 1, 2)], pale, 0); mesh('q', [t, r, c], [(0, 1, 2)], slate, 0); low = [(p[0], p[1], -4) for p in (t, l, r)]; mesh('sp', [t, l, low[1], low[0]], [(0, 1, 2, 3)], pale, 0); mesh('sq', [t, r, low[2], low[0]], [(0, 3, 2, 1)], slate, 0)
    part('rose'); star(4, 45, 104, 25, 13, 2.); star(4, 0, 146, 26, 19, 5.); part()
    for q in range(12): x, y, _ = at(q * 30, 199); k = 1.3 if q % 3 == 0 else 1.; lathe('foot', [(0, 3.2), (5.2 * k, 3.2), (5.8 * k, 2.4), (5.8 * k, -1)], go, 40, 25, xy=(x, y)); lathe('post', [(0, 27 * k), (1.1, 26.4 * k), (2.6 * k, 5), (3.4 * k, 3)], go, 32, 25, xy=(x, y)); ball('top', (x, y, 28 * k), 3.3 * k, go, seg=32)
    ink = mat('ink', '#0a1730', .22, .75, Coat_Weight=.5, Coat_Roughness=.05); part('hour'); hand('h', HA, 126, 10., 34, ink, 30, 4.8); part('minute'); hand('m', MA, 190, 8., 41, ink, 34, 4.4); part('cap'); lathe('cap', [(0, 52), (6, 51.6), (8.8, 50), (9.2, 46), (9.2, 20)], go, 96, 30); part()
    sky('#a9b4c8', '#f3f4f8', .50); lamp(306, 25, (.55, .55), 2500, (1, .92, .79), see='matt', dist=16); lamp(120, 60, (8, 8), .3, (.8, .88, 1), see='matt'); lamp(312, 36, (5, 3), 5, (1, .95, .88), see='shine'); lamp(340, 62, (6, .8), 12, see='shine'); lamp(100, 30, (3, 4), 2, (.86, .93, 1), see='shine')


# ---------- 3 the hidden sun ----------
def eclipse():
    global GLOW, EXP; GLOW = .3; K = 104 / 126; picture('corona', 'corona.png', 1.2, 262, -30); m = mat('moon', '#5c5c64', .95, 0., Specular_IOR_Level=.08); o = field('moon', m=m, keep=127.2); o.scale = (K, K, K)
    part('minute'); x, y, _ = at(MA, 104.5); over('flare', 'flare.png', 2.6, x, y, 150, 60); part()
    w = shine('time', '#fffdf8', 1.5); text('10:08', 0, 0, 40, 74, w, 'jost_400', .2, .1); w2 = shine('small', '#c9cfde', .9); text('WED 30', 0, 45, 40, 14, w2, 'jost_600', .1, .05)
    sky('#04050a', '#0a0c14', .4); lamp(MA, 6, (.5, .5), 420, (1, .94, .84), see='matt', dist=6); lamp(230, 40, (6, 6), .42, (.62, .72, 1), see='matt')


# ---------- 4 one mirror ball in a quiet room ----------
def disco():
    global GLOW, EXP; GLOW = .22; EXP = .30; cx, cy, R, s = 0., 78., 94., 10.4; g = np.random.default_rng(4); V, F = [], []; rows = int(round(math.pi * R / s)); b = 0
    wall = mat('wall', '#ffffff', .9, 0., Specular_IOR_Level=.1); paint(wall, 'wall.png', 240.); paint(wall, 'spots.png', 240., to='Emission Color'); psh(wall).inputs['Emission Strength'].default_value = .80; lathe('wall', [(0, -150), (262, -150)], wall, 128, 0)
    for i in range(rows):
        la = -math.pi / 2 + (i + .5) * math.pi / rows; n = max(int(round(2 * math.pi * R * math.cos(la) / s)), 3); lo = (np.arange(n) + .5 * (i % 2)) * 2 * math.pi / n; N = np.stack([np.cos(la) * np.sin(lo), np.full(n, math.sin(la)), np.cos(la) * np.cos(lo)], 1); E = np.stack([np.cos(lo), np.zeros(n), -np.sin(lo)], 1); Q = np.cross(N, E); wx = math.pi * R * math.cos(la) / n - .35; wy = s / 2 - .35; j = g.normal(0, .024, (n, 2))
        for (hh, k) in ((1.0, .9), (.5, 1.), (-2, 1.)):
            for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1)): V.append(N * R + E * u * wx * k + Q * v * wy * k + N * (hh + (u * wx * j[:, :1] + v * wy * j[:, 1:])))
        q = lambda c: b + np.arange(n) + c * n; F += [np.stack([q(0), q(1), q(2), q(3)], 1)] + [np.stack([q(r_ * 4 + 4 + c), q(r_ * 4 + 4 + (c + 1) % 4), q(r_ * 4 + (c + 1) % 4), q(r_ * 4 + c)], 1) for r_ in (0, 1) for c in range(4)]; b += 12 * n
    mir = mat('mirror', (.95, .95, .97), .03, 1.); part('ball'); mesh('tiles', np.concatenate(V) + (cx, cy, 0), np.concatenate(F), mir, 5); ball('core', (cx, cy, 0), R - 1.2, mat('core', '#0a0a0e', .5), seg=96); part(); st = mat('st', STEEL, .15, 1.); o = lathe('hat', [(0, R + 9), (7, R + 9), (8.5, R + 7), (10, R - 3)], st, 64, 25); o.rotation_euler.x = -math.pi / 2; o.location = (cx * U, cy * U, 0); tube('thread', [(cx, cy + R + 6, 0), (cx, 262, 0)], .7, st, 8)
    ink = shine('ink', '#fff8ec', 1.3); o = text('10:08', 0, -96, 60, 102, ink, 'jost_600', .2, .1); o.visible_shadow = False; o = text('WED 30', 0, -156, 60, 17, shine('small', '#ffd9a2', .95), 'jost_600', .1, .05); o.visible_shadow = False
    sky('#2c3a4a', '#eef2f6', .85); lamp(306, 34, (.5, .5), 900, (1, .90, .74), see='matt', dist=13); lamp(130, 50, (8, 8), .5, (.86, .92, 1), see='matt'); lamp(306, 34, (1.6, 2.2), 30, (1, .93, .80), see='shine'); lamp(318, 60, (5, 2), 7, (1, .97, .92), see='shine'); lamp(75, 30, (2.4, 3), 5, (.80, .90, 1), see='shine'); lamp(215, 25, (3, 2), 3, (1, .84, .68), see='shine'); [lamp(17 + 53 * k, (24, 52, 38)[k % 3], (1.3, 1.3), (5, 9, 7)[k % 3], ((1, .9, .76), (1, 1, 1), (.86, .93, 1))[k % 3], see='shine') for k in range(12)]


# ---------- 5 the giant ----------
def giant():
    global EXP; EXP = -.05; R = 178.; X0, Y0, Z0 = 34., -112., -260.; g = np.random.default_rng(5); tilt, roll = math.radians(-72), math.radians(-17)
    na, nr = 900, 520; lo, la = np.meshgrid(np.linspace(0, 2 * np.pi, na, endpoint=False), np.linspace(-np.pi / 2, np.pi / 2, nr)); P = np.stack([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), .94 * np.sin(la)], -1); wv = sum(k ** -.9 * np.sin(k * lo + g.uniform(0, 6.28) + g.uniform(2, 9) * la * k ** .5) for k in range(2, 26)); q = np.linspace(-np.pi / 2, np.pi / 2, 4000); w = np.zeros(4000)
    for sd, k in ((160, .55), (50, .45), (16, .30), (5, .14)): f = g.standard_normal(4000 + 8 * sd); ker = np.exp(-(np.arange(-3 * sd, 3 * sd + 1) / sd) ** 2 / 2); f = np.convolve(f, ker / ker.sum(), 'same')[4 * sd:4 * sd + 4000]; w += k * f / f.std()
    t = np.interp(la + .0065 * wv, q, .55 + .20 * w); C = ramp(np.clip(t, 0, 1), lins(*[('#a8764a', '#d2a674', '#ecd2a6', '#fbeed6', '#fff8ec'), ('#4a6a9a', '#7a9cc8', '#a9c6e2', '#d6e8f6', '#f4fbff')][min(look, 1)])); m = mat('planet', '#ffffff', .85, 0., Specular_IOR_Level=.1); hue(m); i, j = np.meshgrid(np.arange(nr - 1), np.arange(na), indexing='ij'); j2 = (j + 1) % na; o = mesh('planet', P.reshape(-1, 3) * R, np.stack([i * na + j, i * na + j2, (i + 1) * na + j2, (i + 1) * na + j], -1).reshape(-1, 4), m, 0); tint(o, C.reshape(-1, 3)); ri = mat('ring', '#ffffff', .9, 0., Specular_IOR_Level=0.); paint(ri, 'ring.png', 440.); a = paint(ri, 'alpha.png', 440., data=True, to='Alpha'); k = lathe('ring', [(212, 0), (430, 0)], ri, 720, 0)
    for v in (o, k): v.matrix_world = Matrix.Translation((X0 * U, Y0 * U, Z0 * U)) @ Matrix.Rotation(roll, 4, 'Z') @ Matrix.Rotation(tilt, 4, 'X')
    st = shine('star', '#e6ecff', .8); [ball('star', at(g.uniform(0, 360), 245 * math.sqrt(g.uniform(0, 1)), -900), g.uniform(.12, .5), st, seg=8) for _ in range(120)]; mo = mat('moon', '#d8d2c8', .95, 0.); noise(mo, 20, 6, dist=.05, k=1.); part('moon'); ball('moon', (-150, 44, -200), 6.5, mo, seg=64).visible_shadow = False; part()
    if FILM: T_ = Matrix.Translation((X0 * U, Y0 * U, Z0 * U)); Q_ = Matrix.Rotation(roll, 4, 'Z') @ Matrix.Rotation(tilt, 4, 'X'); bpy.data.objects['moon|moon'].matrix_basis = T_ @ Q_ @ Matrix.Rotation(math.radians(68 * FB), 4, 'Z') @ Q_.inverted() @ T_.inverted()
    w_ = shine('time', '#ffffff', 1.35); text('10:08', 0, 118, 60, 98, w_, 'jost_400', .2, .1); w2 = shine('small', '#d8c4a4', .85); text('WED 30', 0, 181, 60, 16, w2, 'jost_600', .1, .05)
    FILM and [setattr(o, 'visible_shadow', False) for o in bpy.data.objects if o.type == 'FONT']; sky('#010103', '#04050a', .3); lamp(292 + 24 * FB, 20 + 17 * FB, (1.2, 1.2), 5600, (1, .955, .89), see='matt', dist=40); globals()['GLASS'] = True


# ---------- 7 white porcelain by a window ----------
def sector():
    h = float(load('half.npy')[0]); m = mat('enamel', '#ffffff', .22, 0., Coat_Weight=1., Coat_Roughness=.04); paint(m, 'dial.png', 240.); field('dial', m=m, keep=262); global EXP; EXP = .80
    st = mat('st', (.90, .91, .93), .08, 1.); lathe('out', [(206.8, 3), (206.8, 5.2), (207.6, 5.8), (208.6, 5.8), (209.4, 5), (209.4, -1)], st, 720, 20); lathe('case', [(238, 0), (238.6, 5), (240, 7), (262, 7)], st, 720, 20)
    for q in range(12): q not in (0, 3, 9, 6) and put(plate('i', [soft([(-2.1, 168), (2.1, 168), (2.1, 199), (-2.1, 199)], .8)], 4.6, 1.3, .9, mat('ix', (.05, .06, .09), .10, 1.), 4), 0, 0, q * 30)
    bl = mat('bl', [(.012, .055, .40), (.02, .02, .025), (.45, .02, .03)][look], .13, 1., Coat_Weight=.6, Coat_Roughness=.03); part('hour'); hand('h', HA, 134, 8.8, 13, bl, 30, 4.4); part('minute'); hand('m', MA, 212, 7., 20, bl, 36, 4.); part('second'); A = math.radians(SA); tube('s', [(-13 * math.sin(A), -98 - 13 * math.cos(A), 6), (37 * math.sin(A), -98 + 37 * math.cos(A), 6)], [1.2, .6], bl, 10); lathe('scap', [(0, 8), (2.4, 7.6), (3.2, 6), (3.2, 1)], bl, 40, 0, xy=(0, -98)); part('cap'); lathe('cap', [(0, 27), (5, 26.4), (7.6, 24), (8, 10)], st, 96, 30); part()
    # the sun comes in through the leaves of a tree at the window: only their shadow is seen
    az, el = 312., 36.; D = np.array(at(az, 1.)); k = 1 / math.tan(math.radians(el)); g = np.random.default_rng(11); lf = mat('leaf', '#203018', .8); part('leaves')
    def leaf(p, a, L, w, H, dr): t = np.linspace(0, 1, 14); wd = w * np.sin(np.pi * t ** .8) ** .9; A_ = math.radians(a); e, n_ = np.array([math.sin(A_), math.cos(A_)]), np.array([math.cos(A_), -math.sin(A_)]); mid = np.array(p)[None] + e[None] * (t * L)[:, None] + n_[None] * (dr * t ** 2 * L)[:, None]; V = np.concatenate([np.c_[mid + n_ * wd[:, None], np.full(14, H)], np.c_[mid - n_ * wd[:, None], np.full(14, H)]]); o = mesh('leaf', V + D * k * H * np.array([1, 1, 0]), [(i, i + 1, i + 15, i + 14) for i in range(13)], lf, 0); o.visible_camera = o.visible_glossy = o.visible_diffuse = False
    for (x0, y0), a0, n, L0, H, bend in (((258, 96), 288, 12, 250, 84, 22), ((206, 250), 236, 9, 170, 110, -16), ((262, -70), 262, 7, 130, 74, 26)):
        was = set(bpy.data.objects); P = [np.array([x0, y0], float)]; a = a0
        for i in range(n): a += bend / n; P.append(P[-1] + np.array([math.sin(math.radians(a)), math.cos(math.radians(a))]) * L0 / n)
        o = tube('twig', [(*(p + D[:2] * k * H), H) for p in P], np.linspace(1.9, .5, len(P)), lf, 8); o.visible_camera = o.visible_glossy = o.visible_diffuse = False
        for i, p in enumerate(P[1:], 1): [leaf(p, a0 + bend * i / n + sd * g.uniform(34, 62), g.uniform(46, 64) * (1 - .3 * i / n), g.uniform(6., 8.4), H, sd * g.uniform(-.1, .25)) for sd in (-1, 1)]
        if FILM: ph = {12: 0., 9: 1.1, 7: 2.0}[n]; rx, ry = x0 + D[0] * k * H, y0 + D[1] * k * H; about(new(was), (rx, ry, 0), {12: 7., 9: 9., 7: 11.}[n] * (math.sin(FW + ph) - math.sin(ph)), (rx - 40 * FB, ry - 8 * FB, 0))
    part(); sky('#7f8794', '#ffffff', .42); lamp(az, el, (.30, .30), 2300, (1, .945, .85), see='matt', dist=11); lamp(130, 60, (8, 8), .5, (.84, .91, 1), see='matt'); lamp(322, 44, (3.4, 5), 5, (1, .98, .95), see='shine'); lamp(345, 66, (6, .7), 8, see='shine'); lamp(110, 34, (4, 2), 2, (.86, .93, 1), see='shine')


# ---------- 8 the glass roof of a winter garden, seen from below ----------
def highglass():
    global EXP, GLOW; EXP = .15; GLOW = .2; picture('sky', 'sky.png', 1.0, 262, -330); wh = mat('iron', '#fbf8f2', .42, 0., Specular_IOR_Level=.45, Emission_Color='#fff6ea', Emission_Strength=.30); pl = mat('plaster', '#f7f0e4', .75, 0., Specular_IOR_Level=.25); noise(pl, 90, 4, dist=.003, k=.4); go = mat('go', (1., .70, .33), .16, 1.); R, H, r0 = 200., 215., 30.; tm = math.acos(r0 / R); pt = lambda a, t, o=0.: at(a, (R + o) * math.cos(t), -(H + o) * math.sin(t))
    def bar(a, w, d, t0=0., t1=None, n=60):
        """a rib with a flat face: w wide, d deep"""
        t = np.linspace(t0, t1 or tm, n); A = math.radians(a); e = np.array([math.cos(A), -math.sin(A), 0]); c = np.array([pt(a, v) for v in t]); q = np.array([pt(a, v, d) for v in t]); W = np.linspace(w, w * .55, n)[:, None]; V = np.concatenate([q - e * W, c - e * W, c - e * W * .55 + (0, 0, 1.6), c + e * W * .55 + (0, 0, 1.6), c + e * W, q + e * W]); mesh('rib', V, [(k * n + i, (k + 1) * n + i, (k + 1) * n + i + 1, k * n + i + 1) for k in range(5) for i in range(n - 1)], wh, 25)
    for q in range(60): bar(q * 6, 3.9 if q % 5 == 0 else .95, 9 if q % 5 == 0 else 4, 0, tm if q % 5 == 0 else math.radians(66 if q % 5 in (1, 4) and False else 58))
    for d in (9, 20, 32, 45, 58): t = math.radians(d); r, z = R * math.cos(t), -H * math.sin(t); w = 2.4 if d == 58 else 1.5; lathe('hoop', [(r - w, z - 5), (r - w, z), (r + w, z + .4), (r + w, z - 5)], wh, 360, 25)
    lathe('eye', [(r0 - 5, -H * math.sin(tm) - 8), (r0 - 5, -H * math.sin(tm) + 3), (r0 - 3, -H * math.sin(tm) + 5), (r0 + 2, -H * math.sin(tm) + 5), (r0 + 4, -H * math.sin(tm) + 2), (r0 + 4, -H * math.sin(tm) - 8)], wh, 200, 25); [tube('spoke', [at(q * 30, 0, -H * math.sin(tm)), at(q * 30, r0 - 4, -H * math.sin(tm))], .8, wh, 8) for q in range(12)]
    lathe('cornice', [(198, -16), (198, -4), (200, -1), (203, 0), (205, 3), (209, 4.4), (212, 4.4), (212.6, 6), (226, 6), (226.6, 9), (229, 12), (233, 13), (235, 16), (262, 17)], pl, 720, 28)
    for q in range(60):
        A = math.radians(-q * 6); M = np.array([[math.cos(A), -math.sin(A), 0], [math.sin(A), math.cos(A), 0], [0, 0, 1]]); w, a, b, z0, z1 = (3.4, 214, 225, 5, 8.6) if q % 5 else (5., 213, 226, 5, 10.5); V = np.array([(x * k, (a + b) / 2 + (y - (a + b) / 2) * k, z) for k, z in ((1, z0), (1, z1 - 1), (.86, z1)) for x, y in ((-w, a), (w, a), (w, b), (-w, b))]) @ M.T; mesh('tooth', V, [(k * 4 + i, k * 4 + (i + 1) % 4, k * 4 + 4 + (i + 1) % 4, k * 4 + 4 + i) for k in (0, 1) for i in range(4)] + [(8, 9, 10, 11)], pl if q % 5 else go, 20)
    ink = mat('ink', '#0b1a38', .22, .7, Coat_Weight=.5, Coat_Roughness=.05); part('hour'); hand('h', HA, 128, 9.4, 22, ink, 30, 4.8); part('minute'); hand('m', MA, 204, 7.4, 30, ink, 36, 4.2); part('cap'); lathe('cap', [(0, 41), (6, 40.4), (8.8, 38.6), (9.2, 35), (9.2, 18)], go, 96, 30); part()
    sky('#b8c6dc', '#ffffff', .62); lamp(312, 30, (.8, .8), 330, (1, .90, .74), see='matt', dist=14); lamp(130, 60, (8, 8), .4, (.8, .88, 1), see='matt'); lamp(318, 42, (4, 3), 5, (1, .95, .88), see='shine'); lamp(345, 64, (6, .8), 9, see='shine'); LENS.append(14.)


# ---------- 9 window shutters, open on the sea ----------
def shutter():
    global EXP; EXP = .42; wall = mat('wall', '#fbf7ef', .85, 0., Specular_IOR_Level=.2); noise(wall, 26, 5, dist=.012, k=.55); wood = mat('wood', ['#8fb3b0', '#c9a679', '#6f8fb5'][look], .42, 0., Specular_IOR_Level=.4, Coat_Weight=.2, Coat_Roughness=.3); noise(wood, 40, 4, (1, .06, 1), .0025, .5); go = mat('go', (1., .72, .36), .2, 1.); sq = lambda x0, x1, y0, y1, q=1.5: soft([(x0, y0), (x0, y1), (x1, y1), (x1, y0)], q)
    picture('sea', 'sea.png', 1.0, 230, -70); X, Y0, Y1 = 98., -112., 116.; plate('wall', [circ(262), sq(-X, X, Y0, Y1, 3)], -44.4, 20, 2.2, wall, 5); stone = mat('stone', '#efe6d6', .6, 0., Specular_IOR_Level=.3); noise(stone, 60, 4, dist=.004, k=.5); plate('sill', [sq(-X - 14, X + 14, Y0 - 13, Y0 + 1)], -36, 22, 1.8, stone, 5)
    part('blades'); H = Y1 - Y0 - 2; w = X - 1.5
    for sd, ang in ((1, 27 + 8 * (1 - math.cos(FW))), (-1, 27 + 8 * (math.cos(.7) - math.cos(FW - .7)))):
        M = Matrix.Translation((sd * X * U, (Y0 + Y1) / 2 * U, 4.4 * U)) @ Matrix.Rotation(math.radians(-sd * ang), 4, 'Y'); c = sd * w / 2; b = 10.; mid = -8.
        o = plate('frame', [sq(c - w / 2, c + w / 2, -H / 2, H / 2), sq(c - w / 2 + b, c + w / 2 - b, -H / 2 + b + 3, mid - b / 2, .8), sq(c - w / 2 + b, c + w / 2 - b, mid + b / 2, H / 2 - b, .8)], 0, 3.2, .9, wood, 4); o.matrix_world = M
        for y0, y1 in ((-H / 2 + b + 3, mid - b / 2), (mid + b / 2, H / 2 - b)):
            n = int(round((y1 - y0) / 11.5))
            for i in range(n): o = plate('slat', [sq(c - w / 2 + b - 1, c + w / 2 - b + 1, -6.6, 6.6, .8)], 0, .9, .7, wood, 3); o.matrix_world = M @ Matrix.Translation((0, (y0 + (i + .5) * (y1 - y0) / n) * U, 0)) @ Matrix.Rotation(math.radians(-38), 4, 'X')
        for y in (-H / 2 + 26, H / 2 - 26): o = plate('hinge', [sq(-13 if sd < 0 else 0, 0 if sd < 0 else 13, y - 3.2, y + 3.2, 1.2)], 3.6, .7, .4, go, 3); o.matrix_world = M @ Matrix.Translation((0, 0, 4.4 * U))
    part(); w_ = shine('time', '#ffffff', 1.25); o = text('10:08', 0, 50, -30, 98, w_, 'jost_400', .2, .1); o.visible_shadow = False; w2 = shine('small', '#f4f9ff', 1.0); o = text('WED 30', 0, 95, -30, 15, w2, 'jost_600', .1, .05); o.visible_shadow = False
    sky('#c3ccd8', '#ffffff', .55); lamp(308, 33, (.35, .35), 1900, (1, .93, .80), see='matt', dist=13); lamp(130, 60, (8, 8), .5, (.84, .91, 1), see='matt'); lamp(320, 43, (4, 4), 3, (1, .97, .92), see='shine'); LENS.append(6.)
