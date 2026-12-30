"""PAINTBOX: a round enamel paint tin in window light. In the middle the time, painted wet on real paper; round it eight pans of paint, each with a sign and its number. A bead of colour runs round the paper once a minute. The wrist lets the wet paint slide in the pans."""
LEAN, SWING, GLOW, EXP = 10., 34., .12, .3
RIM = ['#24407e', '#1d5a55', '#b8453f', '#26272c'][look]; TIN = ['#f5f3ec', '#f5f3ec', '#fbf0e4', '#ececec'][look]
#        sign      text     angle colour of the paint
PANS = [('calendar', 'WED 17', 0, '#f2b705'), ('sun', '21°', 45, '#ee7a12'), ('heart', '68', 90, '#cf1f2e'), ('mail', '2', 135, '#b0347c'), ('steps', '6432', 180, '#5a3a9e'), ('drop', '10%', 225, '#1f57b5'), ('battery', '78', 270, '#0f8a78'), ('event', '12:30', 315, '#6fa526')]


def curved(a, rm, w, h, r, d=0.):
    """a pan that follows the circle: a round rectangle bent round the middle; d = smaller on each side"""
    P = rr(w - 2 * d, h - 2 * d, max(1, r - d), 0, 0, 10); q = []
    for i in range(len(P)):
        p0, p1 = P[i], P[(i + 1) % len(P)]; k = max(1, int(math.hypot(p1[0] - p0[0], p1[1] - p0[1]) / 5)); q += [(mix(p0[0], p1[0], t / k), mix(p0[1], p1[1], t / k)) for t in range(k)]
    return [at(a + math.degrees(u / rm), rm + v)[:2] for u, v in q]


