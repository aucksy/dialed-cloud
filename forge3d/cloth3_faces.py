"""cloth3_faces.py: eight cloth faces (30 Dec 2026). cloth3.py reads this file, so all its tools are here."""


def selvedge():
    """raw indigo denim with a turned-up cuff, the white selvedge with its red thread, twelve copper rivets"""
    n = 120; j, i = IJ(n, n); W = Weave((i - j) % 4 != 0, np.zeros(n, int), np.ones(n, int), ['#17264d', '#8f9aad'], 4.1, 12, 3, slub=.34, mel=.30, thin=.24, wob=.14, twist=.18, ply=1.1)
    mid = 246.; dx = np.abs((np.arange(n) + .5) * 4.1 - mid); T = np.where(np.broadcast_to(dx < 25, (n, n)), (i + j) % 2 == 0, (i - j) % 4 == 0); warp = np.where(dx < 25, 2, 0); warp[(dx > 10.5) & (dx < 14.5)] = 3; Wi = Weave(T, warp, np.ones(n, int), ['#22376b', '#d6d5cc', '#f2efe6', '#c3202b'], 4.1, 12, 5, slub=.24, mel=.18, thin=.2, wob=.12)
    top = -60; hem = lambda x: top + 1.2 * np.sin(x / 47.) ; path = [(x, hem(x) - 15) for x in np.linspace(-240, 240, 60)]
    R = [at(k * 30, 207)[:2] for k in range(12)]; m1, m2 = woolmat('den', W, .82, .25), woolmat('in', Wi, .85, .25)
    A = Cloth('denim', W, m1, None, lambda X, Y: 1.6 * np.sin(X / 61 + Y / 90) - 5 * np.exp(-np.clip(Y - top, 0, 99) / 10), amp=1.5, pits=[(*p, 13, 2.2) for p in R if p[1] > top])
    lie = lambda X, Y: (lambda e: 7.5 + 2.6 * np.exp(-((e - 7.5) / 6.5) ** 2) + 1.5 * np.sin((X + e * 1.5) / 4.6) * np.exp(-((e - 9) / 8.5) ** 2) - 1.2 * np.exp(-((e - 19) / 2.2) ** 2) - 3.2 * np.exp(-(X / 1.8) ** 2) + 1.3 * np.exp(-((np.abs(X) - 13) / 10) ** 2))(hem(X) - Y)
    B = Cloth('cuff', Wi, m2, lambda X, Y: np.minimum(hem(X) - Y, 243 - np.hypot(X, Y)), lie, (6, 9), 1.5, shift=(mid, 0), pits=[(*p, 13, 2.2) for p in R if p[1] < top] + pits(path, 10, .1, 2, 2.6, .8), box=(-244, -244, 244, top + 6))
    chainstitch(B, path, yarnmat('or', '#e8861d', .5, .3), 10.5, 2.5, 1.25); fuzz(A, 9000, (3, 8), .07, lift=(.05, .3), k=1.5); fuzz(B, 6000, (3, 8), .07, lift=(.05, .3), k=1.1)
    cu, cud = mat('cu', (.96, .50, .30), .17, 1.), mat('cud', (.80, .36, .20), .30, 1.)
    for k, p in enumerate(R):
        q = 1.18 if k % 3 == 0 else .92; z = float((A if p[1] > top else B).at(*p)) + 3.6; P = [(0, 4.9), (2.2, 4.8), (3.2, 4.2), (3.5, 3.2), (3.6, 2.2), (5.2, 2.0), (6.6, 2.8), (8.6, 3.9), (10.3, 3.2), (11.2, 1.2), (11.4, -3)]; lathe('rivet', [(a * q, z + b * q) for a, b in P], cu, 72, 25, xy=p); lathe('ring', [(a * q, z + b * q) for a, b in ((3.6, 2.35), (5.2, 2.15), (6.2, 2.7))], cud, 48, 0, xy=p)
    le = leather('tan', '#a4622c'); L = Cloth('patch', None, le, rbox(84, 34, 4, 0, 84), lambda X, Y: 4.2 + .3 * np.sin(X / 9), (2.5, 3), 0, box=(-44, 65, 44, 103), step=.4); q = rr(77, 27, 2.5, 0, 84); stitches(L, q + q[:1], yarnmat('or2', '#f0e3c8'), 4.6, 2.2, .62, .5); text('WED 17', 0, 83.7, 4.1, 17.5, mat('burn', '#2a1206', .6), 'jost_600', .3, .1)
    G = mat('hand', (.97, .60, .40), .10, 1.); needle(HA, LANCE(128, 8.2), 15, G, 3.4); needle(MA, LANCE(190, 6.6), 21, G, 3.); C = mat('cream', '#fff3dc', .3); needle(HA, [(34, .4), (38, 2.6), (104, 3.0), (109, .4)], 18.0, C, .5, .2); needle(MA, [(34, .4), (38, 2.1), (164, 2.5), (169, .4)], 23.5, C, .5, .2); needle(SA, [(-46, 1.5), (-20, 1.1), (0, .9), (196, .45)], 26, G, .6, .8); cap(G, 26, 7); rim(mat('rim', (.93, .52, .34), .15, 1.), top=16); daylight(16, 28)


