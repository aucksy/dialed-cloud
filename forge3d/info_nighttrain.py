"""NIGHT TRAIN: the window of a sleeping car. A wide land goes by in depths, with the true light of the hour. On the table a glass of tea that stays level. At the new minute: a tunnel, half a second of dark, the lamp in the glass, and out again with the new time."""
exec(compile(open(os.path.join(HERE, 'info_w2kit.py'), encoding='utf8').read(), 'info_w2kit.py', 'exec'), globals())
LEAN, SWING, GLOW, EXP, GLASS = 9., 18., .22, .16, True
L = look; W = {'e': []}
DAWN = [dict(sky=('#ffc79a', '#e59a94', '#3d5288'), k=.75, sun=(104, 9, 7.5, (1, .46, .27)), haze='#b98fa4', hz=.50, near=(.55, .60, .95), win=6.), dict(sky=('#d5e8f2', '#9cc8e8', '#2c6cb4'), k=.9, sun=(130, 42, 3.6, (1, .95, .86)), haze='#a9c8dd', hz=.45, near=(1, 1, 1), win=0.), dict(sky=('#ffb45e', '#e0765a', '#33376b'), k=.6, sun=(70, 5, 5., (1, .42, .16)), haze='#a8606a', hz=.5, near=(.62, .5, .66), win=8.), dict(sky=('#3a5070', '#22355a', '#0a1228'), k=.55, sun=(140, 35, .35, (.6, .75, 1)), haze='#2a3d5c', hz=.5, near=(.5, .62, 1), win=14.)][L]
HZ = -10.                                                                       # the horizon on the dial


def far():
    d = np.load(os.path.join(prep, 'nt_far.npz')); X, Y, Z = d['X'], d['Y'], d['Z']; gx, gy = np.gradient(Z, X[1, 0] - X[0, 0], Y[0, 1] - Y[0, 0]); s = np.hypot(gx, gy); nz = np.random.default_rng(1).normal(size=Z.shape); top = np.percentile(Z, 99.5); snow = np.clip((Z / top - .40 + .03 * nz - .22 * np.clip(s - .45, 0, 1)) * 9, 0, 1)[..., None]; wood_ = np.clip((.27 - Z / top + .02 * nz) * 12, 0, 1)[..., None]; c = np.array([.13, .12, .14]) * (1 + .12 * nz[..., None]); c = c * (1 - snow) + np.array([.80, .83, .90]) * snow; c = c * (1 - wood_) + np.array([.018, .040, .030]) * wood_
    land('alps', X, Y, Z, c, hazed(painted('alps'), DAWN['haze'], 2200, 7600, DAWN['hz'])); m = mat('lake', '#0a1822', .045, 0., Specular_IOR_Level=.9); noise(m, 1.2, 3., (.5, 5., 1), .012, .16); mesh('lake', [(-4000, 300, 0), (4000, 300, 0), (4000, 4200, 0), (-4000, 4200, 0)], [(0, 1, 2, 3)], m, 0); heaven(*DAWN['sky'], DAWN['k'], (0., .09, .32)); sun(*DAWN['sun'][:3], DAWN['sun'][3], 1.)


def height(d, x, y): X, Y, Z = d['X'], d['Y'], d['Z']; i = np.clip(((x - X[0, 0]) / (X[1, 0] - X[0, 0])).astype(int), 0, X.shape[0] - 1); j = np.clip(((y - Y[0, 0]) / (Y[0, 1] - Y[0, 0])).astype(int), 0, X.shape[1] - 1); return Z[i, j]


