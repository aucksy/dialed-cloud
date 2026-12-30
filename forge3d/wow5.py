# wow5.py: ideas for the logo of Dialed. Black and gold, made from the parts of a fine watch. wow.py reads this file.


def plate(n, polys, z, thick, bev, m, res=5):
    """a flat piece cut from metal, with soft edges. polys: outlines; one inside of another is a hole"""
    c = bpy.data.curves.new(n, 'CURVE'); c.dimensions, c.fill_mode, c.extrude, c.bevel_depth, c.bevel_resolution, c.offset = '2D', 'BOTH', thick * U, bev * U, res, -bev * U
    for P in polys: s = c.splines.new('POLY'); s.points.add(len(P) - 1); [setattr(s.points[i], 'co', (p[0] * U, p[1] * U, 0, 1)) for i, p in enumerate(P)]; s.use_cyclic_u = True
    c.materials.append(m); o = bpy.data.objects.new(n, c); o.location = (0, 0, (z + thick + bev) * U); col.objects.link(o); return o


def lacquer(rays=0): m = mat('lac', '#050506', .42, 0., Coat_Weight=.25, Coat_Roughness=.35); lathe('ground', [(0, 0), (380, 0)], m, 400, 0); return m


def bow(o, R=620., at_=(0, 0)):
    """a flat piece becomes a little round, like good jewellery: then light can walk over it"""
    bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); q = bpy.data.objects.new(o.name + ' bow', me); q.matrix_world = o.matrix_world.copy(); bpy.data.objects.remove(o); col.objects.link(q); fine(me, .07); n = len(me.vertices); V = np.zeros(n * 3, np.float32); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3); L = q.location; x, y = V[:, 0] / U + L.x / U - at_[0], V[:, 1] / U + L.y / U - at_[1]; V[:, 2] -= (x * x + y * y) / (2 * R) * U - .06; me.vertices.foreach_set('co', V.ravel()); me.update(); return q


def satin(n='satin', c=(1., .70, .34), way=0): return mat(n, c, .24, 1., Coat_Weight=.35, Coat_Roughness=.10)


def rich(k=1.):
    """a jeweller's table: one big soft light from the top left that fades, a thin one for the edges, black all around"""
    sky('#050506', '#17140f', .5)
    for q, w in ((1., .22), (.8, .24), (.6, .3), (.4, .4)): lamp(324, 66, (7.5 * q, 6. * q), 5.2 * w * k, (1, .95, .87), dist=11 + q * .02, see='shine')
    lamp(322, 48, (5, 5), 4.4 * k, (1, .95, .88), see='matt'); lamp(150, 40, (7, 1.6), 1.5 * k, (1, .84, .62), see='shine'); lamp(62, 24, (.9, 7), 5.5 * k, (1, .92, .80), see='shine'); lamp(236, 22, (.7, 6), 3.2 * k, (1, .88, .72), see='shine')


def logoA():
    """the letter is half a dial: a straight side, a round side, five marks and one hand"""
    go = mat('go', GOLD, .09, 1.); sa = satin(); m = mat('sun', (.022, .021, .022), .38, 1.); t = node(m, 'Tangent', direction_type='RADIAL', axis='Z'); psh(m).inputs['Anisotropic'].default_value = .9; link(m, t.outputs[0], psh(m).inputs['Tangent']); lathe('ground', [(0, 0), (380, 0)], m, 400, 0).location = (-.62, 0, 0)
    x0, R, w = -62., 158., 27.; a = np.linspace(0, math.pi, 160); outer = [(x0 - 34, -R), (x0 - 34, R)] + [(x0 + R * math.sin(b) * 1.08, R * math.cos(b)) for b in a]; q = R - w; inner = [(x0 + 1, q)] + [(x0 + q * math.sin(b) * 1.08, q * math.cos(b)) for b in a[1:-1]] + [(x0 + 1, -q)]; bow(plate('D', [outer, inner], 0, 9, 4.2, sa, 8), 430, (20, 0))
    for h in range(1, 6): A = h * 30; s, c = math.sin(math.radians(A)), math.cos(math.radians(A)); e = 7 if h != 3 else 8.5; L = 24 if h != 3 else 31; p = np.array([x0 + (q - 12) * s * 1.08, (q - 12) * c]); d = np.array([s, c]); n = np.array([c, -s]) * e / 2; plate('mark', [[p + n, p - n, p - n - d * L, p + n - d * L]], 0, 2.4, 1.8, go)
    A = math.radians(48); s, c = math.sin(A), math.cos(A); d, n = np.array([s, c]), np.array([c, -s]); o = np.array([x0 + 1, 0]); T = lambda f, w: o + d * f + n * w; V = [(*T(0, 7), 8), (*T(104, 0), 8), (*T(0, -7), 8), (*T(4, 0), 13)]; mesh('hand', V, [(0, 3, 1), (1, 3, 2)], go, 1); lathe('cap', [(0, 15), (8, 14.4), (12, 12), (13, 7)], go, 96, 0).location = ((x0 + 1) * U, 0, 0); rich()


