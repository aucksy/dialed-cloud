"""COLOUR WORKS: an open movement where each wheel train has its own colour. Follow the colour from the middle to its small dial: cobalt = steps, coral = heart, yellow = weather, mint = battery, violet = rain. All wheels turn, tooth in tooth."""
LEAN, SWING, GLOW, EXP = 11., 34., 0., .42
COL, SILVER, INK = [(('#1f55e6', '#ff5546', '#ffd21c', '#10c48e', '#8048f0'), (.86, .87, .89), '#0c0e13'), (('#e8632c', '#d8a21b', '#2f8f83', '#b4413c', '#33588f'), (.93, .88, .80), '#16110c'), (('#e94f8a', '#f0a63a', '#4bb3e6', '#7c5ae0', '#35b58b'), (.80, .84, .90), '#0d1018'), (('#2b2f3a', '#e0473a', '#8a8f9b', '#c9a45a', '#4a6fa5'), (.88, .88, .88), '#0c0e13')][look]
RC, RM, RD, HUB = 28, 31, 52, 142.                                                   # teeth = radius: every tooth has the same size
TR = [('steps', 0, '6,432', .643, 0, -8.), ('heart', 72, '68', .20, 1, 2.), ('sun', 144, '21°', .68, 2, -14.), ('battery', 216, '78%', .78, 3, -8.), ('drop', 288, '10%', .10, 4, -14.)]


def anod(n, color, x, y):
    """coloured aluminium with fine turned lines round its own middle"""
    m = mat(n, color, .25, .72, Coat_Weight=.25, Coat_Roughness=.05); psh(m).inputs['Emission Color'].default_value = hexc(color); psh(m).inputs['Emission Strength'].default_value = .20; c, q, s, r, t = node(m, 'TexCoord'), node(m, 'Mapping'), node(m, 'VectorMath', operation='LENGTH'), node(m, 'CombineXYZ'), node(m, 'TexNoise'); q.inputs['Location'].default_value, q.inputs['Scale'].default_value = (-x * U, -y * U, 0), (1, 1, 0); link(m, c.outputs['Object'], q.inputs[0]); link(m, q.outputs[0], s.inputs[0]); link(m, s.outputs['Value'], r.inputs[0]); link(m, r.outputs[0], t.inputs['Vector']); t.inputs['Scale'].default_value = 55.; bump(m, t.outputs[0], .004, .5); return m


def stripes(n, color):
    m = mat(n, color, .26, .62); c, q, w = node(m, 'TexCoord'), node(m, 'Mapping'), node(m, 'TexWave', wave_type='BANDS', bands_direction='X', wave_profile='TRI'); q.inputs['Rotation'].default_value = (0, 0, math.radians(38)); w.inputs['Scale'].default_value = .95; link(m, c.outputs['Object'], q.inputs[0]); link(m, q.outputs[0], w.inputs['Vector']); bump(m, w.outputs[1], .0050, 1.); g = node(m, 'MixRGB'); g.inputs[1].default_value, g.inputs[2].default_value = hexc(color), [q * .70 for q in hexc(color)[:3]] + [1.]; k = node(m, 'ValToRGB'); link(m, w.outputs[1], k.inputs[0]); link(m, k.outputs[0], g.inputs[0]); link(m, g.outputs[0], psh(m).inputs['Base Color']); return m


def wheel(x, y, r, m, z, h, arms=5, rim=5.5, hub=6.5, arm=1.7):
    """a wheel with r teeth, thin straight spokes"""
    O = []
    for i in range(r): O += [at((i + u) * 360 / r, r + v)[:2] for u, v in ((-.31, -2.3), (-.25, -.6), (-.13, 1.7), (.13, 1.7), (.25, -.6), (.31, -2.3))]
    H = []; r1, r0 = r - 2.3 - rim, hub
    for k in range(arms):
        a0, a1 = k * 360 / arms, (k + 1) * 360 / arms; g = lambda R: math.degrees(math.asin(arm / R)); P = [at(t, r1)[:2] for t in np.linspace(a0 + g(r1), a1 - g(r1), 16)] + [at(t, r0)[:2] for t in np.linspace(a1 - g(r0), a0 + g(r0), 6)]; H.append(P)
    plate('wheel', [shift(O, x, y)] + [shift(q, x, y) for q in (H if arms else [])], z, h, m, .7, 3)


