# wow5.py: ideas for the logo of Dialed. Black and gold, made from the parts of a fine watch. wow.py reads this file.


def plate(n, polys, z, thick, bev, m, res=5):
    """a flat piece cut from metal, with soft edges. polys: outlines; one inside of another is a hole"""
    c = bpy.data.curves.new(n, 'CURVE'); c.dimensions, c.fill_mode, c.extrude, c.bevel_depth, c.bevel_resolution, c.offset = '2D', 'BOTH', thick * U, bev * U, res, -bev * U
    for P in polys: s = c.splines.new('POLY'); s.points.add(len(P) - 1); [setattr(s.points[i], 'co', (p[0] * U, p[1] * U, 0, 1)) for i, p in enumerate(P)]; s.use_cyclic_u = True
    c.materials.append(m); o = bpy.data.objects.new(n, c); o.location = (0, 0, (z + thick + bev) * U); col.objects.link(o); return o


def lacquer(rays=0): m = mat('lac', '#050506', .42, 0., Coat_Weight=.25, Coat_Roughness=.35); lathe('ground', [(0, 0), (380, 0)], m, 400, 0); return m


def satin(n='satin', c=(1., .70, .34), R=430., o=(0, 0)):
    """gold whose flat top takes the light as if it were a little round, like good jewellery (only the light is bent, the metal stays flat)"""
    m = mat(n, c, .23, 1., Coat_Weight=.35, Coat_Roughness=.10); g, p, a, q, e = node(m, 'NewGeometry'), node(m, 'VectorMath', operation='SUBTRACT'), node(m, 'VectorMath', operation='MULTIPLY'), node(m, 'VectorMath', operation='ADD'), node(m, 'VectorMath', operation='NORMALIZE'); k = 1 / (R * U)
    link(m, g.outputs['Position'], p.inputs[0]); p.inputs[1].default_value = (o[0] * U, o[1] * U, 0); link(m, p.outputs[0], a.inputs[0]); a.inputs[1].default_value = (k, k, 0); link(m, a.outputs[0], q.inputs[0]); link(m, g.outputs['Normal'], q.inputs[1]); link(m, q.outputs[0], e.inputs[0]); link(m, e.outputs[0], psh(m).inputs['Normal']); link(m, e.outputs[0], psh(m).inputs['Coat Normal']); return m


def soft(P, r, n=10):
    """an outline with round corners where it turns hard"""
    P = np.array(P, float); O = []; k = len(P)
    for i in range(k):
        a, b, c = P[i - 1], P[i], P[(i + 1) % k]; u, v = a - b, c - b; lu, lv = np.linalg.norm(u), np.linalg.norm(v); u, v = u / lu, v / lv; w = math.acos(max(-1, min(1, float(u @ v))))
        if w > math.radians(160): O.append(b); continue
        d = min(r / math.tan(w / 2), .45 * lu, .45 * lv); O += [(1 - t) ** 2 * (b + u * d) + 2 * t * (1 - t) * b + t * t * (b + v * d) for t in np.linspace(0, 1, n)]
    return O


def rich(k=1.):
    """a jeweller's table: one big soft light from the top left that fades, a thin one for the edges, black all around"""
    sky('#050506', '#17140f', .5)
    for q, w in ((1., .22), (.8, .24), (.6, .3), (.4, .4)): lamp(324, 66, (7.5 * q, 6. * q), 5.2 * w * k, (1, .95, .87), dist=11 + q * .02, see='shine')
    lamp(322, 48, (5, 5), 4.4 * k, (1, .95, .88), see='matt'); lamp(150, 40, (7, 1.6), 1.5 * k, (1, .84, .62), see='shine'); lamp(62, 24, (.9, 7), 5.5 * k, (1, .92, .80), see='shine'); lamp(236, 22, (.7, 6), 3.2 * k, (1, .88, .72), see='shine')


