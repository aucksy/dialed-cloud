"""SHUTTER: an open window in a thick white wall by the sea. The time stands in the sky; five hand-painted tiles under the stone sill carry the numbers. A sail crosses the bay once a minute, the sea glitters, leaves throw shadows. At the new minute the wind blows the curtain in front of the figure, and behind it the figure is new. When the wrist turns you look round the corner of the window and the shutters swing."""
exec(open(os.path.join(HERE, 'info_r3kit.py'), encoding='utf8').read(), globals())
LEAN, SWING, GLOW, EXP = 9., 34., .0, .10
STONE, LINEN, SUNC, FLOWER, LEAFC = [('#e6d9c2', '#fbf7ee', (1, .93, .81), ('#d62f7c', '#e65a9c', '#b81f68'), ('#4c7a3a', '#6d9a48')), ('#d9bf9c', '#fff2e2', (1, .85, .66), ('#f4f0e6', '#ffe9c8', '#f6d8c8'), ('#5c7a3a', '#7f9a48')), ('#dcc3b0', '#fff8ee', (1, .90, .78), ('#e8832a', '#f2a648', '#d86820'), ('#4c7040', '#6d8f50')), ('#cfd3d2', '#f6f9fc', (.92, .95, 1.), ('#6a56c8', '#8a7ae0', '#5040a8'), ('#46705a', '#6a947a'))][look]
X, Y0, Y1 = 138., -98., 187.; FONT = 'barlow_condensed_semibold'; HI, TX, TY = 83., -14., 74.; PIC = {}; CUR = {}


def shutter(sd, wood, iron):
    """one leaf with real slats, made flat with its hinge at 0,0; it opens over the wall"""
    part('leaf' + 'lr'[sd > 0]); W, H, b = 94., 277., 9.5; ym = (Y0 + Y1) / 2; c = sd * (W / 2 + 1); m0 = -24.; q = lambda x0, x1, y0, y1, r=.8: rr(x1 - x0, y1 - y0, r, (x0 + x1) / 2, (y0 + y1) / 2)
    fields = [(-H / 2 + b + 4, m0 - b / 2), (m0 + b / 2, H / 2 - b)]; plate('frame', [shift(q(c - W / 2, c + W / 2, -H / 2, H / 2), 0, ym)] + [shift(q(c - W / 2 + b, c + W / 2 - b, y0, y1), 0, ym) for y0, y1 in fields], 0, 6.4, wood, 1.1, 3)
    for y0, y1 in fields:
        plate('bead', [shift(q(c - W / 2 + b - 1.6, c + W / 2 - b + 1.6, y0 - 1.6, y1 + 1.6), 0, ym), shift(q(c - W / 2 + b, c + W / 2 - b, y0, y1), 0, ym)], 5.8, 1.6, wood, .6, 2); n = int(round((y1 - y0) / 9.6))
        for i in range(n):
            y = ym + y0 + (i + .5) * (y1 - y0) / n; o = plate('slat', [rr(W - 2 * b + 2, 11.6, .7)], -.8, 1.6, wood, .7, 2); o.matrix_world = Matrix.Translation((c * U, y * U, 3.1 * U)) @ Matrix.Rotation(math.radians(-36), 4, 'X')
    for y in (-96, 96): plate('strap', [rr(34, 5.2, 1.4, sd * 19, ym + y), disc(1.1, sd * 9, ym + y, 16), disc(1.1, sd * 29, ym + y, 16)], 6.2, 1.5, iron, .5); [lathe('nail', [(1.5, 7.4), (1.3, 8.6), (.01, 9.)], iron, 16, 40, (sd * k, ym + y)) for k in (9, 29)]; tube('pin', [(0, ym + y - 5.5, 4.), (0, ym + y + 5.5, 4.)], 2.1, iron, 16)
    part('')


def bract(g, V, k, m):
    """three thin petals like paper"""
    for j in range(3):
        a = k[3] + j * 120 + g.normal() * 9; S = []; L, w = k[4], k[4] * .40; h = math.radians(a); el = g.uniform(.25, .75)
        for t in np.linspace(0, 1, 6):
            q = w * math.sin(math.pi * (t * .86 + .10)) ** .8; x, y = k[0] + L * t * math.sin(h) * math.cos(el * t), k[1] + L * t * math.cos(h) * math.cos(el * t); z = k[2] + L * t * math.sin(el) * .9; nx, ny = math.cos(h), -math.sin(h); S.append([(x - nx * q, y - ny * q, z + .22 * q), (x, y, z - .15 * q), (x + nx * q, y + ny * q, z + .22 * q)])
        V[m].add(*strip(S))


