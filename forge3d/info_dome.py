"""DOME: you stand in a winter garden and look up through its white iron and glass roof into a blue morning. Twelve ribs are the hours, gold blocks in the stone gallery mark them, a brass ball rolls round once a minute. Clouds drift, palms sway, birds cross at the new minute; the wrist makes the whole dome lean over you and light runs through the panes."""
exec(open(os.path.join(HERE, 'info_r3kit.py'), encoding='utf8').read(), globals())
LEAN, SWING, GLOW, EXP = 9., 40., .16, .10
IRON, NAVY, LEAFS, TINT, SUNC = [('#fbf4e4', '#0d1f4d', ('#3f8a34', '#1c5530', '#7fb23c', '#c3d467'), ('#ffffff', '#eaf5f3', '#dcecf4'), (1, .93, .80)), ('#fbeee2', '#3a1440', ('#4a6a3a', '#3a5a40', '#6a7a44', '#b0b060'), ('#ffffff', '#fff0ea', '#f8e4ea'), (1, .84, .68)), ('#e6eaf2', '#0a1430', ('#2f5f52', '#24504a', '#467a62', '#8ab89a'), ('#ffffff', '#e4eef8', '#d4e2f2'), (.9, .94, 1.)), ('#f6f3e6', '#12383a', ('#5a8a3a', '#3f7a44', '#7ca04c', '#c0cc6a'), ('#ffffff', '#f2f7ea', '#e2f0ec'), (1, .93, .80))][look]
RG = 184.; RINGS = [184., 170., 149., 121., 88., 52., 27.]; Z = lambda r: -9 - 135 * math.sqrt(max(0., 1 - (r / 190.) ** 2)); FONT = 'jost_600'
FACTS = [(315, None, 'WED 17'), (45, 'sun', '21°'), (135, 'heart', '68'), (225, 'steps', '6,432')]
BIRDS, FRONDS = [], []
WATCH = 'ONLY' in globals()                                                          # info_parts.py takes it apart for the watch: nothing sways, the clouds stand alone, no birds
APART = dict(live=('fact', 'b[0-9]*'), base=dict(clear=True, w=(0, -1, 1), lean=False), turn=dict(hour=8, min=8, ball=8),
             layers=dict(sky=dict(parts=('sky',), wide=1.15, clear=False), clouds=dict(parts=('clouds',), wide=1.15), sun=dict(parts=('sun',)), glass=dict(parts=('glass',), w=(0, -1, 1), lean=False), iron=dict(parts=('iron',), w=(0, -1, 1), lean=False), cap=dict(parts=('cap',)), **{f'fr{k}': dict(parts=(f'fr{k}',), behind=('',), cast=tuple(f'fr{j}' for j in range(6) if j != k)) for k in range(6)}))


def bars(pile, angles, r0, r1, w0, w1, d, lift=0., c=.45, n=40):
    """iron bars that run up the dome at these angles: w0 wide at the foot, w1 at the head, d deep, with cut edges"""
    R = np.linspace(r0, r1, n)
    for a in angles:
        A = math.radians(a); u, v = (math.sin(A), math.cos(A)), (math.cos(A), -math.sin(A)); S = []
        for r in R: w = w1 + (w0 - w1) * (r - r1) / (r0 - r1); z = Z(r) + lift; S.append([(u[0] * r + v[0] * q, u[1] * r + v[1] * q, z + h) for q, h in ((-w / 2, -d), (-w / 2, -c), (-w / 2 + c, 0), (w / 2 - c, 0), (w / 2, -c), (w / 2, -d))])
        pile.add(*strip(S))


def hoop(n, r, w, d, m, lift=0., c=.5): z = Z(r) + lift; return lathe(n, [(r - w / 2, z - d), (r - w / 2, z - c), (r - w / 2 + c, z), (r + w / 2 - c, z), (r + w / 2, z - c), (r + w / 2, z - d)], m, 360, 30)


def bolts(pile, P, r, h):
    """round bolt heads at the places P = (x, y, z)"""
    t = np.linspace(0, 2 * np.pi, 10, endpoint=False); o = [(1., 0.), (1., .5), (.7, .9), (.05, 1.)]
    for x, y, z in P:
        V = [(x + r * k * math.cos(q), y + r * k * math.sin(q), z + h * e) for k, e in o for q in t]; F = [(i * 10 + j, i * 10 + (j + 1) % 10, (i + 1) * 10 + (j + 1) % 10, (i + 1) * 10 + j) for i in range(3) for j in range(10)]; pile.add(V, F)


