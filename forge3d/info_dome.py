"""DOME: you stand in a winter garden and look up through its white iron and glass roof into a blue morning. Twelve ribs are the hours, gold blocks in the stone gallery mark them, a brass ball rolls round once a minute. Clouds drift, palms sway, birds cross at the new minute; the wrist makes the whole dome lean over you and light runs through the panes."""
exec(open(os.path.join(HERE, 'info_r3kit.py'), encoding='utf8').read(), globals())
LEAN, SWING, GLOW, EXP = 9., 40., .22, .05
IRON, NAVY, LEAFS, TINT, SUNC = [('#f3f0e8', '#0d1f4d', ('#3d7a34', '#2c6238', '#5c9440'), ('#ffffff', '#eaf5f3', '#dcecf4'), (1, .93, .80)), ('#fbeee2', '#3a1440', ('#4a6a3a', '#3a5a40', '#6a7a44'), ('#ffffff', '#fff0ea', '#f8e4ea'), (1, .84, .68)), ('#e6eaf2', '#0a1430', ('#2f5f52', '#24504a', '#467a62'), ('#ffffff', '#e4eef8', '#d4e2f2'), (.9, .94, 1.)), ('#f6f3e6', '#12383a', ('#5a8a3a', '#3f7a44', '#7ca04c'), ('#ffffff', '#f2f7ea', '#e2f0ec'), (1, .93, .80))][look]
RG = 184.; RINGS = [184., 170., 149., 121., 88., 52., 27.]; Z = lambda r: -9 - 135 * math.sqrt(max(0., 1 - (r / 190.) ** 2)); FONT = 'jost_600'
FACTS = [(315, None, 'WED 17'), (45, 'sun', '21°'), (135, 'heart', '68'), (225, 'steps', '6,432')]
BIRDS, FRONDS = [], []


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


def frond(p, x, y, z, a, L, curl, m, seed, wide_=1.):
    """one palm leaf: a bent rib and many thin folded leaflets"""
    g = np.random.default_rng(seed); part(p); t = np.linspace(0, 1, 40); A = np.radians(a + curl * t ** 1.3); s = L / 39; X = x + np.concatenate([[0], np.cumsum(np.sin(A[:-1]) * s)]); Y = y + np.concatenate([[0], np.cumsum(np.cos(A[:-1]) * s)]); ZZ = z - 10 * t + 16 * np.sin(np.pi * t * .8); tube('rib', np.column_stack([X, Y, ZZ + .4]), 1.25 * (1 - t) + .3, m[1], 8); H = Pile(), Pile(); k = int(L / 3.1)
    for i in range(k):
        q = .07 + .92 * i / (k - 1); j = q * 39; f = lambda B: float(np.interp(j, np.arange(40), B)); ln = L * .36 * wide_ * (math.sin(math.pi * min(1., .10 + .90 * q ** .85)) ** .75 + .06) * g.uniform(.9, 1.1)
        for sd in (-1, 1):
            h = math.radians(math.degrees(f(A)) + sd * (66 - 40 * q + g.normal() * 3.5)); w = (1.5 - .5 * q) * g.uniform(.85, 1.15); S = []
            for u in np.linspace(0, 1, 7):
                hh = h - sd * .42 * u * u; bx, by = f(X) + ln * u * math.sin(hh), f(Y) + ln * u * math.cos(hh); bz = f(ZZ) + 4 * u - 9 * u * u; ww = w * (math.sin(math.pi * (.13 + .87 * u) ** .8) ** .8 if u < 1 else 0) + .06; nx, ny = math.cos(hh), -math.sin(hh); S.append([(bx - nx * ww, by - ny * ww, bz - .7 * ww), (bx, by, bz), (bx + nx * ww, by + ny * ww, bz - .7 * ww)])
            H[int(g.random() < .4)].add(*strip(S))
    for b, c in zip(H, m): b.make('leaves', c, 0)
    FRONDS.append((p, x, y, a, seed)); part('')


