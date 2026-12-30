# wow8.py: the third round (30 Dec 2026): nine themes of today, drawn new and much richer. wow.py reads this file, so all its tools are here.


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
    gm = mat('ground', ['#4a4e58', '#22314e', '#5a5046'][look], .28, 1.); i = photo(gm, 'perl.png', True); bump(gm, i.outputs[0], .006, .6); lathe('ground', [(0, -46), (206, -46)], gm, 256, 0)
    br = satin('bridge', [(1., .72, .38), (.80, .82, .86), (.97, .60, .44)][look], 520.); go, st, ro = (mat(k, c, .22, 1.) for k, c in (('go', (1., .70, .33)), ('st', (.80, .82, .86)), ('ro', (.98, .58, .40)))); [turned(m, .7, .003, .3) for m in (go, st, ro)]; pol_ = mat('pol', STEEL, .07, 1.); blue = mat('blue', (.04, .13, .62), .16, 1., Coat_Weight=.4); red = mat('ruby', '#c00a34', .04, 0., Coat_Weight=1., Emission_Color='#ff1040', Emission_Strength=.16)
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
    tw = lambda r: 34 * ((r - 26) / 170) ** 1.15; hw = lambda r: 6.2 + 5.5 * ((r - 40) / 150) ** 2 if r > 40 else 6.2 + (40 - r) * .12; e = lambda r, a: at(a, r)[:2]; W = []
    for i in range(6):
        q = np.linspace(36, 193, 50); a0, a1 = i * 60 + 12, i * 60 + 72; L = [e(r, a0 + tw(r) + math.degrees(hw(r) / r)) for r in q]; T = [e(193, v) for v in np.linspace(a0 + tw(193) + math.degrees(hw(193) / 193), a1 + tw(193) - math.degrees(hw(193) / 193), 40)][1:-1]; R_ = [e(r, a1 + tw(r) - math.degrees(hw(r) / r)) for r in q[::-1]]; W.append(soft(L + T + R_, 7, 10))
    plate('bridge', [circ(206, 360), *W, circ(12, 90)], -12, 2.6, 1.7, br, 6)
    for i in range(6): a = i * 60 + 12 + tw(117); x, y, _ = at(a, 117); jewel(x, y, -4.6, 5.4, go, red); x, y, _ = at(i * 60 + 12 + tw(180), 183); screw(x, y, -3.6, 5.2, blue, 40 + 77 * i)
    lathe('hub', [(11.5, -9), (11.5, -2.4), (13, -1), (18, -1), (19.5, -2.4), (19.5, -7)], pol_, 160, 25)
    ring = mat('ring', ['#30343e', '#1c2a4a', '#3a2e26'][look], .30, 1.); inked(ring, 'ink.png', '#fff6e6'); turned(ring); lathe('step', [(203, -12), (203, 2), (204.4, 3.6), (207, 4.2), (208.6, 3.2)], pol_, 720, 25); lathe('ring', [(208, 0), (209, 3), (236, 3), (238, 4.6), (262, 4.6)], ring, 720, 25)
    lume = mat('lume', '#fff8ea', .35, 0., Coat_Weight=.5, Emission_Color='#fff2d8', Emission_Strength=.28); fr = mat('fr', (1., .72, .38), .12, 1.); [baton('i', q * 30, 233, 4.4 if q % 3 else 6.2, 3.2, fr, lume, -211, 3., 3.4, 1.3) for q in range(12)]
    dk = mat('frame', '#0c0d11', .14, .9, Coat_Weight=1., Coat_Roughness=.02); part('hour'); baton('h', HA, 132, 9.4, 8, dk, lume, -26, 3.6, 13, 2.2); baton('ht', HA, 30, 4.6, 8, dk, None, 26, 3.2, 1, 1.); part('minute'); baton('m', MA, 201, 7.8, 17, dk, lume, -26, 3.4, 12, 2.); baton('mt', MA, 30, 4., 17, dk, None, 30, 3.2, 1, 1.); part('second'); rd = mat('rd', '#ff3a1c', .3, 0., Coat_Weight=1.); tube('s', [at(SA, -44, 24), at(SA, 204, 24)], .95, rd, 12); part('cap'); lathe('cap', [(0, 27), (5.4, 26.6), (8, 25), (8.4, 22), (8.4, 8)], fr, 96, 30); part(); dome(.9); studio(1.35, 17, low=42); lamp(40, 40, (3, 3), 2.4, (1, .96, .9), see='shine'); lamp(180, 46, (5, 2), 2., (.88, .94, 1), see='shine')


