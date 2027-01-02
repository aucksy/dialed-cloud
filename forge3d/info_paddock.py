"""PADDOCK: the heart of a racing wheel. Carbon, a bright display with the time, fifteen shift lamps for the seconds, knobs of coloured metal: each knob stands at its value. In a turn of the wrist the wheel stays level."""
exec(compile(open(os.path.join(HERE, 'info_b1_kit.py'), encoding='utf8').read(), 'info_b1_kit.py', 'exec'), globals())
LEAN, SWING, GLOW, EXP = 6., 34., .25, .35
S = json.load(open(os.path.join(HERE, 'info_data', 'b1_shapes.json')))
TRIM = []; COL = dict(green='#1fbf5a', blue='#1f7dff', red='#f0262c', yellow='#ffc21a', orange='#ff7a14', white='#eef0f2'); LAMP = {}
KNOBS = [('batt', 'BATTERY', '78%', -116, 'green', .78), ('steps', 'STEPS', '6432', 0, 'blue', .643), ('heart', 'HEART', '68', 116, 'red', .25)]
BUTTONS = [('sun', '21°', -86, 'yellow'), ('drop', '10%', 0, 'blue'), ('mail', '2', 86, 'orange')]
KY, KR = -74., 25.


def ano(n, c, rough=.24): return spun(n, tuple(lin(int(c[i:i + 2], 16) / 255) * 1.05 + .01 for i in (1, 3, 5)), 0, 0, rough, .12)


