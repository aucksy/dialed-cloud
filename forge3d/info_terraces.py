"""TERRACES: a hill of rice fields from above, filled with water: curved green banks like the lines of a map, and in each pool the sky. The time is planted in the large pool, in young rice. Wooden field boards carry the facts. A farmer walks round the pool once a minute; at the new minute a white heron flies over, its mirror image under it. look 0 dawn, 1 noon, 2 evening, 3 night."""
exec(open(os.path.join(HERE, 'info_w4kit.py'), encoding='utf8').read(), globals())
LEAN, SWING, GLOW, EXP = 6., 30., .12, .0
SUN, AIR, AZ, EL, DIG = [((1, .84, .64), ('#6f7fb8', '#ffc9b0'), 62, 27, '#0f2f1c'), ((1, .97, .90), ('#9dc4ee', '#e6f2ff'), 30, 58, '#0c3018'), ((1, .66, .36), ('#5a3f78', '#ff9a66'), 292, 22, '#0d2417'), ((.62, .74, 1), ('#0c1430', '#2a3c70'), 52, 48, '#e6f0c4')][look]
SPAN, N, SKY = 500., 760, 620.
PY = -4.                                                                               # the middle of the large pool
BOARDS = [('steps', '6,432', -108, 128, 84), ('event', '12:30', 2, 141, 82), ('heart', '68', 106, 128, 62), ('battery', '78%', -106, -133, 72), ('sun', '21°', -12, -139, 64), ('drop', '10%', 80, -134, 72), (None, 'WED 17', 0, -194, 92)]
FONT = 'rubik_700'


def palm(x, y, z, r, g, m, trunk):
    tube('trunk', [(x + 3, y - 3, z - 4), (x + 1, y - 1, z + 9), (x, y, z + 20)], [1.5, 1.2, 1.1], trunk, 8)
    for i in range(13):
        a = i * 360 / 13 + g.uniform(-9, 9); L = r * g.uniform(.82, 1.1); V, F = [], []
        for j, q in enumerate(np.linspace(0, 1, 9)):
            w = 2.5 * math.sin(math.pi * min(1, q * .86 + .14)) + .15; h = z + 20 + 3.5 * math.sin(q * 2.2) - 7.5 * q * q
            for s, dz in ((-1, -1.1), (0, .3), (1, -1.1)): u, v, _ = at(a, L * q); e = math.radians(a); V.append((x + u + math.cos(e) * s * w, y + v - math.sin(e) * s * w, h + dz))
        for j in range(8): F += [(j * 3 + k, j * 3 + k + 1, j * 3 + k + 4, j * 3 + k + 3) for k in (0, 1)]
        mesh('frond', V, F, m, 0)