def house(x, y, z, s, a, wall, roof, lit, chim=True):
    """a small farm house with warm windows"""
    M = Matrix.Translation(Vector((x, y, z)) * U) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Scale(s, 4); w, d, h, t = 30, 18, 18, 15
    O = [facet('wall', [(-w, -d, -6), (w, -d, -6), (w, d, -6), (-w, d, -6), (-w, -d, h), (w, -d, h), (w, d, h), (-w, d, h), (-w, 0, h + t), (w, 0, h + t)], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 8, 7, 7), (5, 6, 9, 9)], wall, 1), mesh('roof', [(-w - 4, -d - 4, h - 3), (w + 4, -d - 4, h - 3), (w + 4, 0, h + t + 1), (-w - 4, 0, h + t + 1), (-w - 4, d + 4, h - 3), (w + 4, d + 4, h - 3)], [(0, 1, 2, 3), (3, 2, 5, 4)], roof, 1)]
    for q in (-19, -6, 8, 20): O.append(mesh('win', [(q - 3.4, -d - .4, 4), (q + 3.4, -d - .4, 4), (q + 3.4, -d - .4, 12), (q - 3.4, -d - .4, 12)], [(0, 1, 2, 3)], lit, 1))
    for o in O: o.matrix_world = M @ o.matrix_world


def mid():
    d = np.load(os.path.join(prep, 'nt_mid.npz')); g = np.random.default_rng(6); X, Y, Z = d['X'], d['Y'], d['Z']; t = np.array(DAWN['near']); n = g.normal(size=Z.shape)[..., None]; hz = hazed(painted('mid'), DAWN['haze'], 1000, 3900, .72); land('mid', X, Y, np.where(Z < -1, -30, Z), np.array([.050, .085, .035]) * (1 + .15 * n), hz); leaf = hazed(leafmat('leaf', .2), DAWN['haze'], 1000, 3900, .72); bark = mat('bark', '#1b1411', .9); T = [tree(f'p{i}', leaf, bark, 'pine', 1500, (.008, .022, .016), (.040, .080, .045), i) for i in range(3)]
    x, y = g.uniform(-1950, 1950, 5200), g.uniform(1300, 2450, 5200); z = height(d, x, y); ok = (z > 1) & (g.random(5200) < .25 + .75 * (np.sin(x / 140) + np.sin(y / 90 + x / 300) > -.3)); x, y, z = x[ok], y[ok], z[ok]
    for i in range(3): plant(T[i], [(x[k], y[k], z[k], g.uniform(.28, .5), g.uniform(0, 6)) for k in range(i, len(x), 3)])
    lit = light('lit', '#ffb25a', DAWN['win']) if DAWN['win'] else mat('lit', '#26323c', .2); w, r = mat('w', '#8d8478', .9), mat('r', '#4b2a22', .8); k = 0
    for q in np.argsort(y):                                                     # five houses on the shore
        if 1 < z[q] < 9 and abs(x[q]) < 1500 and k < 7 and g.random() < .2: house(x[q], y[q] - 30, z[q] + 2, g.uniform(.5, .7), g.uniform(-.5, .5), w, r, lit); k += 1
    heaven(*DAWN['sky'], DAWN['k'] * 2.1, (0., .09, .32)); sun(DAWN['sun'][0], DAWN['sun'][1], DAWN['sun'][2] * (.12 if L == 0 else .9), DAWN['sun'][3], 2.)


