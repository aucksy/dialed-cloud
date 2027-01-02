"""JEWEL BOX: a round box of green velvet with thin gold walls. In each bed lies one jewel, and each jewel means one number. In the middle the time: hands set with diamonds over dark mother of pearl. One diamond runs round a gold rail: the seconds."""
exec(open(os.path.join(HERE, 'info_b3kit.py'), encoding='utf8').read(), globals())
LEAN, SWING, GLOW, EXP, GLASS = 6., 46., .10, .2, True
VEL, GOLDC, IVORY, INKC = [('#0c5a41', (1., .765, .40), '#f8f1df', '#0b3026'), ('#5c1230', (1., .70, .54), '#fff3ea', '#4d0f28'), ('#14235c', (.95, .94, .92), '#f2f4f8', '#111c48'), ('#4a3a66', (1., .78, .48), '#fbf3ea', '#33264a')][look]
STONES, SPARKS, JIG = [], [], {}


def stone(n, c, ior=2.0, glow=.10): m = mat(n, c, .0, 0., Transmission_Weight=1., IOR=ior); p = psh(m); p.inputs['Emission Color'].default_value = hexc(c); p.inputs['Emission Strength'].default_value = glow; return m


ROUND = lambda a: (math.sin(a), math.cos(a))
def PEAR(a): r = 1.; x, y = math.sin(a), math.cos(a); return (.78 * x * (1 - .52 * max(0, y) ** 1.6), y * (1.18 if y > 0 else .86) - .1)
def HEARTS(a): return (.98 * math.sin(a) ** 3, (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) / 15.5 + .12)


def gem(n, shape, x, y, z, r, m, k=16, table=.56, high=.34, deep=.62, foil=True, c0=(0, 0)):
    """a cut stone: table, star and kite facets, girdle, pavilion with two rows of facets, point. z = the height of its girdle"""
    f = 2 * math.pi / k; R = lambda s, h, o: [((shape((i + o) * f)[0] - c0[0]) * s + c0[0], (shape((i + o) * f)[1] - c0[1]) * s + c0[1], h) for i in range(k)]
    rows = [R(1., .03, 0), R((1 + table) / 2 + .04, high * .62, .5), R(table, high, 0)]; low = [R(1., -.03, 0), R(.56, -deep * .52, .5)]; V = [p for q in rows + low for p in q] + [(c0[0], c0[1], high), (c0[0], c0[1], -deep)]; F = []
    ix = lambda q, i: q * k + i % k
    for q in (0, 1):
        for i in range(k):
            if q == 0: F += [(ix(0, i), ix(0, i + 1), ix(1, i)), (ix(1, i), ix(0, i + 1), ix(1, i + 1))]
            else: F += [(ix(1, i), ix(1, i + 1), ix(2, i + 1)), (ix(1, i), ix(2, i + 1), ix(2, i))]
    for i in range(k): F += [(ix(2, i), ix(2, i + 1), 5 * k), (ix(3, i + 1), ix(3, i), ix(4, i)), (ix(3, i + 1), ix(4, i), ix(4, i + 1)), (ix(4, i + 1), ix(4, i), 5 * k + 1), (ix(0, i + 1), ix(0, i), ix(3, i)), (ix(0, i + 1), ix(3, i), ix(3, i + 1))]
    o = mesh(n, np.array(V) * r + (x, y, z), np.array(F)[:, ::-1], m, 0); o.data.shade_flat() if hasattr(o.data, 'shade_flat') else o.data.polygons.foreach_set('use_smooth', [False] * len(o.data.polygons))
    if foil: plate('foil', [[(x + ((shape(t)[0] - c0[0]) * .97 + c0[0]) * r, y + ((shape(t)[1] - c0[1]) * .97 + c0[1]) * r) for t in np.linspace(0, 2 * math.pi, 48, endpoint=False)]], z - deep * r - 1.2, .8, FOIL, .1)
    return o