def build():
    global Z0, SKYMAP, PATH, WMAT; Z, W, E, ring = hill(N, SPAN); Z0 = Z; g = np.random.default_rng(5); X, Y = net(N, SPAN)
    # the land
    hi = soft(Z - W, -.4, 2.6); t = fog(N, 44, 3, 60, 1.6); G = ramp(.5 + .22 * t, [(0, '#3f5f20'), (.5, '#63862c'), (1, '#8ea844')]); mud = rgb('#3a2c1a'); G = mud * (1 - hi[..., None]) + G * hi[..., None]; walk = np.exp(-((E + 3.4) / 1.15) ** 2)[..., None] * .8; G = G * (1 - walk) + rgb('#c9a877') * walk
    m = mat('bank', '#5b7a2a', .95, 0.); i, _ = lay(m, paint('bank', np.clip(G, 0, 1)), SPAN); link(m, i.outputs[0], psh(m).inputs['Base Color']); noise(m, 120., 3., (1, 1, 1), .006, .5); part('land'); land('land', Z, SPAN, m)
    gr = [matte(f'grass{k}', c, .8, .2) for k, c in enumerate(('#4f7a22', '#6f9a30', '#8db63e', '#3b611c'))]; P = g.uniform(-246, 246, (150000, 2)); P = P[np.hypot(*P.T) < 245]; z = look_up(Z, SPAN, *P.T); w = look_up(W, SPAN, *P.T); e = look_up(E, SPAN, *P.T); k = (z - w > .9) & (np.abs(e + 3.4) > 1.6); P, z = P[k][:30000], z[k][:30000]; blades('grass', P, z, g, 3.6, gr, 3, .55, .85)
    # the water: the sky lies in it
    m = WMAT = mat('water', '#000000', .04, 0., Coat_Weight=.0); i, SKYMAP = lay(m, paint('sky', clouds(look).astype(np.float32)), SKY); d, _ = lay(m, paint('shore', np.repeat((.50 + .50 * soft(W - Z, -.2, 1.5))[..., None], 3, 2), True), SPAN); x = node(m, 'MixRGB', blend_type='MULTIPLY'); x.inputs[0].default_value = 1.; link(m, i.outputs[0], x.inputs[1]); link(m, d.outputs[0], x.inputs[2]); link(m, x.outputs[0], psh(m).inputs['Emission Color']); psh(m).inputs['Emission Strength'].default_value = .78; y = node(m, 'MixRGB', blend_type='MULTIPLY'); y.inputs[0].default_value = 1.; y.inputs[2].default_value = (.30, .30, .32, 1); link(m, x.outputs[0], y.inputs[1]); link(m, y.outputs[0], psh(m).inputs['Base Color']); noise(m, 14., 3., (1, 1, 1), .004, .12)
    part('water'); wet = Z < W + 1.6; land('water', W, SPAN, m, wet)
    # young rice in some of the fields, in rows along the banks
    rice = [matte(f'rice{k}', c, .7, .2) for k, c in enumerate(('#9cc63f', '#b7d957', '#7fae33'))]; A = np.degrees(np.arctan2(X, Y)) % 360; P = g.uniform(-240, 240, (90000, 2)); e = look_up(E, SPAN, *P.T); a = np.degrees(np.arctan2(*P.T)) % 360; r = np.hypot(*P.T); rg = sum((e > c).astype(int) for c in CUT); dep = look_up(W - Z, SPAN, *P.T); k = np.zeros(len(P), bool)
    for q, a0, a1 in ((1, 212, 268), (2, 302, 352), (3, 130, 166), (2, 70, 112), (4, 214, 250)): k |= (rg == q) & (a > a0) & (a < a1)
    k &= (dep > 1.2) & (np.abs((e / 5.4) % 1 - .5) < .13) & (r < 238); P, rg = P[k][:5200], rg[k][:5200]; blades('rice', P, -STEP * rg, g, 4.6, rice, 4, .42, .8)
    # the time: planted
    for p, t in (('same', '10:0'), ('old', '8'), ('new', '9')):
        whole = glyphs('10:08' if p != 'new' else '10:09', 0, PY, 132, FONT); xs = sorted(q[0] for o in whole for q in o); last = glyphs(t, 0, 0, 132, FONT, 'LEFT' if p == 'same' else 'RIGHT'); lx = [q[0] for o in last for q in o]; sh = xs[0] - min(lx) if p == 'same' else xs[-1] - max(lx); O = [[(a + sh, b + PY) for a, b in o] for o in last]; part(p); base = mat('planted', DIG, .7, 0.); 
        if look == 3: psh(base).inputs['Emission Color'].default_value = hexc('#dff0b8'); psh(base).inputs['Emission Strength'].default_value = .5
        plate('bed', O, -.2, 1.1, base, .4, 2); bx = np.array([q for o in O for q in o]); lo, hi_ = bx.min(0), bx.max(0); u, v = np.meshgrid(np.arange(lo[0], hi_[0], 3.1), np.arange(lo[1], hi_[1], 3.1)); Q = np.column_stack([u.ravel(), v.ravel()]) + g.normal(size=(u.size, 2)) * .35; Q = Q[within(Q, O)]; blades('plants', Q, np.full(len(Q), .9), g, 5.2, [matte('p0', ('#1f5a2a', '#1f5f28', '#1c4a24', '#dcecb0')[look], .7), matte('p1', ('#2f7434', '#2f7a32', '#2a5f2c', '#f2f8d6')[look], .7), matte('p2', ('#143f20', '#154420', '#12331c', '#b9d086')[look], .7)], 4, .38, 1.1); print('digits', lo, hi_)
    # the boards
    part('boards'); wd = wood('board', '#cdb58c', '#efe0bf', 90, 1., .12); ink, pole = matte('ink', '#1d3320', .6), wood('pole', '#4a3420', '#7a5a38')
    for s, t, x, y, w in BOARDS:
        z = float(max(look_up(W, SPAN, x + a, y + b) for a in (-w / 2, 0, w / 2) for b in (-16, 0, 16))) + 7; plate('board', [rr(w, 35, 4.5, x, y)], z, 3.2, wd, .9); fact(s, t, x, y, z + 2.9, ink, 29, 20, gap=5, row=True)
        for k in (-1, 1): tube('pole', [(x + k * (w / 2 - 5), y + 12.5, z - 12), (x + k * (w / 2 - 5), y + 12.5, z + 4.6)], 1.3, pole, 10); tube('pole', [(x + k * (w / 2 - 5), y - 12.5, z - 12), (x + k * (w / 2 - 5), y - 12.5, z + 4.6)], 1.3, pole, 10)
    # a hut and palms at the edge
    part('hut'); straw = [matte('straw', '#b98f50', .95, .3), matte('straw2', '#8a6433', .95, .3)]; hx, hy = -46, 206; z = float(look_up(Z, SPAN, hx, hy)) + 1; R = lambda a, b: (hx + a * .94 + b * .34, hy - a * .34 + b * .94)
    for s in (0, 1): mesh('roof', [(*R(-17, 0), z + 20), (*R(17, 0), z + 20), (*R(19, -13 if s else 13), z + 9), (*R(-19, -13 if s else 13), z + 9)], [(0, 1, 2, 3) if s == 0 else (3, 2, 1, 0)], straw[s], 1)
    tube('ridge', [(*R(-18, 0), z + 20.3), (*R(18, 0), z + 20.3)], 1.3, straw[1], 8); plate('wall', [[R(-15, -9), R(15, -9), R(15, 9), R(-15, 9)]], z - 8, 20, pole, .3)
    fr = [matte('frond', '#4d7f2a', .55, .2), matte('frond2', '#66963a', .55, .2)]
    for k, (x, y, r) in enumerate(((-82, 204, 19), (-15, 221, 17), (60, 212, 20), (-205, -98, 17), (196, -112, 18))): palm(x, y, float(look_up(Z, SPAN, x, y)), r, g, fr[k % 2], pole)
    # the farmer: straw hat, a pole with two baskets
    part('man'); hat = matte('hat', '#e8cc86', .8, .3); noise(hat, 60., 2., (1, 1, 1), .004, .4); lathe('hat', [(7.6, 13), (7.4, 13.3), (3.6, 16), (.6, 18.4), (0, 18.6)], hat, 40, 0); ball('coat', (0, 0, 9.5), 1, matte('coat', '#b8322a', .8, .3), (5.6, 3.2, 4.6), seg=20); tube('yoke', [(3.6, -15, 11.5), (3.6, -7, 13), (3.6, 7, 13), (3.6, 15, 11.5)], .62, pole, 8)
    for s in (-1, 1): lathe('basket', [(0, 1.6), (3.6, 1.6), (4.6, 6), (4.2, 6), (3.4, 2.8), (0, 2.8)], straw[1], 28, 30, (3.6, s * 15)); [blades('load', np.array([(3.6, s * 15)]) + g.uniform(-2.6, 2.6, (26, 2)), np.full(26, 3.), g, 4.2, rice, 3, .3, .9)]; tube('rope', [(3.6, s * 15, 12), (3.6, s * 15, 6)], .25, pole, 6)
    PATH = []
    for a in range(360):
        r = np.linspace(40, 235, 900); u, v, _ = at(a, 1); e = look_up(E, SPAN, r * u, r * v); j = np.argmax(e > -3.4); PATH.append((r[j] * u, r[j] * v))
    PATH = np.array(PATH); q = np.exp(-np.linspace(-2, 2, 9) ** 2); q /= q.sum(); PATH = np.stack([np.convolve(np.r_[PATH[-4:, k], PATH[:, k], PATH[:4, k]], q, 'valid') for k in (0, 1)], -1)
    # the heron, and the same bird in the water
    white, grey = mat('white', '#ffffff', .6, 0., Sheen_Weight=.3), mat('grey', '#5a6674', .6, 0.); beak = mat('beak', '#e8962a', .4, 0.); mir, _ = veil('mirror', (.95, .93, .98), k=.42)
    for p, a_, b_, c_ in (('bird', white, grey, beak), ('ghost', mir, mir, mir)):
        part(p); ball('body', (0, 0, 0), 1, a_, (2.5, 8, 2.2), seg=20); tube('neck', [(0, 6.5, .6), (.5, 11, 1.4), (0, 15, 1)], [1.5, .9, .75], a_, 8); ball('head', (0, 16, 1.1), 1, a_, (1.05, 2, 1), seg=12); tube('beak', [(0, 17.4, 1), (0, 22, .8)], [.5, .12], c_, 6); tube('legs', [(0, -6, -.5), (0, -17, -.4)], .45, c_, 6)
        for s in (-1, 1):
            part(f'{p}{s}'); V = []; prof = [(0, 5.5, -5.5), (8, 7.2, -5.2), (16, 8.2, -4.6), (23, 6.2, -5.6), (29, 2.2, -6.4), (33, -2.6, -6.6)]
            for x, f, b in prof: V += [(s * x, f, .6 + .02 * x), (s * x, (f + b) / 2, 1.1 + .02 * x), (s * x, b, .5 + .02 * x)]
            mesh('wing', V, [(j * 3 + k, j * 3 + k + 1, j * 3 + k + 4, j * 3 + k + 3) for j in range(5) for k in (0, 1)], [a_, b_], 0, [0] * 6 + [0, 1, 1, 1])
    part(''); sky(*AIR, .95 if look < 3 else .5); sun(AZ, EL, (4.6, 4.2, 4.6, 1.3)[look], SUN, .8)


