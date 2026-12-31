"""EIGHT STONES, second drawing. Three great circles cut the dial into eight stones: malachite, cream onyx, pale jade, black onyx, all in one green mood. Hair-thin raised gold wire between them, polish as deep as water, gold leaf numbers, broad gold hands. A gold ball rolls round the edge. When the wrist turns, one stone after the other answers the light."""
exec(open(os.path.join(HERE, 'info_r1_kit.py'), encoding='utf8').read(), globals())
LEAN, SWING, GLOW, EXP = 5., 32., .05, .12
GOLDC = [(1., .735, .36), (1., .76, .42), (1., .70, .50), (.96, .80, .58)][look]; DARK = ['#0a1a13', '#080f22', '#25080f', '#121315'][look]
KINDS = ('ink', 'mal', 'jade', 'cream', 'cream', 'jade', 'mal', 'ink'); WHEN = (-.9, -.6, .55, .15, -.1, -.35, .8, .35); ST = []


def slab(i):
    m = mat(f'st{i}', '#ffffff', .26, 0., Coat_Weight=1., Coat_Roughness=.008, Coat_IOR=1.6, IOR=1.5); a, b = photo(m, 'stones_a.png'), photo(m, 'stones_b.png'); p = psh(m); link(m, a.outputs[0], p.inputs['Base Color']); link(m, b.outputs[0], p.inputs['Emission Color']); link(m, value(m, 'awake', .06), p.inputs['Emission Strength']); return m


def fact(t, x, y, size, s=None, sx=0., sy=0., ss=30.):
    """gold leaf with a dark edge"""
    text(t, x, y, .1, size, INK, 'jost_600', .5, .35, 1.55, 6); text(t, x, y, 1.1, size, LEAF, 'jost_600', .5, .5, .05, 6)
    if s: P = SIGNS[s]; o = plate(s, [shift(q, sx, sy, 0, ss) for q in P], -.3, 1.4, INK, .3, 2); o.data.offset = 1.6 * U; o = plate(s, [shift(q, sx, sy, 0, ss) for q in P], .9, 1.4, LEAF, .45, 3)


