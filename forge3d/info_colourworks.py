"""COLOUR WORKS: an open movement where each wheel train has its own colour. Follow the colour from the middle to its small dial: cobalt = steps, coral = heart, yellow = weather, mint = battery, violet = rain. All wheels turn, tooth in tooth."""
LEAN, SWING, GLOW, EXP = 10., 34., 0., .22
COL, SILVER, INK = [(('#1f55e6', '#ff5546', '#ffc414', '#10c48e', '#8048f0'), (.86, .87, .89), '#0c0e13'), (('#e8632c', '#d8a21b', '#2f8f83', '#b4413c', '#33588f'), (.93, .88, .80), '#16110c'), (('#e94f8a', '#f0a63a', '#4bb3e6', '#7c5ae0', '#35b58b'), (.80, .84, .90), '#0d1018'), (('#2b2f3a', '#e0473a', '#8a8f9b', '#c9a45a', '#4a6fa5'), (.88, .88, .88), '#0c0e13')][look]
RC, RM, RD, HUB = 28, 31, 52, 142.                                                   # teeth = radius: every tooth has the same size
TR = [('steps', 0, '6,432', .643, 0, -7.), ('heart', 72, '68', .20, 1, 0.), ('sun', 144, '21°', .62, 2, -12.), ('battery', 216, '78%', .78, 3, -7.), ('drop', 288, '10%', .10, 4, -12.)]


def anod(n, color, x, y):
    """coloured aluminium with fine turned lines round its own middle"""
    m = mat(n, color, .30, .55, Coat_Weight=.5, Coat_Roughness=.08); c, q, s, r, t = node(m, 'TexCoord'), node(m, 'Mapping'), node(m, 'VectorMath', operation='LENGTH'), node(m, 'CombineXYZ'), node(m, 'TexNoise'); q.inputs['Location'].default_value, q.inputs['Scale'].default_value = (-x * U, -y * U, 0), (1, 1, 0); link(m, c.outputs['Object'], q.inputs[0]); link(m, q.outputs[0], s.inputs[0]); link(m, s.outputs['Value'], r.inputs[0]); link(m, r.outputs[0], t.inputs['Vector']); t.inputs['Scale'].default_value = 70.; bump(m, t.outputs[0], .003, .22); return m


def stripes(n, color):
    m = mat(n, color, .30, .55); c, q, w = node(m, 'TexCoord'), node(m, 'Mapping'), node(m, 'TexWave', wave_type='BANDS', bands_direction='X', wave_profile='TRI'); q.inputs['Rotation'].default_value = (0, 0, math.radians(38)); w.inputs['Scale'].default_value = .95; link(m, c.outputs['Object'], q.inputs[0]); link(m, q.outputs[0], w.inputs['Vector']); bump(m, w.outputs[1], .0050, 1.); return m


def wheel(x, y, r, m, z, h, arms=5, rim=5.5, hub=6.5, arm=1.7):
    """a wheel with r teeth, thin straight spokes"""
    O = []
    for i in range(r): O += [at((i + u) * 360 / r, r + v)[:2] for u, v in ((-.31, -2.3), (-.25, -.6), (-.13, 1.7), (.13, 1.7), (.25, -.6), (.31, -2.3))]
    H = []; r1, r0 = r - 2.3 - rim, hub
    for k in range(arms):
        a0, a1 = k * 360 / arms, (k + 1) * 360 / arms; g = lambda R: math.degrees(math.asin(arm / R)); P = [at(t, r1)[:2] for t in np.linspace(a0 + g(r1), a1 - g(r1), 16)] + [at(t, r0)[:2] for t in np.linspace(a1 - g(r0), a0 + g(r0), 6)]; H.append(P)
    plate('wheel', [shift(O, x, y)] + [shift(q, x, y) for q in (H if arms else [])], z, h, m, .7, 3)


def jewel(x, y, z, r):
    lathe('stone', [(0, z + .1), (r * .30, z), (r * .45, z + .6), (r * .8, z + .6), (r, z - .1), (r, z - 4)], RUBY, 48, 30, (x, y)); lathe('chaton', [(r, z), (r + .7, z + .7), (r + 2., z + .6), (r + 2.6, z - .3), (r + 2.6, z - 5)], GOLDM, 48, 30, (x, y))


