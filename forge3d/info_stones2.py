"""EIGHT STONES, second drawing. Three great circles cut the dial into eight stones: malachite, cream onyx, pale jade, black onyx, all in one green mood. Hair-thin raised gold wire between them, polish as deep as water, gold leaf numbers, broad gold hands. A gold ball rolls round the edge. When the wrist turns, one stone after the other answers the light."""
exec(open(os.path.join(HERE, 'info_r1_kit.py'), encoding='utf8').read(), globals())
LEAN, SWING, GLOW, EXP = 5., 32., .05, .34
GOLDC = [(1., .735, .36), (1., .76, .42), (1., .70, .50), (.96, .80, .58)][look]; DARK = ['#0a1a13', '#080f22', '#25080f', '#1a0b27'][look]
KINDS = ('ink', 'mal', 'jade', 'cream', 'cream', 'jade', 'mal', 'ink'); ST = []
WATCH = 'ONLY' in globals()                                                          # info_parts.py takes it apart for the watch: no band and no flash; lit = the stones with the light of the band everywhere
APART = dict(live=('facts',), base=dict(w=(0, -1, 1), lean=False), turn=dict(hour=8, min=8, sec=8), layers=dict(hub=dict(parts=('hub',), shade=True), lit=dict(parts=('dial',), also=True, t=999)))


def slab(i):
    m = mat(f'st{i}', '#ffffff', .26, 0., Coat_Weight=1., Coat_Roughness=.03, Coat_IOR=1.6, IOR=1.5); a, b = photo(m, 'stones_a.png'), photo(m, 'stones_b.png'); p = psh(m); link(m, a.outputs[0], p.inputs['Base Color']); link(m, b.outputs[0], p.inputs['Emission Color']); c, d = node(m, 'TexCoord'), node(m, 'VectorMath', operation='DOT_PRODUCT'); d.inputs[1].default_value = (.77, -.64, 0); link(m, c.outputs['Object'], d.inputs[0]); g = lambda tag: mth(m, 'EXPONENT', mth(m, 'MULTIPLY', mth(m, 'POWER', mth(m, 'ABSOLUTE', mth(m, 'DIVIDE', mth(m, 'SUBTRACT', d.outputs['Value'], value(m, tag, -9.)), .56)), 2.), -1.))
    lo, up = dict(mal=(.12, .62), jade=(.10, .30), cream=(.06, .22), ink=(.02, .7))[KINDS[i]]; link(m, mth(m, 'ADD', mth(m, 'MULTIPLY', mth(m, 'ADD', mth(m, 'ADD', g('band1'), g('band2')), value(m, 'flat', 0.)), up), lo), p.inputs['Emission Strength']); return m


def wire(i):
    """gold wire: at the new minute a flash runs along it; at the wrist the three circles flash one after the other"""
    m = metal(f'wire{i}', GOLDC, .14); c, l = node(m, 'TexCoord'), node(m, 'VectorMath', operation='LENGTH'); link(m, c.outputs['Object'], l.inputs[0]); q = mth(m, 'DIVIDE', mth(m, 'SUBTRACT', l.outputs['Value'], value(m, 'run', -1.)), .22); e = mth(m, 'EXPONENT', mth(m, 'MULTIPLY', mth(m, 'MULTIPLY', q, q), -1.)); psh(m).inputs['Emission Color'].default_value = hexc('#ffe9b8'); link(m, mth(m, 'ADD', mth(m, 'ADD', mth(m, 'MULTIPLY', e, value(m, 'runk', 0.)), value(m, 'flash', 0.)), .10), psh(m).inputs['Emission Strength']); return m


def fact(t, x, y, size, s=None, sx=0., sy=0., ss=30., pale=False):
    """raised gold leaf on a dark stone, dark letters cut into a pale stone"""
    m = INK if pale else LEAF; z, k = (-.15, .10) if pale else (.4, .5); text(t, x, y, z, size, m, 'jost_600', k, .06 if pale else .45, .08 if pale else .35, 6)
    if s: plate(s, [shift(q, sx, sy, 0, ss) for q in SIGNS[s]], z - .4, .7 if pale else 1.6, m, .1 if pale else .45, 3)


