# wow2.py: the second set of "never seen" faces. wow.py reads this file, so all its tools are here.
from wow_bars import bars


def bar(n, p, q, w, h, z, m):
    """a long piece of cut glass: three sides, pointed at the ends"""
    p, q = np.array([*p, 0.]), np.array([*q, 0.]); d = (q - p) / np.linalg.norm(q - p); s = np.array([-d[1], d[0], 0]); e = d * w * .9; V = np.array([p, p + e + s * w, p + e - s * w, q - e + s * w, q - e - s * w, q, p + e + (0, 0, h), q - e + (0, 0, h)]) + (0, 0, z); return mesh(n, V, [(0, 6, 1), (0, 2, 6), (1, 6, 7), (1, 7, 3), (2, 4, 7), (2, 7, 6), (5, 3, 7), (5, 7, 4), (0, 1, 2), (1, 3, 4), (1, 4, 2), (3, 5, 4)], m, 1)


def prism():
    global GLOW; dark = True; m = mat('dial', ['#08080b', '#1f0a26', '#0b1026', '#06211b'][look], .38, 0., Coat_Weight=.25, Coat_Roughness=.25); i = photo(m, 'rainbow.png'); link(m, i.outputs[0], psh(m).inputs['Emission Color']); psh(m).inputs['Emission Strength'].default_value = 1.15 if dark else .8; noise(m, 90, 2, dist=.004, k=.3); lathe('dial', [(0, 0), (236, 0), (246, 8), (262, 12)], m, sharp=0)
    glass = mat('glass', '#ffffff', 0., 0., IOR=1.62, Transmission_Weight=1., Specular_IOR_Level=1., Thin_Film_Thickness=380., Thin_Film_IOR=1.5)
    for k, (p, q, _) in enumerate(bars()): part('' if k < 12 else 'hour' if k == 12 else 'minute'); o = bar('g', p, q, 5.2 if k < 12 else 9.5 if k == 12 else 8., 8 if k < 12 else 14, 1 if k < 12 else 5 if k == 12 else 14, glass); o.visible_shadow = False
    part('cap'); lathe('cap', [(0, 30), (6, 29), (9, 26), (9.5, 4)], mat('steel', STEEL, .06, 1.), 64); part(); studio(1. if dark else .75, 7 if dark else 6); lamp(312, 22, (.6, 7), 12, see='shine'); lamp(60, 20, (.6, 6), 7, (.9, .95, 1), see='shine'); GLOW = .3 if dark else 0


def bands(P, k):
    """a sky with a hard horizon: chrome needs it"""
    sky('#000000', '#ffffff', k); r = [n for n in sc.world.node_tree.nodes if n.bl_idname == 'ShaderNodeValToRGB'][0].color_ramp.elements; r[0].position, r[0].color, r[1].position, r[1].color = P[0][0], hexc(P[0][1]), P[-1][0], hexc(P[-1][1])
    for p, c in P[1:-1]: e = r.new(p); e.color = hexc(c)


def melt():
    A, B, F = [('#f3b7a0', '#7d6bff', 520.), ('#0b0b12', '#2a2150', 460.), ('#a8e6d6', '#3f7bd8', 600.), ('#ffd36b', '#ff5f6b', 400.)][look]; m = mat('back', A, .5); c, s, r, mr = node(m, 'TexCoord'), node(m, 'SeparateXYZ'), node(m, 'ValToRGB'), node(m, 'MapRange'); link(m, c.outputs['Object'], s.inputs[0]); mr.inputs['From Min'].default_value, mr.inputs['From Max'].default_value = -2.4, 2.4; link(m, s.outputs[1], mr.inputs[0]); link(m, mr.outputs[0], r.inputs[0]); e = r.color_ramp.elements; e[0].color, e[1].color = hexc(B), hexc(A); link(m, r.outputs[0], psh(m).inputs['Base Color']); link(m, r.outputs[0], psh(m).inputs['Emission Color']); psh(m).inputs['Emission Strength'].default_value = .35; lathe('back', [(0, -52), (262, -52)], m)
    D = load('melt.npz'); part('drop' if SHEET == 'none' else ''); mesh('melt', D['V'], D['F'], mat('chrome', (.93, .94, .97), .02, 1., Coat_Weight=1., Coat_Roughness=.0, Thin_Film_Thickness=F, Thin_Film_IOR=1.6), 0); part(); h = lambda q: hexc(q)[:3]; bands([(0, B), (.30, A), (.46, '#ffffff'), (.495, '#ffffff'), (.505, '#141020'), (.56, '#3a2a66'), (.68, B), (.80, A), (.895, '#ffffff'), (.95, A), (1, B)], 1.05); lamp(320, 45, (5, 5), 6, see='matt'); lamp(318, 40, (4, 2.5), 7, see='shine'); lamp(345, 64, (6, .5), 16, see='shine'); lamp(100, 26, (1.6, 6), 5, h(A), see='shine'); lamp(230, 24, (6, 1.6), 5, h(B), see='shine'); lamp(180, 60, (5, .4), 5, see='shine'); lamp(40, 30, (3, .8), 7, see='shine')


