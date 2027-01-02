"""TOP PLATE, taken apart for the watch (the loved scene is info_topplate.py). The words, the numbers of the scales and the figures of the time are never taken from here: the watch writes them, or topplate_art.py draws them.
The window of the time is drawn twice, with wheels full of ink and with bare wheels: from the two pictures topplate_art.py solves the shadow of the frame and the glass that lie over the figures."""
exec(compile(open(os.path.join(HERE, 'info_b1_kit.py'), encoding='utf8').read(), 'info_b1_kit.py', 'exec'), globals())
LEAN, SWING, EXP = 8., 46., .1
S = json.load(open(os.path.join(HERE, 'info_data', 'b1_shapes.json'))); WX = (-117., -48., 48., 117.)
BR = (.86, .62, .30)
# plate = (colour of the flat side, colour of its edges); metal: the flat side is bare metal, else paint. polish = rings; face = tops of the two pale wheels; dark = the black wheel
L = [dict(flat=(.80, .80, .79), edge=(.80, .80, .79), bare=True, leather='#262320', polish=STEEL, face=(.80, .80, .79), dark=(.030, .030, .032), top=(.045, .045, .047), ink='#141414', mark='#141414', wheel=('#fffdf4', '#0e0e0f'), glass='#060607', paper='#f4ecd8'),
     dict(flat=(.012, .012, .013), edge=BR, bare=False, leather='#7a2c17', polish=BR, face=BR, dark=(.030, .028, .026), top=(.045, .043, .040), ink='#17120a', mark='#f0d9a6', wheel=('#15130f', '#f1e8d2'), glass='#070605', paper='#f4e9cf'),
     dict(flat=(.88, .66, .36), edge=(.95, .74, .42), bare=True, leather='#0f3d2b', polish=(.95, .76, .46), face=(.92, .74, .46), dark=(.012, .052, .036), top=(.018, .070, .050), ink='#1a1408', mark='#1a1408', wheel=('#fff3d6', '#0b2a1f'), glass='#04100b', paper='#f7edd4'),
     dict(flat=(.035, .085, .23), edge=(.80, .82, .86), bare=False, leather='#a5622c', polish=STEEL, face=(.80, .81, .83), dark=(.016, .030, .075), top=(.022, .042, .105), ink='#10151f', mark='#e9edf4', wheel=('#fdf8ea', '#0d1424'), glass='#050810', paper='#f3eee0')][look]
RED, CHROME = '#d8261c', L['face']


def skin(n, flat, edge, rough, k, e=.09):
    """painted or dyed metal: the flat side has the colour `flat`, every slanted edge is worn down to the bare metal `edge`"""
    m = cut(n, edge, rough, e, 'blast', 0, k, .9); g, s, r, x, y = node(m, 'NewGeometry'), node(m, 'SeparateXYZ'), node(m, 'MapRange'), node(m, 'MixRGB'), node(m, 'MapRange'); link(m, g.outputs['True Normal'], s.inputs[0])
    for q, lo, hi in ((r, 0., 1.), (y, 1., .72)): link(m, s.outputs[2], q.inputs[0]); q.inputs[1].default_value, q.inputs[2].default_value, q.inputs[3].default_value, q.inputs[4].default_value = .9, .985, lo, hi
    x.inputs[1].default_value, x.inputs[2].default_value = (*edge, 1), (*flat, 1); link(m, r.outputs[0], x.inputs[0]); link(m, x.outputs[0], psh(m).inputs['Base Color']); link(m, y.outputs[0], psh(m).inputs['Metallic']); return m


def knurl(n, x, y, R, z0, z1, m, teeth, deep=1.9):
    """a wheel with a cut edge: teeth all round, a soft shoulder over them"""
    a = np.linspace(0, 360, teeth * 4, endpoint=False); q = np.tile([0, .5, 1., .5], teeth); O = lambda r, d: [at(t, r - d * (1 - k))[:2] for t, k in zip(a, q)]; P = lambda r, d=deep: [(u + x, v + y) for u, v in O(r, d)]
    return loft(n, [(P(R - 1.2, .6), z0), (P(R), z0 + 1.6), (P(R), z1 - 2.2), (P(R - 1.6, .5), z1)], m, inner=2, sharp=24)


