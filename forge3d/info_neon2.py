"""NEON ALLEY, second try: one great sign of real glass tubes on a calm dark wall, six small facts of the same glass above it, a wet street that gives it all back, long and moving."""
exec(open(os.path.join(HERE, 'info_r4kit.py'), encoding='utf8').read(), globals())
LEAN, SWING, GLOW, EXP = 6., 0., .5, 0.
A, B, WARM = [('#ff3f45', '#4cc4ff', '#ffe9cf'), ('#ffa32e', '#ff5f8f', '#ffeed6'), ('#35e8c0', '#ff7a4a', '#f3fff6'), ('#b96bff', '#ff6f9a', '#fff0ea')][look]
FY, WALL, TILT = -88., -8., 62.; T = math.tan(math.radians(TILT)); Z = 15.; W = {}; L_ = {}


def gas(n, color, k=1., core=.8, wall=3.):
    """glowing gas: a pale core, a coloured edge. level(m, 0..1) = how bright; 'cut' = how far the light has run along the tube. What it throws on other things is the pure colour."""
    m = bpy.data.materials.new(n); m.use_nodes = True; p = psh(m); p.inputs['Base Color'].default_value = hexc('#2b2f38'); p.inputs['Roughness'].default_value = .2; c = np.array(hexc(color))[:3]
    g, d = node(m, 'NewGeometry'), node(m, 'VectorMath', operation='DOT_PRODUCT'); link(m, g.outputs['Normal'], d.inputs[0]); link(m, g.outputs['Incoming'], d.inputs[1]); w = calc(m, 'MULTIPLY', calc(m, 'POWER', d.outputs['Value'], 2.6), core)
    r, a, l = node(m, 'MixRGB'), node(m, 'MixRGB'), node(m, 'LightPath'); link(m, w, r.inputs[0]); r.inputs[1].default_value = (*(c * 1.15), 1); r.inputs[2].default_value = (*((c * .30 + .78) * 1.5), 1); link(m, l.outputs['Is Camera Ray'], a.inputs[0]); a.inputs[1].default_value = (*(c * wall), 1); link(m, r.outputs[0], a.inputs[2]); link(m, a.outputs[0], p.inputs['Emission Color'])
    u, v = node(m, 'TexCoord'), node(m, 'Value'); s = node(m, 'SeparateXYZ'); link(m, u.outputs['UV'], s.inputs[0]); v.name = 'level'; v.outputs[0].default_value = k; f = node(m, 'Math', operation='LESS_THAN'); f.name = 'cut'; f.inputs[1].default_value = 2.; link(m, s.outputs[0], f.inputs[0]); link(m, calc(m, 'MULTIPLY', f.outputs[0], v.outputs[0]), p.inputs['Emission Strength']); return m


def level(m, k): m.node_tree.nodes['level'].outputs[0].default_value = k
def even(P, step):
    P = np.array(P, float); t = np.r_[0, np.cumsum(np.hypot(*np.diff(P[:, :2], axis=0).T))]; q = np.linspace(0, t[-1], max(8, int(t[-1] / step))); return np.stack([np.interp(q, t, P[:, i]) for i in range(2)], -1)


def soft(P, k, close=False):
    """a hot glass tube does not know sharp corners"""
    n = max(1, int(3 * k)); w = np.exp(-.5 * (np.arange(-n, n + 1) / max(k, .1)) ** 2); w /= w.sum()
    if close: Q = np.concatenate([P[-n:], P, P[:n]])
    else: Q = np.concatenate([2 * P[0] - P[n:0:-1], P, 2 * P[-1] - P[-2:-n - 2:-1]])
    return np.stack([np.convolve(Q[:, i], w, 'valid') for i in range(2)], -1)