def near():
    d = np.load(os.path.join(prep, 'nt_near.npz')); g = np.random.default_rng(8); X, Y, Z = d['X'], d['Y'], d['Z']; n = g.normal(size=Z.shape)[..., None]; s = (np.sin(X / 60 + Y / 25) + np.sin(Y / 31))[..., None]; land('near', X, Y, Z, np.array([.075, .115, .035]) * (1 + .10 * n + .16 * s), painted('near')); leaf, grass, bark = leafmat('leaf2', .25), leafmat('grass2', .3), mat('bark', '#241a14', .9); k = 30000; x, y = g.uniform(-1200, 1200, k), 600 + 1000 * g.random(k) ** 1.4; blades('grass', x, y, height(d, x, y), g.uniform(6, 15, k), 1.5, np.array([[.075, .12, .035]]) * g.uniform(.6, 1.5, (k, 1)), grass)
    T = [tree(f'r{i}', leaf, bark, 'round', 15000, (.012, .030, .012), (.085, .135, .035), 11 + i) for i in range(3)] + [tree('pp', leaf, bark, 'pine', 9000, (.008, .024, .016), (.05, .09, .045), 31)]
    P = [(-1010, 1250, 1.45, 0), (-930, 1330, 1.2, 1), (-620, 1380, 1.5, 3), (-560, 1420, 1.25, 3), (-215, 1290, 1.5, 2), (30, 1400, .95, 1), (330, 1300, 1.55, 0), (430, 1390, 1.3, 1), (720, 1350, 1.5, 3), (770, 1420, 1.2, 3), (850, 1400, 1.35, 3), (1080, 1300, 1.3, 2)]
    for i in range(4): plant(T[i], [(p[0], p[1], float(height(d, np.array([p[0]]), np.array([p[1]]))[0]) - 2, p[2] * .5, g.uniform(0, 6)) for p in P if p[3] == i] + [(x_, y_, float(height(d, np.array([x_]), np.array([y_]))[0]) - 6, g.uniform(.16, .34), g.uniform(0, 6)) for x_, y_ in zip(g.uniform(-1150, 1150, 9), g.uniform(950, 1400, 9)) if i < 3])
    f = mat('fence', '#6a5b4c', .9); xs = np.arange(-1150, 1151, 46.); ys = 905 + 22 * np.sin(xs / 210); zs = height(d, xs, ys)
    for a, b, c in zip(xs, ys, zs): tube('post', [(a, b, c - 4), (a + g.normal(0, 1), b, c + 30)], 1.9, f, 6)
    for h in (14, 25): tube('rail', [(a, b, c + h) for a, b, c in zip(xs, ys, zs)], 1.1, f, 5)
    heaven(*DAWN['sky'], DAWN['k'] * 3., (0., .09, .32)); sun(DAWN['sun'][0], max(12, DAWN['sun'][1]), DAWN['sun'][2] * (.16 if L == 0 else .9), DAWN['sun'][3], 2.)


def build():
    f = lambda w, k=748.: 2 * math.degrees(math.atan(w / 2 / k)); bake('nt_far.png', 1740, 600, 48, far, (0, 0, 60), f(580), .47); bake('nt_mid.png', 2500, 500, 40, mid, (0, 0, 60), f(1000), .55); bake('nt_near.png', 3600, 640, 40, near, (0, 0, 56), f(1600, 1500.), .62); part('')
    _, e = screen('sky', 'nt_sky.png', 520, 281, 0, 109.5, -130, False); W['e'].append(e); S = lambda n, fi, w, h, hz, z, **q: W['e'].append(screen(n, fi, w, h, 0, HZ - hz * h + h / 2, z, **q)[1])
    part('far'); S('far', 'nt_far.png', 580, 200, .47, -120); part('mist'); W['e'].append(screen('mist', 'nt_mist.png', 900, 34, 0, HZ + 5, -112)[1]); part('mid'); S('mid', 'nt_mid.png', 1000, 200, .55, -90, k=1.8); part('near'); S('near', 'nt_near.png', 1600, 284.4, .62, -55, k=2.9)
    part('pole'); m, o = bare('pole'); c, s = node(m, 'TexCoord'), node(m, 'SeparateXYZ'); link(m, c.outputs['Object'], s.inputs[0]); a = calc(m, 'MINIMUM', 1., calc(m, 'MULTIPLY', calc(m, 'MAXIMUM', calc(m, 'SUBTRACT', 1., calc(m, 'DIVIDE', calc(m, 'ABSOLUTE', s.outputs[0]), .085)), 0.), 1.7)); r = node(m, 'RGB'); r.outputs[0].default_value = hexc(('#2a2530', '#4a4038', '#241a20', '#070b14')[L]); W['e'].append(shown(m, o, r.outputs[0], calc(m, 'MULTIPLY', a, .9))); card('pole', 20, 420, 0, 40, -40, m); part('wire'); w = light('wire', ('#3a3648', '#50565c', '#33222c', '#0a101c')[L], 1.); W['w'] = w
    for y0 in (196, 187): tube('wire', [(x, y0 + 26 * (((x % 900) - 450) / 450) ** 2 - 22, -41) for x in np.linspace(-900, 1800, 200)], .42, w, 5)
    part('sheen'); m, o = bare('sheen'); c, s = node(m, 'TexCoord'), node(m, 'SeparateXYZ'); link(m, c.outputs['Object'], s.inputs[0]); d_ = calc(m, 'ADD', s.outputs[0], calc(m, 'MULTIPLY', s.outputs[1], -.55)); band = lambda x0, wd: calc(m, 'MINIMUM', 1., calc(m, 'MULTIPLY', calc(m, 'MAXIMUM', calc(m, 'SUBTRACT', 1., calc(m, 'DIVIDE', calc(m, 'ABSOLUTE', calc(m, 'SUBTRACT', d_, x0 * U)), wd * U)), 0.), 4.)); r = node(m, 'RGB'); r.outputs[0].default_value = hexc('#fff1e0'); shown(m, o, r.outputs[0], calc(m, 'MULTIPLY', calc(m, 'ADD', band(-30, 42), band(44, 14)), .07)); card('sheen', 1000, 420, 0, 40, -9, m)      # the light of the lamp on the window glass
    part('tunnel'); card('black', 1500, 560, 0, 0, -30, light('tun', '#050506', 1.)); st = mat('stone', '#3a3634', .9)
    part('mirror'); m, o = bare('mirror'); i, _ = image(m, 'nt_lamp.png', 480, 480, 0, 0, -12); W['m'] = shown(m, o, i.outputs[0], None, 1.); card('mirror', 480, 480, 0, 0, -12, m)
    inside()