def soft(P):
    Q = np.array(P)
    for _ in range(6): Q = (np.roll(Q, 1, 0) + 2 * Q + np.roll(Q, -1, 0)) / 4
    return [tuple(q) for q in Q]


def bezel(shape, x, y, z, r, m, w=2., c0=(0, 0)):
    t = np.linspace(0, 2 * math.pi, 96, endpoint=False); O = lambda s: [(x + ((shape(a)[0] - c0[0]) * s + c0[0]) * r, y + ((shape(a)[1] - c0[1]) * s + c0[1]) * r) for a in t]; plate('bezel', [soft(O(1 + w / r)), soft(O(.955))], z - r * .5, r * .5 + 1.6, m, .8, 3)
    for a in np.linspace(0, 2 * math.pi, 6, endpoint=False) + .5: p = shape(a); ball('claw', (x + p[0] * r * .97, y + p[1] * r * .97, z + 1.6), 1.25, m, seg=12)


def spark(p, x, y, z, s, home=None, at_=None):
    """a small star of light on a stone, with three grains of colour beside it; at_ = the turn of the wrist (-1 .. 1) at which this stone flashes strongly"""
    global TAG; old = TAG; q = f's{len(SPARKS)}'; TAG = q; m = beam(q, '#fffaf0', 2.8); plate('spark', [[(x + r * math.sin(a), y + r * math.cos(a)) for j in range(16) for a, r in [(j * math.pi / 8, (s if j % 4 == 0 else s * .42 if j % 4 == 2 else s * .09))]]], z, .2, m, .02); M = [m]
    if s > 13:
        for j, c in enumerate(('#ff3a4a', '#3a8cff', '#46ff9a')): m2 = beam(f'{q}{j}', c, 2.2); M.append(m2); a = .7 + j * 2.1; plate('grain', [disc(s * .075, x + s * .42 * math.sin(a), y + s * .42 * math.cos(a), 12)], z, .2, m2, .02)
    SPARKS.append((q, M, (x, y), home, len(SPARKS) * 2.399, at_)); TAG = old


def words(x, y, t, size=29):
    """fine letters: a raised gold body with cream enamel on top"""
    global TAG; old = TAG; TAG = 'words'; text(t, x, y, -17., size, AU, 'jost_600', 2.4, .5, .40); text(t, x, y, -13.9, size, CREAM, 'jost_600', .25, .08); TAG = old


def field(n, x, y, w, h, z, f, m, a=150, b=100):
    """a small relief: height f(u, v) over the field w x h"""
    u, v = np.meshgrid(np.linspace(-w / 2, w / 2, a), np.linspace(-h / 2, h / 2, b)); V = np.stack([x + u, y + v, z + f(u, v)], -1).reshape(-1, 3); i, j = np.meshgrid(np.arange(b - 1), np.arange(a - 1), indexing='ij'); return mesh(n, V, np.stack([i * a + j, i * a + j + 1, (i + 1) * a + j + 1, (i + 1) * a + j], -1).reshape(-1, 4), m, 35)


def loop(x, y, z, r, t, m, seg=40): return tube('loop', [(x + r * math.sin(a), y + r * math.cos(a), z) for a in np.linspace(0, 2 * math.pi, seg, endpoint=False)], t, m, 10, True)


