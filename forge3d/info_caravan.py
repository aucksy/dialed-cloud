"""CARAVAN: the desert from straight above, just after sunrise. One sharp ridge, warm light and blue shade. What you take for camels are their long shadows; the animals are thin lines over them. They walk once round the time in a minute and leave prints that the wind closes. Seven flat stones carry the facts."""
exec(open(os.path.join(HERE, 'info_w4kit.py'), encoding='utf8').read(), globals())
LEAN, SWING, GLOW, EXP = 5., 30., .0, .0
SAND, SUN, AIR, CLOTH = [('#d6a672', (1, .80, .56), ('#2c4690', '#6a8fdc'), '#b3261c'), ('#d9b48c', (1, .93, .82), ('#5573a8', '#a9c4ea'), '#1f4fa0'), ('#c9683f', (1, .66, .42), ('#3c3a78', '#8a78b8'), '#f0c14a'), ('#8f93a8', (.72, .82, 1), ('#141c3c', '#33457c'), '#c8452c')][look]
SPAN, N = 500., 820
WAY, STEP_, FIRST = 143., 15.5, 12.5                                                # the way of the caravan, degrees from camel to camel, leader to the first camel
CAMELS = 6
FACTS = [(-9, None, 'WED 17', 187), (30, 'steps', '6,432', 190), (64, 'heart', '68', 190), (97, 'sun', '21°', 190)]


def camel(i, hide, dark, red, pack):
    """looks along +y, stands on z = 0: 17 high"""
    part(f'camel{i}'); ball('body', (0, 0, 10.6), 1, hide, (2.25, 5.7, 2.9), seg=24); ball('hump', (0, -.5, 13.6), 1, hide, (1.5, 2.7, 2.7), seg=20); q = np.linspace(0, 1, 12)[:, None]; P = (1 - q) ** 3 * np.array([0, 4.6, 11.4]) + 3 * (1 - q) ** 2 * q * np.array([0, 9.2, 7.6]) + 3 * (1 - q) * q * q * np.array([0, 9.4, 13.]) + q ** 3 * np.array([0, 10.2, 16.6]); tube('neck', P, np.linspace(1.45, .72, 12), hide, 10)
    ball('head', (0, 11.6, 16.9), 1, hide, (.85, 2.2, .95), seg=16); tube('tail', [(0, -5.5, 11.6), (0, -6.6, 9.6), (0, -6.9, 7.4)], [.3, .22, .3], dark, 6)
    ball('cloth', (0, -.4, 12.1), 1, red, (2.75, 3.3, 2.5), seg=24)
    for s in (-1, 1): ball('pack', (s * 2.9, -.5, 10.6), 1, pack, (1.25, 2.9, 2.1), seg=16)
    ball('roll', (0, -.6, 15.6), 1, pack, (2.1, 1.7, 1.3), seg=16)
    for j, (x, y) in enumerate(((-1.25, 3.9), (1.25, 3.9), (-1.25, -4.1), (1.25, -4.1))): part(f'leg{i}{j}'); tube('leg', [(x, y, 10), (x, y + .25, 5.2), (x, y, .5)], [.95, .55, .48], hide, 8); ball('foot', (x, y + .35, .35), 1, dark, (.72, .95, .45), seg=10)


