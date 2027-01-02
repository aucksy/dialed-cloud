"""FIVE LAMPS: still dark water from above, in the evening. Five small clay oil lamps float on leaves, each with its own warm light on the water and one fact beside it. The time lies in the middle as light on the water. Each second one flame bends; at the new minute one lamp drifts in and lights, its rings run through the time and the figure changes. The wrist makes all flames lean and the water roll."""
exec(open(os.path.join(HERE, 'info_w4kit.py'), encoding='utf8').read(), globals())
LEAN, SWING, GLOW, EXP = 5., 0., .16, .1
WATER, AIR, LEAF, WARM, PETAL = [('#4a4f62', ('#16264e', '#4a6cae'), '#3f6a35', '#ffd591', '#d6265a'), ('#2a2a5c', ('#2a2050', '#8a78b8'), '#4a6a4a', '#ffe0b8', '#f0a0b8'), ('#123c34', ('#123038', '#5a9a8c'), '#5a7a30', '#ffdf9a', '#ffffff'), ('#43233c', ('#3a1e3c', '#a06a8c'), '#4f6a3a', '#ffcf9a', '#f6a31c')][look]
SPAN, N, POWER = 500., 480, 560.


def tear(d=0., n=96): th = np.linspace(0, 2 * np.pi, n, endpoint=False); r = 17. * (1 + .48 * np.exp(-((np.angle(np.exp(1j * (th - np.pi / 2)))) / .30) ** 2)) - d; return [(a * math.cos(t), a * math.sin(t) - 2.5) for a, t in zip(r, th)]


def petal(n, x, y, z, r, a, m, cup=2.2):
    u, v = np.meshgrid(np.linspace(-1, 1, 15), np.linspace(-1, 1, 15), indexing='ij'); X, Y = u * np.sqrt(1 - v * v / 2), v * np.sqrt(1 - u * u / 2); w = .78 + .22 * Y; X = X * w; h = cup * (X * X * 1.3 + .7 * Y * Y) + .25 * np.sin(6 * X + 2 * Y); A = math.radians(-a); V = np.stack([x + r * (X * math.cos(A) - Y * math.sin(A)), y + r * (X * math.sin(A) + Y * math.cos(A)), z + h], -1).reshape(-1, 3); i, j = np.meshgrid(np.arange(14), np.arange(14), indexing='ij'); return mesh(n, V, np.stack([i * 15 + j, (i + 1) * 15 + j, (i + 1) * 15 + j + 1, i * 15 + j + 1], -1).reshape(-1, 4), m, 0)


def leaf(k, g, m, vein, kind):
    """a leaf that carries the lamp: 0 a round one with a cut, 1 a long one with a point, 2 three small ones"""
    for a0, x0, y0, L, W, cut_ in (((0, 0, 0, 27, 27, 9),) if kind == 0 else ((70, 0, 0, 38, 23, 0),) if kind == 1 else ((20, 0, 9, 22, 17, 0), (140, 8, -5, 22, 17, 0), (262, -8, -4, 22, 17, 0))):
        a = np.radians(np.linspace(cut_, 360 - cut_, 120)); r = np.linspace(.02, 1, 16); f = g.uniform(0, 6, 3); R = (L * W) / np.sqrt((W * np.cos(a)) ** 2 + (L * np.sin(a)) ** 2) * (1 + .035 * np.sin(3 * a + f[0]) + .02 * np.sin(7 * a + f[1]))
        if kind: R = R * (1 + .20 * np.exp(-((np.angle(np.exp(1j * a))) / .22) ** 2))
        q = np.outer(r, R); up = np.outer(r ** 3, 1.3 + .7 * np.sin(5 * a + f[2])); X, Y = q * np.sin(a), q * np.cos(a); A = math.radians(-a0); V = np.stack([x0 + X * math.cos(A) - Y * math.sin(A), y0 + X * math.sin(A) + Y * math.cos(A), up + .2 + .25 * a0 / 90], -1); i, j = np.meshgrid(np.arange(15), np.arange(119), indexing='ij'); mesh('leaf', V.reshape(-1, 3), np.stack([i * 120 + j, (i + 1) * 120 + j, (i + 1) * 120 + j + 1, i * 120 + j + 1], -1).reshape(-1, 4)[:, ::-1], m, 0)
        for c in (range(6, 116, 9) if kind == 0 else (0, 60)): tube('vein', [V[u, c] + (0, 0, .25) for u in range(2, 15)], np.linspace(.42, .12, 13), vein, 6)