def flowers(path, n, seed, spread, name):
    """a branch with paper flowers and leaves along a path"""
    g = np.random.default_rng(seed); part(name); P = np.array(path, float); s = np.linspace(0, 1, len(P)); u = np.linspace(0, 1, 60); C = np.column_stack([np.interp(u, s, nd_(P[:, i])) for i in range(3)]); tube('twig', C, 1.7 - 1.2 * u, STUFF['twig'], 8); V = {i: Pile() for i in range(3)}; L = {0: Pile(), 1: Pile()}
    for i in range(n):
        q = g.random() ** .8; c = C[int(q * 59)]; r = spread * (1 - .5 * q) * math.sqrt(g.random()); a = g.uniform(0, 6.283); x, y, z = c[0] + r * math.cos(a), c[1] + r * math.sin(a), c[2] + g.uniform(1, 12)
        if g.random() < .70: bract(g, V, (x, y, z + 4, g.uniform(0, 360), g.uniform(5.2, 8.)), g.choice(3, p=(.5, .3, .2)))
        else:
            h, ln, S = g.uniform(0, 6.283), g.uniform(9, 14), []
            for t in np.linspace(0, 1, 7): w = 3.1 * math.sin(math.pi * min(1, t * .94 + .05)) ** .8; bx, by, nx, ny = x + ln * t * math.sin(h), y + ln * t * math.cos(h), math.cos(h), -math.sin(h); S.append([(bx - nx * w, by - ny * w, z + .4 * w - 3 * t * t), (bx, by, z - 3 * t * t), (bx + nx * w, by + ny * w, z + .4 * w - 3 * t * t)])
            L[int(g.random() < .4)].add(*strip(S))
    for i in V: V[i].n and V[i].make('petals', STUFF['petal%d' % i], 0)
    for i in L: L[i].n and L[i].make('leaves', STUFF['leaf%d' % i], 0)
    part('')


nd_ = lambda q: q
STUFF = {}


def curtain(w, phase, gust):
    """the linen: points of the cloth for this moment. gust 0 .. 1 blows it to the left, over the figure"""
    s, v = np.meshgrid(np.linspace(0, 1, 170), np.linspace(0, 1, 64)); air = .5 + .5 * np.sin(phase * .9); lean = v ** 1.8; belly = np.sin(np.pi * np.clip(v * .82 + .02, 0, 1)) ** .8
    left = 27 + 3 * v + (20 + 13 * air) * lean + 3.5 * np.sin(phase * 1.7 - v * 4.5) * v + gust * 92 * belly + 9 * w * v; right = (9 + 9 * air) * lean + 16 * gust * v ** 1.5 + 6 * w * v
    f = s + .035 * np.sin(v * 4.2 - phase * 1.4 + s * 7) * v; x = 137 - right - (left - right) * f; y = 187 - 288 * v + (5 + 9 * air) * v ** 3 * (.35 + s) + 26 * gust * v * v * s
    q = 2 * np.pi * (5.2 * f + .42 * np.sin(2 * np.pi * f * 1.35 + .8) + .22 * v * np.sin(5 * f + phase * .8)); amp = (2.5 + 2.6 * v * (1 - .3 * air)) * (1 - .3 * gust) * (.72 + .28 * np.sin(4.4 * f + 1.1))
    z = -23 + amp * (np.sin(q) + .22 * np.sin(2.1 * q + 2 * v + phase)) + (8 + 9 * air) * lean + 26 * gust * np.sin(np.pi * v) * s; return np.stack([x, y, z], -1)


