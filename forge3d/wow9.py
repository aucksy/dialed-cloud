# wow9.py: the fourth round (30 Dec 2026): three real waters, five things that you can hear when you see them, one open chronograph. wow.py reads this file.


def box(n, x0, x1, y0, y1, z0, z1, m, bev=1.5, r=1.5): return plate(n, [soft([(x0, y0), (x0, y1), (x1, y1), (x1, y0)], r)], z0, (z1 - z0) / 2 - bev, bev, m, 4)
def stick(n, a, r0, r1, w0, w1, z0, z1, m, seg=24): return tube(n, [at(a, r0 + (r1 - r0) * t, z0 + (z1 - z0) * t) for t in np.linspace(0, 1, 24)], np.linspace(w0, w1, 24), m, seg)


# ---------- 1 one drop in black still water ----------
def stillwater():
    global GLASS, GLOW, EXP; GLASS = True; GLOW = .2; EXP = .25; w = mat('water', '#000507', .035, 0., Specular_IOR_Level=.62, Coat_Weight=.4, Coat_Roughness=.02); paint(w, 'deep.png', 240., to='Emission Color'); psh(w).inputs['Emission Strength'].default_value = 1.; field('water', m=w, keep=262)
    si = mat('si', (.90, .95, .96), .16, 1.); wh = mat('wh', '#fbffff', .30, 0., Coat_Weight=.3, Emission_Color='#e9fbfb', Emission_Strength=.30)
    for q in range(12): L = 26 if q % 3 == 0 else 18; put(plate('mark', [soft([(-1.9, 218 - L), (1.9, 218 - L), (1.9, 218), (-1.9, 218)], 1.2)], 7, 1.0, 1., wh, 4), 0, 0, q * 30)
    part('hour'); hand('h', HA, 122, 8.4, 16, wh, 30, 4.6); part('minute'); hand('m', MA, 192, 6.8, 23, wh, 34, 4.2); part('drop'); gl = mat('drop', '#ffffff', 0., 0., IOR=1.33, Transmission_Weight=1., Specular_IOR_Level=.8); ball('drop', (0, 0, 40), 16., gl, seg=96).visible_shadow = False; part()
    s2 = shine('small', '#a9dcdc', .8); text('WED 30', 0, -74, 8, 17, s2, 'jost_600', .1, .05)
    W_ = bpy.data.worlds.new('w'); sc.world = W_; W_.use_nodes = True; N = W_.node_tree.nodes; e = load('env.npy')[::-1]; im = bpy.data.images.new('env', e.shape[1], e.shape[0], float_buffer=True); im.colorspace_settings.name = 'Non-Color'; im.pixels.foreach_set(np.concatenate([e, np.ones((*e.shape[:2], 1), np.float32)], -1).ravel()); t = N.new('ShaderNodeTexEnvironment'); t.image = im; W_.node_tree.links.new(t.outputs[0], N['Background'].inputs[0]); N['Background'].inputs[1].default_value = 9.
    lamp(315, 45, (4, 4), 9, (.92, .98, 1), see='matt')


# ---------- 2 the round window of light ----------
def lightwell():
    global GLASS; GLASS = True; picture('up', 'up.png', 1., 262, -20); hull = mat('hull', '#0b2a34', .5, 0., Specular_IOR_Level=.5, Emission_Color='#0a3340', Emission_Strength=.25); part('minute'); A = math.radians(MA); c, s = math.cos(A), math.sin(A); M = np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]]); o_ = np.array(at(MA, 112, 0.))
    t = np.linspace(-1, 1, 41); V = []; m_ = 25
    for q in t: wd = 8.6 * (1 - max(q, 0) ** 2.2) ** .85 * (1 - .42 * max(-q, 0) ** 2.6); dp = 8.5 * (1 - abs(q) ** 3 * .8); V += [(33 * q, wd * math.cos(b), dp * math.sin(b)) for b in np.linspace(0, math.pi, m_)]
    i, j = np.meshgrid(np.arange(40), np.arange(m_ - 1), indexing='ij'); mesh('hull', np.array(V) @ M.T + o_, np.stack([i * m_ + j, i * m_ + j + 1, (i + 1) * m_ + j + 1, (i + 1) * m_ + j], -1).reshape(-1, 4), hull, 0); k = [(-30 + 58 * v, 0, 8.4 - 2.6 * max(v - .75, 0) * 4) for v in np.linspace(0, 1, 20)]; tube('keel', np.array(k) @ M.T + o_, .9, hull, 8); part()
    ink = mat('ink', '#02222d', .6, 0., Specular_IOR_Level=.1); text('10:08', 0, -14, 30, 100, ink, 'jost_600', .2, .1); text('WED 30', 0, -66, 30, 17, mat('i2', '#0c4152', .6, 0.), 'jost_600', .1, .05)
    g = np.random.default_rng(9); air = mat('air', '#9fdfe8', .05, 1., Emission_Color='#5fb8c4', Emission_Strength=.10); part('bubbles'); [setattr(ball('b', (-118 + 26 * math.sin(k * 1.3) + g.uniform(-8, 8), -196 + k * 13.5, 20 + 2 * k), g.uniform(1.4, 4.6) * (1 - .03 * k), air, seg=40), 'visible_shadow', False) for k in range(11)]; part()
    sky('#06303c', '#bfeaf2', .7); lamp(318, 60, (3, 3), 6, (.9, 1, 1), see='shine'); lamp(300, 40, (4, 4), 3, (.7, .95, 1), see='matt')


