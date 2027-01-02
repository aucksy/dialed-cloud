# wow3.py: the third set of "never seen" faces. wow.py reads this file, so all its tools are here.


def field(n, f='z.npy', m=None, slot=None, keep=None):
    """a landscape from a table of heights"""
    z = load(f); h = float(load('half.npy')[0]); k = len(z); q = np.linspace(-h, h, k, dtype=np.float32); x, y = np.meshgrid(q, q[::-1]); V = np.stack([x, y, z], -1).reshape(-1, 3); i = np.arange(k * k, dtype=np.int32).reshape(k, k); F = np.stack([i[1:, :-1], i[1:, 1:], i[:-1, 1:], i[:-1, :-1]], -1); S = slot[:-1, :-1] if slot is not None else None; r = np.hypot(x, y)[:-1, :-1] < (keep or 262); F = F[r]; return mesh(n, V, F, m, 0, S[r] if S is not None else None)


def caravan():
    A, B, sun, cool = [('#efb277', '#fbd3a0', (1, .80, .56), '#5a7ec0'), ('#e9d3b8', '#fff0dc', (1, .90, .78), '#7a9ad0'), ('#c4552e', '#ffb98c', (1, .74, .50), '#5a5aa8'), ('#7f88b4', '#eef1ff', (.80, .88, 1), '#26305a')][look]; m = mat('sand', A, .8, 0., Specular_IOR_Level=.25, Sheen_Weight=.25); i = photo(m, 'top.png', True); [q for q in m.node_tree.nodes if q.bl_idname == 'ShaderNodeMapping'][0].inputs['Scale'].default_value = (1 / 5.24, 1 / 5.24, 1); x = node(m, 'MixRGB'); link(m, i.outputs[0], x.inputs[0]); x.inputs[1].default_value, x.inputs[2].default_value = hexc(A), hexc(B); link(m, x.outputs[0], psh(m).inputs['Base Color']); noise(m, 240, 2, dist=.004, k=.5); field('dunes', m=m); Z = load('z.npy'); k = len(Z); H = float(load('half.npy')[0]); g = np.random.default_rng(3)
    fur, dark = mat('fur', '#a8703c', .8), mat('dark', '#5a3818', .8); cloth = [mat(f'c{i}', c, .7, 0., Sheen_Weight=.4) for i, c in enumerate(('#d3202c', '#1568c4', '#f2f0e8', '#0f9a7a', '#f2b01e'))]
    def camel(a, r, s, c, walk):
        A = math.radians(a); p = np.array([r * math.sin(A), r * math.cos(A), 0]); p[2] = Z[int((H - p[1]) / (2 * H) * k), int((p[0] + H) / (2 * H) * k)] - .4; et, er = np.array([math.cos(A), -math.sin(A), 0]), np.array([math.sin(A), math.cos(A), 0]); R = np.stack([er, et, [0, 0, 1]], 1); M = (np.eye(3), np.zeros(3)); go = lambda q: R @ (np.array(q, float) * s) + p
        b = lambda n, q, d, m: ball(n, (0, 0, 0), 1., m, d, (R * s, go(q)), 20); T = lambda n, P, rr, m: tube(n, [go(q) for q in P], np.asarray(rr) * s, m, 10)
        b('body', (0, 0, 13), (3.4, 8.2, 3.8), fur); b('hump', (0, -.5, 17.2), (2.3, 3.6, 3.2), fur); b('rump', (0, -5.5, 13), (3., 3.6, 3.6), fur); T('neck', [(0, 6.5, 13), (0, 10, 11.6), (0, 13, 14), (0, 14.2, 18.4)], [2.2, 1.7, 1.25, 1.1], fur); b('head', (0, 16, 19.2), (1.3, 3., 1.35), fur); T('tail', [(0, -8.8, 13), (0, -10, 8)], [.5, .3], dark)
        for i, (lx, ly) in enumerate(((-2., 5.6), (2., 5.6), (-2., -5.8), (2., -5.8))): f = walk * (1 if i in (0, 3) else -1) * 2.4; T('leg', [(lx, ly, 11), (lx, ly + f * .45, 6), (lx, ly + f, 0)], [1.35, .9, .7], fur)
        if c is not None: b('rug', (0, -.4, 15.6), (4.1, 4.6, 2.9), cloth[c]); b('pack', (-3.7, -.6, 13.2), (1.7, 3.2, 2.6), cloth[(c + 2) % 5]); b('pack', (3.7, -.6, 13.2), (1.7, 3.2, 2.6), cloth[(c + 2) % 5])
        if c in (0, 1): b('man', (0, -.4, 22.4), (1.9, 1.6, 3.6), cloth[2]); b('face', (0, -.2, 27), (1.45, 1.45, 1.5), cloth[(c + 1) % 5])
    def man(a, r, s, c):
        A = math.radians(a); x, y = r * math.sin(A), r * math.cos(A); z = Z[int((H - y) / (2 * H) * k), int((x + H) / (2 * H) * k)] - .3; tube('robe', [(x, y, z), (x, y, z + 6 * s), (x, y, z + 11 * s)], [2.5 * s, 2.1 * s, 1.2 * s], cloth[c], 14); ball('hd', (x, y, z + 12.8 * s), 1.5 * s, cloth[(c + 2) % 5], seg=16)
    A0 = 0 if KIT else 44; part('camels'); man(A0 + 14, 198, 1.5, 2); [camel(A0 - i * 16.5, 198 + 2.5 * math.sin(i * 1.9), 1.55, [0, 3, 4, 1, 2, 0][i], [1, -.7, .5, -1, .8, -.4][i]) for i in range(6)]; man(A0 - 6 * 16.5 + 3, 199, 1.5, 1); part()
    sky('#%02x%02x%02x' % tuple(int(int(cool[i:i + 2], 16) * .55) for i in (1, 3, 5)), cool, .75); lamp(286, 19, (.6, .6), 8200 if look != 3 else 3000, sun, see='matt', dist=24)


