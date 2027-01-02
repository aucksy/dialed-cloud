"""WINDWARD: a sailing yacht from straight above, hard on the wind: teak, white sails, deep blue water. The time is the large number on the big sail; the facts glow under the smoked deck windows. Water runs past each second. At the new minute SHE TACKS: the sails swing over, the yacht leans to the other side, and the new sail shows the new minute. The wrist makes her heel."""
exec(open(os.path.join(HERE, 'info_w4kit.py'), encoding='utf8').read(), globals())
LEAN, SWING, GLOW, EXP = 2.5, 16., .0, .0
SEA, SEA2, RED, GLASSC = [('#06275a', '#0d4f8e', '#d8342a', '#10151c'), ('#0b4a5c', '#17808a', '#e08a1c', '#1a1a1c'), ('#141b2c', '#2c3c5c', '#e7b23c', '#0c0e12'), ('#0b6f8c', '#25a3b4', '#18a0a0', '#12222a')][look]
HEEL, SIDE, FLAT = 35., 100., .42
B = 82.                                                                                # half of her width


def half(y):
    return np.where(y > -20, B * np.sqrt(np.clip(1 - (np.maximum(y + 20, 0) / 207) ** 2.5, 0, 1)), B - 7 * (np.maximum(-20 - y, 0) / 150) ** 2)
def hull(d=0., n=70): y = np.linspace(-170 + d, 187 - 1.4 * d, n) ; y = -170 + d + (357 - 2.4 * d) * np.sin(np.linspace(0, np.pi / 2, n)) ; w = np.maximum(half(y) - d, .3); return [(a, b) for a, b in zip(w, y)] + [(-a, b) for a, b in zip(w[::-1], y[::-1])]


def main_sail(s, n=44, k=40):
    """points of the big sail, blown to the side s"""
    u, v = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, k), indexing='ij'); c = 192 * (1 - u) + 122 * u + 15 * np.sin(np.pi * u); a = np.radians(5 + 9 * u); z = 27 + 455 * u; y = 45 - v * c * np.cos(a); x = s * (v * c * np.sin(a) + .115 * c * np.sin(np.pi * v ** .8) * (.55 + .6 * np.sin(np.pi * min(1, .9)) * u ** .0)); return np.stack([x, y, z], -1), n, k
def jib(s, n=40, k=28):
    u, v = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, k), indexing='ij'); u = u[..., None] * .985; v = v[..., None]; A, Hd, C = np.array([0, 181, 22.]), np.array([0, 57, 410.]), np.array([s * 15, 50, 25.]); p = (A + (Hd - A) * u) + v * ((C + (Hd - C) * u) - (A + (Hd - A) * u)); w = 120 * (1 - u); p = p + np.array([s, 0, 0]) * .13 * w * np.sin(np.pi * v ** .8) - np.array([0, 1, 0]) * 9 * np.sin(np.pi * u) * v * 0; return p, n, k


def cloth(n, P, m):
    V, a, b = P; i, j = np.meshgrid(np.arange(a - 1), np.arange(b - 1), indexing='ij'); return mesh(n, V.reshape(-1, 3), np.stack([i * b + j, i * b + j + 1, (i + 1) * b + j + 1, (i + 1) * b + j], -1).reshape(-1, 4), m, 0)


