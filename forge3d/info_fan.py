"""COLOUR FAN: the fan of colour cards of a designer, held by one screw. The white card has the time; each colour card has one fact as if it were the name of a colour. The wrist opens and closes the fan."""
LEAN, SWING, GLOW, EXP = 6., 30., 0., .35
PIV = (0, -196)
KIT = 'At12' in globals()          # info_parts.py takes this face apart for the watch
APART = dict(live=('new', 'newback', 'oldback'), layers=dict(**{f'card{k}': dict(parts=(f'card{k}',), shade=True) for k in range(6)}, old=dict(parts=('old',), shade=True), screw=dict(parts=('screw',), shade=True), slot=dict(parts=('slot',)), dot=dict(parts=('dot',), shade=True)))      # white cards: the watch gives them their colour. All lie a little over the table, so the shadow is the one on the card below
SETS = [('#e4572e', '#f2a541', '#2e8f83', '#2f5d9b', '#f3c9b9', '#7b4b94'), ('#22333b', '#5e503f', '#c6ac8f', '#8a9a5b', '#b56576', '#355070'), ('#ff8fa3', '#ffd166', '#8ecae6', '#95d5b2', '#cdb4db', '#ffb703'), ('#2b2d42', '#8d99ae', '#ef233c', '#d9d9d9', '#457b9d', '#e9c46a')][look]
#        sign      number  angle  the place of its number when the fan rests, size
CARDS = [('steps', '6432', -58, (-163, -112), 29), ('sun', '21°', -37.5, (-171, 8), 40), ('heart', '68', -20, (-122, 124), 42), ('battery', '78', 20, (122, 124), 42), ('drop', '10%', 37.5, (172, 8), 37), ('mail', '2', 58, (160, -112), 38)]


def build():
    paper = lambda n, c: grain(matte(n, c, .62), 170, .12, .003); white = paper('white', '#fbf8f1'); ink, soft_ = matte('ink', '#17181c', .5), matte('soft', '#5d5f66', .55); base = paper('base', '#d9d2c4'); steel = brushed('steel', (.86, .87, .90), .22, True)
    plate('table', [disc(236)], -34, 4, base, .4); lathe('ring', [(234, -34), (234, 2), (235.5, 4.5), (238.5, 4.5), (240.5, 2), (241, -34)], brushed('ring', (.80, .81, .84), .26, True), 360)
    order = [0, 5, 1, 4, 2, 3]
    for z, k in enumerate(order):
        s, t, a, (X, Y), size = CARDS[k]; part(f'card{k}'); h = -27 + 3.4 * z if not KIT else -24.; bright = k in (1, 4) if look == 0 else sum(hexc(SETS[k])[:3]) > 1.1; u = ink if bright else matte(f'pale{k}', '#fffaf0', .5); L = 432; plate('card', [rr(104, L, 9, PIV[0], PIV[1] - 26 + L / 2)], h, 2.2, paper(f'c{k}', SETS[k] if not KIT else '#ffffff'), .5)
        if KIT: continue
        c = Vector((*PIV, 0)) * U; M = Matrix.Translation(c) @ Matrix.Rotation(math.radians(a), 4, 'Z') @ Matrix.Translation(-c)
        for o in (sign(s, X, Y + size * .56, h + 2.2, size * .68, u, .12, .04), text(t, X, Y - size * .34, h + 2.3, size, u, 'manrope_800', .06, .02)): o.matrix_basis = M @ o.matrix_basis          # upright when the fan rests
    h = -27 + 3.4 * 6 + 1 if not KIT else -22.
    for v in ('old', 'new'):
        part(v); plate('front', [rr(146, 446, 10, PIV[0], PIV[1] - 28 + 223)], h, 2.6, white, .6)
        if not KIT: text('10', 0, 118, h + 2.7, 137, ink, 'manrope_800', .06, .01); text('08' if v == 'old' else '09', 0, 5, h + 2.7, 137, ink, 'manrope_800', .06, .01)
        plate('line', [rr(118, 1.3, .3, 0, -64)], h + 2.6, .2, soft_, .05)
        if not KIT: text('WED 17 JUN', 0, -84, h + 2.7, 24, ink, 'manrope_800', .05, .02); text('Lunch 12:30', 0, -110, h + 2.7, 21, soft_, 'manrope_600', .05, .02)
        part(v + 'back'); plate('back', [rr(145, 445, 10, PIV[0], PIV[1] - 28 + 223)], h - .5, .5, paper('backp', '#e9e4d8'), .1)
    part('screw'); lathe('screw', [(0, h + 9), (9, h + 8.8), (12.5, h + 7.4), (13.6, h + 5), (13.6, -30)], steel, 96, 40, PIV); part('slot'); plate('slot', [rr(19, 2.6, .5, *PIV)], h + 8.75, .3, matte('dark', '#222327', .4), .05)
    part('dot'); lathe('dot', [(0, h + 5.2), (3.6, h + 4.8), (5., h + 3.4), (5.2, h + 2.4)], metal('dotm', hexc(SETS[0])[:3], .3), 40, 40, (0, 0)); studio(.85, 15, (1, .965, .92), 34)


def pose(n):
    for k, (s, t, a, *_) in enumerate(CARDS):
        q = late(n, .04 + .05 * (3 - abs(k - 2.5))) if n.i is not None else n.w; near = abs(a) / 58; lift = 0. if n.i is None else (2.6 * spring(n.f, 1.3, 3.2) if n.tick % 6 == k else 0.)
        fan_ = a + 16 * q * (.55 + .45 * near) + lift * (1 if a > 0 else -1); move(f'card{k}', a=fan_, about=PIV)
    q = late(n, .02) if n.i is not None else n.w; f = 0. if n.i is None else ease((n.new + .3) / .6); up = 90 * math.sin(math.pi * f)
    for v, base_ in (('old', 0), ('new', -180)): g = 180 * f + base_; show = (f < .5) == (v == 'old'); [move(p, tip=g, toward=90, about=(0, 0, -4), z=up, show=show) for p in (v, v + 'back')]
    move('slot', a=n.second, about=PIV); y = n.s / 60; move('dot', x=mix(-59, 59, y), y=-64, show=f < .004 or f > .996)