def shell():
    global GLOW; GLOW = .5; C = load('cell.npy'); m = mat('nacre', '#ffffff', .20, 0., Coat_Weight=1., Coat_Roughness=.05, Thin_Film_Thickness=470., Thin_Film_IOR=1.45, Specular_IOR_Level=.8); h = float(load('half.npy')[0]) * U * 2; lit = mat('lit', '#ffffff', .22, 0., Coat_Weight=1., Emission_Color=['#ff7a12', '#ff4f86', '#2fc4ff', '#ffa41e'][look], Emission_Strength=.62)
    for q in (m, lit):
        c, a, i = node(q, 'TexCoord'), node(q, 'Mapping'), node(q, 'TexImage', extension='EXTEND', interpolation='Cubic'); a.inputs['Scale'].default_value, a.inputs['Location'].default_value = (1 / h, 1 / h, 1), (.5, .5, 0); i.image = bpy.data.images.load(os.path.abspath(os.path.join(prep, 'nacre.png'))); link(q, c.outputs['Object'], a.inputs[0]); link(q, a.outputs[0], i.inputs[0]); link(q, i.outputs[0], psh(q).inputs['Base Color'])
    velvet = mat('velvet', ['#0a1f2e', '#2a0c18', '#f0ece6', '#0f2a20'][look], .6, 0., Sheen_Weight=.6, Coat_Weight=.0); M = load('mask.npy'); Z = load('z.npy'); slot = np.where(M | (Z > -50), 0, 2); plain = slot.copy(); slot[C == HOUR] = 1; field('shell', m=[m, lit, velvet], slot=slot.astype(np.int32), keep=236)
    global SLOT; hh = float(load('half.npy')[0]); q_ = np.linspace(-hh, hh, len(Z)); near = np.hypot(*np.meshgrid(q_, q_[::-1]))[:-1, :-1] < 236
    SLOT = lambda room: np.where(C == room, 1, plain)[:-1, :-1][near].astype(np.int32) if room is not None else plain[:-1, :-1][near].astype(np.int32)
    go = mat('go', GOLD, .10, 1.); lathe('rim', [(228, -60), (228, 4), (231, 7), (240, 7), (262, 7)], go); lathe('groove', [(214, -59), (216, -57), (218, -59)], go)
    pearl = mat('pearl', '#fbf3ea', .12, 0., Coat_Weight=1., Coat_Roughness=.02, Thin_Film_Thickness=420., Thin_Film_IOR=1.4, Sheen_Weight=.4); part('pearl'); SPOT['pearl'] = at(MA, 212)[:2]; ball('pearl', at(MA, 212, -40), 14, pearl, seg=80); part(); studio(1.15, 14, low=36)
HOUR = -3                                                                                # hour - 13


def curve_text(t, a, r, z, size, m, font='outfit_600', thick=.4, bevel=.15, flip=False):
    """letters that stand on a ring, each turned"""
    o = text(t, 0, 0, 0, size, m, font, thick, bevel); A = math.radians(-a + (180 if flip else 0)); p = at(a, r, z); o.location = tuple(q * U for q in p); o.rotation_euler = (0, 0, A); return o