def pose(n):
    a = n.second % 360; j = int(a); u = PATH[j] + (PATH[(j + 1) % 360] - PATH[j]) * (a - j); d = PATH[(j + 4) % 360] - PATH[(j - 4) % 360]; h = math.degrees(math.atan2(d[0], d[1])); put('man', u[0], u[1], 2.4, h, swing(0, 0, 0, 2.5 * math.sin(n.t * 2 * math.pi * 1.6), 'Y'))
    SKYMAP.inputs['Location'].default_value = (.5 - 46 * n.w / SKY + .0012 * n.t, .5 - 10 * n.w / SKY, 0)
    g = ease((n.new + .25) / .5); move('old', z=-9 * g, show=g < .99); move('new', z=-9 * (1 - g), show=g > .01)
    q = (n.new + 1.5) / 3.6; on = -.02 < q < 1.05; x, y = mix(-265, 275, q), mix(-150, 190, q) + 20 * math.sin(q * 3); H = math.degrees(math.atan2(540, 340 + 60 * math.cos(q * 3))); f = 30 * math.sin(n.t * 2 * math.pi * 1.9)
    for p, dx, dy, z in (('bird', 0, 0, 34), ('ghost', 9, -24, 3.4)):
        put(p, x + dx, y + dy, z, H, None, 1.25, on)
        for s in (-1, 1): put(f'{p}{s}', x + dx, y + dy, z, H, swing(0, 0, .6, -s * f, 'Y'), 1.25, on)