# ---------- 2 the instrument of the sea ----------
def sextant():
    en = mat('sea', ['#06285e', '#0a4a44', '#5a0f1c'][look], .20, .0, Coat_Weight=1., Coat_Roughness=.03, Specular_IOR_Level=.8, Sheen_Weight=.1); psh(en).inputs['Metallic'].default_value = .55; field('sea', m=en, keep=186)
    go = mat('go', (1., .70, .32), .16, 1.); ma = mat('ma', (1., .66, .30), .30, 1.); limb = mat('limb', [(.98, .64, .28), (.96, .70, .36), (.86, .87, .89)][look], .24, 1.); inked(limb, 'ink.png', '#0a1428'); turned(limb, .85)
    lathe('wall', [(178, -2), (178, 5), (180, 7.4), (183, 8), (185, 7)], go, 720, 25); lathe('limb', [(184.4, 5), (185.4, 6.4), (235, 6.4), (236.4, 7.6), (262, 7.6)], limb, 720, 25)
    # the rose of the winds: every point has one bright and one deep side
    dk = mat('deep', ['#0a1d48', '#06302c', '#3a0610'][look], .10, .5, Coat_Weight=1., Coat_Roughness=.0); wh = mat('shell', '#fff8ea', .25, 0., Coat_Weight=1., Emission_Color='#fff2d8', Emission_Strength=.22)
    def star(n, off, R, r_in, hz, z, a, b, skip=()):
        for i in range(n):
            if i in skip: continue
            A = i * 360 / n + off; t, l, r, c = at(A, R, z), at(A - 180 / n, r_in, z), at(A + 180 / n, r_in, z), (0, 0, z + hz); mesh('p', [t, l, c], [(0, 1, 2)], a, 0).data.flip_normals() if False else mesh('p', [t, c, l], [(0, 1, 2)], a, 0); mesh('q', [t, r, c], [(0, 1, 2)], b, 0); [tube('edge', [p, q], .42, go, 8) for p, q in ((t, l), (t, r), (t, c))]
    lathe('ring', [(116 + 1.5 * math.cos(v), 1.5 + 1.5 * math.sin(v)) for v in np.linspace(0, 6.2832, 17)], go, 480, 0); lathe('ring2', [(66 + 1.1 * math.cos(v), 1.5 + 1.1 * math.sin(v)) for v in np.linspace(0, 6.2832, 17)], go, 480, 0)
    part('rose'); star(16, 11.25, 100, 26, 6, .8, ma, dk); star(8, 22.5, 128, 27, 9, 2.4, go, dk); star(4, 45, 142, 25, 12, 4.4, ma, dk); star(4, 0, 170, 25, 16, 6.6, go, dk); lathe('boss', [(0, 24), (13, 24), (15, 22.6), (16, 18), (16, 6)], go, 120, 25); part()
    for q in range(8): x, y, _ = at(q * 45 + 22.5, 150); lathe('stud', [(0, 3.4), (2.2, 3.), (3., 1.8), (3., -2)], go, 40, 0, xy=(x, y))
    # the arm of the instrument is the minute: a window with a glass over the scale
    st = mat('st', (.92, .93, .95), .13, 1.); ed = mat('ed', '#050a18', .15, .6, Coat_Weight=1.); part('hour'); baton('h', HA, 130, 10.5, 27, st, wh, 4, 3.6, 16, 2.4); baton('ht', HA, 14, 5, 27, st, None, 32, 3.2, 1, 1.); baton('hs', HA, 132.5, 12., 25.6, ed, None, 5, 1.4, 17, .3); part('minute'); z = 36; A = math.radians(-MA); R = np.array([[math.cos(A), -math.sin(A)], [math.sin(A), math.cos(A)]]); rot = lambda P: [tuple(R @ np.array(p)) for p in P]; arm = soft([(-3.2, -34), (3.2, -34), (4.6, 0), (3.6, 150), (11.5, 186), (11.5, 229), (-11.5, 229), (-11.5, 186), (-3.6, 150), (-4.6, 0)], 5); win = soft([(-7.6, 189), (7.6, 189), (7.6, 225), (-7.6, 225)], 3); slot = soft([(-1.5, 34), (1.5, 34), (1.1, 142), (-1.1, 142)], 1); plate('edge', [rot(soft([(-4.8, -35.6), (4.8, -35.6), (6.2, 0), (5.2, 150), (13.1, 185.4), (13.1, 230.6), (-13.1, 230.6), (-13.1, 185.4), (-5.2, 150), (-6.2, 0)], 5)), rot(soft([(-6.2, 190.4), (6.2, 190.4), (6.2, 223.6), (-6.2, 223.6)], 2.4))], z - 2.2, 1., .3, ed); plate('arm', [rot(arm), rot(win)], z, 1.6, 1.1, st, 5); plate('in', [rot(soft([(-2.6, 16), (2.6, 16), (1.9, 152), (-1.9, 152)], 1.5))], z + 5, .4, .2, wh); tube('hair', [(*(R @ np.array((0, 189.)))[:2], z + 1), (*(R @ np.array((0, 226.)))[:2], z + 1)], .5, mat('rd', '#ff2a1c', .3), 8)
    part('cap'); lathe('cap', [(0, 47), (5, 46.6), (8.6, 44.6), (9.4, 41), (9.4, 30)], go, 96, 30); part(); dome(1.); studio(1.25, 16, low=42); lamp(60, 44, (3, 3), 2.6, (1, .95, .88), see='shine'); lamp(190, 48, (5, 2), 2.2, (.86, .93, 1), see='shine')


