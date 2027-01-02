"""CARAVAN: the desert from straight above, just after sunrise. One sharp ridge, warm light and blue shade. What you take for camels are their long shadows; the animals are thin lines over them. They walk once round the time in a minute and leave prints that the wind closes. Seven flat stones carry the facts."""
exec(open(os.path.join(HERE, 'info_w4kit.py'), encoding='utf8').read(), globals())
LEAN, SWING, GLOW, EXP = 5., 30., .0, .0
SAND, SUN, AIR, CLOTH = [('#d99a5b', (1, .80, .55), ('#3a5596', '#7f9fdc'), '#b3261c'), ('#d9b48c', (1, .93, .82), ('#5573a8', '#a9c4ea'), '#1f4fa0'), ('#c9683f', (1, .66, .42), ('#3c3a78', '#8a78b8'), '#f0c14a'), ('#8f93a8', (.72, .82, 1), ('#141c3c', '#33457c'), '#c8452c')][look]
SPAN, N = 500., 600
WAY, STEP_, FIRST = 145., 14.5, 11.5                                                # the way of the caravan, degrees from camel to camel, leader to the first camel
CAMELS = 6
FACTS = [(None, 'WED|17'), ('sun', '21°'), ('steps', '6,432'), ('heart', '68'), ('battery', '78%'), ('mail', '2'), ('drop', '10%')]
A0, DA, RS = -43., 24.2, 192.


def camel(i, hide, dark, red, pack):
    """looks along +y, stands on z = 0: 17 high"""
    part(f'camel{i}'); ball('body', (0, 0, 10.6), 1, hide, (2.25, 5.7, 2.9), seg=24); ball('hump', (0, -.5, 13.6), 1, hide, (1.5, 2.7, 2.7), seg=20); q = np.linspace(0, 1, 12)[:, None]; P = (1 - q) ** 3 * np.array([0, 4.6, 11.4]) + 3 * (1 - q) ** 2 * q * np.array([0, 9.2, 7.6]) + 3 * (1 - q) * q * q * np.array([0, 9.4, 13.]) + q ** 3 * np.array([0, 10.2, 16.6]); tube('neck', P, np.linspace(1.45, .72, 12), hide, 10)
    ball('head', (0, 11.6, 16.9), 1, hide, (.85, 2.2, .95), seg=16); tube('tail', [(0, -5.5, 11.6), (0, -6.6, 9.6), (0, -6.9, 7.4)], [.3, .22, .3], dark, 6)
    ball('cloth', (0, -.4, 12.1), 1, red, (2.75, 3.3, 2.5), seg=24)
    for s in (-1, 1): ball('pack', (s * 2.9, -.5, 10.6), 1, pack, (1.25, 2.9, 2.1), seg=16)
    ball('roll', (0, -.6, 15.6), 1, pack, (2.1, 1.7, 1.3), seg=16)
    for j, (x, y) in enumerate(((-1.25, 3.9), (1.25, 3.9), (-1.25, -4.1), (1.25, -4.1))): part(f'leg{i}{j}'); tube('leg', [(x, y, 10), (x, y + .25, 5.2), (x, y, .5)], [.95, .55, .48], hide, 8); ball('foot', (x, y + .35, .35), 1, dark, (.72, .95, .45), seg=10)