def logoB():
    """the crown of a watch from the front: a gold coin edge, a black stone, the letter"""
    go = mat('go', GOLD, .11, 1.); lacquer(); n = 72; N = n * 24; a = np.linspace(0, 2 * np.pi, N, endpoint=False); f = np.clip(1.35 * np.abs(np.cos(a * n / 2)) ** .8, 0, 1); pr = [(206, 0, 1.), (213, 5, 1.), (213, 34, 1.), (211, 40, 1.), (206, 45, .55), (200, 48, .15), (194, 49.5, 0), (180, 50, 0), (172, 49, 0), (167, 45, 0), (164, 36, 0)]
    V = np.concatenate([np.stack([(r - 8 * k * (1 - f)) * np.sin(a), (r - 8 * k * (1 - f)) * np.cos(a), np.full(N, float(z))], 1) for r, z, k in pr]); i, j = np.meshgrid(np.arange(len(pr) - 1), np.arange(N), indexing='ij'); j2 = (j + 1) % N; mesh('crown', V, np.stack([i * N + j, i * N + j2, (i + 1) * N + j2, (i + 1) * N + j], -1).reshape(-1, 4), go, 40)
    on = mat('onyx', '#040405', .05, 0., Coat_Weight=1., Coat_Roughness=.0); lathe('stone', [(0, 41)] + [(163 * q, 41 - 3 * q * q) for q in np.linspace(.02, 1, 40)] + [(165, 34)], on, 256, 0); lathe('thin', [(148 + 1.3 * math.cos(b), 38.6 + 1.3 * math.sin(b)) for b in np.linspace(0, 6.283, 13)], go, 256, 0); bow(text('D', 4, -2, 41, 300, satin(), 'bodonimoda_600', 6, 4, 3, 8), 420); rich()


def logoC():
    """glass enamel over a pattern cut in metal, like an old jewel egg"""
    go = mat('go', GOLD, .09, 1.); C = [('#02150f', '#0a7a52'), ('#02081c', '#1236a8'), ('#1a0206', '#a8102a'), ('#050506', '#3a3a40')][look]; m = mat('enamel', C[1], .20, 1., Coat_Weight=.35, Coat_Roughness=.12); i = photo(m, 'guil.png', True); bump(m, i.outputs[0], .016, 1.); x = node(m, 'MixRGB'); link(m, i.outputs[0], x.inputs[0]); x.inputs[1].default_value, x.inputs[2].default_value = hexc(C[0]), hexc(C[1]); link(m, x.outputs[0], psh(m).inputs['Base Color']); [n for n in m.node_tree.nodes if n.bl_idname == 'ShaderNodeMapping'][0].inputs['Scale'].default_value = (1 / 5.24, 1 / 5.24, 1); lathe('ground', [(0, 0), (262, 0), (380, 0)], m, 400, 0)
    lathe('ring', [(196 + 5 * math.cos(b), 3 + 5 * math.sin(b)) for b in np.linspace(0, 6.283, 25)], go, 400, 0); [ball('bead', at(k * 6, 183, 2.5), 2.6 if k % 5 else 5., go, seg=24) for k in range(60)]; bow(text('D', 4, -3, 2, 330, satin(), 'bodonimoda_600', 7, 5, 3, 7), 480); rich()