# ---------- 3 the hidden sun ----------
def eclipse():
    global GLOW, EXP; GLOW = .5; picture('corona', 'corona.png', 1.35, 262, -30); m = mat('moon', '#6a6870', .92, 0., Specular_IOR_Level=.12); field('moon', m=m, keep=127.2)
    # the last light of the sun is the minute
    part('minute'); x, y, _ = at(MA, 126); ball('bead', (x, y, 26), 6.2, shine('bead', '#fff4e0', 60), seg=48)
    t = np.linspace(-1, 1, 160); [tube('ring', [at(MA + w * v, 126.6, -3) for v in t], .15 + r_ * (1 - np.abs(t)) ** 1.6, shine('ringlight', '#fff0d8', k), 10) for w, r_, k in ((26, 1.5, 22), (70, .55, 9))]
    for k in range(8): L = (74 if k % 2 == 0 else 34) * (1 if k % 4 == 0 else .72); a = math.radians(MA + k * 45); tube('ray', [(x + s * L * math.sin(a), y + s * L * math.cos(a), 34) for s in (.04, .3, 1)], [.8, .34, .02], shine('ray', '#fff0dc', 5), 8)
    part(); w = shine('time', '#fff8ec', 1.7); text('10:08', 0, -2, 40, 82, w, 'jost_400', .2, .1); w2 = shine('small', '#ffd9a0', 1.1); text('WED 30', 0, 52, 40, 17, w2, 'jost_600', .2, .05); text('6.4K', 0, -54, 40, 17, w2, 'jost_600', .2, .05)
    sky('#04050a', '#0a0c14', .5); l = lamp(MA, 7, (.5, .5), 900, (1, .90, .74), see='matt', dist=6); lamp(230, 40, (6, 6), .55, (.55, .68, 1), see='matt')