def camel():
    global EXP; EXP = .35
    """a camel overcoat, crossed over, with horn buttons and a white roll neck"""
    n = 130; W = Weave(twill(n, n), np.zeros(n, int), np.ones(n, int), ['#d2a878', '#d8b083'], 3.8, 10, 5, slub=.05, mel=.22, twist=.04, soft=.9); K = 48; j, i = IJ(K, K); Kn = Weave((i % 4) < 2, np.zeros(K, int), np.ones(K, int), ['#fffaf0', '#f6efe0'], 5.4, 12, 6, twist=.2, ply=1.5, slub=.08)
    m, kn = woolmat('camel', W, .9, .55), woolmat('knit', Kn, .85, .4)
    roll = lambda s: [(s * -78, -244), (s * -78, -40), (s * -76, -14), (s * -66, 8)]                  # the front edge
    neck = curve([(-66, 8), (-36, 64), (2, 124), (40, 184), (76, 250)], 12); lap = curve([(-66, 8), (-22, 34), (38, 66), (98, 104), (150, 140), (184, 170)], 12)
    P1 = np.vstack([neck, [(250, 250), (250, -250), (-78, -250)], roll(1)[1:]]); L1 = np.vstack([lap, curve([(184, 170), (168, 176), (124, 172)], 6), [(136, 214), (150, 252), (76, 252)], neck[::-1]]); mir = lambda P: np.asarray(P)[::-1] * (-1, 1)
    F = Cloth('knit', Kn, kn, disc(243), lambda X, Y: -14 + 9 * np.sqrt(np.clip(1 - (X / 95) ** 2, 0, 1)) + 1.2 * np.cos(2 * pi * X / 21.6) * 1.4, amp=1.6, box=(-120, 60, 120, 244)); soft_ = lambda X, Y: 1.3 * np.sin(X / 70 + 1) * np.cos(Y / 80)
    swell = lambda P, k, h: lambda X, Y: h * np.exp(-far(X, Y, P, False)[0] / k)
    low_ = lambda X, Y: 9 * np.clip((np.hypot(X, Y) - 200) / 36, 0, 1) ** 1.5
    A = Cloth('under', W, m, lambda X, Y: np.minimum(poly(mir(P1))(X, Y), 243 - np.hypot(X, Y)), lambda X, Y: soft_(X, Y), (4, 5), .9, turn=-8)
    B = Cloth('lapelL', W, m, lambda X, Y: np.minimum(poly(mir(L1))(X, Y), 243 - np.hypot(X, Y)), lambda X, Y: 10 + swell(neck * (-1, 1), 14, 6)(X, Y) - low_(X, Y), (5, 7), .9, turn=38)
    D = Cloth('over', W, m, lambda X, Y: np.minimum(poly(P1)(X, Y), 243 - np.hypot(X, Y)), lambda X, Y: 13 + soft_(X, Y), (5, 9), .9, turn=8, pits=[(x, y, 17, 2.6) for x in (-50, 50) for y in (-66, -140)])
    E = Cloth('lapelR', W, m, lambda X, Y: np.minimum(poly(L1)(X, Y), 243 - np.hypot(X, Y)), lambda X, Y: 26 + swell(neck, 14, 7)(X, Y) - 1.8 * low_(X, Y), (5, 11), .9, turn=-38)
    for S, w, c in ((A, -1.75, 60000), (B, -1.1, 60000), (D, -1.45, 170000), (E, -2.1, 70000)): fuzz(S, int(c * 2.6), (3.5, 7.5), .12, lambda x, y, w=w: w + .35 * np.sin(x / 40) * np.cos(y / 33), .35, (.02, .22), .10, k=1.35, seed=int(c % 97) + int(w * 9 + 50))
    ho, th = horn('horn', '#22110a', '#7a4a22', 2.6), yarnmat('th', '#b98a55')
    for x in (-50, 50):
        for y in (-66, -140): button(x, y, 13.5, 22, ho, th)
    pk = yarnmat('pk', '#a87c4e', .7); inn = lambda P, d, S: (lambda P: P[(np.abs(P[:, 0]) < 236) & (np.hypot(P[:, 0], P[:, 1]) < 236)])(np.array([p + d * np.array([-t[1], t[0]]) for p, t in zip(*walk(P, 3))])); stitches(E, inn(lap, 5.5, E), pk, 4, 3.6, .6, .5); stitches(B, inn(lap, 5.5, B) * (-1, 1), pk, 4, 3.6, .6, .5); stitches(D, [(-72, -14), (-72, -232)], pk, 4, 3.6, .6, .5)
    G, Dk = mat('gold', GOLD, .12, 1.), mat('dark', '#1c0f08', .12, 0., Coat_Weight=1., Coat_Roughness=.03); bars(G, 200, 226, 6.5, 26, 3.4, skip=(3,)); 
    for a, L, w, z in ((HA, 126, 9.5, 36), (MA, 190, 7.6, 41)): needle(a, DAUPHINE(L, w), z, G, 2.4); needle(a, DAUPHINE(L - 12, w * .66, 15), z + 1.1, Dk, 2.4, .1)
    cap(G, 44, 6.5); date(182, 0, 18, G, mat('pl', '#24130a', .3), mat('ink', '#f6e6c6', .4), w=56, h=23, size=13.5); rim(horn('rimh', '#1d0e06', '#7a4a20', 1.6), 232, top=32); daylight(15, 30)


