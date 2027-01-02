"""CAFE TABLE: a small round marble table with a brass rim, from above, under plane trees. A coffee, a croissant, and the bill: it lists the day, and the big sum on it is the time. Leaf shadows move over all; at the new minute the shadow of a sparrow hops over the sum."""
exec(open(os.path.join(HERE, 'info_w5kit.py'), encoding='utf8').read(), globals())
LEAN, SWING, GLOW, EXP = 7., 9., 0., .12
AZ, EL = 318., 50.
BX, BY, BA = -60, 2, -3.5                                                         # the bill: its middle and its turn
CUP, PLATE = (141, 56), (118, -111)
ACCENT = ('#7a3b1e', '#7a3b1e', '#7a3b1e', '#7a3b1e')[look]


def leafshape(k, g):
    """a plane leaf: five pointed lobes"""
    P = []
    for a in np.linspace(0, 360, 160, endpoint=False): d = min((abs((a - c + 180) % 360 - 180) / w, L) for c, L, w in ((0, 1., 30), (58, .86, 28), (-58, .86, 28), (118, .56, 26), (-118, .56, 26))); r = max(.30, d[1] * max(0., 1 - d[0] * .72)) * (1 + .05 * math.sin(math.radians(a) * 19)); P.append(at(a, r * k)[:2])
    return P


def croissant(x, y):
    """layered dough, rolled: seven bands, high in the middle, on a bow"""
    def f(u, v):
        s = v * 2 - 1; th = u * math.pi; band = (v * 7) % 1.; i = np.floor(v * 7); env = np.clip(1 - np.abs(s) ** 1.7, 0, 1) ** .8; lip = .80 + .26 * (1 - band) ** .55 * np.where(s < 0, 1, 1); lip = np.where(s < 0, .80 + .26 * band ** .55, .80 + .26 * (1 - band) ** .55)
        R = 2. + 16.5 * env * lip * (1 + .02 * np.sin(th * 9 + i)); a = np.radians(-98 + 196 * v); rad = 33 - 1.5 * env; c = np.stack([rad * np.sin(a), rad * np.cos(a), 11 + 4 * env], -1); e = np.stack([np.sin(a), np.cos(a), 0 * a], -1); c = c - np.array([0, 9., 0]); P = c + (e * np.cos(th)[:, None] * 1.12 + np.array([0, 0, 1.]) * np.sin(th)[:, None] * .92) * R[:, None]
        k = np.where(s < 0, band, 1 - band); up = np.clip(np.sin(th), 0, 1); fine = .5 + .5 * np.sin(th * 23 + 3 * np.sin(v * 40) + i * 2); dark, gold, pale = rgb('#5e2a0c'), rgb('#b3691f'), rgb('#e3b063'); m = np.clip(.15 + .95 * k ** .8 * (.45 + .55 * up) - .18 * fine * (1 - k), 0, 1)[:, None]; C = np.where(m < .5, pale + (gold - pale) * m * 2, gold + (dark - gold) * (m * 2 - 1)); return P, C
    o = sheet('croissant', f, 140, 360, painted('crust', .38, 0, 0, .35, grain_=30)); return o