# ---------- 4 the mirror ball ----------
def disco():
    global GLOW, EXP; GLOW = .3; EXP = .1; globals()['GLASS'] = True; R, s = 233., 15.2; g = np.random.default_rng(4); T = math.radians(16); M = np.array([[1, 0, 0], [0, math.cos(T), -math.sin(T)], [0, math.sin(T), math.cos(T)]]); V, F, MID, rows = [], [], [], int(round(math.pi * R / s)); b = 0; T = math.radians(0); M = np.eye(3)
    for i in range(rows):
        la = -math.pi / 2 + (i + .5) * math.pi / rows; n = max(int(round(2 * math.pi * R * math.cos(la) / s)), 3); lo = (np.arange(n) + .5 * (i % 2)) * 2 * math.pi / n; N = np.stack([np.cos(la) * np.sin(lo), np.full(n, math.sin(la)), np.cos(la) * np.cos(lo)], 1); E = np.stack([np.cos(lo), np.zeros(n), -np.sin(lo)], 1); Q = np.cross(N, E); wx = min(math.pi * R * math.cos(la) / n, s) - .55; wy = s / 2 - .55; j = g.normal(0, .034, (n, 2)); C = N * R
        for (h, k) in ((1.6, .86), (.7, 1.), (-3, 1.)):
            for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1)): V.append((C + E * (u * wx * k)[:, None] if np.ndim(wx) else C + E * u * (wx - (1 - k) * 5) + Q * v * (wy - (1 - k) * 5) + N * (h + (u * wx * j[:, :1] + v * wy * j[:, 1:]))))
        q = lambda c: b + np.arange(n) + c * n; F += [np.stack([q(0), q(1), q(2), q(3)], 1)] + [np.stack([q(r * 4 + 4 + c), q(r * 4 + 4 + (c + 1) % 4), q(r * 4 + (c + 1) % 4), q(r * 4 + c)], 1) for r in (0, 1) for c in range(4)]; MID.append(np.full(9 * n, R * math.sin(la))); b += 12 * n
    V = np.concatenate(V) @ M.T; F = np.concatenate(F); mid = np.concatenate(MID); keep = (V[F][:, :, 2].max(1) > -12) & (np.abs(mid) > 47); mir = mat('mirror', (.93, .94, .97), .025, 1.); mesh('tiles', V + (0, 0, -R), F[keep], mir, 5); ball('core', (0, 0, -R), R - 1.6, mat('core', '#050507', .6), seg=128)
    P = [('#ff2f92', '#ff8a1e', '#22c8ff', '#7a3cff', '#ffd34a', '#ff4fc8', '#2f6bff'), ('#ffd9a0', '#ffb45a', '#fff2dc', '#ff9a3c', '#ffe6b8', '#ffc878', '#ffffff'), ('#3cf0ff', '#2f7dff', '#9a7bff', '#e6f7ff', '#26ffd0', '#5a5aff', '#c8f0ff')][look]; g = np.random.default_rng(12)
    for k in range(120): a, e = g.uniform(0, 360), math.degrees(math.asin(g.uniform(-.3, .97))); c = hexc(P[k % 7])[:3]; w = g.uniform(.9, 2.6); lamp(a, e, (w, w * g.uniform(.4, 1.2)), g.uniform(.5, 2.6), tuple(.10 + .9 * q for q in c), dist=11 + k * .01, see='shine')
    for k in range(16): a, e = g.uniform(0, 360), g.uniform(25, 80); lamp(a, e, (.55, .55), 30, (1, .97, .94), dist=10.5, see='shine')
    lamp(322, 46, (2.2, 2.2), 16, (1, .97, .94), see='shine'); lamp(318, 45, (4, 4), 3, see='matt'); go = mat('go', [(1., .72, .40), (1., .72, .40), (.86, .88, .92)][look], .10, 1.); q = np.linspace(-50, 50, 41); bel = lathe('belt', [(math.sqrt((R + 1.5) ** 2 - v * v), v) for v in q], mat('belt', '#030306', .22, 0., Coat_Weight=.6, Coat_Roughness=.03, Specular_IOR_Level=.25), 512, 0); bel.rotation_euler.x = -math.pi / 2; bel.location.z = -R * U
    for v in (-50, 50): rr = math.sqrt((R + 1.5) ** 2 - v * v); o = lathe('rail', [(rr + 2.4 * math.cos(b), v + 2.4 * math.sin(b)) for b in np.linspace(0, 6.2832, 17)], go, 512, 0); o.rotation_euler.x = -math.pi / 2; o.location.z = -R * U
    ne = shine('neon', '#fff4f8', 1.9); text('10:08', 0, 0, 14, 84, ne, 'jost_600', .3, .3); w2 = shine('small', P[5], 1.3); text('WED 30', -147, 0, -20, 17, w2, 'jost_600', .2, .1); text('6.4K', 147, 0, -20, 17, w2, 'jost_600', .2, .1); sky(['#3a0a4a', '#4a2a10', '#08203a'][look], ['#5a6ae0', '#ffd9a0', '#7ad0ff'][look], .55)