def build():
    global Z0, TRACK, FADES, VEILS; Z, op = sand(N, SPAN); Z0 = Z; n = N
    s = mat('sand', SAND, .95, 0., Sheen_Weight=.15); tone = 1 + .05 * fog(n, 61, 2, 20, 2.) + .035 * fog(n, 62, 50, None, .4) + .05 * soft(Z, 0, 42); C = np.clip(rgb(SAND)[None, None] * tone[..., None], 0, 1); i, q = lay(s, paint('sand', C), SPAN); link(s, i.outputs[0], psh(s).inputs['Base Color']); noise(s, 190., 2., (1, 1, 1), .0035, .35); part('ground'); land('sand', Z, SPAN, s)
    hide, dark, red, pack = matte('hide', '#8a5a33', .8, .3), matte('dark', '#3b2414', .8), matte('red', CLOTH, .7, .4), matte('pack', '#e9dcc2', .8, .3)
    for i in range(CAMELS): camel(i, hide, dark, red if i % 2 == 0 else pack, pack if i % 2 == 0 else red)
    robe, skin = matte('robe', '#24407e' if look != 1 else '#f4efe2', .8, .4), matte('skin', '#6b3f26', .6); part('man'); lathe('robe', [(0, 0), (2.1, 0), (1.9, 3), (1.45, 7.4), (1.5, 8.6), (.5, 9.4), (0, 9.4)], robe, 28, 40); ball('head', (0, .2, 10.7), 1.15, pack, seg=16); ball('arm', (1.6, 1.3, 6.5), 1, robe, (.55, 1.5, .55), seg=12); tube('stick', [(2.1, 2.5, 0), (2.1, 2.4, 11.5)], .22, dark, 6)
    for j in (0, 1): part(f'foot{j}'); ball('foot', ((-.8, .8)[j], 0, .5), 1, dark, (.6, 1.1, .5), seg=10)
    # prints: small hollows all round, they come up behind the last camel and close again
    pit = matte('pit', '#%02x%02x%02x' % tuple(int(v * 255 * .48) for v in rgb(SAND)), 1.); TRACK = []
    for j in range(144):
        a = j * 2.5; x, y, _ = at(a, WAY + (1.9 if j % 2 else -1.9)); part(f'pit{j}'); ball('pit', (0, 0, 0), 1, pit, (.85, 1.25, .16), seg=10); ball('pit', (.5, 2.6, 0), 1, pit, (.8, 1.1, .16), seg=10); TRACK.append((x, y, float(look_up(Z, SPAN, x, y)) + .22, a))
    # the stones
    part('stones'); g = np.random.default_rng(6); ink = matte('ink', '#26170f', .6); st = []
    for c in ('#efe2cc', '#e6d6bd', '#f2e7d5'): m = mat('stone', c, .62, 0., Coat_Weight=.12, Coat_Roughness=.35); noise(m, 30., 8., (1, 1, 1), .010, .45); st.append(m)
    for i, (sg, t) in enumerate(FACTS):
        a = A0 + DA * i; x, y, _ = at(a, RS); z = float(look_up(Z, SPAN, x, y)); w, h = (74, 53) if t == '6,432' else (64, 52); th = np.linspace(0, 2 * np.pi, 120, endpoint=False); c, d = np.cos(th), np.sin(th); e = 2 / 3.1; wob = 1 + .018 * np.sin(2 * th + g.uniform(0, 6)) + .016 * np.sin(3 * th + g.uniform(0, 6)) + .007 * np.sin(7 * th + g.uniform(0, 6)); P = np.stack([np.sign(c) * np.abs(c) ** e * w / 2, np.sign(d) * np.abs(d) ** e * h / 2], -1) * wob[:, None]; r = np.hypot(*P.T)
        ins = lambda k: (P * (1 - k / r)[:, None] + (x, y)); loft('stone', [(ins(k), z + v) for k, v in ((1.5, -5), (0, 0), (.1, 3.2), (.9, 5.2), (2.3, 6.4), (4.4, 7.))], st[i % 3], -.25, 6, 0); top = z + 6.95
        if sg is None: u, v = t.split('|'); fact(None, u, x, y + 12, top - .3, ink, 23); fact(None, v, x, y - 9.5, top - .3, ink, 31)
        else: fact(sg, t, x, y, top - .3, ink, 29, 19, gap=3)
        for k in range(5): b = g.uniform(0, 360); u, v, _ = at(b, 1); ball('grit', (x + u * (w / 2 + g.uniform(1, 7)), y + v * (h / 2 + g.uniform(1, 6)), z + .6), g.uniform(.6, 1.5), st[i % 3], (1, .8, .7), seg=10)
    # twelve hours: dark pebbles; the hands: blackened bronze with a line of brass
    peb = mat('pebble', '#2a1a12', .35, 0., Coat_Weight=.3); part('hours')
    for i in range(12):
        a = i * 30
        for k in ((-3.6, 3.6) if i == 0 else (0,)): x, y, _ = at(a, 117); ball('pebble', (x + k, y, float(look_up(Z, SPAN, x, y)) + 1.2), 3. if i % 3 else 3.7, peb, (1, 1, .7), seg=20)
    black = brushed('black', (.045, .032, .026), .38, k=.1); brass = metal('brass', (.95, .70, .34), .2); noise(brass, 60., 3., (1, 1, 1), .002, .2)
    for p, L, w0, w1, z in (('hour', 70, 7.4, 5.2, 13.), ('minute', 106, 6., 3.6, 17.5)):
        part(p); plate(p, [[(-w0 * .8, -22), (w0 * .8, -22), (w0, 0), (w1, L - 7), (0, L), (-w1, L - 7), (-w0, 0)]], z, 2.6, black, .9); plate(p + ' line', [[(-w0 * .30, 15), (w0 * .30, 15), (w1 * .36, L - 15), (-w1 * .36, L - 15)]], z + 2.3, .9, brass, .35)
    part('hub'); z = float(look_up(Z, SPAN, 0, 0)); lathe('hub', [(0, 23.5), (4, 23.4), (5.2, 22.4), (5.4, 20.4)], brass, 96); lathe('pin', [(9.5, 20.2), (9.6, 12), (5, 11), (4, z - 2)], black, 96)
    # the wind: a veil of sand from the ridge
    X, Y = net(700, 480); s_ = np.hypot(X - 30, Y - 42) - 222 + 9 * np.sin(2 * np.arctan2(X - 30, Y - 42) + 2.2); d = np.angle(np.exp(1j * (np.arctan2(X - 30, Y - 42) - math.radians(222)))); VEILS = []
    for k in range(2):
        u, v = (X + Y) * .7071, (X - Y) * .7071; f = fog(900, 70 + k, 3, 70, 1.9, 1, 5.); wave = look_up(f, 760., v, u); A = soft(wave, -.5, 2.1) * soft(s_, -6, 10) * np.exp(-np.maximum(s_, 0) / (34 + 16 * k)) * np.exp(-(d / .95) ** 2); m, _ = veil(f'wind{k}', (1., .74, .46), paint(f'wind{k}', np.repeat(A[..., None], 3, 2), True), 480); part(f'wind{k}'); o = plate('wind', [rr(478, 478, 1)], 46 + 5 * k, .4, m, .1, 1); no_shadow(o); VEILS.append(m)
    part(''); sky(*AIR, 1.05); sun(41, 23, 7.2, SUN, .7)