# ---------- 3 a round pool in the evening ----------
def nightpool():
    global GLOW, EXP; GLOW = .25; EXP = .15; picture('pool', 'pool.png', 1.05, 200, -14); st = mat('stone', '#ffffff', .72, 0., Specular_IOR_Level=.25); paint(st, 'stone.png', 262.); noise(st, 60, 5, dist=.006, k=.5); lathe('rim', [(196, -40), (196, -3), (197.2, -.8), (199.5, 0), (262, 0)], st, 720, 25); tl = mat('line', '#0e6f7e', .2, 0., Coat_Weight=1., Emission_Color='#0f8a98', Emission_Strength=.22); lathe('line', [(192, -13.5), (196.2, -4.5)], tl, 720, 0)
    br, lit = mat('br', BRASS, .22, 1.), None
    for q in range(12): x, y, _ = at(q * 30, 217); lit = shine(f'lit{q}', '#ffbf6e', 5. if q == 10 else 2.2); lathe('light', [(0, 3.6), (2.6, 3.3), (4.6, 2.2), (5.4, .2), (5.4, -1)], lit, 40, 0, xy=(x, y)); l = bpy.data.lights.new('p', 'POINT'); l.energy = 5.5 if q == 10 else 2.2; l.color = (1, .66, .32); l.shadow_soft_size = .04; o = bpy.data.objects.new('p', l); o.location = (x * U, y * U, 11 * U); col.objects.link(o)
    pol = mat('pol', '#fff3dc', .25, .35, Coat_Weight=1., Emission_Color='#ffd9a0', Emission_Strength=.12); a = 45.; c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    for d in (-13, 13): P = [(224, 0), (224, 14), (219, 21), (211, 24), (202, 24), (194, 21), (189, 14), (187.5, 0), (187.5, -12)]; q = np.array(P, float); q = np.stack([np.interp(np.linspace(0, 8, 90), range(9), nd_) for nd_ in q.T], 1); q = np.array([q[max(i - 6, 0):i + 7].mean(0) for i in range(90)]); tube('rail', [(r * s + d * c, r * c - d * s, z) for r, z in q], 2.0, pol, 16)
    pe = mat('petal', '#fffdf6', .5, 0., Specular_IOR_Level=.3); hue(pe, 'Emission Color'); psh(pe).inputs['Emission Strength'].default_value = .38; part('flower'); fx, fy = 62., -128.
    for i in range(5):
        A = math.radians(72 * i + 20); V = []
        for u in np.linspace(0, 1, 12):
            for v in np.linspace(-1, 1, 9): L = 17 * u; wd = 7.4 * math.sin(math.pi * min(u * .9 + .06, 1)) ** .8; X, Y = v * wd + 2.2 * u, L; V.append((fx + X * math.cos(A) + Y * math.sin(A), fy - X * math.sin(A) + Y * math.cos(A), 1 + 5.5 * u ** 2 + 1.6 * v * u - 1.4 * (1 - v * v) * u))
        i_, j_ = np.meshgrid(np.arange(11), np.arange(8), indexing='ij'); o = mesh('petal', V, np.stack([i_ * 9 + j_, i_ * 9 + j_ + 9, i_ * 9 + j_ + 10, i_ * 9 + j_ + 1], -1).reshape(-1, 4), pe, 0); tint(o, [mix_ for mix_ in (np.array([1., .74, .12]) * (1 - k) + np.array([1., .985, .93]) * k for k in np.clip(np.repeat(np.linspace(0, 1, 12), 9) * 2.4 - .1, 0, 1))])
    hue(pe); part(); sky('#1b2540', '#5a6c9c', .42); lamp(300, 30, (6, 6), .9, (.62, .72, 1), see='matt'); lamp(318, 45, (4, 4), 1.2, (.7, .8, 1), see='shine'); lamp(335, 66, (6, .6), 4, (.8, .88, 1), see='shine')