def build():
    tin = gloss('tin', TIN, .06); rim = gloss('rim', RIM, .05); ink = matte('ink', '#1b2338', .5); white = gloss('white', '#fffdf6', .1)
    plate('tin', [disc(231, n=256), disc(133.5, n=180)] + [curved(a, 204, 138, 45, 13) for *_, a, c in PANS], -16, 17.5, tin, 1.6, 4); plate('back', [disc(233)], -22, 4, tin, .3); lathe('rim', [(229, 0), (230.5, 3.2), (233.5, 4.8), (237, 4.6), (240, 2), (241, -3), (241, -22)], rim, 360)
    lathe('groove', [(126, 0), (127.4, -4.4), (130, -5.8), (132.6, -4.4), (134, 0)], tin, 256)
    global WET; WET = []
    for k, (s, t, a, c) in enumerate(PANS):
        part(''); m = mat(f'paint{k}', c, .34, 0., Coat_Weight=1., Coat_Roughness=.05); noise(m, 7, 5., (1, 1, 1), .05, .7); n = len(curved(a, 204, 138, 45, 13)); O = [np.array(curved(a, 204, 138, 45, 13, d)) for d in (0, 0)]; loft('paint', [(O[0], -16), (O[0], -4.6)], m, dish=5.2, inner=10, sharp=0)
        w = mat(f'wet{k}', tuple(q * .62 for q in hexc(c)[:3]), .1, 0., Coat_Weight=1., Coat_Roughness=.015); part(f'pool{k}'); g = np.random.default_rng(40 + k); u = np.linspace(0, 2 * math.pi, 72, endpoint=False); r = 1 + .16 * np.sin(2 * u + g.uniform(0, 6)) + .10 * np.sin(3 * u + g.uniform(0, 6)) + .05 * np.sin(5 * u + g.uniform(0, 6)); L = np.column_stack([44 * r * np.cos(u), 14.5 * r * np.sin(u)]); bend = lambda k_: np.array([at(a + math.degrees(x / 204), 204 + y)[:2] for x, y in L * k_]); loft('pool', [(bend(1.), -10.2), (bend(.985), -9.3), (bend(.95), -8.7), (bend(.88), -8.35)], w, dish=-.25, inner=5, sharp=0)
        part(''); X, Y, _ = at(a, 204); sign(s, X, Y, -8.2, 27, white, 1.3, .5); X, Y, _ = at(a, 157.5 if a % 180 else 156.5); text(t, X, Y - .5, 1.5, 32 if len(t) < 5 else 28, ink, 'outfit_600', .12, .06)
    # the paper with a torn edge, and the paint on it
    g = np.random.default_rng(3); u = np.linspace(0, 2 * math.pi, 720, endpoint=False); e = sum(g.normal(0, .5) * np.sin(k * u + g.uniform(0, 6)) for k in range(9, 60, 3)); m = mat('paper', '#ffffff', .86, 0.); p = psh(m); i = picture(m, 'paper.png', 260); vec = i.inputs[0].links[0].from_socket
    def tex(f, data=False): t = node(m, 'TexImage', extension='EXTEND', interpolation='Linear'); t.image = bpy.data.images.load(os.path.abspath(os.path.join(prep, f)), check_existing=True); t.image.colorspace_settings.name = 'Non-Color' if data else t.image.colorspace_settings.name; link(m, vec, t.inputs[0]); return t.outputs[0]
    def times(a, b, f=None): x = node(m, 'Mix', data_type='RGBA', blend_type='MULTIPLY'); x.inputs[0].default_value = 1.; link(m, a, x.inputs[6]); link(m, b, x.inputs[7]); f and link(m, f, x.inputs[0]); return x.outputs[2]
    global OLD, NEW, SHINE; OLD, NEW, SHINE = node(m, 'Value'), node(m, 'Value'), node(m, 'Math', operation='MULTIPLY'); way = node(m, 'MapRange'); d = node(m, 'Math', operation='SUBTRACT'); link(m, NEW.outputs[0], d.inputs[0]); link(m, tex('way.png', True), d.inputs[1]); way.inputs[2].default_value = .09; link(m, d.outputs[0], way.inputs[0]); new = tex('new.png'); link(m, times(times(times(i.outputs[0], tex('base.png')), tex('old.png'), OLD.outputs[0]), new, way.outputs[0]), p.inputs['Base Color'])
    inv, lum = node(m, 'Invert'), node(m, 'RGBToBW'); link(m, new, lum.inputs[0]); link(m, lum.outputs[0], inv.inputs[1]); a = node(m, 'Math', operation='MULTIPLY'); link(m, inv.outputs[0], a.inputs[0]); link(m, way.outputs[0], a.inputs[1]); link(m, a.outputs[0], SHINE.inputs[0]); link(m, SHINE.outputs[0], p.inputs['Coat Weight']); p.inputs['Coat Roughness'].default_value = .06; bump(m, tex('grain.png', True), .012, .75); part(''); plate('paper', [[((124.6 + q) * math.cos(t), (124.6 + q) * math.sin(t)) for t, q in zip(u, e)]], -1.5, 3.4, m, .5)
    global BEAD; BEAD = mat('bead', '#ffffff', .12, 0., Coat_Weight=1., Coat_Roughness=.01); part('bead'); ball('bead', (0, 130, 1.), 5.6, BEAD, (1.25, 1, .85)); studio(.9, 15, (1, .965, .92), 42)


def pose(n):
    a = n.second; k = a / 45; i = int(k) % 8; c = [mix(p, q, ease((k - int(k) - .25) * 2)) for p, q in zip(hexc(PANS[i][3]), hexc(PANS[(i + 1) % 8][3]))]; psh(BEAD).inputs['Base Color'].default_value = (*c[:3], 1); move('bead', a=a)
    for j, (*_, b, c_) in enumerate(PANS): w = late(n, .16) if n.i is not None else n.w; s = 15 * w * math.cos(math.radians(b)); r = 6.5 * w * math.sin(math.radians(b)); X, Y, _ = at(b, r); move(f'pool{j}', a=math.degrees(s / 204), x=X, y=Y)
    OLD.outputs[0].default_value = 1. if n.i is None else 1 - .985 * ease((n.new + .55) / .6); NEW.outputs[0].default_value = 0. if n.i is None or n.new < -.05 else 1.1 * min(1., (n.new + .05) / .8) ** .8 + .02; SHINE.inputs[1].default_value = 0. if n.i is None else 1.6 * (1 - ease((n.new - 1.6) / 1.4))