def screw(x, y, z, r, a): lathe('screw', [(0, z + 1.5), (r * .78, z + 1.4), (r, z + .6), (r, z - 2)], BLUE, 48, 30, (x, y)); plate('slot', [shift(rr(r * 1.7, r * .28, .1), x, y, a)], z + 1.42, .25, matte('slot', '#060a1c', .4), .05); lathe('sink', [(r, z - 1), (r + .8, z + .3), (r + 2.2, z + .3), (r + 2.6, z - .5)], EDGE, 48, 30, (x, y))


def build():
    global RUBY, GOLDM, BLUE, EDGE
    RUBY = mat('ruby', '#d5103f', .05, 0., Coat_Weight=1.); psh(RUBY).inputs['Emission Color'].default_value = hexc('#ff2050'); psh(RUBY).inputs['Emission Strength'].default_value = .12; GOLDM = metal('gold', (1., .76, .40), .14); BLUE = metal('blue', (.03, .10, .62), .12); EDGE = metal('edge', SILVER, .10); ink = mat('ink', INK, .55, 0.); ink.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = .2; white = mat('white', '#fbfbf8', .6, 0.); lac = mat('lac', INK, .3, 0., Coat_Weight=1., Coat_Roughness=.05); psh(white).inputs['Emission Color'].default_value = (1, 1, 1, 1); psh(white).inputs['Emission Strength'].default_value = .10; ground = stripes('ground', '#cfd3da' if look != 1 else '#e0d4c2'); F, F2 = 'barlow_condensed_semibold', 'barlow_condensed_semibold'
    part('base'); WIN = [(0, -173, 88, 35), (94, 129, 64, 34), (-91, 124, 64, 55)]; plate('ground', [disc(205, n=300)] + [rr(w, h, 5, x, y) for x, y, w, h in WIN], -26, 6, ground, .6)
    for x, y, w, h in WIN: plate('drum', [rr(w + 6, h + 6, 5, x, y)], -31, 4, white, .3); plate('frame', [rr(w + 5, h + 5, 6.5, x, y), rr(w - .6, h - .6, 4.6, x, y)], -23, 5.4, EDGE, 1.3, 4)
    text('WED 17', 0, -174, -26.8, 34, ink, F, .3, .05); sign('mail', 81, 129, -26.9, 24, ink, .5, .05); text('2', 108, 128, -26.8, 38, ink, F, .3, .05); text('Lunch', -91, 137, -26.8, 25, ink, F, .3, .05); text('12:30', -91, 112, -26.8, 34, ink, F, .3, .05)
    for i in range(5): x, y = at(36 + 72 * i, 95)[:2]; screw(x, y, -19.6, 6.2, 20 + 47 * i)
    lathe('track', [(204.6, -26), (204.6, -5), (205.6, -3.6), (226, -1.2), (226, -8)], white, 360, 30); lathe('case', [(225.4, -3), (225.4, 3), (226.6, 5.4), (229, 6.4)] + [(233.8 + 6 * math.sin(t), 1.6 + 5.6 * math.cos(t)) for t in np.linspace(-.6, 1.5, 16)] + [(240.5, -14)], metal('case', SILVER, .08), 360, 38); lathe('step', [(203, -20), (203, -5.2), (204, -4.2), (205.4, -4.4), (205.6, -6)], EDGE, 360, 30)
    for i in range(60): b = i % 5 == 0; plate('m', [shift(rr(6.4 if b else 1.6, 17.5 if b else 7.5, .5, 0, 214.8 if b else 219.6), 0, 0, i * 6)], -2.75 if b else -2.2, .8, ink, .1)
    part('centre'); steel = brushed('steel', SILVER, .22, True, .2); wheel(0, 0, RC, steel, -12, 10, 5, 4.5, 6)
    for i, (s, a, t, v, k, z) in enumerate(TR):
        mx, my = at(a, RC + RM)[:2]; x, y = at(a, HUB)[:2]; c = COL[k]
        part(f'mid{i}'); wheel(mx, my, RM, anod(f'm{i}', c, mx, my), z, 5); part(f'arb{i}'); lathe('post', [(6.4, z - 14), (6.4, z + 5.6), (5.6, z + 6.2), (0, z + 6.2)], EDGE, 40, 30, (mx, my)); jewel(mx, my, z + 7., 3.3)
        part(f'big{i}'); wheel(x, y, RD, anod(f'b{i}', c, x, y), z, 5, 0)
        part(f'dial{i}'); zd = z + 5.; lathe('rim', [(44.6, zd - 2), (44.6, zd + 2.6), (45.4, zd + 3.4), (46.6, zd + 3.2), (47.2, zd + 2), (47.2, zd - 2)], EDGE, 128, 30, (x, y)); plate('disc', [disc(45, x, y)], zd - 1, 2.2, white, .2); zt = zd + 1.2; col_ = mat(f'c{i}', c, .35, 0., Coat_Weight=1., Coat_Roughness=.05)
        for j in range(7): p = -135 + 45 * j; plate('t', [shift(rr(1.7, 5.4, .3, 0, 40.4), x, y, p)], zt, .4, ink, .05)
        q = 1.18 if s in ('battery', 'steps') else 1.; sign(s, x, y + 19, zt, 25 * q, col_, .8, .2); text(t, x + (3 if '°' in t else 0), y - 10, zt + .2, 39 if len(t) > 4 else 43, ink, F, .35, .1)
        part(f'nd{i}'); plate('needle', [shift([(-4.6, 44), (0, 31.), (4.6, 44)], x, y, -135 + 270 * v)], zt + 2.2, 1.6, col_, .4, 3)

    def hd(p, L, w0, w1, z, tail):
        part(p); O = lambda d: [(-w0 + d, -tail + d), (-w1 + d, L - 13), (0, L - d * 1.4), (w1 - d, L - 13), (w0 - d, -tail + d)]; loft('hand', [(O(0), z), (O(0), z + 2.2), (O(1.3), z + 3.6)], lac, 0., 1, 1); a, b = 26, L - 15; q = lambda y: mix(w0, w1, (y + tail) / (L - 13 + tail)) - 2.9; plate('lume', [[(-q(a), a), (-q(b), b), (0, b + 7.4), (q(b), b), (q(a), a)]], z + 3.2, 1.2, LUME, .25)
    LUME = mat('lume', '#ffffff', .4, 0., Coat_Weight=.6); psh(LUME).inputs['Emission Color'].default_value = (1, 1, 1, 1); psh(LUME).inputs['Emission Strength'].default_value = .22
    hd('hour', 112, 8., 10.8, 17, 24); hd('min', 186, 6.6, 8.6, 24, 30); part('hub'); lathe('hub', [(13, 23), (13, 30.6), (11.8, 31.8), (6.6, 32.2)], lac, 80, 30); jewel(0, 0, 32.6, 5.)
    part('sec'); red = mat('red', '#ff3b30', .35, 0., Coat_Weight=1., Coat_Roughness=.05); plate('arrow', [[(-7.6, 226), (0, 204.5), (7.6, 226)]], 1.5, 3., red, .8, 4)
    sky('#121419', '#dfe4ec', .62); lamp(318, 46, (1.5, 1.5), 50., (1, .97, .93), see='matt'); lamp(130, 60, (8, 8), 1.5, (.90, .95, 1), see='matt')
    for az, el, w, h, k, c in ((312, 74, 6, 1.5, 2.6, (1, .98, .95)), (318, 40, 5, 1.2, 7., (1, .97, .93)), (80, 34, 5, 1.4, 2.4, (.93, .97, 1)), (322, 58, 7, .5, 11, (1, .98, .95)), (140, 50, 7, .5, 6, (1, 1, 1)), (215, 34, 5, 1., 3., (1, .95, .9))): lamp(az, el, (w, h), k, c, see='shine')