def arc(cx, cy, rx, ry, a0, a1, n=70): t = np.radians(np.linspace(a0, a1, n)); return [(cx + rx * math.sin(q), cy + ry * math.cos(q)) for q in t]
O_ = [(.30 + .30 * np.sign(math.sin(t)) * abs(math.sin(t)) ** .78, .5 + .5 * np.sign(math.cos(t)) * abs(math.cos(t)) ** .78) for t in np.linspace(.085, 2 * math.pi - .085, 160)]
six = [(.44, 1.), (.27, .79), (.12, .58), (.03, .42)] + arc(.29, .29, .28, .29, 285, -65)
FIG = {'0': (.60, [O_]), '1': (.27, [[(0, .76), (.24, 1.), (.24, 0)]]), '2': (.55, [arc(.27, .72, .26, .28, -78, 105) + [(.42, .46), (.02, 0), (.54, 0)]]), '3': (.55, [arc(.26, .76, .22, .24, -72, 172) + arc(.26, .265, .27, .265, 5, 252)]), '4': (.60, [[(.43, 0), (.43, 1), (0, .3), (.6, .3)]]), '5': (.55, [[(.5, 1), (.1, 1), (.05, .55)] + arc(.265, .32, .275, .32, -42, 238)]),
       '6': (.57, [six]), '7': (.54, [[(0, 1), (.54, 1), (.18, 0)]]), '8': (.57, [arc(.285, .755, .235, .245, 182.5, 537.5) + arc(.285, .265, .285, .265, 4, 356)]), '9': (.57, [[(.57 - p[0], 1 - p[1]) for p in six][::-1]]), '%': (.80, [arc(.15, .79, .14, .19, 0, 352, 30), [(.66, 1), (.14, 0)], arc(.65, .21, .14, .19, 0, 352, 30)]), '°': (.24, [arc(.12, .87, .115, .12, 0, 350, 30)]), ',': (.10, [[(.08, .05), (.0, -.15)]]), ' ': (.26, []),
       'W': (.86, [[(0, 1), (.2, 0), (.43, .86), (.66, 0), (.86, 1)]]), 'E': (.44, [[(.44, 1), (0, 1), (0, 0), (.44, 0)], [(.02, .52), (.38, .52)]]), 'D': (.56, [[(0, .02), (0, 1), (.16, 1)] + arc(.18, .5, .38, .5, 0, 180) + [(.03, 0)]])}


def pipe_(P, r, m, z=Z, close=False, clips=(), back=0., sm=None, step=None):
    """one glass tube: the gas inside, clear glass round it, black ends that go back to the wall, small glass feet"""
    P = even(P, step or r * .42); P = soft(P, (sm if sm is not None else 2.2 * r) / (step or r * .42), close) if len(P) > 12 else P; k = len(P); Q = np.column_stack([P, np.full(k, z)]); o = tube('gas', Q, r * .80, m, 14, close); u = np.repeat(np.linspace(0, 1, k), 14); q = np.zeros(len(o.data.loops), np.int32); o.data.loops.foreach_get('vertex_index', q); uv = np.zeros((len(q), 2), np.float32); uv[:, 0] = u[q % (k * 14)]; o.data.uv_layers.new(name='map').data.foreach_set('uv', uv.ravel())
    tube('glass', Q, r * 1.12, SHELL, 14, close)
    if not close:
        for v_, e, s in ((0., Q[0], Q[0] - Q[3]), (.99, Q[-1], Q[-1] - Q[-4])): d = s / (np.linalg.norm(s) + 1e-9); t = np.linspace(0, 1, 9); R = r * .55; low = WALL + (z - WALL) * .34; o = tube('bend', [(*(e + d * R * math.sin(v * math.pi / 2))[:2], z - R * (1 - math.cos(v * math.pi / 2))) for v in t] + [(*(e + d * R)[:2], low)], r * .80, m, 14); uv = np.zeros((len(o.data.loops), 2), np.float32); uv[:, 0] = v_; o.data.uv_layers.new(name='map').data.foreach_set('uv', uv.ravel()); tube('end', [(*(e + d * R)[:2], low + 1), (*(e + d * R)[:2], WALL)], r * .95, ENDM, 14); lathe('foot', [(r * .95, WALL + 1.4), (r * 1.35, WALL + 1.4), (r * 1.5, WALL)], STEEL_, 20, xy=tuple((e + d * R)[:2]))
    for i in clips: p = P[int(i * (k - 1))]; lathe('clip', [(r * .55, z - r * 1.05), (r * .42, WALL + 3), (r * 1.2, WALL + 1), (r * 1.3, WALL)], CLEAR, 16, xy=tuple(p)); j_ = min(k - 2, max(1, int(i * (k - 1)))); t_ = P[j_ + 1] - P[j_ - 1]; t_ /= np.linalg.norm(t_); b_ = np.linspace(0, 2 * np.pi, 40, endpoint=False); tube('ring', [(p[0] - t_[1] * r * 1.22 * math.cos(v), p[1] + t_[0] * r * 1.22 * math.cos(v), z + r * 1.22 * math.sin(v)) for v in b_], r * .13, STEEL_, 8, True)
    return P


