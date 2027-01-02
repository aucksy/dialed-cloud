"""DAYLIGHT, second drawing: an open chronograph on a table in the morning sun. A thick plate of frosted white gold with polished edges, deep wells, a great slow balance wheel of polished gold with a blue hair spring, two gold wheels in their windows. A warm patch of sun with a clear edge lies over it. Broad hands of blued steel."""
exec(open(os.path.join(HERE, 'info_r1_kit.py'), encoding='utf8').read(), globals())
LEAN, SWING, GLOW, EXP = 9., 13., .0, .22
PLATE, FLOORC, BLUEC, INKC, DIALC = [((.82, .81, .79), (.30, .305, .33), (.012, .055, .36), '#0d1838', '#fdfbf5'), ((.55, .57, .61), (.12, .125, .14), (.86, .88, .92), '#eef0f4', '#14161b'), ((.96, .76, .64), (.36, .30, .29), (.10, .02, .05), '#2c0d16', '#fffaf5'), ((.93, .74, .42), (.30, .25, .20), (.02, .10, .09), '#0c231e', '#fffaf0')][look]
W3, WS, BAL = 59., 35., 87.; WELL = [('heart', 22, 127, W3, '68', .33), ('steps', 110, -62, W3, '6,432', .643), ('battery', -127, 62, W3, '78%', .78)]; SMALL = [('sun', 42, -157, '21°'), ('date', 138, 46, '17')]; BX, BY = -66., -84.; F = 'jost_600'; WHEELS = []; ARM = 38.


def ruby(x, y, z, r): lathe('stone', [(0, z), (r * .26, z - .2), (r * .42, z + .5), (r * .8, z + .5), (r, z - .2), (r, z - 4)], RUBY, 64, 30, (x, y)); lathe('chaton', [(r, z - .6), (r + .6, z + .6), (r + 2., z + .6), (r + 2.7, z - .3), (r + 2.7, z - 5)], GO, 64, 30, (x, y))
def screw(x, y, z, r, a): plate('head', [disc(r, x, y, 64), shift(rr(r * 1.5, r * .26, .1), x, y, a)], z - 2, 3.6, BL, .55, 3); plate('slot', [disc(r * .9, x, y, 48)], z - 2, 2.2, matte('slotm', '#04060e', .5), .05); lathe('sink', [(r, z - 2), (r + .8, z - .4), (r + 2.8, z + .1), (r + 3., z - 1.5)], POL, 64, 30, (x, y))


def sunray(n, c, x, y):
    """deep enamel over a metal ground with fine circles"""
    m = spun('well' + n, c, x, y, .34, .25, .7); p = psh(m); p.inputs['Metallic'].default_value = .6; p.inputs['Coat Weight'].default_value = 1.; p.inputs['Coat Roughness'].default_value = .04; return m


