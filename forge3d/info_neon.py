"""NEON ALLEY: a wall of neon signs in a narrow street, just after rain. The big sign is the time, in real glass tubes; ten smaller signs carry the facts; the wet ground shows all of them upside down."""
exec(open(os.path.join(HERE, 'info_b3kit.py'), encoding='utf8').read(), globals())
LEAN, SWING, GLOW, EXP = 7.5, 0., .5, 0.
PINK, AMBER, ICE, GREEN, WARM = [('#ff1f5a', '#ff8a1c', '#38b6ff', '#2fe07a', '#ffe2b8'), ('#ff3b1f', '#ffb52e', '#54e0d0', '#ff5fa8', '#ffe9c8'), ('#22e0c0', '#ff6a3a', '#7a9cff', '#ffd23a', '#e8fff8'), ('#b05cff', '#ff5f8a', '#3fd0ff', '#ffc23a', '#fff0e0')][look]
FY = -138.; RING = []


def neon(n, color, k=1., core=.72):
    """a glass tube with gas: a pale core, a coloured edge; level(m, 0..1) = how bright, m 'cut' = how far the light has run along the tube"""
    m = bpy.data.materials.new(n); m.use_nodes = True; p = psh(m); p.inputs['Base Color'].default_value = hexc('#59606c'); p.inputs['Roughness'].default_value = .12; g, d, w, r, l, a, b = node(m, 'NewGeometry'), node(m, 'VectorMath', operation='DOT_PRODUCT'), node(m, 'Math', operation='POWER'), node(m, 'MixRGB'), node(m, 'LightPath'), node(m, 'MixRGB'), node(m, 'Math', operation='MULTIPLY')
    link(m, g.outputs['Normal'], d.inputs[0]); link(m, g.outputs['Incoming'], d.inputs[1]); link(m, d.outputs['Value'], w.inputs[0]); w.inputs[1].default_value = 3.; c = np.array(hexc(color)); s = node(m, 'Math', operation='MULTIPLY'); s.inputs[1].default_value = core; link(m, w.outputs[0], s.inputs[0]); link(m, s.outputs[0], r.inputs[0]); r.inputs[1].default_value = tuple(c); r.inputs[2].default_value = (1.5, 1.5, 1.5, 1) if core > .9 else tuple(np.append((c[:3] * .35 + .75) * 1.25, 1))
    link(m, l.outputs['Is Camera Ray'], a.inputs[0]); a.inputs[1].default_value = tuple(np.append(c[:3] * 3.4, 1)); link(m, r.outputs[0], a.inputs[2]); link(m, a.outputs[0], p.inputs['Emission Color'])
    u, uv, f, v = node(m, 'TexCoord'), node(m, 'SeparateXYZ'), node(m, 'Math', operation='LESS_THAN'), node(m, 'Value'); v.name = 'level'; v.outputs[0].default_value = k; link(m, u.outputs['UV'], uv.inputs[0]); link(m, uv.outputs[0], f.inputs[0]); f.name = 'cut'; f.inputs[1].default_value = 2.; link(m, f.outputs[0], b.inputs[0]); link(m, v.outputs[0], b.inputs[1]); link(m, b.outputs[0], p.inputs['Emission Strength']); return m


def level(m, k): m.node_tree.nodes['level'].outputs[0].default_value = k
def smooth(P, n=90):
    P = np.array(P, float); t = np.r_[0, np.cumsum(np.hypot(*np.diff(P[:, :2], axis=0).T))]; q = np.linspace(0, t[-1], n); return np.stack([np.interp(q, t, P[:, i]) for i in range(P.shape[1])], -1)


def glass(P, r, m, z=0., close=False, clips=()):
    P = np.array(P, float); P = np.column_stack([P[:, :2], np.full(len(P), z) if P.shape[1] < 3 else P[:, 2] + z]); o = tube('tube', P, r, m, 12, close); k = len(P); u = np.repeat(np.linspace(0, 1, k), 12); q = np.zeros(len(o.data.loops), np.int32); o.data.loops.foreach_get('vertex_index', q); uv = np.zeros((len(q), 2), np.float32); uv[:, 0] = u[q % (k * 12)]; o.data.uv_layers.new(name='map').data.foreach_set('uv', uv.ravel())
    if not close: [ball('end', P[i], r * 1.04, ENDM, seg=12) for i in (0, -1)]
    for i in clips: p = P[int(i * (k - 1))]; tube('clip', [(p[0], p[1], p[2] - r - 6), (p[0], p[1], p[2] - r + .4)], 1.1, CLIP, 8)
    return o