def sequin():
    P = load('sequin.npy'); lo, hi = [('#0c1020', GOLD), ('#e8ddd6', (.95, .30, .36)), ('#06302e', (.96, .80, .60)), ('#2a0a3a', (.55, .86, 1.))][look]; k = 26; a = np.linspace(0, 2 * np.pi, k, endpoint=False); R = 8.6; rings = [(2.1, 0), (R * .75, .5), (R, 1.5), (R + .35, 1.2)]; tpl = np.array([(r * math.cos(b), r * math.sin(b) - 0., z) for r, z in rings for b in a]); j = np.arange(k); j2 = (j + 1) % k; F0 = np.concatenate([np.stack([i * k + j, (i + 1) * k + j, (i + 1) * k + j2, i * k + j2], 1) for i in range(3)]); V, F, S = [], [], []
    for x, y, on, q, w, g1, g2 in P:
        edge = math.exp(-((q - .5) / .22) ** 2); tx = math.radians(-13 + 5 * g1 + 7 * w + 24 * edge * (1 if on else .5)); ty = math.radians(5 * g2 + 6 * w); cx, sx, cy_, sy = math.cos(tx), math.sin(tx), math.cos(ty), math.sin(ty); M = np.array([[cy_, 0, sy], [0, 1, 0], [-sy, 0, cy_]]) @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]]); V.append(tpl @ M.T + (x, y, 6 + 3 * edge)); F.append(F0 + len(F) * len(tpl)); S.append(np.full(len(F0), int(on)))
    kw = dict(Coat_Weight=1., Coat_Roughness=.02); mesh('seq', np.concatenate(V), np.concatenate(F), [mat('lo', lo, .16, 1., Thin_Film_Thickness=430., Thin_Film_IOR=1.5, **kw), mat('hi', hi, .13, 1., **kw)], 0, np.concatenate(S)); lathe('cloth', [(0, 0), (262, 0)], mat('cloth', '#050507', .9)); studio(1.1, 14, low=36); lamp(20, 40, (2, 2), 9, see='shine'); lamp(250, 44, (2, 2), 7, (1, .92, .84), see='shine')


