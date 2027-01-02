"""JUKEBOX: the front of a music box of the fifties in a light diner in the morning. Cream enamel, chrome, one tube of coral light and one of mint. The facts are the song titles on typed cards with their red keys."""
exec(open(os.path.join(HERE, 'info_w1kit.py'), encoding='utf8').read(), globals())
LEAN, SWING, GLOW, EXP = 8., 40., .30, .38
CREAM, CORAL, MINT, TEAL, RED = [('#efe2c6', '#ff4023', '#35d6a8', '#0f5557', '#d8261f'), ('#f3e9dc', '#3aa0ff', '#ffc24a', '#23204a', '#1f54c9'), ('#f6d9d2', '#ff3f7e', '#8fd0ff', '#4a1830', '#c4215a'), ('#dfe9df', '#ff9a2a', '#63d58a', '#123c2a', '#d2551a')][look]
F_ = 'zilla_700'; END = 116.                                             # the tubes end at this angle
CARDS = [('A1', 'Steps', '6,432'), ('A2', 'Heart', '68'), ('B1', 'Battery', '78%'), ('B2', 'Lunch', '12:30')]; YS = (-3.6, -54.6)


def arch(r, y0, e=6.):
    """a half round field: a circle of radius r that stands on the line y0"""
    a0 = math.degrees(math.acos(y0 / r)); P = [at(a, r)[:2] for a in np.linspace(-a0 + 3, a0 - 3, 120)]; x = P[-1][0]; return P + [(x - .4, y0 + 2.5), (x - 4, y0), (-x + 4, y0), (-x + .4, y0 + 2.5)]


def tubelight(n, color, k):
    """a glass tube with light in it: bright in its middle, deep at its edge"""
    m = mat(n, color, .25, 0., Coat_Weight=1., Coat_Roughness=.03, Coat_IOR=1.5); w, r = node(m, 'LayerWeight'), node(m, 'ValToRGB'); w.inputs[0].default_value = .45; e = r.color_ramp.elements; c = hexc(color); e[0].position, e[1].position = .0, .85; e[0].color = (*[min(1, .16 + .92 * v) for v in c[:3]], 1); e[1].color = (*[.45 * v for v in c[:3]], 1); link(m, w.outputs['Facing'], r.inputs[0]); link(m, r.outputs[0], psh(m).inputs['Emission Color']); psh(m).inputs['Emission Strength'].default_value = k; return m