def arc(cx, cy, rx, ry, a0, a1, n=60): t = np.radians(np.linspace(a0, a1, n)); return np.stack([cx + rx * np.sin(t), cy + ry * np.cos(t)], -1)
def figure(c):
    if c == '1': return smooth([(-15, 24), (3, 47), (3, -47)])
    if c == '0': t = np.linspace(.04, 2 * np.pi - .04, 100); e = 2 / 2.7; return np.stack([23 * np.sign(np.sin(t)) * np.abs(np.sin(t)) ** e, 47 * np.sign(np.cos(t)) * np.abs(np.cos(t)) ** e], -1)
    if c == '8': return smooth(np.concatenate([arc(0, 24, 19.5, 23, 184, 536, 70), arc(0, -23, 23.5, 24, 4, 356, 70)]), 150)
    return smooth(np.concatenate([arc(0, 20, 23, 27, 96, 450, 80), [(22.6, 8), (20, -10), (14, -28), (4, -47)]]), 130)


def board(P, z, edge, h=7., deep=None):
    """the black box of a sign with a thin coloured metal edge and two arms back to the wall"""
    c = (np.array(P).max(0) + np.array(P).min(0)) / 2; plate('box', [P], z - h, h, BLACK, 1., 3); q = [tuple(c + (np.array(p) - c) * .955) for p in P]; plate('edge', [P, q], z - .4, 2.2, edge, .7, 2)
    for s in (-.45, .45): tube('arm', [(c[0] + s * 40, c[1], -34), (c[0] + s * 40, c[1], z - h + 1)], 2., CLIP, 8)


def lit(t, x, y, z, size, m, font='jost_600', align='CENTER'): return text(t, x, y, z, size, m, font, .4, .18, 0, 4, align)


