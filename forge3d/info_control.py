"""CONTROL ROOM: the monitors of a space centre from 1970. Each glass tube in its own cream housing glows in its own colour and shows a small living picture: the heart curve runs, the man walks, the rain falls. The window of the room shines in every curved glass; the wrist lets it slide."""
LEAN, SWING, GLOW, EXP = 9., 30., .34, .5
CREAM = ['#f0e6d0', '#c9d4cf', '#d9704a', '#3a3d42'][look]
COL = dict(time='#ffe3a6', heart='#ff6f5c', temp='#ffb02e', steps='#63f2b0', mail='#ffb02e', rain='#5cb8ff', battery='#a9ee5a', event='#dfeaff', date='#dfeaff')
GAP, RO = 6., 229.
#         name      x0   x1    y0   y1
CELLS = dict(time=(-240, 240, -65, 65), heart=(-240, -64, 65, 150), temp=(-64, 64, 65, 150), steps=(64, 240, 65, 150), mail=(-240, -64, -150, -65), rain=(-64, 64, -150, -65), battery=(64, 240, -150, -65), event=(-240, 240, 150, 240), date=(-240, 240, -240, -150))
TUBE, SCREEN = {}, {}


def cell(b, d, r, n=200):
    """the outline of one housing: its field of the round wall, d smaller on each side, with round corners r"""
    x0, x1, y0, y1 = [v + s * (GAP / 2 + d + r) if abs(v) < 239 else v for v, s in zip(b, (1, -1, 1, -1))]; R = RO - d - r; a = np.linspace(0, 2 * math.pi, 1440, endpoint=False); q = [(R * math.cos(t), R * math.sin(t)) for t in a]; q = [p for p in q if x0 <= p[0] <= x1 and y0 <= p[1] <= y1]
    for x in (x0, x1):
        if abs(x) < R: q += [(x, y) for y in (-math.sqrt(R * R - x * x), math.sqrt(R * R - x * x), y0, y1) if y0 - 1e-6 <= y <= y1 + 1e-6 and x * x + y * y <= R * R + 1e-3]
    for y in (y0, y1):
        if abs(y) < R: q += [(x, y) for x in (-math.sqrt(R * R - y * y), math.sqrt(R * R - y * y)) if x0 - 1e-6 <= x <= x1 + 1e-6]
    P = np.array(q); t = np.linspace(0, 2 * math.pi, n, endpoint=False); u = np.column_stack([np.cos(t), np.sin(t)]); return P[np.argmax(P @ u.T, 0)] + r * u


CEN = dict(event=(0, 176), date=(0, -176))


def dome(n, P, c, kx, ky, m):
    """a glass that is curved like a ball: the light of the window keeps its form in it"""
    P, c = np.array(P)[:, :2], np.array(c, float); V = []
    for q in np.linspace(1, 0, 25): W = c + (P - c) * max(q, 1e-3); d = W - c; V.append(np.column_stack([W, 14.5 - kx * d[:, 0] ** 2 - ky * d[:, 1] ** 2]))
    k = len(P); i, j = np.meshgrid(np.arange(24), np.arange(k), indexing='ij'); j2 = (j + 1) % k; return mesh(n, np.concatenate(V), np.stack([i * k + j, i * k + j2, (i + 1) * k + j2, (i + 1) * k + j], -1).reshape(-1, 4), m, 0)


def lines(n):
    """the lines of the tube: thin dark stripes, open between them"""
    m = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; t.nodes.remove(t.nodes['Principled BSDF']); c, s, k, w, r, a, b, x = node(m, 'TexCoord'), node(m, 'SeparateXYZ'), node(m, 'Math', operation='MULTIPLY'), node(m, 'Math', operation='SINE'), node(m, 'MapRange'), node(m, 'BsdfTransparent'), node(m, 'BsdfDiffuse'), node(m, 'MixShader'); k.inputs[1].default_value = 2 * math.pi / (3.6 * U); b.inputs[0].default_value = (.004, .005, .006, 1)
    for i, v in zip((1, 2, 3, 4), (-.2, 1., 0., .58)): r.inputs[i].default_value = v
    link(m, c.outputs['Object'], s.inputs[0]); link(m, s.outputs[1], k.inputs[0]); link(m, k.outputs[0], w.inputs[0]); link(m, w.outputs[0], r.inputs[0]); link(m, r.outputs[0], x.inputs[0]); link(m, a.outputs[0], x.inputs[1]); link(m, b.outputs[0], x.inputs[2]); link(m, x.outputs[0], next(o for o in t.nodes if o.bl_idname == 'ShaderNodeOutputMaterial').inputs[0]); return m


