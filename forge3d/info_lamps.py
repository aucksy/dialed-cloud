"""SEVEN LAMPS: still dark water from above, in the evening. Seven small clay oil lamps float on leaves, each with its own warm light on the water and one fact beside it. The time lies in the middle as light on the water. Each second one flame bends; at the new minute one lamp drifts in and lights, its rings run through the time and the figure changes. The wrist makes all flames lean and the water roll."""
exec(open(os.path.join(HERE, 'info_w4kit.py'), encoding='utf8').read(), globals())
LEAN, SWING, GLOW, EXP = 5., 0., .35, .1
WATER, AIR, LEAF, WARM, PETAL = [('#0e3a4c', ('#16264e', '#4a6cae'), '#3f6a35', '#ffd591', '#d6265a'), ('#2a2a5c', ('#2a2050', '#8a78b8'), '#4a6a4a', '#ffe0b8', '#f0a0b8'), ('#123c34', ('#123038', '#5a9a8c'), '#5a7a30', '#ffdf9a', '#ffffff'), ('#43233c', ('#3a1e3c', '#a06a8c'), '#4f6a3a', '#ffcf9a', '#f6a31c')][look]
SPAN, N, POWER = 500., 420, 210.


def tear(d=0., n=96): th = np.linspace(0, 2 * np.pi, n, endpoint=False); r = 17. * (1 + .48 * np.exp(-((np.angle(np.exp(1j * (th - np.pi / 2)))) / .30) ** 2)) - d; return [(a * math.cos(t), a * math.sin(t) - 2.5) for a, t in zip(r, th)]


def petal(n, x, y, z, r, a, m, cup=2.2):
    u, v = np.meshgrid(np.linspace(-1, 1, 15), np.linspace(-1, 1, 15), indexing='ij'); X, Y = u * np.sqrt(1 - v * v / 2), v * np.sqrt(1 - u * u / 2); w = .78 + .22 * Y; X = X * w; h = cup * (X * X * 1.3 + .7 * Y * Y) + .25 * np.sin(6 * X + 2 * Y); A = math.radians(-a); V = np.stack([x + r * (X * math.cos(A) - Y * math.sin(A)), y + r * (X * math.sin(A) + Y * math.cos(A)), z + h], -1).reshape(-1, 3); i, j = np.meshgrid(np.arange(14), np.arange(14), indexing='ij'); return mesh(n, V, np.stack([i * 15 + j, (i + 1) * 15 + j, (i + 1) * 15 + j + 1, i * 15 + j + 1], -1).reshape(-1, 4), m, 0)


def leaf(k, g, m, vein):
    """a round leaf that carries the lamp: a cut, a soft wave at the edge, veins"""
    a = np.radians(np.linspace(9, 351, 120)); r = np.linspace(.02, 1, 16); f = g.uniform(0, 6, 3); R = 27 * (1 + .035 * np.sin(3 * a + f[0]) + .025 * np.sin(7 * a + f[1])); q = np.outer(r, R); up = np.outer(r ** 3, 1.3 + .7 * np.sin(5 * a + f[2])); V = np.stack([q * np.sin(a), q * np.cos(a), up + .2], -1).reshape(-1, 3); i, j = np.meshgrid(np.arange(15), np.arange(119), indexing='ij'); mesh('leaf', V, np.stack([i * 120 + j, (i + 1) * 120 + j, (i + 1) * 120 + j + 1, i * 120 + j + 1], -1).reshape(-1, 4)[:, ::-1], m, 0)
    for b in np.linspace(18, 342, 13): z = [(*at(b, u)[:2], .5 + 1.5 * (u / 27) ** 3) for u in np.linspace(5, 25, 8)]; tube('vein', z, np.linspace(.42, .12, 8), vein, 6)


