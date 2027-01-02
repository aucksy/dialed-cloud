"""CARGO: a container harbour straight from above at 8 in the morning. The time is built of coral containers on pale concrete; seven big blocks carry a fact, painted across their roofs; the ship has the date on its deck. A truck drives round the ring road once a minute; the yellow crane takes one container away and the 8 is a 9."""
exec(open(os.path.join(HERE, 'info_b6kit.py'), encoding='utf8').read(), globals())
LEAN, SWING, GLOW, EXP = 11., 56., 0., .10
BOX = json.load(open(os.path.join(HERE, 'info_cargo.json'))); T = 18.; HI = 18.; QUAY = -116.
C = dict(coral='#e2391f', white='#f1ede3', petrol='#0f5563', ochre='#e8a02c', sea='#7fb7b4', deep='#123b4a')
# a figure is made of containers: v = upright (18 x 52), h = lying (28 x 18): name -> x, y, L, turned
SEG = dict(ul=(-24, 26.5, 1), ll=(-24, -26.5, 1), ur=(24, 26.5, 1), lr=(24, -26.5, 1), top=(0, 44, 0), mid=(0, 0, 0), low=(0, -44, 0))
FIG = {'1': 'ur lr', '0': 'ul ll ur lr top low', '8': 'ul ll ur lr top mid low', '9': 'ul ur lr top mid low'}
PLACE = [('1', -155), ('0', -93), ('0', 31), ('8', 117)]; SLOT = (182., -26.5)


def container(x, y, L, W, H, z, m, up=False, rib=2.7, seed=0):
    """one box: a steel frame with corner blocks, and a roof of true waves"""
    a = 0 if up else 90; s = lambda P: shift(P, x, y, a); plate('body', [s(rr(W, L, .5))], z, H - 1.1, m, .3, 1); plate('rail', [s(rr(W, L, .6)), s(rr(W - 2.4, L - 3., .3))], z + H - 1.4, 1.4, m, .3, 1)
    k = max(4, int((L - 3.4) / rib)); v = np.linspace(0, k, k * 8 + 1); hgt = .5 + .5 * np.clip(1.7 * np.sin(2 * np.pi * v), -1, 1); yy = (v / k - .5) * (L - 3); xx = np.array([-1, 1]) * (W - 2.4) / 2
    V = np.stack([np.repeat(xx, len(v)), np.tile(yy, 2), np.tile(z + H - 1.15 + .85 * hgt, 2)], 1); V[:, :2] = np.array(s(V[:, :2])); q = np.arange(len(v) - 1); r = len(v); mesh('roof', V, np.stack([q, q + r, q + r + 1, q + 1], 1), m, 50)
    for i in (-1, 1):
        for j in (-1, 1): plate('corner', [s(rr(2.2, 2.6, .3, i * (W / 2 - 1.1), j * (L / 2 - 1.3)))], z + H - 1.3, 1.65, m, .2, 1)


def digit(c, x, stuff, skip=''):
    for q in FIG[c].split():
        if q not in skip.split(): a, b, up = SEG[q]; container(x + a + (-24 if c == '1' else 0), b, 52. if up else 29., T, HI, 0, stuff[(hash_(q) + int(x)) % len(stuff)], bool(up))


hash_ = lambda q: sum(map(ord, q))


def truck():
    """a tractor and its load, looks to the right at 12 o'clock"""
    y = 224.5; dark = matte('rubber', '#17181a', .7); w = gloss('cabw', '#f4f2ec', .08); plate('chassis', [rr(66, 9, 2, -4, y)], 1.5, 4, dark, .4)
    for x in (-32, -24, -16, 17, 26): plate('wheel', [rr(6.4, 14.6, 1.2, x, y)], .2, 5, dark, .8)
    container(-10, y, 50, 14.2, 15, 6, TRK); plate('cab', [rr(15, 14, 3.2, 25.5, y)], 4, 13, w, 1.6, 4); plate('glass', [rr(3.2, 11, 1.2, 30.4, y)], 14.6, 1.9, gloss('window', '#0c1a22', .02), .5); plate('cool', [rr(5, 9, 1, 21.5, y)], 16.6, 1.6, w, .5)
    for q in (-4.6, 4.6): plate('eye', [rr(1.4, 2.6, .5, 33.2, y + q)], 6, 3, light('eye', '#fff0c8', 3.), .3)


def crane():
    """a yellow gantry on two rails: two feet, two thin bars, a cabin"""
    y_ = gloss('yellow', '#f6b417', .1); d = matte('dark', '#25282c', .5)
    for s in (-1, 1): plate('foot', [rr(30, 6, 1.4, SLOT[0], s * 58)], 1, 7, y_, .8); [plate('leg', [rr(4, 4, .8, SLOT[0] + q, s * 58)], 6, 50, y_, .5) for q in (-11.5, 11.5)]; [plate('wheels', [rr(6, 7.4, 2, SLOT[0] + q, s * 58)], .2, 4.4, d, .6) for q in (-9, 9)]; plate('tie', [rr(28, 4.4, .8, SLOT[0], s * 58)], 54, 5, y_, .6)
    for q in (-11.5, 11.5): plate('bar', [rr(4.2, 121, .8, SLOT[0] + q, 0)], 56, 6, y_, .7)