def pocket(rc, rm, rd):
    """one milled hole under all wheels: the outline of circles that run into each other"""
    O = []; cut = lambda D, r, q: math.degrees(math.acos((D * D + r * r - q * q) / (2 * D * r)))      # on a circle r: the angle from the line to the next circle q at the distance D, to where they meet
    D1, D2 = RC + RM, HUB - RC - RM; a1, b1, b2, c1 = cut(D1, rc, rm), cut(D1, rm, rc), cut(D2, rm, rd), cut(D2, rd, rm)
    for i in range(5):
        a = 72 * i; m, d = at(a, D1)[:2], at(a, HUB)[:2]; arc = lambda c, r, p, q, n: [(c[0] + at(t, r)[0], c[1] + at(t, r)[1]) for t in np.linspace(p, q, n)]
        O += arc((0, 0), rc, a - 72 + a1, a - a1, 6)[1:-1] + arc(m, rm, a - 180 + b1, a - b2, 14) + arc(d, rd, a - 180 + c1, a + 180 - c1, 90) + arc(m, rm, a + b2, a + 180 - b1, 14)
    return O


def jewel(x, y, z, r):
    lathe('stone', [(0, z + .1), (r * .30, z), (r * .45, z + .6), (r * .8, z + .6), (r, z - .1), (r, z - 4)], RUBY, 48, 30, (x, y)); lathe('chaton', [(r, z), (r + .7, z + .7), (r + 2., z + .6), (r + 2.6, z - .3), (r + 2.6, z - 5)], GOLDM, 48, 30, (x, y))


def screw(x, y, z, r, a): lathe('screw', [(0, z + 1.5), (r * .78, z + 1.4), (r, z + .6), (r, z - 2)], BLUE, 48, 30, (x, y)); plate('slot', [shift(rr(r * 1.7, r * .28, .1), x, y, a)], z + 1.42, .25, matte('slot', '#060a1c', .4), .05); lathe('sink', [(r, z - 1), (r + .8, z + .3), (r + 2.2, z + .3), (r + 2.6, z - .5)], EDGE, 48, 30, (x, y))