def build():
    wall = mat('wall', '#f6efe2', .88, 0., Specular_IOR_Level=.15); picture(wall, 'plaster.png', 500); bump(wall, image(wall, 'plaster_h.png', 500, data=True).outputs[0], .10, .9)
    wood = mat('wood', '#4a8f86', .5, 0., Coat_Weight=.12, Coat_Roughness=.35); picture(wood, 'paint.png', 200, 300, 0, 0); iron = metal('iron', (.10, .09, .085), .42); sto = mat('sill', STONE, .62, 0., Specular_IOR_Level=.3); noise(sto, 16, 6, dist=.012, k=.45); shine_w = light('time', '#ffffff', 1.12)
    # the far view
    vw = light('view', '#ffffff', 1.); i = picture(vw, 'view00.png', 440, 360, 0, 45); link(vw, i.outputs[0], psh(vw).inputs['Emission Color']); [vw.node_tree.links.remove(l) for l in list(psh(vw).inputs['Base Color'].links)]; psh(vw).inputs['Specular IOR Level'].default_value = 0.; PIC['node'] = i; part('view'); mesh('view', [(-220, -135, -330), (220, -135, -330), (220, 225, -330), (-220, 225, -330)], [(0, 1, 2, 3)], vw, 0)
    part('sail'); sw = light('sail', '#ffffff', 1.05); sg = light('sail2', '#dbe6ef', .92); hl = light('hull', '#7a3a2a', .9); mesh('s', [(0, 1.5, 0), (8.6, 1.9, 0), (.4, 19, 0)], [(0, 1, 2)], sw, 0); mesh('s', [(-.8, 2, 0), (-6.6, 2.4, 0), (-.4, 16.5, 0)], [(0, 1, 2)], sg, 0); mesh('s', [(-8, 1, 0), (-6.4, -1.4, 0), (7.4, -1.4, 0), (10, 1.2, 0)], [(0, 1, 2, 3)], hl, 0); part('')
    # the wall with its deep window
    hole = [(x, y) for x, y in route([(0, Y1), (X, Y1), (X, Y0), (-X, Y0), (-X, Y1), (0, Y1)], 7, 7)[:-1]]; plate('wall', [disc(256, n=200), hole], -46, 46, wall, 5., 6); plate('sill', [rr(2 * X + 34, 17, 4, 0, Y0 - 6)], -50, 66, sto, 3., 5)
    # tiles under the sill
    tl = gloss('tiles', '#ffffff', .05); psh(tl).inputs['Roughness'].default_value = .3; picture(tl, 'tiles.png', 5 * 56., 56., 0, -146); plate('bed', [rr(284, 60, 2.5, 0, -146)], -1, 2.6, sto, 1.)
    for k in range(5): plate('tile', [rr(54.8, 54.8, 1.4, (k - 2) * 56., -146)], 0, 4.4 + .3 * (k % 2), tl, 1.1, 3)
    for sd in (-1, 1): shutter(sd, wood, iron)
    # figures of light in the sky
    def fig(p, t, x): part(p); [setattr(plate('f', figure(t, x, TY, HI, FONT), -40, 2, shine_w, .3), 'visible_shadow', False)]
    w = [wide(q, HI, FONT) for q in '1008']; F = figure('10:08', TX, TY, HI, FONT); a, b = _box(F); x8 = TX + (b[0] - a[0]) / 2; part(''); l3 = _box(figure('8', 0, TY, HI, FONT)); keep = [P for P in F if max(p[0] for p in P) < TX - 0 + (b[0] - a[0]) / 2 - (l3[1][0] - l3[0][0]) - 2]; o = plate('time', keep, -40, 2, shine_w, .3); o.visible_shadow = False; fig('old', '8', x8 - (l3[1][0] - l3[0][0]) / 2); fig('new', '9', x8 - (l3[1][0] - l3[0][0]) / 2); part(''); o = plate('date', figure('WED 17', TX, TY + HI / 2 + 26, 17.5, FONT, gap=1.08), -40, 1.6, shine_w, .2); o.visible_shadow = False
    # linen in the wind
    m = bpy.data.materials.new('linen'); m.use_nodes = True; t = m.node_tree; t.nodes.remove(t.nodes['Principled BSDF']); d, r, e, x1, x2 = node(m, 'BsdfDiffuse'), node(m, 'BsdfTranslucent'), node(m, 'BsdfTransparent'), node(m, 'MixShader'), node(m, 'MixShader'); d.inputs[0].default_value = r.inputs[0].default_value = hexc(LINEN); x1.inputs[0].default_value = .5; lw, mr = node(m, 'LayerWeight'), node(m, 'MapRange'); lw.inputs[0].default_value = .5; mr.inputs[1].default_value, mr.inputs[2].default_value, mr.inputs[3].default_value, mr.inputs[4].default_value = .0, .62, .50, .04      # sheer: thin where you look straight through it, dense where a fold turns away
    CUR['clear'] = mr.inputs[3]; link(m, lw.outputs['Facing'], mr.inputs[0]); link(m, mr.outputs[0], x2.inputs[0]); link(m, d.outputs[0], x1.inputs[1]); link(m, r.outputs[0], x1.inputs[2]); link(m, x1.outputs[0], x2.inputs[1]); link(m, e.outputs[0], x2.inputs[2]); link(m, x2.outputs[0], next(q for q in t.nodes if q.bl_idname == 'ShaderNodeOutputMaterial').inputs[0])
    CUR['o'] = mesh('linen', *strip(curtain(0, 1.2, 0.)), m, 0); tube('rod', [(-142, 184, -21), (142, 184, -21)], 1.5, metal('rod', BRASS, .25), 16)
    # flowers from above, and a branch that only throws its shadow
    for k, c in enumerate(FLOWER): q = STUFF[f'petal{k}'] = matte(f'petal{k}', c, .6); psh(q).inputs['Emission Color'].default_value = hexc(c); psh(q).inputs['Emission Strength'].default_value = .16
    for k, c in enumerate(LEAFC): STUFF[f'leaf{k}'] = mat(f'leaf{k}', c, .45, 0., Coat_Weight=.2)
    STUFF['twig'] = matte('twig', '#6a4a34', .8); flowers([(-60, 262, 40), (-92, 226, 48), (-138, 196, 60), (-172, 158, 86), (-190, 112, 100)], 105, 3, 25, 'flow0'); flowers([(-30, 262, 36), (-8, 226, 40), (22, 208, 44)], 34, 6, 17, 'flow1'); flowers([(-150, 230, 70), (-196, 176, 100), (-214, 120, 104)], 40, 9, 20, 'flow2')
    g = np.random.default_rng(5); part('shade'); V = Pile()
    for bx, by, h0, ln in ((-330, -20, 98, 210), (-330, 30, 118, 190), (-300, -120, 84, 200)):
        for k in range(26):
            t = k / 25; hh = math.radians(h0 + 22 * t); x, y = bx + ln * t * math.sin(hh), by + ln * t * math.cos(hh)
            for sd in (-1, 1):
                a = hh + sd * g.uniform(.7, 1.1); L = 34 * (1 - .4 * t); S = []
                for u in np.linspace(0, 1, 6): w = 4.6 * math.sin(math.pi * min(1, u * .95 + .04)); S.append([(x + L * u * math.sin(a) - w * math.cos(a), y + L * u * math.cos(a) + w * math.sin(a), 150), (x + L * u * math.sin(a) + w * math.cos(a), y + L * u * math.cos(a) - w * math.sin(a), 150)])
                V.add(*strip(S))
    o = V.make('shade', STUFF['leaf0'], 0); o.visible_camera = o.visible_glossy = o.visible_diffuse = False; part('')
    sky('#a8b6c8', '#e4eefa', .62); sun(328, 44, 3.9, SUNC, .8); lamp(328, 48, (4, 4), 2.6, SUNC, see='shine'); lamp(345, 64, (6, .7), 6., see='shine')


