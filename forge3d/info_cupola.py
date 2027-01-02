"""CUPOLA: the round window room of a space station. One great pane, six panes round it, a white frame with bolts, and the true earth behind: India, the Himalaya, a monsoon sky, the thin blue line of the air.
The time and the facts are light on the glass. A small lamp walks round the frame: the seconds."""
exec(open(os.path.join(HERE, 'info_b3kit.py'), encoding='utf8').read(), globals())
LEAN, SWING, GLOW, EXP = 5.5, 30., .22, 0.
WHITE, TRIM, INK, LAMP = [('#f0f1f0', '#dcdfe1', '#ffffff', '#ff8a14'), ('#cfd3d8', '#aeb4bc', '#fff6e6', '#ff8a3a'), ('#d8cdb8', '#b7a98f', '#ffffff', '#ff5a3c'), ('#3a4252', '#59647a', '#ffffff', '#6fe0ff')][look]
R0, RIN, RA, RB = 149., 164., 165.5, 228.
R, C = 886., (0., -650., -1500.); A0, B0_, TILT = 66., -27., 14.
FACTS = [(0, 'sun', '21°'), (60, 'battery', '78%'), (120, 'heart', '68'), (180, 'steps', '6,432'), (240, 'mail', '2'), (300, 'sunrise', '5:24')]

APART = dict(live=('facts', 'colon', 'd?old', 'd?new', 'l[0-9]*'), base=dict(clear=True, w=(0, -1, 1), lean=False), layers=dict(earth=dict(parts=('earth', 'stars'), wide=1.3), clouds=dict(parts=('clouds', 'air'), behind=('earth',), wide=1.3)))      # info_parts.py: for the watch

def globe(n, r, m, k=430):
    """a part of a ball with the map on it: longitude 12 .. 152, latitude -50 .. 75"""
    lo, la = np.meshgrid(np.linspace(12, 152, k), np.linspace(-50, 75, k)); a, b = np.radians(lo - A0), np.radians(la); x, y, z = np.cos(b) * np.sin(a), np.sin(b), np.cos(b) * np.cos(a); t = math.radians(B0_); y, z = y * math.cos(t) - z * math.sin(t), y * math.sin(t) + z * math.cos(t); t = math.radians(TILT); x, y = x * math.cos(t) - y * math.sin(t), x * math.sin(t) + y * math.cos(t)
    V = np.stack([x, y, z], -1).reshape(-1, 3) * r + np.array(C); i, j = np.meshgrid(np.arange(k - 1), np.arange(k - 1), indexing='ij'); F = np.stack([i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j], -1).reshape(-1, 4); o = mesh(n, V, F, m, 0); uv = np.stack([(lo - 12) / 140, (la + 50) / 125], -1).reshape(-1, 2); l = o.data.uv_layers.new(name='map'); q = np.zeros(len(o.data.loops), np.int32); o.data.loops.foreach_get('vertex_index', q); l.data.foreach_set('uv', uv[q].astype(np.float32).ravel()); return o


def facing(m):
    g, d = node(m, 'NewGeometry'), node(m, 'VectorMath', operation='DOT_PRODUCT'); link(m, g.outputs['Normal'], d.inputs[0]); link(m, g.outputs['Incoming'], d.inputs[1]); return d.outputs['Value']


def calc(m, op, a, b=0., c=0.):
    n = node(m, 'Math', operation=op, use_clamp=True)
    for i, v in enumerate((a, b, c)):
        if isinstance(v, (int, float)): n.inputs[i].default_value = v
        else: link(m, v, n.inputs[i])
    return n.outputs[0]


def bare(n): m = bpy.data.materials.new(n); m.use_nodes = True; m.node_tree.nodes.remove(m.node_tree.nodes['Principled BSDF']); return m, next(q for q in m.node_tree.nodes if q.bl_idname == 'ShaderNodeOutputMaterial').inputs[0]