def build():
    ir = mat('iron', IRON, .34, 0., Coat_Weight=.5, Coat_Roughness=.12); grain(ir, 26, .10, .003); go = metal('gold', GOLD, .20); go2 = metal('gold2', (1., .70, .33), .30); navy = mat('navy', NAVY, .38, 0., Specular_IOR_Level=.3, Coat_Weight=.22, Coat_Roughness=.12)
    # the sky, far behind the glass
    sk = light('sky', '#ffffff', 1.); i = picture(sk, 'sky.png', 660); link(sk, i.outputs[0], psh(sk).inputs['Emission Color']); [sk.node_tree.links.remove(l) for l in list(psh(sk).inputs['Base Color'].links)]; psh(sk).inputs['Specular IOR Level'].default_value = 0.
    part('sky'); mesh('sky', [(-330, -330, -430), (330, -330, -430), (330, 330, -430), (-330, 330, -430)], [(0, 1, 2, 3)], sk, 0); part('sun'); mesh('sun', [(-70, -70, 0), (70, -70, 0), (70, 70, 0), (-70, 70, 0)], [(0, 1, 2, 3)], decal('sunlight', 'sun.png', 140, k=5.), 0); part('')
    # iron
    B = Pile(); H12 = [k * 30 for k in range(12)]; bars(B, H12, RG, 26, 9.4, 4.6, 5., 0.); bars(B, H12, RG, 26, 4.2, 2., 4.2, 3.4); bars(B, [k * 6 for k in range(60) if k % 5], RG, 88, 1.9, 1.3, 3.6, -1., .3); bars(B, [k * 15 for k in range(1, 24, 2)], 88, 52, 1.7, 1.2, 3.2, -1., .3)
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
    g = np.random.default_rng(4); G = [Pile() for _ in range(3)]
    for r1, r0 in zip(RINGS, RINGS[1:]):
        st_ = 6 if r0 >= 88 else 15 if r0 >= 52 else 30
        for k in range(360 // st_):
            a0, a1 = k * st_, (k + 1) * st_; m = np.array(at((a0 + a1) / 2, (r0 + r1) / 2)[:2]); P = [np.array(at(a, r)[:2]) for a, r in ((a0, r0), (a0, r1), (a1, r1), (a1, r0))]; tx, ty = g.normal(0, .035, 2) - m * .0016; G[g.choice(3, p=(.5, .3, .2))].add([(*p, Z((r0 + r1) / 2) - 7 + (p - m) @ (tx, ty)) for p in P], [(3, 2, 1, 0)])
    for b, c in zip(G, TINT): b.make('glass', pane('glass' + c, c, .9), 0)
    # the stone gallery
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
    for a, s, t in FACTS: plate('fact', bend(fact(s, t, 16.5, FONT, 22), 225.2, a, 90 < a < 270), 2.4, .95, ink, .12, 2)
    part('ball'); ball('ball', (0, 0, 0), 3.7, go, seg=32); part('')
    # palms at the edge
    lf = []
    for j, c in enumerate(LEAFS): m = mat('leaf%d' % j, c, .42, 0., Coat_Weight=.25, Coat_Roughness=.3); psh(m).inputs['Emission Color'].default_value = hexc(c); psh(m).inputs['Emission Strength'].default_value = .20; lf.append(m)
    for i, (a, h, L, cu, w) in enumerate([(238, 18, 92, 30, 1.), (233, 48, 104, 14, 1.05), (229, 78, 88, -16, 1.), (240, -14, 66, 22, .9), (222, 112, 70, -26, .95), (131, 318, 84, -18, 1.), (127, 292, 78, 20, .95), (134, 346, 64, -22, .9), (123, 262, 52, 26, .85), (86, 262, 44, 28, .8), (80, 232, 40, 24, .8)]): x, y = at(a, 199)[:2]; frond(f'fr{i}', x, y, -30 + 3 * (i % 3), h, L, cu, (lf[i % 3], lf[(i + 1) % 3]), i + 3, w)
    # birds, far away
    bd = matte('bird', '#23406e', .8); g = np.random.default_rng(8)
    for i in range(11):
        s = g.uniform(1.15, 1.7)
        for q, u in (('l', -1), ('r', 1)): part(f'b{i}{q}'); plate('w', [[(p[0] * s, p[1] * s) for p in [(0, 1.1), (0, -.9), (u * 2.4, -.2), (u * 5.2, -1.9), (u * 2.6, 1.4)]]], -.1, .2, bd, .02)
        BIRDS.append((g.uniform(-34, 34), g.uniform(-26, 26), g.random(), s))
    # hands
    part('hour'); blade('h', 116, 9.4, 4.2, 30, 12, 6., navy, go, 1.9, 1.1, .60); part('min'); blade('m', 178, 7.4, 3.6, 38, 20, 5.4, navy, go, 1.8, .9, .60); part('cap'); lathe('cap', [(12, 11), (12, 26), (11, 27.4), (8.4, 28), (8, 29.4), (5.6, 30.8), (0, 31.2)], go, 120, 28); part('')
    for p in ('hour', 'min', 'cap'):
        for o in of(p): o.visible_shadow = False
    sky('#5d86bd', '#dfeaf6', .72); sun(318, 33, 4.3, SUNC, .6); lamp(318, 44, (4.5, 4.5), 4.4, SUNC, see='shine'); lamp(338, 66, (7, .5), 13., see='shine'); lamp(300, 70, (.6, 7), 9., see='shine'); lamp(100, 40, (5, 2.4), 1.6, (.8, .9, 1), see='shine'); lamp(200, 34, (6, 1.4), 1.2, (1, .9, .78), see='shine')


def pose(n):
    v = n.t - 57 if n.i is not None else 0.; move('hour', n.hour); move('min', n.minute); a = n.second; x, y = at(a, 209.8)[:2]; move('ball', 0, x, y, 4.)
    move('sky', x=1.5 * v - 4, y=.35 * v); move('sun', x=-52, y=146, z=-428)
    for p, bx, by, a0, s in FRONDS: move(p, 1.5 * math.sin(n.t * 1.25 + s * 1.7) + 2.6 * late(n, .16 + .03 * (s % 4)), about=(bx, by))
    for i, (ox, oy, ph, s) in enumerate(BIRDS):
        k = v if n.i is not None else 1.15; go_ = i < 5; X, Y = (-74 + 15 * k + ox, -20 + 10 * k + oy * .8) if go_ else (-250 + 92 * k + ox * 1.6, -160 + 78 * k + oy * 1.4); f = 34 * math.sin((n.t * (2.6 + .5 * ph) + ph) * 2 * math.pi) * (1 if (n.t * .4 + ph) % 1 < .6 else .25) + 8; h = 56 if go_ else 50
        for q, u in (('l', -1), ('r', 1)): move(f'b{i}{q}', h, X, Y, -400, tip=-f, toward=h + 90 * u, k=1.0)