# ---------- 4 tock: the arm swings from the hour to the minute ----------
def metronome():
    global EXP; EXP = .38; C = ['#e23a22', '#f2b51d', '#1f8f7a'][look]; wall = mat('wall', C, .62, 0., Specular_IOR_Level=.25); noise(wall, 90, 4, dist=.003, k=.35); lathe('wall', [(0, -34), (262, -34)], wall, 200, 0); body = mat('body', C, .22, 0., Coat_Weight=1., Coat_Roughness=.03); go = mat('go', (1., .74, .38), .15, 1.); pol = mat('pol', STEEL, .10, 1.); cr = mat('cream', '#fbf3e2', .35, 0., Coat_Weight=.5, Coat_Roughness=.1); i = paint(cr, 'scale.png', 240., data=True); x = node(cr, 'MixRGB'); link(cr, i.outputs[0], x.inputs[0]); x.inputs[1].default_value, x.inputs[2].default_value = hexc('#fbf3e2'), hexc('#2a1712'); link(cr, x.outputs[0], psh(cr).inputs['Base Color'])
    T = lambda y: 34 + (140 - y) * .148; win = lambda y: T(y) - 15; f = plate('body', [soft([(-T(-138), -138), (-T(140), 140), (T(140), 140), (T(-138), -138)], 5), soft([(-win(-62), -62), (-win(122), 122), (win(122), 122), (win(-62), -62)], 3)], -33, 15, 3, body, 6); plate('scale', [[(-win(-70) - 2, -70), (-win(130) - 2, 130), (win(130) + 2, 130), (win(-70) + 2, -70)]], -24, 1, .2, cr, 2); [plate('trim', [soft([(-win(-62) - .5, -62.5), (-win(122) - .5, 122.5), (win(122) + .5, 122.5), (win(-62) + .5, -62.5)], 3), soft([(-win(-62) + 1.6, -60.4), (-win(122) + 1.6, 120.4), (win(122) - 1.6, 120.4), (win(-62) - 1.6, -60.4)], 2.4)], -2, 1.6, .7, go, 3)]
    box('foot', -T(-138) - 7, T(-138) + 7, -152, -137, -33, 12, body, 3, 3); box('band', -T(-138) - 7.4, T(-138) + 7.4, -139, -136.6, -20, 12.8, go, .8, .8); mb = mat('marble', '#f7f2ea', .3, 0., Coat_Weight=.6, Coat_Roughness=.08); box('shelf', -262, 262, -166, -152, -34, 48, mb, 2.5, 2.5); lathe('nut', [(0, 9), (5, 9), (6.4, 7.6), (6.4, 0)], go, 60, 25, xy=(0, -100)); tl = bpy.data.objects
    part('arm'); P0 = np.array([0, -58.]); SW = 15.; d = np.array([math.sin(math.radians(SW)), math.cos(math.radians(SW))]); e = np.array([d[1], -d[0]]); q = lambda r, v=0.: P0 + d * r + e * v; tube('rod', [(*q(r), 17) for r in (-6, 236)], 2.3, pol, 24); ball('tip', (*q(238), 17), 4.2, go, seg=40); w = plate('weight', [soft([tuple(q(150, -15)), tuple(q(150, 15)), tuple(q(182, 21)), tuple(q(182, -21))], 3.5)], 9, 5.4, 2.4, go, 6); lathe('screw', [(0, 31), (4.4, 31), (5.2, 30), (5.2, 24)], pol, 60, 25, xy=tuple(q(166))); lathe('hub', [(0, 24), (7, 24), (9, 22), (9, 6)], go, 90, 25, xy=tuple(P0)); lathe('jew', [(0, 25.4), (3, 25), (3.6, 23.6)], mat('ruby', '#c00a34', .05, 0., Coat_Weight=1.), 48, 0, xy=tuple(P0)); part()
    w_ = mat('time', '#fff8ec', .4, 0., Emission_Color='#fff4e2', Emission_Strength=.22); text('10', -150, 4, -33, 118, w_, 'jost_600', 1.2, .6); text('08', 150, 4, -33, 118, w_, 'jost_600', 1.2, .6); text('WED 30', 0, -190, -33, 19, w_, 'jost_600', .4, .2)
    sky('#b9b2ac', '#ffffff', .55); lamp(312, 36, (1.0, 1.0), 175, (1, .95, .87), see='matt', dist=13); lamp(130, 60, (8, 8), .8, (.9, .95, 1), see='matt'); lamp(320, 44, (4.6, 4.4), 4.2, (1, .98, .94), see='shine'); lamp(335, 66, (6, .7), 8, see='shine'); lamp(104, 38, (4.6, 2.4), 2, (.9, .95, 1), see='shine'); lamp(200, 36, (5, 2), 2, (1, .92, .84), see='shine')