def orrery():
    m = mat('night', '#ffffff', .22, 0., Coat_Weight=1., Coat_Roughness=.02); link(m, photo(m, 'night.png').outputs[0], psh(m).inputs['Base Color']); lathe('plate', [(0, 0), (238, 0)], m); br, go = mat('br', BRASS, .13, 1.), mat('go', GOLD, .07, 1.)
    for r in (118, 178): lathe('orbit', [(r + 1.6 * math.cos(b), 1.2 + 1.6 * math.sin(b)) for b in np.linspace(0, 6.2832, 17)], go, 360, 0)
    lathe('rim', [(222, 0), (223, 5), (238, 6), (262, 6)], br)
    for k in range(60): p, q = at(k * 6, 224 if k % 5 else 210, 6 if k % 5 else 3), at(k * 6, 234, 6.5); tube('t', [p, q], .7 if k % 5 else 1.8, mat('ink', '#0a0a10', .2) if k % 5 else go, 8)
    def gear(r, n, z, h, m):
        a = np.linspace(0, 2 * np.pi, n * 8, endpoint=False); q = np.tile([0, 0, 1, 1, 1, 1, 0, 0], n) * 4.6 + r - 4.6; V = np.concatenate([np.stack([rr * np.sin(a), rr * np.cos(a), np.full_like(a, zz)], 1) for rr, zz in ((q, z), (q, z + h), (np.full_like(q, r - 13), z + h), (np.full_like(q, r - 14), z + h - 1.5), (np.full_like(q, 9), z + h - 1.5))]); k = len(a); i, j = np.meshgrid(np.arange(4), np.arange(k), indexing='ij'); j2 = (j + 1) % k; mesh('gear', V, np.stack([i * k + j, i * k + j2, (i + 1) * k + j2, (i + 1) * k + j], -1).reshape(-1, 4)[:, ::-1], m, 25)
    gear(56, 40, 6, 5, br); gear(42, 30, 14, 5, mat('ro', ROSE, .12, 1.)); gear(28, 22, 22, 5, br); ball('sun', (0, 0, 36), 17, go, seg=64)
    def stone(n, a, b, scale, st=(1, 1, 1), dist=2.):
        m = mat(n, a, .10, 0., Coat_Weight=1., Coat_Roughness=.0); c, q, no, r = node(m, 'TexCoord'), node(m, 'Mapping'), node(m, 'TexNoise'), node(m, 'ValToRGB'); q.inputs['Scale'].default_value = st; no.inputs['Scale'].default_value, no.inputs['Detail'].default_value, no.inputs['Distortion'].default_value = scale, 6, dist; link(m, c.outputs['Object'], q.inputs[0]); link(m, q.outputs[0], no.inputs['Vector']); link(m, no.outputs[0], r.inputs[0]); e = r.color_ramp.elements; e[0].position, e[1].position, e[0].color, e[1].color = .40, .60, hexc(a), hexc(b); link(m, r.outputs[0], psh(m).inputs['Base Color']); return m
    def arm(a, L, z, w): tube('arm', [at(a, -30, z), at(a, L, z)], [w * 1.1, w * .7], br, 20); ball('w', at(a, -34, z), w * 2.2, br); tube('pin', [at(a, L, z - 6), at(a, L, z + 6)], w * 1.3, go, 20)
    arm(304, 118, 26, 3.2); ball('mars', at(304, 118, 40), 19, stone('mars', '#7a1d0c', '#e8703a', 4.2, (1, 1.8, 1)), seg=72); arm(48, 178, 34, 2.8); ball('earth', at(48, 178, 48), 23, stone('earth', '#0b2f8c', '#2fae86', 2.6), seg=72); p = np.array(at(48, 178, 48)); tube('mo', [p, p + (30, 22, 4)], 1., go, 12); ball('moon', p + (30, 22, 4), 6.5, mat('pearl', '#f2ece2', .12, 0., Coat_Weight=1.), seg=40); tube('sec', [at(216, -30, 44), at(216, 196, 44)], .8, go, 12); ball('sb', at(216, 196, 44), 4.5, mat('ruby', '#c0122c', .04, 0., Coat_Weight=1.)); studio(1.1, 12)


def knot():
    go = mat('go', [GOLD, STEEL, ROSE, GOLD][look], .05, 1.); back = mat('back', ['#07302a', '#fffcf5', '#34113f', '#620e20'][look], .34, 0., Coat_Weight=.35, Coat_Roughness=.3); lathe('dial', [(0, 0), (226, 0), (240, 8), (262, 12)], back, sharp=0); t = np.linspace(0, 4 * np.pi, 2600, endpoint=False); q = 3.5 * t; r = 166 + 45 * np.cos(q) + 4 * np.cos(2 * q); P = np.stack([r * np.sin(t), r * np.cos(t), 21 + 10.5 * np.sin(q)], 1); part('knot'); tube('knot', P, 8.6, go, 40, True); part()
    e = mat('bead line', [ROSE, GOLD, GOLD, ROSE][look], .08, 1.); white = mat('w', ['#f4e6c4', '#1b1b20', '#ffe3d8', '#ffe9c4'][look], .3); part('words'); text('10:08', 0, 8, 0, 70, white, 'outfit_600', .9, .35); text('WED 30', 0, -36, 0, 19, white, 'outfit_600', .5, .2); text('6.4K', 0, 52, 0, 19, white, 'outfit_600', .5, .2); part()
    for w in range(60): p, q2 = at(w * 6, 225, 1), at(w * 6, 220 if w % 5 else 216, 1); tube('t', [p, q2], .5 if w % 5 else 1.1, go, 8)
    k = 330; T = P[k + 1] - P[k - 1]; part('bead'); SPOT['bead'] = P[k][:2].tolist(); ball('bead', P[k] + (0, 0, 16), 12, mat('bead', ['#d81e2c', '#1747d1', '#7de0ff', '#f5efe4'][look], .04, 0., Coat_Weight=1.), seg=64); part(); studio(1.45 if look == 1 else 1.2, 13)