def words(t, x, y, size, m, font='sairasemicondensed_600', **kw): return text(t, x, y, -5.4, size, m, font, .3, .08, **kw)
def flat(n, P, m): return plate(n, P, -5.4, .4, m, .05, 0)


def build():
    house, mask = grain(mat('house', CREAM, .42, 0., Coat_Weight=.25, Coat_Roughness=.25), 170, .10), matte('mask', '#16171a', .5); plate('wall', [disc(238)], -16, 4, mat('wall', '#0b0b0d', .5), .5)
    lathe('frame', [(230.5, -14), (230.5, 12), (232, 15), (236.5, 16), (240, 14), (241, 8), (241, -14)], brushed('frame', (.42, .43, .45), .3, True), 360); glass, stripe = pane('glass', '#ffffff', 1.15), lines('lines')
    for p, b in CELLS.items():
        big = p == 'time'; e = 11 if big else 9.5; r = 20 if big else 17; c = hexc(COL[p])[:3]; TUBE[p] = light(f'tube_{p}', COL[p], 2.6); SCREEN[p] = light(f'screen_{p}', tuple(q * .8 + .1 for q in c), .05)
        O = [cell(b, d, rr_) for d, rr_ in ((0, 13), (.4, 13), (1.6, 12.4), (3.6, 11.6), (e - 3, r + 1), (e - .6, r), (e, r), (e + .6, r))]; Z = (-12, 13, 17, 18.6, 18.6, 17.4, 15, -4)
        V = np.concatenate([np.column_stack([q, np.full(len(q), z)]) for q, z in zip(O, Z)]); k = len(O[0]); i, j = np.meshgrid(np.arange(len(O) - 1), np.arange(k), indexing='ij'); j2 = (j + 1) % k; mesh(f'house_{p}', V, np.stack([i * k + j, i * k + j2, (i + 1) * k + j2, (i + 1) * k + j], -1).reshape(-1, 4), house, 45)
        plate(f'mask_{p}', [cell(b, e - 1, r), cell(b, e + 3.2, r - 2)], 2, 5, mask, .8); plate(f'screen_{p}', [cell(b, e - 1, r)], -9, 3, SCREEN[p], .1, 0); dome(f'glass_{p}', cell(b, e + .2, r), (0, 0) if big else CEN.get(p) or cell(b, e, r).mean(0), .0006 if big else .0042, .0042, glass)
    plate('stripe', [disc(228)], -2.5, .1, stripe, .01, 0)
    # the time: two pictures, before and after
    t = TUBE['time']; ink = 'sairasemicondensed_600'
    for p, s in (('t0', '08'), ('t1', '09')): part(p); [words(c, x, -2, 186, t) for c, x in zip('10' + s, (-134, -56, 56, 134))]
    part('colon'); flat('colon', [rr(15, 15, 4.4, 0, 22), rr(15, 15, 4.4, 0, -24)], t)
    # heart: the number, the sign that beats, and the curve
    global HB; m = TUBE['heart']; part(''); words('68', -106, 115, 42, m); part('heart'); flat('h', [shift(q, -154, 114, 0, 27) for q in SIGNS['heart']], m); part(''); X = np.linspace(-198, -79, 480); u = (X + 198) / 52 % 1; bell = lambda c, w: np.exp(-((u - c) / w) ** 2); Y = 85 + 2.2 * bell(.2, .05) - 3 * bell(.36, .018) + 15 * bell(.41, .020) - 5 * bell(.46, .018) + 3.6 * bell(.68, .06)
    c = bpy.data.curves.new('ecg', 'CURVE'); c.dimensions, c.bevel_depth, c.bevel_resolution, c.use_fill_caps = '3D', .95 * U, 2, True; s = c.splines.new('POLY'); s.points.add(len(X) - 1); s.points.foreach_set('co', np.column_stack([X * U, Y * U, np.full(len(X), -5.2 * U), np.ones(len(X))]).astype(np.float32).ravel()); c.materials.append(m); c.bevel_factor_mapping_start = c.bevel_factor_mapping_end = 'SPLINE'; o = bpy.data.objects.new('ecg', c); col.objects.link(o); HB = c; part('spot'); ball('spot', (0, 0, -5), 2.6, light('spot', COL['heart'], 6.), seg=16)
    # the sun turns, the man walks, the envelope hops, the rain falls, the cell fills
    m = TUBE['temp']; part(''); words('21°', 24, 107, 42, m); flat('sun', [disc(8.6, -28, 107, 48)], m); part('rays'); flat('rays', [shift(rr(3.4, 7.4, 1.6, 0, 15.5), -28, 107, a) for a in range(0, 360, 45)], m)
    m = TUBE['steps']; part(''); words('6432', 151, 114, 38, m); part('man'); flat('man', [shift(q, 95, 112, 0, 34) for q in SIGNS['steps']], m)
    for i in range(5): part(f'g{i}'); flat('g', [rr(15, 2.4, 1.1, 0, 86)], m)
    m = TUBE['mail']; part(''); words('2', -106, -107, 46, m); part('mail'); flat('mail', [shift(q, -148, -108, 0, 36) for q in SIGNS['mail']], m)
    m = TUBE['rain']; part(''); words('10%', 23, -107, 38, m); flat('cloud', [shift(q, -31, -97, 0, 34) for q in SIGNS['cloud']], m)
    for i in range(3): part(f'd{i}'); flat('d', [rr(2.6, 8, 1.3, -40 + i * 9, 0)], m)
    m = TUBE['battery']; part(''); words('78', 145, -107, 42, m); B = (100, -107); flat('case', [rr(24, 40, 5, *B), rr(18, 34, 3, *B)], m); flat('cap', [rr(10, 4, 1.4, B[0], B[1] + 23)], m)
    for i in range(4): part(f'b{i}'); flat('b', [rr(14, 5.8, 1, B[0], B[1] - 12 + i * 7.9)], m)
    part(''); words('Lunch', -37, 180, 29, TUBE['event']); words('12:30', 33, 180, 31, TUBE['event']); words('WED 17', 0, -180, 34, TUBE['date'])
    sky('#050506', '#8f939c', .5); lamp(318, 44, (4.4, 4.4), 8.5, (1, .95, .88), see='matt'); lamp(120, 50, (8, 8), .8, (.80, .88, 1), see='matt'); lamp(318, 34, (4, 2.4), 2., (1, .96, .9), see='shine')
    for a in (-6.4, 6.4):
        for e in (-3.8, 3.8): lamp(322 + a, 57 + e, (1.12, 1.12), 2.1, (.86, .93, 1), see='shine')


