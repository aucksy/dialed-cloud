"""OBSERVATORY: a sun observatory from above in the morning. A great marble bowl is cut into a court of pink sandstone; the low sun fills it with a true, moving shadow. Eight marble slabs carry the facts. Trees, small domes, water, tiny people; one of them walks round the bowl once in a minute: the seconds."""
exec(open(os.path.join(HERE, 'info_b3kit.py'), encoding='utf8').read(), globals())
LEAN, SWING, GLOW, EXP = 8., 46., .0, 0.
BRONZE, INKC, TREE, WATER, SUNC = [((.30, .20, .12), '#1d1512', '#4d7a3a', '#1f8f97', (1, .90, .76)), ((.16, .20, .30), '#10182a', '#3f6f63', '#2a6fae', (.82, .90, 1.)), ((.28, .18, .10), '#221a10', '#7a8a3a', '#2f9a8a', (1, .86, .66)), ((.28, .20, .30), '#191426', '#5a7a5a', '#3a6fb0', (1, .80, .78))][look]
RB, DEEP = 110., 54.
FACTS = [(0, 186, None, 'WED 17'), (137, 134, 'sun', '21°'), (190, 0, 'battery', '78%'), (137, -134, 'heart', '68'), (0, -186, 'steps', '6,432'), (-137, -134, 'mail', '2'), (-190, 0, 'event', '12:30'), (-137, 134, 'drop', '10%')]
WALK = []


def tree(x, y, r, m, seed):
    g = np.random.default_rng(seed); V, F, k = [], [], 0
    for i in range(46):
        a, q = g.random() * 6.283, math.sqrt(g.random()) * .78; s = r * g.uniform(.20, .34); c = (x + r * q * math.cos(a), y + r * q * math.sin(a), 5 + r * (1.35 - q * q * .8) + g.normal() * .6); n = 10; u, v = np.meshgrid(np.linspace(0, 2 * np.pi, n, endpoint=False), np.linspace(0, np.pi, 7)); V.append(np.stack([np.sin(v) * np.cos(u), np.sin(v) * np.sin(u), np.cos(v)], -1).reshape(-1, 3) * s + c); a_, b_ = np.meshgrid(np.arange(6), np.arange(n), indexing='ij'); b2 = (b_ + 1) % n; F.append(k + np.stack([a_ * n + b_, (a_ + 1) * n + b_, (a_ + 1) * n + b2, a_ * n + b2], -1).reshape(-1, 4)); k += 7 * n
    mesh('tree', np.concatenate(V), np.concatenate(F), m, 0); tube('trunk', [(x, y, 0), (x, y, 10)], 1., matte('trunk', '#4a3222'), 8)


def dome(x, y, mb, st):
    """an open pavilion: a round step, eight columns, a white dome with a small gold point"""
    lathe('step', [(12.5, 0), (12.5, 1.6), (11.2, 1.6), (11.2, 3), (0, 3)], st, 64, 25, (x, y))
    for i in range(8): p = at(i * 45 + 22.5, 9)[:2]; tube('col', [(x + p[0], y + p[1], 3), (x + p[0], y + p[1], 13)], .8, mb, 8)
    lathe('dome', [(10.2, 12.6), (11.2, 13), (11.2, 14.4), (9.2, 14.8)] + [(9.2 * math.cos(t), 14.8 + 8.6 * math.sin(t)) for t in np.linspace(0, 1.5, 12)] + [(.5, 23.6), (.9, 24.6), (.3, 26), (0, 27.4)], mb, 64, 25, (x, y))