# ---------- 5 boom: a drum, and gold dust that shows its sound ----------
def drumhead():
    global EXP; EXP = .45; C = ['#1238c9', '#d8263a', '#0c8a62'][look]; sk = mat('skin', C, .46, 0., Specular_IOR_Level=.35, Sheen_Weight=.15); noise(sk, 30, 6, dist=.004, k=.35); q = np.linspace(0, 1, 40); lathe('skin', [(188 * k, 0) for k in q] + [(191, 1.5), (193, 5)], sk, 400, 0); lathe('wall', [(230, -40), (262, -40)], sk, 200, 0); go, pol = mat('go', (1., .72, .34), .13, 1.), mat('pol', STEEL, .08, 1.); wl = mat('shell', '#fffcf5', .16, 0., Coat_Weight=1., Coat_Roughness=.02)
    lathe('hoop', [(190, 2), (190, 13), (191.4, 15.4), (194, 16.2), (201, 16.2), (203.6, 15.2), (205, 13), (205, -20)], go, 720, 28); lathe('groove', [(196.4, 16.3), (197.2, 15.4), (198, 16.3)], go, 720, 20); lathe('shell', [(205, 4), (212, 4), (227, 2), (231, -3), (233, -12), (233, -40)], wl, 720, 35)
    for i in range(12):
        big = i % 3 == 0; o = put(plate('claw', [soft([(-6, 191), (6, 191), (8, 208), (6.4, 226), (-6.4, 226), (-8, 208)], 3)], 12, 3.4, 1.8, pol, 5), 0, 0, i * 30); x, y, _ = at(i * 30, 216); lathe('bolt', [(0, 27), (3.6, 27), (4.6, 26), (4.6, 20)], go, 6, 5, xy=(x, y)); lathe('ring', [(4.8, 22.5), (6.4, 22.5), (6.9, 21.6), (6.9, 18)], go, 60, 25, xy=(x, y))
    P = load('dust.npy'); g = np.random.default_rng(2); n = len(P); hh = np.array([[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1.]]); F0 = np.array([(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)]); ax = g.normal(size=(n, 3)); ax /= np.linalg.norm(ax, axis=1, keepdims=True); up = np.cross(ax, g.normal(size=(n, 3))); up /= np.linalg.norm(up, axis=1, keepdims=True); R = np.stack([ax, up, np.cross(ax, up)], 1); s = np.exp(g.normal(-.08, .34, n)) * 1.02; z = np.abs(g.normal(0, .8, n)) + .6; far = np.hypot(P[:, 0] - at(MA, 158)[0], P[:, 1] - at(MA, 158)[1]); jump = (far < 52) & (g.uniform(size=n) < .30 * np.exp(-far / 26)); z = np.where(jump, g.exponential(16, n) + 4, z); P = P + np.where(jump[:, None], g.normal(0, 9, (n, 2)), 0); V = np.einsum('ij,njk->nik', hh, R) * s[:, None, None] + np.c_[P, z][:, None]; part('dust'); mesh('dust', V.reshape(-1, 3), (F0[None] + np.arange(n)[:, None, None] * 6).reshape(-1, 3), mat('dust', (1., .78, .34), .26, 1., Emission_Color='#ffb84a', Emission_Strength=.10), 1)
    wo = mat('wood', '#fff4df', .30, 0., Coat_Weight=.7, Coat_Roughness=.06); fe = mat('felt', '#fffaf0', .95, 0., Sheen_Weight=.8, Sheen_Roughness=.4, Specular_IOR_Level=.1); noise(fe, 60, 5, dist=.02, k=.7)
    for nm, a, L, w, hr, z in (('hour', HA, 98, 4.3, 19., 26), ('minute', MA, 158, 3.4, 13.5, 40)): part(nm); stick('shaft', a, -34, L, w * 1.0, w * .72, z, z - 4, wo); ball('butt', at(a, -34, z), w * 1.25, go, seg=40); stick('collar', a, L - hr - 7, L - hr + 3, w * 1.25, w * 1.25, z - 4, z - 4, go); x, y, _ = at(a, L); ball('head', (0, 0, 0), hr, fe, (1, 1.12, .92), seg=64).location = (x * U, y * U, (z - 4) * U)
    part('cap'); lathe('cap', [(0, 52), (6, 51.4), (8.6, 49.4), (9, 46), (9, 22)], go, 96, 30); part(); sky('#8e96b4', '#ffffff', .55); lamp(312, 37, (1.0, 1.0), 170, (1, .955, .89), see='matt', dist=13); lamp(130, 60, (8, 8), .8, (.88, .94, 1), see='matt'); lamp(320, 44, (4.6, 4.4), 4.2, (1, .98, .94), see='shine'); lamp(335, 66, (6, .7), 9, see='shine'); lamp(104, 38, (4.6, 2.4), 2, (.88, .94, 1), see='shine'); lamp(200, 36, (5, 2), 2.2, (1, .92, .84), see='shine')