def pose(n):
    b = n.i is None; sa = n.tick * 6 + 6 * ease(n.f / .3) - 6 if not b else n.second; step = 6 * (ease(n.new / .35) + .10 * spring(n.new - .3, 3., 6.)) if n.new >= 0 else 0.
    move('hour', n.hour); move('min', n.minute if b else 48 + step); move('sec', sa)
    c0 = n.t * 8 / 5.6 * 360 / RC; move('centre', c0)
    q = n.t * 68 / 60; beat = (math.floor(q) + ease((q % 1) / .28)) * 3 * 360 / RM; turn = 720 * ease(n.new / 1.5) if n.new > 0 else 0.
    for i, (s, a, t, v, k, z) in enumerate(TR):
        mx, my = at(a, RC + RM)[:2]; x, y = at(a, HUB)[:2]
        r1 = a + 180 - 360 / RM * (.5 - (a - c0) * RC / 360) if s != 'heart' else beat + turn
        r2 = a + 180 - 360 / RD * (.5 - (a - r1) * RM / 360); move(f'mid{i}', r1, about=(mx, my)); move(f'big{i}', r2, about=(x, y))
        nd = 0. if b else ((4 * n.pulse if s == 'heart' else 0) + 9 * spring(n.new - .12 * i, 2.2, 3.) + 3. * late(n, .1)); move(f'nd{i}', nd, about=(x, y))