def build():
    global LIT, WV, WO, WARP, SW; g = np.random.default_rng(12)
    w = mat('water', WATER, .10, 0., IOR=1.33); noise(w, 9., 3., (1, 1.6, 1), .010, .22); t = w.node_tree; c = node(w, 'TexCoord'); WARP = node(w, 'Mapping'); WARP.inputs['Scale'].default_value = (.8, 1.9, 1.); link(w, c.outputs['Object'], WARP.inputs[0]); nz = node(w, 'TexNoise'); nz.inputs['Scale'].default_value, nz.inputs['Detail'].default_value = 7., 1.5; link(w, WARP.outputs[0], nz.inputs['Vector'])
    a = node(w, 'VectorMath', operation='SUBTRACT'); a.inputs[1].default_value = (.5, .5, .5); link(w, nz.outputs['Color'], a.inputs[0]); b = node(w, 'VectorMath', operation='SCALE'); b.inputs['Scale'].default_value = .017; link(w, a.outputs[0], b.inputs[0]); d = node(w, 'VectorMath', operation='ADD'); link(w, c.outputs['Object'], d.inputs[0]); link(w, b.outputs[0], d.inputs[1]); q = node(w, 'Mapping'); q.inputs['Scale'].default_value, q.inputs['Location'].default_value = (1 / 4.8, 1 / 4.8, 1), (.5, .5, 0); link(w, d.outputs[0], q.inputs[0]); total = None; SW = []
    for f, ks in (('time.png', (1.15, 1.15)), ('facts.png', (1.15, 1.15)), ('time-halo.png', (.05, .05)), ('facts-halo.png', (.03, .03))):
        i = node(w, 'TexImage', extension='CLIP', interpolation='Cubic'); i.image = bpy.data.images.load(os.path.abspath(os.path.join(prep, f))); i.image.colorspace_settings.name = 'Non-Color'; link(w, q.outputs[0], i.inputs[0]); s = node(w, 'SeparateColor'); link(w, i.outputs[0], s.inputs[0])
        for j in (0, 1):
            m = node(w, 'Math', operation='MULTIPLY_ADD'); m.inputs[1].default_value = ks[j]; m.inputs[2].default_value = 0; link(w, s.outputs[j], m.inputs[0]); SW.append((m, ks[j]))
            if total: link(w, total.outputs[0], m.inputs[2])
            total = m
    r = node(w, 'MapRange'); link(w, nz.outputs[0], r.inputs[0]); [r.inputs[k].__setattr__('default_value', v) for k, v in ((1, .3), (2, .7), (3, .80), (4, 1.14))]; m = node(w, 'Math', operation='MULTIPLY'); link(w, total.outputs[0], m.inputs[0]); link(w, r.outputs[0], m.inputs[1])
    # all light of the water together: the words, the warm pools round the lamps (numbers on the net, new for each picture), the night sky
    X, Y = net(800, 480); S = np.zeros((800, 800, 3)); gs = np.random.default_rng(44)
    for _ in range(30):
        x, y = gs.uniform(-225, 225, 2)
        if abs(y) > 58 or abs(x) > 175: S += (gs.uniform(.05, .22) * np.exp(-((X - x) ** 2 + (Y - y) ** 2) / gs.uniform(1., 2.6)))[..., None] * np.array([.75, .86, 1.])
    mo = soft(15.5 - np.hypot(X - 2, Y + 178), -.8, .8) * (1 - soft(15.5 - np.hypot(X + 4.5, Y + 173), -2.5, 2.5)); S += (.20 * mo + .035 * np.exp(-np.hypot(X - 2, Y + 178) / 16))[..., None] * np.array([.86, .92, 1.]); sk = node(w, 'TexImage', extension='CLIP', interpolation='Cubic'); sk.image = paint('night', np.clip(S, 0, 1), True); link(w, q.outputs[0], sk.inputs[0])
    at_ = node(w, 'Attribute'); at_.attribute_name = 'pool'; A, B, E1, E2 = [node(w, 'VectorMath', operation=o) for o in ('SCALE', 'SCALE', 'ADD', 'ADD')]; A.inputs[0].default_value = hexc(WARM)[:3]; link(w, m.outputs[0], A.inputs['Scale']); B.inputs[0].default_value = (1., .40, .10); link(w, at_.outputs['Fac'], B.inputs['Scale']); link(w, A.outputs[0], E1.inputs[0]); link(w, B.outputs[0], E1.inputs[1]); link(w, E1.outputs[0], E2.inputs[0]); link(w, sk.outputs[0], E2.inputs[1]); link(w, E2.outputs[0], psh(w).inputs['Emission Color']); psh(w).inputs['Emission Strength'].default_value = 1.
    part('water'); WO = land('water', np.zeros((N, N)), SPAN, w); WV = np.empty(len(WO.data.vertices) * 3, np.float32); WO.data.vertices.foreach_get('co', WV); WV = WV.reshape(-1, 3) / U; WO.data.attributes.new('pool', 'FLOAT', 'POINT')
    clay = [mat(f'clay{k}', c, .7, 0.) for k, c in enumerate(('#c4764a', '#cf8556', '#b86a42'))]; [noise(c, 40., 4., (1, 1, 1), .006, .4) for c in clay]; oil = mat('oil', '#c98a2e', .05, 0., Coat_Weight=1.); wick = matte('wick', '#e9dcc0', .9); burnt = matte('burnt', '#1a100a', .9); LIT = []; lf = [mat(f'leaf{i}', c, .38, 0., Coat_Weight=.35, Coat_Roughness=.2) for i, c in enumerate((LEAF, '#5a7434', '#35603f'))]; vein = matte('vein', '#8fae62', .6)
    for k, L in enumerate(LAMPS):
        part(f'lamp{k}'); leaf(k, g, lf[k % 3], vein, L[8]); loft('lamp', [(tear(7), 1.5), (tear(5.5), 2.2), (tear(1.5), 7), (tear(0), 11), (tear(.3), 12.2), (tear(1.2), 12.7), (tear(2.6), 12.3), (tear(3.6), 10.8), (tear(5.), 8)], clay[k % 3], 0, 4, 60); plate('oil', [tear(3.9)], 8.8, 1.2, oil, .1, 1); tube('wick', [(0, 2, 10.3), (0, 11, 10.8), (0, 18, 12), (0, 21.5, 14.6)], [1.1, 1.2, 1.3, 1.1], wick, 8); ball('burnt', (0, 21.4, 14.4), 1.5, burnt, seg=12)
        h = np.linspace(0, 1, 26); wd = np.sin(np.pi * h ** .62) ** .9 * (1 - .35 * h); part(f'flame{k}'); m1, _ = veil(f'outer{k}', (1., .36, .04), k=.5); m1.node_tree.nodes['Emission'].inputs[1].default_value = 5.; m2 = light(f'inner{k}', (1., .80, .44), 11.); m3 = light(f'ball{k}', (1., .50, .17), POWER); LIT.append((m1, m2, m3)); no_shadow(lathe('outer', [(5.2 * b, 20 * c) for b, c in zip(wd, h)], m1, 28, 0), lathe('inner', [(3.5 * b, 1.2 + 15 * c) for b, c in zip(wd, h)], m2, 24, 0)); part(f'ball{k}'); o = ball('ball', (0, 0, 14), 3.2, m3, seg=12); o.visible_camera = False
    part(''); sky(*AIR, .55); lamp(330, 50, (5, 5), .8, (.62, .74, 1.)); lamp(325, 62, (5, 2), 1.4, (.7, .82, 1.), see='shine')


