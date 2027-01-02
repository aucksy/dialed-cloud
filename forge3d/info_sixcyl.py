"""SIX CYLINDERS: a clean racing engine, cut open for a museum. Six pistons stand in their polished bores; HOW HIGH A PISTON STANDS IS THE FACT. Under them the crank turns; red leads run round the plate with the time."""
exec(open(os.path.join(HERE, 'info_w1kit.py'), encoding='utf8').read(), globals())
LEAN, SWING, GLOW, EXP = 8., 40., 0., .42
LEAD = ['#e0201b', '#1f6fe0', '#f2a516', '#17a673'][look]; F_ = 'barlowsemicondensed_700'; N_ = 'barlow_condensed_semibold'
X = [(i - 2.5) * 67 for i in range(6)]; PH = [0, 120, 240, 240, 120, 0]; CR, ZC, TH = -146., -33., 9.      # the crank: height, depth, throw
FACTS = [('steps', '6,432', .64), ('heart', '68', .28), ('battery', '78%', .80), ('drop', '10%', .10), ('sun', '21°', .58), ('mail', '2', .20)]
CROWN = lambda v: -33 + 56 * v


def build():
    alu, alu2, cut = gloss('alu', ['#f0e5cf', '#e4ebee', '#2b2f38', '#e9ebe4'][look], .1), brushed('alu2', (.96, .93, .88), .40, False, .2), grain(metal('cut', (.84, .80, .74), .40), 180, .14); pol, dark, ink, lead = metal('pol', (.90, .90, .92), .12), metal('dark', (.52, .49, .46), .4), matte('ink', '#0c0d10', .7), gloss('lead', LEAD, .12); steel, brass, cer, blk = metal('steel', (.74, .75, .78), .2), metal('brass', (.93, .70, .36), .2), gloss('cer', '#f7f5ef', .08), matte('blk', '#141518', .45)
    bore = brushed('bore', (.80, .77, .73), .30, False, .3, .7)
    plate('back', [disc(246)], -74, 4, dark, .3)
    # the block with its comb: six bores that open into the crank room
    h, yb, yt = 28.4, -106., 33.; P = [(-math.sqrt(227 ** 2 - 186 ** 2), -186)] + [at(a, 227)[:2] for a in np.linspace(180 + 36, 180 + 61.5, 14)[1:]] + [(X[0] - h, yb)]
    for x in X: P += [(x - h, yb)] * 0 + [(x - h, yb), (x - h, yt - 6)] + [(x - h + 6 - 6 * math.cos(t), yt - 6 + 6 * math.sin(t)) for t in np.radians([30, 60, 90])] + [(x + h - 6 + 6 * math.sin(t), yt - 6 + 6 * math.cos(t)) for t in np.radians([0, 30, 60])] + [(x + h, yt - 6), (x + h, yb)]
    P += [at(a, 227)[:2] for a in np.linspace(180 - 61.5, 180 - 36, 14)[:-1]] + [(math.sqrt(227 ** 2 - 186 ** 2), -186)]; Q = [P[0]]
    for p in P[1:]:
        if math.hypot(p[0] - Q[-1][0], p[1] - Q[-1][1]) > .3: Q.append(p)
    pocket = [rr(56, 29, 4, x, 54) for x in X]; plate('block', [disc(246), Q] + pocket, -34, 34, alu, 1.3, 4); plate('deck', [disc(246)] + [sector(0, 359.9, 0, 1)] * 0 + [Q, *pocket], -58, 23, cut, .6)
    a = np.linspace(-90, 90, 41)
    for x in X: V = np.array([(x + (h + .1) * math.sin(math.radians(t)), y, -30 - (h - 1) * math.cos(math.radians(t))) for y in (yb - 3, yt) for t in a]); k = len(a); mesh('bore', V, [(i, i + 1, k + i + 1, k + i) for i in range(k - 1)], bore, 0); flat('pocketback', 58, 31, x, 54, -24, cut).visible_diffuse = True
    # the head: two valves with springs, the plug and its red boot
    for i, x in enumerate(X):
        for s in (-1, 1):
            part(f'v{i}{s}'); turny('valve', [(0, 34), (9.5, 34), (9.5, 35.3), (3, 39), (2, 42), (2, 64)], pol, x + s * 17.5, -14, 0, 40); turny('cup', [(0, 66.5), (7.2, 66.5), (7.8, 65.5), (7.8, 63.5), (6, 62.5), (0, 62.5)], pol, x + s * 17.5, -14, 0, 40); part('')
            q = np.linspace(0, 1, 110); tube('spring', [(x + s * 17.5 + 6 * math.cos(2 * math.pi * 5 * t), 43 + 19.5 * t, -14 + 6 * math.sin(2 * math.pi * 5 * t)) for t in q], 1.15, brass, 8)
        turny('plug', [(0, 32), (2.4, 32), (2.4, 36), (4.6, 36.5), (4.6, 42), (7.4, 42.5), (7.4, 48), (5, 48.5), (4.2, 50), (4.2, 56)], steel, x, -13, 0, 6, 20); turny('cer', [(3.9, 47), (3.9, 53), (4.4, 54)], cer, x, -13, 0, 32); turny('boot', [(5.4, 52), (6.6, 53), (6.6, 58), (6, 60), (6.6, 62), (6, 64), (6, 72)], lead, x, -13, 0, 40)
    # pistons
    for i, (x, (s, t, v)) in enumerate(zip(X, FACTS)):
        part(f'p{i}'); r = 26.6; prof = [(0, 0), (r - 2.4, 0), (r - .6, -1), (r - .3, -2.4), (r - .3, -4.2), (r - 2.2, -4.4), (r - 2.2, -6.4), (r - .3, -6.6), (r - .3, -8.8), (r - 2.2, -9), (r - 2.2, -11), (r - .3, -11.2), (r - .1, -13), (r, -20), (r, -63), (r - 1.2, -65), (r - 5, -65), (r - 5, -58)]; turny('piston', prof, alu2, x, -32, 0, 140, 30)
        plate('pad', [rr(55, 50, 5, x, -39)], -14, 9.5, cer, .7); sign(s, x, -26.5, -4.6, 22, ink if s != 'heart' else lead, .5, .08); T(t, x, -51, -4.6, 18.8, ink, N_, bevel=.03)
        part(f'r{i}'); turny('rod', [(6.4, 0), (6.4, -60)], pol, x, -32, 0, 48)
        part(f's{i}'); turny('sleeve', [(6.6, 40), (8.4, 40), (9.2, 39), (9.2, 34), (8, 33), (8, 12), (11, 4)], steel, x, 0, 0, 48); turnx('bigend', [(9, -7.5), (12.6, -7.5), (13.4, -6.7), (13.4, 6.7), (12.6, 7.5), (9, 7.5)], steel, x, 0, 0, 72)
        for q in (-1, 1): turny('bolt', [(0, 5), (2.2, 5), (2.2, -6), (0, -6)], brass, x + q * 4, 12.4, 0, 6, 20)
    # the crank
    part('crank'); turnx('shaft', [(9.5, -236), (9.5, 236)], pol, 0, 0, 0, 64)
    for x, ph in zip(X, PH):
        f = math.radians(ph); rot = lambda y, z: (y * math.cos(f) - z * math.sin(f), y * math.sin(f) + z * math.cos(f)); O = [rot(-31 * math.cos(u), 31 * math.sin(u)) for u in np.radians(np.linspace(-62, 62, 18))] + [rot(TH + 12 * math.cos(u), 12 * math.sin(u)) for u in np.radians(np.linspace(75, -75, 10))]
        for s in (-1, 1): prism('web', O, x + s * 13.5 - 4.5, x + s * 13.5 + 4.5, alu2, 1.2)
        y, z = rot(TH, 0); turnx('pin', [(8, -12), (8, 12)], pol, x, y, z, 40)
    part('')
    for i in range(7):
        x = (i - 3) * 67
        if abs(x) > 200: continue
        plate('cap', [rr(23, 46, 5, x, CR)], -22, 14, cut, 1.4, 3)
        for s in (-1, 1): plate('nut', [[(x + 5.2 * math.cos(u), CR + s * 15 + 5.2 * math.sin(u)) for u in np.radians(np.arange(6) * 60 + 20 * i)]], -8, 5, steel, .8, 2)
    # the plate with the time
    A = [at(u, 203)[:2] for u in np.linspace(-68.5, 68.5, 90)]; A = [(-189, 71.5)] + [p for p in A if p[1] > 78] + [(189, 71.5)]; plate('name', [A], 1, 13, alu2, 2., 5); inner = [(p[0] * .972, 76.5 if p[1] < 79 else p[1] * .972) for p in A]; plate('groove', [inner, [(p[0] * .985, 78.3 if p[1] < 78 else p[1] * .985) for p in inner]], 13.9, .25, ink, .08)
    for x, y in ((-171, 88), (171, 88)): plate('screw', [disc(5.6, x, y, 48), shift(rr(8, 1.5, .3), x, y, 30 + x)], 13.5, 2.4, steel, .7)
    for v in ('old', 'new'): part('t' + v); T('10:08' if v == 'old' else '10:09', 0, 122, 14, 90, ink, F_, thick=.5, bevel=.25)
    part(''); T('WED 17 JUN', 0, 184, 14, 15.5, ink, F_)
    for s in (-1, 1):
        for j, r in enumerate((233.5, 223, 212.5)): tube('lead', [(*at(s * u, r)[:2], z) for u, z in zip(np.linspace(77, 0, 90), np.interp(np.linspace(0, 1, 90), [0, .1, .25, 1], [-9, 3, 7, 7]))], 4.3, lead, 20)
        for u in (34, 58): plate('comb', [shift(rr(37, 8, 3), *at(s * u, 223)[:2], s * u + 90)], 1, 13.5, blk, 1.4, 3)
    plate('comb', [rr(9, 37, 3, 0, 223)], 1, 13.5, blk, 1.4, 3)
    plate('tag', [rr(150, 27, 6, 0, -204)], 0, 4, cer, .8); fact('event', 'Lunch 12:30', 0, -204, 4, 15.5, ink, F_)
    studio(.52, 13.5, (1, .93, .84), 46); sun(304, 42, 2.3, (1, .84, .62), 1.8); lamp(40, 50, (5, 5), 2.2, (1, .93, .84), see='shine'); lamp(0, 78, (7, 5), 1.6, (1, .96, .9), see='shine')


