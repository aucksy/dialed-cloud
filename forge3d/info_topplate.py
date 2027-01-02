"""TOP PLATE: the top of a fine camera. Satin chrome, black leather, knurled wheels with engraved scales. The time stands on four figure wheels in a window. Each wheel, needle and window does a job."""
exec(compile(open(os.path.join(HERE, 'info_b1_kit.py'), encoding='utf8').read(), 'info_b1_kit.py', 'exec'), globals())
LEAN, SWING, EXP = 8., 46., .1
CHROME, LEATHER, INK, RED = [((.80, .80, .79), '#262320', '#141414', '#d8261c'), ((.10, .10, .105), '#4a1f14', '#f3ecdc', '#ff5a2a'), ((.83, .70, .48), '#1f2a24', '#17150f', '#c8301c'), ((.62, .60, .57), '#5b3a22', '#141414', '#c8301c')][look]
S = json.load(open(os.path.join(HERE, 'info_data', 'b1_shapes.json')))
WX = (-117., -48., 48., 117.)


def knurl(n, x, y, R, z0, z1, m, teeth, deep=1.9):
    """a wheel with a cut edge: teeth all round, a soft shoulder over them"""
    a = np.linspace(0, 360, teeth * 4, endpoint=False); q = np.tile([0, .5, 1., .5], teeth); O = lambda r, d: [at(t, r - d * (1 - k))[:2] for t, k in zip(a, q)]; P = lambda r, d=deep: [(u + x, v + y) for u, v in O(r, d)]
    return loft(n, [(P(R - 1.2, .6), z0), (P(R), z0 + 1.6), (P(R), z1 - 2.2), (P(R - 1.6, .5), z1)], m, inner=2, sharp=24)


def window(p, x, y, R, z, rim, glass, back):
    """a small round window: a turned ring, black enamel, glass"""
    lathe(p, [(0, z), (R - 3, z), (R - 3, z + 4), (R - 2.2, z + 4.8), (R + 1.2, z + 4.8), (R + 2.4, z + 3.4), (R + 2.4, z - 8)], [back, rim][1], 180, xy=(x, y)); plate(p + 'b', [disc(R - 2.9, x, y)], z, .8, back, .1); q = plate(p + 'g', [disc(R - 2.6, x, y)], z + 3.4, .8, glass, .3); q.visible_shadow = False