def build():
    global LIT, WV, WO, WARP, SW; g = np.random.default_rng(12)
    w = mat('water', WATER, .05, 0., IOR=1.33); noise(w, 11., 3., (1, 1, 1), .004, .10); t = w.node_tree; c = node(w, 'TexCoord'); WARP = node(w, 'Mapping'); WARP.inputs['Scale'].default_value = (.8, 1.9, 1.); link(w, c.outputs['Object'], WARP.inputs[0]); nz = node(w, 'TexNoise'); nz.inputs['Scale'].default_value, nz.inputs['Detail'].default_value = 7., 1.5; link(w, WARP.outputs[0], nz.inputs['Vector'])
    a = node(w, 'VectorMath', operation='SUBTRACT'); a.inputs[1].default_value = (.5, .5, .5); link(w, nz.outputs['Color'], a.inputs[0]); b = node(w, 'VectorMath', operation='SCALE'); b.inputs['Scale'].default_value = .050; link(w, a.outputs[0], b.inputs[0]); d = node(w, 'VectorMath', operation='ADD'); link(w, c.outputs['Object'], d.inputs[0]); link(w, b.outputs[0], d.inputs[1]); q = node(w, 'Mapping'); q.inputs['Scale'].default_value, q.inputs['Location'].default_value = (1 / 4.8, 1 / 4.8, 1), (.5, .5, 0); link(w, d.outputs[0], q.inputs[0]); total = None; SW = []
    for f, ks in (('time.png', (1.15, 1.15)), ('facts.png', (1.15, 1.15)), ('time-halo.png', (.20, .20)), ('facts-halo.png', (.13, .13))):
        i = node(w, 'TexImage', extension='CLIP', interpolation='Cubic'); i.image = bpy.data.images.load(os.path.abspath(os.path.join(prep, f))); i.image.colorspace_settings.name = 'Non-Color'; link(w, q.outputs[0], i.inputs[0]); s = node(w, 'SeparateColor'); link(w, i.outputs[0], s.inputs[0])
        for j in (0, 1):
            m = node(w, 'Math', operation='MULTIPLY_ADD'); m.inputs[1].default_value = ks[j]; m.inputs[2].default_value = 0; link(w, s.outputs[j], m.inputs[0]); SW.append((m, ks[j]))
            if total: link(w, total.outputs[0], m.inputs[2])
            total = m
    r = node(w, 'MapRange'); link(w, nz.outputs[0], r.inputs[0]); [r.inputs[k].__setattr__('default_value', v) for k, v in ((1, .3), (2, .7), (3, .80), (4, 1.14))]; m = node(w, 'Math', operation='MULTIPLY'); link(w, total.outputs[0], m.inputs[0]); link(w, r.outputs[0], m.inputs[1]); psh(w).inputs['Emission Color'].default_value = hexc(WARM); link(w, m.outputs[0], psh(w).inputs['Emission Strength'])
    part('water'); WO = land('water', np.zeros((N, N)), SPAN, w); WV = np.empty(len(WO.data.vertices) * 3, np.float32); WO.data.vertices.foreach_get('co', WV); WV = WV.reshape(-1, 3) / U
    clay = [mat(f'clay{k}', c, .7, 0.) for k, c in enumerate(('#b0582f', '#bd6840', '#a04e2c'))]; [noise(c, 40., 4., (1, 1, 1), .006, .4) for c in clay]; oil = mat('oil', '#6a3208', .05, 0., Coat_Weight=1.); wick = matte('wick', '#e9dcc0', .9); burnt = matte('burnt', '#1a100a', .9); LIT = []; lf = mat('leaf', LEAF, .38, 0., Coat_Weight=.35, Coat_Roughness=.2); vein = matte('vein', '#8fae62', .6)
    for k, L in enumerate(LAMPS):
        part(f'lamp{k}'); leaf(k, g, lf, vein); loft('lamp', [(tear(7), 1.5), (tear(5.5), 2.2), (tear(1.5), 7), (tear(0), 11), (tear(.3), 12.2), (tear(1.2), 12.7), (tear(2.6), 12.3), (tear(3.6), 10.8), (tear(5.), 8)], clay[k % 3], 0, 4, 60); plate('oil', [tear(3.9)], 8.8, 1.2, oil, .1, 1); tube('wick', [(0, 2, 10.3), (0, 11, 10.8), (0, 18, 12), (0, 21.5, 14.6)], [1.1, 1.2, 1.3, 1.1], wick, 8); ball('burnt', (0, 21.4, 14.4), 1.5, burnt, seg=12)
        h = np.linspace(0, 1, 26); wd = np.sin(np.pi * h ** .62) ** .9 * (1 - .35 * h); part(f'flame{k}'); m1, _ = veil(f'outer{k}', (1., .36, .04), k=.5); m1.node_tree.nodes['Emission'].inputs[1].default_value = 5.; m2 = light(f'inner{k}', (1., .74, .34), 9.); m3 = light(f'ball{k}', (1., .50, .17), POWER); LIT.append((m1, m2, m3)); no_shadow(lathe('outer', [(4.6 * b, 27 * c) for b, c in zip(wd, h)], m1, 28, 0), lathe('inner', [(2.6 * b, 1.5 + 18 * c) for b, c in zip(wd, h)], m2, 24, 0)); part(f'ball{k}'); o = ball('ball', (0, 0, 14), 3.2, m3, seg=12); o.visible_camera = False
    ros = matte('rose', PETAL, .5, .4); part('petal0'); petal('petal', 0, 0, .6, 8., 30, ros); part('petal1'); petal('petal', 0, 0, .6, 7., 200, ros)
    part(''); sky(*AIR, .55); lamp(330, 50, (5, 5), .8, (.62, .74, 1.)); lamp(325, 62, (5, 2), 1.4, (.7, .82, 1.), see='shine')