# ---------- 6 whirr: a brass fan in the summer ----------
def deskfan():
    global EXP; EXP = .50; C = ['#7fd3bf', '#ffb39c', '#9cc3ee'][look]; wall = mat('wall', C, .7, 0., Specular_IOR_Level=.2); noise(wall, 90, 4, dist=.003, k=.3); lathe('wall', [(0, -95), (262, -95)], wall, 200, 0); go = mat('go', (1., .72, .36), .14, 1.); bl = mat('blade', '#fffaf0', .24, 0., Coat_Weight=1., Coat_Roughness=.04)
    part('blades'); nu, nv = 46, 40; u = np.linspace(0, 1, nu)[:, None]; v = np.linspace(-1, 1, nv)[None]
    for i in range(4):
        r = 26 + 156 * u; wd = np.radians(36) * np.sin(np.pi * np.clip(.12 + .80 * u, 0, 1)) ** .55 * (1 - .10 * u); a = np.radians(i * 90 + 14) + v * wd + .30 * u; rr = r - 26 * u ** 3 * np.abs(v) ** 2.4; z = -34 - 30 * v * (1 - .35 * u) + 5 * v ** 2; V = np.stack([rr * np.sin(a), rr * np.cos(a), z + 0 * rr], -1).reshape(-1, 3); q, j = np.meshgrid(np.arange(nu - 1), np.arange(nv - 1), indexing='ij'); o = mesh('blade', V, np.stack([q * nv + j, (q + 1) * nv + j, (q + 1) * nv + j + 1, q * nv + j + 1], -1).reshape(-1, 4), bl, 0); m_ = o.modifiers.new('s', 'SOLIDIFY'); m_.thickness = 1.6 * U
    lathe('hub', [(0, -4), (14, -5), (24, -9), (30, -17), (31, -30), (31, -44)], go, 160, 30); part()
    bow = lambda r: 6 + 34 * math.sqrt(max(1 - (r / 226) ** 2, 0)); lathe('rim', [(214 + 5.5 * math.cos(b), 5.5 * math.sin(b)) for b in np.linspace(0, 6.283, 25)], go, 720, 0); lathe('rim2', [(214 + 5.5 * math.cos(b), -64 + 5.5 * math.sin(b)) for b in np.linspace(0, 6.283, 25)], go, 720, 0); [tube('back', [at(q * 30 + 15, 214, 0), at(q * 30 + 15, 214, -64)], 1.6, go, 10) for q in range(12)]
    for q in range(60):
        big = q % 5 == 0; r0 = 40 if big else 150; tube('wire', [at(q * 6, r, bow(r)) for r in np.linspace(r0, 212, 40)], 2.0 if big else .8, go, 12)
    for R, w in ((150, 1.5), (40, 2.6)): lathe('loop', [(R + w * math.cos(b), bow(R) + w * math.sin(b)) for b in np.linspace(0, 6.283, 17)], go, 480, 0)
    [ball('bead', at(q * 30, 214, 5), 7.4 if q % 3 else 9.5, go, seg=40) for q in range(12)]; en = mat('en', '#fffaf0', .2, 0., Coat_Weight=1., Coat_Roughness=.03); lathe('plate', [(0, 44), (34, 43), (38, 41), (39, 37)], en, 200, 30)
    ink = mat('ink', '#0c2f2b', .2, .4, Coat_Weight=.8, Coat_Roughness=.04); part('hour'); hand('h', HA, 124, 9.6, 48, ink, 30, 4.8); part('minute'); hand('m', MA, 196, 7.8, 56, ink, 34, 4.4); part('cap'); lathe('cap', [(0, 68), (6, 67.4), (8.8, 65.4), (9.2, 62), (9.2, 44)], go, 96, 30); part()
    sky('#a9c4bc', '#ffffff', .6); lamp(312, 40, (.9, .9), 210, (1, .955, .88), see='matt', dist=13); lamp(130, 60, (8, 8), .8, (.9, .96, 1), see='matt'); lamp(320, 44, (4.6, 4.4), 4.4, (1, .98, .94), see='shine'); lamp(335, 66, (6, .7), 9, see='shine'); lamp(104, 38, (4.6, 2.4), 2, (.88, .94, 1), see='shine'); lamp(200, 36, (5, 2), 2.2, (1, .92, .84), see='shine')