def outside():
    part('earth'); m, o = bare('earth'); i, e, x = image(m, 'earth.png', uv=True), node(m, 'Emission'), node(m, 'MixRGB'); f = calc(m, 'POWER', calc(m, 'SUBTRACT', 1., facing(m)), 3.2); link(m, calc(m, 'MULTIPLY', f, (.85, .5)[look % 2]), x.inputs[0]); link(m, i.outputs[0], x.inputs[1]); x.inputs[2].default_value = hexc(('#6fb0f2', '#2b5fae')[look % 2]); link(m, x.outputs[0], e.inputs[0]); e.inputs[1].default_value = 1.36; link(m, e.outputs[0], o); globe('land', R, m)
    part('clouds'); m, o = bare('clouds'); i, e, t, x = image(m, 'clouds.png', uv=True), node(m, 'Emission'), node(m, 'BsdfTransparent'), node(m, 'MixShader'); link(m, i.outputs[0], e.inputs[0]); e.inputs[1].default_value = 1.35; q = calc(m, 'MULTIPLY', i.outputs[1], calc(m, 'SUBTRACT', 1., calc(m, 'MULTIPLY', calc(m, 'POWER', calc(m, 'SUBTRACT', 1., facing(m)), 3.), .7))); link(m, q, x.inputs[0]); link(m, t.outputs[0], x.inputs[1]); link(m, e.outputs[0], x.inputs[2]); link(m, x.outputs[0], o); globe('cloud', R * 1.0035, m)
    part('air'); k = 1.024; edge = math.sqrt(1 - 1 / k ** 2); m, o = bare('air'); c = calc(m, 'DIVIDE', facing(m), edge); a = calc(m, 'POWER', c, 2.3); e, t, x, w = node(m, 'Emission'), node(m, 'BsdfTransparent'), node(m, 'MixShader'), node(m, 'ValToRGB'); g = w.color_ramp.elements; g[0].position, g[1].position, g[0].color, g[1].color = .15, 1., hexc('#0b3aa8'), hexc(('#cfeaff', '#8fd0ff')[look % 2]); q = w.color_ramp.elements.new(.62); q.color = hexc('#3f97f5'); link(m, c, w.inputs[0]); link(m, w.outputs[0], e.inputs[0]); e.inputs[1].default_value = 1.25
    inner = node(m, 'MapRange'); inner.inputs[1].default_value, inner.inputs[2].default_value, inner.inputs[3].default_value, inner.inputs[4].default_value = edge, edge + .22, 1., 0.; link(m, facing(m), inner.inputs[0]); link(m, calc(m, 'MULTIPLY', a, calc(m, 'POWER', inner.outputs[0], 2.2)), x.inputs[0]); link(m, t.outputs[0], x.inputs[1]); link(m, e.outputs[0], x.inputs[2]); link(m, x.outputs[0], o); globe('air', R * k, m, 520)
    part('stars'); m, o = bare('stars'); i, e = image(m, 'stars.png', 1700), node(m, 'Emission'); link(m, i.outputs[0], e.inputs[0]); link(m, e.outputs[0], o); plate('stars', [disc(1300)], -2620, 2, m, .1)


def words(p, m, z=-9.):
    """the time and the facts: light on the glass"""
    part(p)