def pose(n):
    new = n.new if n.i is not None else -99.; k = 2.7
    if -.12 < new < .5: k = [2.7, .15, 5.5, .5, 3.9, 1.4, 3.1][min(6, int((new + .12) / .085))]
    shine(TUBE['time'], k); shine(SCREEN['time'], .05 + .012 * (k - 2.7)); move('t0', show=new < 0); move('t1', show=new >= 0); move('colon', show=n.f < .55 or n.i is None); t = n.t
    for j, p in enumerate(CELLS):
        if p != 'time': shine(TUBE[p], 2.6 * (1 + .05 * math.sin(t * 9.1 + j * 2.3) + (.7 * math.exp(-((new - .12 - .05 * j) / .09) ** 2))))
    move('heart', k=.88 + .26 * n.pulse, about=(-154, 114)); q = (t * .62) % 1.; HB.bevel_factor_start, HB.bevel_factor_end = 0., 1.; X = -198 + 119 * q; u = (X + 198) / 52 % 1; b = lambda c, w: math.exp(-((u - c) / w) ** 2); move('spot', x=X, y=85 + 2.2 * b(.2, .05) - 3 * b(.36, .018) + 15 * b(.41, .02) - 5 * b(.46, .018) + 3.6 * b(.68, .06))
    move('rays', a=t * 24, about=(-28, 107)); s = abs(math.sin(math.pi * t * 1.9)); move('man', a=4 * math.sin(math.pi * t * 1.9), y=3.2 * s, about=(95, 96))
    for i in range(5): x = 196 - ((t * 27 + i * 25) % 125); move(f'g{i}', x=x, k=(min(1., max(.01, (x - 74) / 12, )) * min(1., max(.01, (198 - x) / 12)), 1, 1), about=(0, 86))
    h = max(0., math.sin(2 * math.pi * t * .8)); move('mail', y=6 * h, a=-5 * h, about=(-148, -108))
    for i in range(3): f = (t * 1.25 + i * .37) % 1; move(f'd{i}', y=-114 - 17 * f, k=max(.05, math.sin(math.pi * f)) ** .5, about=(-40 + i * 9, 0))
    for i in range(4): move(f'b{i}', show=i < 3 or n.f < .5)