def build():
    global SEAMAP, FOAMMAP, FOAM
    # the sea
    m = mat('sea', SEA, .07, 0., IOR=1.33); c = node(m, 'TexCoord'); SEAMAP = node(m, 'Mapping'); link(m, c.outputs['Object'], SEAMAP.inputs[0]); a, b, d, r = node(m, 'TexNoise'), node(m, 'TexNoise'), node(m, 'Math', operation='MULTIPLY_ADD'), node(m, 'ValToRGB'); q = node(m, 'Mapping'); q.inputs['Scale'].default_value = (1., 1.9, 1.); q.inputs['Rotation'].default_value = (0, 0, .5); link(m, SEAMAP.outputs[0], q.inputs[0])
    for t, s, k, e in ((a, 2.1, 6., .55), (b, 9., 5., .6)): t.inputs['Scale'].default_value, t.inputs['Detail'].default_value, t.inputs['Roughness'].default_value, t.inputs['Distortion'].default_value = s, k, e, .7; link(m, q.outputs[0], t.inputs['Vector'])
    link(m, b.outputs[0], d.inputs[0]); d.inputs[1].default_value = .30; link(m, a.outputs[0], d.inputs[2]); bump(m, d.outputs[0], .16, .8); e = r.color_ramp.elements; e[0].position, e[1].position, e[0].color, e[1].color = .50, .80, hexc(SEA), hexc(SEA2); link(m, d.outputs[0], r.inputs[0]); link(m, r.outputs[0], psh(m).inputs['Base Color']); part('sea'); plate('sea', [rr(560, 560, 1)], -32, 2, m, .1, 1)
    # foam: where the mask is, and only in flakes
    n = 620; X, Y = net(n, 620); w = half(np.clip(Y, -170, 186)) * (Y < 187); out_ = np.abs(X) * 1. - w * .86; bow = np.exp(-(np.maximum(out_, 0) / (5 + .16 * np.maximum(187 - Y, 0))) ** 1.5) * soft(195 - Y, 0, 22) * (Y > -176) * .92; arms = sum(np.exp(-((np.abs(X) - (w * .7 + .44 * np.maximum(178 - Y, 0))) / (5 + .05 * np.maximum(178 - Y, 0))) ** 2) for _ in (0,)) * soft(178 - Y, 0, 30) * np.exp(-np.maximum(178 - Y, 0) / 190) * .72; stern = np.exp(-(np.abs(X) / (66 + .22 * np.maximum(-160 - Y, 0))) ** 4) * soft(-150 - Y, 0, 16) * (1.02 - .0016 * np.maximum(-160 - Y, 0)); M = np.clip(np.maximum(np.maximum(bow, arms), stern), 0, 1)
    f = FOAM = mat('foam', '#f4f9fb', .75, 0.); i, _ = lay(f, paint('foam', np.repeat(M[..., None], 3, 2), True), 620); c = node(f, 'TexCoord'); FOAMMAP = node(f, 'Mapping'); FOAMMAP.inputs['Scale'].default_value = (1., .62, 1.); link(f, c.outputs['Object'], FOAMMAP.inputs[0]); a = node(f, 'TexNoise'); a.inputs['Scale'].default_value, a.inputs['Detail'].default_value, a.inputs['Roughness'].default_value, a.inputs['Distortion'].default_value = 4.6, 9., .68, 1.2; link(f, FOAMMAP.outputs[0], a.inputs['Vector']); d = node(f, 'Math', operation='MULTIPLY_ADD'); link(f, i.outputs[0], d.inputs[0]); d.inputs[1].default_value = .62; link(f, a.outputs[0], d.inputs[2]); r = node(f, 'MapRange'); link(f, d.outputs[0], r.inputs[0]); r.inputs[1].default_value, r.inputs[2].default_value = .86, 1.14; link(f, r.outputs[0], psh(f).inputs['Alpha']); bump(f, d.outputs[0], .03, .5); part('foam'); o = plate('foam', [rr(616, 616, 1)], -29.6, .3, f, .05, 1); no_shadow(o)
    # the yacht
    white = mat('hull', '#f6f7f6', .22, 0., Coat_Weight=.7, Coat_Roughness=.06); teak = mat('teak', '#b98a55', .55, 0.); i = picture(teak, 'teak.png', 200, 400); noise(teak, 70., 2., (1, 1, 1), .002, .2); steel = metal('steel', STEEL, .16); carbon = mat('carbon', '#15171b', .3, 0., Coat_Weight=.6); glass = mat('window', GLASSC, .06, 0., Coat_Weight=1., Coat_Roughness=.03); glowm = light('glow', '#fff6e4', 1.25); dark = matte('dark', '#23262c', .7); rope, red = matte('rope', '#e9e6dc', .8), matte('red', RED, .7, .2)
    part('boat'); loft('hull', [(hull(20), -30), (hull(9), -18), (hull(2), -6), (hull(0), 0), (hull(.5), 3), (hull(1.6), 4.2)], white, 0, 6, 50); plate('deck', [hull(6)], 3.6, 1.3, teak, .4)
    roof = lambda d: [(x, y) for x, y in rr(52 - 2 * d, 62 - 2 * d, 22, 0, 130)]; loft('roof', [(roof(0), 4.5), (roof(1), 9), (roof(4), 11), (roof(9), 11.8)], white, -.4, 6, 50)
    plate('cockpit', [rr(104, 46, 11, 0, -139)], 4.6, .7, dark, .2); plate('cockpit frame', [rr(109, 51, 13, 0, -139), rr(103, 45, 11, 0, -139)], 4.5, 3.4, white, .9)
    for s in (-1, 1):
        for y, sg, t in ((76, 'steps', '6432'), (25, 'heart', '68'), (-26, 'battery', '78%'), (-77, 'sun', '21°')): x = s * 42; plate('window frame', [rr(68, 47, 9, x, y), rr(62, 41, 6.5, x, y)], 4.6, 1.9, steel, .6); plate('window', [rr(62.5, 41.5, 6.5, x, y)], 4.6, 1.2, glass, .2); part(f'crew{0 if s < 0 else 1}'); fact(sg, t, x, y, 5.7, glowm, 26, 13.5, gap=2.5, h=.35, sx=1.18); part('boat')
        lathe('wheel', [(13.2, 15), (14.6, 16), (16, 15), (14.6, 14), (13.2, 15)], carbon, 64, 30, (s * 30, -137)); [tube('spoke', [(s * 30, -137, 15), (s * 30 + at(a, 14)[0], -137 + at(a, 14)[1], 15)], .6, steel, 6) for a in range(0, 360, 72)]
        for y in (100, 50, 0, -50, -102): w = float(half(np.array(float(y)))) - 3.; tube('post', [(s * w, y, 4), (s * w, y, 19)], .75, steel, 8)
        tube('rail', [(s * (float(half(np.array(float(y)))) - 3.), y, 18.6) for y in np.linspace(140, -150, 40)], .45, steel, 6)
        for y in (2, -52): lathe('winch', [(0, 12), (3, 12), (3.4, 11.4), (2.8, 9), (4, 6), (4, 4)], steel, 40, 30, (s * 12, y - 52 if y < 0 else y - 10))
        tube('shroud', [(s * 70, 50, 5), (s * 26, 47, 210), (0, 45, 396)], .7, steel, 6)
    tube('mast', [(0, 47.5, 5), (0, 46, 488)], [4.2, 2.8], carbon, 16); tube('stay', [(0, 183, 8), (0, 57, 414)], .8, steel, 6); tube('bow rail', [(-20, 166, 16), (-10, 178, 17.5), (0, 183, 18), (10, 178, 17.5), (20, 166, 16)], .9, steel, 8); tube('spreader', [(-26, 46, 210), (26, 46, 210)], 1.1, carbon, 8); tube('sheet', [(0, -136, 24), (0, -128, 6)], .8, rope, 6)
    for j, s in enumerate((1, -1)):                                                      # the sails for each side; the first with the old minute
        sm = mat(f'sail{j}', '#ffffff', .72, 0., Sheen_Weight=.15); i, _ = lay(sm, bpy.data.images.load(os.path.abspath(os.path.join(prep, f'sail{j}.png'))), 500, 360, 250, 10, 'zy'); noise(sm, 5., 3., (1, 1, 1), .03, .12)
        if s < 0: q = next(x for x in sm.node_tree.nodes if x.bl_idname == 'ShaderNodeMapping' and abs(x.inputs['Scale'].default_value[0] - 1 / (500 * U)) < 1e-6); q.inputs['Scale'].default_value[0] *= -1; q.inputs['Location'].default_value[0] = 1.; TIMEFIX.append(q)
        link(sm, i.outputs[0], psh(sm).inputs['Base Color']); link(sm, i.outputs[0], psh(sm).inputs['Emission Color']); psh(sm).inputs['Emission Strength'].default_value = .16; part(f'sails{j}'); P = main_sail(s); cloth('main', P, sm); cloth('jib', jib(s), sm); V = P[0]; tube('boom', [V[0, 0] + (0, 0, -3), V[0, -1] + (0, 0, -3)], [3.2, 2.6], carbon, 12); tube('leech', V[:, -1], .7, rope, 6); tube('head', V[-1], 1.4, carbon, 8)
        part(f'crew{j}'); g = np.random.default_rng(8)
        for y, jac, cap in ((52, red, white), (-2, matte('navy', '#1c3a6e', .7, .2), red), (-50, red, white)): x = -s * (B - 3); ball('back', (x, y, 17), 1, jac, (6., 8.4, 8), seg=20); ball('hat', (x + s * .5, y, 27), 1, cap, (4.2, 4.2, 3.4), seg=20); ball('peak', (x - s * 4, y, 26), 1, cap, (3, 3., .8), seg=12); [tube('arm', [(x, y + k * 7, 20), (x + s * 7, y + k * 9, 16), (x + s * 11, y + k * 7, 11)], [2.5, 2.1, 1.5], jac, 8) for k in (-1, 1)]; tube('legs', [(x, y + 3, 11), (x - s * 11, y + 3.5, 9), (x - s * 13, y + 3.5, 0)], [2.9, 2.5, 2], dark, 8); tube('legs', [(x, y - 3, 11), (x - s * 11, y - 3.5, 9), (x - s * 13, y - 3.5, 0)], [2.9, 2.5, 2], dark, 8)
        x = -s * 38; ball('helm', (x, -158, 19), 1, white, (8, 5.6, 8), seg=20); ball('hat', (x, -157, 29), 1, red, (4.2, 4.2, 3.4), seg=20); [tube('arm', [(x + k * 7, -157, 21), (x + k * 10, -150, 18), (x + k * 6, -144, 16)], [2.4, 2., 1.5], white, 8) for k in (-1, 1)]
    part(''); sky('#9fc4ea', '#dcebfb', .75); sun(305, 47, 4.1, (1, .96, .88), .6); lamp(330, 62, (3, 3), 3., (1, .97, .9), see='shine')