# ---------- 5 the giant with its rings ----------
def giant():
    global GLOW, EXP; GLOW = .3; EXP = .55; h = float(load('half.npy')[0]); R = 98.
    ri = mat('ring', '#ffffff', .9, 0., Specular_IOR_Level=0.); paint(ri, 'ring.png', 240.); lathe('ring', [(104, 0), (238, 0)], ri, 480, 0)
    pl = mat('planet', '#ffffff', .75, 0., Specular_IOR_Level=.15); paint(pl, 'planet.png', h); ball('planet', (0, 0, 0), R, pl, (1, 1, .93), seg=256)
    air = bpy.data.materials.new('air'); air.use_nodes = True; S, L = air.node_tree.nodes, air.node_tree.links; S.clear(); e, t, x, o, w, p = (S.new('ShaderNode' + q) for q in ('BsdfDiffuse', 'BsdfTransparent', 'MixShader', 'OutputMaterial', 'LayerWeight', 'Math')); e.inputs[0].default_value = hexc('#ffd9a8' if look == 0 else '#a8d4ff'); w.inputs[0].default_value = .22; p.operation = 'MULTIPLY'; p.inputs[1].default_value = .75; L.new(w.outputs['Facing'], p.inputs[0]); L.new(p.outputs[0], x.inputs[0]); L.new(t.outputs[0], x.inputs[1]); L.new(e.outputs[0], x.inputs[2]); L.new(x.outputs[0], o.inputs[0]); a = ball('air', (0, 0, 0), R + 1.3, air, (1, 1, .93), seg=192); a.visible_shadow = False
    st = shine('star', '#dfe8ff', 1.); g = np.random.default_rng(3); [ball('star', at(g.uniform(0, 360), g.uniform(234, 250), -60), g.uniform(.18, .6), st, seg=8) for _ in range(90)]; [ball('star', at(g.uniform(0, 360), g.uniform(143, 169), -60), g.uniform(.15, .4), st, seg=8) for _ in range(34)]
    def body(n, p_, r, c, rough): m = mat(n, c, .95, 0., Specular_IOR_Level=.1); noise(m, rough, 6, dist=.05, k=1.); ball(n, p_, r, m, seg=96)
    part('hour'); body('moon', at(HA, 156, 6), 14, '#d8c4a8', 14); part('minute'); body('ice', at(MA, 224, 6), 10., '#cfe6ff', 20); part()
    go = shine('mark', '#ffe2b0', .55); [ball('dot', at(q * 30, 156, 0), 1.3 if q % 3 else 2.2, go, seg=16) for q in range(12) if q != 10]; w_ = shine('time', '#ffffff', 1.25); sh = mat('sh', '#0a1018', 1.); text('10:08', 0, 0, 104, 52, w_, 'jost_600', .2, .1)
    sky('#020205', '#06070d', .4); lamp(312, 24, (.8, .8), 2600, (1, .93, .82), see='matt', dist=20); lamp(110, 50, (7, 7), .32, (.6, .72, 1), see='matt')