def corduroy():
    global EXP; EXP = .22
    """a cap from above: six wedges of corduroy that meet under a covered button"""
    n = 60; W = Weave(plain(n, n), np.zeros(n, int), np.ones(n, int), ['#7c1526', '#8c1a2c'], 8., 10, 5, slub=.10, mel=.3, twist=0., soft=.85); m = woolmat('cord', W, .8, .8, spec=.15); p = 12.6
    def loc(X, Y): a = (np.degrees(np.arctan2(X, Y)) + 30) % 360; k = np.floor(a / 60); b = np.radians(k * 60); return X * np.sin(b) + Y * np.cos(b), X * np.cos(b) - Y * np.sin(b), k
    def lie(X, Y): t, s, k = loc(X, Y); R = np.hypot(X, Y); seam = np.abs(t * .5 - np.abs(s) * .8660254); return 5.2 * np.abs(np.cos(pi * s / p)) ** .55 * np.clip(seam / 3.5, 0, 1) ** .5 + 9 * (1 - np.exp(-seam / 13)) - 4.5 * np.exp(-(seam / 1.6) ** 2) + 16 * (1 - (R / 250) ** 2.6)
    S = Cloth('cord', W, m, None, lie, amp=.5, uv=lambda X, Y: loc(X, Y)[:2]); way = lambda x, y: np.arctan2(y, x) * 0 + pi / 2 - loc(x, y)[2] * pi / 3; valley = lambda x, y: np.abs(np.cos(pi * loc(x, y)[1] / p)) > .30
    fuzz(S, 330000, (2.5, 5), .15, way, .55, (.35, 1.), .1, k=1.55, keep=valley); G, th = mat('brass', (.95, .70, .33), .13, 1.), yarnmat('th', '#e9b765', .4)
    bars(G, 170, 212, 7.6, 24.5, 4., thread=th); 
    for a, L, w, z in ((HA, 122, 9., 38), (MA, 184, 7.4, 43)): needle(a, LANCE(L, w), z, G, 3.2); needle(a, [(36, .4), (41, w * .36), (L - 26, w * .4), (L - 20, .4)], z + 2.7, mat('cream', '#fff0d6', .3), .5, .2)
    needle(SA, [(-40, 1.3), (0, .9), (188, .45)], 48, G, .6, .8); lathe('cup', [(17.6, 30), (17.6, 49), (18.4, 50.6), (19.6, 50.4), (20.4, 48), (20.4, 30)], G, 160)
    n = 40; Wb = Weave(plain(n, n), np.zeros(n, int), np.ones(n, int), ['#7c1526', '#8c1a2c'], 1.6, 12, 9); b = Cloth('knob', Wb, woolmat('k', Wb, .8, .6), disc(18), lambda X, Y: 50 + 5 * np.sqrt(np.clip(1 - (X ** 2 + Y ** 2) / 420, 0, 1)), (3, 2), .5, box=(-19, -19, 19, 19), step=.3)
    date(0, -112, 30, G, mat('pl', '#210509', .3), mat('ink', '#ffe6bd', .4), w=66, h=25); rim(G, top=20); daylight(20, 26)


