# wow4.py: the fourth set of "never seen" faces. wow.py reads this file, so all its tools are here.


def paint(m, f, h, k=None, data=False, to='Base Color'):
    """a picture over a landscape that is 2 h wide"""
    c, a, i = node(m, 'TexCoord'), node(m, 'Mapping'), node(m, 'TexImage', extension='EXTEND', interpolation='Cubic'); w = 2 * h * U; a.inputs['Scale'].default_value, a.inputs['Location'].default_value = (1 / w, 1 / w, 1), (.5, .5, 0); i.image = bpy.data.images.load(os.path.abspath(os.path.join(prep, f)))
    if data: i.image.colorspace_settings.name = 'Non-Color'
    link(m, c.outputs['Object'], a.inputs[0]); link(m, a.outputs[0], i.inputs[0]); link(m, i.outputs[0], psh(m).inputs[to]); return i


def frame(p, A):
    """a small animal: x = its right side, y = ahead, z = up; A = the way it looks (clockwise from the top)"""
    a = math.radians(A); return np.stack([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]], 1), np.array(p, float)


def beach():
    h = float(load('half.npy')[0]); m = mat('sand', '#ffffff', .9, 0., Specular_IOR_Level=.4); paint(m, 'col.png', h); paint(m, 'rough.png', h, data=True, to='Roughness'); noise(m, 260, 2, dist=.0035, k=.5)
    if look == 2: global GLOW; GLOW = .5; paint(m, 'glow.png', h, to='Emission Color'); psh(m).inputs['Emission Strength'].default_value = 2.2
    field('beach', m=m, keep=262 if SHEET != 'sea' else 400); Z = load('z.npy'); k = len(Z); H = lambda x, y: Z[int((h - y) / (2 * h) * k), int((x + h) / (2 * h) * k)]
    SHEET == 'sea' and part('dry')
    st = mat('star', ['#f0703a', '#ff6a78', '#ff8a3c', '#f0703a'][look], .7, 0.); noise(st, 60, 2, dist=.02, k=1.); x, y = -158, 6; z = H(x, y) + 2
    for q in range(5): a = q * 72 + 14; tube('arm', [(x, y, z + 1.6), (x + 13 * math.sin(math.radians(a)), y + 13 * math.cos(math.radians(a)), z + 1.6), (x + 29 * math.sin(math.radians(a + 5)), y + 29 * math.cos(math.radians(a + 5)), z - .6)], [7.6, 5.4, 1.5], st, 16)
    ball('hub', (x, y, z + 1.), 8, st, (1, 1, .75)); g = np.random.default_rng(5); peb = [mat(f'peb{i}', c, .35, 0., Coat_Weight=.5) for i, c in enumerate(('#f4efe6', '#8d8f94', '#c9a27e', '#5a5e66', '#e6c7b6'))]
    for q in range(26): a, r = g.uniform(0, 360), g.uniform(150, 232); x, y, _ = at(a, r); s = g.uniform(1.5, 4.4); (ball('p', (x, y, H(x, y) + s * .2), s, peb[g.integers(0, 5)], (1, g.uniform(.65, .95), .6), seg=20) if y > -88 else None)
    part('crab' if KIT else '')
    red, dk = mat('crab', '#e2321c', .28, 0., Coat_Weight=.6), mat('eye', '#0a0a0a', .1); x, y, _ = at(64, 184); R, p = frame((x, y, H(x, y) + 8), 64); R = R * 1.4; w = lambda q: R @ np.array(q, float) + p
    ball('shell', (0, 0, 0), 1., red, (10.5, 7.6, 4.8), (R, p)); [ball('spot', (0, 0, 0), 1., mat('dot', '#ff8a5a', .4), (1.6, 1.3, .6), (R, w((sx, sy, 4.1)))) for sx, sy in ((-3.4, 1), (3.4, 1), (0, -2.6))]
    for s in (-1, 1):
        for q in range(4): b = -5 + q * 3.0; tube('leg', [w((s * 8, b, 0)), w((s * 15.5, b * 1.5 - 1, 3)), w((s * 20.5, b * 2.1 - 2.2, -5.5))], [1.35, 1.1, .4], red, 10)
        tube('claw arm', [w((s * 7, 5, 0)), w((s * 12.5, 10.5, 1.4)), w((s * 9.4, 15.6, 1.4))], [1.7, 1.8, 2.2], red, 12); ball('claw', (0, 0, 0), 1., red, (3.7, 5.2, 2.7), (R, w((s * 7.2, 19.4, 1.4)))); ball('eye', w((s * 2.7, 8.2, 3.4)), 1.35, dk, seg=16); tube('stalk', [w((s * 2.5, 6.4, 1.6)), w((s * 2.7, 8.2, 3.2))], .6, red, 8)
    part()
    sky('#9ab4d8', '#e6f0ff', .75); lamp(305, 34, (.7, .7), 1250, (1, .93, .82), see='matt', dist=16); lamp(330, 55, (4, 1.2), 9, (1, .97, .92), see='shine'); lamp(20, 62, (5, 3), 2.2, see='shine')