def build():
    global AU, FOIL, CREAM, NAP, SHELL
    AU = metal('gold', GOLDC, .13); noise(AU, 7., 2., (1, 1, 1), .010, .16); FOIL = metal('foil', (.97, .97, .97), .2); CREAM = mat('cream', '#b8a987', .45, 0.); psh(CREAM).inputs['Emission Color'].default_value = hexc('#fff0cf'); psh(CREAM).inputs['Emission Strength'].default_value = .62; wg = metal('white', (.94, .94, .95), .1)
    dia, ruby, saph, cit, eme = stone('dia', '#ffffff', 2.4, .10), stone('ruby', '#ff2f52', 1.77, .05), stone('saph', '#4a80ff', 1.77, .05), stone('cit', '#ffd658', 1.8, .05), stone('eme', '#35dd88', 1.7, .05)
    v = mat('velvet', VEL, .95, 0., Sheen_Weight=.8, Sheen_Roughness=.3); psh(v).inputs['Sheen Tint'].default_value = hexc(('#7fe0b4', '#ff9fb8', '#a3b8ff', '#d8c0ff')[look]); noise(v, 170., 2., (1, 1, 1), .006, .35)
    c, q, w, a = node(v, 'TexCoord'), node(v, 'Mapping'), node(v, 'TexNoise'), node(v, 'MapRange'); q.inputs['Rotation'].default_value = (0, 0, .7); q.inputs['Scale'].default_value = (1.3, .30, 1.); link(v, c.outputs['Object'], q.inputs[0]); link(v, q.outputs[0], w.inputs['Vector']); w.inputs['Scale'].default_value = 3.; w.inputs['Detail'].default_value = 2.5; w.noise_dimensions = '4D'; NAP = w; a.inputs[1].default_value, a.inputs[2].default_value, a.inputs[3].default_value, a.inputs[4].default_value = .36, .64, .42, 1.75; link(v, w.outputs[0], a.inputs[0]); x = node(v, 'VectorMath', operation='SCALE'); x.inputs[0].default_value = hexc(VEL)[:3]; link(v, a.outputs[0], x.inputs['Scale']); link(v, x.outputs[0], psh(v).inputs['Base Color'])
    part('box'); B = lambda a, g: cell(a, 22.5, 128 + g, 227 - g, 6 + 2 * g, 11, 20); plate('floor', [disc(231)], -44, 6, v, .2)
    for a in range(0, 360, 45): loft('bed', [(B(a, -1.), -38), (B(a, 0), -19), (B(a, 3), -16.5), (B(a, 7), -18), (B(a, 12), -23), (B(a, 18), -28), (B(a, 26), -30)], v, 0., 10, 0)
    plate('walls', [disc(229, n=240), disc(124, n=200)] + [B(a, -1.2) for a in range(0, 360, 45)], -16, 14, AU, 2.6, 6)
    lathe('rim', [(227, -4), (227, .5)] + [(230 + 3 * math.sin(t), .5 + 3.4 * math.cos(t)) for t in np.linspace(-1.5, 1.4, 12)] + [(233.4, .6)] + [(237.6 + 4 * math.sin(t), .8 + 5.6 * math.cos(t)) for t in np.linspace(-1.45, 1.5, 16)] + [(242, -10)], AU, 360, 35)
    for i in range(240): ball('bead', (*at(i * 1.5, 225.6)[:2], -.4), 1.35, AU, seg=8)
    for i in range(8): x, y = at(i * 45 + 22.5, 219)[:2]; gem('wall', ROUND, x, y, 1.4, 4.8, dia, 12); bezel(ROUND, x, y, 1.4, 4.8, AU, 1.3)
    for i in range(8): part(f'run{i}'); plate('run', [[(0, -15), (1.5, 0), (0, 15), (-1.5, 0)]], .3, .1, beam(f'run{i}', '#fff1cf', 2.4), .02)
    # the middle: the shell of the black pearl oyster; two pictures of its shine, one goes into the other when the wrist turns
    part('dial'); pe = mat('shell', '#2f7f7c', .20, .25, Coat_Weight=1., Coat_Roughness=.02); i1, i2, mx = image(pe, 'shell0.png', 230), image(pe, 'shell1.png', 230), node(pe, 'MixRGB'); link(pe, i1.outputs[0], mx.inputs[1]); link(pe, i2.outputs[0], mx.inputs[2]); link(pe, mx.outputs[0], psh(pe).inputs['Base Color']); SHELL = mx; plate('shell', [disc(112, n=200)], -14, 5, pe, .2)
    lathe('rail', [(111.4, -10), (111.4, -2)] + [(113.2 + 1.8 * math.sin(t), -2 + 2.2 * math.cos(t)) for t in np.linspace(-1.5, 1.5, 9)] + [(115.4, -4), (120.4, -4), (120.6, -2)] + [(122.8 + 2.2 * math.sin(t), -2 + 3 * math.cos(t)) for t in np.linspace(-1.5, 1.5, 11)], AU, 300, 35); [ball('bead', (*at(i * 2, 126.6)[:2], -1.2), 1.35, AU, seg=8) for i in range(180)]
    loop(0, 0, -8.6, 101, .55, AU, 240)
    for i in range(60):
        x, y = at(i * 6, 101)[:2]
        if i % 15 == 0: gem('hour', ROUND, x, y, -4.6, 5.4, dia, 12); bezel(ROUND, x, y, -4.6, 5.4, AU, 1.3); spark('', x, y, 1., 14)
        elif i % 5 == 0: P = lambda s, l: [shift([p], *at(i * 6, 98)[:2], i * 6)[0] for p in [(-s, -l), (0, -l - 1), (s, -l), (s, l), (0, l + 1), (-s, l)]]; loft('bar', [(P(2., 7.5), -9), (P(2., 7.5), -6.6), (P(.4, 6.4), -4.4)], AU, 0., 1, 1)
        else: ball('min', (x, y, -8.4), 1.05, AU, seg=8)
    part('sun'); x, y = 0, 193
    for i in range(16): a = i * 22.5; L = 29 if i % 2 == 0 else 22.5; w = 3.6 if i % 2 == 0 else 2.7; P = [shift([p], x, y, a)[0] for p in [(-w, 12), (w, 12), (w * .8, L * .72), (0, L), (-w * .8, L * .72)]]; Q = [shift([p], x, y, a)[0] for p in [(-.2, 13), (.2, 13), (.2, L * .7), (0, L - 2), (-.2, L * .7)]]; loft('ray', [(P, -16), (P, -12), (Q, -8.2)], AU, 0., 1, 1)
    gem('sun', ROUND, x, y, -7, 13, cit, 16); bezel(ROUND, x, y, -7, 13, AU, 2.2); spark('', x - 4, y + 5, 1, 24, None, .45); words(3, 148, '21°')
    part('ring'); x, y = 129, 138; tube('band', [(x + 25.5 * math.sin(t), y + 25.5 * math.cos(t), -14) for t in np.linspace(0, 2 * np.pi, 97)[:-1]], 4.8, AU, 16, True); dk = metal('empty', (.30, .22, .12), .3)
    for i in range(16):
        q = at(i * 22.5, 25.5)[:2]; ball('seat', (x + q[0], y + q[1], -10.6), 4., AU if i < 13 else dk, (1, 1, .4), seg=16)
        if i < 13: gem('st', ROUND, x + q[0], y + q[1], -8.4, 4.7, eme if i % 2 == 0 else dia, 10, foil=False)
        if i in (2, 9): spark('', x + q[0], y + q[1], -3, 17, None, -.55 if i == 2 else .8)
    words(140, 92, '78%', 27)
    part('heart'); x, y = 178, 19; gem('heart', HEARTS, x, y, -8, 30, ruby, 20, .55, .34, .6, c0=(0, .05)); bezel(HEARTS, x, y, -8, 30, AU, 2.2, (0, .05)); spark('', x - 12, y + 12, 3, 28, None, .92); spark('', x + 10, y - 3, 3, 15, None, -.25); words(178, -39, '68')
    # the locket: rays cut from the seal, the flap lies a step higher, beads all round
    part('mail'); x, y = 134, -110; W_, H_ = 60, 42; plate('body', [rr(W_ + 3, H_ + 3, 5, x, y)], -22, 9, AU, 2., 4); st_ = lambda q: np.clip(q / 1.1 + .5, 0, 1); field('rays', x, y, W_ - 1, H_ - 1, -13.2, lambda u, v: 3.2 * st_(v + 3 - np.abs(u) * .74) + .55 * np.abs(np.sin(np.arctan2(u, v + 3) * 26)) * np.clip(np.hypot(u, v + 3) / 14, 0, 1), AU, 260, 180)
    P = np.array(rr(W_ + .6, H_ + .6, 4, x, y, 10) + [rr(W_ + .6, H_ + .6, 4, x, y, 10)[0]]); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; [ball('bead', (np.interp(q, d, P[:, 0]), np.interp(q, d, P[:, 1]), -12.2), 1.5, AU, seg=10) for q in np.linspace(0, d[-1], 66, endpoint=False)]
    gem('seal', ROUND, x, y - 3, -6.5, 8., ruby, 14); bezel(ROUND, x, y - 3, -6.5, 8., AU, 1.8); spark('', x - 2, y - 1, 0, 18, None, .2); loop(x, y + 26, -14, 4.2, 1.2, AU); words(124, -154, '2')
    # the shoe
    part('shoe'); x, y, k = 0, -156, 1.22; Z = lambda L: [(x + a * k, y + b * k) for a, b in L]; S_ = [(-28, -13), (-27, -16.4), (-9, -17), (1, -12.6), (11, -2), (18.6, 4), (22.4, 0), (24.4, -17), (26, -17), (27, 2), (28, 17), (25.4, 19), (21, 14), (12, 7.5), (2, -2.6), (-7, -7.4), (-17, -7.4), (-25, -9)]
    plate('inner', [roundpoly(Z([(-10, -8), (2, -4), (14, 8), (21, 14), (25, 19), (22, 20.5), (15, 15), (4, 4), (-5, -3)]), 2)], -21, 5, mat('lining', '#fff0dc', .4, 0., Coat_Weight=.5), 1., 3); plate('sole', [roundpoly([(a, b - 1.6) for a, b in S_[:0]] or Z([(-29, -15.6), (-9, -19), (2, -14.6), (12, -4), (19, 1.6), (18, 5), (2, -9), (-9, -14), (-27, -12)]), 1.6)], -21, 6, AU, 1., 3); plate('shoe', [roundpoly(Z(S_), 2.6)], -20, 11, AU, 3.4, 6)
    L_ = np.array(Z([(-22.6, -12.8), (-9, -12.3), (0, -7.6), (9, .6), (17, 7.6), (24.6, 13.6)])); d = np.r_[0, np.cumsum(np.hypot(*np.diff(L_, axis=0).T))]
    for q in np.arange(9.5, d[-1], 4.5): gem('sh', ROUND, np.interp(q, d, L_[:, 0]), np.interp(q, d, L_[:, 1]), -8.6, 2.45, dia, 8, foil=False)
    a, b = L_[0]; gem('toe', ROUND, a + 2.4, b, -7.8, 4.6, saph, 12, foil=False); spark('', a + 2, b, -2, 14, None, -.7); spark('', *L_[-1], -3, 14, None, .6); words(0, -200, '6,432', 28)
    part('ear'); x, y = -128, -84; gem('top', ROUND, x, y, -8, 6.2, dia, 12); bezel(ROUND, x, y, -8, 6.2, wg, 1.4); part('drop'); tube('hook', [(x, y - 6, -9), (x, y - 11, -9)], 1.1, wg, 8); gem('drop', PEAR, x, y - 34, -9, 20.5, saph, 20, .54, .34, .6); bezel(PEAR, x, y - 34, -9, 20.5, wg, 1.8); spark('', x - 5, y - 29, 2, 25, 'drop', -.9); JIG['drop'] = (x, y - 6); words(-116, -158, '10%', 27)
    # the pearl: a dark core, a soft window of light, rose and green at its edge; its cloud is full of diamonds
    part('moon'); pr = mat('sea', '#fbf0ea', .45, 0., Coat_Weight=.55, Coat_Roughness=.30, Coat_IOR=1.6); g, d, r = node(pr, 'NewGeometry'), node(pr, 'VectorMath', operation='DOT_PRODUCT'), node(pr, 'ValToRGB'); link(pr, g.outputs['Normal'], d.inputs[0]); link(pr, g.outputs['Incoming'], d.inputs[1]); link(pr, d.outputs['Value'], r.inputs[0]); e = r.color_ramp.elements; e[0].position, e[1].position, e[0].color, e[1].color = .08, 1., hexc('#5f8f7c'), hexc('#efe2da')
    for p, c in ((.28, '#a9cdb8'), (.46, '#eeb4c2'), (.68, '#fbe6de'), (.86, '#f6e9e1')): q = e.new(p); q.color = hexc(c)
    link(pr, r.outputs[0], psh(pr).inputs['Base Color']); link(pr, r.outputs[0], psh(pr).inputs['Emission Color']); psh(pr).inputs['Emission Strength'].default_value = .30; ball('moon', (-178, 21, -6), 23, pr, seg=72)
    part('cloud'); C_ = [(-195, 1, 9.5), (-184, 5, 11.5), (-170, 6, 12.5), (-158, 1, 10), (-177, -3, 10), (-166, -4, 9), (-188, -4, 8.5)]; H = lambda a, b: max([.62 * math.sqrt(max(0., r * r - (a - p) ** 2 - (b - q) ** 2)) for p, q, r in C_]); [ball('puff', (p, q, 4), r, AU, (1, 1, .62), seg=32) for p, q, r in C_]
    for i in range(-14, 15):
        for j in range(-6, 7):
            a, b = -177 + (i + .5 * (j % 2)) * 4.5, 1 + j * 3.95; h = min(H(a + .9 * dx, b + .9 * dy) for dx, dy in ((2, 0), (-2, 0), (0, 2), (0, -2)))
            if h > 1.4: gem('cd', ROUND, a, b, 4 + H(a, b) + .6, 2.05, dia, 8, foil=False)
    spark('', -170, 9, 15, 18, None, -.4); words(-178, -39, 'WED 17', 24)
    # the key: an open head round the emerald
    part('key'); x, y = -146, 146; a = 52; T = lambda p: shift([p], x, y, a)[0]; loop(x, y, -12, 15.4, 1.9, AU, 64)
    for i in range(8): p = at(i * 45, 11.2)[:2]; loop(x + p[0], y + p[1], -12, 2.9, .95, AU, 24); p = at(i * 45 + 22.5, 18.2)[:2]; ball('b', (x + p[0], y + p[1], -12), 1.7, AU, seg=12)
    gem('kd', ROUND, x, y, -8.5, 6.6, eme, 12); bezel(ROUND, x, y, -8.5, 6.6, AU, 1.5); tube('stem', [(*T((0, 16)), -12), (*T((0, 58)), -12)], 2.5, AU, 14); [ball('knop', (*T((0, q)), -12), r, AU, seg=16) for q, r in ((20, 3.8), (25, 3.1), (58, 3.2))]; [plate('bit', [shift(rr(*q[2:], .8, q[0], q[1]), x, y, a)], -15, 6, AU, 1.2) for q in ((7, 54, 11, 4.6), (6, 46, 9, 4.6))]; spark('', x + 1, y + 2, 0, 20, None, 0.02)
    words(-135, 104, 'Lunch', 21); words(-135, 83, '12:30', 23)

    def hd(p, L, w, z, r, n0, tail):
        part(p); O = [(-w * .55, -tail), (-w, 0), (-w * .82, L * .8), (0, L), (w * .82, L * .8), (w, 0), (w * .55, -tail)]; plate('hand', [O], z, 2.6, wg, .7, 3)
        for i in range(n0): q = 11 + (L - 20) * i / (n0 - 1); gem('hd', ROUND, 0, q, z + 3.4, r * (1 - .25 * i / n0), dia, 10, foil=False)
        lathe('b', [(w + 3, z), (w + 3, z + 3), (w + 1.6, z + 4.2), (0, z + 4.2)], wg, 64)
    hd('hour', 68, 7.4, 1, 5.2, 6, 15); hd('min', 105, 6., 7, 4.2, 11, 20); part('hub'); gem('hub', ROUND, 0, 0, 13, 6.6, dia, 14); bezel(ROUND, 0, 0, 13, 6.6, AU, 1.7)
    part('sec'); gem('sec', ROUND, 0, 118, .4, 5.8, dia, 14); bezel(ROUND, 0, 118, .4, 5.8, AU, 1.2); spark('sec', 0, 118, 6, 19, 'sec')
    # long soft boxes and black between them: the gold mirrors both
    sky('#020202', '#3a3834', .55); lamp(316, 40, (2.2, 2.2), 24., (1, .96, .88), see='matt'); lamp(170, 58, (8, 7), 1.7, (.88, .94, 1), see='matt')
    for az, el, w, h, k, c in ((318, 56, 8, .9, 12, (1, .97, .9)), (322, 80, 5, 1.7, 3.4, (1, .95, .86)), (140, 48, 8, .5, 9, (1, .93, .8)), (60, 34, 5, .9, 6, (1, .95, .86)), (236, 30, 5, .9, 6, (1, .9, .74)), (10, 26, 5, 1., 6, (1, .97, .92)), (190, 66, 4, .5, 7, (.9, .95, 1)), (280, 64, 4, .4, 9, (1, 1, 1))): lamp(az, el, (w, h), k, c, see='shine')