def words(t, x, y, h, m, r=1.75, gap=.20, z=9.):
    """a line of figures bent from thin tubes, the middle at x, y"""
    w = [FIG[c][0] for c in t]; L = sum(w) + gap * (len(t) - 1); u = x - L * h / 2
    for c, q in zip(t, w): [pipe_([(u + p[0] * h, y - h / 2 + p[1] * h) for p in S], r, m, z, sm=1.5) for S in FIG[c][1]]; u += (q + gap) * h
    return L * h


def light_(k, P, color, e, n, z=5.):
    """the shine on the wall: small lamps along the tube"""
    for p in even(P, 1.)[np.linspace(0, len(even(P, 1.)) - 1, n + 2).astype(int)[1:-1]]:
        d = bpy.data.lights.new('halo', 'POINT'); d.energy, d.color, d.shadow_soft_size = e, hexc(color)[:3], .05; o = bpy.data.objects.new('halo', d); o.location = (p[0] * U, p[1] * U, z * U); o.visible_camera = o.visible_glossy = False; col.objects.link(o); L_.setdefault(k, []).append((d, e))


def build():
    global STEEL_, SHELL, CLEAR, ENDM, DIG, OLD, NEW, COLON, HEART, LEGA, LEGB
    SHELL = pane('shell', '#fbfdff', 1.1); CLEAR = pane('clear', '#c9d6de', 3.); ENDM = mat('end', '#0b0d12', .42); steel = metal('rail', (.20, .23, .28), .38); STEEL_ = metal('hold', (.78, .82, .86), .22)
    w = mat('wall', '#26304e', .62, 0.); picture(w, 'plaster.png', 640); bump(w, image(w, 'plaster_h.png', 640, data=True).outputs[0], .085, 1.); plate('wall', [rr(900, 640, 2, 0, 320 + FY - 20)], WALL - 6, 6, w, .2); foot = grain(mat('kerb', '#223748', .5), 60, .2); plate('foot', [rr(900, 11, 1.5, 0, FY + 4)], WALL - 1, 5, foot, 1.2)
    # the time
    H, X = 134., {'c': 0}; ws = [FIG[c][0] * H for c in '1008']; gap = 25.; L = sum(ws) + 4 * gap + 6; u = -L / 2; Y0 = 2.; xs = []
    for i, q in enumerate(ws):
        if i == 2: X['c'] = u + 3; u += 6 + gap
        xs.append(u); u += q + gap
    for y in (Y0 + 42, Y0 - 42): plate('rail', [rr(L + 26, 4.4, 2, 0, y)], WALL + 4, 3, steel, .8); [tube('bolt', [(x, y, WALL), (x, y, WALL + 8)], 2.6, steel, 14) for x in (-L / 2 - 6, X['c'], L / 2 + 6)]
    DIG, OLD, NEW, COLON = gas('dig', A), gas('old', A), gas('new', A), gas('colon', WARM, 1., .9)
    for i, x in enumerate(xs):
        for v in (('old', 'new') if i == 3 else ('old',)):
            part(f'd{i}{v}'); P = [(x + p[0] * H, Y0 - H / 2 + p[1] * H) for p in FIG[('1008', '1009')[v == 'new'][i]][1][0]]; pipe_(P, 6.3, DIG if i < 3 else OLD if v == 'old' else NEW, Z, clips=(.2, .5, .8), sm=3.6 if i else 5.); light_('dig' if i < 3 else v, P, A, .8, 7 if i else 4); light_('dig' if i < 3 else v, [(x + 36, Y0 - 34), (x + 37, Y0 + 40)], A, 17., 2, 52.)
    part('colon'); [ball('c', (X['c'], Y0 + s, Z), 7., COLON, seg=28) for s in (-24, 24)]; [ball('cg', (X['c'], Y0 + s, Z), 8.4, SHELL, seg=28) for s in (-24, 24)]; [light_('colon', [(X['c'], Y0 + s), (X['c'] + 1, Y0 + s + 2)], WARM, .35, 1) for s in (-24, 24)]; part('')
    cab = mat('cable', '#10141b', .4)      # two cables, they hang from the rails
    for Q in ([(-L / 2 - 6, 44), (-206, 30), (-222, 46), (-226, 90), (-214, 150), (-196, 200)], [(L / 2 + 6, -40), (208, -58), (216, -30), (221, 20), (222, 80), (208, 140), (186, 210)]):
        q = np.linspace(0, len(Q) - 1, 90); C = soft(np.stack([np.interp(q, range(len(Q)), [p[i] for p in Q]) for i in (0, 1)], -1), 7.); tube('cable', np.column_stack([C, np.full(len(C), WALL + 2.2)]), 1.9, cab, 12); [plate('saddle', [rr(8, 3, 1, *C[j])], WALL + 2.5, 2.4, STEEL_, .4) for j in (30, 62)]
    # six facts in the same glass
    ic, wm = gas('ice', B, .95, .7), gas('warm', WARM, .82, .9); HEART = gas('heart', A, 1., .7); LEGA, LEGB = gas('la', B, .95, .7), gas('lb', B, .95, .7); h = 25.; r = 1.8
    def row(y, items):
        G = 27.; ws_ = [s + (9 if s else 0) + (sum(FIG[c][0] for c in t) + .20 * (len(t) - 1)) * h for _, s, t in items]; u = -(sum(ws_) + G * (len(items) - 1)) / 2
        plate('rail', [rr(sum(ws_) + G * (len(items) - 1) + 14, 2.6, 1.2, 0, y + 7)], WALL + 3, 2, steel, .5)
        for (f, s, t), q in zip(items, ws_):
            if f: f(u + s / 2, y); SIGNS_AT[f.__name__] = (u + s / 2, y)
            tw = q - s - (9 if s else 0); words(t, u + q - tw / 2, y, h, wm, r); light_('w', [(u + q - tw, y), (u + q, y)], WARM, 1.1, 3, 13.); s and light_('i', [(u, y), (u + s, y)], A if f is heart else B, 1.8, 1, 13.); u += q + G
    P_ = lambda P, m, close=False, sm=1.2: pipe_(P, r, m, 9., close, sm=sm, step=.8)
    def heart(x, y): t = np.linspace(0, 2 * np.pi, 90, endpoint=False); P_(np.stack([x + 13 * np.sin(t) ** 3, y + 1 + .83 * (13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t))], -1), HEART, True, .5)
    def sunny(x, y): P_(arc(x, y, 6.4, 6.4, 0, 356, 40), ic, True); [tube('ray', [(*(np.array((x, y)) + at(a, 9.8)[:2]), 9.), (*(np.array((x, y)) + at(a, 14.)[:2]), 9.)], r * .85, ic, 10) for a in range(0, 360, 45)]
    def cell(x, y): P_(rr(15, 23, 3, x, y - 1.5), ic, True, .5); tube('cap', [(x - 2.6, y + 13.2, 9.), (x + 2.6, y + 13.2, 9.)], r, ic, 10); [tube('bar', [(x - 3.4, y - 8.5 + i * 4.8, 9.), (x + 3.4, y - 8.5 + i * 4.8, 9.)], 1.3, ic, 8) for i in range(3)]
    def mail(x, y): P_(rr(27, 19, 2.5, x, y), ic, True, .5); P_([(x - 12, y + 8), (x, y - 1.5), (x + 12, y + 8)], ic)
    def man(x, y):
        P_(arc(x + 2, y + 11.4, 2.7, 2.7, 0, 350, 24), ic, True, .3); g = lambda P, m: tube('limb', np.column_stack([soft(even([(x + a, y + b) for a, b in P], .7), 1.6), np.full(len(even([(x + a, y + b) for a, b in P], .7)), 9.)]), r * .92, m, 10); g([(1, 6.5), (-.6, -2)], ic)
        for P in ([(-.6, -2), (4.6, -6.5), (6, -13)], [(-.6, -2), (-3, -8), (-8, -12.6)], [(1, 5.5), (5.5, 1), (8.6, 1.6)], [(1, 5.5), (-4.6, 2.4), (-5.6, -2.4)]): g(P, LEGA)
        for P in ([(-.6, -2), (1.8, -7.5), (.8, -13.4)], [(-.6, -2), (-1., -8.4), (-5, -10.4)], [(1, 5.5), (2.8, -.4), (5.6, -1.4)]): g(P, LEGB)
    row(177, [(heart, 26, '68'), (mail, 28, '2'), (sunny, 28, '21°')]); row(125, [(man, 18, '6,432'), (None, 0, 'WED 17'), (cell, 16, '78%')])
    # the wet street: a true mirror that climbs steeply to the eye
    g = mat('wet', '#9fb0cc', .08, .92); c = node(g, 'TexCoord'); t = node(g, 'TexNoise'); q = node(g, 'Mapping'); q.inputs['Scale'].default_value = (.55, 1.5, .8); link(g, c.outputs['Object'], q.inputs[0]); link(g, q.outputs[0], t.inputs['Vector']); t.inputs['Scale'].default_value, t.inputs['Detail'].default_value = 1.5, 4.; r_ = node(g, 'MapRange'); link(g, t.outputs[0], r_.inputs[0]); [setattr(r_.inputs[i], 'default_value', v) for i, v in ((1, .46), (2, .62), (3, .045), (4, .17))]; link(g, r_.outputs[0], psh(g).inputs['Roughness'])
    nx, ny = 300, 190; W['x'], W['d'] = np.meshgrid(np.linspace(-250, 250, nx), np.linspace(0, 165, ny)); i, j = np.meshgrid(np.arange(ny - 1), np.arange(nx - 1), indexing='ij'); W['o'] = mesh('street', street(0.), np.stack([i * nx + j, (i + 1) * nx + j, (i + 1) * nx + j + 1, i * nx + j + 1], -1).reshape(-1, 4), g, 0)
    sky('#0a1420', '#29415c', .9); lamp(318, 24, (4, 3), 13., (.36, .66, 1.), see='matt'); lamp(140, 30, (8, 3), 3., (.5, .65, 1.))