def board(x0, x1, y0, y1, z, h, m, n='board', r=3): return plate(n, [rr(x1 - x0, y1 - y0, r, (x0 + x1) / 2, (y0 + y1) / 2)], z, h, m, 1.6, 4)


def inside():
    part(''); wd, wt = wood('wood', '#5a2c14', '#a8642f', 90, 1.1, .6), wood('table', '#6a3518', '#b9743a', 0, .9, .8); br = brushed('brass', BRASS, .22); pol = metal('pol', (.95, .74, .38), .14)
    R = 217.; t = np.linspace(math.radians(-26), math.radians(206), 220); hole = [(R * math.cos(a), R * math.sin(a)) for a in t]; rim = [(.985 * R * math.cos(a), .985 * R * math.sin(a), 15) for a in t]; plate('frame', [disc(246, n=300), hole], -6, 20, wd, 3.5, 5); tube('trim', rim, 2.1, pol, 12)
    for a in (-52, 0, 52): x, y, _ = at(a, 228.5); lathe('screw', [(0, 15.2), (3.6, 15.1), (4.3, 14)], pol, 40, xy=(x, y))
    board(-260, 260, -113, -91, 0, 46, wt, 'top', 5); tube('edge', [(-250, -114.5, 43), (250, -114.5, 43)], 2.3, pol, 14); board(-260, 260, -260, -115, 0, 38, wd, 'front', 1)
    # plates
    eng, wh = mat('engraved', '#24160a', .5), matte('white', '#fbf5e6', .4); en = gloss('enamel', ('#1f4f49', '#1f4f49', '#1f4f49', '#1f4f49')[L], .06); F_ = 'barlowsemicondensed_700'; cr = gloss('cream', '#f7ead0', .07); hr = gloss('hr', '#b8301f', .1)
    def brass(x, y, w, s, t, dx=0.): plate('pl', [rr(w, 42, 7, x, y)], 38, 3., pol, 1.4, 4); plate('pe', [rr(w - 5, 37, 5, x, y)], 40, 3., cr, 1.3, 5); sign(s, x - w / 2 + 20 + dx, y, 42.8, 23, eng if s != 'heart' else hr, .5, .1); text(t, x + 12 + dx, y - .5, 43, 30, eng, F_, .3, .05)
    brass(-107, -150, 82, 'heart', '68', 1); brass(107, -150, 90, 'battery', '78%', 2)
    plate('rimp', [rr(120, 42, 7, -3, -150)], 38, 3., pol, 1.4, 4); plate('en', [rr(115, 37, 5, -3, -150)], 40, 3., cr, 1.3, 5); sign('steps', -42, -150, 42.8, 27, eng, .5, .1); text('6,432', 11, -150.5, 43, 32, eng, F_, .3, .05)
    # the time, as light on the glass
    W['t'] = lt = light('time', '#fffdf6', 1.25)
    for v, t in (('old', '10:08'), ('new', '10:09')): part(v); o = text(t, 12, 98, -4, 154, lt, 'outfit_600', .2, 0.); e = text(t, 12, 98, -5.6, 154, pol, 'outfit_600', .2, 1.3, 0.); e.visible_shadow = False; o.visible_shadow = o.visible_diffuse = False
    # the ticket
    part(''); pa = grain(matte('ticket', '#f6e6c4', .8), 60, .08); ink, red = matte('ink', '#2b2622', .7), matte('red', '#b23a2a', .7); part('ticket'); x, y, a = 112, -57, -6; P = rr(142, 66, 4); notch = [p for p in P]; plate('ticket', [shift(P, x, y, a)], 30, 1.1, pa, .4); q = lambda dx, dy: shift([(dx, dy)], x, y, a)[0]
    for t, dx, dy, s, m, fo in (('WED 17 JUN', 8, 14, 25, ink, 'barlowsemicondensed_700'), ('Lunch 12:30', 8, -13, 25, red, 'barlowsemicondensed_700')): o = text(t, *q(dx, dy), 31.2, s, m, fo, .05, 0.); o.rotation_euler = (0, 0, math.radians(-a))
    for k in range(-4, 5): X, Y = q(-60, k * 6.6); lathe('dot', [(0, 31.35), (1.5, 31.3), (1.5, 30)], mat('dot', '#4a3a28', .9), 14, xy=(X, Y))
    tea(-116, -90.5, 14); curtain()
    part(''); sky('#5a3c28', '#a5a6b8', .8); lamp(318, 46, (3.4, 3), 24., (1, .80, .58), see='matt'); lamp(40, 40, (6, 3), 6., (.78, .84, 1), see='matt'); lamp(322, 44, (3.6, 2.2), 4.5, (1, .84, .62), see='shine'); lamp(350, 62, (7, .7), 7., (1, .9, .78), see='shine'); lamp(88, 36, (3, 4), 1.6, (.9, .86, 1), see='shine'); lamp(190, 30, (6, 1.4), 1.2, (1, .8, .6), see='shine')


