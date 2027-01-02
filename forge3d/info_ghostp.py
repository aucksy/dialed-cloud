"""GHOST, taken apart for the watch (from info_ghost.py). Changed: the two small wheels have teeth of the same size as the large ones and lie in them, so that they can turn together. full - bare = the true shadow of the figures."""
LEAN, SWING, GLOW, EXP = 16., 34., 0., .42
BAL = (0, -146)
W1, W2 = (-124, -112, 60., 60), (122, -116, 54., 55)


def fits_(A, n, k, toward):
    """the wheel with n teeth that lies beside A in the direction of the point `toward`, its tips k deep in the gaps of A"""
    r = A[2] * n / A[3]; d = A[2] + r - k; q = math.hypot(toward[0] - A[0], toward[1] - A[1]); return (A[0] + d * (toward[0] - A[0]) / q, A[1] + d * (toward[1] - A[1]) / q, r, n)


W3, W5 = fits_(W1, 25, 2.6, (-64, -176)), fits_(W2, 24, 2.4, (68, -178))


def mesh_at(A, B):
    """how far B is turned at the start so that a gap of B stands where a tooth of A is"""
    f = math.degrees(math.atan2(B[0] - A[0], B[1] - A[1])); u = (f / (360 / A[3])) % 1; return (f + 180) - (.5 - u) * 360 / B[3]


ZG = 40.                                                                            # the height of the glass
METAL, WARM, INK = [((.90, .90, .905), (1., .74, .40), '#0b0d10'), ((.96, .64, .50), (.90, .90, .92), '#120c0a'), ((.34, .55, .84), (1., .74, .40), '#05070a'), ((.99, .80, .44), (.88, .88, .9), '#0d0b06')][look]
FIELDS = [('steps', '6432', -112, 90), ('drop', '10', 16, 90), ('battery', '78', 124, 90), ('heart', '68', -100, 135), ('sun', '21°', 2, 135), ('mail', '2', 92, 135)]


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


def stripes(n, color):
    """fine metal with wide soft stripes that catch the light in turn"""
    m = mat(n, color, .27, .50); c, q, w = node(m, 'TexCoord'), node(m, 'Mapping'), node(m, 'TexWave', wave_type='BANDS', bands_direction='X', wave_profile='TRI'); q.inputs['Rotation'].default_value = (0, 0, math.radians(32)); w.inputs['Scale'].default_value = .86; link(m, c.outputs['Object'], q.inputs[0]); link(m, q.outputs[0], w.inputs['Vector']); bump(m, w.outputs[1], .0052, 1.); return m