def tie():
    global EXP; EXP = .25
    """a navy silk tie with a perfect knot; the gold bar carries the date"""
    n = 240; k = np.arange(n); j, i = IJ(n, n); D = (i + j) % 60; T = np.where(D < 5, (i - j) % 4 < 1, (i - j) % 4 < 3); Wt = Weave(T, np.zeros(n, int), np.where(D < 5, 1, 2), ['#10225c', '#e2be72', '#152b70'], 1.7, 9, 3, slub=.05, mel=.06, twist=.03, thin=.05, wob=.05)
    n = 200; Ws = Weave(plain(n, n), (np.arange(n) % 8 < 1).astype(int), np.full(n, 2), ['#dfe9f6', '#4f78b4', '#eaf1fa'], 2.4, 8, 8, slub=.08, mel=.08, twist=.05); ms, mt = woolmat('shirt', Ws, .75, .15), woolmat('silk', Wt, .30, .35, spec=.9, an=.3, bumpk=.3, coat=.4)
    S = Cloth('shirt', Ws, ms, None, lambda X, Y: 2.2 * np.sin(X / 30 + Y / 75) * np.exp(-((np.abs(X) - 120) / 60) ** 2), amp=.8)
    blade = curve([(20, 120), (31, 70), (45, 0), (58, -90), (70, -180), (80, -250)], 10); B = np.vstack([blade, blade[::-1] * (-1, 1)]); knot = curve([(-40, 196), (-20, 203), (20, 203), (40, 196), (36, 176), (24, 122), (14, 115), (-14, 115), (-24, 122), (-36, 176)], 8, True)
    def lie(X, Y): w = np.interp(-Y, -blade[:, 1], blade[:, 0]); u = np.clip(np.abs(X) / w, 0, 1); dim = np.exp(-(X / (6 + .10 * (118 - Y))) ** 2) * np.clip((Y + 20) / 130, 0, 1) ** 1.3; return 11 + 8 * np.sqrt(np.clip(1 - u ** 2.6, 0, 1)) - 11 * dim + 2.5 * np.exp(-((np.abs(X) - 13 - .12 * (118 - Y)) / 6) ** 2) * np.clip((Y + 10) / 120, 0, 1)
    A = Cloth('blade', Wt, mt, poly(B), lie, (4, 6), .36, box=(-84, -244, 84, 124)); N = Cloth('knot', Wt, mt, poly(knot), lambda X, Y: 24 + 13 * np.sqrt(np.clip(1 - (X / 44) ** 2, 0, 1)) * np.clip(1.15 - ((Y - 160) / 60) ** 2 * .5, 0, 1.2) - 3 * np.exp(-((Y - 178 - X * .35) / 3.) ** 2), (7, 9), .36, turn=-62, box=(-46, 110, 46, 208))
    for s in (1, -1):
        P = np.array([(16, 199), (34, 190), (100, 92), (112, 86), (176, 150), (196, 250), (16, 250)]) * (s, 1); C = Cloth('collar', Ws, ms, poly(P), lambda X, Y: 13 + 9 * np.exp(-np.abs(X) / 40), (3, 5), .8, turn=-36 * s, box=(-200, 80, 200, 244)); q = np.array([(29, 189), (98, 86 + 12), (108, 92.5), (171, 154), (190, 250)]) * (s, 1); stitches(C, q, yarnmat('w', '#e3e9f2'), 3.6, 1.6, .5, .4)
    G = mat('gold', GOLD, .10, 1.); slab([rr(104, 25, 4, 0, -96)], 21, 6, 1.6, G, 5); slab([rr(97, 18, 2.2, 0, -96), rr(95, 16, 1.4, 0, -96)], 25.6, 1.8, .3, mat('gd', (.75, .5, .2), .3, 1.)); text('WED 17', 0, -96.2, 26.8, 17., mat('ink', '#0b1331', .35), 'outfit_600', .3, .15)
    N_ = mat('navy', '#0c1a49', .10, 0., Coat_Weight=1., Coat_Roughness=.02); bars(N_, 196, 224, 6.6, 3, 4., skip=(0, 6))
    for a, L, w, z in ((HA, 126, 9.6, 42), (MA, 190, 7.8, 47)): needle(a, DAUPHINE(L, w), z, G, 3.)
    needle(SA, [(-40, 1.3), (0, .9), (192, .45)], 51, G, .6, .8); cap(G, 50, 7); rim(G, top=34); daylight(14, 32)


def tartan():
    global EXP; EXP = .18
    """a kilt: the fringed edge of the apron, a gold pin, soft pleats"""
    half = [(16, 0), (3, 3), (5, 0), (2, 2), (24, 1), (2, 4), (4, 1)]; seq = sum([[c] * k for k, c in half], []); seq = np.array(seq + seq[::-1]); n = len(seq); r_ = 2; seq = np.tile(seq, r_); n *= r_
    W = Weave(twill(n, n), seq, seq, ['#16234a', '#14513f', '#e6dcc2', '#7a2038', '#d0933a'], 3.1, 11, 4, slub=.12, mel=.16); m = woolmat('tar', W, .85, .35); print('## sett', n)
    edge = lambda y: 92 + 2.5 * np.sin(y / 60); pl = (128, 170, 212)
    U_ = Cloth('pleats', W, m, lambda X, Y: np.minimum(243 - np.hypot(X, Y), X - 40), lambda X, Y: -6 + 9 * (((X - 128) / 42) % 1) ** .8 - 9 * np.clip(((X - 128) / 42) % 1 - .93, 0, 1) / .07, amp=1.15, uv=lambda X, Y: (X * 1.25 + 30, Y), box=(40, -244, 244, 244))
    puck = lambda X, Y: 2.5 * np.exp(-((X - 60) / 14) ** 2) * (np.exp(-((Y + 58) / 9) ** 2) + np.exp(-((Y + 150) / 9) ** 2))
    A = Cloth('apron', W, m, lambda X, Y: np.minimum(243 - np.hypot(X, Y), edge(Y) - X), lambda X, Y: 14 + 1.8 * np.sin(X / 64 + .6) * np.cos(Y / 95) - puck(X, Y), (4, 11), 1.15, box=(-244, -244, 100, 244))
    g = np.random.default_rng(5); C = [C3(c) for c in ('#14203f', '#0f4a3c', '#e9dfc4', '#6d1c33', '#d9962e')]; ms = [yarnmat(f'f{k}', tuple(c * 1.25), .8, .4) for k, c in enumerate(C)]
    for y in np.arange(-226, 226, 3.1):
        a, b, L = g.normal(0, .07), g.normal(0, .03), g.uniform(17, 23); t = np.linspace(0, 1, 9); q = np.column_stack([edge(y) - 3 + L * t, y + 1.7 + a * L * t + b * L * t * t * 3, 14 - 9. * t ** 1.5 + g.uniform(-.4, .8)]); rope(q, 1.2, ms[seq[int(np.floor((y + 1.7) / 3.1)) % n]], 3, 2, 7)
    fuzz(A, 45000, (3, 9), .08, lift=(.05, .5), k=1.3); fuzz(U_, 12000, (3, 9), .08, lift=(.05, .5), k=1.3); G = mat('gold', GOLD, .10, 1.)
    a = np.linspace(0, 2 * pi * 1.5, 50); x0, y0, y1 = 62, -44, -168; tube('pin', [(x0 - 12, y0 - 2, 21), (x0 - 12, y0 - 22, 18), (x0 - 12, (y0 + y1) / 2, 8), (x0 - 12, y1 + 30, 18), (x0 - 12, y1 + 6, 22)] , 1.7, G, 16); tube('coil', np.column_stack([x0 - 4 + 8 * np.cos(a), y1 - 2 + 8 * np.sin(a) * -1, 21 + a * .6]), 2.2, G, 16); tube('bar', [(x0 + 4, y1, 25), (x0 + 4, y0, 25)], 4., G, 24); ball('cap', (x0 - 4, y0, 23), 14, G, (1.05, .62, .55)); 
    for y in (-85, -105, -125): lathe('b', [(4., 19), (5.8, 21), (6.6, 25), (5.8, 29), (3, 31), (0, 31.6)], G, 48, 20, xy=(x0 + 4, y))
    bars(G, 198, 224, 6.6, 16, 3.8); 
    for a, L, w, z in ((HA, 124, 10.5, 34), (MA, 188, 8.6, 39)): needle(a, DAUPHINE(L, w), z, G, 3.2); needle(a, DAUPHINE(L - 16, w * .55, 12), z + 1.6, mat('iv', '#fff6e2', .2, 0., Coat_Weight=1.), 2.6, .1)
    needle(SA, [(-40, 1.3), (0, .9), (192, .45)], 43, G, .6, .8); cap(G, 42, 7); date(-10, -112, 17, G, mat('pl', '#0c1428', .3), mat('ink', '#fff0cf', .4)); rim(G, top=18); daylight(18, 28)