def build():
    global BIRDS; mb = mat('marble', '#f1ece2', .34, 0.); picture(mb, 'marble.png', 484); bw = mat('bowl', '#f1ece2', .30, 0.); picture(bw, 'bowl.png', 484); bump(bw, image(bw, 'bowl_h.png', 484, data=True).outputs[0], .006, .5)
    st = mat('stone', '#c98268', .75, 0.); picture(st, 'pave.png', 484); bump(st, image(st, 'pave_h.png', 484, data=True).outputs[0], .008, .6); pk = grain(matte('pink', ('#cf8f74', '#98a3af', '#cdb283', '#7a7484')[look], .75), 60, .2); ink = matte('ink', INKC, .55); br = metal('bronze', BRONZE, .30); brass = metal('brass', (.95, .70, .34), .2)
    part('court'); plate('pave', [disc(330, n=240), disc(135.5, n=300)], -12, 12, st, .8, 3)
    R = (RB * RB + DEEP * DEEP) / (2 * DEEP); t1 = math.asin(RB / R); lathe('bowl', [(RB + 1.2, -.4), (RB + .6, -.5)] + [(R * math.sin(t), -DEEP + R - R * math.cos(t) - .6) for t in np.linspace(t1, 0, 60)], bw, 360, 0)
    lathe('rim', [(130, -9), (130, .8), (129.2, 1.6), (111.4, 1.6), (110.6, .9), (110.5, -2)], mb, 360, 25)
    wt = mat('water', WATER, .04, 0., Coat_Weight=1., Coat_Roughness=.02); noise(wt, 9., 3., (1, 1, 1), .006, .5); lathe('canal', [(136, -3.4), (129.5, -3.4)], wt, 240, 0); lathe('bank', [(135.4, -6), (135.4, .9), (136.2, 1.5), (138.6, 1.5), (139.4, .8), (139.4, -.4)], mb, 360, 25)
    for i in range(60):
        a = i * 6
        if i % 5: plate('m', [shift(rr(1.2, 7, .3), *at(a, 123.5)[:2], a)], 1.5, .25, ink, .05)
        else: plate('m', [shift(rr(4.6, 13, .5), *at(a, 120.4)[:2], a)], 1.5, .35, ink, .08)
    # stairs down into the bowl
    for k in range(15):
        y = -(RB - 1.5) + k * 4.6; z = -DEEP + R - math.sqrt(R * R - y * y); w = 8.; plate('stair', [rr(2 * w, 4.7, .2, 0, y)], z - 5, 6.6, mb, .25, 1)
    # the slabs
    for x, y, s, t in FACTS:
        w, h = (88, 50) if x and y else (92, 50) if not x else (82, 56); plate('kerb', [rr(w + 7, h + 7, 5, x, y)], 0, 1.5, pk, .6); plate('slab', [rr(w, h, 3, x, y)], .5, 3.9, mb, .9, 3); z = 4.4
        if s is None: text(t, x, y, z, 27, ink, 'cinzel_600', .12, .02)
        elif len(t) > 4: sign(s, x - 31, y, z, 19, ink, .2, .03); text(t, x + 10, y, z, 27 if s == 'steps' else 25, ink, 'jost_600', .12, .02)
        elif s == 'event': pass
        else: sign(s, x - (22 if len(t) > 2 else 17), y, z, 23, ink, .2, .03); text(t, x + (13 if len(t) > 2 else 14), y, z, 32, ink, 'jost_600', .12, .02)
    gm = [grain(matte(f'leaf{i}', c, .8), 40, .5, .02) for i, c in enumerate((TREE, ('#5f8a3e', '#4f8074', '#8a9640', '#6a8a66')[look], ('#3e6a35', '#35605a', '#6a7a34', '#4c6c50')[look]))]
    for i, a in enumerate((22.5, 157.5, 202.5, 337.5)):
        x, y = at(a, 208)[:2]; tree(x, y, 11.5, gm[i % 3], i); lathe('bed', [(8, 0), (8, 1.4), (7, 1.6), (6.4, .8), (0, .8)], mb, 48, 25, (x, y)); x, y = at(a + (6 if a in (22.5, 202.5) else -6), 226)[:2]; tree(x, y, 8, gm[(i + 1) % 3], i + 9)
    for a in (67.5, 112.5, 247.5, 292.5): dome(*at(a, 212)[:2], mb, pk)
    cloth = {c: matte(c, c, .8) for c in ('#e8842a', '#f3ede0', '#c2203a', '#2f3f8f', '#d8b23a', '#1f7a6a', '#b0447a')}; C = list(cloth.values()); g = np.random.default_rng(2)
    for i, (a, r, z) in enumerate([(31, 158, 0), (34, 163, 0), (62, 178, 0), (70, 165, 0), (118, 171, 0), (150, 160, 0), (153, 166, 0), (147, 167, 0), (206, 166, 0), (236, 171, 0), (240, 167, 0), (288, 168, 0), (331, 160, 0), (327, 164, 0), (17, 120, 1.6), (163, 119, 1.6), (257, 121, 1.6), (260, 121, 1.6), (322, 119, 1.6)]): person(*at(a, r)[:2], z, g.random() * 360, C[i % 7], 1.05)
    part('walker'); person(0, 0, 0, 90, cloth['#c2203a'], 1.5); lathe('hat', [(2.4, 13.4), (1.6, 14.2), (1.2, 15.6), (0, 16)], cloth['#e8842a'], 24, 25)
    # doves
    wing = matte('dove', '#ffffff', .6); BIRDS = []
    for i in range(16):
        s = g.uniform(.85, 1.25)
        for q in (0, 1): part(f'b{i}{"lr"[q]}'); u = (-1, 1)[q]; mesh('w', np.array([(0, 2.2, 0), (0, -1.8, 0), (u * 3.4, -.6, 0), (u * 6.6, -2.6, 0), (u * 3.6, 2.6, 0)]) * s, [(0, 1, 2, 4), (4, 2, 3, 3)], wing, 0) if 0 else plate('w', [[(p[0] * s, p[1] * s) for p in [(0, 2.2), (0, -1.8), (u * 3.4, -.6), (u * 6.6, -2.6), (u * 3.6, 2.6)]]], -.2, .4, wing, .05)
        part(f'b{i}b'); ball('b', (0, 0, 0), 1.25 * s, wing, (1, 3.2, .9), seg=12); BIRDS.append((g.uniform(-60, 60), g.uniform(0, .75), g.uniform(-13, 13), g.uniform(.9, 1.2), g.uniform(26, 52), g.random()))
    # hands
    part('hour'); leaf('h', 80, 9.6, br, 3.6, 24, 5.5, 3.4, .5, brass); lathe('b', [(9.6, 5), (9.6, 9.6), (8.4, 10.6), (0, 10.6)], br, 96)
    part('min'); leaf('m', 125, 7.6, br, 3.4, 30, 10.8, 2.9, .5, brass); lathe('b', [(7.6, 10.6), (7.6, 14.6), (6.6, 15.6), (0, 15.6)], brass, 96)
    part(''); sky(('#7f93b5', '#6d86ad', '#9a93a0', '#8a7fae')[look], ('#cfe0f5', '#cfe0f5', '#f3e6cf', '#f3d6e0')[look], .62); sun(62, 33, 4.3, SUNC, .7)


def pose(n):
    a = n.second; x, y = at(a, 122)[:2]; move('walker', a, x, y, 1.6 + .45 * abs(math.sin(n.t * math.pi * 2))); move('hour', n.hour); move('min', n.minute)
    for i, (off, t0_, side, v, z, ph) in enumerate(BIRDS):
        k = n.new - .02 - t0_ * .7; on = 0 < k < 2.9; X = -175 + off * .25 + 150 * v * k + side * k; Y = -150 + off + 118 * v * k + 10 * math.sin(k * 1.7 + ph * 6); h = z * ease(k / .8) + 3; f = math.sin((n.t * 4.2 + ph) * 2 * math.pi) * 38 * (1 if ph < .7 or k < 1.2 else .35); go = 51 + side * .3
        for q, u in (('l', 1), ('r', -1)): move(f'b{i}{q}', go, X, Y, h, tip=-f * 1., toward=90 * -u, show=on)
        move(f'b{i}b', go, X, Y, h, show=on)