def build():
    global INKM, OLD, NEW, COLON, LAMPS; outside(); part('frame')
    white = grain(gloss('white', WHITE, .35), 90, .05, .003); trim = grain(gloss('trim', TRIM, .3), 90, .05, .003); steel = brushed('steel', (.78, .79, .81), .24, fine=.6); rub = matte('rubber', '#15171b', .55); ink = matte('ink', '#3c4148', .6)
    plate('body', [disc(330), disc(R0, n=360)] + [cell(a, 30, RA, RB, 19, 9) for a in range(0, 360, 60)], -62, 62, white, 2.2, 4)
    lathe('eye', [(R0 - .1, -20), (R0 - .1, 5.2), (R0 + 1.6, 7.6), (R0 + 4, 8.4), (R0 + 5.2, 7.4), (RIN - 5.2, 7.4), (RIN - 4, 8.4), (RIN - 2, 7.6), (RIN - .4, 5), (RIN - .2, -.5)], trim, 360, 40)
    lathe('gum', [(R0 - 2.8, -24), (R0 - 2.8, -13), (R0 - 1.6, -11.6), (R0 + .3, -11.4)], rub, 360, 0)
    for a in range(0, 360, 60):
        plate('gum', [cell(a, 30, RA, RB, 19, 9), cell(a, 30, RA + 2.4, RB - 2.4, 23.8, 7.4)], -24, 12, rub, .9); plate('trim', [cell(a, 30, RA - 1.2, RB + 5, 11., 12), cell(a, 30, RA + .1, RB - .1, 19.2, 9)], -.5, 4.6, trim, 1.3, 3)
        for q in (172.5, 221.5): bolt(*at(a + 30, q)[:2], 0, 3.5, steel, a * 1.7 + q)
    for a in range(0, 360, 15): bolt(*at(a + 7.5, 236.3)[:2], 0, 2.2, steel, a * 3)
    lathe('rim', [(231.5, -1), (231.5, .6), (232.6, 1.6), (240, 1.8), (242, 6), (330, 8)], white, 360, 40)
    part('tape'); x, y = at(210, 197)[:2]; tp = grain(matte('tape', '#fff0bf', .7, .3), 60, .15); plate('tape', [shift([(-24, -6.6), (-22.6, -3.6), (-24, -1.2), (-22.8, 1.6), (-24, 6.6), (24, 6.6), (22.8, 3), (24, .4), (22.6, -2.8), (24, -6.6)], x, y, -57)], .1, .5, tp, .1)
    text('home', *shift([(-3.5, 0)], x, y, -57)[0], .85, 14.5, matte('pen', '#20304f', .5), 'handwriting_700', .05, 0).rotation_euler[2] = math.radians(57)
    part('glass'); g = pane('pane', '#cfd9e2', .8); plate('g0', [disc(R0 - 1, n=180)], -17, 2, g, .2)
    for a in range(0, 360, 60): plate('g', [cell(a, 30, RA + 1, RB - 1, 21, 8)], -17, 2, pane('pane2', '#b9c6d2', .8) if a == 0 else bpy.data.materials['pane2'], .2)
    INKM = beam('ink', INK, 1.5); soft = beam('soft', INK, 1.25); OLD, NEW, COLON = beam('old', INK, 1.5), beam('new', INK, 1.5), beam('colon', INK, 1.5); z = -9.
    for i, x in enumerate((-90.5, -35., 35., 90.5)):
        for v in ('old', 'new') if i == 3 else ('old',): part(f'd{i}{v}'); text(('1008', '1009')[v == 'new'][i], x, 2, z, 133, (INKM if i < 3 else OLD if v == 'old' else NEW), 'barlow_condensed_semibold', .2, 0)
    part('colon'); [plate('c', [disc(6.2, 0, 2 + q, 48)], z, .5, COLON, .1) for q in (-20, 20)]
    part('facts'); sign('event', -56, 82, z, 20, soft, .4, .05); text('Lunch 12:30', 10.5, 82, z, 25, soft, 'barlowsemicondensed_600', .15, 0); text('WED 17 JUN', 0, -78, z, 29, soft, 'barlowsemicondensed_600', .15, 0)
    for a, s, t in FACTS: x, y = at(a, 197)[:2]; sign(s, x, y + 14.5, z, 21, soft, .4, .05); text(t, x, y - 10.5, z, 29, soft, 'barlowsemicondensed_600', .15, 0)
    part('dots'); dark = gloss('dark', '#22252b', .1); [ball('dot', (*at(i * 6, 156.5)[:2], 7.3), 1.9 if i % 5 else 2.5, dark, (1, 1, .5), seg=16) for i in range(60)]; LAMPS = []
    for i in range(60): part(f'l{i}'); m = beam(f'l{i}', LAMP, 1.35); LAMPS.append(m); ball('dot', (*at(i * 6, 156.5)[:2], 7.5), 2.2 if i % 5 else 2.8, m, (1, 1, .55), seg=16)
    k = (1., .78, 1., 1.5)[look]; sky('#1a2536', '#c9d2dc', .55 * k); lamp(312, 46, (5, 5), 10.5 * k, (1, .97, .92), see='matt'); lamp(100, 40, (6, 4), 2.6 * k, (.75, .87, 1), see='matt'); lamp(320, 50, (4, 2), 3. * k, see='shine'); lamp(70, 40, (4, 1), 2.5 * k, (.8, .9, 1), see='shine'); lamp(200, 34, (5, 1), 1.4 * k, (.8, .9, 1), see='shine')
    lamp(180, -62, (4.4, 4.4), 3.2 * k, (.42, .68, 1), dist=3.6)                         # the light of the earth on the inner sides of the frame


def bolt(x, y, z, r, m, a=0.):
    n = 36; hx = lambda q: [(x + q * math.cos(t), y + q * math.sin(t)) for t in np.linspace(0, 2 * np.pi, n, endpoint=False)]; loft('bolt', [(hx(r), z), (hx(r), z + 1.6), (hx(r * .86), z + 2.3)], m, 0., 2, 30); plate('hex', [[(x + r * .48 * math.cos(t), y + r * .48 * math.sin(t)) for t in np.radians(np.arange(6) * 60 + a)]], z + 2.25, .12, matte('hole', '#17181b') if 'hole' not in bpy.data.materials else bpy.data.materials['hole'], .02)


def pose(n):
    q = (n.t - 57) * .19; w = 1.4 * n.w
    for p, k in (('earth', 1.), ('clouds', 1.12)): move(p, tip=q * k - w * 0, toward=228, about=C)
    k = n.new; out_, in_ = 1 - ease((k + .12) / .3), ease((k - .06) / .5); fade(OLD, out_); fade(NEW, in_); move('d3old', k=1 - .10 * (1 - out_), about=(90.5, 2, -9), show=out_ > 0); move('d3new', k=1 + .16 * (1 - in_), about=(90.5, 2, -9), show=in_ > 0)
    fade(COLON, .35 + .65 * (1 - ease((n.f - .5) / .15)) * ease(n.f / .1 + .3))
    for i in range(60):
        d = (n.tick - i) % 60; v = 1. if d == 0 else .38 if d == 1 else .14 if d == 2 else 0.
        if 0 <= k < 1.4: v = max(v, math.exp(-((k * 60 / .95 - i) / 5.) ** 2))
        fade(LAMPS[i], v); move(f'l{i}', show=v > .01)