DROPS = [np.random.default_rng(i + 40).uniform(0, 1, 4) for i in range(16)]
def street(t, loop=False):
    """the skin of the water: slow waves and the rings of a few drops. e = distance on the ground, seen from the wall"""
    x, d = W['x'], W['d']; e = d * T; h = np.zeros_like(x)
    for lx, le, a, v, p in ((210, 58, .11, .35, 0), (-160, 41, .07, .5, 1.3), (90, 33, .045, .7, 2.1), (-75, 26, .028, .9, .4), (44, 19, .015, 1.3, 3.)): h += a * np.sin(2 * math.pi * (x / lx + e / le - v * t) + p + .9 * np.sin(x / 47. + p))
    if loop: h = sum(a * np.sin(2 * math.pi * (x / lx + e / le - m * t / 6) + p + .9 * np.sin(x / 47. + p)) for lx, le, a, m, p in ((210, 58, .11, 1, 0), (-160, 41, .07, 2, 1.3), (90, 33, .045, 2, 2.1), (-75, 26, .028, 3, .4), (44, 19, .015, 3, 3.)))
    for i in range(0 if loop else 6):
        k = int(math.floor(t * .5 + i / 6)); q = t * .5 + i / 6 - k; R = DROPS[(k * 5 + i * 3) % 16]; cx, ce = -170 + 340 * R[0], 40 + 200 * R[1]; r = np.hypot(x - cx, e - ce); c = 88 * q; h += .11 * (1 - q) ** 1.5 * np.sin((r - c) * 2 * math.pi / 9.) * np.exp(-((r - c + 6) / 11.) ** 2)
    n = (-math.sin(math.radians(TILT)), math.cos(math.radians(TILT))); return np.stack([x, FY - d - h * n[0], WALL + e + h * n[1]], -1).reshape(-1, 3)