def sherwani():
    global EXP; EXP = .5
    """ivory silk woven with gold thread, fabric buttons down the middle, a band collar"""
    p = 1.25; n = 408; g = (np.arange(n) + .5) * p; X, Y = np.meshgrid(g, g); gx, gy = 85., 127.5; M = np.zeros((n, n), bool)
    mango = curve([(0, -19), (-9, -16), (-13, -7), (-11.5, 3), (-4, 11), (5, 16), (12, 22), (17.5, 20), (17.5, 13.5), (13, 12.5), (12.5, 5), (12.8, -6), (9, -15.5)], 8, True)      # the mango shape of Indian silk
    def bud(X, Y):
        d = np.where(far(X, Y, mango)[1], 1, -1) * far(X, Y, mango)[0]; q = (d > 0) & (d < 2.9); r_, a = np.hypot(X, Y + 5), np.arctan2(X, Y + 5); q |= (r_ < 7.4 * (.42 + .58 * np.abs(np.cos(2.5 * a)) ** .8)) & (r_ > 1.5); q |= (d < -2.4) & (d > -5.2) & (np.cos(np.arctan2(X, Y + 3) * 15) > .1) & (Y < 9)
        return q
    for ox, oy, sg in ((0, 0, 1), (gx / 2, gy / 2, -1)):
        lx, ly = (X - ox + gx / 2) % gx - gx / 2, (Y - oy + gy / 2) % gy - gy / 2; cx, cy = (X - lx) % 510 - 255, (Y - ly - 60 + 255) % 510 - 255; ok = np.min([np.hypot(cx - q[0], cy - q[1]) for q in [at(k * 30, 206) for k in range(1, 12)]], 0) > 33; M |= bud(lx * sg, ly) & ok
    og = gx / 4 + gx / 4 * np.cos(2 * pi * Y / gy) * 1.; 
    for s in (0, gx / 2): d = np.abs((X - s + gx / 4) % gx - gx / 2 - 0); M |= False
    A_ = gx / 4 * (1 + .0) ; w1 = (X - gx / 4 - gx / 4 * np.sin(2 * pi * Y / gy + pi / 2) * .92) % gx; w2 = (X + gx / 4 + gx / 4 * np.sin(2 * pi * Y / gy + pi / 2) * .92) % gx
    for w in (w1, w2): e = np.minimum(w, gx - w); M |= (e < 1.6) | (np.hypot(e - 5., (Y + 2.65) % 5.3125 - 2.65) < 1.35)
    j, i = IJ(n, n); T = np.where(M, (i * 5 + j) % 13 == 0, (i * 2 + j) % 5 != 0); W = Weave(T, np.zeros(n, int), np.where(True, 1, 1) * np.ones(n, int), ['#f7eed9', '#e2ad52'], p, 8, 4, slub=.05, mel=.07, twist=.05, thin=.06, wob=.06, gold=(1,)); W.metal *= np.repeat(np.repeat(M, 8, 0), 8, 1); H = W.c; k = (np.repeat(np.repeat(M, 8, 0), 8, 1) == 0) & (W.c[..., 2] < .35 * W.c[..., 0]); W.c[k] = W.c[k] * 0 + C3('#e6d9bb') ; W.h += .55 * W.metal
    m = woolmat('jac', W, .46, .3, spec=.5, bumpk=.45, metal_rough=.30); pn = 200; Wp = Weave((IJ(pn, pn)[1] * 2 + IJ(pn, pn)[0]) % 5 != 0, np.zeros(pn, int), np.ones(pn, int), ['#f8f0dd', '#efe3c9'], 1.7, 9, 6, slub=.05, mel=.06, twist=.04, thin=.05); mp = woolmat('sat', Wp, .42, .3, spec=.5)
    U_ = Cloth('left', W, m, None, lambda X, Y: 1.5 * np.sin(X / 55) * np.cos(Y / 90), amp=.6, shift=(255, 60)); G, th = mat('gold', GOLD, .13, 1.), mat('zari', (.95, .68, .30), .30, 1.)
    P = Cloth('placket', Wp, mp, rbox(40, 520, 1, 4, 0), lambda X, Y: 6 + 2.2 * np.sqrt(np.clip(1 - ((X - 4) / 21) ** 2, 0, 1)), (3, 6), .5, box=(-18, -244, 26, 244), pits=[(0, y, 13, 2) for y in (168, 112, 56, -56, -112 + 400, -168)])
    for x in (-15.5, 23.5): rope([(x, y, 8.2) for y in np.linspace(-244, 196, 200)], 1.7, th, 3.4, 3)
    c = lambda X, Y: Y - 188 - X * X / 260.; C = Cloth('band', Wp, mp, lambda X, Y: np.minimum(c(X, Y), 243 - np.hypot(X, Y)), lambda X, Y: 11 + 4 * np.exp(-c(X, Y) / 14), (4, 8), .5, box=(-140, 170, 140, 244)); q = np.linspace(-73, 73, 140); [rope(np.column_stack([q, 188 + q * q / 260 + o, 0 * q + 15.4]), 1.5, th, 3.4, 3) for o in (4, 8.5)]
    k = 40; Wb = Weave(plain(k, k), np.zeros(k, int), np.ones(k, int), ['#e2b45c', '#f0e2c2'], 1.5, 12, 9, gold=(0,)); mb = woolmat('btn', Wb, .5, .3, metal_rough=.3)
    for y in (168, 112, 56, -56): Cloth('knob', Wb, mb, disc(10.5, 0, y), lambda X, Y: 9 + 8.5 * np.sqrt(np.clip(1 - (X ** 2 + (Y - y) ** 2) / 112, 0, 1)), (1.5, 1.5), .45, box=(-12, y - 12, 12, y + 12), step=.3); rope(np.column_stack([ring(11.2, 90, 0, y), np.full(90, 9.4)]), 1.2, th, 3, 2)
    for k in range(12):                                                                # leaves sewn with gold thread mark the hours
        if k in (0,): continue
        L, w = (34, 7.4) if k % 3 == 0 else (26, 5.6)
        for q in np.arange(-L / 2, L / 2, 1.75):
            h = w * max(.12, 1 - (2 * q / L) ** 2) ** .75
            for s in (1, -1): t = np.linspace(0, 1, 7); V = spin(np.column_stack([s * h * t, 206 + q + 4.5 * (.3 - t) * (1 if k not in (4, 5, 6, 7, 8) else 1)]), k * 30); z = U_.at(V[:, 0], V[:, 1]) if k != 6 else 9.; tube('z', np.column_stack([V, z + 1. + 3.4 * np.sqrt(np.clip(1 - (2 * t - .9) ** 2 / 1.25, 0, 1))]), .95, th, 8)
    R = mat('ruby', '#5c0a1e', .08, 0., Coat_Weight=1., Coat_Roughness=.02)
    for a, L, w, z in ((HA, 122, 10.5, 24), (MA, 184, 8.6, 29)): needle(a, LEAF(L, w), z, G, 2.2); needle(a, [(y + (6 if y < 60 else -5), max(.2, v - 2.4)) for y, v in LEAF(L, w)[2:-1]], z + 1.4, R, 2.4, .1)
    needle(SA, [(-40, 1.3), (0, .9), (186, .45)], 33, G, .6, .8); cap(G, 32, 7); date(4, -112, 11, G, mat('pl', '#4a0818', .3), mat('ink', '#ffe9c4', .4), w=64); rim(G, top=16); daylight(13.5, 30)


