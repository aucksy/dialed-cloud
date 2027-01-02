"""THE COLLECTOR: a green wall full of small oil paintings in gold frames. The big painting is the time, each small one shows a fact and its brass plate has the number. The candle flickers, the owl looks at you, and all pictures swing a little on their wires."""
PARTS = 'APART' in globals()                                                          # taken apart for the watch (info_parts.py)
LEAN, SWING, GLOW, EXP = 8., 34., .35, .55
WALL = ['#164434', '#5a1a24', '#d9cdb6', '#1d2f4a'][look]
PICS = [('sun', 'sun', '21°', -92, 150), ('lunch', 'event', '12:30', 0, 150), ('rain', 'drop', '10%', 92, 150), ('heart', 'heart', '68', -180, 19), ('owl', 'globe', '0:38', 180, 19), ('road', 'steps', '6432', -92, -124), ('mail', 'mail', '2', 0, -124), ('candle', 'battery', '78', 92, -124)]
W, H = 62, 52
_alone = lambda p, behind: dict(parts=(p,), behind=(behind,))
APART = dict(live=('words', 'pupil*', 'spark*', 'lid*'), base=dict(w=(0, -1, 1), lean=False),
             layers={'big': dict(parts=('big', 'oile'), shade=True), 'date': dict(parts=('date',), also=True), 'flame': dict(parts=('flame',)), **{f'p_{n}': dict(parts=(f'p_{n}',), shade=True) for n, *_ in PICS},
                     **{f'wax{k}': _alone(f'wax{k}', 'p_candle') for k in range(4)}, **{f'oil{d}': _alone(f'oil{d}', 'big') for d in '0123456789d'}})      # wax = the candle at four heights, oil = the big painting with one figure at the third place (e = none, d = the two dots)
WIDE = dict(sun=68, lunch=82, rain=74, heart=62, owl=80, road=84, mail=60, candle=62)      # plates that hold every number


def oil(n, w, h, x, y, second=None):
    """a painting: colour and the height of the paint; `second` = its next state, which comes stroke by stroke with the value ORDER"""
    m = mat(n, '#ffffff', .42, 0., Coat_Weight=.35, Coat_Roughness=.2); i = picture(m, n + '.png', w, h, x, y); vec = i.inputs[0].links[0].from_socket
    def tex(f): t = node(m, 'TexImage', extension='EXTEND', interpolation='Cubic'); t.image = bpy.data.images.load(os.path.abspath(os.path.join(prep, f)), check_existing=True); link(m, vec, t.inputs[0]); return t
    hh = tex(n + '_h.png'); hh.image.colorspace_settings.name = 'Non-Color'; hout = hh.outputs[0]
    if second:
        global ORDER; j, k, o = tex(second + '.png'), tex(second + '_h.png'), tex('order.png'); k.image.colorspace_settings.name = o.image.colorspace_settings.name = 'Non-Color'; o.interpolation = 'Closest'; a, b, c, ORDER = node(m, 'Math', operation='GREATER_THAN'), node(m, 'Math', operation='LESS_THAN'), node(m, 'Math', operation='MULTIPLY'), node(m, 'Value'); a.inputs[1].default_value = .002; link(m, o.outputs[0], a.inputs[0]); link(m, o.outputs[0], b.inputs[0]); link(m, ORDER.outputs[0], b.inputs[1]); link(m, a.outputs[0], c.inputs[0]); link(m, b.outputs[0], c.inputs[1])
        x1, x2 = node(m, 'Mix', data_type='RGBA'), node(m, 'Mix', data_type='RGBA')
        for x_, p, q in ((x1, i, j), (x2, hh, k)): link(m, c.outputs[0], x_.inputs[0]); link(m, p.outputs[0], x_.inputs[6]); link(m, q.outputs[0], x_.inputs[7])
        link(m, x1.outputs[2], psh(m).inputs['Base Color']); hout = x2.outputs[2]
    bump(m, hout, .02, .8); return m


