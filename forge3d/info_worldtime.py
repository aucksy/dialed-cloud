"""WORLD TIME: the earth from above the north pole in true cell enamel with gold wires. Round it six enamel windows with the facts, a ring of 24 hours (half day, half night) that turns once in a day, and 24 cities: every city reads its own hour."""
exec(open(os.path.join(HERE, 'info_b3kit.py'), encoding='utf8').read(), globals())
LEAN, SWING, GLOW, EXP = 6., 34., .12, 0.
GOLDC, NAVY, WHITE, INK, FIELD = [((1., .76, .42), '#0a1c50', '#f6f1e4', '#0d1f55', '#123a94'), ((1., .74, .50), '#5a1626', '#fbf1e2', '#4d1220', '#8a2a3c'), ((.92, .92, .92), '#15181f', '#eceef0', '#15181f', '#323a48'), ((1., .78, .46), '#231a6b', '#fff4f0', '#231a6b', '#4a3fc0')][look]
H0 = 36516 / 3600; HOME = 5.5
CITY = {12: 'AKL', 11: 'NOU', 10: 'SYD', 9: 'TYO', 8: 'SIN', 7: 'BKK', 6: 'DAC', 5: 'KHI', 4: 'DXB', 3: 'IST', 2: 'PAR', 1: 'LON', 0: 'DKR', -1: 'RAI', -2: 'FEN', -3: 'RIO', -4: 'NYC', -5: 'CHI', -6: 'DEN', -7: 'LAX', -8: 'ANC', -9: 'GMR', -10: 'HNL', -11: 'PPG'}
WINTER = {12: 'SUV', 11: 'SYD', 10: 'BNE', 2: 'JNB', 1: 'PAR', 0: 'LON', -4: 'SJU', -5: 'NYC', -6: 'CHI', -7: 'DEN', -8: 'LAX', -9: 'ANC', -11: 'AKL'}      # who stands there when CITY has no summer time (Sydney and Auckland: when they have it): so each name always reads its true hour
APART = dict(live=('words', 'night'), base=dict(w=(0, -1, 1), lean=False), turn=dict(hour=8, min=8, sec=8, here=1),      # info_parts.py: for the watch. Night and towns are made by forge/worldtime.py
             layers=dict(hours=dict(parts=('hours',), w=(0, -1, 1, 4), lean=False), home=dict(parts=('home',)), **{f's{k + 11}': dict(parts=(f's{k + 11}',)) for k in CITY}, **{f'w{k + 11}': dict(parts=(f'w{k + 11}',)) for k in WINTER}))
APARTED = 'At12' in globals()                                                          # True while info_parts.py draws
PIN = [(174.8, -36.8), (151, -33), (139.7, 35.7), (103.8, 1.4), (100.5, 13.8), (90.4, 23.8), (67, 24.9), (55.3, 25.2), (29, 41), (2.4, 48.9), (-.1, 51.5), (-17.4, 14.7), (-43.2, -22.9), (-74, 40.7), (-87.6, 41.9), (-105, 39.7), (-118, 34), (-150, 61.2), (-157.9, 21.3)]
FACTS = [(0, None, 'WED 17'), (60, 'sun', '21°'), (120, 'heart', '68'), (180, 'steps', '6,432'), (240, 'mail', '2'), (300, 'battery', '78')]


def turned(t, a, r, z, size, m, font, thick=.35, bevel=.12, flip=False):
    x, y = at(a, r)[:2]; o = text(t, x, y, z, size, m, font, thick, bevel); o.rotation_euler[2] = math.radians(-a + (180 if flip else 0)); return o