def build():
    global INK, LEAF, AU, RUN
    AU = glow_(metal('gold', GOLDC, .15), '#f0c070', .13); LEAF = glow_(metal('leaf', GOLDC, .30), '#f6cf82', .55); INK = mat('ink', DARK, .3, 0., Coat_Weight=.6, Coat_Roughness=.1); S = json.load(open(os.path.join(prep, 'shapes.json')))
    # the wire: a flash can run along it
    RUN = [wire(i) for i in range(4)]
    part('dial'); plate('bed', [disc(217, n=300)], -10, 6, RUN[3], .1)
    for i in range(8):
        m = slab(i); ST.append(m)
        for q in S[str(i)]: plate('stone', [q], -8, 7.6, m, .7, 5)
    for j, (x, y, r) in enumerate(((-62, 60, 171), (98, -44, 150), (-40, -148, 141))):
        q = np.radians(np.linspace(0, 360, 721)); P = np.c_[x + r * np.cos(q), y + r * np.sin(q)]; ok = np.hypot(P[:, 0], P[:, 1]) < 216.5; k = np.where(~ok & np.roll(ok, -1))[0]; s = k[0] + 1; P, ok = np.roll(P[:-1], -s, 0), np.roll(ok[:-1], -s); e = np.where(~ok)[0][0] if (~ok).any() else len(P); tube('wire', np.c_[P[:e], np.full(e, -.15)], 1.15, RUN[j], 10)
    part('ring'); lathe('lip', [(215, -3), (215, 1.6), (215.8, 2.6), (217.2, 2.6), (218, 1.6), (218, -3)], AU, 360, 30); track = gloss('track', DARK, .04); lathe('track', [(217.5, -2), (217.5, .4), (231, .4), (231, -2)], track, 360, 30)
    lathe('case', [(230, -2), (230, 3.), (230.8, 4.6), (231.8, 5.), (232.6, 4.2), (233, 3.6)] + [(236.6 + 3.6 * math.sin(t), 2.4 + 4.2 * math.cos(t)) for t in np.linspace(-1.35, 1.5, 22)] + [(240.5, -12)], AU, 360, 38)
    for i in range(60):
        if i % 5: plate('min', [shift(rr(1.1, 4.6, .4, 0, 224.4), 0, 0, i * 6)], .3, .8, LEAF, .15)
    for i in range(12):
        for dx in ((-6., 6.) if i == 0 else (0,)):
            q = lambda w, L: [shift([p], 0, 0, i * 30)[0] for p in rr(w, L, .6, dx, 223.6)]; loft('bar', [(q(7., 14.), 0), (q(7., 14.), 1.8), (q(3.6, 10.6), 3.6)], LEAF, 0., 1, 1)
    part('facts'); T = fact; T('6,432', -104, 118, 46, 'steps', -104, 158, 34); T('21°', -132, 14, 44, 'sun', -176, 14, 32); T('68', 168, 46, 46, 'heart', 126, 45, 32, True); T('78%', 152, -96, 42, 'battery', 160, -57, 32, True); T('10%', 62, -128, 38, 'drop', 62, -92, 30); T('2', -92, -58, 42, 'mail', -126, -58, 31, True); T('WED 17', -100, -127, 37, pale=True); T('12:30', -30, -174, 38, 'event', -90, -174, 29, True)
    for p, L, w, z, tl in (('hour', 116, 13.5, 9, 26), ('min', 190, 11., 17, 30)): part(p); blade(L, w, z, 6.4, AU, tl, .34, .56, .42, INK, 4.0, INK, 3.4)
    part('hub'); lathe('hub', [(15, 14), (15, 23), (13.6, 24.8), (9, 25.4), (8.4, 26.6), (7, 27.6), (0, 27.8)], AU, 128, 30); lathe('hubd', [(17, 12), (17, 21), (15, 21.6)], INK, 128, 30)
    part('sec'); ball('ball', (0, 224.4, 8.2), 7.4, AU, seg=64)
    part(''); sky('#0d0d0c', '#cfc9bb', 1.); lamp(316, 46, (2.6, 2.6), 22., (1, .965, .90), see='matt'); lamp(150, 60, (9, 8), 2.2, (.92, .96, 1), see='matt')
    for az, el, w, h, k, c in ((318, 52, 7, 1.2, 10, (1, .97, .9)), (140, 48, 8, .6, 8, (1, .93, .8)), (60, 34, 5, 1., 6, (1, .95, .86)), (236, 30, 5, 1., 6, (1, .9, .74)), (10, 26, 5, 1., 6, (1, .97, .92)), (282, 34, 4, 1., 7, (1, .95, .88))): lamp(az, el, (w, h), k, c, see='shine')
    band(k=1.1)


def pose(n):
    b = n.i is None; mi = n.minute if b else 48 + (6 * (ease(n.new / .35) + .10 * spring(n.new - .3, 3., 6.)) if n.new >= 0 else 0.)
    move('hour', n.hour); move('min', mi); move('sec', n.second)
    for m in ST: setv(m, 'band1', -2.75 + 5.3 * n.w); setv(m, 'band2', 2.75 + 5.3 * n.w)
    q = n.new - .05; on = 0 < q < 1.2 and not b
    for j, m in enumerate(RUN): setv(m, 'run', q * 2.6 if on else -1.); setv(m, 'runk', 5. * (1 - ease((q - .5) / .5)) if on else 0.); setv(m, 'flash', 2.6 * math.exp(-((abs(n.w) - (.30, .60, .90, 9.)[j]) / .10) ** 2))
    if WATCH: [(setv(m, 'band1', -9.), setv(m, 'band2', -9.), setv(m, 'flat', float(n.t > 900))) for m in ST]; [(setv(m, 'run', -1.), setv(m, 'runk', 0.), setv(m, 'flash', 0.)) for m in RUN]
