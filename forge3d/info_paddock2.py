"""PADDOCK, second try: the wheel of a fine GT car in daylight. Tan leather with an ivory seam by hand and a red mark at 12, a hub of blasted titanium, the time in black lacquer on white enamel, three knurled knobs like jewels. Carbon is only a thin edge, there is one accent colour.
The hub stands still, as in some great old cars: turn the wrist and only the WHEEL turns round it, so the time stays level. Seconds: fifteen shift lamps. New minute: all lamps flash, the figure sinks into the enamel and the next one comes up."""
exec(compile(open(os.path.join(HERE, 'info_b1_kit.py'), encoding='utf8').read(), 'info_b1_kit.py', 'exec'), globals())
LEAN, SWING, GLOW, EXP = 7., 38., .14, .16
TI, ACC, ENAMEL, INK, ON = [((.80, .785, .755), '#c41808', '#faf7ee', '#0b0c0e', '#ff1a02'), ((.70, .69, .67), '#7a4526', '#f3ead6', '#17110c', '#ffb45e'), ((.12, .122, .13), '#ffc21a', '#ffc21a', '#101114', '#ffd23e'), ((.80, .68, .48), '#1f4a38', '#f1ead9', '#0f1c16', '#ffcf6a')][look]
KNOBS = [('steps', '6432', -113, .643, 'steps'), ('heart', '68', 0, .25, 'heart'), ('batt', '78%', 113, .78, 'battery')]
KY, KR = -75., 41.; LAMP = {}; LIT = .85; WHEEL = 34.


def cell(b, R, r, n=220):
    """a field of the round hub (x0, x1, y0, y1 cut by the circle R) with round corners r"""
    x0, x1, y0, y1 = b[0] + r, b[1] - r, b[2] + r, b[3] - r; R = R - r; a = np.linspace(0, 2 * math.pi, 2880, endpoint=False); q = [(R * math.cos(t), R * math.sin(t)) for t in a]; q = [p for p in q if x0 <= p[0] <= x1 and y0 <= p[1] <= y1]
    for y in (y0, y1):
        if abs(y) < R: k = math.sqrt(R * R - y * y); q += [(max(x0, -k), y), (min(x1, k), y)]
    P = np.array(q); t = np.linspace(0, 2 * math.pi, n, endpoint=False); u = np.column_stack([np.cos(t), np.sin(t)]); return P[np.argmax(P @ u.T, 0)] + r * u


def knurl(n, x, y, R, z0, z1, m, teeth, deep=1.8):
    a = np.linspace(0, 360, teeth * 8, endpoint=False); q = np.tile([0, .3, .72, .95, 1., .95, .72, .3], teeth); P = lambda r, d=deep: [(u + x, v + y) for u, v in (at(t, r - d * (1 - k))[:2] for t, k in zip(a, q))]
    return loft(n, [(P(R - .8, .5), z0), (P(R), z0 + 1.4), (P(R), z1 - 2.6), (P(R - .7, deep * .8), z1 - 1.2), (P(R - 2.2, deep * .25), z1)], m, dish=0., inner=2, sharp=26)