def pose(n):
    T = n.t; w = late(n, .12); q = n.f; film_ = n.i is not None; X, Y = WV[:, 0], WV[:, 1]; wave = .55 * np.sin(X / 23 + .6 * np.sin(Y / 41) + T * .9) * np.sin(Y / 17 - T * .7) + .020 * w * X * 0
    pool = np.zeros(len(X)); come = ease((T - 57.6) / 2.3) if film_ else 1.; lit = ease((T - 59.75) / .5) if film_ else 1.; s = T - 59.9
    for k, (x, y, turn, _a, _b, _c, _d, size_, _e) in enumerate(LAMPS):
        last = k == len(LAMPS) - 1; bx, by = 1.3 * math.sin(T * .8 + k * 1.9) + 3.5 * w, 1.1 * math.cos(T * .7 + k * 2.7); x, y = x + bx, y + by; a = turn + 3 * math.sin(T * .5 + k)
        if last: x += 88 * (1 - come); y -= 38 * (1 - come); a += 50 * (1 - come)
        put(f'lamp{k}', x, y, .2, a, swing(0, 0, 0, 2.2 * math.sin(T * 1.3 + k) + 5 * w, 'Y'), size_); r = np.hypot(X - x, Y - y); wave += .55 * np.exp(-np.maximum(r - 34, 0) / 32) * np.cos(r / 2.6 - T * 2.2 + k)
        d0, d1, _ = at(a, 21.4 * size_); f = .5 * math.sin(T * 11 + k * 2.3) + .3 * math.sin(T * 17.3 + k * 1.1) + .2 * math.sin(T * 6.1 + k); gust = math.exp(-((q - .35) / .2) ** 2) * (k == n.tick % 4); u = np.array(at(a, .34 + .04 * f)[:2]); v = np.array(at(a + 90, .08 * f + .5 * gust)[:2]); d = u + v + np.array([.62 * w, .06 * abs(w)]); L = math.hypot(*d); tip = math.degrees(math.atan(L * 1.25)); to = math.degrees(math.atan2(d[0], d[1])); on = lit * (1 + .5 * math.exp(-((T - 60.25) / .25) ** 2)) if last else 1.; size = (1 + .07 * f - .16 * gust) * max(on, .02)
        for p in ('flame', 'ball'): move(f'{p}{k}', x=x + d0, y=y + d1, z=.2 + 14.8 * size_, k=(size_ * min(1, on + .1), size_ * min(1, on + .1), size_ * size) if p == 'flame' else 1., tip=tip, toward=to, show=on > .03)
        rr_ = np.hypot(X - x - d0 * .5, Y - y - d1 * .5); pool += on * (1 + .10 * f - .3 * gust) * size_ * .30 * np.exp(-(rr_ / (52 * size_)) ** 1.5) * (1 + .22 * np.cos(r / 2.6 - T * 2.2 + k) * np.exp(-np.maximum(r - 34, 0) / 40))
        m1, m2, m3 = LIT[k]; shine(m3, POWER * on * (1 + .09 * f - .25 * gust)); shine(m2, 9 * (1 + .06 * f))
    if film_:
        x0, y0 = LAMPS[-1][:2]; r = np.hypot(X - x0, Y - y0)
        for b in (0, .4, .8): e = r - 150 * (s - b); wave += (1.7 - b) * np.exp(-(e / 12) ** 2) * np.cos(e / 5.) * (math.exp(-.7 * (s - b)) if s > b else 0)
    g = ease((n.new - .02) / .5); flash = 1 + .6 * math.exp(-((n.new - .5) / .35) ** 2)
    for (m, k), v in zip(SW, (1 - g, g, 1, lit, 1 - g, g, 1, lit)): m.inputs[1].default_value = k * v * (flash if k != 1.15 or True else 1)
    WARP.inputs['Location'].default_value = (.10 * T + .5 * w, .16 * T, .2 * T)
    V = WV.copy(); V[:, 2] = wave; WO.data.vertices.foreach_set('co', (V * U).astype(np.float32).ravel()); WO.data.attributes['pool'].data.foreach_set('value', pool.astype(np.float32)); WO.data.update()