def build():
    global CITYM; au = metal('gold', GOLDC, .13); aub = brushed('goldb', GOLDC, .24, True, .12); auw = metal('wire', GOLDC, .2); wh = gloss('white', WHITE, .05); navy = gloss('navy', NAVY, .05); ink = gloss('ink', INK, .12)
    # the map
    part('map'); e = gloss('enamel', '#123a94', .03); picture(e, 'map.png', 252); h = image(e, 'hollow.png', 252, data=True); bump(e, h.outputs[0], .012, .55); plate('enamel', [disc(122, n=240)], -4, 3, e, .1)
    z = np.load(os.path.join(prep, 'wires.npz')); i = 0; V, F, k = [], [], 0
    for n_, r in zip(z['n'], z['r']):
        P = z['P'][i:i + n_]; i += n_; T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9; N = np.stack([-T[:, 1], T[:, 0]], -1); q = [(-1., -.9), (-.9, .1), (-.4, .62), (.4, .62), (.9, .1), (1., -.9)]
        V.append(np.stack([np.column_stack([P + N * a * r, np.full(n_, -1. + b * r * 1.3)]) for a, b in q], 1).reshape(-1, 3)); I, J = np.meshgrid(np.arange(n_ - 1), np.arange(5), indexing='ij'); F.append(k + np.stack([I * 6 + J, (I + 1) * 6 + J, (I + 1) * 6 + J + 1, I * 6 + J + 1], -1).reshape(-1, 4)); k += n_ * 6
    mesh('wires', np.concatenate(V), np.concatenate(F)[:, ::-1], auw, 0)
    for a, b in PIN:
        r = (90 - b) / 122 * 121
        if r < 117: ball('pin', (*at(82.5 - a, r)[:2], -.7), 1.15, au, (1, 1, .7), seg=14)
    r = (90 - 28.6) / 122 * 121; part('here'); ball('home', (*at(82.5 - 77.2, r)[:2], -.2), 2.5, gloss('ruby', '#c3122f', .03), (1, 1, .8), seg=24); lathe('set', [(3.3, -1.5), (3.3, .1), (2.8, .7), (2.3, .3)], au, 32, xy=at(82.5 - 77.2, r)[:2])
    part('night'); NM = decal('night', 'night.png', 252); psh(NM).inputs['Emission Color'].default_value = hexc('#1c4fc0'); psh(NM).inputs['Emission Strength'].default_value = .06; plate('night', [disc(121.3, n=200)], .35, .05, NM, .01)
    plate('towns', [disc(121.2, n=200)], .55, .05, decal('towns', 'towns.png', 252, k=1.7), .01)
    # the field with six windows
    part('field'); f = gloss('flinque', '#d9a94f', .1); c, s, a2, l, w1 = node(f, 'TexCoord'), node(f, 'SeparateXYZ'), node(f, 'Math', operation='ARCTAN2'), node(f, 'VectorMath', operation='LENGTH'), node(f, 'Math', operation='MULTIPLY'); link(f, c.outputs['Object'], s.inputs[0]); link(f, s.outputs[0], a2.inputs[0]); link(f, s.outputs[1], a2.inputs[1]); link(f, c.outputs['Object'], l.inputs[0]); link(f, l.outputs['Value'], w1.inputs[0]); w1.inputs[1].default_value = 26.
    sn, m1, ad, sn2 = node(f, 'Math', operation='SINE'), node(f, 'Math', operation='MULTIPLY_ADD'), node(f, 'Math', operation='ADD'), node(f, 'Math', operation='SINE'); link(f, w1.outputs[0], sn.inputs[0]); link(f, sn.outputs[0], m1.inputs[0]); m1.inputs[1].default_value = .8; m1.inputs[2].default_value = 0.; mu = node(f, 'Math', operation='MULTIPLY'); mu.inputs[1].default_value = 120.; link(f, a2.outputs[0], mu.inputs[0]); link(f, mu.outputs[0], ad.inputs[0]); link(f, m1.outputs[0], ad.inputs[1]); link(f, ad.outputs[0], sn2.inputs[0]); bump(f, sn2.outputs[0], .006, .55); psh(f).inputs['Metallic'].default_value = 1.; psh(f).inputs['Roughness'].default_value = .3
    W = lambda a, g: cell(a, 30, 129.5 - g, 170 + g, 12 - 2 * g, 9 + g); plate('field', [disc(177, n=300), disc(121.5, n=240)] + [W(a, 1.) for a in range(0, 360, 60)], -4, 5.2, f, .5)
    sea = gloss('sea', FIELD, .04); noise(sea, 5., 3., (1, 1, 1), .01, .25); iv = matte('ivory', WHITE, .4); psh(iv).inputs['Emission Color'].default_value = hexc(WHITE); psh(iv).inputs['Emission Strength'].default_value = .25
    for a, s_, t in FACTS:
        part('field'); plate('rim', [W(a, 1.6), W(a, -.6)], -4, 6.6, au, .9, 4); plate('in', [W(a, 0)], -4, 3.2, sea, .1); x, y = at(a, 149.8)[:2]; z = -.75; part('words')
        if a == 0: text(t, x, y, z, 26, iv, 'jost_600', .2, .06)
        elif a == 180: sign(s_, x - 34, y, z, 18, iv, .5, .08); text(t, x + 10, y, z, 25, iv, 'jost_600', .2, .06)
        else: sign(s_, x + (0, 0)[0], y + 12, z, 16.5, iv, .5, .08); text(t, x + (2 if '°' in t else 0), y - 8.5, z, 25.5, iv, 'jost_600', .2, .06)
    part('field')
    for a in range(30, 390, 60): P = [shift([p], *at(a, 150)[:2], a)[0] for p in [(-2.6, -20), (-3.6, 19), (0, 22), (3.6, 19), (2.6, -20), (0, -22)]]; Q = [shift([p], *at(a, 150)[:2], a)[0] for p in [(-.1, -17), (-.1, 17), (0, 17.6), (.1, 17), (.1, -17), (0, -17.6)]]; loft('mark', [(P, 0), (P, 2.6), (Q, 5.4)], au, 0., 1, 1)
    lathe('inner', [(120.6, -4), (120.6, 1.6), (121.6, 2.8), (122.6, 2.8), (123.4, 1.2)], au, 300, 25)
    lathe('minutes', [(174.4, -4), (174.4, 2.2), (175.6, 3.4), (182.4, 3.4), (183.6, 2.2), (183.6, -4)], aub, 360, 25)
    for i in range(60): ball('m', (*at(i * 6, 179)[:2], 3.5), 1.25 if i % 5 else 2.3, navy, (1, 1, .5), seg=12)
    # the ring of 24 hours: it turns
    sung = gloss('sung', '#e88a12', .06); part('hours'); D0, D1 = 6 * 15, 18 * 15; day, nig = sector(-D1, -D0, 184.4, 208.4, 120), sector(-D0, -D1 + 360, 184.4, 208.4, 120); plate('day', [day], -4, 5, wh, .3); plate('nig', [nig], -4, 5, navy, .3)
    for a in (-D0, -D1): [plate('bar', [sector(a - .22, a + .22, *q, 3)], -4, 5.6, au, .2) for q in ((184.4, 187.2), (205.2, 208.4))]
    for h in range(24):
        m = sung if h in (6, 18) else ink if 6 < h < 18 else iv; a = -h * 15      # 6 and 18 stand half on the day and half on the night: the colour of the sun can be read on both
        if h in (0, 12): x, y = at(a, 196.4)[:2]; sign('sun' if h else 'moon', x, y, 1., 20, sung if h else iv, .6, .1, a)
        else: turned(str(h), a, 196.2, 1.05, 18.5, m, 'jost_600')
        if h not in (6, 18) and 0: pass
    lathe('w', [(208.2, -4), (208.2, 1.8), (209, 2.8), (210, 2.8), (210.8, 1.8), (210.8, -4)], au, 360, 25)
    # the cities
    part('cities'); lathe('ring', [(210.6, 0), (211, 1.6), (234, 4.2), (234.4, 4)], navy, 360, 20); CITYM = []
    for q, C_ in (('s', CITY), *([('w', WINTER)] if APARTED else [])):
        for k, t in C_.items():
            a = -(k - HOME) * 15; b = (a + 180) % 360 - 180; m = mat(f'c{q}{k}', '#ffe2ad', .35, 0.); psh(m).inputs['Emission Color'].default_value = hexc('#ffd489'); CITYM.append((b % 360, m)); part(f'{q}{k + 11}'); turned(t, a, 222.4, 3.2, 21.5, m, 'jost_600', .5, .14, abs(b) > 97); part('cities')
            if q == 's': ball('p', (*at(a + 7.5, 222.6)[:2], 2.9), 1.2, auw, (1, 1, .6), seg=10)
    lathe('rim', [(233.6, 0), (233.6, 6.4), (234.6, 7.6), (236.4, 8), (237, 7), (237.8, 7), (238.4, 8.6), (240.4, 8), (242, 4), (242, -10)], au, 360, 25)
    part('home'); plate('you', [[(-6.5, 240), (6.5, 240), (0, 227)]], 4, 6, gloss('ruby2', '#c3122f', .03), 1.2, 4)
    # hands
    lac = gloss('lac', WHITE, .06)
    part('hour'); leaf('h', 112, 9.4, au, 3.4, 24, 6.5, 3.2, .5, lac); lathe('b', [(9, 6), (9, 10), (7.6, 11.2), (0, 11.2)], au, 96)
    part('min'); leaf('m', 176, 7.8, au, 3.2, 30, 11.8, 2.8, .5, lac); lathe('b', [(7.6, 11.2), (7.6, 15), (6.4, 16.2), (0, 16.2)], au, 96)
    part('sec'); tube('s', [(0, -44, 18), (0, -20, 18), (0, 204, 18)], [.8, 1., .5], au, 10); lathe('b', [(4.8, 16), (4.8, 19), (3.8, 20.4), (0, 20.8)], au, 64)
    lathe('sun', [(7, 16.6), (7, 18.4), (5.8, 19.4), (0, 19.9)], sung, 48, xy=(0, 128)); [plate('ray', [shift([(-1.7, 7.6), (1.7, 7.6), (0, 13.6)], 0, 128, a)], 17.2, 1.5, au, .3) for a in range(0, 360, 30)]
    studio(.98, 13., (1, .97, .92), 43)


def pose(n):
    move('hours', 0 if APARTED else H0 * 15 + (n.t - 36) / 240); move('night', (n.t - 36) / 240); move('hour', n.hour); move('min', n.minute); move('sec', n.second)
    for a, m in CITYM:
        k = 0.
        if n.new > -.1: d = (n.new * 200 - a); k = math.exp(-(d / 26) ** 2) * 2.6
        psh(m).inputs['Emission Strength'].default_value = .22 + k