def build():
    ti = cut('ti', TI, .36, .07, 'blast', 0, .22, .9); pol = metal('pol', tuple(min(1, c * 1.32) for c in TI), .08); steel = metal('steel', STEEL, .07); dark = matte('dark', '#0c0c0e', .5); ink = matte('ink', INK, .45); lacquer = mat('lacquer', INK, .4, 0., Coat_Weight=.35, Coat_Roughness=.06); en = gloss('enamel', ENAMEL, .05); acc = gloss('acc', ACC, .06); seam = matte('seam', '#f3ead8' if look == 0 else ACC, .55)
    # ---- the wheel: leather, seam, carbon edge, three spokes. It turns
    part('wheel'); hide = mat('hide', '#ffffff', .52, 0., Coat_Weight=.12, Coat_Roughness=.35, Sheen_Weight=.10); photo(hide, 'hide.png'); link(hide, [q for q in hide.node_tree.nodes if q.bl_idname == 'ShaderNodeTexImage'][-1].outputs[0], psh(hide).inputs['Base Color']); h = photo(hide, 'hide_h.png', True); bump(hide, h.outputs[0], .014, .8)
    r0, z0, rt = 222.4, 4., 18.; lathe('rim', [(r0 + rt * math.sin(b), z0 + rt * math.cos(b)) for b in np.linspace(-2.2, 2.2, 45)], hide, 720, 0); top = lambda r: z0 + math.sqrt(max(0, rt * rt - (r - r0) ** 2)); thread = seam
    for i in range(150):
        a = i * 2.4
        if min(abs(a - 360), a) < 2.3: continue
        for r1, a1, r2, a2 in ((208.6, a, 214.4, a + 1.35), (214.4, a, 208.6, a + 1.35)): X, Y, _ = at(a1, r1); X2, Y2, _ = at(a2, r2); Xm, Ym, _ = at(a + .67, 211.5); tube('st', [(X, Y, top(r1) - .5), (X * .8 + Xm * .2, Y * .8 + Ym * .2, top(r1 * .8 + 42.3) + .5), (Xm, Ym, top(211.5) + .75), (X2 * .8 + Xm * .2, Y2 * .8 + Ym * .2, top(r2 * .8 + 42.3) + .5), (X2, Y2, top(r2) - .5)], .62, thread, 6)
    cb = mat('carbon', '#ffffff', .27, .8, Coat_Weight=1., Coat_Roughness=.035); i = photo(cb, 'weave.png'); link(cb, i.outputs[0], psh(cb).inputs['Base Color']); h = photo(cb, 'weave_h.png', True); bump(cb, h.outputs[0], .02, .5); lathe('carbon', [(190, 3), (195, 3), (205.4, 3), (208, 1)], cb, 720, 25)
    for c in (90, 180, 270):
        plate('spoke', [sector(c - 11, c + 11, 194, 211, 24)], 1, 13, ti, 1.6, 3)
        for d in (-7, 7): x, y, _ = at(c + d, 203.5); lathe('bolt', [(0, 13.6), (2.3, 13.6), (2.4, 15.6), (3.9, 15.8), (4.8, 14.8), (4.8, 13)], steel, 40, xy=(x, y)); plate('hex', [[(x + 2.4 * math.cos(q), y + 2.4 * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 7)[:-1]]], 13.6, .5, dark, .05, 1)
    part(''); plate('back', [disc(236)], -34, 6, dark, .4)
    # ---- the hub: a skin of blasted titanium, words cut into it and filled with black
    win = cell((-182, 182, -21, 101), 183, 17); W2 = cell((-179, 179, -18, 98), 180, 14); words = put_out('WED 17 JUN', 0, 130, 20.5, 'din', .06)
    for s, t, x, y in (('sun', '21°', -70, -141), ('drop', '10%', 70, -141), ('mail', '2', -2, -141)):
        w = word(t, 0, 0, 21, 'din'); wd = max(p[0] for q in w for p in q) - min(p[0] for q in w for p in q); L = 21 + 6 + wd; words += [shift(P, x - L / 2 + 10.5, y, 0, 21.5) for P in SIGNS[s]] + [shift(P, x + L / 2 - wd / 2, y) for P in w]
    hub = disc(193, n=360); plate('hub', [hub, win] + words, 5, 7, ti, .75, 3); plate('fill', [disc(191), win], 8.2, 1.4, ink, .1); plate('hub2', [disc(192), W2], -26, 34, dark, .4); lathe('hubedge', [(192.4, -20), (192.4, 9), (193.4, 11.2), (195, 11.2), (196.4, 9.4), (196.4, -20)], pol, 720, 25)
    k = plate('lip', [win, cell((-176, 176, -15, 95), 177, 11)], 2, 11.4, pol, 2.2, 4)
    # the time: black lacquer on white enamel
    plate('dish', [cell((-181, 181, -20, 100), 182, 16)], -8, 6, en, .4); (F, cx), (N, _) = row('1008', 0, 40, 95, 'saira', .10, .13, .15), row('1009', 0, 40, 95, 'saira', .10, .13, .15); part('dig'); plate('d', [p for g in F[:3] for p in g], -4, 9, lacquer, 1.2, 4); part('d8'); plate('d', F[3], -4, 9, lacquer, 1.2, 4); part('d9'); plate('d', N[3], -4, 9, lacquer, 1.2, 4); part('colon'); [plate('c', [rr(13, 13, 3, cx, 40 + d)], -4, 9, acc, 1.2, 4) for d in (18, -18)]; part('')
    # ---- the shift lamps
    plate('strip', [sector(-46.5, 46.5, 163.5, 181.5, 90)], 12, .5, dark, .1) if 0 else None
    for k in range(15):
        a = (k - 7) * 6.; X, Y, _ = at(a, 176.5); m = LAMP[k] = mat(f'lamp{k}', '#4a0d06' if look == 0 else '#efe9dc', .22, 0., Coat_Weight=1., Coat_Roughness=.03, Emission_Color=ON, Emission_Strength=0.); plate('seat', [shift(rr(15.4, 11.4, 4.4), X, Y, a), shift(rr(12.2, 8.2, 3.2), X, Y, a)], 11, 3.6, pol, 1., 3); plate('lamp', [shift(rr(12.4, 8.4, 3.3), X, Y, a)], 9, 5.4, m, 1.8, 5)
    # ---- three knobs: each stands at its value, its window stands still
    for kk, t, x, q, s in KNOBS:
        for i in range(31): a = -135 + i * 9; mj = i % 5 == 0; X, Y, _ = at(a, KR + (5.6 if mj else 4.8)); plate('t', [shift(rr(1.9 if mj else 1., 5.4 if mj else 3.4, .3), x + X, KY + Y, a)], 12, .3, acc if mj and i / 30 <= q else ink, .05, 1)
        lathe('well', [(KR + 1.4, 12.2), (KR - 1, 12.2)], dark, 120, xy=(x, KY)); face = spun('sp' + kk, tuple(min(1, c * 1.25) for c in TI), x, KY, .20, .18); part(kk); knurl('kn', x, KY, KR, 12.4, 33, pol, 54); lathe('kt', [(KR - 2.6, 33.), (KR - 3.6, 33.8), (KR - 5, 33.8), (KR - 6.2, 32.6), (32.6, 31.4), (32, 31.8)], face, 240, 20, xy=(x, KY)); plate('point', [[(x - 2.1, KY + KR - 10.6), (x + 2.1, KY + KR - 10.6), (x + 2.1, KY + KR - 3.4), (x - 2.1, KY + KR - 3.4)]], 32.4, 2., acc, .5, 2); part('')
        lathe('ann', [(29.4, 31), (29.4, 36), (30.2, 36.8), (31.2, 36.8), (32.1, 35.8), (32.1, 31)], acc, 180, 25, xy=(x, KY)); plate('win', [disc(29.6, x, KY)], 31, 4., en, .2); sign(s, x, KY + 13, 35., 17.5, ink, .5, .08); put(t, x + (0 if '%' not in t else 0), KY - 8, 20.5, ink, 35., 'show' if len(t) > 2 else 'din', thick=.5)
    glints(2.0, 110.); studio(1.12, 15.5, (1, .965, .91), 42); lamp(330, 79, (5, 3), .9, (1, .97, .93), see='shine')


def put_out(t, x, y, h, font='din', gap=0.): return word(t, x, y, h, font, gap=gap)


def pose(n):
    glint(n, 980., 1330.); new = n.new; flash = 0 <= new < .8; blink = flash and int(new / .13) % 2 == 0
    for k in range(15):
        v = LIT if n.s / 4 >= k + .5 else .02
        if k == int(n.s / 4 + .5) and not flash: v = max(v, LIT * max(0., 1 - 2.6 * n.f))
        if flash: v = LIT * 1.4 if blink else .02
        shine(LAMP[k], v)
    down, up = ease((new + .3) / .3), ease((new + .04) / .34) + .05 * spring(new - .34, 2.6, 6.); move('d8', z=-10 * down, show=new < 0); move('d9', z=-10 * (1 - up), show=new >= 0)
    for kk, t, x, q, s in KNOBS:
        c = 1.6 * spring(n.f, 3., 9.) if kk == 'steps' and n.i is not None else 3.5 * n.pulse if kk == 'heart' else 0.; move(kk, a=-135 + 270 * q + c, about=(x, KY))
    w = n.w if n.i is None else .55 * n.w + .45 * late(n, .10); move('wheel', a=-WHEEL * w)