def build():
    ch = cut('chrome', CHROME, .34, .08, 'blast', 0, .26, .9); dark = cut('dark', (.030, .030, .032), .34, .14, 'blast', 0, .2); pol = metal('polish', STEEL, .09); ink, white, red = matte('ink', INK, .5), matte('white', '#f8f3e6', .5), gloss('red', RED, .1); black = mat('black', '#060607', .6, 0., Specular_IOR_Level=.15); glass = pane('pane', shine_=.45)
    le = mat('leather', LEATHER, .5, 0., Coat_Weight=.25, Coat_Roughness=.3); c, v, b2 = node(le, 'TexCoord'), node(le, 'TexVoronoi', feature='SMOOTH_F1'), None; link(le, c.outputs['Object'], v.inputs['Vector']); v.inputs['Scale'].default_value = 17.; bump(le, v.outputs['Distance'], .035, .75)
    plate('leather', [disc(237, n=240)], -10, 8, le, .4)
    well = [rr(306, 108, 15)]
    H1 = [disc(61.6, -108, 132, 180)], [disc(61.6, 108, 132, 180)], [disc(38, 0, 148, 160)]; plate('up', [S['plate_up'], *H1[0], *H1[1]], -4, 18, ch, 2., 3); plate('low', [S['plate_low'], disc(61.6, 108, -132, 180)], -4, 18, ch, 2., 3)
    for y in (132, -132):
        for x in (-108, 108):
            if (x, y) != (-108, -132): plate('pit', [disc(63, x, y, 120)], -3.5, 1.5, dark, .2)
    lathe('rim', [(234, -8), (234, 15), (235.2, 16.6), (238.6, 16.6), (240.5, 14), (240.5, -8)], pol, 360)
    # the window of the time
    plate('frame', [rr(330, 128, 24)] + well, -4, 25, ch, 3.2, 4); plate('lip', [rr(306, 108, 15), rr(300, 102, 12)], 10, 6, dark, 1.5, 2); plate('behind', [rr(312, 112, 14)], -3.4, .8, black, .1)
    wm = mat('wheel', '#ffffff', .42, 0., Coat_Weight=.2, Coat_Roughness=.25); rolled(wm, 'wheel.png', 66, 0, 11, 160)
    global DR; DR = []
    for i, x in enumerate(WX):
        m = wm.copy(); next(q for q in m.node_tree.nodes if q.bl_idname == 'ShaderNodeMapping').inputs['Location'].default_value = (.5 - x / 66, .5, 0); part(f'w{i}'); drum('w', x - 33, x + 33, 0, 11, 160, m, 181, 180)
    part(''); plate('mid', [rr(27, 104, 2)], 4, 8.5, ch, 1., 2)
    for y in (17, -17): ball('dot', (0, y, 13), 5.4, red, (1, 1, .5))
    g = plate('glass', [rr(303, 105, 14)], 16.5, 1, glass, .4); g.visible_shadow = False
    # the wheels: steps in % of the goal, the weather, the battery
    for k, x, y, body, on, vals, sg in (('steps', -108, 132, 0, white, [str(i * 10) for i in range(10)], 'steps'), ('temp', 108, 132, 1, ink, [str(i * 5 - 10) for i in range(10)], 'sun'), ('batt', 108, -132, 1, ink, [str(i * 10) for i in range(10)], 'battery')):
        face = spun('sp' + k, CHROME if body else (.045, .045, .047), x, y, .26, .16); part(k); knurl('kn', x, y, 59.5, -2, 30, pol if body else dark, 64); lathe('top', [(34, 30.2), (52.2, 30.2), (53.4, 29.6)], face, 240, xy=(x, y))
        for i, t in enumerate(vals):
            a = i * 36; X, Y, _ = at(a, 43.6); put(t, x + X, y + Y, 9.6, on, 30, 'din', a=a, thick=.5)
            for j in range(5): X, Y, _ = at(a + j * 7.2, 51 if j else 50.6); plate('t', [shift(rr(.9 if j else 1.5, 2.2 if j else 3.2, .2), x + X, y + Y, a + j * 7.2)], 30, .5, on, .05, 1)
        part(''); window(k + 'w', x, y, 34, 31, pol, glass, black); plate('mark', [[(x - 3.6, y + 37.6), (x + 3.6, y + 37.6), (x, y + 32)][::-1]], 35.5, 1.4, red, .3)
        sign(sg, x, y + 19.5, 31.7, 14, white, .5, .08); global NUM
        if k == 'steps': part('num'); live('6432', x, y - 3, 24, white, 31.7, 'bigshouldersdisplay_800', .8); part('')
        else: put({'temp': '21°', 'batt': '78'}[k], x + (2 if k == 'temp' else 0), y - 3, 24, white, 31.7, 'din')
    # the heart: a needle over cream paper
    pen = matte('pen', '#141414', .5); x, y = -108, -132; lathe('hr', [(50, 11), (50, 17), (51.5, 19), (57, 19), (59.5, 16.5), (59.5, 13)], pol, 240, xy=(x, y)); plate('paper', [disc(51, x, y)], 13.5, .8, matte('paper', '#f4ecd8', .6), .1)
    for i in range(29):
        a = -84 + i * 6; mj = i % 4 == 0; X, Y, _ = at(a, 44.5 if mj else 46); plate('t', [shift(rr(1.4 if mj else .8, 6 if mj else 3, .2), x + X, y + Y - 4, a)], 14.2, .4, pen if a < 48 else red, .05, 1)
        if mj and i % 8 == 4: X, Y, _ = at(a, 34.5); put(str(40 + i * 5), x + X, y + Y - 4, 9.5, pen, 14.2, 'din', a=0, thick=.4)
    part('needle'); plate('n', [[(x - 1.3, y - 14), (x + 1.3, y - 14), (x + .5, y + 39), (x - .5, y + 39)]], 18, .9, red, .2); part(''); lathe('cap', [(0, 20.4), (3.6, 20.2), (4.8, 19), (4.8, 14)], pol, 60, xy=(x, y - 4))
    sign('heart', x - 17, y - 25, 14.2, 17, red, .5, .08); put('68', x + 9, y - 25, 20, pen, 14.2, 'din', thick=.5); g = plate('hg', [disc(50.5, x, y)], 21.5, .8, glass, .3); g.visible_shadow = False
    # the date: a frame counter under a small lens
    window('date', 0, 148, 36, 13.8, pol, glass, black); put('WED', 0, 166, 12.5, matte('or', '#ffb45e', .5), 14.6, 'din', gap=.08); put('17', 0, 142, 27, white, 14.6, 'din')
    # two small windows in the leather
    for q, x, sg, t in (('mail', -200, 'mail', '2'), ('rain', 200, 'drop', '10%')): window(q, x, 0, 27, 3, pol, glass, black); sign(sg, x, 10, 3.8, 16, white, .5, .08); put(t, x, -10, 17, white, 3.8, 'din')
    # the crank: it turns once a minute
    x, y = 0, -152; lathe('seat', [(33.6, 14), (39, 14), (39.8, 14.6), (39.8, 12)], spun('seat', (.05, .05, .052), x, y, .3), 180, xy=(x, y))
    for i in range(60): a = i * 6; X, Y, _ = at(a, 44.5); plate('t', [shift(rr(1.3 if i % 5 == 0 else .7, 5 if i % 5 == 0 else 3, .2), x + X, y + Y, a)], 14, .4, ink, .05, 1)
    part('crank'); knurl('ck', x, y, 32, 12, 24, pol, 48, 1.5); lathe('ct', [(0, 24.3), (28, 24.3), (29, 23.6)], spun('ct', CHROME, x, y, .22), 180, xy=(x, y)); plate('arm', [shift([(-6.5, -9), (6.5, -9), (5, 22), (-5, 22)], x, y)], 25, 4.5, ch, 1.2, 3); lathe('knob', [(0, 40), (5, 39.6), (6.6, 37.5), (5.2, 33), (6, 29)], dark, 60, xy=(x, y + 19)); lathe('screw', [(0, 31.4), (4, 31.2), (5, 30), (5, 29)], pol, 60, xy=(x, y)); plate('slot', [shift(rr(8.4, 1.4, .3), x, y, 40)], 31.2, .5, dark, .1); plate('tip', [shift([(-2, 25), (2, 25), (0, 30.5)][::-1], x, y)], 24.2, 1, red, .2); part('')
    glints(2.2, 100.); studio(.88, 14.5, (1, .97, .93), 42); lamp(330, 79, (5, 3), .9, (1, .97, .93), see='shine')


def pose(n):
    glint(n, 980., 1330.); new = max(0., n.new); k = ease(new / .32) + .05 * spring(new - .16, 3., 6.); D4 = (1, 0, 0, 8 + (k if n.i is not None else 0)); hang = lambda by: 1.0 * late(n, by) if n.i is not None else 0.
    for i, v in enumerate(D4): move(f'w{i}', tip=36. * v, toward=0, about=(0, 0, 11 - 160))
    move('steps', a=-64.3 * 3.6, about=(-108, 132)); move('temp', a=-(21 + 10) / 5 * 36, about=(108, 132)); move('batt', a=-78 * 3.6, about=(108, -132)); say('num', str(n.steps)); x, y = -108, -132
    move('needle', a=-84 + 28 * 6 * (68 - 40) / 140 + 5.5 * n.pulse + 7 * (late(n, .06) if n.i is not None else 0), about=(x, y - 4)); move('crank', a=n.second, about=(0, -152))
