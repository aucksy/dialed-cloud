"""FRONT DESK: the round key rack behind the desk of a small grand hotel. Brass figures on the board are the time, the number on each heavy key tag is a fact, a letter, a card and a sun stand in the pigeonholes. Turn the wrist and all keys swing, one after the other."""
PARTS = 'APART' in globals()                                                          # taken apart for the watch (info_parts.py)
LEAN, SWING, GLOW, EXP = 10., 28., .15, .6
WOOD, BOARD, TAGS = [(('#4a2614', '#94592f'), '#12382f', ('#8f2430', '#17503f', '#f0e6d0', '#1d3a66', '#c98a24')), (('#1d1513', '#4b352b'), '#5a1622', ('#e9dcc4', '#5a1622', '#1c1c20', '#5a1622', '#e9dcc4')), (('#8a6a4a', '#cba77c'), '#e9e2d3', ('#d8694f', '#5d8f7f', '#33475e', '#e0ae45', '#9f6f8f')), (('#12161c', '#2d3642'), '#0f2340', ('#c9a24a', '#e9e4d6', '#7d1f2b', '#e9e4d6', '#c9a24a'))][look]
HOOKS = [('heart', 'heart', '68', -158, -31, 0), ('rain', 'drop', '10%', -82, -34, 1), ('steps', 'steps', '6432', 0, -37, 2), ('battery', 'battery', '78', 82, -34, 3), ('rise', 'sunrise', '5:24', 158, -31, 4)]
TAP = [2, 0, 3, 1, 4]
APART = dict(live=('words', 't?old', 't?new'), base=dict(w=(0, -1, 1), lean=False), figures=dict(make=lambda d, x, y: text(str(d), x, y, 1, 134, bpy.data.materials['bright'], 'jost_600', 3.4, 1.5, .8), at=[(-59, 44)]),
             layers=dict(colon=dict(parts=('colon',), shade=True), hooks=dict(parts=('hooks',), also=True), **{f'{k}_{h[0]}': dict(parts=(f'{k}_{h[0]}',), shade=True) for h in HOOKS for k in ('key', 'tag')}))


def drop(x, y, r, up, n=60):
    """a pear: a circle with a soft point above it"""
    t0 = math.degrees(math.acos(r / up)) if up > r else 0; P = [at(a, r) for a in np.linspace(t0, 360 - t0, n)]; P = [(p[0], p[1]) for p in P]; k = 7; tip = [(3.2 * math.sin(a), up - 3.2 + 3.2 * math.cos(a)) for a in np.linspace(-math.pi / 2 * .75, math.pi / 2 * .75, k)]; return shift(P + tip, x, y)