def build():
    global TRK
    P = {k: grain(mat(k, v, .42, 0., Coat_Weight=.35, Coat_Roughness=.25), 90, .06) for k, v in C.items()}; TRK = P['ochre']; reds = [grain(mat(f'coral{i}', c, .4, 0., Coat_Weight=.4, Coat_Roughness=.22), 90, .06) for i, c in enumerate(('#e2391f', '#dc3319', '#e84226'))]
    yard = matte('yard', '#d3cbbd', .8); picture(yard, 'yard.png'); grain(yard, 60, .12); roofs = mat('roofs', '#ffffff', .42, 0., Coat_Weight=.35, Coat_Roughness=.25); picture(roofs, 'roofs.png'); steel = grain(matte('hull', '#1c3f4d', .4), 80, .08); wall = matte('quay', '#a39b8d', .8); dark = matte('dark', '#25282c', .6); w = gloss('white', '#f3f1ea', .1)
    # the ground has a hole: the basin between the quay and the road
    q = np.degrees(np.arccos(-QUAY / 208)); B = [at(a, 208)[:2] for a in np.linspace(180 - q, 180 + q, 90)]; plate('yard', [disc(246, n=256), B], -22, 22, yard, .5)
    sea = mat('sea', '#0b5a63', .06, 0., IOR=1.33); noise(sea, 9., 5., (1, 1.7, 1), .035, .55); mesh('sea', [(-240, -240, -17), (240, -240, -17), (240, -100, -17), (-240, -100, -17)], [(0, 1, 2, 3)], sea, 0)
    x0 = 208 * math.sin(math.radians(q)); plate('edge', [rr(2 * x0 - 4, 4.2, .8, 0, QUAY + 2.6)], 0, 1.6, P['ochre'], .5)
    for x in np.arange(-150, 151, 30): lathe('bollard', [(2.6, 0), (1.9, 1), (1.7, 3.6), (2.7, 4.4), (2.2, 5.6), (.01, 5.8)], dark, 20, 40, (float(x), QUAY + 8))
    for c, x in PLACE[:3]: digit(c, x, reds)
    digit('8', PLACE[3][1], reds, 'll')
    a, b, _ = SEG['ll']; part('load'); container(PLACE[3][1] + a, b, 52., T, HI, 0, reds[1], True); part('')
    for y in (-12, 12): container(-31, y * 1.9, 18, 12, HI, 0, reds[0], True)
    # the blocks with facts: two long containers side by side, some stand on others
    for k, o in enumerate(BOX):
        ship = o['t'][0] == 'W'; low = {1: 18.6, 3: 0, 5: 18.6}.get(k, 0)
        for s in (-1, 1):
            if ship: continue
            if low: container(o['x'], o['y'] + s * 9.2, 107, 17.6, HI, 0, P['deep' if k == 1 else 'white'])
            container(o['x'], o['y'] + s * 9.2, 107, 17.6, HI, low, roofs)
    # plain boxes at the upper edge: colour and shadow, no words
    for x, y, L, c, z in ((-120, 134.7, 52, 'sea', 0), (-120, 116.3, 52, 'white', 0), (-120, 116.3, 52, 'coral', 18.4), (-93, 125, 0, '', 0), (147, 134.7, 52, 'petrol', 0), (120, 116.3, 107, 'white', 0), (93, 134.7, 52, 'coral', 0), (93, 134.7, 52, 'sea', 18.4), (-40, 170, 52, 'petrol', 0), (15, 170, 52, 'ochre', 0), (15, 170, 52, 'coral', 18.4), (70, 170, 52, 'white', 0)):
        if L: container(x + (0 if L > 60 or x != -120 else -27.5 * (1 if c != 'white' else -1)), y, L, 17.6, HI, z, P[c])
    # the ship
    part('ship'); y = -150.; H = [(-128, -17), (-122, -23), (96, -23), (122, -16), (140, 0), (122, 16), (96, 23), (-122, 23), (-128, 17)]; hull = shift(route(H + H[:1], 12, 7)[:-1], 0, y); inn = shift([(p[0] * .972, p[1] * .885) for p in route(H + H[:1], 12, 7)[:-1]], 0, y)
    plate('hull', [hull], -20, 17, steel, 1.2, 3); plate('line', [shift([(p[0] * 1.004, p[1] * 1.02) for p in route(H + H[:1], 12, 7)[:-1]], 0, y)], -17.5, 3., P['coral'], .8); plate('rail', [hull, inn], -4, 3.6, w, .7); deck = grain(matte('deck', '#a8452f', .6), 60, .1); plate('deck', [inn], -5, 2.2, deck, .2)
    for s in (-1, 1): container(8, y + s * 9.2, 107, 17.6, HI, -2, roofs)
    for x, c in ((-73, 'ochre'),):
        for s in (-1, 1): container(x, y + s * 9.2, 48, 17.6, HI * .8, -2, P['petrol' if s > 0 else 'ochre'])
    plate('bridge', [rr(17, 44, 2, 77, y)], -2, 26, w, 1.2, 3); plate('glass', [rr(3, 38, 1, 83.6, y)], 22, 2.6, gloss('window', '#0c1a22', .02), .6); plate('wing', [rr(8, 48, 1.4, 75, y)], 23.4, 3, w, .7); lathe('funnel', [(5, 24), (5, 33), (3.6, 34), (3.4, 30), (.01, 30)], P['coral'], 40, 40, (74, y + 8)); lathe('radar', [(4, 26), (3.4, 28.6), (.01, 29.4)], w, 32, 40, (74, y - 9))
    for q in (104, 113): lathe('winch', [(3, -3), (3, 1), (2, 2), (.01, 2)], w, 24, 40, (q, y))
    part('')
    # the tug
    part('tug'); y = -190.; K = [(-17, -6), (-15, -8), (6, -8), (15, -5), (19, 0), (15, 5), (6, 8), (-15, 8), (-17, 6)]; k = route(K + K[:1], 5, 5)[:-1]; plate('tug', [shift(k, 0, y)], -19, 8, dark, 1.); plate('tdeck', [shift([(p[0] * .86, p[1] * .78) for p in k], 0, y)], -12, 2, P['coral'], .4); plate('house', [rr(14, 9.5, 2.4, 2, y)], -10, 9, w, 1.2, 3); plate('hglass', [rr(2.6, 7.4, .8, 6.8, y)], -2.2, 1.5, gloss('window2', '#0c1a22', .02), .4); lathe('pipe', [(2, -2), (2, 3), (1.2, 3), (.01, 1)], P['ochre'], 24, 40, (-4.6, y)); foam = matte('foam', '#dff0ec', .8)
    for q in range(16):
        for s in (-1, 1): u = q / 15; ball('foam', (-19 - 34 * u, y + s * (3 + 10 * u ** .8) + 1.2 * math.sin(q * 2.7), -17.2), 2.6 * (1 - u) ** .7 + .5, foam, (1.7, .8, .30), seg=12)
    part('')
    part('truck'); truck(); part('crane'); crane(); part('spreader'); yl = P['ochre']; plate('trolley', [rr(27, 12, 1.4, SLOT[0], SLOT[1])], 61, 5, dark, .8); plate('cabin', [rr(9, 9, 1.6, SLOT[0], SLOT[1] - 11)], 57, 9, w, 1); part('hook'); plate('frame', [rr(T, 50, 1, *SLOT), rr(T - 6, 40, 1, *SLOT)], 0, 3.2, yl, .5); plate('mid', [rr(T - 2, 9, 1, *SLOT)], 0, 5, yl, .6); part('ropes'); rope = matte('rope', '#1d1f22', .5)
    for i in (-5, 5):
        for j in (-4, 4): tube('rope', [(SLOT[0] + i, SLOT[1] + j, 0), (SLOT[0] + i, SLOT[1] + j, 40)], .45, rope, 6)
    part('')
    sky('#8fb0cf', '#dfe8ef', .62); sun(306, 41, 4.6, (1, .90, .76), 1.1); lamp(306, 41, (3, 3), 6., (1, .93, .8), see='shine')