def pose(n):
    T = n.t; w = late(n, .12); q = n.f; film_ = n.i is not None; X, Y = WV[:, 0], WV[:, 1]; wave = .55 * np.sin(X / 23 + .6 * np.sin(Y / 41) + T * .9) * np.sin(Y / 17 - T * .7) + .020 * w * X * 0
    come = ease((T - 57.6) / 2.3) if film_ else 1.; lit = ease((T - 59.75) / .5) if film_ else 1.; s = T - 59.9
    for k, (x, y, turn, *_) in enumerate(LAMPS):
        last = k == len(LAMPS) - 1; bx, by = 1.3 * math.sin(T * .8 + k * 1.9) + 3.5 * w, 1.1 * math.cos(T * .7 + k * 2.7); x, y = x + bx, y + by; a = turn + 3 * math.sin(T * .5 + k)
        if last: x += 88 * (1 - come); y -= 38 * (1 - come); a += 50 * (1 - come)
        put(f'lamp{k}', x, y, .2, a, swing(0, 0, 0, 2.2 * math.sin(T * 1.3 + k) + 5 * w, 'Y')); r = np.hypot(X - x, Y - y); wave += .42 * np.exp(-np.maximum(r - 27, 0) / 24) * np.cos(r / 2.3 - T * 2.2 + k)
        d0, d1, _ = at(a, 21.4); f = .5 * math.sin(T * 11 + k * 2.3) + .3 * math.sin(T * 17.3 + k * 1.1) + .2 * math.sin(T * 6.1 + k); gust = math.exp(-((q - .35) / .2) ** 2) * (k == n.tick % 6); u = np.array(at(a, .62 + .05 * f)[:2]); v = np.array(at(a + 90, .10 * f + .8 * gust)[:2]); d = u + v + np.array([1.0 * w, .1 * abs(w)]); L = math.hypot(*d); tip = math.degrees(math.atan(L * 1.25)); to = math.degrees(math.atan2(d[0], d[1])); on = lit * (1 + .5 * math.exp(-((T - 60.25) / .25) ** 2)) if last else 1.; size = (1 + .07 * f - .16 * gust) * max(on, .02)
        for p in ('flame', 'ball'): move(f'{p}{k}', x=x + d0, y=y + d1, z=15, k=(min(1, on + .1), min(1, on + .1), size) if p == 'flame' else 1., tip=tip, toward=to, show=on > .03)
        m1, m2, m3 = LIT[k]; shine(m3, POWER * on * (1 + .09 * f - .25 * gust)); shine(m2, 9 * (1 + .06 * f))
    if film_:
        x0, y0 = LAMPS[-1][:2]; r = np.hypot(X - x0, Y - y0)
        for b in (0, .4, .8): e = r - 150 * (s - b); wave += (1.7 - b) * np.exp(-(e / 12) ** 2) * np.cos(e / 5.) * (math.exp(-.7 * (s - b)) if s > b else 0)
    g = ease((n.new - .02) / .5); flash = 1 + .6 * math.exp(-((n.new - .5) / .35) ** 2)
    for (m, k), v in zip(SW, (1 - g, g, 1, lit, 1 - g, g, 1, lit)): m.inputs[1].default_value = k * v * (flash if k != 1.15 or True else 1)
    WARP.inputs['Location'].default_value = (.10 * T + .5 * w, .16 * T, .2 * T)
    put('petal0', 84 + 2 * math.sin(T * .4) + 5 * w, 84 + math.cos(T * .5), 1, 8 * math.sin(T * .3)); put('petal1', -196 + 5 * w, 30 + 2 * math.sin(T * .4), 1, 20 + 8 * math.sin(T * .35))
    V = WV.copy(); V[:, 2] = wave; WO.data.vertices.foreach_set('co', (V * U).astype(np.float32).ravel()); WO.data.update()