def build():
    cb = mat('carbon', '#ffffff', .27, .8, Coat_Weight=1., Coat_Roughness=.035, Coat_IOR=1.42); i = photo(cb, 'weave.png'); link(cb, i.outputs[0], psh(cb).inputs['Base Color']); h = photo(cb, 'weave_h.png', True); bump(cb, h.outputs[0], .02, .55)
    part('back'); plate('back', [disc(260)], -44, 6, mat('back', '#050506', .6), .4); part('')
    al = cut('alu', (.55, .56, .58), .3, .08, 'blast', 0, .16); ti = metal('ti', (.55, .52, .49), .2); dark = cut('dark', (.035, .036, .04), .36, .12); rubber = grain(matte('rubber', '#0b0b0d', .62), 60, .2); trim = cut('trim', (.72, .73, .75), .26, .06, 'blast', 0, .12); grip = mat('grip', '#1c1c1f', .85, 0., Sheen_Weight=.6, Sheen_Roughness=.4); noise(grip, 70, 4., (1, 1, 1), .012, .6); thread = matte('thread', COL['orange'], .5); white = matte('white', '#f6f6f2', .5)
    plate('plate', [S['pad_plate'], rr(346, 144, 15, 0, 54)], -14, 14, cb, 2.4, 5); c0 = [tuple(np.array(p) * 1.0) for p in S['pad_plate']]; tube('edge', [(*p, -4.5) for p in c0], 1.7, trim, 10, True)
    for s, g in ((-1, S['pad_gripl']), (1, S['pad_gripr'])):
        # a roll of soft leather that follows the circle, with a seam of orange thread
        plate('grip', [g], -18, 24, grip, 10, 8)
        for a in np.linspace(-27, 27, 23): X, Y, _ = at(90 * s + a, 212); X2, Y2, _ = at(90 * s + a + .75, 217.5); tube('st', [(X, Y, 4.6), ((X + X2) / 2, (Y + Y2) / 2, 7.4), (X2, Y2, 6.4)], .85, thread, 8)
    TRIM.append(trim)
    # the display
    plate('bezel', [rr(352, 152, 20, 0, 54), rr(330, 130, 9, 0, 54)], -6, 12, trim, 2.6, 4); plate('lip', [rr(334, 134, 11, 0, 54), rr(326, 126, 7, 0, 54)], -3, 5, dark, 1., 2); plate('lcd', [rr(332, 132, 7, 0, 54)], -8, 6, mat('lcd', '#020304', .6, 0., Specular_IOR_Level=.1), .2)
    tm = light('time', '#f3f7ff', 2.1); cy = light('cy', '#4fd2ff', 1.6); am = light('am', '#ffb52e', 1.7); dim = light('dim', '#27313d', .55)
    (F, cx), (F9, _) = row('1008', 0, 38, 88, 'saira', .09, .13, .13), row('1009', 0, 38, 88, 'saira', .09, .13, .13)
    for k, O in enumerate(F + F9[3:]): part(f'd{k}'); plate('d', O, -2, .4, tm, .05, 1)
    part('colon'); [plate('c', [rr(12, 12, 2.5, cx, y)], -2, .4, tm, .05) for y in (56, 20)]; part('')
    put('WED 17 JUN', -150, 103, 16, cy, -2, 'saira', 'LEFT', thick=.4, bevel=.05, gap=.05); put('SEC', 101, 103, 10.5, light('g', '#8fa0b2', .9), -2, 'saira', thick=.3, bevel=.05, gap=.05); part('sec'); live('36', 150, 103, 17, am, -2, 'sairasemicondensed_600', .688, 'RIGHT'); part(''); plate('rule', [rr(302, 1.2, .3, 0, 90)], -2, .3, dim, .05)
    g = plate('pane', [rr(329, 129, 8, 0, 54)], 2.4, .8, pane('pane', shine_=.35), .2); g.visible_shadow = False
    # the shift lamps
    plate('strip', [sector(-46, 46, 189, 213, 60)], -2, 6, dark, 1.8, 3)
    for k in range(15):
        a = (k - 7) * 6.1; c = ('green', 'red', 'blue')[k // 5]; m = LAMP[k] = mat(f'lamp{k}', tuple(v * .10 for v in hexc(COL[c])[:3]), .25, 0., Coat_Weight=.4, Coat_Roughness=.05, Emission_Color=COL[c], Emission_Strength=.0); X, Y, _ = at(a, 201); plate('seat', [shift(rr(16.4, 14.4, 4.2), X, Y, a)], 3.6, 1.2, al, .5, 2); plate('lamp', [shift(rr(13, 11, 3.2), X, Y, a)], 4.2, 3.4, m, 1.5, 4)
    # three knobs, each one stands at its value
    for k, w, v, x, c, q in KNOBS:
        lathe('base', [(KR - 1, 1.2), (KR + 12, 1.2), (KR + 13, 0)], dark, 160, xy=(x, KY)); lathe('ring', [(KR + 12, 0), (KR + 12, 1.6), (KR + 12.8, 2.4), (KR + 14.2, 2.4), (KR + 15, 1.4), (KR + 15, 0)], trim, 160, xy=(x, KY)); tint = light('t' + k, COL[c], .9)
        for i in range(31):
            a = -135 + i * 9; X, Y, _ = at(a, KR + 7.6); mj = i % 5 == 0; plate('t', [shift(rr(2.2 if mj else 1.3, 7 if mj else 4.4, .4), x + X, KY + Y, a)], 1.2, .4, tint if i / 30 <= q + .01 else white if mj else matte('off', '#77797f'), .05, 1)
        m = ano('ano' + k, COL[c]); part(k); knurl('kn', x, KY, KR, 1.4, 22, m, 26, 2.6); lathe('kt', [(0, 21.4), (KR - 7.5, 21.6), (KR - 6, 22.4), (KR - 4.6, 22.2)], m, 120, xy=(x, KY)); plate('point', [rr(4, 16, 1.6, x, KY + 13)], 21.8, 1.6, white, .4, 2); part('')
        tag(x, -134, 92, 40, rubber); put(w, x, -122.5, 8.8, matte('tx' + k, COL[c] if c != 'blue' else '#5aa6ff', .5), 5, 'saira', thick=.7, gap=.08); put(v, x, -140.5, 19.5, white, 5, 'saira', thick=.7, gap=.02)
    for sg, v, x, c in BUTTONS:
        Y = -183; P = word(v, 0, 0, 16.5, 'saira', gap=.02); wd = 2 * max(p[0] for q in P for p in q); L = 32 + 4 + wd; X = x - L / 2 + 16; tag(x, Y, 78, 25, rubber); lathe('br', [(12.2, 0), (12.2, 7), (13, 8), (15, 8), (16, 6.6), (16, 0)], al, 120, xy=(X, Y)); part('b' + sg); lathe('bt', [(0, 10.6), (7.5, 10.8), (10.4, 11.6), (11.6, 10.6), (11.9, 8), (11.9, 0)], gloss('b' + sg, COL[c], .1), 120, xy=(X, Y)); sign(sg, X, Y, 10.7, 14.5, white if c != 'yellow' else matte('bk', '#141414'), .6, .1); part(''); put(v, x + L / 2 - wd / 2, Y, 16.5, white, 5, 'saira', thick=.7, gap=.02)
    lathe('rim', [(233, -20), (233, 4), (234.4, 6), (238, 6), (240, 3.6), (240, -20)], dark, 360)
    glints(3., 80.); studio(1.25, 14, (1, .97, .94), 44); [lamp(a, 60, (2.2, 7), k, see='shine') for a, k in ((285, 3.4), (75, 2.4), (180, 2.))]; lamp(25, 66, (7, .8), 5., (.9, .95, 1), see='shine')


def bolt(x, y, r, m, dark):
    lathe('bolt', [(0, 2.6), (r * .5, 2.6), (r * .52, 4.6), (r * .8, 4.8), (r, 3.6), (r, 0)], m, 48, xy=(x, y)); plate('hex', [[(x + r * .52 * math.cos(a), y + r * .52 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 7)[:-1]]], 2.6, .5, dark, .05, 1)


def tag(x, y, w, h, m): plate('tag', [rr(w, h, 6, x, y)], -1, 6, m, 1.6, 3); plate('tr', [rr(w + 4, h + 4, 8, x, y), rr(w - .5, h - .5, 6, x, y)], -1, 3.4, TRIM[0], .8, 2)


def knurl(n, x, y, R, z0, z1, m, teeth, deep=1.9):
    a = np.linspace(0, 360, teeth * 8, endpoint=False); q = np.tile([0, .4, .8, 1., 1., 1., .8, .4], teeth); P = lambda r, d=deep: [(u + x, v + y) for u, v in (at(t, r - d * (1 - k))[:2] for t, k in zip(a, q))]
    return loft(n, [(P(R), z0), (P(R - .6), z1 - 2.4), (P(R - 1.4, deep * .8), z1 - .6), (P(R - 3, deep * .3), z1)], m, dish=.6, inner=3, sharp=30)


def pose(n):
    glint(n, 900., 1230.); new = n.new; s = n.s; flash = 0 <= new < .75; on = flash and int(new / .125) % 2 == 0
    for k in range(15):
        lit = s / 4 >= k + .5 if not flash else on; v = .85 if lit else .05
        if not flash and not lit and k == int(s / 4 + .5): v = .05 + .8 * max(0, 1 - 3 * n.f)
        if n.i is not None and new >= .75 and k == int(((new - .75) * 16) % 28 if (new - .75) * 16 < 15 else 99): v = .85
        shine(LAMP[k], v)
    old = new < 0; move('d3', show=old); move('d4', show=not old); move('colon', show=n.f < .55); say('sec', f'{n.tick:02d}')
    for k, w, v, x, c, q in KNOBS:
        click = 0.
        if k == 'steps' and n.i is not None: click = 1.2 * spring(n.f, 3., 9.)
        if k == 'heart': click = 4. * n.pulse
        move(k, a=-135 + 270 * q + click, about=(x, KY))
    for i, (sg, *_ ) in enumerate(BUTTONS): p = 3.4 * ease(n.f / .1) * (1 - ease((n.f - .16) / .16)) if n.tick % 4 == i and n.i is not None else 0.; move('b' + sg, z=-p)
    if n.i is not None: whole(-13 * (n.w * .75 + .25 * late(n, .12)))
    else: whole(-13 * n.w)