def build():
    cream, chrome, card, ink, red, glass_ = gloss('cream', CREAM, .07), metal('chrome', (.90, .91, .93), .07), matte('card', '#fffaf0', .7), matte('ink', '#1b1a1d', .6), gloss('red', RED, .06), gloss('teal', TEAL, .04); white = light('white', '#fff3df', 1.25); wnew = light('wnew', '#fff3df', 1.25); coral, mint = tubelight('coral', CORAL, 1.0), tubelight('mint', MINT, .85); line = matte('line', RED, .6); key = matte('keyink', '#fff8ea', .5)
    plate('back', [disc(246)], -40, 4, matte('bk', '#1a1512', .6), .3)
    top, rec = arch(192, 31), [(-181, -84), (-181, 25), (181, 25), (181, -84)]; rec = rr(364, 107, 9, 0, -29); rack = [rr(58, 50, 7, s * 120, -122) for s in (-1, 1)]
    ring_ = lambda o, r: tube('rim', [(p[0], p[1], 1.) for p in o], r, chrome, 14, True)
    plate('panel', [disc(198), top, rec, *rack], -16, 16, cream, 1.6, 4)
    for o in (top, rec, *rack): ring_([o[i] for i in range(len(o)) if math.hypot(o[i][0] - o[i - 1][0], o[i][1] - o[i - 1][1]) > .25], 2.6)
    # the two tubes in their chrome bed
    lathe('bed', [(197.5, -6), (198.5, 2), (200.2, 3.5), (202, 2), (203, -10), (216.5, -10), (217, 2), (218.6, 3.5), (220, 2), (221, -12), (236, -12), (237, 3), (239, 5), (242, 5), (242, -20)], chrome, 480, 25); a = np.linspace(-END, END, 300)
    for n_, r, q, m in (('coral', 228.6, 6.6, coral), ('mint', 209.7, 6., mint)): part('tube' + n_); tube(n_, [(*at(t, r)[:2], 1.) for t in a], q, m, 28)
    bub = light('bub', '#fff6e4', 1.15); R = np.random.default_rng(8)
    for n_, r, q in (('c', 228.6, 6.), ('m', 209.7, 5.4)):
        for j in range(26): part(f'b{n_}{j}'); k = R.uniform(.9, 2.1); ball('b', (*at(0, r + R.uniform(-.45, .45) * q)[:2], 1 + q * .9), k, bub, seg=12)
    part('')
    for r, q in ((228.6, 8.6), (209.7, 7.8)):
        for t in (-END, END, -58, 58, 0): d = 3.4 if abs(t) < 100 else 7; tube('clip', [(*at(t + u / r * 57.3 * d, r)[:2], 1.) for u in np.linspace(-1, 1, 9)], [q * (.9 if abs(u) == 1 else 1) for u in np.linspace(-1, 1, 9)], chrome, 32)
    low = [at(u, 232)[:2] for u in np.linspace(END + 1, 360 - END - 1, 60)] + [at(u, 200)[:2] for u in np.linspace(360 - END - 1, END + 1, 60)]; plate('skirt', [low], -8, 12, cream, 1.6, 4)
    for s in (-1, 1):
        for u in range(5): plate('slot', [sector(180 + s * (36 + u * 5.2), 180 + s * (36 + u * 5.2) + 2.1, 207, 225, 6)], 4.0, .3, matte('slot', '#2a2320', .6) if 'slot' not in bpy.data.materials else bpy.data.materials['slot'], .05)
    # the round glass with the time
    plate('glass', [disc(196)], -20, 5, glass_, .3); rays = matte('rays', '#1a7272' if look == 0 else CORAL, .5)
    for i in range(-9, 10): plate('ray', [[(0, 31), *[at(i * 9.5 + d, 190)[:2] for d in (-1.1, 1.1)]]], -15, .1, rays, .02)
    for v, m in (('old', white), ('new', wnew)): part('t' + v); T('10:08' if v == 'old' else '10:09', 0, 89, -12, 90, m, 'jost_600', thick=1.4, bevel=.9, gap=.9)
    part(''); T('WED 17 JUN', 0, 160, -12, 16.5, white, 'jost_600', thick=.6, bevel=.3, gap=1.04)
    # cards and keys
    plate('bed2', [rec], -14, 4, gloss('bed', '#d9c9a6', .1), .2)
    for i, (k, t, v) in enumerate(CARDS):
        s = -1 if i < 2 else 1; y = YS[i % 2]; x = s * 76; plate('card', [rr(148, 47, 3, x, y)], -10, 1.2, card, .2); plate('cline', [rr(142, 41, 2, x, y), rr(139.4, 38.4, 1.4, x, y)], -8.8, .1, line, .02); a0 = x - 62
        T(t, a0, y + 10.5, -8.8, 9.8, ink, F_, 'LEFT', .1, .03); T(v, x + 63, y - 6.5, -8.8, 15.8, ink, F_, 'RIGHT', .1, .03)
        part('k' + k); X0 = s * 165; loft('key', [(rr(24, 45, 6, X0, y), -12), (rr(24, 45, 6, X0, y), -1), (rr(22.6, 43.6, 6, X0, y), 1), (rr(20, 41, 5.4, X0, y), 2)], red, dish=.3); T(k, X0, y, 1.8, 12, key, 'jost_600', thick=.3, bevel=.05); part('')
    # the records: two racks, and one that plays
    vin, groove, lab, lab2 = gloss('vin', '#141316', .08), brushed('groove', (.055, .053, .06), .28, True, .5, .6), gloss('lab', CORAL if look != 2 else RED, .2), gloss('lab2', CREAM, .2); mintl = gloss('mintl', '#1f9a84', .2); cols = [gloss(f's{i}', c, .2) for i, c in enumerate(('#f4ead4', CORAL, '#2f8f86', '#f2b441', '#fff8ea', '#e9785c', '#14484a'))]
    for s, o, (sg, v) in zip((-1, 1), rack, (('sun', '21°'), ('drop', '10%'))): plate('rb', [o], -14, 4, glass_, .2); sign(sg, s * 117, -109.5, -9.9, 20, white, .8, .2); T(v, s * 116.5, -132, -9.9, 14.5, white, 'jost_600', thick=.4, bevel=.2)
    C = (0., -196.); lathe('platter', [(0, 2), (100, 2), (103, 3.5), (105.5, 3), (106.5, 0), (106.5, -6)], chrome, 360, 30, C)
    plate('felt', [disc(97, *C)], 1.5, 1.6, matte('felt', '#1d5a57' if look == 0 else TEAL, .9, .3), .4)
    for dd in (1, 2):
     part(f'disc{dd}'); g = [(31, 7.6)]; lathe('record', [(30, 7.4), (34, 7.4), (35, 7.0), (93, 7.0), (94, 7.7), (97, 7.7), (98, 6.8), (98, 5)], groove, 360, 30)
     for r in (52, 70, 83): lathe('gap', [(r - .9, 7.05), (r - .5, 7.15), (r + .5, 7.15), (r + .9, 7.05)], vin, 300)
     plate('label', [disc(31.5)], 5.5, 2.3, lab if dd == 1 else mintl, .3); plate('half', [sector(-90, 90, 0.5, 31, 60)], 7.8, .12, lab2, .03); plate('ringl', [disc(12), disc(10.6)], 7.95, .12, ink, .02); T('SIDE A', 0, 20, 7.9, 8, ink, 'jost_600', thick=.05, bevel=.02); T('45', 0, -20, 7.9, 10, lab2, 'jost_600', thick=.05, bevel=.02); part('')
    part(''); lathe('spin', [(0, 13), (3, 12.4), (4, 10), (4, 7)], chrome, 48, 30, C)
    part('arm'); lathe('pivot', [(0, 19), (8, 19), (10.5, 17), (11, 8), (14, 7), (15, 2)], chrome, 72, 30, (0, 0)); tube('arm', [(0, 0, 21), (-4, -14, 21.5), (-10, -32, 21), (-22, -49, 18)], [3.1, 2.8, 2.6, 2.4], chrome, 20); plate('headshell', [shift(rr(11, 21, 3), -26.5, -55.5, 39)], 11, 7, red, 1.2, 3); part('')
    studio(.62, 13.5, (1, .96, .9), 46); sun(318, 46, 1.2, (1, .92, .8), 2.5)


