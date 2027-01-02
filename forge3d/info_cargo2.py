"""CARGO: a quiet harbour straight from above in early light. Long coral containers stand on pale concrete and build the time; six single containers carry the numbers on their roofs; one ship lies at the quay with the date. A small truck drives along the lane once a minute. At the new minute the yellow crane swings round, takes two containers away and the 8 is a 9. When the wrist turns the sun walks round and you see the walls of the boxes."""
exec(open(os.path.join(HERE, 'info_r3kit.py'), encoding='utf8').read(), globals())
LEAN, SWING, GLOW, EXP = 12., 56., 0., .06
CORAL, CREAM, PETROL, SEA, SUNC = [(('#e0573a', '#e56344', '#da4e32'), '#f5ecda', '#12505f', '#1b7480', (1, .89, .74)), (('#16447a', '#1c4e88', '#123c6e'), '#f3f1ea', '#d8432b', '#2f86a0', (1, .92, .8)), (('#1f5a4a', '#266654', '#194e40'), '#fbf0dc', '#d9803a', '#2f8a8a', (1, .86, .68)), (('#e0a02a', '#e6aa38', '#d6951e'), '#f4f1e6', '#34434f', '#3a7f8f', (1, .9, .78))][look]
HI, W, H, SW, CY = 14., 84., 140., 26., 22.; FONT = 'barlowsemicondensed_700'; QUAY = -117.; DX = dict(a=-165., b=-85., c=43., d=147.)
MX, MY, TOPZ, LIFT = 58., 175., 37., 17.; REACH = math.hypot(DX['d'] - (W - SW) / 2 - MX, CY - H / 4 - MY); AIM = math.degrees(math.atan2(DX['d'] - (W - SW) / 2 - MX, CY - H / 4 - MY)) % 360; REST = 270.; YELL = ['#f2ad1c', '#e8b43a', '#f0c050', '#d84a34'][look]; CALM = .26
SEGS = dict(ul=(-1, 1), ur=(1, 1), ll=(-1, -1), lr=(1, -1), top=(0, 1), mid=(0, 0), low=(0, -1)); FIG = {'0': 'ul ur ll lr top low', '8': 'ul ur ll lr top mid low'}
FACTS = [(-117, 128, 'P', 'steps', '6432'), (0, 128, 'W', 'heart', '68'), (117, 128, 'P', 'sun', '21°'), (-117, -84, 'W', 'battery', '78%'), (0, -84, 'P', 'drop', '10%'), (117, -84, 'W', 'event', '12:30')]


def box(x, y, L, B, z, h, m, up=False, rib=3.3, deep=.55, flat=False):
    """one container: walls of true waves, a frame with corner blocks, a roof with shallow ribs"""
    a = 0 if up else 90; s = lambda P: shift(P, x, y, a); k = max(3, int(round((L - 6) / 3.2))); v = np.linspace(-1, 1, k * 8 + 1) * (L / 2 - 3); w = .75 * np.clip(1.5 * np.sin(np.linspace(0, k * 2 * np.pi, len(v))), -1, 1) * .5
    P = [(B / 2 - .75 + q, t) for q, t in zip(w, v)]; P = [(B / 2 - .3, -L / 2 + .6), *P, (B / 2 - .3, L / 2 - .6)]; P = P + [(-p, -t) for p, t in P]; plate('walls', [s(P)], z + 1., h - 2.2, m, .1, 1); plate('foot', [s(rr(B, L, .5)), s(rr(B - 3, L - 3, .3))], z, 1.6, m, .3, 1); top = z + h
    plate('rail', [s(rr(B, L, .6)), s(rr(B - 2.2, L - 2.6, .3))], top - 1.7, 1.7, m, .35, 2); k = max(3, int((L - 3) / rib)); v = np.linspace(0, k, k * 10 + 1); hh = np.clip(1.6 * np.sin(2 * np.pi * v), -1, 1) * .5 + .5; yy = (v / k - .5) * (L - 2.4); S = [[(*q, top - 1.15 + (.18 if flat else deep) * e) for q in s([(-(B - 2) / 2, t), ((B - 2) / 2, t)])] for t, e in zip(yy, hh)]; mesh('roof', *strip(S), m, 40)
    for i in (-1, 1):
        for j in (-1, 1): plate('corner', [s(rr(2.3, 2.9, .4, i * (B / 2 - 1.1), j * (L / 2 - 1.4)))], top - 1.6, 2.0, m, .25, 2)