def balloon(x, y, z, r, cols, n=24, rows=None, tilt=(0, 0)):
    """a hot air balloon from above: silk between the seams, a crown in the middle"""
    N, K = n * 14, 60; a = np.linspace(0, 2 * np.pi, N, endpoint=False); q = np.linspace(.035, 1., K) * math.radians(118); s = np.abs(np.sin(a * n / 2)) ** .55; V = np.stack([(r * np.sin(t) * (1 - .055 * (1 - s) * math.sin(min(t, 1.57)))) * f(a) for t in q for f in (np.sin, np.cos)], 0).reshape(K, 2, N); Zz = np.stack([r * (math.cos(t) * .96 - 1) + r * .030 * s * math.sin(min(t, 1.57)) * 1. for t in q]); V = np.concatenate([V, Zz[:, None]], 1).transpose(0, 2, 1).reshape(-1, 3); i, j = np.meshgrid(np.arange(K - 1), np.arange(N), indexing='ij'); j2 = (j + 1) % N; g = (j // 14) % n; slot = np.vectorize(cols)(g, i / (K - 1)).astype(np.int32); V = V + (x, y, z); mesh('silk', V, np.stack([i * N + j, (i + 1) * N + j, (i + 1) * N + j2, i * N + j2], -1).reshape(-1, 4)[:, ::-1], SILK, 0, slot.ravel()); lathe('crown', [(0, .3), (r * .035, .2), (r * .045, -.3)], mat('crown', '#f4efe4', .4), 48, xy=(0, 0)).location = (x * U, y * U, (z + .4) * U)
    return lambda p: np.array([p[0] + x, p[1] + y, z + r * (math.sqrt(max(0., 1 - (p[0] ** 2 + p[1] ** 2) / r ** 2)) * .96 - 1) + r * .034])


def drape(t, x, y, size, on, m, font='outfit_600'):
    """letters that lie on a round thing"""
    o = text(t, x, y, 0, size, m, font, .5, .1, res=2); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); import bmesh
    b = bmesh.new(); b.from_mesh(me); bmesh.ops.triangulate(b, faces=b.faces); bmesh.ops.subdivide_edges(b, edges=[e for e in b.edges if e.calc_length() > .06], cuts=3, use_grid_fill=False); bmesh.ops.triangulate(b, faces=b.faces)
    for v in b.verts: q = on((v.co.x / U + x, v.co.y / U + y)); v.co = Vector((q[0] * U, q[1] * U, q[2] * U + v.co.z + .004))
    b.to_mesh(me); b.free(); me.shade_smooth(); me.set_sharp_from_angle(angle=.6); q = bpy.data.objects.new('w', me); col.objects.link(q)