def build():
    top = mat('marble', '#ffffff', .16, 0., Coat_Weight=.5, Coat_Roughness=.05); photo_ = picture(top, 'marble.png', 480); plate('table', [disc(229, n=360)], -14, 14, top, 1.); brass = brushed('brass', (.98, .72, .34), .14, True, .07); lathe('rim', [(228.6, -14), (228.6, .6)] + [(234.6 - 6. * math.cos(t), .6 + 4.6 * math.sin(t)) for t in np.linspace(.15, 2.99, 14)] + [(242, -14)], brass, 360); lathe('dark', [(228, .1), (229, .1)], matte('gap', '#3a2a18'), 360)
    plate('street', [rr(900, 900, 2)], -400, 2, matte('street', '#8d8880', .9), .1)
    # the bill
    part('bill'); W, top_, low = 226, 186, -186; wv = wave(8, 5, 1, 4)
    def f(u, v):
        x, y = BX + u * W / 2, BY + low + (top_ - low) * v; yy = y - BY; z = .8 + 26 * np.clip((yy - 158) / 30, 0, 1) ** 2 + 15 * np.clip((-154 - yy) / 32, 0, 1) ** 2 + .5 * np.abs(u) ** 6; zig = np.where(v < .004, 2.6 * np.abs((u * 30) % 1 - .5) * 2, 0); return np.stack([x, y + zig - 10 * np.clip((yy - 158) / 30, 0, 1) ** 3, z], -1), np.broadcast_to(rgb('#fbf8f0'), (len(u), 3))
    sheet('paper', f, 241, 260, painted('paper', .72, .12, 0., grain_=34)); ink = matte('ink', '#1d1b22', .6); red = matte('red', ACCENT, .6); Z = 1.1; w = lambda t, x, y, h, font='ibm_plex_mono_semibold', m=ink, al='CENTER', **k: put(t, BX + x, BY + y, h, Z, m, font, .1, .02, 0, al, **k)
    w('CAFÉ', 0, 145, 19, 'jost_600', red, gap=1.35); w('WED 17 JUN', 0, 117, 16.5); B = 'oswald_500'
    for s, x in (('1', -88), ('0', -46), (':', -6), ('0', 32)): w(s, x, 54, 92, B, wide=.94)
    for v in '89': part('bill_' + v); w(v, 81, 54, 92, B, wide=.94)
    part('bill'); dash = lambda y: [plate('dash', [rr(7, 1.3, .3, BX + x, BY + y)], Z - .1, .25, ink, .05) for x in np.arange(-97, 98, 11.4)]; dash(-7); R = [('Steps', '6,432'), ('Heart', '68'), ('Battery', '78%'), ('Sun', '21°'), ('Rain', '10%'), ('Lunch', '12:30')]
    for i, (a, b) in enumerate(R): y = -25 - 23.2 * i; w(a, -101, y, 16.3, al='LEFT'); w(b, 101, y, 16.3, al='RIGHT')
    part('')
    # the cup on its saucer
    had = set(col.objects)
    china = gloss('china', '#f7f4ee', .04); line_ = gloss('line', '#7a4a2a', .1); x, y = CUP; lathe('saucer', [(0, 2), (30, 2), (33, 3.4), (50, 6.5), (63, 11), (65.5, 12), (66, 12.8), (65, 13.4), (62, 13), (48, 8.6), (31, 5.4), (27, 5), (0, 5)], china, 240, 50, CUP); lathe('ring', [(60.5, 12.5), (62.3, 13.15)], line_, 240, 0, CUP)
    lathe('cup', [(20, 5), (21, 8), (30, 15), (38, 27), (42.5, 42), (43.4, 45), (42.8, 46.2), (41.4, 46), (40.4, 44), (38.6, 38), (33, 22), (0, 14)], china, 240, 50, CUP); H = line([(x + 32, y - 20, 40, 4.5), (x + 48, y - 30, 42, 4.2), (x + 60, y - 42, 36, 4.2), (x + 52, y - 46, 26, 4.2), (x + 32, y - 24, 20, 4.5)], 40); tube('handle', H[:, :3], H[:, 3], china, 20)
    part('coffee'); cof = mat('coffee', '#a0622c', .16, 0., Coat_Weight=.6, Coat_Roughness=.03); picture(cof, 'crema.png', 80, None, x, y); lathe('coffee', [(0, 37.2), (38.8, 37.2), (39.6, 37.7)], cof, 160, 0, CUP); part('')
    steel = metal('silver', (.88, .62, .30), .16); q = line([(x - 54, y + 30, 15, 2.1), (x - 40, y - 6, 15, 1.9), (x - 24, y - 50, 15.5, 2.6)], 40); q = np.array(q); o = tube('spoon', q[:, :3], 1.9, steel, 14)
    def bowl(u, v): a = u * math.pi; r = v; c = np.array([x - 19, y - 61.]); d = unit(np.array([16., -44.])); s = np.array([d[1], -d[0]]); X = r * np.cos(a) * 15; Y = r * np.sin(a) * 9.6; return np.column_stack([c + X[:, None] * d + Y[:, None] * s, 17.5 - 5.5 * (1 - r ** 2)]), np.ones((len(u), 3))
    o = sheet('spoonbowl', bowl, 60, 14, steel)
    for o in set(col.objects) - had: bpy.context.view_layer.update(); o.matrix_world = Matrix.Translation(Vector((*CUP, 0)) * U) @ Matrix.Scale(1.14, 4) @ Matrix.Translation(-Vector((*CUP, 0)) * U) @ o.matrix_world
    # the croissant on its plate
    px_, py = PLATE; lathe('plate', [(0, 2), (34, 2), (38, 4), (54, 8), (55.5, 9), (55, 9.8), (53, 9.6), (38, 6), (34, 5), (0, 5)], china, 240, 50, PLATE); lathe('ring2', [(50.3, 9.2), (52, 9.65)], line_, 240, 0, PLATE); part('bread'); croissant(0, 0); part(''); g = np.random.default_rng(4); crumb = matte('crumb', '#c98a3e', .8)
    for _ in range(26): a, r = g.uniform(100, 260), g.uniform(12, 44); p = at(a, r, 6.2); ball('crumb', (px_ + p[0], py + p[1], p[2]), g.uniform(.5, 1.5), crumb, (1, g.uniform(.5, 1), .6), None, 8)
    for _ in range(5): ball('crumb', (g.uniform(40, 80), g.uniform(-175, -150), .5), g.uniform(.5, 1.1), crumb, (1, .7, .6), None, 8)
    # plane leaves between the sun and the table: only their shadows are seen
    dark = matte('shade', '#000000'); g = np.random.default_rng(21); Zl = 520.
    for i, (sx, sy, a, n) in enumerate(((-250, 190, 120, 9), (40, 262, 165, 8), (262, 130, 235, 8), (262, -60, 275, 7), (-250, -120, 70, 8), (120, -262, 345, 6))):
        part(f'twig{i}'); hx, hy = high(sx, sy, Zl, AZ, EL); d = np.array(at(a, 1)[:2]); s = np.array([d[1], -d[0]])
        unseen(tube('stem', [(hx, hy, Zl), (hx + d[0] * 60, hy + d[1] * 60, Zl), (hx + d[0] * 120 + s[0] * 12, hy + d[1] * 120 + s[1] * 12, Zl)], 1.6, dark, 6))
        for k in range(n): t = 14 + 118 * k / n; side = -1 if k % 2 else 1; r = g.uniform(24, 37); c = np.array([hx, hy]) + d * t + s * side * (r * .8 + g.uniform(-4, 6)); unseen(plate('leaf', [shift(leafshape(r, g), c[0], c[1], a + side * g.uniform(25, 70))], Zl + k * 2, .6, dark, .1))
    # the sparrow: only its shadow
    part('bird'); zb = 130.; B = [(-22, 1), (-17, 7), (-8, 11), (2, 12), (9, 15), (15, 18.5), (21, 18), (24.5, 14.5), (30, 13.4), (25, 11), (23.5, 6), (19, -1), (12, -7), (2, -10), (-8, -8), (-16, -4), (-24, -7), (-46, -14), (-48, -8), (-34, -2)]; Q = line([(a * 1.5, b * 1.5, 0) for a, b in B + B[:1]], 90)[:, :2]; unseen(plate('bird', [[tuple(p) for p in Q]], zb, .5, dark, .1)); [unseen(tube('leg', [(a, -13, zb), (a + 4, -26, zb), (a + 11, -27, zb)], 1.1, dark, 6)) for a in (2, 9)]
    part(''); sun(AZ, EL, 4.7, (1, .93, .80), .75); sky('#a7a9a6', '#eaf1f8', .62); lamp(320, 62, (5, 3), 2.2, (1, .97, .92), see='shine'); lamp(120, 50, (6, 4), .8, (.85, .93, 1), see='shine')