def linen():
    global EXP; EXP = .3
    """sky blue linen, twelve pearl buttons, a pocket with a white square"""
    n = 132; W = Weave(plain(n, n), np.zeros(n, int), np.ones(n, int), ['#7fb0d8', '#bcd6e8'], 3.8, 12, 4, slub=.16, mel=.18, thin=.38, wob=.16, twist=.10); m = woolmat('lin', W, .8, .3, glow=.10); n = 120; Ww = Weave(plain(n, n), np.zeros(n, int), np.zeros(n, int), ['#f6f4ee'], 3.2, 10, 9, slub=.14, mel=.1, thin=.25); mw = woolmat('white', Ww, .8, .3, glow=.06)
    R = [at(k * 30, 207)[:2] for k in range(12)]; S = Cloth('linen', W, m, None, lambda X, Y: 1.2 * np.sin(X / 58 + Y / 120) + .9 * np.sin(Y / 47 - X / 80), amp=1.5, pits=[(*q, 13, 2) for q in R]); fuzz(S, 9000, (4, 11), .08, lift=(.05, .4), k=1.3)
    y0 = -76; P = np.vstack([[(-76, y0), (76, y0)], curve([(76, y0), (73, -140), (60, -170), (30, -181), (0, -183), (-30, -181), (-60, -170), (-73, -140), (-76, y0)], 8)[1:-1]]); w_, hm = yarnmat('thr', '#f4f1e8'), yarnmat('hem', '#1c4fa8')
    for ax, ay, wl, wr, dz, tn in ((-37, -38, 34, 46, .5, 48), (33, -33, 48, 38, 2.6, 40), (-5, -18, 50, 50, 5., 45)):      # a white square, folded to three points, a blue line sewn along its edge
        c = [(ax, ay), (ax + wr, y0 - 12), (ax - wl, y0 - 12)]; C_ = Cloth('square', Ww, mw, lambda X, Y, c=c: np.minimum(poly(c)(X, Y), 66 - np.abs(X)), lambda X, Y, ax=ax, dz=dz: dz + 2.6 * np.exp(-((X - ax) / 15) ** 2), (2.6, 3.4), .6, turn=tn, box=(-80, -92, 80, 0)); I_ = np.array([(ax - wl * .80, y0 - 6), (ax, ay - 7.5), (ax + wr * .80, y0 - 6)]); [stitches(C_, np.array(q), hm, 4.4, 1.7, .75, .5, 1.) for q in (I_[:2], I_[1:])]
    B = Cloth('pocket', W, m, poly(P), lambda X, Y: 9.5 - .02 * (Y - y0) * 0 + 1.6 * np.exp(-((Y - y0 + 13) / 7) ** 2) - 1.2 * np.exp(-((Y - y0 + 22) / 1.6) ** 2), (4, 8), 1.5, shift=(2.4, 1.1), box=(-78, -186, 78, y0 + 1)); q = np.array([(x * .935, (y + 120) * .925 - 121) for x, y in P[1:]] + [(-76 * .935, -80)]); stitches(B, np.vstack([[(70.5, y0 - 4)], q[1:-1], [(-70.5, y0 - 4)]]), w_, 6.5, 3, .9, .9); stitches(B, [(-71, y0 - 22), (71, y0 - 22)], w_, 6.5, 3, .9, .9)
    nv = yarnmat('mono', '#17377c', .45, .4); em = nv.node_tree; wv = node(nv, 'TexWave', wave_type='BANDS', bands_direction='DIAGONAL'); wv.inputs['Scale'].default_value = 5.5; c = node(nv, 'TexCoord'); link(nv, c.outputs['Object'], wv.inputs['Vector']); bump(nv, wv.outputs[0], .02, 1.); Lb = Cloth('label', Ww, mw, rbox(82, 30, 1.5, 0, -132), lambda X, Y: 13.2 - 1.6 * np.exp(-((np.abs(X) - 41) / 3) ** 2), (1.2, 2), .5, box=(-44, -150, 44, -114), step=.4); [stitches(Lb, [(x, -146), (x, -118)], nv, 3.4, 1.6, .6, .5) for x in (-37.5, 37.5)]; text('WED 17', 0, -132.3, 13.9, 18.5, mat('prt', '#17377c', .7), 'jost_600', .12, .05)
    pe, bl = pearl('pearl'), yarnmat('bl', '#1c3f86')
    for k, q in enumerate(R): button(*q, float(S.at(*q)) + 1.6, 15.5 if k % 3 == 0 else 12.8, pe, bl, 4 if k % 3 == 0 else 2, k * 30, wrap=1.05)
    N_ = mat('navy', '#0a1f6e', .22, 0., Coat_Weight=.6, Coat_Roughness=.05); St = mat('st', STEEL, .1, 1.)
    for a, L, w, z in ((HA, 122, 10., 22), (MA, 182, 8., 27)): needle(a, LANCE(L, w), z, N_, 3.)
    needle(SA, [(-40, 1.3), (0, .9), (184, .5)], 31, mat('co', '#e2553a', .25), .6, .8); cap(St, 31, 7); rim(St, top=12); daylight(17, 34, 1.05)