def build():
    global BLACK, CLIP, ENDM, DIG, OLD, NEW, COLON, BULB, HEART, LEGA, LEGB, BAT, STEAM, TIMEK, BUZZ
    BLACK = mat('black', '#0c0e14', .38, 0., Coat_Weight=.4, Coat_Roughness=.2); CLIP = metal('clip', (.35, .37, .42), .4); ENDM = matte('end', '#0d0d10', .5); br = mat('brick', '#26304e', .55, 0., Coat_Weight=.35, Coat_Roughness=.35); picture(br, 'brick.png', 640); bump(br, image(br, 'brick_h.png', 640, data=True).outputs[0], .03, .9)
    ed = {k: mat('e' + k, c, .35, .7) for k, c in (('p', PINK), ('a', AMBER), ('i', ICE), ('g', GREEN), ('s', '#8a93a6'))}; pk, am, ic, gr, wm = neon('pink', PINK), neon('amber', AMBER), neon('ice', ICE), neon('green', GREEN), neon('warm', WARM, .95, .9); word = neon('word', '#ffeeda', .8, .95)
    part('wall'); plate('wall', [rr(900, 640, 2, 0, 170)], -46, 6, br, .2)
    pipe = metal('pipe', (.16, .19, .26), .38); tube('pipe', [(-150, 330, -30), (-150, FY - 20, -30)], 6, pipe, 16); [lathe('ringp', [(6, -30), (8.5, -30), (8.5, -26), (6, -26)], pipe, 24, xy=(-150, y)) for y in ()]
    for P in ([(-240, 118, -36), (-150, 112, -22), (-60, 121, -36), (60, 112, -36), (240, 126, -36)], [(150, 330, -36), (146, 118, -36), (150, 40, -36), (140, -60, -36)]): q = smooth(P, 60); q[:, 1] += 2 * np.sin(np.arange(60) * .4); tube('cable', q, 1.8, ENDM, 8)
    # the wet ground: it rises a little to the wall, so the signs lie in it upside down
    part('ground'); g = mat('wet', '#a4b6da', .1, .85); t, q, r, c = node(g, 'TexNoise'), node(g, 'Mapping'), node(g, 'MapRange'), node(g, 'TexCoord'); q.inputs['Scale'].default_value = (.5, 1., 1.); link(g, c.outputs['Object'], q.inputs[0]); link(g, q.outputs[0], t.inputs['Vector']); t.inputs['Scale'].default_value, t.inputs['Detail'].default_value = 1.6, 3.; r.inputs[1].default_value, r.inputs[2].default_value, r.inputs[3].default_value, r.inputs[4].default_value = .42, .62, .05, .20; link(g, t.outputs[0], r.inputs[0]); link(g, r.outputs[0], psh(g).inputs['Roughness']); w = node(g, 'TexNoise'); q2 = node(g, 'Mapping'); q2.inputs['Scale'].default_value = (.7, 1., 1.6); link(g, c.outputs['Object'], q2.inputs[0]); link(g, q2.outputs[0], w.inputs['Vector']); w.inputs['Scale'].default_value = 5.; bump(g, w.outputs[0], .012, .28); mesh('ground', [(-700, FY, 28), (700, FY, 28), (700, FY - 116, 200), (-700, FY - 116, 200)], [(0, 1, 2, 3)], g, 0); plate('foot', [rr(1000, 9, 1, 0, FY + 3)], -42, 70, mat('kerb', '#2a3554', .4), 1.)
    # the time
    part('time'); Z = 34.; X0, Y0 = 0, 42; plate('box', [rr(276, 132, 15, X0, Y0)], Z - 22, 14, BLACK, 2., 4); plate('rim', [rr(276, 132, 15, X0, Y0), rr(254, 110, 9, X0, Y0)], Z - 9, 5, mat('rimred', ('#8f1531', '#7a2412', '#0f5a50', '#4a1f7a')[look], .3, .3, Coat_Weight=.8, Coat_Roughness=.1), 1.2, 3); [tube('arm', [(x, 90, -40), (x, 90, Z - 20)], 3.5, CLIP, 10) for x in (-100, 100)]
    DIG, OLD, NEW, COLON = neon('dig', PINK, 1.15), neon('old', PINK, 1.15), neon('new', PINK, 1.15), neon('colon', AMBER, 1.1); XS = (-88, -31, 33, 90)
    for i, x in enumerate(XS):
        for v in (('old', 'new') if i == 3 else ('old',)): part(f'd{i}{v}'); P = figure(('1008', '1009')[v == 'new'][i]) * (.94, .94) + (x, Y0); glass(P, 4.1, DIG if i < 3 else OLD if v == 'old' else NEW, Z + 4, clips=(.12, .5, .86))
    part('colon'); [ball('c', (1.5, Y0 + s, Z + 3), 5.2, COLON, seg=20) for s in (-17, 17)]
    part('bulbs'); L = 2 * (240 + 96) + 0.; BULB = []; pts = []
    for i in range(60):
        s = i / 60 * (2 * (265 + 121)); w, h = 265, 121; s = (s + w / 2) % (2 * (w + h)); p = (-w / 2 + s, h / 2) if s < w else (w / 2, h / 2 - (s - w)) if s < w + h else (w / 2 - (s - w - h), -h / 2) if s < 2 * w + h else (-w / 2, -h / 2 + (s - 2 * w - h)); pts.append((p[0] * .995 + X0, p[1] * .99 + Y0))
    for i, p in enumerate(pts): m = neon(f'b{i}', AMBER, .3, .8); BULB.append(m); ball('bulb', (*p, Z - 2), 2.7, m, seg=12); lathe('sock', [(3.4, Z - 5), (3.4, Z - 3), (2.6, Z - 2.6)], CLIP, 16, xy=p)
    # the small signs
    def pane_(p, P, z, e): part(p); board(P, z, ed[e]); return z + 3.
    z = pane_('date', rr(128, 40, 8, 0, 192), 8, 'a'); box = light('box', '#ffcf94', 1.); plate('light', [rr(118, 31, 5, 0, 192)], 8.2, 1.2, box, .4); text('WED 17', 0, 191.5, 9.7, 27, matte('bl', '#1a0f0a', .5), 'jost_600', .2, .05)
    z = pane_('sun', rr(104, 54, 26, -92, 143), 26, 'a'); glass(arc(-121, 143, 9, 9, 0, 360), 1.9, am, z, True); [glass([at(a, 13.5)[:2] + np.array((-121, 143)), at(a, 19.5)[:2] + np.array((-121, 143))], 1.7, am, z) for a in range(0, 360, 45)]; lit('21°', -73, 143, z - 1, 30, word)
    z = pane_('city', rr(104, 50, 6, 92, 144), 14, 'i'); glass(rr(96, 42, 5, 92, 144), 1.3, ic, z - 1.4, True); lit('NYC', 92, 153.5, z - 1, 20, ic); lit('0:38', 92, 134, z - 1, 25, word)
    z = pane_('heart', disc(36, -181, 62, 64), 44, 'p'); HEART = neon('heart', PINK, 1.); t = np.linspace(0, 2 * np.pi, 90, endpoint=False); glass(np.stack([-181 + 26 * np.sin(t) ** 3, 63 + 1.62 * (13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t))], -1), 2., HEART, z, True); lit('68', -181, 64, z - 1, 24, word)
    z = pane_('rain', disc(36, 181, 62, 64), 22, 'i'); U_ = np.concatenate([arc(181, 68, 23, 21, -90, 90, 40)]); glass(U_, 1.9, ic, z); [glass(arc(181 + x, 68, 7.7, 5, 90, -90, 16), 1.5, ic, z) for x in (-15.4, 0, 15.4)]; glass([(181, 68), (181, 52)], 1.5, ic, z); lit('10%', 181, 42.5, z - 1, 20, word)
    z = pane_('bat', rr(76, 58, 8, -174, -15), 16, 'g'); glass(rr(48, 20, 5, -176, -2), 1.6, gr, z, True); glass([(-149, -6), (-149, 2)], 1.6, gr, z); BAT = [neon(f'bat{i}', GREEN, 1.) for i in range(5)]; [glass([(-194 + i * 9, -7.5), (-194 + i * 9, 3.5)], 2.2, BAT[i], z) for i in range(5)]; lit('78%', -174, -28, z - 1, 23, word)
    z = pane_('rise', rr(76, 58, 8, 174, -15), 36, 'a'); glass(arc(174, -10, 11, 11, -90, 90, 30), 1.9, am, z); glass([(153, -11), (195, -11)], 1.7, am, z); [glass([at(a, 15.)[:2] + np.array((174, -10)), at(a, 19.5)[:2] + np.array((174, -10))], 1.6, am, z) for a in (-60, -20, 20, 60)]; lit('5:24', 174, -30, z - 1, 23, word)
    z = pane_('steps', roundpoly([(-172, -106), (-62, -106), (-46, -81), (-62, -56), (-172, -56)], 5), 30, 'g'); man = lambda P, r, m: glass([(-154 + a, -81 + b) for a, b in P], r, m, z); glass(arc(-152, -65, 3.4, 3.4, 0, 360, 24), 1.6, gr, z, True); man([(1, 10), (-1, -3)], 1.8, gr); LEGA, LEGB = neon('la', GREEN), neon('lb', GREEN); man([(-1, -3), (6, -9), (7, -19)], 1.7, LEGA); man([(-1, -3), (-4, -11), (-10, -18)], 1.7, LEGA); man([(-1, -3), (2, -11), (0, -20)], 1.7, LEGB); man([(-1, -3), (-1, -11), (-6, -15)], 1.7, LEGB); man([(1, 9), (7, 3), (11, 4)], 1.5, LEGA); man([(1, 9), (-6, 4), (-7, -2)], 1.5, LEGA); man([(1, 9), (3, 1), (7, -1)], 1.5, LEGB); lit('6,432', -98, -81, z - 1, 26, word)
    z = pane_('mail', rr(66, 56, 6, -3, -83), 50, 'p'); glass(rr(36, 23, 3, -3, -73), 1.7, pk, z, True); glass([(-20, -64), (-3, -76), (14, -64)], 1.5, pk, z); lit('2', -3, -98.5, z - 1, 23, word)
    z = pane_('lunch', rr(134, 62, 10, 107, -84), 24, 'a'); glass(np.concatenate([arc(68, -84, 17, 17, 90, 270, 40)]), 2., am, z); glass([(49, -84), (87, -84)], 1.9, am, z); glass([(80, -80), (95, -64)], 1.4, wm, z); glass([(74, -80), (88, -62)], 1.4, wm, z); STEAM = [neon(f'st{i}', WARM, .6, .8) for i in range(2)]; [glass([(58 + 9 * i + 2.4 * math.sin(q * 5), -79 + 17 * q) for q in np.linspace(0, 1, 16)], 1.2, STEAM[i], z) for i in range(2)]; lit('Lunch', 133, -73, z - 1, 22, am); lit('12:30', 133, -95.5, z - 1, 24, word)
    RING.clear()
    for i in range(5): part(f'r{i}'); m = decal(f'r{i}', 'ring.png', 60, k=1.15); RING.append(m); plate('ripple', [disc(29.5)], 0, .1, m, .02)
    part(''); sky('#0d1730', '#2a4280', .75); lamp(200, 62, (8, 6), .30, (.45, .6, 1.), see='matt'); lamp(330, 40, (8, 3), .35, (.5, .65, 1.))
    for x, y, z, c, w in ((-95, 42, -8, PINK, 26), (0, 42, -8, PINK, 26), (95, 42, -8, PINK, 26), (0, 114, -14, PINK, 8), (0, -28, -14, PINK, 9), (0, 192, -20, AMBER, 13), (-92, 143, -12, AMBER, 11), (92, 144, -20, ICE, 14), (-181, 62, -6, PINK, 12), (181, 62, -14, ICE, 13), (-174, -15, -18, GREEN, 8), (174, -15, -8, AMBER, 11), (-112, -81, -12, GREEN, 9), (-3, -83, -4, PINK, 9), (107, -84, -14, AMBER, 13), (-60, 150, 60, WARM, 4), (60, -130, 90, AMBER, 5), (-80, -130, 90, PINK, 5)):
        d = bpy.data.lights.new('halo', 'POINT'); d.energy, d.color, d.shadow_soft_size = w * 1.25, hexc(c)[:3], .10; o = bpy.data.objects.new('halo', d); o.location = (x * U, y * U, z * U); o.visible_camera = o.visible_glossy = False; col.objects.link(o)