def tea(x, y, z):
    gl = mat('glass', '#ffffff', .0, 0., Transmission_Weight=1., IOR=1.28); te = mat('tea', '#f08a34', .0, 0., Transmission_Weight=1., IOR=1.16, Emission_Color=hexc('#d2601c'), Emission_Strength=.06); si = metal('silver', (.93, .88, .80), .16); R = 29.; part('teaglass'); spun('glass', [(0, y + 5), (23, y + 5), (26, y + 9), (R, y + 92), (R - .3, y + 93.5), (R - 1.4, y + 93.2), (R - 2., y + 91), (24.2, y + 11.5), (21, y + 8), (0, y + 8)], gl, x, 0, z + 30, 96, 60)
    k = [(0, y + 8.6), (20.6, y + 8.6), (23.8, y + 12)] + [(23.9 + (h - 12) * .0365, y + h) for h in np.linspace(14, 70, 9)]; W['tea'] = o = spun('tea', k + [(r, y + 70) for r in np.linspace(25.9, .01, 7)], te, x, 0, z + 30, 96, 60); n = 96; W['rest'] = np.array([v.co[:] for v in o.data.vertices], np.float32); W['top'] = np.arange(len(W['rest'])) >= n * 10; W['tx'] = x
    part('holder'); r = lambda h: 24.5 + (h - 5) * .0365 + 2.2; spun('foot', [(0, y), (29, y), (30, y + 1.4), (29, y + 3.4), (r(5), y + 5.5), (r(5) + .8, y + 10), (r(5) - .6, y + 10.5), (0, y + 6)], si, x, 0, z + 30, 96); spun('ring', [(r(46) - .6, y + 45), (r(46) + 1.4, y + 45.6), (r(46) + 1.6, y + 49.5), (r(46) - .6, y + 50)], si, x, 0, z + 30, 96); spun('ring2', [(r(28) - .4, y + 27), (r(28) + .7, y + 27.4), (r(28) + .7, y + 29), (r(28) - .4, y + 29.4)], si, x, 0, z + 30, 96)
    for i in range(14):
        a0 = i * 2 * math.pi / 14
        for s in (-1, 1): tube('bow', [(x + (r(10 + 36 * q) + .3) * math.cos(a0 + s * .224 * math.sin(math.pi * q * 2)), y + 10 + 36 * q, z + 30 + (r(10 + 36 * q) + .3) * math.sin(a0 + s * .224 * math.sin(math.pi * q * 2))) for q in np.linspace(0, 1, 15)], .75, si, 6)
    a = np.linspace(-1.45, 1.45, 30); tube('ear', [(x + r(30) + 17 * math.cos(t) - 1.5, y + 29 + 17 * math.sin(t), z + 30) for t in a], 2.1, si, 12); part('steam'); W['steam'] = steam('steam', 54, 72, x, y + 122, z + 30, 1.9)