def fine(me, long=.05):
    """cuts long edges, so that a letter can lie on a round thing"""
    import bmesh
    b = bmesh.new(); b.from_mesh(me); bmesh.ops.triangulate(b, faces=b.faces)
    for _ in range(4):
        E = [e for e in b.edges if e.calc_length() > long]
        if not E: break
        bmesh.ops.subdivide_edges(b, edges=E, cuts=1); bmesh.ops.triangulate(b, faces=[f for f in b.faces if len(f.verts) > 3])
    b.to_mesh(me); b.free(); me.shade_smooth(); me.set_sharp_from_angle(angle=.6)


def lock():
    br, st, ink = mat('br', [BRASS, STEEL, ROSE, BRASS][look], .20, 1.), mat('st', ['#1a1b20', '#0d1a33', '#141416', '#0c2a22'][look], .28, 1., Coat_Weight=.5), mat('ink', ['#0c0a08', '#0b1020', '#160c0a', '#0a1210'][look], .35, 0., Coat_Weight=.6); noise(br, 6, 3, (.8, 60, 60), .006, .35); lathe('base', [(0, -100), (262, -100)], mat('bk', '#060608', .6)); R = 128.
    def drum(x0, x1, r, m, kn=0):
        n = 720; a = np.linspace(0, 2 * np.pi, n, endpoint=False); rr = r + (np.abs(((a * kn / 6.2832) % 1) - .5) * 2 * 3.2 if kn else 0); pr = [(x0, -3.), (x0 + 3, 0.), (x1 - 3, 0.), (x1, -3.)]; V = np.concatenate([np.stack([np.full(n, x), (rr + d) * np.sin(a), (rr + d) * np.cos(a) - R], 1) for x, d in pr]); i, j = np.meshgrid(np.arange(3), np.arange(n), indexing='ij'); j2 = (j + 1) % n; mesh('drum', V, np.stack([i * n + j, i * n + j2, (i + 1) * n + j2, (i + 1) * n + j], -1).reshape(-1, 4), m, 30)
    W = 84.; xs = [-1.5 * W - 7, -.5 * W - 7, .5 * W + 7, 1.5 * W + 7]; [drum(x - W / 2 + 1, x + W / 2 - 1, R, br) for x in xs]; [drum(a, b, R + 5, st, 90) for a, b in ((-250, xs[0] - W / 2 - 1), (xs[3] + W / 2 + 1, 250))]; drum(-6.5, 6.5, R + 4, st, 0)
    for x, d in zip(xs, (1, 0, 0, 8)):
        for k in range(-2, 3):
            o = text(str((d - k) % 10), 0, 0, 0, 92, ink, 'outfit_600', .7, .25); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); fine(me); n = len(me.vertices); V = np.zeros(n * 3, np.float32); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3) / U; th = V[:, 1] / R + math.radians(36 * k); r = R + V[:, 2] + .2; Q = np.stack([V[:, 0] + x, r * np.sin(th), r * np.cos(th) - R], 1) * U; me.vertices.foreach_set('co', Q.ravel().astype(np.float32)); me.update(); q = bpy.data.objects.new('digit|dig', me); col.objects.link(q)
    red = mat('red', '#d8202a', .1, 0., Coat_Weight=1.); fr = [GOLD, STEEL, ROSE, GOLD][look]; go = mat('frame', fr, .10, 1.); body = mat('body', ['#141519', '#101c36', '#17120f', '#0b2620'][look], .30, .85, Coat_Weight=.6, Coat_Roughness=.08); t = node(body, 'Tangent', direction_type='RADIAL', axis='Z'); psh(body).inputs['Anisotropic'].default_value = .8; link(body, t.outputs[0], psh(body).inputs['Tangent'])
    def around(w, h_, r_): return [(sx * (w - r_) + r_ * math.cos(b), sy * (h_ - r_) + r_ * math.sin(b)) for sx, sy, b0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for b in np.radians(np.linspace(b0, b0 + 90, 12))]
    ring = [at(b, 262)[:2] for b in np.linspace(0, 360, 200, endpoint=False)]; part('plate'); plate('body', [ring, around(182, 106, 16)], 8, 7, 1., body); plate('frame', [around(188, 112, 20), around(180, 104, 14)], 6, 8, 2.2, go)
    for s in (-1, 1): mesh('mark', [(s * 211, 10, 24), (s * 211, -10, 24), (s * 194, 0, 24), (s * 206, 0, 29)], [(0, 3, 2), (1, 2, 3), (0, 1, 3)], red, 1)
    for k in range(4): x, y, _ = at(45 + 90 * k, 206); lathe('hole', [(0, 24.2), (9, 24.2), (10.5, 26), (12, 24.2)], go, 48, xy=(x, y)); lathe('screw', [(0, 27.2), (6.6, 26.6), (7.6, 25), (7.6, 24)], mat('sc', ['#1d3f9a', '#1d3f9a', '#3a2016', '#1d3f9a'][look], .12, 1.), 48, xy=(x, y)); q = 25 + 40 * k; dx, dy = 6 * math.cos(math.radians(q)), 6 * math.sin(math.radians(q)); tube('slot', [(x - dx, y - dy, 27.3), (x + dx, y + dy, 27.3)], .9, mat('sl', '#020203', .5), 6)
    part('words'); lettering = mat('lettering', fr, .22, 1.); text('WED 30', 0, 156, 24, 27, lettering, 'outfit_600', .5, .3); text('84 %', 0, -156, 24, 27, lettering, 'outfit_600', .5, .3); part('plate')
    for r_ in (232, 226): lathe('line', [(r_ - .8, 24), (r_, 24.7), (r_ + .8, 24)], go, 400, 0)
    part()
    studio(1.1, 12); lamp(0, 62, (8, .5), 12, see='shine')