# ---------- 7 swoosh: a golden swing before a pink wall in the sun ----------
def swing():
    global EXP; EXP = .34; C = ['#f2648a', '#ff9d3c', '#3f8fe0'][look]; picture('sky', 'sky.png', 1.0, 262, -120); wall = mat('wall', C, .85, 0., Specular_IOR_Level=.15); noise(wall, 22, 6, dist=.012, k=.5); box('wall', -270, 270, -270, 104, -80, -30, wall, 1.5, 1); go = mat('go', (1., .72, .34), .13, 1.); rope = mat('rope', '#fff6e6', .6, 0., Sheen_Weight=.4)
    SW = 24.; P0 = np.array([0., 300.]); d = np.array([math.sin(math.radians(-SW)), -math.cos(math.radians(-SW))]); e = np.array([-d[1], d[0]]); q = lambda r, v=0.: P0 + d * r + e * v; L = 312.; part('swing')
    for v in (-46, 46):
        for k in (0, 1, 2): t = np.linspace(0, 1, 900); b = t * 2 * math.pi * 46 + k * 2.094; X = np.array([q(L * s_ - 8, v) for s_ in t]); tube('rope', np.c_[X[:, 0] + 1.25 * np.cos(b) * e[0], X[:, 1] + 1.25 * np.cos(b) * e[1], 14 + 1.25 * np.sin(b)], 1.45, rope, 8)
        tube('ferrule', [(*q(L - 20, v), 14), (*q(L - 4, v), 14)], 4.0, go, 24); ball('knob', (*q(L + 10, v), 14), 5.2, go, seg=40)
    plate('seat', [soft([tuple(q(L - 5, -62)), tuple(q(L - 5, 62)), tuple(q(L + 6, 62)), tuple(q(L + 6, -62))], 3.5)], -2, 13, 2.6, go, 6); part()
    w_ = mat('time', '#fffaf0', .5, 0., Emission_Color='#fff4e6', Emission_Strength=.2); text('10:08', 0, -112, -29.5, 116, w_, 'jost_600', .8, .5); text('WED 30', 0, -178, -29.5, 20, w_, 'jost_600', .4, .2)
    sky('#cfd6e2', '#ffffff', .55); lamp(314, 42, (.30, .30), 2300, (1, .95, .86), see='matt', dist=13); lamp(130, 60, (8, 8), .5, (.86, .93, 1), see='matt'); lamp(320, 44, (4.6, 4.4), 4.4, (1, .98, .94), see='shine'); lamp(335, 66, (6, .7), 9, see='shine'); lamp(104, 38, (4.6, 2.4), 2.4, (.8, .9, 1), see='shine'); lamp(190, 36, (5, 2), 3, hexc(C)[:3], see='shine')


# ---------- 8 tick: a ball rolls on a round gold railway; it clicks on each of the 60 sleepers ----------
def ballrun():
    global EXP; EXP = .55; C = ['#ffc60a', '#ff7a59', '#46b8a6'][look]; wall = mat('wall', C, .34, 0., Specular_IOR_Level=.35, Coat_Weight=.55, Coat_Roughness=.12); lathe('wall', [(0, -3), (150, -3), (152.5, -2.2), (154, 0), (232, 0), (234, 1), (236, 4), (262, 4)], wall, 720, 20); go, pol = mat('go', (1., .73, .36), .10, 1.), mat('pol', (.96, .965, .97), .015, 1.); ink = mat('ink', '#1a130a', .22, 0., Coat_Weight=.8, Coat_Roughness=.04); r0, r1, rb = 180., 208., 20.5
    for R in (r0, r1): lathe('rail', [(R + 2.7 * math.cos(b), 13 + 2.7 * math.sin(b)) for b in np.linspace(0, 6.283, 29)], go, 720, 0)
    for q in range(60):
        big = q % 5 == 0; put(plate('sleeper', [soft([(-(3.4 if big else 1.5), r0 - (9 if big else 4)), ((3.4 if big else 1.5), r0 - (9 if big else 4)), ((3.4 if big else 1.5), r1 + (9 if big else 4)), (-(3.4 if big else 1.5), r1 + (9 if big else 4))], 1.2)], 5, 1.6 if big else 1.0, 1.1, ink if big else go, 4), 0, 0, q * 6)
        if big: [lathe('foot', [(0, 9.6), (2.0, 9.6), (2.6, 8.8), (2.6, 0)], go, 32, 25, xy=at(q * 6, R)[:2]) for R in (r0 - 5.5, r1 + 5.5)]
        else: lathe('foot', [(1.6, 6), (1.6, -1)], go, 16, 25, xy=at(q * 6, (r0 + r1) / 2)[:2])
    part('ball'); ball('ball', at(SA, (r0 + r1) / 2, 13 + math.sqrt((rb + 2.7) ** 2 - 14 ** 2)), rb, pol, seg=192); part(); text('10:08', 0, 12, -2.6, 118, ink, 'jost_600', 1.4, .8); text('WED 30', 0, -58, -2.6, 22, ink, 'jost_600', .6, .3)
    sky('#cbbf9f', '#ffffff', .60); lamp(312, 38, (.8, .8), 300, (1, .965, .90), see='matt', dist=13); lamp(130, 60, (8, 8), .8, (.92, .96, 1), see='matt'); lamp(320, 44, (4.6, 4.4), 4.0, (1, .98, .94), see='shine'); lamp(335, 66, (6, .7), 9, see='shine'); lamp(104, 38, (4.6, 2.4), 2.2, (.88, .94, 1), see='shine'); lamp(200, 36, (5, 2), 2.4, (1, .92, .84), see='shine')