def curtain():
    """heavy cloth in folds, tied a little in the middle"""
    part('curtain'); a, b = 220, 70; u, v = np.meshgrid(np.linspace(0, 1, a), np.linspace(0, 1, b), indexing='ij'); Y = 226 - v * 346; w = 74 - 20 * np.exp(-((v - .70) / .20) ** 2) + 4 * v; X = -240 + u * w; Z = 24 + 7.5 * np.sin(u * 2 * math.pi * 5.2 + .5 * np.sin(v * 5)) + 2. * np.sin(u * 2 * math.pi * 11 + 2 * v); c = matte('cloth', '#2c6a5f', .75, .5); noise(c, 130, 2., (1, 1, 1), .003, .2); i, j = np.meshgrid(np.arange(a - 1), np.arange(b - 1), indexing='ij'); k = (i * b + j).ravel(); o = mesh('curtain', np.stack([X, Y, Z], -1).reshape(-1, 3), np.stack([k, k + 1, k + b + 1, k + b], -1), c, 0); W['cur'] = (o, np.stack([X, Y, Z], -1).reshape(-1, 3) * U, (v ** 1.4 * (1 - .75 * np.exp(-((v - .74) / .10) ** 2))).ravel())
    g = metal('tie', (.95, .74, .38), .2); tube('tie', [(-244 + q * 64, -18 - 3 * math.sin(q * 3.1), 33 + 4 * math.sin(q * 3.1)) for q in np.linspace(0, 1, 20)], 3., g, 10)


def pose(n):
    w, t, new = n.w, n.t - 36., n.new; t = n.t - 60 if n.t > 50 else t; move('far', x=1.6 * t); move('mist', x=5. * t); move('mid', x=15. * t + 40); move('near', x=-60 + 150 * t); move('sheen', x=-40 + 150 * w, show=not -.3 < new < .2); p = ((n.t * 330 + 600) % 900) - 450; move('pole', x=p); move('wire', x=p - 450)
    k = min(1, max(0, (new + .42) / .86)); dark = ease((new + .30) / .12) * (1 - ease((new - .20) / .12)); move('tunnel', x=-1100 + 2200 * k if 0 < k < 1 else 3000, show=0 < k < 1); W['m'].inputs[1].default_value = 1.; move('mirror', x=6 * w, show=dark > .5)
    move('old', show=new < 0); move('new', show=new >= 0); shine(W['t'], 1.25 + .5 * math.exp(-max(0, new) * 3) * (new > 0)); lag = late(n, .10); tilt = math.radians(-15 * lag + 2.5 * spring(new + .3) + .7 * math.sin(n.t * 5.1)); o = W['tea'].data; V = W['rest'].copy(); q = W['top']; V[q, 1] += (V[q, 0] - W['tx'] * U) * math.tan(tilt); o.vertices.foreach_set('co', V.ravel()); o.update()
    o, V, s = W['cur']; V = V.copy(); V[:, 0] += s * U * (15 * late(n, .18) + 1.6 * math.sin(n.t * 2.4) + 7 * spring(new + .3, 1.1)); o.data.vertices.foreach_set('co', V.astype(np.float32).ravel()); o.data.update(); W['steam'].id_data.nodes['E'].inputs[1].default_value = 1 - .8 * dark; W['steam'].inputs['Location'].default_value = (.3 * lag, -.3 * n.t, .1 * n.t)
