"""COLOUR WORKS, second drawing: fine watchmaking. One great steel wheel with very fine teeth stands in the middle and turns five dials. Only the rim of each dial wheel is anodised in its own colour: steps blue, heart coral, weather saffron, battery green, rain violet. A calm frosted ivory ground with polished edges, three real levels. The black hands stand high above."""
exec(open(os.path.join(HERE, 'info_r1_kit.py'), encoding='utf8').read(), globals())
LEAN, SWING, GLOW, EXP = 8., 40., .0, .34
GROUND, FLOOR, INKC, BODY = [((.97, .945, .885), (.52, .52, .53), '#101319', STEEL), ((.80, .81, .83), (.20, .21, .24), '#0c1017', STEEL), ((.93, .76, .66), (.40, .33, .31), '#1d1012', STEEL), ((.13, .135, .15), (.05, .05, .055), '#e9e4d8', STEEL)][look]
COL = dict(blue=(.02, .16, .62), coral=(.86, .10, .07), saffron=(.95, .47, .03), green=(.02, .42, .26), violet=(.33, .12, .62)); RB, RC, HUB = 66., 67.5, 133.5; NB, NC = 132, 135; F = 'barlow_condensed_semibold'
TR = [('steps', 0, '6,432', .643, 'blue'), ('heart', 72, '68', .33, 'coral'), ('sun', 144, '21°', .60, 'saffron'), ('battery', 216, '78%', .78, 'green'), ('drop', 288, '10%', .10, 'violet')]


def anod(n, c): m = mat(n, c, .20, .85, Coat_Weight=.35, Coat_Roughness=.05); return glow_(m, c, .22)


def rosette(rc, rb):
    """one opening under all wheels: the middle circle and five round it"""
    a1 = math.degrees(math.acos((HUB ** 2 + rc ** 2 - rb ** 2) / (2 * HUB * rc))); b1 = math.degrees(math.acos((HUB ** 2 + rb ** 2 - rc ** 2) / (2 * HUB * rb))); O = []
    for i in range(5):
        a = 72 * i; x, y = at(a, HUB)[:2]; O += [at(t, rc)[:2] for t in np.linspace(a - 72 + a1 + 1.2, a - a1 - 1.2, 10)] + [(x + p, y + q) for p, q in (at(t, rb)[:2] for t in np.linspace(a - 180 + b1 + 1.2, a + 180 - b1 - 1.2, 150))]
    return O


def ruby(x, y, z, r): lathe('stone', [(0, z), (r * .26, z - .2), (r * .42, z + .5), (r * .8, z + .5), (r, z - .2), (r, z - 4)], RUBY, 64, 30, (x, y)); lathe('chaton', [(r, z - .6), (r + .5, z + .5), (r + 1.7, z + .5), (r + 2.3, z - .3), (r + 2.3, z - 5)], GOLDM, 64, 30, (x, y))
def screw(x, y, z, r, a): plate('head', [disc(r, x, y, 64), shift(rr(r * 1.5, r * .26, .1), x, y, a)], z - 2, 3.4, BLUE, .5, 3); plate('slot', [disc(r * .9, x, y, 48)], z - 2, 2.2, matte('slotm', '#04060e', .5), .05); lathe('sink', [(r, z - 2), (r + .7, z - .4), (r + 2.4, z + .1), (r + 2.6, z - 1.5)], POL, 64, 30, (x, y))