# ---------- 9 an open chronograph that you read at once ----------
def openchrono():
    global EXP; EXP = .72; gm = mat('ground', ['#fffdf8', '#101418', '#dbe7f2'][look], .6, 0., Specular_IOR_Level=.25); lathe('ground', [(0, -60), (208, -60)], gm, 256, 0); br = satin('bridge', (.94, .945, .955), 520.); go, st = mat('go', (1., .71, .34), .20, 1.), mat('st', (.84, .86, .89), .22, 1.); [turned(m, .7, .003, .3) for m in (go, st)]; pol = mat('pol', STEEL, .07, 1.); red = mat('ruby', '#c00a34', .04, 0., Coat_Weight=1., Emission_Color='#ff1040', Emission_Strength=.14); blue = mat('blue', (.03, .11, .56), .15, 1., Coat_Weight=.5)
    # one hero: the great wheel of the balance at 6. One quiet silver wheel at 12
    x, y = 0., -108.; R = 77.; wheel(x, y, 76, 96, -38, 5, go, 4, 9, 8, turn=32, s=5.); put(plate('balance', [circ(R - 6), circ(R - 14)], -31, 2.6, 1.6, go, 5), x, y); [lathe('weight', [(0, -22.6), (2.6, -22.8), (3.4, -23.8), (3.4, -30)], pol, 32, 25, xy=(x + (R - 10) * math.sin(math.radians(a)), y + (R - 10) * math.cos(math.radians(a)))) for a in range(2, 362, 30)]
    t = np.linspace(0, 1, 1200); rr = 8 + 38 * t; b = t * 2 * math.pi * 11; tube('hair', np.stack([x + rr * np.sin(b), y + rr * np.cos(b), np.full(1200, -19.)], 1), .62, mat('hair', (.06, .18, .80), .2, 1.), 6)
    wheel(0, 104, 62, 80, -46, 4, st, 6, 9, 5.5, turn=4, s=3.6); wheel(0, 104, 17, 18, -38, 6, go, 0, 7, 4); tube('arbor', [(0, 104, -60), (0, 104, -8)], [2.6, 1.8], pol, 20)
    # the bridge: one calm line of steel that carries the hands and the two small dials
    e = lambda r, a: np.array(at(a, r)[:2]); fr = [circ(206, 360), circ(197, 360)]; plate('frame', fr, -14, 3, 1.4, br, 6); H = 78.
    arch = lambda s_: [(-200, 11 * s_)] + [(-200 + 400 * v, s_ * (11 - 3.5 * math.sin(math.pi * v))) for v in np.linspace(.02, .98, 60)] + [(200, 11 * s_)]; plate('beam', [soft(arch(1) + arch(-1)[::-1], 2), circ(38, 120, -104, 0), circ(38, 120, 104, 0), circ(9, 60)], -14, 3, 1.4, br, 6)
    for yc, r0, r1 in ((-108., 83., 90.), (104., 68., 74.)): put(plate('hoop', [circ(r1, 240), circ(r0, 240)], -13.9, 2.9, 1.5, br, 6), 0, yc)
    plate('hub', [circ(24, 90), circ(9, 60)], -13.2, 2.9, 1.5, br, 6)
    for a in (128, 232): x_, y_, _ = at(a, 86.5); screw(x_, y_ - 108, -3.5, 3.6, blue, a)
    put(plate('cock', [soft([(-6.5, 199), (6.5, 199), (4.6, 150), (4.6, 100), (-4.6, 100), (-4.6, 150)], 2), ], -13.8, 2.8, 1.4, br, 5), 0, 0, 0); lathe('eye12', [(6, -12), (6, -3.6), (7.2, -2.8), (13, -2.8), (14.4, -4), (14.4, -12)], br, 90, 25, xy=(0, 104)); jewel(0, 104, -2.6, 6., go, red); put(plate('cock6', [soft([(-6.5, 199), (6.5, 199), (4.6, 150), (4.6, 108), (-4.6, 108), (-4.6, 150)], 2)], -13.8, 2.8, 1.4, br, 5), 0, 0, 180); lathe('eye6', [(6, -12), (6, -3.6), (7.2, -2.8), (13, -2.8), (14.4, -4), (14.4, -12)], br, 90, 25, xy=(0, -108)); jewel(0, -108, -2.6, 6., go, red); screw(0, 180, -3.6, 5.2, blue, 60); screw(0, -180, -3.6, 5.2, blue, 10)
    for s_, f, v in ((-1, 'sub9.png', -120 + 240 * .78), (1, 'sub3.png', -120 + 240 * .64)):
        en = mat('en', '#fdfbf6', .22, 0., Coat_Weight=1., Coat_Roughness=.03); inked(en, f, '#10141c'); [n for n in en.node_tree.nodes if n.bl_idname == 'ShaderNodeMapping'][0].inputs['Scale'].default_value = (5.05 / 4.8, 5.05 / 4.8, 1); lathe('sub', [(0, -4), (47.4, -4)], en, 200, 0).location = (s_ * 104 * U, 0, 0); lathe('lip', [(47, -6), (47.2, -2), (48.6, -.6), (50.6, -.6), (52, -2), (52, -14)], pol, 240, 25, xy=(s_ * 104, 0)); part('sub'); a = math.radians(v); tube('needle', [(s_ * 104 - 8 * math.sin(a), -8 * math.cos(a), -1), (s_ * 104 + 33 * math.sin(a), 33 * math.cos(a), -1)], [1.7, .7], blue, 10); lathe('nc', [(0, 1.6), (3, 1.2), (3.8, -.4), (3.8, -4)], blue, 40, 25, xy=(s_ * 104, 0)); part()
    ring = mat('ring', '#fbf9f4', .25, 0., Coat_Weight=1., Coat_Roughness=.04); inked(ring, 'ink.png', '#14161c'); lathe('step', [(205, -12), (205, 2), (206.4, 3.6), (209, 4.2), (210.6, 3.2)], pol, 720, 25); lathe('ring', [(210, 0), (211, 3), (233, 3), (235, 4.6), (262, 4.6)], ring, 720, 25); nv = mat('nv', (.010, .040, .27), .12, 1., Coat_Weight=.6, Coat_Roughness=.03)
    for q in range(12): a, b = (3.2, 24) if q % 3 else (4.6, 28); put(plate('i', [soft([(-a, 236 - b - 4), (a, 236 - b - 4), (a, 230), (-a, 230)], 1)], 3.4, 1.5, 1., nv, 4), 0, 0, q * 30) if q else [put(plate('i', [soft([(o - 2.7, 204), (o + 2.7, 204), (o + 2.7, 230), (o - 2.7, 230)], 1)], 3.4, 1.5, 1., nv, 4), 0, 0) for o in (-4.2, 4.2)]
    lum = mat('lum', '#fffdf4', .4, 0.)
    for nm, a, L, w, z in (('hour', HA, 122, 9.5, 14), ('minute', MA, 198, 8., 24)): part(nm); put(plate('hand', [soft([(-w * .5, -30), (w * .5, -30), (w * .55, 10), (w, L * .72), (0, L), (-w, L * .72), (-w * .55, 10)], 1.4)], z, 1.2, 1.4, nv, 5), 0, 0, a); put(plate('lume', [soft([(-w * .28, L * .34), (w * .28, L * .34), (w * .52, L * .72), (0, L * .90), (-w * .52, L * .72)], 1.)], z + 4.6, .3, .3, lum, 2), 0, 0, a)
    part('second'); rd = mat('rd', '#ff4a1c', .3, 0., Coat_Weight=.6); stick('s', SA, -52, 206, 1.7, .8, 34, 34, rd, 12); lathe('scap', [(0, 40), (5, 39.6), (7.6, 38), (8, 35), (8, 12)], pol, 96, 30); part()
    dome(.9); sky('#3a3d44', '#ffffff', .66); lamp(316, 37, (1.3, 1.3), 90, (1, .965, .91), see='matt'); lamp(130, 60, (8, 8), 1.6, (.84, .91, 1), see='matt'); lamp(320, 44, (4.6, 4.4), 4.6, (1, .98, .94), see='shine'); lamp(330, 64, (6, .6), 10, see='shine'); lamp(104, 38, (4.6, 2.4), 1.8, (.86, .93, 1), see='shine'); lamp(190, 40, (5, 2), 2.2, (1, .92, .82), see='shine')