def frame(x, y, w, h, t, m, m2, z=0., tall=1.):
    """a carved frame: a moulding with true corners, a row of pearls inside, small leaves at the corners and in the middle of each side"""
    P = [(0, 1), (0, 4), (.10, 5), (.22, 4.2), (.30, 4.2), (.36, 6), (.55, 9), (.72, 10), (.86, 9), (.92, 7), (1, 6), (1, 0)]; V = np.array([[(x + sx * (w / 2 + d * t), y + sy * (h / 2 + d * t), z + e * tall) for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1))] for d, e in P]); i, j = np.meshgrid(np.arange(len(P) - 1), np.arange(4), indexing='ij'); j2 = (j + 1) % 4; mesh('frame', V.reshape(-1, 3), np.stack([i * 4 + j, (i + 1) * 4 + j, (i + 1) * 4 + j2, i * 4 + j2], -1).reshape(-1, 4), m, 28)
    a, b = w / 2 + .26 * t, h / 2 + .26 * t; s = t * .17; q = []
    for u, v, L in (((-a, b), (a, b), 2 * a), ((a, b), (a, -b), 2 * b), ((a, -b), (-a, -b), 2 * a), ((-a, -b), (-a, b), 2 * b)): k = round(L / (2.3 * s)); q += [(x + mix(u[0], v[0], r), y + mix(u[1], v[1], r), z + 4.4 * tall, s, s, s) for r in np.arange(k) / k]
    c = .62 * t
    for sx in (-1, 1):
        for sy in (-1, 1):
            X, Y = x + sx * (w / 2 + c), y + sy * (h / 2 + c); q.append((X, Y, z + 9 * tall, .34 * t, .34 * t, .30 * t)); q += [(X - sx * d * t, Y, z + 9 * tall, .26 * t, .15 * t, .2 * t) for d in (.55, .95)] + [(X, Y - sy * d * t, z + 9 * tall, .15 * t, .26 * t, .2 * t) for d in (.55, .95)]
    for sx, sy in ((0, 1), (0, -1), (1, 0), (-1, 0)): X, Y = x + sx * (w / 2 + c), y + sy * (h / 2 + c); q.append((X, Y, z + 9.4 * tall, (.36 if sy else .22) * t, (.36 if sx else .22) * t, .3 * t)); q += [(X + d * t * abs(sy), Y + d * t * abs(sx), z + 9 * tall, (.22 if sy else .13) * t, (.22 if sx else .13) * t, .2 * t) for d in (-.55, .55)]
    g, e = np.meshgrid(np.linspace(0, 2 * np.pi, 10, endpoint=False), np.linspace(0, np.pi / 2 * 1.2, 5)); B = np.stack([np.sin(e) * np.cos(g), np.sin(e) * np.sin(g), np.cos(e)], -1).reshape(-1, 3); r, k = np.meshgrid(np.arange(4), np.arange(10), indexing='ij'); k2 = (k + 1) % 10; F = np.stack([r * 10 + k, (r + 1) * 10 + k, (r + 1) * 10 + k2, r * 10 + k2], -1).reshape(-1, 4); mesh('pearls', np.concatenate([B * o[3:] + o[:3] for o in q]), np.concatenate([F + 50 * n for n in range(len(q))]), m2, 0)