def logoD():
    """a letter sewn with gold thread on suit cloth"""
    c = mat('cloth', ['#0c0d12', '#0d1836', '#13130f', '#1c0a10'][look], .85, 0., Sheen_Weight=.35, Sheen_Roughness=.4); w = node(c, 'TexWave', wave_type='BANDS', bands_direction='DIAGONAL'); w.inputs['Scale'].default_value, w.inputs['Distortion'].default_value, w.inputs['Detail'].default_value, w.inputs['Detail Scale'].default_value = 13, .7, 2, 6; g = node(c, 'TexCoord'); link(c, g.outputs['Object'], w.inputs['Vector']); bump(c, w.outputs['Fac'] if 'Fac' in w.outputs else w.outputs[1], .035, 1.); lathe('cloth', [(0, 0), (380, 0)], c, 64, 0)
    T = load('thread.npy'); k, q = T.shape[:2]; s = 8; a = np.linspace(0, 2 * np.pi, s, endpoint=False); D = np.gradient(T, axis=1); D /= np.linalg.norm(D, axis=2, keepdims=True); A = np.cross(D, [0, 0, 1.]); A /= np.linalg.norm(A, axis=2, keepdims=True); B = np.cross(A, D); V = (T[:, :, None] + 1.02 * (np.cos(a)[None, None, :, None] * A[:, :, None] + np.sin(a)[None, None, :, None] * B[:, :, None])).reshape(-1, 3); K, i, j = np.meshgrid(np.arange(k), np.arange(q - 1), np.arange(s), indexing='ij'); j2 = (j + 1) % s; b = (K * q + i) * s; m = mat('gold thread', (1., .66, .26), .24, 1., Coat_Weight=.4, Coat_Roughness=.2); noise(m, 150, 2, (1, 1, 1), .004, .5); mesh('thread', V, np.stack([b + j, b + j2, b + s + j2, b + s + j], -1).reshape(-1, 4), m, 0); rich(1.15)


def logoE():
    """the letter in small cut stones, in a frame of gold"""
    go = mat('go', GOLD, .08, 1.); lacquer(); P = load('stones.npy'); ro, ri = 150., 98.; a = np.linspace(-math.pi / 2, math.pi / 2, 140); E = lambda x0, rx, ry: [(x0 + rx * math.cos(b), ry * math.sin(b)) for b in a[::-1]]; cx = -78.
    outer = [(-134, -156), (-134, 156), (cx + 31, 156)] + E(cx + 31, 187, 156)[1:-1] + [(cx + 31, -156)]; o2 = [(-128, -150), (-128, 150), (cx + 31, 150)] + E(cx + 31, 181, 150)[1:-1] + [(cx + 31, -150)]; plate('frame', [outer, o2], 0, 6, 1.6, go); i2 = [(-78, -98), (-78, 98), (cx + 31, 98)] + E(cx + 31, 127, 98)[1:-1] + [(cx + 31, -98)]; i1 = [(-72, -92), (-72, 92), (cx + 31, 92)] + E(cx + 31, 121, 92)[1:-1] + [(cx + 31, -92)]; plate('frame2', [i2, i1], 0, 6, 1.6, go); bed = mat('bed', (.95, .93, .90), .16, 1.); plate('bed', [o2, i2], 0, .6, .1, bed)
    di = mat('di', '#ffffff', 0., 0., IOR=2.2, Transmission_Weight=1., Specular_IOR_Level=1., Thin_Film_Thickness=500., Thin_Film_IOR=1.8); r = 7.1; n = 8; V, F = [], []; t = lambda r_, z, off=0.: [(r_ * math.cos(2 * math.pi * (i + off) / n), r_ * math.sin(2 * math.pi * (i + off) / n), z) for i in range(n)]; L = np.array(t(r * .55, 9.6) + t(r * .80, 8.6, .5) + t(r, 7., 0) + t(r, 7., .5) + [(0, 0, 1.2), (0, 0, 9.6)]); g = []
    for i in range(n): j = (i + 1) % n; g += [(33, i, j), (i, 8 + i, j), (i, 16 + i, 8 + i), (j, 8 + i, 16 + j), (16 + i, 24 + i, 8 + i), (24 + i, 16 + j, 8 + i), (24 + i, 16 + i, 32), (16 + j, 24 + i, 32)]
    G = np.random.default_rng(1)
    for k, (x, y) in enumerate(P): b = G.uniform(0, 6.28); R = np.array([[math.cos(b), -math.sin(b), 0], [math.sin(b), math.cos(b), 0], [0, 0, 1]]); V.append(L @ R.T + (x, y, 0)); F.append(np.array(g) + k * len(L))
    o = mesh('stones', np.concatenate(V), np.concatenate(F), di, 1); o.visible_shadow = False
    for k in range(0, len(P)): q = P[k] + (0, 8.8); ball('grain', (q[0], q[1], 6), 1.5, bed, seg=12)
    rich(1.1); [lamp(G.uniform(0, 360), G.uniform(30, 78), (.5, .5), 60, see='shine') for _ in range(16)]