def pose(n):
    w = n.w
    for p in ('bill', 'bill_8', 'bill_9'): k = ease((n.new + .05) / .1); move(p, BA + 1.1 * late(n, .18), x=1.5 * late(n, .1), about=(BX, BY - 40, 0), show=p == 'bill' or (k > .5) == (p[-1] == '9'))
    move('coffee', 0, about=(*CUP, 37.2), tip=5.5 * abs(late(n, .1)) , toward=270 if late(n, .1) > 0 else 90); move('bread', 152 + 2 * late(n, .15), x=PLATE[0], y=PLATE[1], z=0)
    v = sunway(AZ, EL); r = math.radians(-SWING * w); c, s = math.cos(r), math.sin(r)
    for i in range(6): hx, hy = high(*((-250, 190), (40, 262), (262, 130), (262, -60), (-250, -120), (120, -262))[i], 520., AZ, EL); move(f'twig{i}', SWING * w, x=3 * math.sin(n.t * .8 + i) + 14 * late(n, .05 + .04 * i), y=2.5 * math.sin(n.t * 1.1 + 2 * i))
    # the bird comes in hops, its shadow covers the last figure at the new minute, and off it goes
    q = n.new; zb = 130.; T_ = [(-1.5, 300, 120), (-1.15, 120, -10), (-.75, 120, -10), (-.45, 20, 54), (.35, 20, 54), (.75, -100, 130), (1.15, -320, 260)]; show = T_[0][0] < q < T_[-1][0]; X, Y, J = 400, 400, 0
    if show:
        for (t0_, x0, y0), (t1, x1, y1) in zip(T_, T_[1:]):
            if t0_ <= q <= t1: u = (q - t0_) / (t1 - t0_); u = u if x1 == x0 else ease(u); X, Y = mix(x0, x1, u), mix(y0, y1, u); J = math.sin(math.pi * u) * (x0 != x1)
    hx, hy = high(0, 0, zb, AZ, EL); hx, hy = hx * c - hy * s, hx * s + hy * c; move('bird', -6, x=X + hx + 14 * J, y=Y + hy + 20 * J, k=(-1, 1, 1), show=show)