def pose(n):
    L = n.second; f = lambda x, y: float(look_up(Z0, SPAN, x, y)); k = n.t * 1.12
    move('hour', n.hour); move('minute', n.minute)
    x, y, _ = at(L, WAY); put('man', x, y, f(x, y), L + 90)
    for j in (0, 1): put(f'foot{j}', x, y, f(x, y), L + 90, Matrix.Translation(Vector((0, 1.5 * math.sin(2 * math.pi * k * 1.5 + j * math.pi), .25)) * U))
    for i in range(CAMELS):
        a = L - FIRST - STEP_ * i; x, y, _ = at(a, WAY + 1.2 * math.sin(i * 2.1)); z = f(x, y); b = 2 * math.pi * (k + i * .37); put(f'camel{i}', x, y, z, a + 90, swing(0, 0, 8, 1.6 * math.sin(b), 'Y'), 1.12)
        for j in range(4): put(f'leg{i}{j}', x, y, z, a + 90, swing(0, 4 if j < 2 else -4, 10, 17 * math.sin(b + (0, math.pi)[j % 2] + (.5 if j > 1 else 0))), 1.12)
    tail = L - FIRST - STEP_ * (CAMELS - 1) - 5
    for j, (x, y, z, a) in enumerate(TRACK): age = (tail - a) % 360; q = 1 - age / 175; put(f'pit{j}', x, y, z, a + 90, None, min(1, q * 1.5), q > .03)
    g = math.exp(-((n.new - .55) / .55) ** 2) if n.new > -1.6 else 0.
    for i, m in enumerate(VEILS): h = .10 + .62 * g; fade(m, h); u = (n.new + .6) * 20 * (1 + .5 * i) if n.i is not None else 0; move(f'wind{i}', x=-u * .5, y=-u * .5)