# ---------- 6 the eye ----------
def iris():
    global EXP, GLOW; GLOW = .25; g = np.random.default_rng(7); rp, rl = 84., 222.; PAL = [('#e0902a', '#b9a02e', '#3f9a5a', '#128a86', '#0c4f6e', '#06202e'), ('#ffb04a', '#d9691e', '#9a3c12', '#6a240c', '#3a1208', '#140604'), ('#f0d08a', '#a8c4d4', '#5a9ae0', '#2f62c8', '#1c327a', '#080f2a')][look]; PAL = lins(*PAL); H = lambda r: -18 + 24 * np.exp(-((r - 116) / 20.) ** 2) + 8 * np.exp(-((r - 170) / 40.) ** 2) - .0010 * np.maximum(r - 180, 0) ** 2.1
    ang = np.linspace(0, 2 * np.pi, 4096); N1 = sum(k ** -.6 * np.cos(k * ang + g.uniform(0, 6.28)) for k in range(2, 40)); N1 /= N1.std()
    def cords(n, r0, r1, w0, w1, dz, lay, ns=30, wob=1., shade=1.):
        """n cords from the hole to the edge, all in one mesh"""
        s = np.linspace(0, 1, ns)[None]; a0 = (np.arange(n) + g.uniform(-.45, .45, n)) * 2 * np.pi / n; R0 = r0 + g.normal(0, 2.2, n) if lay else np.full(n, r0) + g.normal(0, 1, n); R1 = r1 + g.normal(0, 7, n); r = R0[:, None] + (R1 - R0)[:, None] * s; f1, f2 = g.uniform(.4, 1.4, (n, 1)), g.uniform(2, 4, (n, 1)); a = a0[:, None] + wob * (.010 * np.sin(6.28 * f1 * s + g.uniform(0, 6.28, (n, 1))) + .0022 * np.sin(6.28 * f2 * s + g.uniform(0, 6.28, (n, 1)))) + .012 * wob * g.normal(0, 1, (n, 1)) * s
        z = H(r) + dz + g.normal(0, .8, (n, 1)) + lay * .9 * np.sin(6.28 * f1 * s + g.uniform(0, 6, (n, 1))); w = (w0 + (w1 - w0) * s) * g.uniform(.6, 1.35, (n, 1)) * (1 - .8 * s ** 9); k = 6; b = np.linspace(0, 2 * np.pi, k, endpoint=False); ex, ey = np.cos(a), -np.sin(a); V = np.stack([(r * np.sin(a))[..., None] + (w * ex)[..., None] * np.cos(b), (r * np.cos(a))[..., None] + (w * ey)[..., None] * np.cos(b), z[..., None] + w[..., None] * .9 * np.sin(b)], -1).reshape(-1, 3)
        i, j, q = np.meshgrid(np.arange(n), np.arange(ns - 1), np.arange(k), indexing='ij'); I = lambda j_, q_: (i * ns + j_) * k + q_ % k; F = np.stack([I(j, q), I(j, q + 1), I(j + 1, q + 1), I(j + 1, q)], -1).reshape(-1, 4); t = (r - rp) / (rl - rp); nn = np.interp(a % 6.28318, ang, N1); c = ramp(np.clip(t * 1.02 + .085 * nn * (1 - t) + g.normal(0, .05, (n, 1)), 0, 1), PAL) * (g.uniform(.55, 1.5, (n, 1)) * shade)[..., None]; pale = np.exp(-((t - .42) / .22) ** 2)[..., None] * (g.uniform(0, 1, (n, 1)) ** 3)[..., None] * .55 * lay; c = c * (1 - pale) + lins('#e8f4d0' if look == 0 else '#ffe2b8' if look == 1 else '#eef6ff')[0] * pale; return V, F, np.repeat(c[:, :, None], k, 2).reshape(-1, 3)
    m = mat('cord', '#ffffff', .55, 0., Specular_IOR_Level=.30, Sheen_Weight=.15); hue(m)
    for q in ((3600, rp + 2, 228, .5, 1.1, -8, 0, 26, .7, .62), (2600, rp + 1, 222, .5, .95, -3, 1, 30, 1.1, 1.05), (800, rp - 1, 150, 1.0, .5, 2.5, 1, 30, 1.6, 1.35), (260, rp + 4, 212, .8, .9, 2.5, 1, 34, 3.2, 1.55), (120, 108, 216, 1.1, 1.2, 3, 1, 34, 4.2, 1.8)): V, F, C = cords(*q); tint(mesh('cords', V, F, m, 0), C)
    lathe('floor', [(70, -34), (232, -34), (262, -20)], mat('deep', '#02080a', .8), 200, 0); lathe('limb', [(214, -8), (222, 0), (232, 3), (262, 3)], mat('limb', '#030507', .5), 256, 0)
    ru = mat('ruff', ['#6a3208', '#4a1404', '#5a3a1a'][look], .4, 0., Coat_Weight=.5); [ball('ruff', at(q * 360 / 118 + g.normal(0, .4), rp - 1.5 + g.normal(0, .8), H(rp) + 2), g.uniform(1.6, 2.7), ru, (1, 1, .8), seg=12) for q in range(118)]; lathe('pupil', [(0, -26), (rp - 1, -26)], mat('pupil', '#000000', .1, 0.), 128, 0)
    pane(236, -6, 74, 1.42); w = shine('time', '#ffffff', 1.3); text('10:08', 0, 0, 90, 60, w, 'jost_400', .2, .1); w2 = shine('small', ['#ffc878', '#ffb070', '#bcd8ff'][look], .9); text('WED 30', 0, 38, 90, 14, w2, 'jost_600', .1, .05); text('6.4K', 0, -38, 90, 14, w2, 'jost_600', .1, .05)
    EXP = .35; sky('#05070a', '#2a3440', .5); lamp(318, 40, (3.4, 3.4), 24, (1, .97, .92), see='matt'); lamp(130, 50, (7, 7), 1.6, (.8, .9, 1), see='matt'); [lamp(312 + dx, 47 + dy, (1.05, 1.25), 60, (.95, .98, 1), see='shine') for dx in (-5.2, 5.2) for dy in (-4.6, 4.6)]; lamp(140, 26, (4, .9), 5, (.7, .85, 1), see='shine')