def build():
    global INK, LEAF, AU, RUN
    AU = metal('gold', GOLDC, .12); LEAF = glow_(metal('leaf', GOLDC, .30), '#f0c878', .34); INK = mat('ink', DARK, .3, 0., Coat_Weight=.6, Coat_Roughness=.1); S = json.load(open(os.path.join(prep, 'shapes.json')))
    # the wire: a flash can run along it
    RUN = metal('wire', GOLDC, .14); c, l = node(RUN, 'TexCoord'), node(RUN, 'VectorMath', operation='LENGTH'); link(RUN, c.outputs['Object'], l.inputs[0]); q = mth(RUN, 'DIVIDE', mth(RUN, 'SUBTRACT', l.outputs['Value'], value(RUN, 'run', -1.)), .22); e = mth(RUN, 'EXPONENT', mth(RUN, 'MULTIPLY', mth(RUN, 'MULTIPLY', q, q), -1.)); psh(RUN).inputs['Emission Color'].default_value = hexc('#ffe9b8'); link(RUN, mth(RUN, 'ADD', mth(RUN, 'MULTIPLY', e, value(RUN, 'runk', 0.)), .10), psh(RUN).inputs['Emission Strength'])
    part('dial'); plate('bed', [disc(217, n=300)], -10, 6, RUN, .1)
    for i in range(8):
        m = slab(i); ST.append(m)
        for q in S[str(i)]: plate('stone', [q], -8, 7.6, m, .7, 5)
    for x, y, r in ((-62, 60, 171), (98, -44, 150), (-40, -148, 141)):
        q = np.radians(np.linspace(0, 360, 721)); P = np.c_[x + r * np.cos(q), y + r * np.sin(q)]; ok = np.hypot(P[:, 0], P[:, 1]) < 216.5; k = np.where(~ok & np.roll(ok, -1))[0]; s = k[0] + 1; P, ok = np.roll(P[:-1], -s, 0), np.roll(ok[:-1], -s); e = np.where(~ok)[0][0] if (~ok).any() else len(P); tube('wire', np.c_[P[:e], np.full(e, -.15)], 1.15, RUN, 10)
    part('ring'); lathe('lip', [(215, -3), (215, 1.6), (215.8, 2.6), (217.2, 2.6), (218, 1.6), (218, -3)], AU, 360, 30); track = gloss('track', DARK, .04); lathe('track', [(217.5, -2), (217.5, .4), (231, .4), (231, -2)], track, 360, 30)
    lathe('case', [(230, -2), (230, 3.), (230.8, 4.6), (231.8, 5.), (232.6, 4.2), (233, 3.6)] + [(236.6 + 3.6 * math.sin(t), 2.4 + 4.2 * math.cos(t)) for t in np.linspace(-1.35, 1.5, 22)] + [(240.5, -12)], AU, 360, 38)
    for i in range(60): plate('min', [shift(rr(*((2.6, 8.4) if i % 5 == 0 else (1.1, 4.6)), .4, 0, 224.4), 0, 0, i * 6)], .3, .8, LEAF, .15)
    for i in range(12):
        for dx in ((-6., 6.) if i == 0 else (0,)):
            q = lambda w, L: [shift([p], 0, 0, i * 30)[0] for p in rr(w, L, .6, dx, 197)]; plate('edge', [q(10.4, 27.4)], -.6, 1.4, INK, .4); loft('bar', [(q(7.6, 24.6), 0), (q(7.6, 24.6), 2.6), (q(3.2, 20), 5.2)], AU, 0., 1, 1)
    part('facts'); T = fact; T('6,432', -104, 118, 46, 'steps', -104, 158, 34); T('21°', -132, 14, 44, 'sun', -176, 14, 32); T('68', 168, 46, 46, 'heart', 126, 45, 32); T('78%', 152, -96, 42, 'battery', 160, -57, 32); T('10%', 62, -128, 38, 'drop', 62, -92, 30); T('2', -92, -58, 42, 'mail', -126, -58, 31); T('WED 17', -72, -127, 42); T('12:30', -40, -173, 38, 'event', -102, -173, 29)
    for p, L, w, z, tl in (('hour', 116, 13.5, 9, 26), ('min', 190, 11., 17, 30)): part(p); blade(L, w, z, 6.4, AU, tl, .34, .56, .42, INK, 2.3, INK, 3.4)
    part('hub'); lathe('hub', [(15, 14), (15, 23), (13.6, 24.8), (9, 25.4), (8.4, 26.6), (7, 27.6), (0, 27.8)], AU, 128, 30); lathe('hubd', [(17, 12), (17, 21), (15, 21.6)], INK, 128, 30)
    part('sec'); ball('ball', (0, 224.4, 8.2), 7.4, AU, seg=64)
    part(''); sky('#0d0d0c', '#b9b4a8', .75); lamp(316, 46, (2.6, 2.6), 22., (1, .965, .90), see='matt'); lamp(150, 60, (9, 8), 2.2, (.92, .96, 1), see='matt')
    for az, el, w, h, k, c in ((318, 52, 7, 1.2, 10, (1, .97, .9)), (140, 48, 8, .6, 8, (1, .93, .8)), (60, 34, 5, 1., 6, (1, .95, .86)), (236, 30, 5, 1., 6, (1, .9, .74)), (10, 26, 5, 1., 6, (1, .97, .92)), (282, 34, 4, 1., 7, (1, .95, .88))): lamp(az, el, (w, h), k, c, see='shine')
    # a tall window, far away: its panes lie as a faint shine in the polish
    for dx in (-.5, .5):
        for dy in (-.7, .7): d = bpy.data.lights.new('win', 'AREA'); d.shape, d.size, d.size_y, d.energy, d.color = 'RECTANGLE', .9, 1.3, 1.5 * math.pi * 1.17, (1, .98, .95); o = bpy.data.objects.new('win', d); col.objects.link(o); o.location = (-1.7 + dx, 2.4 + dy, 10.5); o.visible_diffuse = o.visible_camera = False


def pose(n):
    b = n.i is None; mi = n.minute if b else 48 + (6 * (ease(n.new / .35) + .10 * spring(n.new - .3, 3., 6.)) if n.new >= 0 else 0.)
    move('hour', n.hour); move('min', mi); move('sec', n.second)
    for i, m in enumerate(ST):
        a = math.exp(-((n.w - WHEN[i]) / .34) ** 2) * min(1., abs(n.w) * 4); base, gain = dict(mal=(.12, .62), jade=(.10, .30), cream=(.06, .22), ink=(.02, .7))[KINDS[i]]; setv(m, 'awake', base + gain * a)
    q = n.new - .05; on = 0 < q < 1.2 and not b; setv(RUN, 'run', q * 2.6 if on else -1.); setv(RUN, 'runk', 5. * (1 - ease((q - .5) / .5)) if on else 0.)