TIMEFIX = []


def pose(n):
    q = ease((n.t - 59.35) / 1.5) if n.i is not None else 0.; over = spring(n.t - 60.55, .8, 2.4) * 5 if n.i is not None else 0; w = n.w if n.i is None else late(n, .1); roll = mix(HEEL, -HEEL, q) - over + 5.5 * w + 1.1 * math.sin(n.t * 1.7); left = roll > 0; x = mix(-SIDE, SIDE, q); yaw = mix(4., -4., q) - 9 * math.sin(math.pi * q) * 0
    M = Matrix.Translation(Vector((x, -5, 30)) * U) @ Matrix.Scale(.95, 4) @ Matrix.Diagonal((1, 1, FLAT, 1)) @ Matrix.Rotation(math.radians(roll), 4, 'Y')
    for p in ('boat', 'sails0', 'sails1', 'crew0', 'crew1'):
        for o in of(p): o.matrix_world = M @ _first.setdefault(o.name, o.matrix_world.copy()); o.hide_render = p[-1] in '01' and (p[-1] == '0') != left
    d = n.t * 78 * U; SEAMAP.inputs['Location'].default_value = (.12 * d, d, 0); FOAMMAP.inputs['Location'].default_value = (0, .62 * d * 1.15, 0); move('foam', x=x, y=-5, k=(.95, .95, 1))