def lens():
    al, rub, white, ora = mat('al', ['#101114', '#a4a8b0', '#16301f', '#0c1d42'][look], .34, 1. if look == 1 else .6, Coat_Weight=.3, Coat_Roughness=.3), mat('rub', '#0b0b0c', .55, 0., Coat_Weight=.15), mat('wh', '#f7f4ec' if look != 1 else '#101114', .4, 0., Emission_Color='#ffffff', Emission_Strength=.12 if look != 1 else 0.), mat('or', ['#ff7a1a', '#e0242c', '#ffc21a', '#39c6ff'][look], .4, 0., Emission_Color=['#ff6a10', '#e0242c', '#ffb010', '#20b0ff'][look], Emission_Strength=.35)
    n = 1440; a = np.linspace(0, 2 * np.pi, n, endpoint=False); bump_ = np.where((a * 60 / 6.2832 % 1) < .56, 0., -5.) ; prof = [(214, 30, 0), (216, 33, 0), (232, 33, 1), (240, 24, 1), (262, 0, 1)]; V = np.concatenate([np.stack([(r + bump_ * s) * np.sin(a), (r + bump_ * s) * np.cos(a), np.full(n, float(z))], 1) for r, z, s in prof]); i, j = np.meshgrid(np.arange(len(prof) - 1), np.arange(n), indexing='ij'); j2 = (j + 1) % n; mesh('grip', V, np.stack([i * n + j, i * n + j2, (i + 1) * n + j2, (i + 1) * n + j], -1).reshape(-1, 4)[:, ::-1], rub, 30)
    lathe('min', [(162, 20), (163, 23), (205, 29), (207, 29), (208, 26), (209, 20)], al); lathe('hour', [(116, 8), (117, 12), (157, 19), (159, 19), (160, 15)], al); lathe('gap', [(208, 18), (214, 18)], mat('blk', '#020203', .5)); lathe('gap2', [(158, 8), (163, 8)], mat('blk2', '#020203', .5)); lathe('chrome', [(110, 8), (111, 12.5), (114, 12.5), (115.5, 8)], mat('ch', STEEL, .08, 1.), 360)
    H, M = (0, 0) if KIT else (10 + 8 / 60, 8); part('mins')
    for q in range(60):
        A = (q - M) * 6; big = q % 5 == 0
        if big: curve_text(str(q or 60), A, 181, 26.4, 19, ora if q % 15 == 0 else white, 'sairasemicondensed_600')
        z = 28.6; tube('t', [at(A, 204, z + .25), at(A, 199 if big else 201, z - .4)], .75 if big else .42, white, 6)
    part('hours')
    for q in range(12): curve_text(str(q or 12), (q - H) * 30, 137, 16.2, 27, white, 'sairasemicondensed_600')
    for q in range(48): A = (q / 4 - H) * 30; tube('t', [at(A, 156, 19.1), at(A, 151 if q % 4 == 0 else 153.4, 18.4)], .7 if q % 4 == 0 else .4, ora if q % 4 == 0 else white, 6)
    part(); mesh('index', [(-7, 214, 33.5), (7, 214, 33.5), (0, 201, 33.5), (0, 211, 36)], [(0, 2, 3), (2, 1, 3), (1, 0, 3)], ora, 1)
    blk = mat('barrel', '#08080a', .42, .3); lathe('name', [(109.6, 8), (108.8, 6.6), (95.2, .6), (94.6, -.6)], mat('name', '#0b0b0d', .36, .5, Coat_Weight=.25, Coat_Roughness=.35)); pr = []; r, z = 94.4, -.8      # a smooth ring round the glass, for small words
    for q in range(5): pr += [(r, z), (r - .6, z - 5), (r - 3.6, z - 5.6)]; r -= 4.4; z -= 9.7
    lathe('barrel', pr + [(r, z - 26)], blk, 360, 20); zb = z - 26; steel = mat('blade', '#2a2c31', .30, 1.); N = 9; ro = 38.
    for q in range(N):
        A = 2 * math.pi * q / N; P = [(ro * math.sin(A), ro * math.cos(A)), (ro * math.sin(A + 2 * math.pi / N), ro * math.cos(A + 2 * math.pi / N)), (92 * math.sin(A + 1.30), 92 * math.cos(A + 1.30)), (92 * math.sin(A + .32), 92 * math.cos(A + .32))]; mesh('blade', [(x, y, zb + 1.2 * (1 if i in (0, 3) else -.4) + .0 * q) for i, (x, y) in enumerate(P)] + [(x, y, zb - 2) for x, y in P], [(3, 2, 1, 0)], steel, 1)
    deep = mat('deep', '#050308', .3, 0., Emission_Color=['#3a1a6a', '#123a6a', '#0f4a3a', '#5a1a3a'][look], Emission_Strength=.35); lathe('deep', [(0, zb - 40), (90, zb - 40)], deep)
    def coat(R, z0, rr, c, k):
        """the front of a glass: only its coloured shine"""
        m = bpy.data.materials.new('coat'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear(); g, t, x, f, o, u = (N.new('ShaderNode' + s) for s in ('BsdfGlossy', 'BsdfTransparent', 'MixShader', 'LayerWeight', 'OutputMaterial', 'Math')); g.inputs['Roughness'].default_value = .01; g.inputs[0].default_value = hexc(c); f.inputs[0].default_value = .25; u.operation, u.inputs[1].default_value = 'MULTIPLY_ADD', .8; u.inputs[2].default_value = k; L.new(f.outputs[0], u.inputs[0]); L.new(u.outputs[0], x.inputs[0]); L.new(t.outputs[0], x.inputs[1]); L.new(g.outputs[0], x.inputs[2]); L.new(x.outputs[0], o.inputs[0]); s = 1 if R > 0 else -1; R = abs(R); q = np.linspace(0, 1, 40) * rr; o = lathe('glass', [(p, z0 + s * (math.sqrt(R * R - p * p) - R)) for p in q], m, 200, 0); o.visible_shadow = False
    K = [('#b06cff', '#39ffb0', '#ff9a3c', '#4a7dff'), ('#ff9a3c', '#6ad0ff', '#b06cff', '#ffffff'), ('#39ffb0', '#ff5fa8', '#ffe03c', '#4a7dff'), ('#ff4f9a', '#4a7dff', '#ffb43c', '#39ffb0')][look]
    coat(150, 14, 104, K[0], .10); coat(-190, -8, 92, K[1], .09); coat(105, -20, 84, K[2], .08); coat(-120, -40, 74, K[3], .08); coat(80, -46, 60, K[0], .07)
    studio(1.15, 13); lamp(322, 58, (3.2, 3.2), 26, see='shine'); lamp(142, 62, (2.2, 2.2), 12, (.9, .95, 1), see='shine'); lamp(60, 50, (.5, 5), 14, see='shine')      # boxes and a bar: he loved these reflections (30 Dec)


def radio():
    global GLOW; GLOW = .5
    def glow(n, f, k): m = mat(n, '#050302', .3, 0.); i = photo(m, f); link(m, i.outputs[0], psh(m).inputs['Emission Color']); psh(m).inputs['Emission Strength'].default_value = k; return m
    lathe('scale', [(68, -9), (236, -9)], glow('scale', 'scale.png', 1.9)); br, bk = mat('br', BRASS, .14, 1.), mat('bake', ['#1c0905', '#e9ddc4', '#120a08', '#0c1018'][look], .10, 0., Coat_Weight=1., Coat_Roughness=.02)
    lathe('rim', [(227, -9), (228, 4), (231, 8), (236, 8), (237.5, 4), (262, 4)], bk, 360, 20); lathe('ring', [(226, -9), (226, 1), (227.5, 3), (229, 1), (229, -9)], br, 360, 0); lathe('eyering', [(56, -9), (56, 8), (59, 12), (66, 12), (70, 8), (71, -9)], bk, 256, 0); lathe('eyebr', [(53, -8), (53, 9), (55, 11), (57, 9), (57, -8)], br, 256, 0)
    lathe('eye', [(0, -4), (54, -4)], glow('eye', 'eye.png', 2.6)); lathe('cap', [(0, 6), (10, 5.4), (15, 3), (17, -2)], mat('cap', '#050505', .2, 0., Coat_Weight=1.), 96, 0)
    N = mat('needle', '#ff2412', .3, 0., Emission_Color='#ff1c0c', Emission_Strength=5.); W = mat('needle2', '#fff4dc', .3, 0., Emission_Color='#ffe6b4', Emission_Strength=3.)
    part('minute'); tube('m', [at(MA, 71, 1), at(MA, 224, 1)], 1.5, N, 12); part('hour'); tube('h', [at(HA, 71, -2), at(HA, 148, -2)], 2.6, N, 12); ball('d', at(HA, 137, -2), 4.4, N); part('second'); ball('s', at(SA, 219.5, 0), 3., W); part()
    g = bpy.data.materials.new('glass'); g.use_nodes = True; S, L = g.node_tree.nodes, g.node_tree.links; S.clear(); a, t, x, o = (S.new('ShaderNode' + s) for s in ('BsdfGlossy', 'BsdfTransparent', 'MixShader', 'OutputMaterial')); a.inputs['Roughness'].default_value = .01; x.inputs[0].default_value = .045; L.new(t.outputs[0], x.inputs[1]); L.new(a.outputs[0], x.inputs[2]); L.new(x.outputs[0], o.inputs[0]); q = np.linspace(0, 1, 40); o = lathe('dome', [(228 * k, 22 - 16 * k * k) for k in q], g, 256, 0); o.visible_shadow = False
    sky('#060504', '#5a5048', .7); lamp(318, 42, (4.6, 4.6), 3.4, (1, .95, .88), see='shine'); lamp(330, 62, (6, .5), 9, see='shine'); lamp(110, 30, (5, 1.4), 2.2, (1, .9, .8), see='shine'); lamp(318, 45, (5, 5), 2.5, (1, .95, .88), see='matt'); lamp(205, 30, (6, 1), 2, (1, .85, .7), see='shine')