def pose(n):
    sc.cycles.transparent_max_bounces = 20
    v = n.t - 57 if n.i is not None else 1.1; i = int(v * 10 + 1e-6) % 48; PIC['node'].image = bpy.data.images.load(os.path.abspath(os.path.join(prep, f'view{i:02d}.png')), check_existing=True)
    k = n.new if n.i is not None else -9; gust = ease((k + .75) / .62) * (1 - ease((k - .12) / .95)); w = late(n, .15); O = CUR['o']; CUR['clear'].default_value = .50 - .42 * gust; P = curtain(w + .5 * spring(k - .9, .7, 1.), n.t * 1.1 + 1.4, gust + .10 * spring(k - 1.0, .8, 1.2)); O.data.vertices.foreach_set('co', (P * U).astype(np.float32).ravel()); O.data.update()
    move('old', show=k < 0); move('new', show=k >= 0); x = -128 + 256 * (n.s / 60); move('sail', x=x * 1.12, y=1.2, z=-324, k=1.06, a=1.6 * math.sin(n.t * 1.3))
    for p, sd in (('leafl', -1), ('leafr', 1)):
        a = 33 + 1.2 * math.sin(n.t * .9 + sd) + sd * 9 * late(n, .2); M = Matrix.Translation((sd * (X + 2) * U, 0, 5 * U)) @ Matrix.Rotation(math.radians(-sd * a), 4, 'Y')
        for o in of(p): o.matrix_world = M @ _first.setdefault(o.name, o.matrix_world.copy())
    for j, p in enumerate(('flow0', 'flow1', 'flow2')): move(p, .7 * math.sin(n.t * 1.2 + j) + 1.6 * late(n, .2 + .05 * j), about=((-60, 262), (-30, 262), (-150, 230))[j])
    move('shade', 1.3 * math.sin(n.t * .8) + 3 * late(n, .3), about=(-330, 0))