def build():
    global RUBY, GO, BL, POL
    POL = metal('pol', (.97, .96, .94), .06); GO = glow_(metal('gold', (1., .74, .34), .15), '#ffbe58', .16); gob = glow_(cut('goldb', (1., .74, .34), .26, .08, 'blast', 0, .12), '#ffbe58', .14); BL = metal('blued', BLUEC, .13); BH = handmat('bluehand', (.006, .022, .17) if look == 0 else BLUEC, .55, .02); RUBY = glow_(mat('ruby', '#c80f38', .04, 0., Coat_Weight=1.), '#ff1a48', .15); ink = mat('ink', INKC, .4, 0., Specular_IOR_Level=.3); en = mat('enamel', DIALC, .28, 0., Coat_Weight=1., Coat_Roughness=.03)
    pl = frost('plate', PLATE, .44, .42, 130., .07); stripes(pl); wall = frost('wall', tuple(q * .9 for q in PLATE), .36, .2, 130., .10); floor = spun('floor', FLOORC, BX, BY, .32, .3, .6)
    WE = [(.008, .030, .150), (.70, .71, .74), (.16, .010, .035), (.008, .075, .060)][look]; WI = glow_(mat('wellink', ['#fff6e2', '#14161b', '#fff2ea', '#fff4dc'][look], .4, 0., Specular_IOR_Level=.3), ['#fff6e2', '#14161b', '#fff2ea', '#fff4dc'][look], .16)
    part('base'); plate('floor', [disc(206, n=300)], -88, 4, floor, .1); holes = [disc(r, x, y, 240) for _, x, y, r, *_ in WELL] + [disc(WS, x, y, 160) for _, x, y, _ in SMALL] + [disc(BAL, BX, BY, 300)] + [disc(r, x, y, 180) for x, y, r in WHEELS]
    plate('plate', [disc(206, n=480)] + holes, -22, 22, pl, 2.8, 6); plate('under', [disc(206, n=300)] + [disc(BAL + 1.5, BX, BY, 240)] + [disc(r + 1.5, x, y, 160) for x, y, r in WHEELS], -84, 64, wall, .5)
    # the wells: enamel far down, a polished step in the wall
    for s, x, y, r, t, v in WELL:
        plate('disc', [disc(r + .5, x, y, 200)], -23, 4, sunray(s, WE, x, y), .1); lathe('step', [(r - 4.4, -20), (r - 4.4, -16.4), (r - 3.6, -15.2), (r - .8, -15.2), (r + .2, -16)], POL, 240, 30, (x, y)); zt = -18.9
        for j in range(31): p = -135 + 9 * j; b = j % 5 == 0; plate('t', [shift(rr(1.7 if b else .9, 6.6 if b else 3.8, .2, 0, 49.6 if b else 51), x, y, p)], zt, .35, WI, .05)
        sg = WI if s != 'heart' else glow_(gloss('hred', '#ff5a4e', .04), '#ff5a4e', .1); sign(s, x, y + 23, zt, 25, sg, .8, .2); text(t, x + (1 if '%' in t else 0), y - 13, zt + .2, 41 if len(t) < 4 else 36, WI, F, .3, .12, .1)
        part(f'n_{s}'); plate('needle', [shift([(-1.2, 40), (1.2, 40), (.55, 52.5), (-.55, 52.5)], x, y, -135 + 270 * v)], -14, 1.5, GO, .45, 3); plate('tip', [shift([(-4.6, 39.5), (4.6, 39.5), (0, 51.5)], x, y, -135 + 270 * v)], -14, 1.7, GO, .5, 3); part('base')
    for s, x, y, t in SMALL:
        plate('disc', [disc(WS + .5, x, y, 160)], -17, 4, sunray(s, WE, x, y), .1); lathe('step', [(WS - 3., -14), (WS - 3., -10.6), (WS - 2.4, -9.8), (WS - .6, -9.8), (WS + .2, -10.6)], POL, 180, 30, (x, y))
        if s == 'date': text('WED', x, y + 13.5, -12.8, 17.5, WI, F, .3, .1, .1); text(t, x, y - 8, -12.8, 37, WI, F, .3, .12, .1)
        else: sign(s, x, y + 14, -12.9, 21, WI, .8, .2); text(t, x + 3, y - 10, -12.8, 34, WI, F, .3, .12, .1)
    # two gold wheels in their windows
    for i, (x, y, r) in enumerate(WHEELS):
        part(f'w{i}'); plate('wheel', [shift(teeth(r - 5, 64, 3.2), x, y), disc(r - 11.4, x, y, 160)], -34, 4, gob, .5, 3); plate('spokes', [disc(r - 10.4, x, y, 160)] + [shift(q, x, y) for q in spokes(r - 13.2, 6.4, 5, 2.4, 3.6, 3.)], -34.4, 3.6, gob, .8, 4); plate('pinion', [shift(teeth(5.6, 11, 2.2), x, y)], -32, 6, POL, .4); part('base'); plate('bar', [shift(roundpoly([(-3.4, -r - 1), (3.4, -r - 1), (3.4, r + 1), (-3.4, r + 1)], .4), x, y, 135)], -25, 5, pl, 1.2, 4); lathe('eye', [(8.4, -24), (8.4, -19.6), (7.4, -18.6), (5, -18.6)], POL, 90, 30, (x, y)); ruby(x, y, -18.4, 3.2)
    # the balance: a heavy gold ring with screws, three arms, a blue spring
    part('bal'); R = 74.; ring = plate('ring', [disc(R, BX, BY, 360), disc(R - 9.6, BX, BY, 360)], -40, 10, GO, 2.6, 6); plate('arms', [disc(R - 8.6, BX, BY, 240)] + [shift(q, BX, BY) for q in spokes(R - 11.4, 11, 3, 6., 8.4, 7.)], -37.6, 5, gob, 1.3, 5)
    for i in range(18):
        a = i * 20 + 10; p, q = at(a, R - .6, -35), at(a, R + 6.6, -35); tube('weight', [(BX + p[0], BY + p[1], -35), (BX + q[0], BY + q[1], -35)], 2.7, GO, 24); q1, q2 = at(a, R + 6.5), at(a, R + 7.6); tube('head', [(BX + q1[0], BY + q1[1], -35), (BX + q2[0], BY + q2[1], -35)], [2.6, 1.7], POL, 24)
    for i in range(6): p = at(i * 60 + 30, R - 4.8)[:2]; lathe('pin', [(2.3, -31), (2.3, -28.8), (1.7, -28), (0, -28)], POL, 32, 30, (BX + p[0], BY + p[1]))
    part('esc'); plate('esc', [shift([at((i + u) * 24, r_)[:2] for i in range(15) for u, r_ in ((0, 47), (.12, 57), (.2, 57), (.42, 47))], BX, BY), disc(41, BX, BY, 160)], -70, 3.4, POL, .5, 3); plate('escs', [disc(42, BX, BY, 160)] + [shift(q, BX, BY) for q in spokes(39, 8, 4, 3.4, 5., 5.)], -70, 3., POL, .7, 3); part('bal')
    lathe('roller', [(10.5, -34), (10.5, -30), (9, -29), (0, -29)], POL, 96, 30, (BX, BY)); global HAIR; HAIR = []
    t = np.linspace(0, 1, 2200); part('hair'); rad = 11 + 33 * t; b = t * 2 * math.pi * 8.; tube('hair', np.stack([BX + rad * np.sin(b), BY + rad * np.cos(b), np.full(2200, -25.5)], 1), .52, metal('hairm', (.02, .10, .60), .16), 8)
    part('base'); arm = roundpoly([(-9, -BAL - 9), (9, -BAL - 9), (6.2, -30), (8.6, 0), (6, 9), (-6, 9), (-8.6, 0), (-6.2, -30)], [2, 2, 14, 8, 6, 6, 8, 14]); plate('cock', [shift(arm, BX, BY, ARM)], -17.6, 9, frost('cock', PLATE, .30, .2, 130., .05), 2.4, 6); ruby(BX, BY, -8.2, 5.4); lathe('eye', [(9.6, -10), (9.6, -8.6), (9.0, -8.), (7.8, -8.)], GO, 90, 30, (BX, BY)); q = at(180 + ARM, 74); screw(BX + q[0], BY + q[1], -8.4, 5., 30)
    for x, y, a in ((-76, 158, 50), (98, -150, 10)): screw(x, y, -.2, 5.4, a)
    # outside: enamel minutes, blued bars, a case of white gold
    lathe('lip', [(203.6, -10), (203.6, 1.6), (204.6, 3.2), (206.4, 3.6), (207.6, 2.6)], POL, 480, 30); lathe('track', [(207, 0), (207, 2.4), (230, 4.2), (230, -4)], en, 480, 30)
    lathe('case', [(229, 0), (229, 6.6), (229.8, 8), (231.2, 8.6), (232.4, 7.8), (233, 6.4)] + [(236.7 + 3.9 * math.sin(t), 4.4 + 5.6 * math.cos(t)) for t in np.linspace(-1.35, 1.5, 22)] + [(240.8, -14)], POL, 480, 38)
    for i in range(60):
        if i % 5: plate('m', [shift(rr(1.4, 8, .4, 0, 222), 0, 0, i * 6)], 3., .9, ink, .1)
        else:
            for dx in ((-5.2, 5.2) if i == 0 else (0,)): L = 26 if i % 15 else 30; q = lambda w, L: [shift([p], 0, 0, i * 6)[0] for p in rr(w, L, .5, dx, 226 - L / 2)]; loft('bar', [(q(7.4, L), 1), (q(7.4, L), 6.4), (q(3., L - 4.4), 8.6)], BL, 0., 1, 1)
    lum = glow_(mat('lum', DIALC, .4, 0., Coat_Weight=.5), DIALC, .10)
    for p, L, w, z, tl in (('hour', 100, 13., 13, 28), ('min', 196, 10.4, 22, 34)): part(p); blade(L, w, z, 6.6, BH, tl, .36, .60, .46, POL, 1.3, None); plate('lum', [[(-2.2, L * .24), (-3.4, L * .36), (-1., L * .80), (1., L * .80), (3.4, L * .36), (2.2, L * .24)]], z + 5., 2.2, lum, .3, 2)
    part('hub'); lathe('hub', [(15, 12), (15, 29.4), (13.6, 31), (8, 31.4)], BL, 96, 30)
    part('sec'); red = gloss('red', '#ee4a24', .05); plate('needle', [[(-1.7, -54), (1.7, -54), (1.3, 0), (.55, 206), (-.55, 206), (-1.3, 0)]], 33, 1.5, red, .45, 3); plate('tail', [disc(6.2, 0, -46, 48), disc(3.4, 0, -46, 48)], 32.7, 2., red, .5, 3); lathe('scap', [(8.6, 30), (8.6, 33.4), (7.6, 34.6), (4.6, 35), (4.2, 36.2), (0, 36.4)], GO, 72, 30)
    # the light: a window. The patch of sun is a slanted pane with one bar
    part(''); pane_ = [(-60, 330), (300, 330), (160, -330), (-200, -330)]; c = np.array([-6., -14.]); PL = lambda u0, u1: [tuple((1 - u) * ((1 - v) * np.array(pane_[0]) + v * np.array(pane_[3])) + u * ((1 - v) * np.array(pane_[1]) + v * np.array(pane_[2]))) for u, v in ((u0, 0), (u1, 0), (u1, 1), (u0, 1))]
    window_light([PL(.0, 1.5)], 300., 315., 42.); sun(315, 42, 5.4, (1, .85, .62), .35)
    sky('#4d5a70', '#c8d9f6', .52); lamp(130, 60, (8, 8), 1.3, (.84, .91, 1), see='matt')
    for az, el, w, h, k, c in ((320, 44, 4.6, 4.2, 4.2, (1, .95, .86)), (330, 64, 6, .6, 13, (1, .97, .92)), (104, 38, 4.6, 2.2, 1.9, (.82, .91, 1)), (190, 40, 5, 1.6, 2.4, (1, .90, .78)), (140, 52, 6, .5, 8, (1, .98, .95))): lamp(az, el, (w, h), k, c, see='shine')


def pose(n):
    b = n.i is None; mi = n.minute if b else 48 + (6 * (ease(n.new / .35) + .10 * spring(n.new - .3, 3., 6.)) if n.new >= 0 else 0.)
    move('hour', n.hour); move('min', mi); move('sec', n.second); sw = 112 * math.sin(2 * math.pi * .5 * n.t + .5); move('bal', sw, about=(BX, BY)); br = 1 + .045 * sw / 112; move('esc', n.tick * 12 + 12 * ease(n.f / .12), about=(BX, BY)); move('hair', sw * .45, about=(BX, BY), k=(br, br, 1))
    for i, (p, x, y, *_) in enumerate(WELL): move(f'n_{p}', 0. if b else ((5 * n.pulse if p == 'heart' else 0) + 10 * spring(n.new - .08 * i, 2.4, 3.) + 4 * late(n, .10)), about=(x, y))