def build():
    global RUBY, GOLDM, BLUE, EDGE
    RUBY = mat('ruby', '#d5103f', .05, 0., Coat_Weight=1.); psh(RUBY).inputs['Emission Color'].default_value = hexc('#ff2050'); psh(RUBY).inputs['Emission Strength'].default_value = .12; GOLDM = metal('gold', (1., .76, .40), .14); BLUE = metal('blue', (.03, .10, .62), .12); EDGE = metal('edge', SILVER, .10); ink = mat('ink', INK, .55, 0.); ink.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = .2; white = mat('white', '#fbfbf8', .6, 0.); lac = mat('lac', INK, .3, 0., Coat_Weight=1., Coat_Roughness=.05); psh(white).inputs['Emission Color'].default_value = (1, 1, 1, 1); psh(white).inputs['Emission Strength'].default_value = .10; ground = stripes('ground', '#e6e9ee' if look != 1 else '#e0d4c2'); DISC = mat('disc', '#f6f7f4', .6, 0.); psh(DISC).inputs['Emission Color'].default_value = (1, 1, 1, 1); psh(DISC).inputs['Emission Strength'].default_value = .07; F, F2 = 'barlow_condensed_semibold', 'barlow_condensed_semibold'
    part('base'); WIN = [(0, -177, 80, 33), (94, 129, 64, 34), (-91, 128, 64, 50)]; plate('floor', [disc(206)], -46, 3, brushed('floor', (.46, .48, .53), .34, True, .3), .1); plate('ground', [disc(205, n=300), pocket(38, 34.2, 57)] + [rr(w, h, 5, x, y) for x, y, w, h in WIN], -28, 8, ground, 1.2, 4)
    for x, y, w, h in WIN: plate('drum', [rr(w + 6, h + 6, 5, x, y)], -31, 4, white, .3); plate('frame', [rr(w + 5, h + 5, 6.5, x, y), rr(w - .6, h - .6, 4.6, x, y)], -23, 5.4, EDGE, 1.3, 4)
    text('WED 17', 0, -178, -26.8, 33, ink, F, .3, .05); sign('mail', 81, 129, -26.9, 24, ink, .5, .05); text('2', 108, 128, -26.8, 38, ink, F, .3, .05); text('Lunch', -91, 140, -26.8, 25, ink, F, .3, .05); text('12:30', -91, 117, -26.8, 34, ink, F, .3, .05)
    for a in (36, 252): x, y = at(a, 95)[:2]; screw(x, y, -19.6, 6.2, 20 + a)
    lathe('track', [(204.6, -26), (204.6, -5), (205.6, -3.6), (226, -1.2), (226, -8)], white, 360, 30); lathe('case', [(225, -3), (225, 3.4), (226, 5.2), (227.6, 5.8), (229, 5.2), (229.6, 3.6)] + [(235 + 5.4 * math.sin(t), 2.4 + 6.4 * math.cos(t)) for t in np.linspace(-1.4, 1.5, 22)] + [(240.8, -14)], metal('case', SILVER, .08), 360, 38); lathe('step', [(203, -20), (203, -5.2), (204, -4.2), (205.4, -4.4), (205.6, -6)], EDGE, 360, 30)
    for i in range(60): b = i % 5 == 0; plate('m', [shift(rr(6.4 if b else 1.6, 17.5 if b else 7.5, .5, 0, 214.8 if b else 219.6), 0, 0, i * 6)], -2.75 if b else -2.2, .8, ink, .1)
    # three bridges hold the small wheels: a slim curved arm from stone to stone, a blue screw in its middle
    part('bridge'); br = brushed('bridge', (.90, .905, .92), .20, False, .2)
    for a0, a1 in ((-72, 0), (72, 144), (216, 180)):
        A, B, s = [np.array(at(q, r)[:2]) for q, r in ((a0, RC + RM), (a1, RC + RM) if a1 != 180 else (180, 95), ((a0 + a1) / 2, 95) if a1 != 180 else (198, 84))]; c = 2 * s - (A + B) / 2; t = np.linspace(0, 1, 40)[:, None]; P = (1 - t) ** 2 * A + 2 * t * (1 - t) * c + t * t * B; T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N_ = np.c_[-T[:, 1], T[:, 0]]; w = 4.6 + 4.2 * np.abs(2 * t - 1) ** 3 + (3.6 * np.exp(-((t - .5) / .10) ** 2) if a1 != 180 else 0); cap_ = lambda C, d, r: [tuple(C + r * (d * math.cos(q) + np.array([-d[1], d[0]]) * math.sin(q))) for q in np.linspace(-1.5, 1.5, 14)]
        plate('arm', [[tuple(q) for q in (P - N_ * w)] + cap_(B, T[-1], 8.8) + [tuple(q) for q in (P + N_ * w)[::-1]] + cap_(A, -T[0], 8.8)], 9, 4.4, br, 1.5, 4); q = s if a1 != 180 else B; screw(q[0], q[1], 13., 5.2, a0 + 70); lathe('leg', [(8, 10), (8, -24)], EDGE, 40, 30, tuple(q))
    part('centre'); steel = brushed('steel', SILVER, .22, True, .2); wheel(0, 0, RC, steel, -14, 12, 5, 4.5, 6)
    for i, (s, a, t, v, k, z) in enumerate(TR):
        mx, my = at(a, RC + RM)[:2]; x, y = at(a, HUB)[:2]; c = COL[k]
        part(f'mid{i}'); wheel(mx, my, RM, anod(f'm{i}', c, mx, my), z, 5); part(f'arb{i}'); lathe('post', [(6.4, z - 32), (6.4, z + 5.6), (5.6, z + 6.2), (0, z + 6.2)], EDGE, 40, 30, (mx, my)); jewel(mx, my, 14.6, 3.4)
        part(f'big{i}'); wheel(x, y, RD, anod(f'b{i}', c, x, y), z, 5, 0)
        part(f'dial{i}'); zd = z + 5.; lathe('rim', [(43.8, zd - 2), (43.8, zd + 1.6), (44.8, zd + 3.6), (46., zd + 4.2), (47.2, zd + 3.4), (47.8, zd + 1.4), (47.8, zd - 2)], EDGE, 128, 30, (x, y)); plate('disc', [disc(45, x, y)], zd - 1, 2.2, DISC, .2); zt = zd + 1.2; col_ = mat(f'c{i}', c, .35, 0., Coat_Weight=1., Coat_Roughness=.05)
        for j in range(7): p = -135 + 45 * j; plate('t', [shift(rr(1.7, 5.4, .3, 0, 40.4), x, y, p)], zt, .4, ink, .05)
        q = 1.18 if s in ('battery', 'steps') else 1.; sign(s, x, y + 19, zt, 25 * q, col_, .8, .2); text(t, x + (3 if '°' in t else 0), y - 10, zt + .2, 39 if len(t) > 4 else 43, ink, F, .35, .1)
        part(f'nd{i}'); plate('needle', [shift([(-3.4, 44.4), (-3.8, 41), (-.5, 27.), (.5, 27.), (3.8, 41), (3.4, 44.4)], x, y, -135 + 270 * v)], zt + 2.2, 1.6, col_, .4, 3)

    def hd(p, L, w0, w1, z, tail):
        part(p); O = lambda d: [(-w0 + d, -tail + d), (-w1 + d, L - 13), (0, L - d * 1.4), (w1 - d, L - 13), (w0 - d, -tail + d)]; loft('hand', [(O(0), z), (O(0), z + 2.2), (O(1.3), z + 3.6)], lac, 0., 1, 1); a, b = 26, L - 15; q = lambda y: mix(w0, w1, (y + tail) / (L - 13 + tail)) - 2.9; plate('lume', [[(-q(a), a), (-q(b), b), (0, b + 7.4), (q(b), b), (q(a), a)]], z + 3.2, 1.2, LUME, .25)
    LUME = mat('lume', '#ffffff', .4, 0., Coat_Weight=.6); psh(LUME).inputs['Emission Color'].default_value = (1, 1, 1, 1); psh(LUME).inputs['Emission Strength'].default_value = .22
    hd('hour', 112, 8., 10.8, 22, 24); hd('min', 186, 6.6, 8.6, 29, 30); part('hub'); lathe('hub', [(13, 28), (13, 35.6), (11.8, 36.8), (6.6, 37.2)], lac, 80, 30); jewel(0, 0, 37.6, 5.)
    part('sec'); red = mat('red', '#ff3b30', .35, 0., Coat_Weight=1., Coat_Roughness=.05); plate('arrow', [[(-7.6, 226), (0, 204.5), (7.6, 226)]], 1.5, 3., red, .8, 4)
    sky('#121419', '#dfe4ec', .62); lamp(318, 46, (1.5, 1.5), 50., (1, .97, .93), see='matt'); lamp(130, 60, (8, 8), 1.5, (.90, .95, 1), see='matt')
    for az, el, w, h, k, c in ((312, 74, 6, 1.5, 2.6, (1, .98, .95)), (318, 40, 5, 1.2, 7., (1, .97, .93)), (80, 34, 5, 1.4, 2.4, (.93, .97, 1)), (322, 58, 7, .5, 11, (1, .98, .95)), (140, 50, 7, .5, 6, (1, 1, 1)), (215, 34, 5, 1., 3., (1, .95, .9))): lamp(az, el, (w, h), k, c, see='shine')


