"""GHOST: a clear glass with black liquid crystal figures floats over an open silver movement. The figures throw soft shadows on the metal below. The balance swings under the glass; when the wrist turns, glass and shadow move apart and you feel the gap."""
LEAN, SWING, GLOW, EXP = 15., 34., 0., .35
BAL = (130, -128)
ZG = 40.                                                                            # the height of the glass
METAL, WARM, INK = [((.90, .90, .905), (1., .74, .40), '#0b0d10'), ((.95, .76, .62), (.90, .90, .92), '#120c0a'), ((.62, .70, .80), (1., .74, .40), '#05070a'), ((.98, .84, .58), (.88, .88, .9), '#0d0b06')][look]
FIELDS = [('heart', '68', -118, 108), ('sun', '21°', 0, 108), ('battery', '78', 118, 108), ('steps', '6432', -122, -84), ('drop', '10', 0, -84), ('mail', '2', 118, -84)]


def gear(p, x, y, r, teeth, m, z, h=4., arms=5, hub=.16, rim=.80, pin=None):
    """a wheel with true teeth and arms"""
    part(p); O = []
    for i in range(teeth): a = 360 / teeth; O += [at(i * a + a * u, r * v)[:2] for u, v in ((-.26, .94), (-.15, 1.), (.15, 1.), (.26, .94))]
    holes = [[at(k * 360 / arms + b, q * r)[:2] for b, q in [(8 + (344 / arms - 8) * u / 10 * 1., rim) for u in range(11)][:11]] + [at(k * 360 / arms + b, q * r)[:2] for b, q in [(14 + (344 / arms - 20) * u / 6, hub * 1.9) for u in range(7)][::-1]] for k in range(arms)]
    plate('wheel', [shift(O, x, y)] + [shift(q, x, y) for q in holes], z, h, m, .7); lathe('hub', [(0, z + h + 3), (r * .05, z + h + 3), (r * .09, z + h + 2), (r * .14, z + h + .8), (r * .16, z)], metal('pin', (.8, .82, .85), .15) if pin is None else pin, 48, 30, (x, y))


def screw(x, y, z, r, a, m):
    lathe('screw', [(0, z + 1.6), (r * .8, z + 1.5), (r, z + .8), (r, z - 2)], m, 48, 30, (x, y)); plate('slot', [shift(rr(r * 1.75, r * .3, .1), x, y, a)], z + 1.5, .25, matte('slot', '#0a0f22', .4), .05)


def bridge(n, outline, z, h, m, m2):
    plate(n, [outline], z, h, m, 1.6, 4); plate(n + '_e', [shift(outline, 0, 0)], z - .8, h - .4, m2, .3)


def blob(C, k=60):
    """an outline round some circles (x, y, r), like a string round pegs"""
    P = np.array([(x + r * math.cos(t), y + r * math.sin(t)) for x, y, r in C for t in np.linspace(0, 2 * math.pi, k, endpoint=False)]); P = P[np.lexsort((P[:, 1], P[:, 0]))]
    def chain(Q):
        s = []
        for p in Q:
            while len(s) > 1 and (s[-1][0] - s[-2][0]) * (p[1] - s[-2][1]) - (s[-1][1] - s[-2][1]) * (p[0] - s[-2][0]) <= 0: s.pop()
            s.append(tuple(p))
        return s[:-1]
    return chain(P) + chain(P[::-1])