def pose(n):
    t = 36. if n.i is None else n.t; new = n.new; C = (0., -196.); q1, q2 = ease((new + .95) / .5), ease((new + .25) / .6); r_ = (t * 200) % 360 if n.i is not None else 24
    for d, y, on in (('disc1', -150 * q1, q1 < 1), ('disc2', -150 * (1 - q2), q2 > 0)): move(d, r_, C[0], C[1] + y, show=on if n.i is not None else d == 'disc1')
    lift = ease((new + 1.9) / .4) * (1 - ease((new - 1.1) / .4)) if n.i is not None else 0.; swing_ = -52 * ease((new + 1.6) / .6) * (1 - ease((new - .45) / .7)) if n.i is not None else 0.; move('arm', swing_ + 2.5 * late(n, .1), 79, -128, 5 * lift)
    for v in ('old', 'new'): move('t' + v, show=(new >= 0) == (v == 'new'))
    shine(bpy.data.materials['wnew'], 1.25 + 2.4 * math.exp(-max(0, new) / .3)); hit = CARDS[n.tick % 4][0] if n.i is not None else 'A1'; q = n.f
    for k, *_ in CARDS: move('k' + k, z=-5 * (ease(q / .1) * (1 - ease((q - .2) / .25)) if k == hit and n.i is not None else 0))
    for c, r in (('c', 1.), ('m', 1.25)):
        for j in range(26): u = (j * .618 * (1 + .003 * j) + (t - 36) * .018 * r * (1 + j % 3 * .3) + .22 * abs(n.w) * 0) % 1; move(f'b{c}{j}', (-1 if j % 2 else 1) * (END - 2) * (1 - u) + 4 * n.w)
    a = abs(n.w); shine(bpy.data.materials['coral'], 1. + .9 * a); shine(bpy.data.materials['mint'], .85 + .8 * a)