def waistcoat():
    global EXP; EXP = .32
    """grey flannel, a gold chain from pocket to pocket and a small pocket watch"""
    n = 172; W = Weave(twill(n, n), np.zeros(n, int), np.ones(n, int), ['#8a8987', '#9b9a97'], 2.8, 10, 4, slub=.08, mel=.34, soft=.75); m = woolmat('fl', W, .88, .5); G = mat('gold', GOLD, .10, 1.); wx = lambda s, x: s * x
    A = Cloth('under', W, m, None, lambda X, Y: 1.6 * np.sin(np.abs(X) / 55) * np.cos(Y / 85) - 3.5 * np.exp(-((np.abs(X) - 96 - .10 * Y) / 1.8) ** 2), amp=1., turn=1); O = Cloth('over', W, m, lambda X, Y: np.minimum(X + 19, 243 - np.hypot(X, Y)), lambda X, Y: 7 + 1.6 * np.sin(np.abs(X) / 55) * np.cos(Y / 85) - 3.5 * np.exp(-((np.abs(X) - 96 - .10 * Y) / 1.8) ** 2) - .9 * np.exp(-((X + 12.5) / 1.6) ** 2), (4.5, 8), 1., turn=-1, box=(-20, -244, 244, 244), pits=[(2, y, 13, 2.2) for y in (166, 118)]); stitches(O, [(-12.5, -240), (-12.5, 240)], yarnmat('t', '#8d8c89'), 4.5, 3.5, .5, .3)
    for s, S in ((-1, A), (1, O)):
        P = [(s * 78, 34), (s * 174, 46), (s * 174, 22), (s * 78, 10)]; w = Cloth('welt', W, m, poly(P), lambda X, Y, s=s: (13 if s > 0 else 6) + 1.2 * np.sin(X / 30), (3, 6), 1., turn=s * -7, shift=(9, 5), box=(min(s * 76, s * 176), 8, max(s * 76, s * 176), 48))
        for d in (3.,): stitches(w, [(s * 80, 13 + d * .3), (s * 172, 25 + d * .3)], yarnmat('t2', '#8d8c89'), 4, 3, .5, .3)
        fuzz(w, 90000, (4, 8), .10, None, pi, (.02, .3), .2, k=1.25)
    for S, c in ((A, 120000), (O, 120000)): fuzz(S, c * 2, (4, 9), .10, None, pi, (.02, .3), .2, k=1.25)
    ho = horn('horn', '#17181c', '#5a5148', 2.4)
    for y in (166, 118): button(2, y, 8, 15.5, ho, yarnmat('bt', '#3a3d45'))
    q = np.linspace(-1, 1, 400); ch = lambda s, xe: np.column_stack([s * (10 + (xe - 10) * t) if False else s * (4 + (xe - 4) * t) for t in [0]]) if False else None
    for s in (-1, 1):                                                                  # the chain: from the pocket to the ring of the watch
        t = np.linspace(0, 1, 300); x = s * (5 + 121 * t); y = -72 + (t ** 2.1) * 119 - 26 * np.sin(pi * t) * .55; z = 17 + 5 * np.sin(pi * t) * 0 + (0 if s < 0 else 4) * t - 26 * np.clip((t - .935) / .065, 0, 1); C = np.column_stack([x, y, z]); Q, T = walk(C, 5.6)
        for k, (c, d) in enumerate(zip(Q, T)):
            n_ = np.array([-d[1], d[0], 0]); n_ /= np.linalg.norm(n_); f = np.array([0, 0, 1.]); a = np.linspace(0, 2 * pi, 28, endpoint=False); side = n_ * .92 + f * .40 if k % 2 else n_ * .35 - f * .94; tube('link', c + 4.7 * np.outer(np.cos(a), d) + 2.9 * np.outer(np.sin(a), side), 1.05, G, 10, True)
        b = np.linspace(0, 2 * pi, 40, endpoint=False)
    cy_ = -134; R_ = 47; lathe('case', [(0, 11), (R_ - 5, 11), (R_ - 4.2, 17), (R_ - 3, 20), (R_ - .6, 21), (R_ + 1.6, 19), (R_ + 2.4, 15), (R_ + 1, 8), (R_ - 2, 5)], G, 240, 25, xy=(0, cy_)); lathe('enamel', [(0, 13.6), (R_ - 4.6, 13.4)], mat('en', '#f7f3e8', .18, 0., Coat_Weight=1.), 200, xy=(0, cy_)); ink = mat('ink', '#15161a', .4)
    a = np.linspace(-150, 150, 60); tube('bow', [(10.5 * sin(radians(b)), -72 + 10.5 * cos(radians(b)), 15) for b in a], 1.9, G, 16); lathe('crown', [(0, 6), (5.4, 6), (6.4, 4.6), (6.4, -2)], G, 24, 10, xy=(0, 0)).location = (0, -.835, .11)
    for k in range(60): r0 = R_ - (12.5 if k % 5 == 0 else 9.2); e = at(k * 6, 1); w = .95 if k % 5 == 0 else .4; u = np.array([e[1], -e[0]]); mesh('t', [(e[0] * r + sd * w * u[0], cy_ + e[1] * r + sd * w * u[1], 13.75) for r, sd in ((r0, -1), (r0, 1), (R_ - 7, 1), (R_ - 7, -1))], [(3, 2, 1, 0)], ink, 0)
    for t_, x, y in (('60', 0, 26), ('30', 0, -26), ('15', 26, 0), ('45', -26, 0)): text(t_, x, cy_ + y, 13.7, 10.5, ink, 'jost_600', .05, .02)
    o = needle(SA, [(-11, 1.1), (0, 1.), (33, .4)], 16, mat('blue', '#1b3fae', .15, .6), .5, .6); o.location = (0, cy_ * U, 0); o = lathe('c', [(0, 18), (2.2, 17.4), (2.6, 15)], G, 32, xy=(0, cy_))
    bars(G, 198, 224, 6.4, 12, 3.8, skip=(6,))
    for a, L, w, z in ((HA, 122, 9.6, 30), (MA, 186, 7.8, 35)): needle(a, LANCE(L, w), z, G, 3.2)
    cap(G, 36, 7); date(2, 70, 9.5, G, mat('pl', '#17191f', .3), mat('ink2', '#fff0d0', .4)); rim(G, top=18); daylight(17, 28)