def pose(n):
    i = n.i; t = 36. if i is None else n.t; turn_ = t * 60 + 20
    if i is not None: turn_ += 720 * ease((n.new + .1) / 1.5) + 420 * n.w
    move('crank', x=0, y=CR, z=ZC); rx = Matrix.Translation(Vector((0, CR, ZC)) * U) @ Matrix.Rotation(math.radians(turn_), 4, 'X')
    for o in of('crank'): o.matrix_world = rx @ _first[o.name]
    for v in ('old', 'new'): move('t' + v, show=(n.new >= 0) == (v == 'new'))
    for k, (x, (_, _, v)) in enumerate(zip(X, FACTS)):
        f = math.radians(turn_ + PH[k]); b = TH * math.cos(f); z = TH * math.sin(f); y = CROWN(v) + .55 * b
        w = (n.new + .15 - k * .11) / .9
        if i is not None and 0 < w < 1: y = mix(y, 20, math.sin(math.pi * w) ** 2)
        if i is not None: y += 11 * math.cos(f) * min(1, 1.3 * abs(n.w))
        move(f'p{k}', y=y); move(f's{k}', y=CR + b, z=ZC + z); foot = y - 64; L = foot - (CR + b + 30); move(f'r{k}', y=foot, k=(1, max(.05, L / 60), 1)); g = [max(0, math.cos(f / 2 + q)) ** 6 for q in (.4, 2.2)]
        for s, q in zip((-1, 1), g): move(f'v{k}{s}', y=-4.5 * q)
