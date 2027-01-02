"""EIGHT STONES: eight polished slabs of real stone, laid edge to edge with thin gold between them, like a poster of 1960. Each stone carries one number. A gold ball runs round the edge: the seconds. When the wrist turns, one stone after the other answers the light in its own way."""
exec(open(os.path.join(HERE, 'info_b3kit.py'), encoding='utf8').read(), globals())
LEAN, SWING, GLOW, EXP = 5., 34., .06, .34
GOLDC, CR, BK = [((1., .765, .40), '#fff3da', '#14100c'), ((.95, .94, .92), '#ffffff', '#101216'), ((1., .70, .54), '#fff0e6', '#1a0f0c'), ((1., .78, .46), '#fff3da', '#14100c')][look]
WHEN = dict(mal=-.95, ros=-.72, ony=-.5, lap=-.25, tig=0., mar=.25, car=.62, tur=.9, mal2=.95); KN = {}; V = {}


def mth(m, op, a, b=None, c=None):
    n = node(m, 'Math', operation=op)
    for i, q in enumerate((a, b, c)):
        if q is None: continue
        if isinstance(q, (int, float)): n.inputs[i].default_value = q
        else: link(m, q, n.inputs[i])
    return n.outputs[0]


def value(m, k, v): n = node(m, 'Value'); n.outputs[0].default_value = v; V[k] = n; return n.outputs[0]
def bell(m, a, at_, w): q = mth(m, 'DIVIDE', mth(m, 'SUBTRACT', a, at_), w); return mth(m, 'EXPONENT', mth(m, 'MULTIPLY', mth(m, 'MULTIPLY', q, q), -1.))


def slab(n):
    """one stone: its picture under deep polish; `k` = how awake it is, then its second picture shines from inside"""
    m = mat(n, '#ffffff', .30, 0., Coat_Weight=1., Coat_Roughness=.012, Coat_IOR=1.62, IOR=1.5); a, b = photo(m, 'stones_a.png'), photo(m, 'stones_b.png'); p = psh(m); link(m, a.outputs[0], p.inputs['Base Color']); link(m, b.outputs[0], p.inputs['Emission Color']); k = value(m, n, .06)
    if n in ('tig', 'lap'):
        s = node(m, 'SeparateColor'); link(m, photo(m, 'stones_fx.png', True).outputs[0], s.inputs[0]); w = value(m, n + 'w', .5)
        if n == 'tig': k = mth(m, 'ADD', .04, mth(m, 'MULTIPLY', bell(m, s.outputs[2], w, .15), k))
        else: k = mth(m, 'ADD', .05, mth(m, 'MULTIPLY', s.outputs[0], mth(m, 'ADD', .25, mth(m, 'MULTIPLY', bell(m, s.outputs[1], w, .16), 5.)))); link(m, s.outputs[0], p.inputs['Metallic'])
    link(m, k, p.inputs['Emission Strength']); return m


def words(x, y, t, size, dark=False, font='jost_600', al='CENTER'):
    text(t, x, y, .2, size, AU, font, .7, .55, .55, 6, al); text(t, x, y, 1.75, size, INKM if dark else CREAM, font, .12, .06, -.12, 6, al)


def icon(s, x, y, size, dark=False): sign(s, x, y, -.4, size * 1.05, AU, 2., .5); sign(s, x, y, 1.45, size * .97, INKM if dark else CREAM, .5, .1)