def build():
    global RUBY, GOLDM, BLUE, POL
    POL = metal('pol', BODY, .07); RUBY = glow_(mat('ruby', '#c80f38', .04, 0., Coat_Weight=1.), '#ff1a48', .12); GOLDM = metal('gold', (1., .74, .38), .12); BLUE = metal('blued', (.02, .07, .42), .12); ink = mat('ink', INKC, .4, 0., Specular_IOR_Level=.3); lac = mat('lac', '#07090d' if look != 3 else '#f2eee4', .16, 0., Coat_Weight=1., Coat_Roughness=.03)
    hm = handmat('handm', '#06080c' if look != 3 else '#f2eee4', .30, .22); ground = glow_(frost('ground', GROUND, .46, .30, 160., .10), GROUND, .10); floor = spun('floor', FLOOR, 0, 0, .34, .25, .6); st = glow_(cut('steel', BODY, .26, .07, 'blast', 0, .10), BODY, .16); white = mat('white', '#fdfaf2' if look != 3 else '#17181b', .5, 0., Coat_Weight=.25, Coat_Roughness=.2); glow_(white, '#fffaf0' if look != 3 else '#000000', .16)
    part('base'); plate('floor', [disc(207, n=300)], -34, 3, floor, .1); H = [rosette(71.5, 70.2)]; plate('ground', [disc(207, n=400)] + H, -16, 12, ground, 1.9, 5)
    plate('step', [disc(207, n=300)] + [rosette(75.5, 74.2)], -26, 8, frost('ground2', tuple(q * .80 for q in GROUND), .42, .3, 160., .1), 1.4, 4)
    for a in (36, 108, 252, 324): x, y = at(a, 178)[:2]; screw(x, y, -3.6, 6.6, 20 + a * 1.7)
    put('WED 17', 0, -186, 19.5, ink, -4.3, 'din', thick=.5, bevel=.1, gap=.03)
    # the minute ring, the case
    lathe('lip', [(204.4, -14), (204.4, -1.4), (205.2, 0), (206.6, .4), (207.6, -.6)], POL, 480, 30); lathe('track', [(207.2, -3), (207.2, -1.), (229, 1.6), (229, -6)], white, 480, 30)
    lathe('case', [(228, -2), (228, 4.4), (228.8, 5.8), (230.2, 6.4), (231.4, 5.6), (232, 4.2)] + [(236.2 + 4.2 * math.sin(t), 2.4 + 5.6 * math.cos(t)) for t in np.linspace(-1.35, 1.5, 22)] + [(240.8, -14)], POL, 480, 38)
    for i in range(60):
        if i % 5: q = shift(rr(1.3, 7.6, .4, 0, 221.6), 0, 0, i * 6); plate('m', [q], .2, .9, ink, .1)
        else:
            for dx in ((-4.6, 4.6) if i == 0 else (0,)): q = lambda w, L: [shift([p], 0, 0, i * 6)[0] for p in rr(w, L, .5, dx, 214.6)]; loft('bar', [(q(6.4, 19), -1), (q(6.4, 19), 2.6), (q(2.4, 15), 4.6)], lac, 0., 1, 1)
    # the great wheel in the middle, on a smaller gold wheel that you see through its spokes
    part('gold'); plate('gw', [teeth(41, 82, 2.6), disc(31, n=120)] , -28, 3, GOLDM, .5, 3); plate('gs', [disc(32.4, n=120)] + spokes(28, 7, 4, 3., 3.6, 3., 20), -28, 2.6, GOLDM, .6, 3)
    part('centre'); plate('wheel', [teeth(RC, NC, 2.9), disc(RC - 7.6, n=240)], -13, 4.6, st, .5, 3); plate('spokes', [disc(RC - 6.2, n=240)] + spokes(RC - 9.6, 13, 5, 3.4, 5.4, 6.), -13.6, 4.2, st, 1.05, 4); lathe('groove', [(RC - 6.4, -8.6), (RC - 6., -8.), (RC - 5.4, -8.), (RC - 5., -8.6)], POL, 360, 0); lathe('boss', [(13, -10), (13, -7.4), (11.8, -6.2), (7, -6)], POL, 96, 30)
    for i, (s, a, t, v, k) in enumerate(TR):
        x, y = at(a, HUB)[:2]; c = COL[k]; m = anod(k, c)
        part(f'big{i}'); plate('wheel', [shift(teeth(RB, NB, 2.9), x, y), disc(RB - 4.4, x, y, 240)], -13, 5, st, .5, 3); lathe('rim', [(RB - 4.6, -8.6), (RB - 5.0, -6.4), (RB - 6.0, -5.4), (RB - 11.4, -4.0), (RB - 12.2, -4.2), (RB - 12.6, -5.4), (RB - 12.6, -14)], m, 360, 26, (x, y))
        for j in range(12): p = at(j * 30, RB - 8.7)[:2]; lathe('pin', [(1.5, -6), (1.5, -4.0), (1.1, -3.5), (0, -3.4)], POL, 20, 30, (x + p[0], y + p[1]))
        part(f'dial{i}'); lathe('hoop', [(50.4, -14), (50.4, -5.6), (51.2, -4.2), (52.2, -4.0), (53, -4.8), (53, -14)], POL, 240, 30, (x, y)); plate('disc', [disc(50.8, x, y, 200)], -9.4, 2., white, .1); zt = -7.5; col_ = glow_(mat(f'c{i}', c, .3, 0., Coat_Weight=1., Coat_Roughness=.04), c, .10)
        for j in range(21): p = -135 + 13.5 * j; plate('t', [shift(rr(1.5 if j % 5 == 0 else .8, 6 if j % 5 == 0 else 3.6, .2, 0, 46.2 if j % 5 == 0 else 47.4), x, y, p)], zt, .35, ink, .05)
        sign(s, x, y + 20, zt, 26 if s in ('battery', 'steps') else 24, col_, .8, .2); text(t, x + (3 if '°' in t else 0), y - 9.5, zt + .2, 42 if len(t) > 4 else 49, ink, F, .3, .12, .05)
        part(f'nd{i}'); plate('needle', [shift([(-4.6, 32), (4.6, 32), (0, 46)], x, y, -135 + 270 * v)], zt + 2.6, 1.8, col_, .5, 3)
    edge = POL if look != 3 else mat('edge', '#0a0b0d', .2, 0., Coat_Weight=1.); part('hour'); blade(116, 15., 15, 6.2, hm, 26, .34, .60, .46, edge, 1.5, None); part('min'); blade(194, 12., 24, 6.2, hm, 32, .34, .60, .46, edge, 1.4, None)
    lum = glow_(mat('lum', '#fffdf6' if look != 3 else '#0c0d10', .4, 0., Coat_Weight=.5), '#ffffff', .12)
    for p, L, w, z in (('hour', 114, 12.6, 15), ('min', 192, 10., 24)): part(p); plate('lum', [[(-1.3, L * .30), (-1.7, L * .38), (-.7, L * .78), (.7, L * .78), (1.7, L * .38), (1.3, L * .30)]], z + 4.4, 2.3, lum, .3, 2)
    part('hub'); lathe('hub', [(14, 16), (14, 31), (12.8, 32.4), (6.6, 32.8)], lac, 96, 30); ruby(0, 0, 33.2, 4.6)
    part('sec'); red = gloss('red', '#e8402a', .05); plate('needle', [[(-1.5, -52), (1.5, -52), (1.2, 0), (.5, 203), (-.5, 203), (-1.2, 0)]], 34.5, 1.4, red, .4, 3); lathe('scap', [(4.2, 32.8), (4.2, 36.6), (3.4, 37.2), (0, 37.3)], POL, 64, 30); plate('tail', [disc(5.4, 0, -44, 48), disc(3., 0, -44, 48)], 34.2, 1.9, red, .5, 3)
    part(''); glints(1.6, 120.); sky('#101114', '#c9ccd2', .72); lamp(316, 44, (1.7, 1.7), 40., (1, .965, .91), see='matt'); lamp(130, 60, (8, 8), 1.6, (.90, .95, 1), see='matt')
    for az, el, w, h, k, c in ((318, 42, 4.6, 4.2, 4.4, (1, .97, .93)), (325, 73, 4.4, 2.4, 1.8, (1, .97, .93)), (330, 62, 6, .5, 14, (1, .98, .95)), (104, 38, 4.6, 2.2, 1.6, (.88, .94, 1)), (140, 50, 7, .5, 8, (1, 1, 1)), (215, 34, 5, 1., 3., (1, .95, .9))): lamp(az, el, (w, h), k, c, see='shine')


def pose(n):
    b = n.i is None; mi = n.minute if b else 48 + (6 * (ease(n.new / .35) + .10 * spring(n.new - .3, 3., 6.)) if n.new >= 0 else 0.); glint(n, 980., 1330.)
    move('hour', n.hour); move('min', mi); move('sec', n.tick * 6 + 6 * ease(n.f / .16) - 6 if not b else n.second); c0 = n.t * 6. + (8 * 360 / NC * (ease(n.new / .26) + .05 * spring(n.new - .22, 5., 8.)) if n.new > 0 and not b else 0.); move('centre', c0); move('gold', -c0 * 1.6)
    for i, (s, a, t, v, k) in enumerate(TR):
        x, y = at(a, HUB)[:2]; frac = ((a - c0) * NC / 360) % 1; r = a + 180 - 360 / NB * (.5 - frac); r -= 0; turns = c0 * NC / NB; base = -turns; per = 360 / NB; r = base + ((r - base + per / 2) % per - per / 2); move(f'big{i}', r, about=(x, y))
        nd = 0. if b else ((4 * n.pulse if s == 'heart' else 0) + 9 * spring(n.new - .10 * i, 2.2, 3.) + 3. * late(n, .1)); move(f'nd{i}', nd, about=(x, y))