def build():
    dark = wood('dark', WOOD[0], WOOD[1], 0, 1., .5); up = wood('up', WOOD[0], WOOD[1], 90, 1., .5); inner = wood('inner', WOOD[0], WOOD[1], 0, 1.2, .2); board = gloss('board', BOARD, .12); brass, bright = brushed('brass', GOLD, .27, False, .18), metal('bright', (1., .80, .46), .27); steel = metal('steel', (.93, .74, .44), .2)
    ivory, ink = gloss('ivory', '#f3ead8', .1), matte('ink', '#1a1614', .5); paper = grain(matte('paper', '#f4eddf', .8), 90, .2); blue = grain(matte('blue', '#a9c0cf', .8), 90, .2); wax = gloss('wax', '#9c2230', .15)
    # the case: a floor, a brass and wood ring, two shelves, two walls; all cut by the round ring
    plate('floor', [disc(236)], -58, 3, inner, .2)
    lathe('ring', [(226, -56), (226, 3), (227.5, 5), (234.5, 5), (236, 3), (236, -56)], dark, 360); lathe('trim', [(234.5, -10), (234.5, 7.5), (236, 9.5), (239.5, 9.5), (241, 7.5), (241, -10)], brushed('trim', GOLD, .22, True), 360)
    def bar(n, x0, x1, y0, y1, m, z1=2.): plate(n, [rr(x1 - x0, y1 - y0, 1.2, (x0 + x1) / 2, (y0 + y1) / 2)], -56, 56 + z1, m, 1.)
    bar('shelf1', -204, 204, 97, 107, dark); bar('shelf2', -227, 227, -17, -7, dark); bar('wall1', -66, -59, 107, 219, up); bar('wall2', 59, 66, 107, 219, up)
    # the board with the time: bottle green, brass figures on pins
    ch = lambda y: math.sqrt(228 ** 2 - y * y); plate('board', [[(-ch(97), 97)] + [(-ch(y), y) for y in np.linspace(96, -6, 40)] + [(ch(y), y) for y in np.linspace(-6, 96, 40)] + [(ch(97), 97)]], -14, 6, board, .6)
    for i, x in enumerate((-139, -59, 59, 139)):
        for v in ('old', 'new') if i == 3 else ('old',): part(f't{i}{v}'); text(('1008', '1009')[v == 'new'][i], x, 44, 1, 134, bright, 'jost_600', 3.4, 1.5, .8)
    part('colon')
    for y in (66, 22): lathe('dot', [(0, 3), (5, 2.6), (7.6, 1), (8.6, -2), (8.6, -5)], bright, 48, 60, (0, y))
    part('')
    # the pigeonholes: letters with a seal, a card, the sun
    for k, (m, a, x, y) in enumerate(((blue, -9, -101, 153), (paper, 5, -107, 140))):
        part(f'letter{k}'); z = -34 + 10 * k; o = plate('env', [shift(rr(74, 50, 2), x, y, a)], z, 1.6, m, .4)
        for q in ((-37, 25), (37, 25)): p0, p1 = shift([q, (0, -3)], x, y, a); tube('fold', [(*p0, z + 1.7), (*p1, z + 1.7)], .55, matte('fold', '#b9ae9a', .8), 6)
        if k: X, Y = shift([(0, -3)], x, y, a)[0]; lathe('seal', [(0, z + 5), (13, z + 5), (15.5, z + 6.2), (18, z + 5), (19.5, z + 1.6)], wax, 60, 50, (X, Y)); PARTS and part('words'); text('2', X, Y + .4, z + 5, 31, matte('sealink', '#ffe9dc', .5), 'jost_600', .4, .15)
    part('card'); plate('card', [shift(rr(106, 78, 3), 0, 151, 2.5)], -30, 1.8, paper, .4); PARTS and part('words'); text('LUNCH', 0, 170, -28, 21, wax, 'jost_600', .1, .05).rotation_euler[2] = math.radians(-2.5); text('12:30', -1, 144, -28, 42, ink, 'jost_600', .1, .05).rotation_euler[2] = math.radians(-2.5)
    part('sun'); sunm = brushed('sunm', GOLD, .2, True, .2); X, Y = 106, 158
    for i in range(16): plate('ray', [shift([(-3, 14), (3, 14), (0, 25 if i % 2 else 29)], X, Y, i * 22.5)], -30, 3, sunm, .6)
    lathe('sun', [(0, -20), (7, -20.8), (13, -23.5), (16.5, -28), (17, -30)], sunm, 72, 50, (X, Y)); part(''); plate('tplate', [rr(58, 29, 3, 104, 121)], -24, 4, brass, .8); PARTS and part('words'); text('21°', 106, 121, -19.8, 28, ink, 'jost_600', .2, .1)
    # the hooks and the keys
    part('')
    for (p, s, t, x, y, c) in HOOKS:
        part(''); lathe('rose', [(0, -8), (6.5, -8), (8, -9.5), (8.5, -12)], bright, 48, 40, (x, y)); 
    plate('back', [[(-ch(y), y) for y in np.linspace(-17, -227, 60)] + [(ch(y), y) for y in np.linspace(-227, -17, 60)]], -30, 4, wood('low', ('#5a3019', '#2a1d18', '#a98a66', '#1a2129')[look], ('#a5693a', '#5b4337', '#dcbd92', '#38434f')[look], 90, .8, .3), .3)
    for i, (p, s, t, x, y, c) in enumerate(HOOKS):
        part(f'key_{p}'); a = (-1) ** i * 7.; q = lambda P: shift(P, x, y, a); L = (110, 126, 132, 126, 110)[i]; z = -13
        o = plate('bow', [q(shift(disc(13, n=48), 0, -13)), q(shift(disc(7.5, n=40), 0, -11))], z, 4, steel, 1.2); e0, e1 = q([(0, -25), (0, -L)]); tube('shaft', [(*e0, z + 2), (*e1, z + 2)], 3.1, steel, 14); plate('bit', [q([(1, -L + 1), (15, -L + 1), (15, -L + 7), (10, -L + 7), (10, -L + 11), (15, -L + 11), (15, -L + 19), (1, -L + 19)])], z + .4, 3.2, steel, .6)
        part(f'tag_{p}'); r = 41 if i == 2 else 35; cy = 7 - 1.72 * r; dk = c == 2 and look == 0 or TAGS[c] in ('#e9dcc4', '#e9e4d6', '#e0ae45'); col_ = ink if dk else ivory; z = -5
        plate('rim', [drop(x, y + cy, r, 1.72 * r), shift(disc(3.8, n=32), x, y - 2)], z, 6.5, brass, 1.4, 4); plate('enamel', [drop(x, y + cy, r - 4.2, 1.25 * r)], z + 5.6, 1.6, gloss(f'tag{c}', TAGS[c], .06), .5)
        PARTS and part('words'); sign(s, x, y + cy + 15, z + 7.1, 23, col_, .5, .1); text(t, x, y + cy - 9.5, z + 7.4, 30 if i != 2 else 29, col_, 'jost_600', .3, .08)
        part('hooks' if PARTS else ''); tube('hook', [(x, y + 1, -10), (x, y - .5, -1), (x, y - 1.2, 5)], 2.6, bright, 14); ball('knob', (x, y - 1.2, 6.5), 5., bright)
    # the date on a brass plate, two screws
    part(''); plate('date', [rr(148, 33, 4, 0, -193)], -26, 6, brass, 1.2); PARTS and part('words'); text('WED 17 JUN', 0, -193.3, -19.8, 24.5, ink, 'jost_600', .2, .1)
    part('')
    for x in (-66, 66): lathe('screw', [(0, -18.6), (2.4, -18.8), (3.2, -20)], bright, 24, 40, (x, -193))
    studio(.85, 15, (1, .93, .82), 46)


def pose(n):
    if PARTS: return [move(f'{k}_{h[0]}') for h in HOOKS for k in ('key', 'tag')]
    for i, (p, s, t, x, y, c) in enumerate(HOOKS):
        lag = .05 + .07 * i; a = 15 * late(n, lag) if n.i is not None else 13 * n.w; tap = 0.
        if n.i is not None:
            for k in range(-1, 2):                                                    # each second another key is touched a little
                if TAP[(n.tick - k) % 5] == i: tap += 3.4 * spring(n.f + k, 1.5, 1.9)
            tap += 5 * spring(n.new - .05 - .04 * i, 1.5, 1.6)
        move(f'tag_{p}', a=-a - tap, about=(x, y)); move(f'key_{p}', a=-(15 * late(n, lag + .11) if n.i is not None else 13 * n.w) * 1.15 - tap * .7, about=(x, y))
    f = ease((n.new + .3) / .6); up = 38 * math.sin(math.pi * f); move('t3old', tip=180 * f, toward=90, about=(139, 44, 0), z=up, show=f < .5); move('t3new', tip=180 * f - 180, toward=90, about=(139, 44, 0), z=up, show=f >= .5)