def build():
    global Z0, TRACK, FADES, VEILS; Z, op = sand(N, SPAN); n = N; X, Y = net(n, SPAN); cut_ = np.zeros((n, n))
    for a, sg, t, r in FACTS:
        x, y, _ = at(a, r); k = (np.abs(X - x) < 62) & (np.abs(Y - y) < 36); O = fact(sg, t, 0, 0, 0, None, 33, 24, 'rubik_500', gap=5); cut_[k] = np.maximum(cut_[k], within(np.column_stack([X[k] - x, Y[k] - y]), O))
    px = SPAN / (n - 1); near = soft(blur(cut_, 9, px), .02, .25); mark = soft(blur(cut_, .75, px), .15, .85); ridge = blur(cut_, 2.4, px) * (1 - mark); calm = blur(Z, 7, px); Z = Z * (1 - near) + calm * near - 3. * mark + 2.6 * ridge * (1 + .5 * fog(n, 91, 60, None, .6)); Z0 = Z
    s = mat('sand', SAND, .95, 0., Sheen_Weight=.15); tone = 1 + .05 * fog(n, 61, 2, 20, 2.) + .035 * fog(n, 62, 50, None, .4) + .05 * soft(Z, 0, 42); C = np.clip(rgb(SAND)[None, None] * (tone * (1 - .46 * mark))[..., None], 0, 1); i, q = lay(s, paint('sand', C), SPAN); link(s, i.outputs[0], psh(s).inputs['Base Color']); noise(s, 190., 2., (1, 1, 1), .0035, .35); part('ground'); land('sand', Z, SPAN, s)
    hide, dark, red, pack = matte('hide', '#8a5a33', .8, .3), matte('dark', '#3b2414', .8), matte('red', CLOTH, .7, .4), matte('pack', '#e9dcc2', .8, .3)
    for i in range(CAMELS): camel(i, hide, dark, red if i % 2 == 0 else pack, pack if i % 2 == 0 else red)
    robe, skin = matte('robe', '#24407e' if look != 1 else '#f4efe2', .8, .4), matte('skin', '#6b3f26', .6); part('man'); lathe('robe', [(0, 0), (2.1, 0), (1.9, 3), (1.45, 7.4), (1.5, 8.6), (.5, 9.4), (0, 9.4)], robe, 28, 40); ball('head', (0, .2, 10.7), 1.15, pack, seg=16); ball('arm', (1.6, 1.3, 6.5), 1, robe, (.55, 1.5, .55), seg=12); tube('stick', [(2.1, 2.5, 0), (2.1, 2.4, 11.5)], .22, dark, 6)
    for j in (0, 1): part(f'foot{j}'); ball('foot', ((-.8, .8)[j], 0, .5), 1, dark, (.6, 1.1, .5), seg=10)
    # prints: small hollows all round, they come up behind the last camel and close again
    pit = matte('pit', '#%02x%02x%02x' % tuple(int(v * 255 * .66) for v in rgb(SAND)), 1.); TRACK = []
    for j in range(144):
        a = j * 2.5; x, y, _ = at(a, WAY + (2.4 if j % 2 else -2.4) + math.sin(j * 7.3) * 1.5); part(f'pit{j}'); ball('pit', (0, 0, 0), 1, pit, (.75, 1.1, .14), seg=10); ball('pit', (.5, 2.6, 0), 1, pit, (.7, 1.0, .14), seg=10); TRACK.append((x, y, float(look_up(Z, SPAN, x, y)) + .22, a))
    # the facts: written in the sand with a stick
    # twelve hours: dark pebbles; the hands: blackened bronze with a line of brass
    peb = mat('pebble', '#2a1a12', .35, 0., Coat_Weight=.3); part('hours')
    for i in range(12):
        a = i * 30
        for k in ((-3.6, 3.6) if i == 0 else (0,)): x, y, _ = at(a, 117); o = plate('bar', [shift(rr(3.2, 9 if i % 3 else 14, 1.4, k * 1.1, 0), x, y, a)], float(look_up(Z, SPAN, x, y)) - 1, 3.2, peb, .7)
    black = brushed('black', (.045, .032, .026), .38, k=.1); brass = metal('brass', (.95, .70, .34), .2); noise(brass, 60., 3., (1, 1, 1), .002, .2)
    edge = metal('edge', (1., .86, .58), .22); psh(edge).inputs['Emission Color'].default_value = hexc('#ffe2a8'); psh(edge).inputs['Emission Strength'].default_value = .35
    for p, L, w0, w1, z in (('hour', 72, 3.3, 1.9, 7.5), ('minute', 109, 2.6, 1.2, 10.5)):
        part(p); O = lambda d: [(-w0 * .7 - d, -24 - d), (w0 * .7 + d, -24 - d), (w0 + d, 0), (w1 + d, L - 9), (0, L + 2.2 * d), (-w1 - d, L - 9), (-w0 - d, 0)]; plate(p + ' edge', [O(1.35)], z, 1.9, edge, .5); plate(p, [O(0)], z + 1., 1.7, black, .7)
    part('hub'); z = float(look_up(Z, SPAN, 0, 0)); lathe('hub', [(0, 15.2), (1.9, 15.1), (2.7, 14.4), (2.8, 13)], edge, 96); lathe('pin', [(2.8, 13.4), (4.6, 13.2), (4.8, 7), (3, 6), (2.6, z - 2)], black, 96)
    # the wind: a veil of sand from the ridge
    X, Y = net(700, 480); s_ = np.hypot(X - 30, Y - 42) - 222 + 9 * np.sin(2 * np.arctan2(X - 30, Y - 42) + 2.2); d = np.angle(np.exp(1j * (np.arctan2(X - 30, Y - 42) - math.radians(222)))); VEILS = []
    for k in range(2):
        u, v = (X + Y) * .7071, (X - Y) * .7071; f = fog(900, 70 + k, 3, 70, 1.9, 1, 5.); wave = look_up(f, 760., v, u); A = soft(wave, -.5, 2.1) * soft(s_, -6, 10) * np.exp(-np.maximum(s_, 0) / (34 + 16 * k)) * np.exp(-(d / .95) ** 2); m, _ = veil(f'wind{k}', (1., .74, .46), paint(f'wind{k}', np.repeat(A[..., None], 3, 2), True), 480); part(f'wind{k}'); o = plate('wind', [rr(478, 478, 1)], 46 + 5 * k, .4, m, .1, 1); no_shadow(o); VEILS.append(m)
    part(''); sky(*AIR, .62); sun(41, 20.5, 8.6, SUN, .6)