def frond(p, x, y, z, a, L, curl, m, seed, wide_=1., blur=.6):
    """one palm leaf: a bent stem and long thin leaflets with air between them. blur = how far it is out of focus (its edges melt away over so many units)"""
    g = np.random.default_rng(seed); part(p); t = np.linspace(0, 1, 40); A = np.radians(a + curl * t ** 1.4); s = L / 39; X = x + np.concatenate([[0], np.cumsum(np.sin(A[:-1]) * s)]); Y = y + np.concatenate([[0], np.cumsum(np.cos(A[:-1]) * s)]); ZZ = z + 20 * np.sin(np.pi * t * .75) - 12 * t * t; H = Pile(); soft, tone = [], []
    def skin(P, n, w, q0, q1):
        """a thin blade along the points P with the half width w: clear in the middle, melting at its sides"""
        S = []
        for u, (b, e, v) in enumerate(zip(P, n, w)):
            k = min(1., (v / (v * .55 + .45 * blur + 1e-6)) ** .7) if v > .02 else 0.; W, I = v + blur * .8, max(v - blur * .8, v * .12)
            S.append([(b[0] + e[0] * c, b[1] + e[1] * c, b[2] - .42 * abs(c)) for c in (-W, -I, 0, I, W)]); soft.extend([0, k, k, k, 0]); f = q0 + (q1 - q0) * u / (len(P) - 1); tone.extend([f + .10, f, f - .10, f - .02, f + .10])
        H.add(*strip(S))
    f = lambda B, q: float(np.interp(q * 39, np.arange(40), B)); k = int(L / 5.1); T = np.linspace(0, 1, 9)
    for i in range(k):
        for sd in (-1, 1):
            q = min(.995, .15 + .85 * (i + (.5 if sd > 0 else 0.) + g.uniform(-.14, .14)) / (k - .5)); ln = L * .45 * wide_ * (.30 + .70 * math.sin(math.pi * min(1., .16 + .74 * q)) ** .8) * (1 - .35 * max(0, q - .75) / .25) * g.uniform(.86, 1.1); h = f(A, q) + sd * math.radians(68 - 42 * q + g.normal() * 4.5); bow_ = g.uniform(.15, .55); w = (1.02 + .010 * ln) * g.uniform(.85, 1.1); P, N_, W = [], [], []
            for u in T: hh = h - sd * bow_ * u * u; P.append((f(X, q) + ln * u * math.sin(hh), f(Y, q) + ln * u * math.cos(hh), f(ZZ, q) + 6 * u - 15 * u * u)); N_.append((math.cos(hh), -math.sin(hh))); W.append(w * (min(1., u / .22) ** .7 * .75 + .25) * (1 - max(0., (u - .3) / .7) ** 1.7))
            c = g.normal(.42, .16); skin(P, N_, W, c, c + .22)
    skin([(X[i], Y[i], ZZ[i] + 1.2) for i in range(0, 40, 3)], [(math.cos(A[i]), -math.sin(A[i])) for i in range(0, 40, 3)], [1.5 * (1 - t[i]) + .35 for i in range(0, 40, 3)], .95, .75)
    o = H.make('leaf', m, 0)
    for n_, v in (('soft', soft), ('tone', tone)): o.data.attributes.new(n_, 'FLOAT', 'POINT').data.foreach_set('value', np.asarray(v, np.float32))
    FRONDS.append((p, x, y, a, seed)); part(''); return o


def leafy(n, C):
    """a living leaf: light goes through it, its colour runs from deep green to yellow green, its edge can melt away"""
    m = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; t.nodes.remove(t.nodes['Principled BSDF']); a, b = node(m, 'Attribute'), node(m, 'Attribute'); a.attribute_name, b.attribute_name = 'tone', 'soft'; r = node(m, 'ValToRGB'); e = r.color_ramp.elements; e[0].position, e[1].position = 0., 1.; e[0].color, e[1].color = hexc(C[1]), hexc(C[3]); q = e.new(.5); q.color = hexc(C[0]); q = e.new(.78); q.color = hexc(C[2]); link(m, a.outputs['Fac'], r.inputs[0])
    d, l, x, gl, x2, tr, x3, s = node(m, 'BsdfDiffuse'), node(m, 'BsdfTranslucent'), node(m, 'MixShader'), node(m, 'BsdfGlossy'), node(m, 'MixShader'), node(m, 'BsdfTransparent'), node(m, 'MixShader'), node(m, 'MapRange', interpolation_type='SMOOTHSTEP'); link(m, r.outputs[0], d.inputs[0]); link(m, r.outputs[0], l.inputs[0]); x.inputs[0].default_value = .62; link(m, d.outputs[0], x.inputs[1]); link(m, l.outputs[0], x.inputs[2]); gl.inputs['Roughness'].default_value = .38; x2.inputs[0].default_value = .05; link(m, x.outputs[0], x2.inputs[1]); link(m, gl.outputs[0], x2.inputs[2])
    link(m, b.outputs['Fac'], s.inputs[0]); link(m, s.outputs[0], x3.inputs[0]); link(m, tr.outputs[0], x3.inputs[1]); link(m, x2.outputs[0], x3.inputs[2]); link(m, x3.outputs[0], next(q for q in t.nodes if q.bl_idname == 'ShaderNodeOutputMaterial').inputs[0]); return m