# ---------- 7 white porcelain ----------
def sector():
    h = float(load('half.npy')[0]); m = mat('enamel', '#ffffff', .22, 0., Coat_Weight=1., Coat_Roughness=.04, Subsurface_Weight=.0); paint(m, 'dial.png', 240.); i = paint(m, 'ink.png', 240., data=True, to='Coat Tint') if False else None; field('dial', m=m, keep=262)
    st = mat('st', (.90, .91, .93), .08, 1.); lathe('sub', [(47.6, 1), (47.6, 5.2), (48.6, 6.), (50.2, 6.), (51.2, 5.2), (51.2, 1)], st, 300, 20, xy=(0, -98)); lathe('out', [(206.4, 3), (206.4, 5.4), (207.6, 6.2), (209, 6.2), (210.2, 5), (210.2, -1)], st, 720, 20); lathe('case', [(238, 0), (238.6, 5), (240, 7), (262, 7)], st, 720, 20)
    for q in range(12): q not in (0, 3, 9, 6) and (hand('i', q * 30, 200, 5.2, 4.4, st, -152, 6.), hand('ib', q * 30, 201, 5.9, 4.0, mat('ib', '#0a0b0e', .3), -150.5, 1.))
    bl = mat('bl', [(.015, .06, .42), (.02, .02, .025), (.45, .02, .03)][look], .13, 1., Coat_Weight=.6, Coat_Roughness=.03); part('hour'); hand('h', HA, 134, 8.4, 11, bl, 30, 4.4); part('minute'); hand('m', MA, 212, 6.6, 18, bl, 36, 4.); part('second'); A = SA; x, y = 0, -98; tube('s', [(x - 13 * math.sin(math.radians(A)), y - 13 * math.cos(math.radians(A)), 7), (x + 37 * math.sin(math.radians(A)), y + 37 * math.cos(math.radians(A)), 7)], [1.1, .5], bl, 10); lathe('scap', [(0, 9), (2.4, 8.6), (3.2, 7), (3.2, 2)], st, 40, 0, xy=(0, -98)); part('cap'); lathe('cap', [(0, 25), (5, 24.4), (7.6, 22), (8, 10)], st, 96, 30); part()
    global EXP; EXP = .30; sky('#14161c', '#ffffff', .62); lamp(316, 34, (1.6, 1.6), 74, (1, .965, .91), see='matt'); lamp(130, 60, (8, 8), 1.3, (.86, .92, 1), see='matt'); lamp(322, 44, (3.4, 5), 5, (1, .98, .95), see='shine'); lamp(345, 66, (6, .7), 8, see='shine'); lamp(110, 34, (4, 2), 2, (.86, .93, 1), see='shine')


# ---------- 8 the high glass ----------
def highglass():
    la = mat('lac', ['#050608', '#04102c', '#1e0408'][look], .16, .0, Coat_Weight=1., Coat_Roughness=.05, Specular_IOR_Level=1., IOR=1.9); psh(la).inputs['Metallic'].default_value = .0; field('dial', m=la, keep=262); go = mat('go', (1., .70, .33), .10, 1.); g2 = mat('g2', (1., .70, .33), .24, 1.); turned(g2, .8)
    z = lambda r: 13 * (r / 236) ** 2.6
    for q in range(12): x, y, _ = at(q * 30, 206); r = 9.5 if q % 3 == 0 else 7.; ball('pearl', (x, y, z(206) + r * .75), r, go, seg=96); lathe('seat', [(r * .75, z(206) - 1), (r * .95, z(206) + 1.2), (r * 1.18, z(206) + 1.), (r * 1.25, z(206) - 1)], go, 60, 0, xy=(x, y))
    for q in range(60): q % 5 and ball('min', at(q * 6, 206, z(206)), 1.5, go, seg=16)
    lathe('ring', [(176.4, 3), (176.4, 7.2), (177.4, 8.2), (178.8, 8.2), (179.8, 7.4), (179.8, 3)], go, 720, 20); ma_ = mat('ma_', (1., .68, .30), .3, 1.); lathe('rim', [(228, 10), (229, 17), (232, 19), (236, 19), (238, 21), (262, 21)], g2, 720, 25)
    ed = mat('ed', '#020203', .2, .4); part('hour'); rich('h', HA, 122, 8.4, 20, go, ed, 28); part('minute'); rich('m', MA, 190, 6.8, 28, go, ed, 32); part('second'); tube('s', [at(SA, -44, 37), at(SA, 196, 37)], .8, go, 10); part('cap'); lathe('cap', [(0, 42), (5, 41.4), (8, 39), (8.6, 34), (8.6, 14)], go, 96, 30); part()
    pane(236, 22, 96, 1.5); sky('#020203', '#4a4640', .5); lamp(318, 42, (4, 4), 10, (1, .95, .86), see='matt'); [lamp(316 + dx, 40 + dy, (1.5, 1.7), 9, (1, .97, .92), see='shine') for dx in (-7.4, 7.4) for dy in (-6.2, 6.2)]; lamp(140, 30, (5, 1.2), 9, (1, .80, .52), see='shine'); dome(.8); lamp(40, 14, (9, 1.2), 5, (1, .86, .62), see='shine'); lamp(230, 14, (9, 1.2), 4, (1, .84, .60), see='shine'); lamp(310, 12, (9, 1.2), 5, (1, .9, .74), see='shine')