def build():
    wall = grain(matte('wall', WALL, .75, .5), 26, .22, .006); plate('wall', [disc(239)], -6, 6, wall, .4); gold = brushed('gold', (1., .73, .36), .3, False, .1); pale = metal('pale', (1., .80, .48), .24); old = metal('old', (.86, .56, .24), .34); brass = brushed('plate', (1., .80, .46), .3, False, .16); ink, wire = matte('ink', '#17110c', .5), metal('wire', (.75, .62, .4), .3)
    lathe('ring', [(229, 0), (229, 6), (230.5, 8), (232, 7), (233, 9), (236, 12), (239, 11), (240.5, 8), (241, 0), (241, -8)], gold, 360)
    part('big')
    if not PARTS: plate('time', [rr(232, 108, .5, 0, 6)], 1, 2, oil('time0', 232, 108, 0, 6, 'time1'), .1)
    for d in '0123456789de' if PARTS else '': part(f'oil{d}'); plate(f'oil{d}', [rr(232, 108, .5, 0, 6)], 1, 2, oil(f'fig{d}', 232, 108, 0, 6), .1)
    part('big'); frame(0, 6, 231, 107, 14, gold, pale, 0, 1.35)
    for k, (n, s, t, x, y) in enumerate(PICS):
        part(f'p_{n}')
        if PARTS and n == 'candle':
            for q in range(4): part(f'wax{q}'); plate(f'wax{q}', [rr(W, H, .5, x, y)], 1, 2, oil(f'candle{q}', W, H, x, y), .1)
            part(f'p_{n}')
        else: plate(n, [rr(W, H, .5, x, y)], 1, 2, oil(n, W, H, x, y), .1)
        frame(x, y, W - 1, H - 1, 8.5, (gold, old)[k % 2], pale); T = y + H / 2 + 8; tube('wire', [(x - 17, T - 2, 2), (x, T + 10, 1.5), (x + 17, T - 2, 2)], .5, wire, 8)
        if n == 'candle':
            part('flame'); X, Y = x, y + H * (.5 - .345); plate('flame', [[(X + 3.1 * math.sin(a) * (1 - .55 * max(0, math.cos(a))), Y + 1.5 + (6.8 if math.cos(a) > 0 else 3.2) * math.cos(a)) for a in np.linspace(0, 2 * math.pi, 40, endpoint=False)]], 3.4, .8, light('flame', '#ffb24a', 9.), .2)
        if n == 'owl':
            for i, u in enumerate((.36, .56)): part(f'pupil{i}'); X, Y = x + (u - .5) * W, y + .12 * H; plate('pupil', [disc(2.5, X, Y, 40)], 3.1, .5, gloss('pupil', '#08080a', .03), .2); part(f'spark{i}'); plate('spark', [disc(.65, X - .9, Y + 1., 16)], 3.7, .2, light('spark', '#ffffff', 1.4), .05); part(f'lid{i}'); plate('lid', [disc(5.3, X, Y - .1, 40)], 4., .4, matte('lid', '#8a5c37', .6), .1)
        part(''); ball('nail', (x, T + 10.5, 2.5), 1.7, pale); w = {1: 44, 2: 52, 3: 62, 4: 80, 5: 82}[len(t)] if not PARTS else WIDE[n]; Y = y - H / 2 - 21.5; plate('plate', [rr(w, 24, 3, x, Y)], 0, 3, brass, .9); L = {1: 13, 2: 26, 3: 34, 4: 50, 5: 52}[len(t)]; g = (19 + 4 + L) / 2; PARTS and part('words'); sign(s, x - g + 9.5, Y, 3, 19, ink, .3, .06); text(t, x + g - L / 2, Y - .3, 3.1, 25, ink, 'jost_600', .2, .06)
    part('date'); plate('date', [rr(132, 25, 3, 0, -66)], 14, 3, brass, .9); PARTS and part('words'); text('WED 17 JUN', 0, -66.3, 17.1, 21.5, ink, 'jost_600', .2, .06); part('date')
    for x in (-59, 59): ball('pin', (x, -66, 17), 1.6, pale)
    part(''); studio(.85, 15, (1, .93, .82), 48)


def pose(n):
    if PARTS: return
    w = lambda by: late(n, by) if n.i is not None else n.w
    for k, (p, s, t, x, y) in enumerate(PICS):
        a = -6.5 * w(.05 + .045 * ((k * 3) % 8)); q = 0. if n.i is None else 1.6 * spring(n.new - .1 - .05 * k, 1.4, 1.5); about = (x, y + H / 2 + 18); move(f'p_{p}', a=a + q, about=about)
        if p == 'candle': f = .5 + .5 * math.sin(n.t * 9.1) * math.sin(n.t * 5.3 + 1); move('flame', a=a + q, about=about, k=(1 - .10 * f, .92 + .2 * f, 1)); shine(bpy.data.materials['flame'], 7 + 5 * f)
        if p == 'owl':
            look_ = max(-1.7, min(1.7, -2.6 * n.w)) + (.9 * math.sin(n.t * 1.05) if n.i is not None and abs(n.w) < .02 else 0.); shut = n.i is not None and n.tick % 3 == 1 and .3 < n.f < .46
            for i in range(2): move(f'pupil{i}', a=a + q, about=about, x=look_); move(f'spark{i}', a=a + q, about=about, x=look_ * .8); move(f'lid{i}', a=a + q, about=about, show=shut)
    move('big', a=-1.5 * w(.1), about=(0, 90)); ORDER.outputs[0].default_value = 0. if n.i is None else 1.01 * min(1., max(0., (n.new + .15) / .95))