def seg(q, x, m, z=0.):
    """one stroke of a figure: two long containers side by side"""
    i, j = SEGS[q]; g = .9; b = (SW - g) / 2
    for k in (-1, 1):
        if i: box(x + i * (W - SW) / 2 + k * (b + g) / 2, CY + j * (H / 4 + g / 4), H / 2 - g / 2, b, z, HI, m[(k + 1) // 2 + (j > 0)], True, deep=CALM)
        else: box(x, CY + j * (H - SW) / 2 + k * (b + g) / 2, W - 2 * SW - 1.6, b, z, HI, m[(k + 1) // 2], False, deep=CALM)


def build():
    co = [grain(mat(f'coral{i}', c, .42, 0., Coat_Weight=.3, Coat_Roughness=.28), 90, .06) for i, c in enumerate(CORAL)]; P = {k: grain(mat(k, c, .42, 0., Coat_Weight=.3, Coat_Roughness=.28), 90, .06) for k, c in (('W', CREAM), ('P', PETROL))}; P['C'] = co[0]; dark = matte('dark', '#1c2226', .6); inkP, inkW = matte('inkP', PETROL, .5), matte('inkW', CREAM, .5); gl = gloss('window', '#0d1c24', .02)
    yard = matte('yard', '#ddd5c6', .85); picture(yard, 'yard.png', 500); bump(yard, image(yard, 'yard_h.png', 500, data=True).outputs[0], .006, .5); plate('yard', [[(-260, QUAY), (260, QUAY), (260, 260), (-260, 260)]], -30, 30, yard, .8); plate('edge', [rr(520, 5., .8, 0, QUAY + 2.5)], 0, 1.5, P['W'], .5)
    for x in range(-160, 161, 40): lathe('bollard', [(2.7, 1), (2., 2), (1.8, 4.6), (2.9, 5.4), (2.4, 6.6), (.01, 6.8)], dark, 24, 40, (float(x), QUAY + 3.4))
    for x in range(-180, 181, 24): plate('fender', [rr(8, 3.4, 1.2, x, QUAY - 1.4)], -9, 7, dark, .6)
    sea = mat('sea', SEA, .05, 0., IOR=1.33); i = image(sea, 'sea_h.png', 300, data=True); i.extension = 'REPEAT'; bump(sea, i.outputs[0], .055, .8); part('sea'); mesh('sea', [(-300, -300, -18), (300, -300, -18), (300, -100, -18), (-300, -100, -18)], [(0, 1, 2, 3)], sea, 0); part('')
    # the time
    x = DX['a']; b = (SW - .9) / 2
    for j in (-1, 1):
        for k in (-1, 1): box(x + 11 + k * (b + .9) / 2, CY + j * (H / 4 + .225), H / 2 - .45, b, 0, HI, co[(k + 1) // 2 + (j > 0)], True, deep=CALM)
    for k in (-1, 1): box(x - 11 - 1.6, CY + (H - SW) / 2 + k * (b + .9) / 2, 19.6, b, 0, HI, co[(k + 1) // 2], False, deep=CALM)
    for q in 'bc': [seg(s, DX[q], co) for s in FIG['0'].split()]
    [seg(s, DX['d'], co) for s in FIG['8'].split() if s != 'll']; part('load'); seg('ll', DX['d'], co); part('')
    for s in (-1, 1): [box(-21. + k * 6.1, CY + s * 24, 22, 11.4, 0, HI, co[(k + 1) // 2], True, deep=CALM) for k in (-1, 1)]
    # the numbers
    for x, y, c, s, t in FACTS: box(x, y, 105, 38, 0, HI + 2, P[c], flat=True, rib=5.2); plate('fact', [[(p[0] + x, p[1] + y) for p in q] for q in fact(s, t, 19.4, FONT, 26, 7.)], HI + 1.05, .32, inkW if c == 'P' else inkP, .06, 1)
    # the ship
    part('ship'); y = -167.; K = [(-132, -19), (-126, -26), (84, -26), (112, -18), (134, 0), (112, 18), (84, 26), (-126, 26), (-132, 19)]; hull = shift(route(K + K[:1], 14, 8)[:-1], 0, y); inn = shift([(p[0] * .974, p[1] * .90) for p in route(K + K[:1], 14, 8)[:-1]], 0, y); steel = grain(mat('hull', PETROL, .4, 0., Coat_Weight=.4), 60, .06); w = gloss('white', CREAM, .12); deck = grain(matte('deck', '#b9654c' if look == 0 else '#9a8c7c', .7), 60, .1)
    plate('hull', [hull], -22, 19, steel, 1.4, 3); plate('line', [shift([(p[0] * 1.004, p[1] * 1.02) for p in route(K + K[:1], 14, 8)[:-1]], 0, y)], -18.8, 3., co[0], .8); plate('rail', [hull, inn], -4, 4., w, .7); plate('deck', [inn], -5, 2.4, deck, .2)
    box(-22, y, 105, 38, -2.4, HI, P['W'], flat=True, rib=5.2); plate('date', figure('WED 17', -22, y, 19.4, FONT), HI - 3.35, .32, inkP, .06, 1)
    for k in (-1, 1): box(-100, y + k * 9.8, 46, 18.6, -2.4, HI, co[(k + 1) // 2]); box(47, y + k * 9.8, 26, 18.6, -2.4, HI, co[(k + 1) // 2 + 1])
    plate('bridge', [rr(15, 47, 2.4, 73, y)], -3, 26, w, 1.4, 3); plate('glass', [rr(3, 40, 1.2, 78.6, y)], 21, 2.9, gl, .7); plate('wing', [rr(8, 50, 1.6, 71, y)], 22.6, 2.6, w, .7); lathe('funnel', [(5, 24), (5, 33), (4.4, 34), (3.6, 34), (3.4, 30), (.01, 30)], co[0], 48, 40, (70.5, y + 9)); lathe('radar', [(3.6, 24), (3, 27.6), (.01, 28.4)], w, 32, 40, (70.5, y - 10))
    for q in (94, 104): lathe('winch', [(3, -3), (3, .4), (2, 1.6), (.01, 1.6)], w, 24, 40, (q, y))
    tube('foremast', [(116, y, -2), (116, y, 20)], .9, w, 12); part('')
    # the truck, looks to the right
    part('truck'); y = 195.; plate('chassis', [rr(60, 8, 2, -4, y)], 1.5, 3.4, dark, .4)
    for q in (-30, -22, 15, 24): plate('wheel', [rr(6.4, 14, 1.4, q, y)], .2, 5, dark, .9)
    box(-9, y, 46, 13.6, 5, 13, P['C']); plate('cab', [rr(14, 13.6, 3.4, 24, y)], 3.6, 12, w, 1.8, 4); plate('glass', [rr(3., 10.6, 1.2, 28.8, y)], 13.4, 1.8, gl, .6); part('')
    # people
    for x, y, h, c in ((-196, 60, 40, 'C'), (206, 24, 200, 'P'), (211, 29, 230, 'C'), (-60, QUAY + 11, 100, 'W')): person(x, y, 0, h, P[c], 1.25)
    # the crane: a slim yellow tower crane. It stands by the lane, its long arm rests over the lane; for the new minute it swings round to the 8
    ye = grain(mat('yellow', YELL, .40, 0., Coat_Weight=.35, Coat_Roughness=.25), 90, .05); bar = lambda n, a, b, w, z, h: plate(n, [shift(rr(w, math.hypot(b[0] - a[0], b[1] - a[1]) + w * .6, w * .3, n=3), (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, math.degrees(math.atan2(b[0] - a[0], b[1] - a[1])))], z, h, ye, min(.3, w * .3), 2)
    part('mast'); plate('foot', [rr(19, 19, 1.6, MX, MY)], 0, 2.4, P['W'], .7); [bar('post', (MX + i * 5, MY + j * 5 - .01), (MX + i * 5, MY + j * 5 + .01), 1.7, 2, TOPZ - 3) for i in (-1, 1) for j in (-1, 1)]
    for z in np.arange(6, TOPZ - 2, 6.): [bar('ring', (MX + a * 5, MY + b * 5), (MX + c * 5, MY + d * 5), 1., z, 1.) for a, b, c, d in ((-1, -1, 1, -1), (1, -1, 1, 1), (1, 1, -1, 1), (-1, 1, -1, -1))]
    part('arm'); lathe('turn', [(8, TOPZ - 2), (8, TOPZ), (7.4, TOPZ + .8), (.01, TOPZ + .8)], dark, 60, 40, (MX, MY)); k = 23; e = (REACH + 7) / k
    for i in (-1, 1): plate('chord', [[(MX + i * 4.4 - .8, MY - 34), (MX + i * 4.4 + .8, MY - 34), (MX + i * (2.6 if i else 0) + .8, MY + REACH + 7), (MX + i * 2.6 - .8, MY + REACH + 7)]], TOPZ + .4, 1.7, ye, .35, 2)
    wd = lambda y: 4.4 - 1.8 * max(0., y) / (REACH + 7)
    for i in range(k): y = i * e; s_ = 1 if i % 2 else -1; bar('lace', (MX - s_ * wd(y), MY + y), (MX + s_ * wd(y + e), MY + y + e), .95, TOPZ + .6, 1.2); bar('tie', (MX - wd(y), MY + y), (MX + wd(y), MY + y), .85, TOPZ + .6, 1.2)
    bar('ridge', (MX, MY + 4), (MX, MY + REACH - 6), 1.1, TOPZ + 5.6, 1.1); bar('head', (MX - 3, MY + REACH + 7), (MX + 3, MY + REACH + 7), 1.6, TOPZ + .4, 1.8); plate('deck', [rr(10.4, 16, 1, MX, MY - 14)], TOPZ + .2, 1.2, P['P'], .3)
    for q in (0, 1): plate('weight', [rr(13, 6.4, .8, MX, MY - 23 - q * 7.2)], TOPZ - 3, 8.4, P['P'], .8)
    plate('cab', [rr(8, 9.4, 1.8, MX + 9.2, MY + 7)], TOPZ - 6, 9, P['W'], 1.2, 3); plate('glass', [rr(6.2, 2.6, .9, MX + 9.2, MY + 10.6)], TOPZ + 2.6, .9, gl, .3)
    q = lambda v, u: shift([(u, v)], MX, MY, AIM)[0]; part('trolley'); plate('trolley', [shift(rr(8.6, 9, 1), *q(REACH, 0), AIM)], TOPZ + 2.3, 3, P['P'], .6); lx, ly = DX['d'] - (W - SW) / 2, CY - H / 4; part('hook'); plate('beam', [rr(4.4, 54, 1, lx, ly)], 0, 3.2, ye, .7); [plate('end', [rr(19, 3.4, .9, lx, ly + v)], -.2, 2.6, ye, .5) for v in (-26, 0, 26)]; part('ropes')
    for i in (-1.6, 1.6):
        for j in (-5, 5): tube('rope', [(lx + i, ly + j, 0), (lx + i, ly + j, 20)], .4, dark, 6)
    part(''); sky(('#86a6c8', '#90b4d8', '#a89cb0', '#90b0c8')[look], '#e4ecf4', .60); sun(311, 38, 4.5, SUNC, 1.6); lamp(311, 40, (3, 3), 5., SUNC, see='shine'); lamp(340, 64, (6, .6), 5., see='shine')


def pose(n):
    move('truck', x=-170 + 340 * n.s / 60); v = n.i / 20 if n.i is not None else 1.8; w = late(n, .3)
    move('ship', x=5 * w, y=.9 * math.sin(v * .8) - .4, z=.5 * math.sin(v), a=.3 * w, about=(0, -167)); move('sea', x=2.2 * v, y=-1.2 * v)
    # the arm: rest, round to the 8, away with two containers past the right edge, and on round to its rest
    u = n.new if n.i is not None else -9; ang = REST + (AIM - REST) * ease((u + 2.75) / 1.45) if u < .3 else AIM - (AIM + 360 - REST) * ease((u - .3) / 2.2); a = ang - AIM; low = ease((u + 1.35) / .75); up = LIFT * (1 - low) if u < 0 else LIFT * ease(u / .45); sw = 1.4 * spring(u + 1.3, .8, 1.4) + 2.6 * spring(u - .55, .7, .9)
    move('arm', ang, about=(MX, MY)); move('trolley', a, about=(MX, MY)); near = ease((u + 2.2) / .9) if u < .3 else 1 - ease((u - 1.1) / 1.); lx, ly = DX['d'] - (W - SW) / 2, CY - H / 4; hx, hy = shift([(lx - MX, ly - MY)], MX, MY, a + sw * .4)[0]; tw = a + sw + (AIM - 180) * (1 - near); go = dict(x=hx - lx, y=hy - ly, about=(lx, ly))
    move('hook', tw, z=up + HI + .5, **go); move('ropes', tw, z=up + HI + 3, k=(1, 1, max(.05, (TOPZ + 2 - up - HI - 3) / 20)), **go)
    move('load', tw, z=up, show=ang > 60, **go) if u > 0 else move('load')