def aloft():
    global SILK; C = [('#fff3e0', '#ff5a3c', '#ffb52e', '#12355b', '#1fa39a', '#ff8fa3', '#fff3e0'), ('#ffe06c', '#2f7bff', '#8f5bd6', '#2b1f63', '#19b5c9', '#ffffff', '#fffaf0'), ('#138078', '#d8452f', '#f2b01e', '#3a1c3f', '#1e8a80', '#f6ead2', '#fff0d6'), ('#cc2229', '#1f5fe0', '#ffc52e', '#13295c', '#12988a', '#ff8a5c', '#ffffff')][look]; SILK = [mat(f'silk{i}', c, .42, 0., Sheen_Weight=.35, Coat_Weight=.18, Coat_Roughness=.25) for i, c in enumerate(C)]
    m = mat('land', '#ffffff', 1.); p = photo(m, 'land.png'); link(m, p.outputs[0], psh(m).inputs['Emission Color']); psh(m).inputs['Base Color'].default_value = (0, 0, 0, 1); psh(m).inputs['Specular IOR Level'].default_value = 0; psh(m).inputs['Emission Strength'].default_value = .95; mesh('land', [(-420, -420, -330), (420, -420, -330), (420, 420, -330), (-420, 420, -330)], [(0, 1, 2, 3)], m, 0); [n_ for n_ in m.node_tree.nodes if n_.bl_idname == 'ShaderNodeMapping'][0].inputs['Scale'].default_value = (1 / 8.4, 1 / 8.4, 1)
    white = mat('wh', '#ffffff', .4); ink = mat('ink', C[3], .4)
    part('b0' if KIT else ''); on = balloon(0, 0, 40, 128, lambda g, t: (1 if g % 2 else 2) if t > .78 else (3 if .735 < t <= .78 else 0)); KIT or [drape('10:08', 0, -40, 62, on, ink if look < 2 else SILK[6]), drape('WED 30', 0, 44, 18, on, SILK[1] if look < 2 else SILK[2])]
    for n_, (a, r, z, R, c, t) in enumerate(((58, 186, -70, 60, lambda g, t: [1, 6][(g + int(t * 9)) % 2], '6.4K'), (128, 180, -30, 54, lambda g, t: [4, 6][(g // 2) % 2], '72'), (206, 186, -90, 62, lambda g, t: [2, 3, 2, 6][g % 4], '84'), (278, 182, -20, 52, lambda g, t: 5 if t < .4 else [1, 5][g % 2], '30'), (338, 200, -130, 58, lambda g, t: 3 if int(t * 8) % 2 else 4, ''))):
        part(f'b{n_ + 1}' if KIT else ''); x, y, _ = at(a, r); SPOT[f'b{n_ + 1}'] = (x, y); f = balloon(x, y, z, R, c); o = [ball('badge', (0, 0, 0), 1., white, (1, 1, 1)) for _ in ()]
        if t: disc = lathe('badge', [(0, 0), (12, -.8), (20, -2.6), (22.5, -4.)], white, 96, 0); disc.location = (x * U, y * U, (f((0, 0))[2] + 1.6) * U); KIT or text(t, x, y, f((0, 0))[2] + 2.4, 17, ink, 'outfit_600', .4, .1)
    part()
    sky('#b9c8ea', '#fff0e0', .85); lamp(300, 30, (.8, .8), 560, (1, .88, .70), see='matt', dist=16); lamp(318, 45, (5, 4), 1.6, (1, .95, .88), see='shine'); LENS.append(9.)


def pond():
    W, L, F = [('#07443d', '#2f7d3a', '#ff7fb0'), ('#0a1838', '#3a8a6a', '#fff0f4'), ('#1a0f24', '#4a7a4a', '#ffb45a'), ('#0b3a4a', '#6aa84a', '#ff5f8a')][look]; m = mat('water', W, .03, 0., Emission_Color=W, Emission_Strength=.30, Specular_IOR_Level=.8, IOR=1.4, Coat_Weight=.6, Coat_Roughness=.0); u_ = photo(m, 'under.png'); link(m, u_.outputs[0], psh(m).inputs['Base Color']); link(m, u_.outputs[0], psh(m).inputs['Emission Color']); part('calm' if KIT else ''); field('water', 'calm.npy' if KIT else 'z.npy', m=m, keep=262); part('duck' if KIT else ''); KIT and field('wake', m=m, keep=262); part(); pad, vein = mat('pad', L, .32, 0., Coat_Weight=.35, Coat_Roughness=.2), mat('vein', '#8fc06a', .5); g = np.random.default_rng(7); pet = mat('petal', F, .4, 0., Sheen_Weight=.3, Subsurface_Weight=.0); pet2 = mat('petal2', '#fff2f6' if look != 1 else '#ffc2d6', .4); yel = mat('yel', '#ffcf3a', .5)
    def leaf(x, y, r, a, z):
        q = np.linspace(math.radians(12), math.radians(348), 90); K = 10; V = [(0, 0, z)]; 
        for t in np.linspace(.12, 1, K): V += [(r * t * math.sin(b), r * t * math.cos(b), z + (1.5 * max(0, t - .86) / .14 if t > .86 else 0) + .25 * math.cos(b * 13) * t) for b in q]
        V = np.array(V); A = math.radians(a); R = np.array([[math.cos(A), math.sin(A), 0], [-math.sin(A), math.cos(A), 0], [0, 0, 1]]); V = V @ R.T + (x, y, 0); n = len(q); F_ = [(1 + i * n + j, 1 + (i + 1) * n + j, 1 + (i + 1) * n + j + 1, 1 + i * n + j + 1) for i in range(K - 1) for j in range(n - 1)]; mesh('leaf', V, np.array(F_)[:, ::-1], pad, 0)
        for b in np.linspace(math.radians(24), math.radians(336), 13): P = np.array([(r * t * math.sin(b), r * t * math.cos(b), z + .35) for t in (.05, .5, .92)]) @ R.T + (x, y, 0); tube('v', P, [.55, .4, .15], vein, 6)
    def lotus(x, y, s, z):
        for n, r, w, up, mm, off in ((9, 17, 5.6, .34, pet, 0), (8, 13.5, 5., .72, pet, 20), (6, 9, 4., 1.15, pet2, 0)):
            for i in range(n):
                a = math.radians(i * 360 / n + off); t = np.linspace(0, 1, 14); v = np.linspace(-1, 1, 7); wd = w * np.sin(np.pi * t ** .8) ** .8; V = [(wd[i_] * k, r * tt, z + r * up * tt ** 1.7 + 1.6 * k * k * math.sin(math.pi * tt)) for i_, tt in enumerate(t) for k in v]; R = np.array([[math.cos(a), math.sin(a), 0], [-math.sin(a), math.cos(a), 0], [0, 0, 1]]); V = (np.array(V) * (s, s, 1)) @ R.T + (x, y, 0); mesh('p', V, [(i_ * 7 + j, i_ * 7 + j + 1, i_ * 7 + j + 8, i_ * 7 + j + 7) for i_ in range(13) for j in range(6)], mm, 0)
        ball('c', (x, y, z + 3), 4 * s, yel, (1, 1, .8))
    for h in range(12):
        x, y, _ = at(h * 30 + g.uniform(-2, 2), 205); r = g.uniform(21, 26); leaf(x, y, r, g.uniform(0, 360), 1.5)
        if h % 3 == 1: q = at(h * 30 + 13, 222); leaf(q[0], q[1], r * .62, g.uniform(0, 360), 1.2)
        if h == 10: part('lotus' if KIT else ''); lotus(x, y, 1.5, 3); part(); SPOT['lotus'] = (x, y)
        elif h % 3 == 0: ball('bud', (x + 5, y + 3, 5), 5, pet, (.8, .8, 1.3), seg=24)
    def duck(A, s, kind):
        p = at(A, 132, 0); R, o = frame(p, A + 90); b = lambda n, q, d, mm, sg=40: ball(n, (0, 0, 0), 1., mm, tuple(np.array(d) * s), (R, R @ (np.array(q, float) * s) + o), sg); T = lambda n, P, rr, mm: tube(n, [R @ (np.array(q, float) * s) + o for q in P], np.array(rr) * s, mm, 14)
        if kind: y = mat('down', '#ffd23c', .85, 0., Sheen_Weight=.6); b('b', (0, 0, 3), (8.4, 11.5, 6), y); b('h', (0, 9.5, 9), (5.8, 6., 5.4), y); b('bill', (0, 16, 8), (2.4, 3.4, 1.1), mat('bill', '#ff8a1e', .35)); b('tail', (0, -11, 4), (3, 4, 2), y); [b('w', (e * 7, -1, 5), (2.6, 6.6, 3.2), mat('wing', '#f0b41e', .85)) for e in (-1, 1)]; [b('e', (e * 3.7, 12, 11.4), (.95, .95, .95), mat('eye', '#0a0a0a', .1), 14) for e in (-1, 1)]; return
        grey, br, gr, wh, bk = mat('grey', '#cfd0cc', .55, 0., Sheen_Weight=.3), mat('chest', '#5a2a14', .5, 0., Sheen_Weight=.3), mat('head', '#03503a', .16, .55, Coat_Weight=1., Coat_Roughness=.05, Thin_Film_Thickness=360., Thin_Film_IOR=1.6), mat('ring', '#ffffff', .5), mat('bk', '#101114', .35, 0., Coat_Weight=.4); wg = mat('wg', '#8b7f72', .5, 0., Sheen_Weight=.3); bl = mat('blue', '#1f3fd0', .18, .4, Coat_Weight=1.)
        b('body', (0, -2, 4), (13, 22, 9), grey, 64); b('chest', (0, 12, 5), (11.2, 10, 8.4), br); b('rump', (0, -20, 5), (8, 9, 6), bk); b('tail', (0, -29, 6), (5, 8, 2), wh)
        for e in (-1, 1):
            for q in range(7): b('f', (e * (10.6 - q * .75), 5 - q * 4.2, 8.6 + q * .35), (4.6 - q * .2, 9.4 - q * .3, 2.3), wg if q not in (3, 4) else (bl if q == 4 else wh), 28)
            b('tip', (e * 4.2, -24, 10.4), (2.2, 9, 1.2), bk, 24); b('curl', (e * 1.6, -26, 9.4), (1.6, 3.2, 1.4), bk, 20)
        T('neck', [(0, 15, 8), (0, 18, 15), (0, 20, 20)], [6.4, 5.6, 6.], gr); lathe_ring = T('ring', [(0, 15.6, 9.4), (0, 16.4, 11.2)], [6.9, 6.7], wh); b('head', (0, 22.5, 22), (7., 8.8, 6.8), gr, 64); b('bill', (0, 33, 20), (3.9, 6.6, 1.7), mat('bill2', '#f2c21e', .3, 0., Coat_Weight=.5)); [b('e', (e * 5.1, 26, 24.6), (1.2, 1.2, 1.2), bk, 16) for e in (-1, 1)]
    O = 48 if KIT else 0; part('duck' if KIT else ''); duck(48 - O, 1.12, 0); [duck(a - O, .92, 1) for a in (9, -7, -23, -39)]; part(); w = mat('w', '#fff6e8', .3, 0., Emission_Color='#fff6e8', Emission_Strength=.25)
    if not KIT: text('10:08', 0, 4, 4, 58, w, 'outfit_600', .5, .2); text('WED 30', 0, -34, 4, 17, w, 'outfit_600', .4, .15)
    sky('#0c1420', '#ffd9b8' if look != 1 else '#b8d0ff', .55); lamp(308, 38, (1.2, 1.2), 150, (1, .92, .80), see='matt', dist=14); lamp(330, 60, (6, 6), 2.2, (.92, 1, .96), see='matt'); lamp(130, 55, (8, 8), .5, (.8, .9, 1), see='matt'); lamp(320, 66, (6, 5), 1.1, (1, .90, .78), see='shine'); lamp(350, 78, (7, .8), 1.6, (1, .92, .84), see='shine'); lamp(120, 60, (5, 5), .7, (.6, .8, 1), see='shine')


def flip():
    P = load('flip.npy'); lo, hi, tf = [('#0a1a3c', (1., .70, .36), 380.), ('#f3e4dc', (.93, .16, .26), 300.), ('#053a34', (.98, .80, .64), 520.), ('#1c0a34', (.50, .88, 1.), 460.)][look]; k = 40; a = np.linspace(0, 2 * np.pi, k, endpoint=False); R = 10.6; rings = [(1.1, -.25), (1.5, 0.), (R * .5, .05), (R * .975, 0.), (R, -.12), (R + .02, -.4)]; tpl = np.array([(r * math.cos(b), r * math.sin(b), z) for r, z in rings for b in a]); j = np.arange(k); j2 = (j + 1) % k; F0 = np.concatenate([np.stack([i * k + j, (i + 1) * k + j, (i + 1) * k + j2, i * k + j2], 1) for i in range(len(rings) - 1)]); V, F, S = [], [], []
    for x, y, on, q, w in P: tx, ty = math.radians(17 + 8.5 * w + (4 if on else 0)), math.radians(6 * math.sin(x / 70 + 2 * w)); cx, sx, cy_, sy = math.cos(tx), math.sin(tx), math.cos(ty), math.sin(ty); M = np.array([[cy_, 0, sy], [0, 1, 0], [-sy, 0, cy_]]) @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]]); V.append(tpl @ M.T + (x, y, 6)); F.append(F0 + len(F) * len(tpl)); S.append(np.full(len(F0), int(on)))
    kw = dict(Coat_Weight=1., Coat_Roughness=.03); mesh('seq', np.concatenate(V), np.concatenate(F), [mat('lo', lo, .20, .9, Thin_Film_Thickness=tf, Thin_Film_IOR=1.7, **kw), mat('hi', hi, .16, 1., **kw)], 40, np.concatenate(S)); lathe('cloth', [(0, -2), (262, -2)], mat('cloth', '#050507', .9)); sky('#08080c', '#5a5e6c', .8); lamp(318, 40, (4.5, 4.5), 9, (1, .97, .93), see='matt'); lamp(180, 56, (6, 2.4), 7, (1, .96, .90), see='shine'); lamp(180, 34, (7, 1.6), 3, (.85, .92, 1), see='shine'); lamp(150, 72, (3, 1.2), 4, see='shine'); lamp(240, 50, (1.2, 4), 6, (1, .9, .85), see='shine')


def astro():
    global GLOW; GLOW = .6; night = mat('night', '#ffffff', .22, 0., Coat_Weight=1., Coat_Roughness=.03); link(night, photo(night, 'night.png').outputs[0], psh(night).inputs['Base Color']); lathe('plate', [(0, -14), (238, -14)], night); go = mat('go', GOLD, .10, 1.)
    B = mat('brass', '#ffffff', .24, 1.); i = photo(B, 'ink.png', True); x = node(B, 'MixRGB'); link(B, i.outputs[0], x.inputs[0]); x.inputs[1].default_value, x.inputs[2].default_value = (*[BRASS, STEEL, ROSE, BRASS][look], 1), (.02, .015, .02, 1); link(B, x.outputs[0], psh(B).inputs['Base Color']); bump(B, i.outputs[0], -.012, .8); noise_ = None
    def ringgear(r0, r1, z, h, n, out_=True):
        k = n * 8; a = np.linspace(0, 2 * np.pi, k, endpoint=False); q = np.tile([0, 0, 1, 1, 1, 1, 0, 0], n) * 4.4; ro, ri = (r1 + q - 4.4, np.full(k, r0)) if out_ else (np.full(k, r1), r0 - q + 4.4); L = [(ri, z), (ri, z + h - .8), (ri + .8, z + h), (ro - .8, z + h), (ro, z + h - .8), (ro, z)]; V = np.concatenate([np.stack([r * np.sin(a), r * np.cos(a), np.full(k, zz)], 1) for r, zz in L]); i, j = np.meshgrid(np.arange(len(L) - 1), np.arange(k), indexing='ij'); j2 = (j + 1) % k; mesh('gear', V, np.stack([i * k + j, i * k + j2, (i + 1) * k + j2, (i + 1) * k + j], -1).reshape(-1, 4)[:, ::-1], B, 25)
    ringgear(200, 232, -6, 9, 150, False); ringgear(82, 118, -2, 9, 72); ringgear(40, 60, -8, 8, 36); lathe('rim', [(232, -6), (233, 8), (236, 10), (262, 10)], go)
    for q in range(6): a = q * 60 + 12; tube('spoke', [at(a, 58, -3), at(a, 84, 1)], 3.2, go, 16)
    for q in range(12): ball('screw', at(q * 30 + 15, 226.5, 3), 2.2, mat('blued', '#1a3a9a', .12, 1.), (1, 1, .5), seg=20)
    def stone(n, a, b, scale, st=(1, 1, 1), dist=2., e=(.40, .60)):
        m = mat(n, a, .12, 0., Coat_Weight=1., Coat_Roughness=.0); c, q, no, r = node(m, 'TexCoord'), node(m, 'Mapping'), node(m, 'TexNoise'), node(m, 'ValToRGB'); q.inputs['Scale'].default_value = st; no.inputs['Scale'].default_value, no.inputs['Detail'].default_value, no.inputs['Distortion'].default_value = scale, 8, dist; link(m, c.outputs['Generated'], q.inputs[0]); link(m, q.outputs[0], no.inputs['Vector']); link(m, no.outputs[0], r.inputs[0]); E = r.color_ramp.elements; E[0].position, E[1].position, E[0].color, E[1].color = e[0], e[1], hexc(a), hexc(b); link(m, r.outputs[0], psh(m).inputs['Base Color']); return m
    def arm(a, r0, r1, z): tube('arm', [at(a, r0, z), at(a, r1, z)], 2.4, go, 16); tube('collar', [at(a, r1 - 12, z), at(a, r1 - 7, z)], 4.2, go, 24)
    H, M = HA, MA; part('hour'); arm(H, 14, 118, 16); jup = stone('jup', '#8a3a1a', '#f2cf9a', 1.6, (.5, 5.5, .5), 1.2, (.36, .62)); ball('jup', at(H, 136, 20), 30, jup, seg=96); part('minute'); arm(M, 14, 168, 26); ball('earth', at(M, 184, 32), 25, stone('earth', '#0a2f96', '#2fb07a', 3.0, (1, 1, 1), 1.0, (.50, .56)), seg=96); p = np.array(at(M, 184, 32)); a = at(M + 74, 36, 6); tube('mo', [p, p + a], .9, go, 12); ball('moon', p + a, 7.5, stone('moon', '#b9b4aa', '#fffaf0', 5.), seg=48); part('second'); SS = 0 if KIT else 214; s = np.array(at(SS, 158, 10)); ball('sat', s, 15, stone('sat', '#d9a85a', '#fff0c8', 1.2, (.5, 6, .5), .6), seg=64); arm(SS, 14, 144, 10)
    N = 200; b = np.linspace(0, 2 * np.pi, N, endpoint=False); T = np.array([[1, 0, 0], [0, .78, -.62], [0, .62, .78]]); V = np.concatenate([np.stack([r * np.cos(b), r * np.sin(b), np.zeros(N)], 1) for r in (20, 29)]) @ T.T + s; j = np.arange(N); j2 = (j + 1) % N; mesh('rings', V, np.stack([j, N + j, N + j2, j2], 1), mat('ice', '#f4dca8', .25, .6), 0); part('sun')
    sun = mat('sun', '#ff8a1e', .4, 0., Emission_Color='#ffa63c', Emission_Strength=5.); no = node(sun, 'TexNoise'); no.inputs['Scale'].default_value, no.inputs['Detail'].default_value = 7, 6; r = node(sun, 'ValToRGB'); link(sun, no.outputs[0], r.inputs[0]); E = r.color_ramp.elements; E[0].position, E[1].position, E[0].color, E[1].color = .35, .65, hexc('#ff6a10'), hexc('#ffe08a'); link(sun, r.outputs[0], psh(sun).inputs['Emission Color']); o = ball('sun', (0, 0, 30), 27, sun, seg=96); o.visible_shadow = False; part()
    d = bpy.data.lights.new('p', 'POINT'); d.energy, d.color, d.shadow_soft_size = 170, (1, .74, .42), .22; o = bpy.data.objects.new('p', d); o.location = (0, 0, .42); col.objects.link(o); studio(.62, 6)
