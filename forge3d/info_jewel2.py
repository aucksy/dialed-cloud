"""JEWEL BOX, second drawing. Light, not darkness: a plate of white mother of pearl, six perfect stones in gold claws, each stone is one number: sun = yellow brilliant, heart = ruby, battery = emerald filled with light up to 78 %, steps = amethyst, rain = sapphire drop, message = aquamarine in a gold envelope. In the middle a clear dial of pale silk with broad gold hands. A small diamond runs round it: the seconds."""
exec(open(os.path.join(HERE, 'info_r1_kit.py'), encoding='utf8').read(), globals())
LEAN, SWING, GLOW, EXP, GLASS = 6., 44., .10, .10, True
GOLDC = [(1., .735, .36), (.93, .93, .94), (1., .69, .52), (1., .76, .42)][look]; INKC = ['#2a1622', '#101c33', '#3a0f1e', '#15161c'][look]; SPARKS = []; RI = 108.


def stone(n, c, ior=1.8, glow=.05): m = mat(n, c, .0, 0., Transmission_Weight=1., IOR=ior); return glow_(m, c, glow)


def cutstone(n, c, ior=1.8, glow=.08):
    """three stuffs for one stone: its colour, facets that throw light back, facets that stay deep"""
    q = np.array(hexc(c)[:3]); return [stone(n, c, ior, glow), glow_(mat(n + 'b', tuple(q + (1 - q) * .45), .0, 0., Transmission_Weight=1., IOR=ior), tuple(q + (1 - q) * .3), glow * 4.5 + .25), mat(n + 'd', tuple(q * .30), .0, 0., Transmission_Weight=1., IOR=ior)]


ROUND = lambda a: (math.sin(a), math.cos(a))
def PEAR(a): x, y = math.sin(a), math.cos(a); return (.80 * x * (1 - .50 * max(0, y) ** 1.5), y * (1.20 if y > 0 else .84) - .10)
def HEARTS(a): return (1.02 * math.sin(a) ** 3, (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) / 15.5 + .12)
def NAV(a): x, y = math.sin(a), math.cos(a); return (.56 * x * (1 - .30 * abs(y) ** 1.6), y * 1.0)


def facets(n, V, F, m, slot=None): o = mesh(n, V, F, m, 0, slot if isinstance(m, list) else None); o.data.polygons.foreach_set('use_smooth', [False] * len(o.data.polygons)); return o


