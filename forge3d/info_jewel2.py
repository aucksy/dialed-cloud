"""JEWEL BOX, second drawing. Light, not darkness: a plate of white mother of pearl, six perfect stones in gold claws, each stone is one number: sun = yellow brilliant, heart = ruby, battery = emerald filled with light up to 78 %, steps = amethyst, rain = sapphire drop, message = aquamarine in a gold envelope. In the middle a clear dial of pale silk with broad gold hands. A small diamond runs round it: the seconds."""
exec(open(os.path.join(HERE, 'info_r1_kit.py'), encoding='utf8').read(), globals())
LEAN, SWING, GLOW, EXP, GLASS = 6., 44., .10, .10, False
GOLDC = [(1., .735, .36), (.93, .93, .94), (1., .69, .52), (1., .76, .42)][look]; INKC = ['#2a1622', '#101c33', '#3a0f1e', '#15161c'][look]; SPARKS = []; RI = 108.


FIRE = []; TOPS = []


def cutstone(n, c, fire=.18, level=False):
    """the light inside one stone: seven depths of its colour (deep ... nearly white) in three groups that flash one after the other. level = the light only stands up to a height (the battery)"""
    q = np.array(hexc(c)[:3]); w = lambda k: tuple(q + (1 - q) * k); TINTS = (w(.72), tuple(np.clip(np.array(w(.6)) * (1.15, .86, .95), 0, 1)), tuple(np.clip(np.array(w(.6)) * (.86, .98, 1.2), 0, 1))); M = []
    for g in range(3):
        for j, k in enumerate((tuple(q * .05), tuple(q * .17), tuple(q * .42), tuple(q * .8), w(.12), w(.38), TINTS[g])):
            m = metal(f'{n}{g}{j}', k, .10); p = psh(m); f = value(m, 'fire', 0.); base = fire * (.3, .5, .8, 1., 1.3, 1.6, 2.)[j]; p.inputs['Emission Color'].default_value = (*k, 1.); e = mth(m, 'ADD', mth(m, 'MULTIPLY', f, (.0, .25, .6, 1.2, 1.8, 2.6, 4.)[j]), base)
            if level:
                c_, s_, mx, cl = node(m, 'NewGeometry'), node(m, 'SeparateXYZ'), node(m, 'MixRGB'), node(m, 'Clamp'); link(m, c_.outputs['Position'], s_.inputs[0]); link(m, mth(m, 'MULTIPLY', mth(m, 'SUBTRACT', value(m, 'top', 0.), s_.outputs[1]), 60.), cl.inputs[0]); mx.inputs[1].default_value, mx.inputs[2].default_value = (*(np.array(k) * .16 + .004), 1.), (*k, 1.); link(m, cl.outputs[0], mx.inputs[0]); link(m, mx.outputs[0], p.inputs['Base Color']); e = mth(m, 'MULTIPLY', e, cl.outputs[0]); TOPS.append(m)
            link(m, e, p.inputs['Emission Strength']); FIRE.append((m, g, len(FIRE) // 21)); M.append(m)
    return M


ROUND = lambda a: (math.sin(a), math.cos(a))
def PEAR(a): x, y = math.sin(a), math.cos(a); return (.80 * x * (1 - .50 * max(0, y) ** 1.5), y * (1.20 if y > 0 else .84) - .10)
def HEARTS(a): return (1.02 * math.sin(a) ** 3, (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) / 15.5 + .12)
def NAV(a): x, y = math.sin(a), math.cos(a); return (.56 * x * (1 - .30 * abs(y) ** 1.6), y * 1.0)


def facets(n, V, F, m, slot=None): o = mesh(n, V, F, m, 0, slot if isinstance(m, list) else None); o.data.polygons.foreach_set('use_smooth', [False] * len(o.data.polygons)); return o


CUT = ((1, 5), (4, 2), (2, 4), (6, 1), (1, 5), (3, 3))              # bright and dark of the facets, from the girdle to the point


def gem(n, shape, x, y, z, r, m, k=16, table=.54, high=.34, deep=.60, c0=(0, 0)):
    """a cut stone: below, a cup of polished facets that throw the light back in its colours; over it the clear crown with its table. The left half mirrors the right half, as a good cutter does it. z = the height of its girdle"""
    f = 2 * math.pi / k; R = lambda s, h, o: [((shape((i + o) * f)[0] - c0[0]) * s + c0[0], (shape((i + o) * f)[1] - c0[1]) * s + c0[1], h) for i in range(k)]; rng = np.random.default_rng(len(n) * 7 + k); ring_ = [(1., 0, .02), (.83, .5, -.10), (.64, 0, -.20), (.42, .5, -.34), (.20, 0, -.50)]
    V = [p for s, o, h in ring_ for p in R(s, h * deep / .6, o)] + [(c0[0], c0[1], -deep)]; F, S = [], []; ix = lambda q, i: q * k + i % k; wild = rng.integers(0, 7, (6, 2, k)); odd = rng.random((6, 2, k)); grp = rng.integers(0, 3, (6, 2, k))
    def put_(b, u, i, half, f_): i_ = i % k; j = min(i_, (k - i_ - half) % k); q = CUT[b][(u + (j % 2 if b in (1, 3) else 0)) % 2]; q = wild[b, u, j] if odd[b, u, j] < .26 else q; F.append(f_); S.append(grp[b, u, i_] * 7 + int(q))
    for b in range(4):
        o = b % 2
        for i in range(k):
            if o == 0: put_(b, 0, i, 1, (ix(b, i), ix(b, i + 1), ix(b + 1, i))); put_(b, 1, i, 0, (ix(b + 1, i - 1), ix(b, i), ix(b + 1, i)))
            else: put_(b, 0, i, 0, (ix(b, i - 1), ix(b, i), ix(b + 1, i))); put_(b, 1, i, 1, (ix(b + 1, i), ix(b, i), ix(b + 1, i + 1)))
    for i in range(k): put_(4, 0, i, 1, (ix(4, i), ix(4, i + 1), 5 * k))
    facets(n, np.array(V) * r * (1.025, 1.025, 1.) + (x, y, z), np.array(F)[:, ::-1], m, S)
    V = [p for q in (R(1., .03, 0), R((1 + table) / 2 + .04, high * .62, .5), R(table, high, 0)) for p in q] + [(c0[0], c0[1], high)]; F = []
    for i in range(k): F += [(ix(0, i), ix(0, i + 1), ix(1, i)), (ix(1, i), ix(0, i + 1), ix(1, i + 1)), (ix(1, i), ix(1, i + 1), ix(2, i + 1)), (ix(1, i), ix(2, i + 1), ix(2, i)), (ix(2, i), ix(2, i + 1), 3 * k)]
    return facets(n + 'c', np.array(V) * r + (x, y, z), np.array(F)[:, ::-1], CROWN)


def oct_(w, h, c): return [(-w + c, h), (w - c, h), (w, h - c), (w, -h + c), (w - c, -h), (-w + c, -h), (-w, -h + c), (-w, h - c)]


def crown_(n, x, y, z, w, h, c):
    rows = [(oct_(w, h, c), .8), (oct_(w * .87, h * .92, c * .86), w * .17), (oct_(w * .73, h * .83, c * .72), w * .29), (oct_(w * .60, h * .74, c * .6), w * .37)]; V = [(x + a, y + b, z + q) for P, q in rows for a, b in P] + [(x, y, z + w * .37)]; F = [t for i in range(3) for j in range(8) for t in ((i * 8 + j, i * 8 + (j + 1) % 8, (i + 1) * 8 + (j + 1) % 8), (i * 8 + j, (i + 1) * 8 + (j + 1) % 8, (i + 1) * 8 + j))] + [(24 + j, 24 + (j + 1) % 8, 32) for j in range(8)]; facets(n, V, np.array(F)[:, ::-1], CROWN)


def stepgem(n, x, y, z, w, h, c, m):
    """an emerald cut: long steps like stairs down to a keel, bright and dark in turn, each long step broken twice"""
    f_ = (1., .86, .71, .56, .40, .22, .0); V, F, S = [], [], []; rows = []
    for i, q in enumerate(f_): hh = h * (.42 + .58 * q) if i < 6 else h * .40; ww = w * q; rows.append((oct_(max(ww, .05), hh, min(c * q + .02, ww * .5 + .02)), -w * .75 * (1 - q)))
    side = ((5, 1, 4, 2, 6, 1), (2, 4, 1, 5, 2, 3), (1, 5, 2, 6, 3, 1), (4, 1, 3, 1, 4, 2), (2, 3, 1, 4, 1, 3), (1, 4, 2, 5, 1, 4), (4, 2, 6, 1, 5, 2), (6, 2, 4, 1, 3, 5))
    for i in range(6):
        for j in range(8):
            a, b = [np.array((*p, rows[i][1])) for p in (rows[i][0][j], rows[i][0][(j + 1) % 8])]; d, e = [np.array((*p, rows[i + 1][1])) for p in (rows[i + 1][0][(j + 1) % 8], rows[i + 1][0][j])]; U_ = ((0, .36, .70, 1.) if i % 2 else (0, .52, 1.)) if j in (2, 6) else (0, 1.)
            for t, (u0, u1) in enumerate(zip(U_, U_[1:])): v = len(V); V += [a + (b - a) * u0, a + (b - a) * u1, e + (d - e) * u1, e + (d - e) * u0]; F += [(v, v + 1, v + 2), (v, v + 2, v + 3)]; q = side[j][i]; q = q if t != 1 else (q + 2) % 6; S += [((i + j + t) % 3) * 7 + q] * 2
    facets(n, np.array(V) + (x, y, z), F, m, S); crown_(n + 'c', x, y, z, w, h, c)


def letter(n, x, y, z, w, h, m, py=-1.5):
    """a flat stone that is cut like a closed letter: four fields that meet in one point, each of fine rays"""
    C = [(-w, h), (w, h), (w, -h), (-w, -h)]; k = .87; V, F, S = [], [], []; P = np.array((0., py, -7.))
    for j, L in enumerate(((3, 5, 4, 6, 6, 4, 5, 3), (2, 3, 1, 2), (1, 3, 2, 4, 4, 2, 3, 1), (4, 2, 5, 3))):
        a, b = np.array((*C[j], 0.)), np.array((*C[(j + 1) % 4], 0.)); e, d = a * k + (0, 0, -3.), b * k + (0, 0, -3.); v = len(V); V += [a, b, d, e]; F += [(v, v + 1, v + 2), (v, v + 2, v + 3)]; S += [(5, 2, 1, 4)[j]] * 2
        for i, q in enumerate(L): v = len(V); N = len(L); V += [e + (d - e) * i / N, e + (d - e) * (i + 1) / N, P]; F.append((v, v + 1, v + 2)); S.append((i % 3) * 7 + q)
    facets(n, np.array(V) + (x, y, z), F, m, S); crown_(n + 'c', x, y, z, w, h, 2.2)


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
    global AU, INK, CROWN
    AU = glow_(metal('gold', GOLDC, .13), GOLDC, .10); CROWN = pane('crown', '#ffffff', 1.1); INK = mat('ink', INKC, .22, 0., Coat_Weight=1., Coat_Roughness=.04)
    dia, ruby, saph, cit, ame, aqua, eme = (cutstone(*q) for q in (('dia', '#dfe6f2', .16), ('ruby', '#f20d34', .22), ('saph', '#2350ff', .22), ('cit', '#ffd21c', .42), ('ame', '#a23cf6', .22), ('aqua', '#58cdee', .12), ('eme', '#14d07c', .34, True)))
    pearl = mat('pearl', '#ffffff', .30, 0., Coat_Weight=1., Coat_Roughness=.03, Coat_IOR=1.5, Sheen_Weight=.0, Thin_Film_Thickness=0.) if False else mat('pearl', '#ffffff', .30, 0., Coat_Weight=1., Coat_Roughness=.10, Coat_IOR=1.5); photo(pearl, 'pearl.png')
    link(pearl, next(q for q in pearl.node_tree.nodes if q.bl_idname == 'ShaderNodeTexImage').outputs[0], psh(pearl).inputs['Base Color'])
    part('plate'); SETS = [(0, 189), (144, 114), (148, -60), (0, -150), (-148, -60), (-144, 114)]; O = lambda sh, x, y, r, k=96: [(x + sh(a)[0] * r, y + sh(a)[1] * r) for a in np.linspace(0, 2 * math.pi, k, endpoint=False)]; (x0, y0), (x1, y1), (x2, y2), (x3, y3), (x4, y4), (x5, y5) = SETS
    plate('pearl', [disc(231, n=360), disc(RI + 6, n=300), O(ROUND, x0, y0, 28.6), O(HEARTS, x1, y1 - 1, 39.6), shift(oct_(24.6, 33.6, 6.), x2, y2 - 3), O(NAV, x3, y3, 30.6), O(PEAR, x4, y4 - 2, 35.6), shift(oct_(37.6, 25.1, 2.2), x5, y5)], -8, 8, pearl, .3, 2)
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
    x, y = SETS[2];
    w, h = 24., 33.; stepgem('eme', x, y - 3, Z, w, h, 6., eme); q = oct_(w, h, 6.); Q = [tuple(np.array(q[i]) * (1 - u) + np.array(q[(i + 1) % 8]) * u + (x, y - 3)) for i in range(8) for u in np.linspace(0, 1, 12, endpoint=False)]; bezel(Q, Z, AU, 1.8, (1 / 16, 3 / 16 + .0, 5 / 16, 7 / 16 + .5 - .5, 9 / 16, 13 / 16)); plate('cap', [rr(15, 6.4, 1.6, x, y - 3 + h + 4.6)], .4, 5, AU, 1.2, 4)
    x, y = SETS[3]; gem('ame', NAV, x, y, Z, 30., ame, 20, .56, .30, .42); bezel(O(NAV, x, y, 30.), Z, AU, 1.8, (0, .16, .34, .5, .66, .84))
    x, y = SETS[4]; gem('drop', PEAR, x, y - 2, Z, 35., saph, 18, .55, .32, .52); bezel(O(PEAR, x, y - 2, 35.), Z, AU, 1.8, (0, .20, .40, .60, .80))
    x, y = SETS[5]; w, h = 37., 24.5; letter('mail', x, y, Z, w, h, aqua); q = oct_(w, h, 2.2); Q = [tuple(np.array(q[i]) * (1 - u) + np.array(q[(i + 1) % 8]) * u + (x, y)) for i in range(8) for u in np.linspace(0, 1, 12, endpoint=False)]; bezel(Q, Z, AU, 2.); tube('flap', [(x - w + 1, y + h - 1, Z + 4.), (x, y - 1.5, Z + 13.), (x + w - 1, y + h - 1, Z + 4.)], 1.5, AU, 12); ball('seal', (x, y - 1.5, Z + 13.), 2.6, AU, seg=24)
    # the numbers
    W = lambda t, x, y, s=37: words(t, x, y, s); W('21°', 4, 135, 37); W('68', 152, 53, 39); W('78%', 150, -116, 37); W('6,432', 11, -200, 37); W('10%', -150, -116, 37); W('2', -152, 57, 39); plate('sign', [shift(p, -54, -200, 0, 27) for p in SIGNS['steps']], .1, 1.2, INK, .2)
    for (x, y), a in zip(SETS, (-.8, .55, .9, .0, -.45, -.95)): spark(x + 7, y + 8, 30, 22, a)
    AH = metal('goldhand', tuple(np.array(GOLDC) * (.86, .70, .52)), .20); dark = mat('edge', INKC, .2, 0., Coat_Weight=1., Coat_Roughness=.04)
    for p, L, w, z, tl in (('hour', 70, 15., 4, 22), ('min', 104, 12.8, 11, 27)): part(p); blade(L, w, z, 5.4, AH, tl, .34, .56, .42, dark, 3.7, None)
    part('hub'); lathe('hubb', [(12, 4), (12, 14), (10.6, 15.4), (9.6, 15.6)], AU, 96, 30); gem('hub', ROUND, 0, 0, 20.4, 7.6, dia, 12); bezel(O(ROUND, 0, 0, 7.6), 20.4, AU, 1.4, [i / 6 for i in range(6)]); spark(2, 3, 38, 14, .3)
    part('run'); x, y = 0, RI + 3.5; gem('run', ROUND, x, y, 5.2, 7., dia, 12); bezel(O(ROUND, x, y, 7.), 4.6, AU, 1.2, [i / 6 for i in range(6)], 4.)
    part(''); sky('#1c1a1c', '#f3efe9', .85); lamp(316, 47, (2.2, 2.2), 25., (1, .965, .91), see='matt'); band(k=.8); lamp(150, 60, (9, 8), 2.4, (.93, .96, 1), see='matt')
    for az, el, w, h, k, c in ((318, 54, 6, .8, 12, (1, .97, .92)), (140, 48, 7, .5, 9, (1, .94, .84)), (60, 34, 4, .8, 7, (1, .95, .88)), (236, 30, 5, .8, 7, (1, .92, .80)), (12, 28, 4, .8, 7, (1, .97, .93)), (330, 60, 1.1, 1.1, 24, (1, 1, 1)), (100, 62, .8, .8, 26, (1, 1, 1)), (200, 62, .8, .8, 24, (1, .98, .94)), (262, 62, .6, .6, 26, (1, .55, .45)), (40, 60, .6, .6, 28, (.5, .7, 1)), (168, 52, .6, .6, 24, (.6, 1, .75)), (290, 40, .7, .7, 24, (1, .85, .5))): lamp(az, el, (w, h), k, c, see='shine')


def pose(n):
    b = n.i is None; mi = n.minute if b else 48 + (6 * (ease(n.new / .35) + .10 * spring(n.new - .3, 3., 6.)) if n.new >= 0 else 0.)
    move('hour', n.hour); move('min', mi); move('run', n.second); [setv(m, 'top', (-63 - 33 + 66 * .78) * U) for m in TOPS]
    for m, g, i in FIRE: s = .5 + .5 * math.sin(n.t * (1.1 + .23 * g) + g * 2.1 + i * 1.3); setv(m, 'fire', .10 * s + .58 * math.exp(-((n.w - (-.85, -.1, .7)[g] - .06 * (i % 4)) / .22) ** 2) * min(1., abs(n.w) * 5))
    for k, (p, M, c, a) in enumerate(SPARKS):
        f = math.exp(-((n.w - a) / .16) ** 2) * min(1., abs(n.w) * 5); s = .5 + .5 * math.sin(n.t * 1.7 + k * 2.4); f = max(f, .55 * s ** 8); f = max(f, math.exp(-((n.new - .12 * k) / .10) ** 2) if not b else 0.); move(p, 20 * n.w + 14 * (s - .5), about=c, k=.45 + .6 * f, show=f > .03); [beamfade(m, min(1, f * (1. if j == 0 else .8))) for j, m in enumerate(M)]