def pose(n):
    move('truck', n.second - 0.)
    u = n.new if n.i is not None else -9; X = PLACE[3][1] + SEG['ll'][0] - SLOT[0]; hold = u >= -.12
    x = X * ease((u + 1.55) / .85) if u < .3 else X * (1 - ease((u - .3) / .95)); up = 24 * (1 - ease((u + .8) / .6)) if u < -.05 else 34 * ease((u + .05) / .4) - 14 * ease((u - 1.5) / .6)
    if n.i is None: x, up = 0., 26.
    w = late(n, .22); sx, sy = 15 * w * (1. if n.i is None or u > 1. else .4), 0.; sy = 3.5 * spring(u - .3, .9, 1.) - (3 * math.sin(2 * math.pi * .5 * n.t) if u > 1.6 else 0)
    move('crane', x=x); move('spreader', x=x); move('hook', x=x + sx, y=sy, z=up + HI, a=6 * w + .5 * sy, about=SLOT); move('ropes', x=x + sx * .5, y=sy * .5, z=up + HI + 2, k=(1, 1, max(.1, (62 - up - HI - 2) / 40)), about=(*SLOT, 0))
    lx, ly = PLACE[3][1] + SEG['ll'][0], SEG['ll'][1]
    if hold: move('load', x=x - X + sx, y=sy, z=up, a=6 * w + .5 * sy, about=(lx, ly))
    else: move('load')
    v = n.i / 20 if n.i is not None else 1.8; move('tug', x=-96 + 9 * v + 10 * late(n, .1), y=1.5 * math.sin(v * 1.1), a=2 * math.sin(v * .9) + 4 * late(n, .2), about=(0, -190)); move('ship', x=8 * late(n, .35), y=1.0 * math.sin(v * .8) - .8, z=.5 * math.sin(v), a=.35 * late(n, .3), about=(0, -150))