def build():
    lines = stripes('lines', METAL); fine = brushed('fine', tuple(q * .20 for q in METAL), .34, True, .35); edge = metal('edge', METAL, .09); gold = brushed('gold', WARM, .17, True, .2); goldp = metal('goldp', WARM, .13); blue = metal('blue', (.04, .12, .60), .12); ruby = mat('ruby', '#c1123f', .05, 0., Coat_Weight=1.); dark = matte('dark', '#3a3d42', .6)
    part('floor'); plate('base', [disc(236)], -34, 6, fine, .4); part('top'); lathe('case', [(226, -34), (226, 18), (228, 21), (233, 23), (238, 22), (240.5, 19), (241, -34)], brushed('case', METAL, .22, True), 360)
    # one calm bridge carries all figures; below it the works lie open
    e, R, y0 = 74., 222., -73.; a0 = math.degrees(math.acos(y0 / R)); a1 = math.degrees(math.acos((y0 - BAL[1]) / e)); top = [at(a, R)[:2] for a in np.linspace(-a0, a0, 220)]; arc = [(BAL[0] + e * math.sin(math.radians(a)), BAL[1] + e * math.cos(math.radians(a))) for a in np.linspace(a1, -a1, 90)]; bridge('b1', top + arc, -6, 8, lines, edge)
    gear('w1', *W1[:3], W1[3], gold, -20, 4, 5); gear('w3', *W3[:3], W3[3], metal('esc', (.86, .87, .9), .16), -20, 3.6, 5, .2, .72); gear('w2', *W2[:3], W2[3], gold, -20, 4, 5); gear('w5', *W5[:3], W5[3], gold, -20, 3.6, 4)
    for x, y, r in ((-203, 14, 8), (203, 14, 8), (-124, -112, 7), (122, -116, 7), (*W3[:2], 5)): part('top' if y > 0 else 'pins'); z = 3.2 if y > 0 else -12.; lathe('jewel', [(0, z + .2), (r * .35, z), (r * .5, z + .7), (r, z + .4), (r, z - 9)], ruby, 48, 30, (x, y)); lathe('chaton', [(r, z + .2), (r + 1.4, z + 1), (r + 3.6, z + .8), (r + 4.4, z - .6), (r + 4.4, z - 9)], goldp, 48, 30, (x, y))
    part('top')
    for i, (x, y) in enumerate(((-203, -46), (203, -46), (-186, 104), (186, 104), (0, 206))): screw(x, y, 3., 7.6, 25 + 47 * i, blue)
    # the balance: ring, arms, small screws, the spring
    part('balance'); X, Y = BAL; lathe('ring', [(54, -13), (54, -6), (55, -5), (61, -5), (62, -6), (62, -13)], goldp, 160, 30, BAL); [plate('arm', [shift([(-3.4, 0), (-2.4, 55), (2.4, 55), (3.4, 0)], X, Y, a)], -11, 3.4, goldp, .6) for a in (0, 120, 240)]
    for i in range(12): a = 30 * i + 15; x, y, _ = at(a, 64); lathe('w', [(0, -6.2), (2.8, -6.4), (3.4, -7.4), (3.4, -10.6)], goldp, 20, 30, (X + x, Y + y))
    lathe('roller', [(0, -1), (4.5, -1.2), (8, -3), (9, -10)], edge, 40, 30, BAL); part('spring'); q = np.linspace(0, 1, 460); tube('spring', [(X + (10 + 31 * u) * math.sin(u * 2 * math.pi * 8), Y + (10 + 31 * u) * math.cos(u * 2 * math.pi * 8), -3.) for u in q], .55, blue, 6)
    part('cock'); bridge('cock', blob([(X, Y, 11), (X + 72, Y - 44, 13)]), 0, 5, edge, edge); lathe('jb', [(0, 7), (4, 7.4), (5.6, 6.4), (6, 3)], ruby, 40, 30, BAL); screw(X + 72, Y - 44, 5.4, 6.4, 60, blue)
    # the glass and its figures
    k = matte('ink', INK, .35); off = bpy.data.materials.new('off'); off.use_nodes = True; psh(off).inputs['Base Color'].default_value = hexc(INK); psh(off).inputs['Alpha'].default_value = .05; z = ZG
    T = lambda t, x, y, s, m=k, f='dseg7_700', al='CENTER', dz=0.: text(t, x, y, z + dz, s, m, f, .25, .05, 0., 1, al); part('pane'); plate('pane', [disc(225.5, n=200)], z - 3.4, 2.8, pane('pane', '#f6f9f8', .8), .5); part('figs'); C = (-139, -51, 51, 139)
    for i, x in enumerate(C): T('8', x, -19, 108, off, dz=-.3); (i < 3) and T('100'[i], x, -19, 108)
    T('8', C[3], -19, 108); [plate('dot', [shift(rr(13, 13, 1.5), 0, y, 0)], z - .2, .5, k, .05) for y in (26, -20)]
    for s, t, x, y in FIELDS: w = {1: 26, 2: 52, 3: 66, 4: 98}[len(t.replace('°', ''))]; g = (24 + 6 + w) / 2; sign(s, x - g + 12, y, z - .2, 26, k, .5, .05); T('8' * len(t.replace('°', '')), x + g - w / 2, y - 6.5, 31, off, dz=-.3); T(t.replace('°', ''), x + g - w / 2, y - 6.5, 31); t[-1] == '°' and plate('deg', [disc(4., x + g + 5, y + 11, 24), disc(2.1, x + g + 5, y + 11, 24)], z - .2, .5, k, .05); s == 'drop' and text('%', x + g + 11, y - 3, z, 23, k, 'sairasemicondensed_600', .25, .05)
    text('WED 17 JUN', 0, 174, z, 28, k, 'sairasemicondensed_600', .25, .05)
    part('posts')
    for a in (52, 128, 232, 308): x, y, _ = at(a, 219); lathe('post', [(0, z + 3.6), (3.8, z + 3.4), (5.4, z + 2), (5.4, -20)], edge, 40, 30, (x, y)); plate('slot', [shift(rr(8.5, 1.4, .1), x, y, a + 20)], z + 3.5, .2, dark, .05)
    sky('#0a0b0d', '#b6bac1', .9); lamp(318, 47, (1.5, 1.5), 21., (1, .965, .92), see='matt'); lamp(130, 60, (7, 7), .9, (.88, .94, 1), see='matt'); lamp(302, 70, (5, 5.6), 1.9, (1, .97, .93), see='shine'); lamp(318, 40, (4, 2.6), 3.4, (1, .97, .93), see='shine'); lamp(80, 34, (5, 1.6), 1.8, (.92, .96, 1), see='shine')


def pose(n):
    """all at rest: the watch turns them. The wheels that are driven stand so that their teeth fit"""
    for p, A, B in (('w3', W1, W3), ('w5', W2, W5)): sym = 90 if p == 'w5' else 72; move(p, a=mesh_at(A, B) % sym, about=B[:2])


_G = ('floor', 'top', 'w1', 'w2', 'w3', 'w5', 'pins', 'balance', 'spring', 'cock')
APART = dict(turn=dict(w1=5, w2=5, w3=5, w5=4, balance=9), layers=dict(
    floor=dict(parts=('floor',), clear=False, cast=('top',)),
    top=dict(parts=('top',), w=(0, -1, 1), lean=False),
    pins=dict(parts=('pins',)), spring=dict(parts=('spring',)), cock=dict(parts=('cock',)), posts=dict(parts=('posts',)),
    figs=dict(parts=('figs',)),
    pane=dict(parts=('pane',), w=(0, -1, 1), clear=False),
    still=dict(parts=_G, w=(0, -1, 1), clear=False, lean=False),
    full=dict(parts=(*_G, 'pane', 'figs', 'posts'), w=(0, -1, 1), clear=False), bare=dict(parts=(*_G, 'pane', 'posts'), w=(0, -1, 1), clear=False)))