def pose(n):
    k = n.new; o = 1.
    if k > -1.15: o = 1. if k < -.95 else .15 if k < -.85 else 1. if k < -.45 else .1 if k < -.38 else .85 if k < -.25 else .12 if k < -.18 else .55 if k < -.05 else 0.
    level(OLD, 1.15 * o); NEW.node_tree.nodes['cut'].inputs[1].default_value = max(-.01, min(1.01, (k - .02) / .62)) if k < .7 else 2.; level(NEW, 1.15 * (1.35 - .35 * ease((k - .6) / .3))); move('d3old', show=k < 0); move('d3new', show=k >= 0)
    level(COLON, 1.1 if n.f < .55 else .30); level(HEART, .72 + .5 * n.pulse); a = n.tick % 2 == 0; level(LEGA, 1. if a else 0.); level(LEGB, 0. if a else 1.)
    for i, m in enumerate(BAT): level(m, 1. if i < 3 else .55 + .35 * math.sin(n.t * 2.5) if i == 3 else 0.)
    for i, m in enumerate(STEAM): level(m, .62 + .38 * math.sin(n.t * 2 * math.pi * .5 + i * 2.2))
    for i, m in enumerate(BULB):
        d = (n.tick - i) % 60; v = 1.25 if d == 0 else .8 if d == 1 else .55 if d == 2 else .32
        if 0 <= k < 1.5: v = max(v, 1.2 * math.exp(-(((k * 50) - (i if i <= 30 else 60 - i)) / 5) ** 2))
        level(m, v)
    for i in range(5):
        T = n.t * .5 + i * .37; q = T % 1.; g = np.random.default_rng(int(T) * 7 + i); x, d = g.uniform(-140, 140), g.uniform(60, 150); y = FY - .6745 * (d - 28) + 1; s = .12 + .95 * q; o = f'r{i}'; fade(RING[i], .8 * (1 - q / .85) ** 1.2 if q < .85 else 0.); move(o, 0, x, y, d + 1.5, k=(s, s * .6, 1), tip=56., toward=0, show=q < .85)
