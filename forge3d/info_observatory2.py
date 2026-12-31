"""OBSERVATORY: the sun court of an old observatory, straight from above on a clear morning. A tall brass needle stands on the axle of the hands; its long shadow walks over white marble and pink stone. A ring of water mirrors the sky, a small boat sails round it once a minute. The numbers are cut into the paving. When the wrist turns, the sun walks and every shadow with it."""
exec(open(os.path.join(HERE, 'info_r3kit.py'), encoding='utf8').read(), globals())
LEAN, SWING, GLOW, EXP = 9., 52., .0, .06
INK, ROOF, SUNC, SAIL = [('#211611', '#8dbcab', (1, .91, .78), '#d8432b'), ('#0f1a2c', '#c9d3dc', (.88, .94, 1.), '#e0662c'), ('#2a1c0c', '#7f9f8a', (1, .87, .68), '#b83a2a'), ('#1c1430', '#c7b0a0', (1, .85, .80), '#d8506a')][look]
FONT = 'barlow_condensed_semibold'; RW = 133.; NEEDLE = 126.
FACTS = [(0, None, 'WED 17'), (60, 'sun', '21°'), (120, 'heart', '68'), (180, 'steps', '6,432'), (240, 'battery', '78%'), (300, 'event', '12:30')]
BIRDS = []