def pose(n):
    b = n.i is None; sa = n.tick * 6 + 6 * ease(n.f / .3) - 6 if not b else n.second; step = 6 * (ease(n.new / .35) + .10 * spring(n.new - .3, 3., 6.)) if n.new >= 0 else 0.
    move('hour', n.hour); move('min', n.minute if b else 48 + step); move('sec', sa)
    c0 = n.t * 8 / 5.6 * 360 / RC; move('centre', c0)
    q = n.t * 68 / 60; beat = (math.floor(q) + ease((q % 1) / .28)) * 3 * 360 / RM; turn = 360 * ease(n.new / 2.4) if n.new > 0 else 0.
    for i, (s, a, t, v, k, z) in enumerate(TR):
        mx, my = at(a, RC + RM)[:2]; x, y = at(a, HUB)[:2]
        r1 = a + 180 - 360 / RM * (.5 - (a - c0) * RC / 360) if s != 'heart' else beat + turn
        r2 = a + 180 - 360 / RD * (.5 - (a - r1) * RM / 360); move(f'mid{i}', r1, about=(mx, my)); move(f'big{i}', r2, about=(x, y))
        nd = 0. if b else ((4 * n.pulse if s == 'heart' else 0) + 9 * spring(n.new - .12 * i, 2.2, 3.) + 3. * late(n, .1)); move(f'nd{i}', nd, about=(x, y))