def build():
    lines = brushed('lines', METAL, .30, False, .35, .8); fine = brushed('fine', tuple(q * .93 for q in METAL), .27, True, .25); edge = metal('edge', METAL, .10); gold = brushed('gold', WARM, .24, True, .2); goldp = metal('goldp', WARM, .13); blue = metal('blue', (.05, .13, .55), .13); ruby = mat('ruby', '#c1123f', .05, 0., Coat_Weight=1.); dark = matte('dark', '#3a3d42', .6)
    grain(lines, 90, .05); plate('base', [disc(236)], -30, 6, fine, .4); lathe('case', [(226, -30), (226, 18), (228, 21), (233, 23), (238, 22), (240.5, 19), (241, -30)], brushed('case', METAL, .22, True), 360)
    gear('w1', 142, 62, 74, 72, gold, -17, 4, 5); gear('w2', -150, 60, 62, 60, gold, -13, 4, 5); gear('w3', -58, -152, 40, 40, gold, -17, 4, 5); gear('w4', 62, -128, 30, 15, metal('esc', (.86, .87, .9), .16), -13, 3, 5, .2, .74); part('')
    bridge('b1', blob([(-96, 186, 44), (60, 176, 56), (10, 118, 40), (176, 128, 12)]), -8, 9, lines, edge); bridge('b2', blob([(-190, -20, 34), (-60, 10, 52), (40, 14, 48), (92, -26, 30), (-110, -76, 30)]), -8, 9, lines, edge); bridge('b3', blob([(196, -60, 26), (150, -20, 22), (128, -40, 20)]), -8, 9, lines, edge)
    for x, y, r in ((142, 62, 8), (-150, 60, 8), (-58, -152, 7), (62, -128, 6)): lathe('jewel', [(0, 2.4), (r * .35, 2.2), (r * .5, 2.9), (r, 2.6), (r, -6)], ruby, 48, 30, (x, y)); lathe('chaton', [(r, 2.4), (r + 1.4, 3.2), (r + 3.6, 3.), (r + 4.4, 1.6), (r + 4.4, -6)], goldp, 48, 30, (x, y))
    for i, (x, y) in enumerate(((-118, 196), (92, 200), (-206, -10), (96, -34), (206, -50), (-128, -80))): screw(x, y, 1., 7.5, 25 + 47 * i, blue)
    # the balance: ring, arms, small screws, the spring
    part('balance'); X, Y = BAL; lathe('ring', [(47, -9), (47, -3), (48, -2), (54, -2), (55, -3), (55, -9)], goldp, 160, 30, BAL); [plate('arm', [shift([(-3, 0), (-2.2, 48), (2.2, 48), (3, 0)], X, Y, a)], -7, 3, goldp, .6) for a in (0, 120, 240)]
    for i in range(12): a = 30 * i + 15; x, y, _ = at(a, 57); lathe('w', [(0, -3.2), (2.6, -3.4), (3.2, -4.4), (3.2, -7.6)], goldp, 20, 30, (X + x, Y + y))
    lathe('roller', [(0, 1), (4, .8), (7, -1), (8, -6)], edge, 40, 30, BAL); part('spring'); q = np.linspace(0, 1, 420); tube('spring', [(X + (9 + 27 * u) * math.sin(u * 2 * math.pi * 8), Y + (9 + 27 * u) * math.cos(u * 2 * math.pi * 8), -.5) for u in q], .45, blue, 6); part(''); bridge('cock', blob([(130, -128, 10), (186, -118, 13)]), 2, 5, lines, edge); lathe('jb', [(0, 9), (4, 9.4), (5.6, 8.4), (6, 5)], ruby, 40, 30, BAL); screw(188, -118, 7, 6, 60, blue)
    # the glass and its figures
    k = matte('ink', INK, .35); off = bpy.data.materials.new('off'); off.use_nodes = True; psh(off).inputs['Base Color'].default_value = hexc(INK); psh(off).inputs['Alpha'].default_value = .055; z = ZG
    T = lambda t, x, y, s, m=k, f='dseg7_700', al='CENTER', dz=0.: text(t, x, y, z + dz, s, m, f, .25, .05, 0., 1, al); part('glass'); plate('pane', [disc(225.5, n=200)], z - 3.4, 2.8, pane('pane', '#f4f8f7', .9), .5); C = (-141, -52, 52, 141)
    for i, x in enumerate(C): T('8', x, 6, 108, off, dz=-.3); (i < 3) and T('100'[i], x, 6, 108)
    part('old'); T('8', C[3], 6, 108); part('new'); T('9', C[3], 6, 108); part('colon'); [plate('dot', [shift(rr(13, 13, 1.5), 0, y, 0)], z - .2, .5, k, .05) for y in (31, -19)]; part('')
    for s, t, x, y in FIELDS: w = {1: 26, 2: 52, 3: 66, 4: 96}[len(t.replace('°', ''))]; g = (24 + 6 + w) / 2; sign(s, x - g + 12, y, z - .2, 25, k, .5, .05); T('8' * len(t.replace('°', '')), x + g - w / 2, y, 30, off, dz=-.3); T(t.replace('°', ''), x + g - w / 2, y, 30); t[-1] == '°' and plate('deg', [disc(4., x + g + 5, y + 11, 24), disc(2.1, x + g + 5, y + 11, 24)], z - .2, .5, k, .05); s == 'drop' and text('%', x + g + 11, y - 3, z, 22, k, 'outfit_600', .25, .05)
    for y in (76, -58): plate('rule', [rr(330 if y > 0 else 340, 1.6, .3, 0, y)], z - .2, .5, k, .05)
    for x, y0, y1 in ((-59, 92, 124), (59, 92, 124), (-59, -100, -68), (59, -100, -68)): plate('rule', [rr(1.4, y1 - y0, .3, x, (y0 + y1) / 2)], z - .2, .5, k, .05)
    T('WED 17 JUN', 0, 158, 23, k, 'dseg14_700'); sign('event', -72, -133, z - .2, 24, k, .5, .05); text('Lunch', -26, -133.5, z, 22, k, 'outfit_600', .25, .05); T('12:30', 46, -133, 22)
    for a in (45, 135, 225, 315): x, y, _ = at(a, 219); lathe('post', [(0, z + 3.6), (3.8, z + 3.4), (5.4, z + 2), (5.4, -20)], edge, 40, 30, (x, y)); plate('slot', [shift(rr(8.5, 1.4, .1), x, y, a + 20)], z + 3.5, .2, dark, .05)
    studio(.95, 15, (1, .97, .94), 58)


def pose(n):
    a = 150 * math.sin(2 * math.pi * n.t * 1.5) if n.i is not None else 28; move('balance', a=a, about=BAL); move('spring', a=a * .35, k=1 + .05 * math.sin(2 * math.pi * n.t * 1.5), about=BAL); st = math.floor(n.t * 3 + .5) + ease(((n.t * 3 + .5) % 1) / .25)
    move('w4', a=st * 12, about=(62, -128)); move('w3', a=-st * 3, about=(-58, -152)); move('w1', a=st * .9, about=(142, 62)); move('w2', a=-st * .5, about=(-150, 60)); move('colon', show=n.f < .55); move('old', show=n.new < 0 or n.i is None); move('new', show=n.new >= 0 and n.i is not None)