def build():
    global AU, CREAM, INKM
    AU = metal('gold', GOLDC, .13); CASE = metal('case', GOLDC, .10); CREAM = mat('cream', '#cbbf9f', .4, 0., Coat_Weight=.6); psh(CREAM).inputs['Emission Color'].default_value = hexc(CR); psh(CREAM).inputs['Emission Strength'].default_value = .52; INKM = mat('ink', BK, .6, 0.); psh(INKM).inputs['Specular IOR Level'].default_value = .25
    S = json.load(open(os.path.join(prep, 'shapes.json'))); line = metal('line', GOLDC, .16); p = psh(line); p.inputs['Emission Color'].default_value = hexc('#fff0c4'); c, l = node(line, 'TexCoord'), node(line, 'VectorMath', operation='LENGTH'); link(line, c.outputs['Object'], l.inputs[0]); link(line, mth(line, 'MULTIPLY', bell(line, l.outputs['Value'], value(line, 'run', -1.), .20), value(line, 'runk', 0.)), p.inputs['Emission Strength'])
    part('dial'); plate('lines', [disc(216, n=300)], -9, 8.3, line, .1)
    for n, s in S.items():
        m = slab(n)
        for q in s: plate(n, [q], -7, 6.6, m, .9, 4)
    part('ring'); en = mat('enamel', '#f4ead2', .3, 0., Coat_Weight=1., Coat_Roughness=.03); lathe('track', [(215.6, -4), (215.6, 1.2), (216.4, 2.), (229.4, 2.), (230, 1.4), (230, -4)], en, 360, 30); lathe('lip', [(213.6, -3), (213.6, 2.2), (214.3, 3.), (215.3, 3.), (216, 2.2), (216, -3)], AU, 360, 30)
    lathe('case', [(229, -2), (229, 3.4), (229.8, 4.8), (230.8, 5.2), (231.8, 4.8), (232.4, 3.8)] + [(236.2 + 3.9 * math.sin(t), 2.2 + 4.4 * math.cos(t)) for t in np.linspace(-1.35, 1.5, 22)] + [(240.5, -12)], CASE, 360, 38)
    for i in range(60): plate('min', [shift(rr(*((2.6, 9) if i % 5 == 0 else (1.3, 6.2)), .3, 0, 222.6 + (0 if i % 5 == 0 else 1.4)), 0, 0, i * 6)], 1.9, .35, INKM, .05)
    for i in range(12):
        for dx in ((-4.6, 4.6) if i == 0 else (0,)): q = lambda w, L: [shift([p], 0, 0, i * 30)[0] for p in rr(w, L, .5, dx * 1.25, 197.5)]; loft('bar', [(q(9., 24), -1), (q(9., 24), 2.4), (q(6.4, 21.4), 4.6)], AU, 0., 1, 1); plate('barin', [q(5.4, 20.4)], 4.2, .9, CREAM, .2)
    part('facts'); T = words
    icon('sun', -36, 148, 34, True); T(20, 148, '21°', 39, True); icon('steps', -139, 88, 33); T(-139, 46, '6,432', 38); icon('mail', -56, 73, 19); T(-36, 73, '2', 31); icon('heart', 96, 36, 32); T(143, 36, '68', 39); icon('battery', 76, -64, 33, True); T(136, -64, '78%', 39, True); T(-137, -36, 'WED', 27, True); T(-141, -68, '17', 39, True); T(-42, -87, 'Lunch', 27); T(-42, -119, '12:30', 38); icon('drop', -72, -170, 31); T(-20, -169, '10%', 38)

    def hd(p, L, w0, w1, z, tail):
        part(p); O = lambda d: [(-w0 + d, -tail + d), (-w1 + d, L - 15), (0, L - d * 1.5), (w1 - d, L - 15), (w0 - d, -tail + d)]; loft('hand', [(O(0), z), (O(0), z + 1.8), (O(2.5), z + 4.4)], AU, 0., 1, 1); a, b = 22, L - 17; q = lambda y: mix(w0, w1, (y + tail) / (L - 15 + tail)) - 4.3; plate('lume', [[(-q(a), a), (-q(b), b), (0, b + 6.5), (q(b), b), (q(a), a)]], z + 3.6, 1.3, CREAM, .2)
    hd('hour', 112, 7., 10.6, 8, 26); hd('min', 184, 6., 8.6, 15, 30); part('hub'); lathe('hub', [(13, 14), (13, 21), (11.8, 22.4), (7.6, 22.8), (7., 24), (5.8, 24.8), (0, 25)], AU, 96, 30)
    part('sec'); ball('ball', (0, 222.8, 9.), 7.2, AU, seg=48)
    sky('#141210', '#c4bba8', .8); lamp(316, 44, (2.4, 2.4), 27., (1, .965, .90), see='matt'); lamp(150, 60, (9, 8), 2.1, (.90, .95, 1), see='matt')
    for az, el, w, h, k, c in ((318, 56, 8, .9, 12, (1, .97, .9)), (322, 68, 5, 1.1, 3.4, (1, .95, .86)), (140, 48, 8, .5, 9, (1, .93, .8)), (60, 34, 5, .9, 6, (1, .95, .86)), (236, 30, 5, .9, 6, (1, .9, .74)), (10, 26, 5, 1., 6, (1, .97, .92)), (190, 62, 4, .5, 7, (.9, .95, 1))): lamp(az, el, (w, h), k, c, see='shine')
    # a tall window, far away: four panes lie as a faint shine in the polish
    for dx in (-.42, .42):
        for dy in (-.55, .55): d = bpy.data.lights.new('win', 'AREA'); d.shape, d.size, d.size_y, d.energy, d.color = 'RECTANGLE', .74, 1., 1.25 * math.pi * .74, (1, .98, .95); o = bpy.data.objects.new('win', d); col.objects.link(o); o.location = (-1.35 + dx, 1.5 + dy, 10.5); o.visible_diffuse = o.visible_camera = False


def pose(n):
    b = n.i is None; set_ = lambda k, v: setattr(V[k].outputs[0], 'default_value', v)
    sa = n.tick * 6 + 6 * ease(n.f / .3) - 6 if not b else n.second; mi = math.floor(n.minute / 6 + 1e-6) * 6; step = 6 * (ease(n.new / .35) + .10 * spring(n.new - .3, 3., 6.)) - 6 if n.new >= 0 else 0.
    move('hour', n.hour); move('min', n.minute + (0 if b else (-(n.minute - 48) if n.new < 0 else 54 - n.minute + step))); move('sec', sa)
    for k, w0 in WHEN.items():
        a = math.exp(-((n.w - w0) / .30) ** 2) * min(1., abs(n.w) * 4); base = dict(mal=.10, mal2=.10, mar=.06, car=.16, tur=.05, ros=.08, ony=.02).get(k, 0.); gain = dict(mal=.75, mal2=.75, mar=.30, car=.95, tur=.50, ros=.55, ony=.9).get(k, 0.)
        if k == 'tig': set_('tig', .72 + .45 * abs(n.w)); set_('tigw', .40 + .42 * n.w + .02 * math.sin(n.t * 1.3))
        elif k == 'lap': set_('lap', .05); set_('lapw', .55 + .5 * n.w + .04 * math.sin(n.t * 2.))
        else: set_(k, base + gain * a)
    q = n.new - .05; set_('run', q * 2.6 if 0 < q < 1.2 else -1.); set_('runk', 5. * (1 - ease((q - .5) / .5)) if 0 < q < 1.2 else 0.)