def pose(n):
    k = n.new; o = 1.
    if k > -1.15: o = 1. if k < -.95 else .15 if k < -.85 else 1. if k < -.45 else .1 if k < -.38 else .85 if k < -.25 else .12 if k < -.18 else .55 if k < -.05 else 0.
    b = 0. if k < 0 else 1. if k > 1 else ease(k / .6) * (1.3 - .3 * ease((k - .6) / .3)); level(OLD, o); NEW.node_tree.nodes['cut'].inputs[1].default_value = max(-.01, min(1.01, (k - .02) / .62)) if k < .7 else 2.; level(NEW, 1.3 - .3 * ease((k - .6) / .3)); move('d3old', show=k < 0); move('d3new', show=k >= 0)
    q = 1. if n.f < .55 else .22; level(COLON, q); p = .72 + .5 * n.pulse; level(HEART, p); a = n.tick % 2 == 0; level(LEGA, .95 if a else 0.); level(LEGB, 0. if a else .95)
    for key, v in (('old', o), ('new', b), ('colon', q)):
        for d, e in L_[key]: d.energy = e * v
    refresh(W['o'], street(n.t))


# ---------- for the watch: a job line  parts neon2 <look> <pixels> <samples> [wall]   draws its own pictures (not those of info_parts.py):
# wall = plaster, rails and cables in the light of all tubes, the tubes themselves left out | off0 .. 3, offc = the same with one figure (the two dots) off, look 0 only | street = the wet ground, it sees only the wall
# n0 .. n9 = a lit figure alone, k0 .. k9 = the same glass dark, n10, k10 = the two dots | heart, mail, sun, cell, mana, manb = the small signs. All see-through; the soft light round them comes later (forge/neon_art.py)
def apart():
    global TAG; far = 24.; build_all = list(col.objects); mats = lambda o: [m.name for m in o.data.materials] if o.type in ('MESH', 'CURVE') else []
    who = lambda o: o.name.split('|')[0] if '|' in o.name else ''
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); col.objects.link(cam); sc.camera = cam; cam.data.type, cam.data.sensor_width, cam.data.lens, cam.data.clip_end = 'PERSP', 4.8, far, 500; cam.matrix_world = Matrix.Translation((0, 0, far))
    r = sc.render; r.engine = 'CYCLES'; cy = sc.cycles; cy.device, cy.samples, cy.use_adaptive_sampling, cy.adaptive_threshold = 'CPU', spp, True, .015; cy.use_denoising, cy.denoiser = True, 'OPENIMAGEDENOISE'; r.use_persistent_data = True
    cy.max_bounces, cy.diffuse_bounces, cy.glossy_bounces, cy.transmission_bounces, cy.transparent_max_bounces = 6, 3, 4, 2, 10; cy.caustics_reflective = cy.caustics_refractive = False; cy.sample_clamp_indirect = 6; sc.view_settings.view_transform, sc.view_settings.exposure = 'Khronos PBR Neutral', EXP; im = r.image_settings; im.file_format, im.color_depth = 'PNG', '8'; r.resolution_x = r.resolution_y = px; r.use_border = r.use_crop_to_border = True; os.makedirs(out, exist_ok=True); J = {}
    lamps = lambda k, on: [setattr(d, 'energy', e * on) for d, e in L_.get(k, [])]

    def shot(f, b, clear):
        r.film_transparent = clear; im.color_mode = 'RGBA' if clear else 'RGB'; r.border_min_x, r.border_min_y, r.border_max_x, r.border_max_y = [(v + 240) / 480 for v in b]; r.filepath = os.path.abspath(os.path.join(out, f + '.png')); bpy.context.view_layer.update(); bpy.ops.render.render(write_still=True); J[f] = list(b); print(f'## {f} {time.time() - t0:.0f}s', flush=True)
    base = [o for o in build_all if o.type != 'LIGHT' and not who(o) and not any(o.name.startswith(q) for q in ('gas', 'glass', 'bend', 'end', 'foot', 'clip', 'ring', 'ray', 'limb', 'cap', 'bar')) or o.name == 'foot' or o.name.startswith('street')]
    walls = [o for o in base if not o.name.startswith('street')]; street_ = [o for o in base if o.name.startswith('street')]; tubes = [o for o in build_all if o.type != 'LIGHT' and o not in base]
    kerb = [o for o in tubes if o.name.startswith('foot') and any(m == 'kerb' for m in mats(o))]; walls += kerb; tubes = [o for o in tubes if o not in kerb]
    pose(Now(36.)); lamps('new', 0.); lamps('colon', 1.)
    for o in tubes: o.hide_render = True; o.visible_camera = o.visible_glossy = False      # only their lamps light the wall: no shape of one figure, no feet
    for o in street_: o.hide_render = True
    ALL, FULL = SHOTS or ['*'], (-240, -240, 240, 240)
    from fnmatch import fnmatch
    want = lambda f: any(fnmatch(f, q) for q in ALL)
    if want('wall'): shot('wall', FULL, False)
    if look == 0:
        G = {}
        for i in range(4):      # the lamps of figure i: those that hang near it
            P = [o for o in tubes if who(o) == f'd{i}old']; X_ = [v for o in P for v in ((o.matrix_world @ Vector(c)).x / U for c in o.bound_box)]; G[i] = (min(X_), max(X_))
        for i in range(4):
            if not want(f'off{i}'): continue
            for o in bpy.data.objects:
                if o.type == 'LIGHT' and o.name.startswith('halo') and o.location.y / U < 90: o['was'] = o.data.energy; a, b = G[i]; o.data.energy *= 0. if a - 4 < o.location.x / U < b + 4 or a - 4 < o.location.x / U - 36 < a + 4 and False else 1.
            shot(f'off{i}', FULL, False)
            for o in bpy.data.objects:
                if 'was' in o: o.data.energy = o['was']; del o['was']
        if want('offc'): lamps('colon', 0.); level(COLON, 0.); shot('offc', FULL, False); lamps('colon', 1.); level(COLON, 1.)
    if want('street'):
        for o in street_: o.hide_render = False; o.visible_diffuse = True
        for o in tubes: o.visible_glossy = False
        shot('street', (-240, -240, 240, math.ceil(FY) + 4), False)
        for o in street_: o.hide_render = True
    # what the street shows of each figure, of the two dots, of the small words and of the small signs: twelve steps of waves that come back after six seconds. On black, look 0 only
    if look == 0 and any(q[0] == 'r' for q in SHOTS):
        for o in col.objects:
            if o.type == 'LIGHT': o.hide_render = True
        for q in sc.world.node_tree.nodes:
            if q.bl_idname == 'ShaderNodeBackground': q.inputs['Strength'].default_value = 0.
        for o in walls + tubes: o.hide_render = True
        for o in street_: o.hide_render = False; o.visible_camera = True
        part('mir'); H, Y0, SETS = 134., 2., {}; ONE = gas('onem', A); level(ONE, 1.)
        for c in '0123456789': part('mir' + c); w = FIG[c][0] * H; [pipe_([(p[0] * H - w / 2, Y0 - H / 2 + p[1] * H) for p in S], 6.3, ONE, Z, sm=5. if c == '1' else 3.6) for S in FIG[c][1]]; part(''); SETS[c] = ([o for o in col.objects if who(o) == 'mir' + c], (-66, -240, 66, math.ceil(FY) + 1))
        warm = [o for o in tubes if not who(o) and 'warm' in mats(o)]; SETS['c'] = ([o for o in tubes if who(o) == 'colon'], (-40, -240, 40, math.ceil(FY) + 1)); SETS['w'] = (warm, (-240, -240, 240, math.ceil(FY) + 1)); SETS['i'] = ([o for o in tubes if not who(o) and any(m in ('ice', 'heart', 'la') for m in mats(o))], SETS['w'][1])
        for P, _ in SETS.values():
            for o in P: o.hide_render = True
        level(COLON, 1.); level(HEART, 1.); level(LEGA, .95)
        for c, (P, b) in SETS.items():
            for o in P: o.hide_render = False; o.visible_camera = False; o.visible_glossy = True
            for j in range(12):
                if want(f'r{c}_{j}'): refresh(W['o'], street(j / 2., True)); shot(f'r{c}_{j}', b, False)
            for o in P: o.hide_render = True
        json.dump(dict(look=look, px=px, box=J), open(os.path.join(out, 'mirror.json'), 'w')); print('## done', flush=True); os._exit(0)
    # one thing alone, see-through
    for o in walls + street_: o.visible_camera = False
    for o in tubes: o.hide_render = True
    for k in L_: lamps(k, 0.)
    H, Y0 = 134., 2.; ONE = gas('one', A)
    for c in '0123456789':
        if not (want('n' + c) or want('k' + c)): continue
        part('fig' + c); w = FIG[c][0] * H; [pipe_([(p[0] * H - w / 2, Y0 - H / 2 + p[1] * H) for p in S], 6.3, ONE, Z, clips=(.2, .5, .8), sm=5. if c == '1' else 3.6) for S in FIG[c][1]]; part('')
        mine = [o for o in col.objects if who(o) == 'fig' + c]; b = (-math.ceil(w / 2 + 16), -84, math.ceil(w / 2 + 16), 88)
        for v, k in (('n', 1.), ('k', 0.)): level(ONE, k); want(v + c) and shot(v + c, b, True)
        for o in mine: o.hide_render = True
    COL = [o for o in tubes if who(o) == 'colon']
    for o in COL: o.hide_render = False; o.visible_camera = True
    bb = [(o.matrix_world @ Vector(c)) / U for o in COL for c in o.bound_box]; b = (math.floor(min(v.x for v in bb)) - 3, math.floor(min(v.y for v in bb)) - 3, math.ceil(max(v.x for v in bb)) + 3, math.ceil(max(v.y for v in bb)) + 3)
    for v, k in (('n10', 1.), ('k10', 0.)): level(COLON, k); want(v) and shot(v, b, True)
    for o in COL: o.hide_render = True
    # the small signs: all thin tubes left of their words
    fact = [o for o in tubes if not who(o) and not any(m == 'warm' for m in mats(o))]; cen = lambda o: sum(((o.matrix_world @ Vector(c)) / U for c in o.bound_box), Vector()) / 8
    for f, (x0, y0) in SIGNS_AT.items():
        if not (want(f) or want(f[:3] + '*')): continue
        S = [o for o in fact if abs(cen(o).x - x0) < 17 and abs(cen(o).y - y0) < 19]
        for o in S: o.hide_render = False; o.visible_camera = True
        level(HEART, 1.)
        for v, a, b_ in ((('mana', .95, 0.), ('manb', 0., .95)) if f == 'man' else ((f, .95, 0.),)): level(LEGA, a); level(LEGB, b_); shot(v, (round(x0) - 20, round(y0) - 21, round(x0) + 20, round(y0) + 21), True)
        for o in S: o.hide_render = True
    json.dump(dict(look=look, px=px, box=J, signs={k: list(v) for k, v in SIGNS_AT.items()}), open(os.path.join(out, 'neon.json'), 'w')); print('## done', flush=True); os._exit(0)


SIGNS_AT = {}
if 'ONLY' in globals():
    build_scene = build

    def build(): build_scene(); apart()