def logoA():
    """the letter is half a dial: a straight side, a round side, five marks and one hand"""
    go = mat('go', GOLD, .09, 1.); sa = satin(R=700., o=(60, -30)); m = mat('sun', (.022, .021, .022), .38, 1.); t = node(m, 'Tangent', direction_type='RADIAL', axis='Z'); psh(m).inputs['Anisotropic'].default_value = .9; link(m, t.outputs[0], psh(m).inputs['Tangent']); lathe('ground', [(0, 0), (380, 0)], m, 400, 0).location = (-.62, 0, 0)
    x0, R, w = -62., 158., 27.; a = np.linspace(0, math.pi, 160); outer = [(x0 - 34, -R), (x0 - 34, R)] + [(x0 + R * math.sin(b) * 1.08, R * math.cos(b)) for b in a]; q = R - w; inner = [(x0 + 1, q)] + [(x0 + q * math.sin(b) * 1.08, q * math.cos(b)) for b in a[1:-1]] + [(x0 + 1, -q)]; outer = outer[:2] + outer[3:-1]; plate('D', [soft(outer, 9), soft(inner, 4)], 0, 8, 3.6, sa, 8)
    for h in range(1, 6): A = h * 30; s, c = math.sin(math.radians(A)), math.cos(math.radians(A)); e = 7 if h != 3 else 8.5; L = 24 if h != 3 else 31; p = np.array([x0 + (q - 12) * s * 1.08, (q - 12) * c]); d = np.array([s, c]); n = np.array([c, -s]) * e / 2; plate('mark', [soft([p + n, p - n, p - n - d * L, p + n - d * L], 1.2, 4)], 0, 2.4, 1.2, sa)
    A = math.radians(48); s, c = math.sin(A), math.cos(A); d, n = np.array([s, c]), np.array([c, -s]); o = np.array([x0 + 1, 0]); T = lambda f, w: o + d * f + n * w; plate('hand', [[T(0, 5.2), T(108, 1.5), T(108, -1.5), T(0, -5.2)]], 6, 1.2, .9, sa); lathe('cap', [(0, 15), (8, 14.4), (12, 12), (13, 7)], go, 96, 0).location = ((x0 + 1) * U, 0, 0); rich()


def logoB():
    """the crown of a watch from the front: a gold coin edge, a black stone, the letter"""
    go = mat('go', GOLD, .11, 1.); lacquer(); n = 72; N = n * 24; a = np.linspace(0, 2 * np.pi, N, endpoint=False); f = np.clip(1.35 * np.abs(np.cos(a * n / 2)) ** .8, 0, 1); pr = [(206, 0, 1.), (213, 5, 1.), (213, 34, 1.), (211, 40, 1.), (206, 45, .55), (200, 48, .15), (194, 49.5, 0), (180, 50, 0), (172, 49, 0), (167, 45, 0), (164, 36, 0)]
    V = np.concatenate([np.stack([(r - 8 * k * (1 - f)) * np.sin(a), (r - 8 * k * (1 - f)) * np.cos(a), np.full(N, float(z))], 1) for r, z, k in pr]); i, j = np.meshgrid(np.arange(len(pr) - 1), np.arange(N), indexing='ij'); j2 = (j + 1) % N; mesh('crown', V, np.stack([i * N + j, i * N + j2, (i + 1) * N + j2, (i + 1) * N + j], -1).reshape(-1, 4), go, 40)
    on = mat('onyx', '#040405', .05, 0., Coat_Weight=1., Coat_Roughness=.0); lathe('stone', [(0, 41)] + [(163 * q, 41 - 3 * q * q) for q in np.linspace(.02, 1, 40)] + [(165, 34)], on, 256, 0); lathe('thin', [(148 + 1.3 * math.cos(b), 38.6 + 1.3 * math.sin(b)) for b in np.linspace(0, 6.283, 13)], go, 256, 0); text('D', 4, -2, 41, 300, satin(R=400.), 'bodonimoda_600', 6, 3.4, 2.4, 8); rich()


def logoC():
    """glass enamel over a pattern cut in metal, like an old jewel egg"""
    go = mat('go', GOLD, .09, 1.); C = [('#02150f', '#0a7a52'), ('#02081c', '#1236a8'), ('#1a0206', '#a8102a'), ('#050506', '#3a3a40')][look]; m = mat('enamel', C[1], .20, 1., Coat_Weight=.35, Coat_Roughness=.12); i = photo(m, 'guil.png', True); bump(m, i.outputs[0], .020, 1.); x = node(m, 'MixRGB'); link(m, i.outputs[0], x.inputs[0]); x.inputs[1].default_value, x.inputs[2].default_value = hexc(C[0]), hexc(C[1]); link(m, x.outputs[0], psh(m).inputs['Base Color']); [n for n in m.node_tree.nodes if n.bl_idname == 'ShaderNodeMapping'][0].inputs['Scale'].default_value = (1 / 5.24, 1 / 5.24, 1); lathe('ground', [(0, 0), (262, 0), (380, 0)], m, 400, 0)
    lathe('ring', [(196 + 5 * math.cos(b), 3 + 5 * math.sin(b)) for b in np.linspace(0, 6.283, 25)], go, 400, 0); [ball('bead', at(k * 6, 183, 2.5), 2.6 if k % 5 else 5., go, seg=24) for k in range(60)]; text('D', 4, -3, 2, 322, satin(R=440.), 'bodonimoda_600', 7, 3.6, 2.6, 8); rich()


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