BIG = dict(sun=(0, 193), ring=(129, 138), drop=(-128, -90), key=(-146, 146), mail=(134, -84))


def pose(n):
    NAP.inputs['W'].default_value = 1.7 + .6 * n.w; SHELL.inputs[0].default_value = .5 + .5 * math.sin(n.w * 1.9 + n.t * .25)
    sa = n.tick * 6 + 6 * ease(n.f / .35) - 6 if n.i is not None else n.second; move('hour', n.hour); move('min', n.minute); move('sec', sa)
    dr = dict(drop=16 * late(n, .16) + 1.2 * math.sin(n.t * 2.1), key=7 * late(n, .1), sun=10 * late(n, .05), ring=12 * late(n, .1), mail=5 * late(n, .14)); [move(p, dr[p], about=q) for p, q in BIG.items()]; move('moon', x=3. * late(n, .12))
    for i in range(8):
        q = 1.6 * n.w + .9 * math.cos(i * 2.4) ; r = 176 + 48 * q; k = max(0., 1 - q * q) * min(1., abs(n.w) * 3)
        if n.new > .25: j = (n.new - .45) / .3; r2 = 176 + 48 * j; (r, k) = (r2, 1 - j * j) if abs(j) < 1 else (r, k)
        fade(bpy.data.materials[f'run{i}'], .85 * k); a = i * 45 + 22.5; move(f'run{i}', a, *at(a, r)[:2], show=k > .02)
    for q, M, (x, y), home, ph, w0 in SPARKS:
        v = max(0., math.cos(ph + n.t * .5)) ** 18 * .30; r = math.hypot(x, y)
        if w0 is not None and (abs(n.w) > .02 or w0 == .02): v = max(v, math.exp(-((n.w - w0) / .16) ** 2) * (1. if n.i is None or 62 <= n.i <= 112 else .4))
        if n.new > -.05: v = max(v, math.exp(-((n.new * 230 - r - 5) / 34) ** 2))
        if home == 'sec': v = .45 + .4 * math.sin(n.t * 5.); move(q, sa)
        elif home == 'drop': move(q, dr['drop'], about=BIG['drop'])
        [fade(m, min(1., v)) for m in M]; [setattr(o, 'hide_render', v < .02) for o in of(q)]