def gem(n, shape, x, y, z, r, m, k=16, table=.54, high=.34, deep=.60, foil=True, c0=(0, 0)):
    """a cut stone: table, star and kite facets, girdle, pavilion with two rows of facets, point. z = the height of its girdle"""
    f = 2 * math.pi / k; R = lambda s, h, o: [((shape((i + o) * f)[0] - c0[0]) * s + c0[0], (shape((i + o) * f)[1] - c0[1]) * s + c0[1], h) for i in range(k)]
    V = [p for q in (R(1., .03, 0), R((1 + table) / 2 + .04, high * .62, .5), R(table, high, 0), R(1., -.03, 0), R(.56, -deep * .52, .5)) for p in q] + [(c0[0], c0[1], high), (c0[0], c0[1], -deep)]; F = []; ix = lambda q, i: q * k + i % k
    for i in range(k): F += [(ix(0, i), ix(0, i + 1), ix(1, i)), (ix(1, i), ix(0, i + 1), ix(1, i + 1)), (ix(1, i), ix(1, i + 1), ix(2, i + 1)), (ix(1, i), ix(2, i + 1), ix(2, i)), (ix(2, i), ix(2, i + 1), 5 * k), (ix(3, i + 1), ix(3, i), ix(4, i)), (ix(3, i + 1), ix(4, i), ix(4, i + 1)), (ix(4, i + 1), ix(4, i), 5 * k + 1), (ix(0, i + 1), ix(0, i), ix(3, i)), (ix(0, i + 1), ix(3, i), ix(3, i + 1))]
    if foil: plate('foil', [[(x + ((shape(t)[0] - c0[0]) * .98 + c0[0]) * r, y + ((shape(t)[1] - c0[1]) * .98 + c0[1]) * r) for t in np.linspace(0, 2 * math.pi, 64, endpoint=False)]], z - deep * r - 1.2, .8, FOIL, .1)
    return facets(n, np.array(V) * r + (x, y, z), np.array(F)[:, ::-1], m, [s for i in range(k) for s in (0, 0, 0, 1 if i % 4 == 0 else 0, 0, 1 if i % 2 else 2, 2 if i % 2 else 1, 1 + (i // 2) % 2, 0, 0)])


def oct_(w, h, c): return [(-w + c, h), (w - c, h), (w, h - c), (w, -h + c), (w - c, -h), (-w + c, -h), (-w, -h + c), (-w, h - c)]


def stepgem(n, x, y, z, w, h, c, m, foil=True):
    """an emerald cut: steps like stairs up to a long table and down to a keel. w, h = half its size"""
    rows = [(oct_(w * .30, h * .55, c * .25), -w * .72), (oct_(w * .62, h * .74, c * .55), -w * .44), (oct_(w * .86, h * .90, c * .8), -w * .20), (oct_(w, h, c), -1.), (oct_(w, h, c), .8), (oct_(w * .87, h * .92, c * .86), w * .17), (oct_(w * .73, h * .83, c * .72), w * .29), (oct_(w * .60, h * .74, c * .6), w * .37)]
    V = [(x + a, y + b, z + q) for P, q in rows for a, b in P]; F = [(i * 8 + j, i * 8 + (j + 1) % 8, (i + 1) * 8 + (j + 1) % 8, (i + 1) * 8 + j) for i in range(len(rows) - 1) for j in range(8)]; k = len(V); V += [(x, y, z + rows[0][1]), (x, y, z + rows[-1][1])]; e = (len(rows) - 1) * 8; F += [(j, (j + 1) % 8, k, k) for j in range(8)] + [(e + j, e + (j + 1) % 8, k + 1, k + 1) for j in range(8)]
    if foil: plate('foil', [shift(oct_(w * .98, h * .98, c), x, y)], z - w * .72 - 1.4, .8, FOIL, .1)
    q = [f for f in F if f[2] != f[3]]; tr = [f[:3] for f in F if f[2] == f[3]]; facets(n, V, [t for a, b, c_, d in q for t in ((a, b, c_), (a, c_, d))] + tr, m, [s for i in range(len(rows) - 1) for j in range(8) for s in [((1, 2, 0)[(i + j) % 3]) if i < 3 else (1 if j in (0, 7) and i > 4 else 0)] * 2] + [(j % 2) + 1 for j in range(8)] + [0] * 8)


def bezel(P, z, m, w=2.2, claws=(), h=3.4):
    """a fine gold wall round the outline P with claws"""
    P = np.array(P); T = np.roll(P, -1, 0) - np.roll(P, 1, 0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9; N_ = np.c_[T[:, 1], -T[:, 0]]; c = P.mean(0); N_ *= np.sign((N_ * (P - c)).sum(1))[:, None] + (np.sign((N_ * (P - c)).sum(1)) == 0)[:, None]
    for _ in range(3): N_ = (np.roll(N_, 1, 0) + 2 * N_ + np.roll(N_, -1, 0)) / 4
    plate('bezel', [[tuple(q) for q in P + N_ * w], [tuple(q) for q in P - N_ * .3]], z - h, h + 1.2, m, .7, 4)
    for i in claws: p, q = P[int(i * len(P)) % len(P)], N_[int(i * len(P)) % len(P)]; a, b = p + q * 1.4, p - q * 3.2; tube('claw', [(*a, z - 4), (*a, z + 1.5), (*(a * .7 + b * .3), z + 3.8), (*b, z + 4.4)], [2.5, 2.5, 2.3, 1.5], m, 14); ball('clawtip', (*b, z + 4.2), 1.9, m, seg=16)


def spark(x, y, z, s, at_):
    """a small star of light on a stone, with three grains of colour; at_ = the turn of the wrist at which it flashes"""
    global TAG; old = TAG; TAG = f's{len(SPARKS)}'; M = [beam(TAG, '#fffaf0', 3.)]; plate('spark', [[(x + r * math.sin(a), y + r * math.cos(a)) for j in range(16) for a, r in [(j * math.pi / 8, (s if j % 4 == 0 else s * .40 if j % 4 == 2 else s * .08))]]], z, .2, M[0], .02)
    for j, c in enumerate(('#ff3a4a', '#3a8cff', '#46ff9a')): M.append(beam(f'{TAG}{j}', c, 2.4)); a = .7 + j * 2.1; plate('grain', [disc(s * .07, x + s * .45 * math.sin(a), y + s * .45 * math.cos(a), 12)], z, .2, M[-1], .02)
    SPARKS.append((TAG, M, (x, y), at_)); TAG = old


def words(t, x, y, size, z=0.): return text(t, x, y, z + .5, size, INK, 'jost_600', .5, .35, .1, 5)


def build():
    global AU, FOIL, INK, EME
    AU = glow_(metal('gold', GOLDC, .13), GOLDC, .10); FOIL = metal('foil', (.98, .98, .98), .06); INK = mat('ink', INKC, .22, 0., Coat_Weight=1., Coat_Roughness=.04)
    dia, ruby, saph, cit, ame, aqua = cutstone('dia', '#ffffff', 2.3, .16), cutstone('ruby', '#ff1f45', 1.77, .14), cutstone('saph', '#2f63ff', 1.77, .10), cutstone('cit', '#ffd23e', 1.85, .34), cutstone('ame', '#b868ff', 1.7, .18), cutstone('aqua', '#a8ecfb', 1.65, .34)
    pearl = mat('pearl', '#ffffff', .30, 0., Coat_Weight=1., Coat_Roughness=.03, Coat_IOR=1.5, Sheen_Weight=.0, Thin_Film_Thickness=0.) if False else mat('pearl', '#ffffff', .30, 0., Coat_Weight=1., Coat_Roughness=.10, Coat_IOR=1.5); photo(pearl, 'pearl.png')
    link(pearl, next(q for q in pearl.node_tree.nodes if q.bl_idname == 'ShaderNodeTexImage').outputs[0], psh(pearl).inputs['Base Color'])
    part('plate'); SETS = [(0, 189), (144, 114), (148, -60), (0, -150), (-148, -60), (-144, 114)]; plate('pearl', [disc(231, n=360), disc(RI + 6, n=300)], -8, 8, pearl, .8, 4)
    # gold frame, a fine rope of gold beads, the rail for the diamond
    lathe('rim', [(228.6, -4), (228.6, 1.2), (229.4, 2.4), (230.6, 2.8), (231.6, 2.2)] + [(235.8 + 4.4 * math.sin(t), 1. + 5.4 * math.cos(t)) for t in np.linspace(-1.3, 1.5, 22)] + [(240.6, -10)], AU, 480, 38)
    lathe('rail', [(RI - 2.2, -12), (RI - 2.2, 1.), (RI - 1.4, 2.4), (RI - .2, 2.8), (RI + .8, 2.), (RI + 1.1, .2), (RI + 5.9, .2), (RI + 6.2, 2.), (RI + 7.2, 2.8), (RI + 8.4, 2.4), (RI + 9.2, 1.), (RI + 9.2, -8)], AU, 480, 30)
    # the inner dial: pale silk with a woven sun
    silk = mat('silk', '#ffffff', .34, 0., Coat_Weight=.9, Coat_Roughness=.04); i = photo(silk, 'silk.png'); link(silk, i.outputs[0], psh(silk).inputs['Base Color']); bump(silk, photo(silk, 'silkh.png', True).outputs[0], .012, .55); plate('silk', [disc(RI, n=300)], -9, 4, silk, .1); fl = mat('flat', '#fff9ec', .3, 0., Coat_Weight=1., Coat_Roughness=.03) if look != 3 else mat('flat', '#dfe1e8', .3, 0., Coat_Weight=1.); plate('chapter', [disc(RI - 1.4, n=300), disc(RI - 13, n=300)], -5.2, 1.4, fl, .4)
    for i in range(60):
        if i % 5: X = at(i * 6, RI - 6.6)[:2]; ball('dot', (*X, -3.8), 1.15, AU, (1, 1, .5), seg=12)
        else:
            for dx in ((-4.4, 4.4) if i == 0 else (0,)): q = lambda w, L: [shift([p], 0, 0, i * 6)[0] for p in rr(w, L, .5, dx, RI - (13.5 if i % 15 else 16))]; k = 0 if i % 15 else 5; loft('bar', [(q(6., 19 + k), -5), (q(6., 19 + k), -1.6), (q(2.2, 15.4 + k), .6)], AU, 0., 1, 1)
    words('WED 17', 0, -52, 25, -5.2)
    # the six stones
    part('gems'); Z = 3.; t96 = np.linspace(0, 2 * math.pi, 96, endpoint=False); O = lambda sh, x, y, r: [(x + sh(a)[0] * r, y + sh(a)[1] * r) for a in t96]
    (x, y) = SETS[0]; r = 28.; gem('sun', ROUND, x, y, Z, r, cit, 16); bezel(O(ROUND, x, y, r), Z, AU, 1.8, [i / 8 + 1 / 16 for i in range(8)])
    for i in range(16): a = i * 22.5; L = 7.5 if i % 2 == 0 else 5.; plate('ray', [[(x + p[0], y + p[1]) for p in shift([(-2.5, r + 2.6), (0, r + 2.6 + L), (2.5, r + 2.6)][::-1], 0, 0, a)]], .2, 2.4, AU, .5)
    x, y = SETS[1]; gem('heart', HEARTS, x, y - 1, Z, 39., ruby, 24, .58, .30, .5, c0=(0, .06)); bezel(O(HEARTS, x, y - 1, 39.), Z, AU, 1.8, (.09, .24, .42, .58, .76, .91))
    x, y = SETS[2]; EME = stone('eme', '#18c878', 1.6, .0); c, s_ = node(EME, 'NewGeometry'), node(EME, 'SeparateXYZ'); link(EME, c.outputs['Position'], s_.inputs[0]); lvl = mth(EME, 'MULTIPLY', mth(EME, 'SUBTRACT', value(EME, 'top', 0.), s_.outputs[1]), 60.); k = node(EME, 'Clamp'); link(EME, lvl, k.inputs[0]); mx = node(EME, 'MixRGB'); mx.inputs[1].default_value, mx.inputs[2].default_value = hexc('#0b5a3a'), hexc('#58f0a4'); link(EME, k.outputs[0], mx.inputs[0]); link(EME, mx.outputs[0], psh(EME).inputs['Base Color']); psh(EME).inputs['Emission Color'].default_value = hexc('#2ff08c'); link(EME, mth(EME, 'MULTIPLY', k.outputs[0], value(EME, 'lit', .30)), psh(EME).inputs['Emission Strength'])
    w, h = 24., 33.; stepgem('eme', x, y - 3, Z, w, h, 6., EME); q = oct_(w, h, 6.); Q = [tuple(np.array(q[i]) * (1 - u) + np.array(q[(i + 1) % 8]) * u + (x, y - 3)) for i in range(8) for u in np.linspace(0, 1, 12, endpoint=False)]; bezel(Q, Z, AU, 1.8, (1 / 16, 3 / 16 + .0, 5 / 16, 7 / 16 + .5 - .5, 9 / 16, 13 / 16)); plate('cap', [rr(15, 6.4, 1.6, x, y - 3 + h + 4.6)], .4, 5, AU, 1.2, 4)
    x, y = SETS[3]; gem('ame', NAV, x, y, Z, 30., ame, 20, .56, .30, .42); bezel(O(NAV, x, y, 30.), Z, AU, 1.8, (0, .16, .34, .5, .66, .84))
    x, y = SETS[4]; gem('drop', PEAR, x, y - 2, Z, 35., saph, 18, .55, .32, .52); bezel(O(PEAR, x, y - 2, 35.), Z, AU, 1.8, (0, .20, .40, .60, .80))
    x, y = SETS[5]; w, h = 37., 24.5; stepgem('mail', x, y, Z, w, h, 2.2, aqua); q = oct_(w, h, 2.2); Q = [tuple(np.array(q[i]) * (1 - u) + np.array(q[(i + 1) % 8]) * u + (x, y)) for i in range(8) for u in np.linspace(0, 1, 12, endpoint=False)]; bezel(Q, Z, AU, 2.); tube('flap', [(x - w + 1, y + h - 1, Z + 4.), (x, y - 1.5, Z + 13.), (x + w - 1, y + h - 1, Z + 4.)], 1.5, AU, 12); ball('seal', (x, y - 1.5, Z + 13.), 2.6, AU, seg=24)
    # the numbers
    W = lambda t, x, y, s=37: words(t, x, y, s); W('21°', 4, 135, 37); W('68', 152, 53, 39); W('78%', 150, -116, 37); W('6,432', 11, -200, 37); W('10%', -150, -116, 37); W('2', -152, 57, 39); plate('sign', [shift(p, -54, -200, 0, 27) for p in SIGNS['steps']], .1, 1.2, INK, .2)
    for (x, y), a in zip(SETS, (-.8, .55, .9, .0, -.45, -.95)): spark(x + 7, y + 8, 30, 22, a)
    dark = mat('edge', INKC, .2, 0., Coat_Weight=1., Coat_Roughness=.04)
    for p, L, w, z, tl in (('hour', 64, 12.6, 4, 20), ('min', 97, 10.4, 11, 24)): part(p); blade(L, w, z, 5.4, AU, tl, .34, .56, .42, dark, 1.9, None)
    part('hub'); lathe('hubb', [(12, 4), (12, 14), (10.6, 15.4), (9.6, 15.6)], AU, 96, 30); gem('hub', ROUND, 0, 0, 17., 7.6, dia, 12, foil=False); bezel(O(ROUND, 0, 0, 7.6), 17, AU, 1.4, [i / 6 for i in range(6)]); spark(2, 3, 34, 14, .3)
    part('run'); x, y = 0, RI + 3.5; gem('run', ROUND, x, y, 4.6, 7., dia, 12, foil=False); plate('runf', [disc(6.6, x, y, 40)], .4, .6, FOIL, .1); bezel(O(ROUND, x, y, 7.), 4.6, AU, 1.2, [i / 6 for i in range(6)], 4.)
    part(''); sky('#1c1a1c', '#f3efe9', .85); lamp(316, 47, (2.2, 2.2), 25., (1, .965, .91), see='matt'); band(k=.8); lamp(150, 60, (9, 8), 2.4, (.93, .96, 1), see='matt')
    for az, el, w, h, k, c in ((318, 54, 6, .8, 12, (1, .97, .92)), (140, 48, 7, .5, 9, (1, .94, .84)), (60, 34, 4, .8, 7, (1, .95, .88)), (236, 30, 5, .8, 7, (1, .92, .80)), (12, 28, 4, .8, 7, (1, .97, .93)), (330, 60, 1.1, 1.1, 24, (1, 1, 1)), (100, 62, .8, .8, 26, (1, 1, 1)), (200, 62, .8, .8, 24, (1, .98, .94)), (262, 62, .6, .6, 26, (1, .55, .45)), (40, 60, .6, .6, 28, (.5, .7, 1)), (168, 52, .6, .6, 24, (.6, 1, .75)), (290, 40, .7, .7, 24, (1, .85, .5))): lamp(az, el, (w, h), k, c, see='shine')


def pose(n):
    b = n.i is None; mi = n.minute if b else 48 + (6 * (ease(n.new / .35) + .10 * spring(n.new - .3, 3., 6.)) if n.new >= 0 else 0.)
    move('hour', n.hour); move('min', mi); move('run', n.second); setv(EME, 'top', (-63 - 33 + 66 * .78) * U); setv(EME, 'lit', .34 + .05 * math.sin(n.t * 2.) + .5 * math.exp(-((n.w - .85) / .3) ** 2))
    for k, (p, M, c, a) in enumerate(SPARKS):
        f = math.exp(-((n.w - a) / .16) ** 2) * min(1., abs(n.w) * 5); s = .5 + .5 * math.sin(n.t * 1.7 + k * 2.4); f = max(f, .55 * s ** 8); f = max(f, math.exp(-((n.new - .12 * k) / .10) ** 2) if not b else 0.); move(p, 20 * n.w + 14 * (s - .5), about=c, k=.45 + .6 * f, show=f > .03); [beamfade(m, min(1, f * (1. if j == 0 else .8))) for j, m in enumerate(M)]