def pose(n):
    L = n.second; f = lambda x, y: float(look_up(Z0, SPAN, x, y)); k = n.t * 1.12
    move('hour', n.hour); move('minute', n.minute)
    x, y, _ = at(L, WAY); put('man', x, y, f(x, y), L + 90, None, 1.8)
    for j in (0, 1): put(f'foot{j}', x, y, f(x, y), L + 90, Matrix.Translation(Vector((0, 1.5 * math.sin(2 * math.pi * k * 1.5 + j * math.pi), .25)) * U), 1.8)
    for i in range(CAMELS):
        a = L - FIRST - STEP_ * i; x, y, _ = at(a, WAY + 1.2 * math.sin(i * 2.1)); z = f(x, y); b = 2 * math.pi * (k + i * .37); put(f'camel{i}', x, y, z, a + 90, swing(0, 0, 8, 1.6 * math.sin(b), 'Y'), 1.8)
        for j in range(4): put(f'leg{i}{j}', x, y, z, a + 90, swing(0, 4 if j < 2 else -4, 10, 17 * math.sin(b + (0, math.pi)[j % 2] + (.5 if j > 1 else 0))), 1.8)
    tail = L - FIRST - STEP_ * (CAMELS - 1) - 5
    for j, (x, y, z, a) in enumerate(TRACK): age = (tail - a) % 360; q = 1 - age / 175; put(f'pit{j}', x, y, z, a + 90, None, min(1, q * 1.5), q > .03)
    g = math.exp(-((n.new - .55) / .55) ** 2) if n.new > -1.6 else 0.
    for i, m in enumerate(VEILS): h = .06 + .94 * g; fade(m, h); u = (n.new + .6) * 20 * (1 + .5 * i) if n.i is not None else 0; move(f'wind{i}', x=-u * .5, y=-u * .5)