def only(lamp_, things, but=False):
    """this lamp lights only these things (but = all things, only not these)"""
    c = bpy.data.collections.new('for ' + lamp_.name)
    for o in things: c.objects.link(o)
    lamp_.light_linking.receiver_collection = c
    if but:
        for q in c.collection_objects: q.light_linking.link_state = 'EXCLUDE'


def build():
    ir = mat('iron', IRON, .42, 0., Coat_Weight=.25, Coat_Roughness=.2, Emission_Color=hexc(IRON), Emission_Strength=.13); hand = metal('handgold', (1., .73, .35), .40); psh(hand).inputs['Emission Color'].default_value = hexc('#e0a040'); psh(hand).inputs['Emission Strength'].default_value = .22; grain(ir, 26, .10, .003); go = metal('gold', GOLD, .20); go2 = metal('gold2', (1., .70, .33), .30); navy = mat('navy', NAVY, .55, 0., Specular_IOR_Level=.12)
    # the sky, far behind the glass
    sk = light('sky', '#ffffff', 1.); i = picture(sk, 'blue.png' if WATCH else 'sky.png', 660); link(sk, i.outputs[0], psh(sk).inputs['Emission Color']); [sk.node_tree.links.remove(l) for l in list(psh(sk).inputs['Base Color'].links)]; psh(sk).inputs['Specular IOR Level'].default_value = 0.
    part('sky'); mesh('sky', [(-330, -330, -430), (330, -330, -430), (330, 330, -430), (-330, 330, -430)], [(0, 1, 2, 3)], sk, 0); part('sun'); mesh('sun', [(-70, -70, 0), (70, -70, 0), (70, 70, 0), (-70, 70, 0)], [(0, 1, 2, 3)], decal('sunlight', 'sun.png', 140, k=2.6), 0); part('')
    if WATCH: part('clouds'); mesh('clouds', [(-330, -330, -429), (330, -330, -429), (330, 330, -429), (-330, 330, -429)], [(0, 1, 2, 3)], decal('clouds', 'clouds.png', 660, k=1.), 0)
    # iron
    part('iron'); B = Pile(); H12 = [k * 30 for k in range(12)]; bars(B, H12, RG, 26, 9.8, 5., 5., 0., 1.1); bars(B, H12, RG, 26, 4.4, 2.2, 4.2, 3.4, .8); bars(B, [k * 6 for k in range(60) if k % 5], RG, 88, 2.2, 1.6, 3.6, -1., .5); bars(B, [k * 15 for k in range(1, 24, 2)], 88, 52, 2., 1.5, 3.2, -1., .5)
    B.make('bars', ir, 35)
    for r, w in zip(RINGS, (5., 3., 2.4, 2.8, 5., 2.8, 5.)): hoop('hoop', r, w, 5.4, ir, .8)
    hoop('hoop2', 88, 2.2, 3., ir, 3.6); hoop('hoop3', 27, 2.2, 3., ir, 4.2); hoop('hoop4', 15.5, 2.4, 4., ir, 1.)
    A = Pile(); T = np.linspace(-90, 90, 15)
    for k in range(60):                                                              # round arches at the foot of the dome
        for rad, wd in ((7.3, 1.1),):
            S = []
            for t in T: q = math.radians(t); S.append([(*at(k * 6 + 3 + math.degrees((rad - e) * math.sin(q) / 181), 182.5 - (rad - e) * 1.05 * math.cos(q))[:2], Z(182.5 - rad * math.cos(q)) + h) for e, h in ((-wd / 2 - .3, -2.6), (-wd / 2, -.2), (wd / 2, -.2), (wd / 2 + .3, -2.6))])
            A.add(*strip(S))
    for k in range(24):                                                              # a small rosette round the lantern
        S = []
        for t in np.linspace(0, 360, 13): q = math.radians(t); S.append([(*(np.array(at(k * 15 + 7.5, 21.4)[:2]) + (2.35 + e) * np.array([math.cos(q), math.sin(q)])), Z(22) + 1.4 + h) for e, h in ((-.45, -2), (-.3, 0), (.3, 0), (.45, -2))])
        A.add(*strip(S))
    A.make('arches', ir, 40)
    N = Pile(); bolts(N, [(*(np.array(at(a, r)[:2]) + s * (1.75 + 1.9 * (r - 26) / 158) * np.array([math.cos(math.radians(a)), -math.sin(math.radians(a))])), Z(r) - .1) for a in H12 for r in np.arange(34, 180, 9.2) for s in (-1, 1)], .62, .7); bolts(N, [(*at(a, 88 + s * 1.75)[:2], Z(88) + .8) for a in np.arange(3.75, 360, 7.5) for s in (-1, 1)], .5, .6); bolts(N, [(*at(k * 6, 184)[:2], Z(184) + .7) for k in range(60)], .95, 1.); N.make('bolts', ir, 40)
    # glass: each pane leans a little in its own way
    part('glass'); g = np.random.default_rng(4); G = [Pile() for _ in range(3)]
    for r1, r0 in zip(RINGS, RINGS[1:]):
        st_ = 6 if r0 >= 88 else 15 if r0 >= 52 else 30
        for k in range(360 // st_):
            a0, a1 = k * st_, (k + 1) * st_; m = np.array(at((a0 + a1) / 2, (r0 + r1) / 2)[:2]); P = [np.array(at(a, r)[:2]) for a, r in ((a0, r0), (a0, r1), (a1, r1), (a1, r0))]; tx, ty = g.normal(0, .035, 2) - m * .0016; G[g.choice(3, p=(.5, .3, .2))].add([(*p, Z((r0 + r1) / 2) - 7 + (p - m) @ (tx, ty)) for p in P], [(3, 2, 1, 0)])
    for b, c in zip(G, TINT): b.make('glass', pane('glass' + c, c, .9), 0)
    # the stone gallery
    part('')
    sto = mat('stone', '#e9e0cf', .55, 0.); picture(sto, 'stone.png', 490); grain(sto, 70, .14, .004); sh = Z(184)
    lathe('gallery', [(186.6, -70), (186.6, -8), (187.4, -7), (190, -7)], sto, 360, 30); lathe('rail', [(189, -9), (189, -5)] + [(191.4 - 2.4 * math.cos(q), -5 + 2.6 * math.sin(q)) for q in np.linspace(0, math.pi, 9)] + [(193.8, -9)], go, 360, 40)
    o = lathe('cornice', [(193.6, -14), (193.6, -3.2), (194.2, -2.6), (204.6, -2.6), (204.6, 1.), (205.6, 2.2), (207., 2.2), (207.4, .6), (212.2, .6), (212.6, 2.2), (213.4, 3.), (237.4, 3.), (238, 3.6), (238.6, 6)] + [(241.6 - 3 * math.cos(q), 6 + 2.2 * math.sin(q)) for q in np.linspace(0, math.pi / 2, 5)] + [(250, 8.2)], sto, 360, 28)
    o.visible_shadow = False; D_ = Pile()
    for k in range(60):
        for a in (k * 6 + 1.5, k * 6 + 4.5): b = np.array([shift(rr(5.6 - 2 * e, 8.6 - 2 * e, .3, n=2), *at(a, 199.4)[:2], a) for e in (0, 0, .5)]); D_.add([(*p, z) for q, z in zip(b, (-3, 1.0, 1.6)) for p in q] + [(*at(a, 199.4)[:2], 1.6)] * 8, [(i * 8 + j, i * 8 + (j + 1) % 8, (i + 1) * 8 + (j + 1) % 8, (i + 1) * 8 + j) for i in range(3) for j in range(8)])
    D_.make('teeth', sto, 25)
    for k in range(12):
        a = k * 30; w = 5.2 if k % 3 else 7.4
        for q in ((-4.9, 4.9) if k == 0 else (0,)): c = at(a, 225.4)[:2]; plate('hour', [shift(rr(w, 21, 1.4), c[0] + q, c[1], a)], 2, 5.6, go, .8, 3)
    ink = mat('ink', NAVY, .35, 0., Coat_Weight=.4)
    part('fact')
    for a, s, t in FACTS: plate('fact', bend(fact(s, t, 16.5, FONT, 22), 225.2, a, 90 < a < 270), 2.4, .95, ink, .12, 2)
    part('ball'); ball('ball', (0, 0, 0), 3.7, go, seg=32); part('')
    # palms at the edge
    lf = leafy('leaf', LEAFS); FR = [frond(f'fr{k}', *at(a, 201)[:2], z, h, L, cu, lf, k + 3, w, b) for k, (a, z, h, L, cu, w, b) in enumerate([(243, -34, 6, 122, 48, .92, .95), (231, -24, 32, 132, 36, 1., 1.15), (222, -30, 64, 116, 32, .95, .95), (213, -12, 84, 88, 26, .95, 1.7), (251, -10, 0, 76, 34, .95, 1.7), (138, -14, 330, 84, -44, 1., 1.3)])]
    # birds, far away
    bd = matte('bird', '#23406e', .8); g = np.random.default_rng(8)
    for i in range(11):
        s = g.uniform(1.15, 1.7)
        for q, u in (('l', -1), ('r', 1)): part(f'b{i}{q}'); plate('w', [[(p[0] * s, p[1] * s) for p in [(0, 1.1), (0, -.9), (u * 2.4, -.2), (u * 5.2, -1.9), (u * 2.6, 1.4)]]], -.1, .2, bd, .02)
        BIRDS.append((g.uniform(-34, 34), g.uniform(-26, 26), g.random(), s))
    # hands
    part('hour'); blade('h', 116, 9.4, 4.2, 30, 12, 6., navy, hand, 1.9, 1.1, .60); part('min'); blade('m', 178, 7.4, 3.6, 38, 20, 5.4, navy, hand, 1.8, .9, .60); part('cap'); lathe('cap', [(12, 11), (12, 26), (11, 27.4), (8.4, 28), (8, 29.4), (5.6, 30.8), (0, 31.2)], go, 120, 28); part('')
    for p in ('hour', 'min', 'cap'):
        for o in of(p): o.visible_shadow = False
    sky('#5d86bd', '#dfeaf6', .72); S1 = sun(318, 33, 4.3, SUNC, .6); S2 = sun(322, 58, 3.4, SUNC, .5); S3 = sun(341, -56, 7.5, SUNC, 1.2); only(S1, FR, True); only(S3, FR); only(S2, [o for o in col.objects if o.type == 'MESH' and o.active_material and o.active_material.name.startswith('iron')])
    for o in of('sky') + of('sun') + of('clouds'): o.visible_shadow = False
    lamp(318, 44, (4.5, 4.5), 4.4, SUNC, see='shine'); lamp(338, 66, (7, .5), 13., see='shine'); lamp(300, 70, (.6, 7), 9., see='shine'); lamp(100, 40, (5, 2.4), 1.6, (.8, .9, 1), see='shine'); lamp(200, 34, (6, 1.4), 1.2, (1, .9, .78), see='shine')


def pose(n):
    sc.cycles.transparent_max_bounces = 28
    v = n.t - 57 if n.i is not None else 0.; move('hour', n.hour); move('min', n.minute); a = n.second; x, y = at(a, 209.8)[:2]; move('ball', 0, x, y, 4.)
    if WATCH: move('sky', x=-4); move('clouds', x=-4); move('sun', x=-52, y=146, z=-428); return
    move('sky', x=1.5 * v - 4, y=.35 * v); move('sun', x=-52, y=146, z=-428)
    for p, bx, by, a0, s in FRONDS: move(p, 1.5 * math.sin(n.t * 1.25 + s * 1.7) + 2.6 * late(n, .16 + .03 * (s % 4)), about=(bx, by))
    for i, (ox, oy, ph, s) in enumerate(BIRDS):
        k = v if n.i is not None else 1.15; go_ = i < 5; X, Y = (-74 + 15 * k + ox, -20 + 10 * k + oy * .8) if go_ else (-250 + 92 * k + ox * 1.6, -160 + 78 * k + oy * 1.4); f = 34 * math.sin((n.t * (2.6 + .5 * ph) + ph) * 2 * math.pi) * (1 if (n.t * .4 + ph) % 1 < .6 else .25) + 8; h = 56 if go_ else 50
        for q, u in (('l', -1), ('r', 1)): move(f'b{i}{q}', h, X, Y, -400, tip=-f, toward=h + 90 * u, k=1.0)