# ---------- 9 the blades ----------
def shutter():
    global GLOW; GLOW = .35; NB = 12; ro = 88.; R = 262.; g = np.random.default_rng(2); C = [('#c4583a', '#f0a26a', '#7a2a2c'), ('#2a5a8a', '#7ab8e0', '#1c2a5a'), ('#3a3d44', '#a8adb8', '#1a1c22')][look]; pol_ = mat('edge', [(1., .76, .46), (.86, .90, .96), (1., .72, .35)][look], .07, 1.)
    nu, nv = 60, 40; u = np.linspace(-75, 262, nu); edge = lambda u: ro + .0011 * (u - 20) ** 2 * np.where(u > 20, -.62, .15)
    bl = mat('blade', '#ffffff', .30, 1., Coat_Weight=.2, Coat_Roughness=.1); hue(bl)
    for i in range(NB):
        a = math.radians(i * 360 / NB); m = bl; v0 = edge(u); v1 = np.sqrt(np.maximum((R + 14) ** 2 - u ** 2, 0)); v1 = np.maximum(v1, v0 + .5); s = np.linspace(0, 1, nv)[:, None] ** 1.2; Vv = v0[None] + (v1 - v0)[None] * s; Uu = np.repeat(u[None], nv, 0); Z = .075 * Uu + 6 + 3.2 * np.sin(np.clip((Vv - v0[None]) / 60, 0, 1) * math.pi / 2); X = Uu * math.cos(a) + Vv * math.sin(a); Y = -Uu * math.sin(a) + Vv * math.cos(a); V = np.stack([X, Y, Z], -1).reshape(-1, 3); q, j = np.meshgrid(np.arange(nv - 1), np.arange(nu - 1), indexing='ij'); F = np.stack([q * nu + j, q * nu + j + 1, (q + 1) * nu + j + 1, (q + 1) * nu + j], -1).reshape(-1, 4); o = mesh('blade', V, F, m, 0); t = np.clip((Vv - ro) / 160 + .10 * np.sin(Uu / 40), 0, 1); tint(o, ramp(t, lins(C[1], C[0], C[2])).reshape(-1, 3) * (.92 + .16 * g.uniform()))
        P = np.stack([u * math.cos(a) + v0 * math.sin(a), -u * math.sin(a) + v0 * math.cos(a), 6 + .075 * u], 1); tube('edge', P, 1.3, pol_, 12)
        x, y = 203 * math.sin(a + .62), 203 * math.cos(a + .62); lathe('pin', [(0, 33), (3.2, 32.6), (4.4, 31), (4.4, 10)], pol_, 40, 20, xy=(x, y)); lathe('seat', [(4.4, 27), (6.6, 27), (7.4, 26), (7.4, 10)], mat('seat', '#0c0d10', .3, 1.), 40, 20, xy=(x, y))
    psh(bl).inputs['Anisotropic'].default_value = .6; link(bl, node(bl, 'Tangent', direction_type='RADIAL', axis='Z').outputs[0], psh(bl).inputs['Tangent']); noise(bl, 5, 3, (1, 1, 1), .002, .3); lathe('floor', [(0, -46), (120, -46)], mat('deep', '#04060c', .25, 0., Coat_Weight=1.), 200, 0); [lathe('tube', [(r0, -40 + k * 7), (r0, -36 + k * 7), (r0 + 1.6, -35 + k * 7), (r0 + 9, -35 + k * 7)], mat('t', '#14161c', .3, .8), 300, 20) for k, r0 in enumerate((88, 91, 94))]
    lit = shine('lit', ['#ffb878', '#a8d8ff', '#ffe0b0'][look], 3.5); lathe('lit', [(97, -30), (97, -28), (99, -27)], lit, 300, 0); w = shine('time', '#fff6e8', 1.5); text('10:08', 0, 0, -20, 62, w, 'jost_600', .3, .1); w2 = shine('small', ['#ffb070', '#a8d4ff', '#ffd9a0'][look], 1.); text('WED 30', 0, 38, -20, 15, w2, 'jost_600', .1, .05); text('6.4K', 0, -38, -20, 15, w2, 'jost_600', .1, .05)
    ring = mat('ring', '#0c0d10', .3, 1.); inked(ring, 'ink.png', '#fff2e0'); turned(ring); lathe('ring', [(221, 10), (221.6, 34), (223, 36), (236, 36), (238, 37), (262, 37)], ring, 720, 25); lathe('lip', [(219.4, 12), (219.4, 36), (220.6, 37.4), (222, 36.4)], pol_, 720, 20)
    part('minute'); x, y, _ = at(MA, 229.5, 38); ball('m', (x, y, 38), 5.2, mat('rd', '#ff3a1c', .15, 0., Coat_Weight=1., Emission_Color='#ff3010', Emission_Strength=.5), (1, 1, .6), seg=48); part(); dome(.8); studio(1.3, 16, low=40); lamp(60, 40, (3, 4), 3, (1, .94, .88), see='shine'); lamp(200, 44, (4, 3), 2.4, (.86, .92, 1), see='shine')