def acryl():
    A, B, w = [('#ff3d6e', '#1ea7ff', '#f7f4ef'), ('#ff9a1f', '#16c2a3', '#f7f3ea'), ('#a45bff', '#ffcf1f', '#f4f1f7'), ('#ff4a2a', '#7ad0ff', '#15161c')][look]; m = mat('wall', w, .55); lathe('wall', [(0, 0), (262, 0)], m); sky('#c8ccd6', '#ffffff', .55)
    def plastic(n, c):
        m = mat(n, c, .02, 0., IOR=1.35, Transmission_Weight=1., Specular_IOR_Level=.8); p = psh(m); o = m.node_tree.nodes['Material Output']; lp, t, x = node(m, 'LightPath'), node(m, 'BsdfTransparent'), node(m, 'MixShader'); q = np.array(hexc(c)); t.inputs[0].default_value = (*np.clip(q[:3] * 1.0 + .02, 0, 1), 1); link(m, lp.outputs['Is Shadow Ray'], x.inputs[0]); link(m, p.outputs[0], x.inputs[1]); link(m, t.outputs[0], x.inputs[2]); link(m, x.outputs[0], o.inputs[0]); return m
    a, b = plastic('a', A), plastic('b', B); text('10', -24, 66, 40, 252, a, 'outfit_600', 10, 5., -3, 8); text('08', 20, -58, 78, 252, b, 'outfit_600', 10, 5., -3, 8); lamp(312, 44, (.9, .9), 260, (1, .97, .93), see='matt', dist=12); lamp(120, 60, (8, 8), .5, see='matt'); lamp(320, 40, (4, 3), 9, see='shine'); lamp(345, 60, (6, .6), 24, see='shine'); lamp(90, 26, (.7, 5), 16, see='shine'); lamp(230, 34, (5, .7), 12, see='shine')