def window(p, ring, x, y, R, z, rim, glass, back):
    """a small round window: a turned ring (a part of its own: its light runs round with the wrist), black enamel, glass"""
    part(ring); lathe(p, [(0, z), (R - 3, z), (R - 3, z + 4), (R - 2.2, z + 4.8), (R + 1.2, z + 4.8), (R + 2.4, z + 3.4), (R + 2.4, z - 8)][1:], rim, 180, xy=(x, y)); part('')
    plate(p + 'b', [disc(R - 2.9, x, y)], z, .8, back, .1); q = plate(p + 'g', [disc(R - 2.6, x, y)], z + 3.4, .8, glass, .3); q.visible_shadow = False


def build():
    ch = cut('chrome', L['flat'], .34, .08, 'blast', 0, .26, .9) if L['bare'] else skin('paint', L['flat'], L['edge'], .30, .20); arm = cut('arm', L['edge'], .34, .08, 'blast', 0, .26, .9); dark = cut('dark', L['dark'], .34, .14, 'blast', 0, .2); pol = metal('polish', L['polish'], .09)
    ink, white, red = matte('ink', L['ink'], .5), matte('white', '#f8f3e6', .5), gloss('red', RED, .1); black = mat('black', L['glass'], .6, 0., Specular_IOR_Level=.15); glass = pane('pane', shine_=.45); mk = matte('mk', L['mark'], .5)
    le = mat('leather', L['leather'], .5, 0., Coat_Weight=.25, Coat_Roughness=.3); c, v = node(le, 'TexCoord'), node(le, 'TexVoronoi', feature='SMOOTH_F1'); link(le, c.outputs['Object'], v.inputs['Vector']); v.inputs['Scale'].default_value = 17.; bump(le, v.outputs['Distance'], .035, .75)
    plate('leather', [disc(237, n=240)], -10, 8, le, .4)
    well = [rr(306, 108, 15)]
    H1 = [disc(61.6, -108, 132, 180)], [disc(61.6, 108, 132, 180)]; plate('up', [S['plate_up'], *H1[0], *H1[1]], -4, 18, ch, 2., 3); plate('low', [S['plate_low'], disc(61.6, 108, -132, 180)], -4, 18, ch, 2., 3)
    for x, y in ((-108, 132), (108, 132), (108, -132)): plate('pit', [disc(63, x, y, 120)], -3.5, 1.5, dark, .2)
    lathe('rim', [(234, -8), (234, 15), (235.2, 16.6), (238.6, 16.6), (240.5, 14), (240.5, -8)], pol, 360)
    # the window of the time
    plate('frame', [rr(330, 128, 24)] + well, -4, 25, ch, 3.2, 4); plate('lip', [rr(306, 108, 15), rr(300, 102, 12)], 10, 6, dark, 1.5, 2); plate('behind', [rr(312, 112, 14)], -2.6, 1.6, black, .1)
    for q, col_ in zip(('wink', 'wback'), L['wheel']):
        wm = mat(q, col_, .42, 0., Coat_Weight=.2, Coat_Roughness=.25); part(q)
        for x in WX: drum('w', x - 33, x + 33, 0, 11, 160, wm, 181, 180)
    part(''); plate('mid', [rr(27, 104, 2)], 4, 8.5, ch, 1., 2)
    for y in (17, -17): ball('dot', (0, y, 13), 5.4, red, (1, 1, .5))
    g = plate('glass', [rr(303, 105, 14)], 16.5, 1, glass, .4); g.visible_shadow = False
    # the wheels
    for k, x, y, pale in (('steps', -108, 132, 0), ('temp', 108, 132, 1), ('batt', 108, -132, 1)):
        knurl('kn', x, y, 59.5, -2, 30, pol if pale else dark, 64); part('r' + k); lathe('top', [(34, 30.2), (52.2, 30.2), (53.4, 29.6)], spun('sp' + k, CHROME if pale else L['top'], x, y, .26, .16), 240, xy=(x, y)); part('')
        window(k + 'w', 'r' + k, x, y, 34, 31, pol, glass, black); part('marks'); q = plate('mark', [[(x - 3.6, y + 37.6), (x + 3.6, y + 37.6), (x, y + 32)][::-1]], 35.5, 1.4, red, .3); q.visible_shadow = q.visible_glossy = q.visible_diffuse = False; part('')      # its shadow and its mirror picture would turn with the ring
    # the heart: a needle over cream paper
    pen = matte('pen', '#141414', .5); x, y = -108, -132; part('rheart'); lathe('hr', [(50, 11), (50, 17), (51.5, 19), (57, 19), (59.5, 16.5), (59.5, 13)], pol, 240, xy=(x, y)); part(''); plate('paper', [disc(51, x, y)], 13.5, .8, matte('paper', L['paper'], .6), .1)
    for i in range(29):
        a = -84 + i * 6; mj = i % 4 == 0; X, Y, _ = at(a, 44.5 if mj else 46); plate('t', [shift(rr(1.4 if mj else .8, 6 if mj else 3, .2), x + X, y + Y - 4, a)], 14.2, .4, pen if a < 48 else red, .05, 1)
    part('needle'); plate('n', [[(x - 1.3, y - 14), (x + 1.3, y - 14), (x + .5, y + 39), (x - .5, y + 39)]], 18, .9, red, .2); part('cap'); lathe('cap', [(0, 20.4), (3.6, 20.2), (4.8, 19), (4.8, 14)], pol, 60, xy=(x, y - 4)); part('')
    g = plate('hg', [disc(50.5, x, y)], 21.5, .8, glass, .3); g.visible_shadow = False
    window('date', 'rdate', 0, 148, 36, 13.8, pol, glass, black)
    for q, x in (('mail', -200), ('rain', 200)): window(q, 'r' + q, x, 0, 27, 3, pol, glass, black)
    # the crank: it turns once a minute
    x, y = 0, -152; part('rseat'); lathe('seat', [(33.6, 14), (39, 14), (39.8, 14.6), (39.8, 12)], spun('seat', L['top'], x, y, .3), 180, xy=(x, y)); part('')
    for i in range(60): a = i * 6; X, Y, _ = at(a, 44.5); plate('t', [shift(rr(1.3 if i % 5 == 0 else .7, 5 if i % 5 == 0 else 3, .2), x + X, y + Y, a)], 14, .4, mk, .05, 1)
    part('crank'); knurl('ck', x, y, 32, 12, 24, pol, 48, 1.5); lathe('ct', [(0, 24.3), (28, 24.3), (29, 23.6)], spun('ct', CHROME, x, y, .22), 180, xy=(x, y)); plate('arm', [shift([(-6.5, -9), (6.5, -9), (5, 22), (-5, 22)], x, y)], 25, 4.5, arm, 1.2, 3); lathe('knob', [(0, 40), (5, 39.6), (6.6, 37.5), (5.2, 33), (6, 29)], dark, 60, xy=(x, y + 19)); lathe('screw', [(0, 31.4), (4, 31.2), (5, 30), (5, 29)], pol, 60, xy=(x, y)); plate('slot', [shift(rr(8.4, 1.4, .3), x, y, 40)], 31.2, .5, dark, .1); plate('tip', [shift([(-2, 25), (2, 25), (0, 30.5)][::-1], x, y)], 24.2, 1, red, .2); part('')
    glints(2.2, 100.); studio(.88, 14.5, (1, .97, .93), 42); lamp(330, 79, (5, 3), .9, (1, .97, .93), see='shine')


def pose(n):
    glint(n, 980., 1330.)
    if n.t >= 100: move('crank', a=30. * round(n.t - 100), about=(0, -152))      # it stands where it stands, under the true lamp; topplate_art.py turns the picture back to 12


R_ = lambda *q: dict(parts=q, also=True)
APART = dict(base=dict(w=(0, -1, 1), lean=False), 
             layers=dict(**{f'crank{k}': dict(parts=('crank',), t=100. + k, lean=False) for k in range(12)}, ink=dict(parts=('wink', ''), clear=False, box=(-170, -68, 170, 68)), back=dict(parts=('wback', ''), clear=False, box=(-170, -68, 170, 68)), needle=dict(parts=('needle',)), cap=R_('cap'), marks=R_('marks'),
                         **{k: R_(k) for k in ('rsteps', 'rtemp', 'rbatt', 'rheart', 'rdate', 'rmail', 'rrain', 'rseat')}))