def build():
    mb = mat('marble', '#f4efe6', .30, 0., Coat_Weight=.25, Coat_Roughness=.15); picture(mb, 'marble.png', 500); fl = mat('floor', '#f4efe6', .26, 0., Coat_Weight=.35, Coat_Roughness=.12); picture(fl, 'floor.png', 500)
    pk = mat('pink', '#e6b7a2', .68, 0.); picture(pk, 'pink.png', 500); bump(pk, image(pk, 'pink_h.png', 500, data=True).outputs[0], .010, .7); br = metal('brass', (1., .76, .38), .30); psh(br).inputs['Emission Color'].default_value = hexc('#d99a3c'); psh(br).inputs['Emission Strength'].default_value = .16; ink = mat('ink', INK, .32, 0., Coat_Weight=.5); gp = metal('brass2', (1., .74, .36), .16); dk = mat('edge', INK, .3, .6)
    part('court'); plate('floor', [disc(123.5, n=300)], -8, 8, fl, .5); lathe('curb1', [(123.5, -8), (123.5, .9), (124.2, 1.6), (127., 1.6), (127.8, .8), (127.8, -8)], mb, 360, 25)
    wt = mat('water', '#2f8fb0', .02, 0., IOR=1.33, Coat_Weight=1., Coat_Roughness=.01); picture(wt, 'water.png', 300); noise(wt, 7., 3., (1, 1, 1), .012, .35); lathe('water', [(138.8, -3.6), (127, -3.6)], wt, 300, 0)
    lathe('curb2', [(138.4, -8), (138.4, .8), (139.2, 1.6), (142., 1.6), (142.8, 2.4), (145.4, 2.4), (146, 1.8), (146, -1)], mb, 360, 25); plate('pave', [disc(250, n=300), disc(145.6, n=300)], -10, 11.2, pk, .5); lathe('line', [(192.6, .6), (192.6, 1.8), (193, 2.1), (195.6, 2.1), (196, 1.8), (196, .6)], mb, 360, 25)
    for i in range(60):
        a = i * 6
        if i % 5: plate('m', [disc(.95, *at(a, 111)[:2], n=20)], -.2, .55, ink, .1)
        else: w = 5.4 if i % 15 else 6.6; plate('m', [shift([(-w / 2, 8), (-w / 2 * .55, -8), (w / 2 * .55, -8), (w / 2, 8)], *at(a, 108.6)[:2], a)], -.2, .7, ink, .12)
    # the numbers lie in the stone, black and polished
    for a, s, t in FACTS:
        x, y = at(a, 169)[:2]; y += -1. if a == 180 else 0.
        q = lambda v: x if a % 180 == 0 else math.copysign((math.sqrt(146. ** 2 - v * v) + math.sqrt(192.6 ** 2 - v * v)) / 2, x); xs, xn = q(y + 12), q(y - 11.4 - (4 if y > 0 else -4))
        if not s: G = figure('WED', x, y + 11., 15., FONT) + figure('17', x, y - 10., 20., FONT)
        else: G = [shift(P, xs, y + 12., 0, 21) for P in SIGNS[s]] + figure(t, xn, y - 11.4, 18.2, FONT)
        plate('fact', G, .9, .62, ink, .10, 2)
    # the arcade: columns, a beam, a roof of old copper
    for R0 in (217.5, 233.):
        C = Pile(); t = np.linspace(0, 2 * np.pi, 12, endpoint=False)
        for k in range(72):
            x, y = at(k * 5 + 2.5, R0)[:2]; V = [(x + q * math.cos(u), y + q * math.sin(u), z) for q, z in ((1.7, 1), (1.7, 2.2), (1.25, 2.6), (1.1, 13.4), (1.8, 14.6)) for u in t]; C.add(V, [(i * 12 + j, i * 12 + (j + 1) % 12, (i + 1) * 12 + (j + 1) % 12, (i + 1) * 12 + j) for i in range(4) for j in range(12)])
        C.make('columns', mb, 40)
    lathe('beam', [(214.8, 14.4), (214.8, 17.6), (215.4, 18.4), (218.4, 18.4), (218.4, 17.4)], mb, 360, 25); lathe('beam2', [(231.4, 17.4), (231.4, 19.6), (235.4, 19.6), (236, 18.8), (236, 14.4), (214.8, 14.4)], mb, 360, 25); cu = mat('copper', ROOF, .5, .15, Coat_Weight=.2, Coat_Roughness=.3); noise(cu, 5., 5., dist=.004, k=.2)
    lathe('roof', [(218.2, 17.2), (224.6, 21.4), (225.4, 21.4), (231.6, 17.6)], cu, 360, 20); SE = Pile()
    for k in range(120):
        b = [shift(rr(.7, 6.4, .1, n=1), *at(k * 3, R1)[:2], k * 3) for R1 in (221.5, 228.4)]
        for q, s in zip(b, (1, -1)):
            P = np.array(q); rr_ = np.hypot(P[:, 0], P[:, 1]); z = np.where(rr_ < 225, 17.2 + (rr_ - 218.2) * .656, 21.4 - (rr_ - 225.4) * .613) + .55; m = len(P); SE.add([(*p, zz) for p, zz in zip(P, z)] + [(*p, zz - 1.) for p, zz in zip(P, z)], [(j, (j + 1) % m, m + (j + 1) % m, m + j) for j in range(m)]); SE.add([(*p, zz) for p, zz in zip(P, z)][:4], [(0, 1, 2, 3)])
    SE.make('seams', cu, 0); lathe('ridge', [(224.1, 21.), (224.1, 22.1), (224.6, 22.6), (225.4, 22.6), (225.9, 22.1), (225.9, 21.)], gp, 360, 25)
    # few people, true size
    cloth = {c: matte(c, c, .8) for c in ('#c8452f', '#f3ede0', '#27457a', '#d9a032', '#1f6a62')}; C = list(cloth.values())
    for i, (a, r_, h) in enumerate([(28, 163, 40), (31.5, 168, 210), (87, 178, 90), (208, 160, 20), (268, 166, 250), (335, 176, 130)]): person(*at(a, r_)[:2], 1.2, h, C[i % 5], 1.25)
    # the boat
    part('boat'); wd = matte('wood', '#7a4526', .5); H = [(-2.9, -6.4), (2.9, -6.4), (3.5, 0), (2.4, 5), (0, 8.6), (-2.4, 5), (-3.5, 0)]; k = route(H + H[:1], 3, 5)[:-1]; plate('hull', [k, [(p[0] * .7, p[1] * .78) for p in k]], -4.2, 3.4, wd, .4); plate('deck', [[(p[0] * .8, p[1] * .85) for p in k]], -4., 1.4, C[1], .1); tube('mast', [(0, .8, -2), (0, .8, 13)], .4, wd, 8); sl = matte('sail', SAIL, .7); u = np.linspace(0, 1, 9); mesh('sail', *strip([[(2.6 * math.sin(math.pi * q) * (1 - v * .7), 1.0 - (7.6 * (1 - v)) * q, 0 + 12.4 * v) for q in u] for v in u]), sl, 0); mesh('jib', *strip([[(1.3 * math.sin(math.pi * q) * (1 - v), 1.4 + 6.2 * (1 - v) * q, 0 + 11 * v) for q in u] for v in u]), C[1], 0)
    # doves
    wing = matte('dove', '#ffffff', .6); g = np.random.default_rng(2)
    for i in range(14):
        s = g.uniform(.9, 1.3)
        for q, e in (('l', -1), ('r', 1)): part(f'b{i}{q}'); plate('w', [[(p[0] * s, p[1] * s) for p in [(0, 2.2), (0, -1.8), (e * 3.4, -.6), (e * 6.6, -2.6), (e * 3.6, 2.6)]]], -.2, .4, wing, .05)
        part(f'b{i}b'); ball('b', (0, 0, 0), 1.25 * s, wing, (1, 3.2, .9), seg=12); BIRDS.append((g.uniform(-60, 60), g.uniform(0, .7), g.uniform(-13, 13), g.uniform(.9, 1.2), g.uniform(26, 52), g.random()))
    # hands, and the needle that stands on their axle
    part('hour'); blade('h', 84, 9.6, 4.6, 24, 5.2, 4.6, br, dk, 1.5, 1.2, .56); part('min'); blade('m', 121, 7.6, 3.8, 28, 10.6, 4.2, br, dk, 1.4, 1., .58); part('needle'); lathe('hub', [(10.6, 3), (10.6, 16.4), (9.8, 17.4), (7, 17.8), (6.4, 20)], dk, 120, 28); lathe('hub2', [(8.2, 17.6), (8.2, 19.8), (7.4, 20.8), (5, 21.4), (3.6, 24)], gp, 120, 28)
    lathe('needle', [(3.7, 23), (2.6, NEEDLE * .5), (1.7, NEEDLE - 16)], gp, 48, 28); ball('sun', (0, 0, NEEDLE - 14), 4.3, gp); lathe('tip', [(1.5, NEEDLE - 11), (0, NEEDLE)], gp, 24, 28); part('')
    sky(('#7f98bd', '#7f98bd', '#9a93a0', '#8a7fae')[look], ('#dcebfa', '#dcebfa', '#f3e6cf', '#f3d6e0')[look], .60); sun(331, 36, 4.4, SUNC, .55); lamp(331, 40, (4, 4), 3.4, SUNC, see='shine'); lamp(300, 62, (6, .6), 7., see='shine'); lamp(110, 40, (5, 2.4), 1.8, (.8, .9, 1), see='shine')


def pose(n):
    move('hour', n.hour); move('min', n.minute); a = n.second; x, y = at(a, RW)[:2]; move('boat', a + 90 + 3 * math.sin(n.t * 2.1), x, y, .3 * math.sin(n.t * 3), tip=3 + 5 * late(n, .2), toward=a)
    for i, (off, t0_, side, v, z, ph) in enumerate(BIRDS):
        k = n.new - .02 - t0_ * .7; on = n.i is not None and 0 < k < 2.9; X = -175 + off * .25 + 150 * v * k + side * k; Y = -150 + off + 118 * v * k + 10 * math.sin(k * 1.7 + ph * 6); h = z * ease(k / .8) + 3; f = math.sin((n.t * 4.2 + ph) * 2 * math.pi) * 38 * (1 if ph < .7 or k < 1.2 else .35); go = 51 + side * .3
        for q, u in (('l', 1), ('r', -1)): move(f'b{i}{q}', go, X, Y, h, tip=-f, toward=go + 90 * -u, show=on)
        move(f'b{i}b', go, X, Y, h, show=on)
