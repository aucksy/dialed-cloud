"""BAROGRAPH: a weather writer of white enamel and polished brass. The drum turns with the hours; the violet line on its paper is the temperature of the day, the pen stands at now. The time is black enamel on a white plate, below it three small instruments. The wrist rolls the drum, the pen swings, all pointers jump and settle. A new minute: the pen lifts and the drum whirls round once."""
LEAN, SWING, GLOW, EXP = 9., 40., .2, .45
WHITE, BLACK, ACC = [('#f7f3ea', '#111114', '#5a1fa8'), ('#1c2740', '#f3ead6', '#c2562c'), ('#e4efe9', '#10231e', '#a3182c'), ('#f5e3e4', '#2a1220', '#1d2a5c')][look]
METAL = [(1., .76, .38), (1., .64, .44), (.92, .92, .94), (1., .70, .50)][look]; RD, YD, HD = 238., 128., 144.
DIALS = [('heart', 'heart', '68', -117, -113, (68 - 40) / 120), ('steps', 'steps', '6432', 0, -164.5, .64), ('battery', 'battery', '78', 117, -113, .78)]

KIT = 'At12' in globals()          # info_parts.py takes this face apart for the watch
PH = 4                                                      # the milled ring and the teeth in four places of one step: the drum turns
def digit(d, x, y): global TAG; text(str(d), x, y, 11.6, 137, bpy.data.materials['black'], 'bodonimoda_600', .9, .7, .25)
APART = dict(base=dict(w=(0, -1, 1), lean=False), figures=dict(make=digit, at=[(-133, -9), (-57, -9), (57, -9), (133, -9)]), layers=dict(**{f'{p}{k}': dict(parts=(f'{p}{k}',)) for p in ('head', 'teeth') for k in range(PH)}, clip=dict(parts=('clip',)), colon=dict(parts=('colon',), shade=True), arm=dict(parts=('arm',), shade=True), tag=dict(parts=('tag',), shade=True), heart=dict(parts=('n_heart',), shade=True), steps=dict(parts=('n_steps',), shade=True), battery=dict(parts=('n_battery',), shade=True)))


def drum(n, m, r, y0, y1, seg=720):
    """a cylinder that stands upright behind the face, its axis = y at z -r; the print goes once round it"""
    a = np.linspace(-np.pi, np.pi, seg + 1); V = np.array([(r * math.sin(t), y, r * math.cos(t) - RD) for y in (y0, y1) for t in a]); j = np.arange(seg); F = np.stack([j, j + 1, j + 2 + seg, j + 1 + seg], -1); o = mesh(n, V, F, m, 0); me = o.data; k = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', k); uv = np.stack([np.tile(np.linspace(0, 1, seg + 1), 2), np.repeat([0., 1.], seg + 1)], -1); u = me.uv_layers.new(name='uv'); u.data.foreach_set('uv', uv[k].astype(np.float32).ravel()); return o


def ribbed(n, m, y0, y1, teeth, d, r=RD, flat=.5):
    """a ring with upright teeth round the drum"""
    P = []
    for i in range(teeth):
        for f, h in ((0, 0), (.12, .8), (.2, 1), (.2 + flat * .6, 1), (.28 + flat * .6, .8), (.4 + flat * .6, 0)): t = 2 * math.pi * (i + f) / teeth; q = r + d * h; P.append((q * math.sin(t), q * math.cos(t) - RD))
    P = np.array(P); k = len(P); ys = [(y0, .97), (y0 + 1.2, 1), (y1 - 1.2, 1), (y1, .97)]; V = np.concatenate([np.stack([P[:, 0] * (1 if s == 1 else (1 - 1.2 / r)), np.full(k, y), (P[:, 1] + RD) * (1 if s == 1 else (1 - 1.2 / r)) - RD], -1) for y, s in ys]); i, j = np.meshgrid(np.arange(3), np.arange(k), indexing='ij'); j2 = (j + 1) % k; return mesh(n, V, np.stack([i * k + j, i * k + j2, (i + 1) * k + j2, (i + 1) * k + j], -1).reshape(-1, 4), m, 30)


def roll(p, a):
    """turn the part p round the axis of the drum: a > 0 moves the front to the right"""
    c = Vector((0, 0, -RD)) * U; M = Matrix.Translation(c) @ Matrix.Rotation(math.radians(a), 4, 'Y') @ Matrix.Translation(-c)
    for o in of(p): o.matrix_world = M @ _first.setdefault(o.name, o.matrix_world.copy())


def build():
    global PEN; PEN = json.load(open(os.path.join(prep, 'pen.json')))['y'] + YD
    brass, soft, dark = metal('brass', METAL, .13), brushed('soft', METAL, .26, False, .15), matte('dark', '#191512', .7); enamel = mat('enamel', WHITE, .3, 0., Coat_Weight=1., Coat_Roughness=.04, Coat_IOR=1.6, Subsurface_Weight=.0); black = mat('black', BLACK, .2, 0., Coat_Weight=1., Coat_Roughness=.03, Coat_IOR=1.6); blue = metal('blue', (.05, .13, .50) if look != 1 else (1., .6, .4), .16)
    paper = mat('paper', '#ffffff', .62, 0., Sheen_Weight=.1); c, i = node(paper, 'UVMap'), node(paper, 'TexImage', extension='REPEAT', interpolation='Cubic'); i.image = bpy.data.images.load(os.path.abspath(os.path.join(prep, 'strip.png' if not KIT else 'strip_kit.png'))); link(paper, c.outputs[0], i.inputs[0]); link(paper, i.outputs[0], psh(paper).inputs['Base Color'])
    plate('back', [disc(239)], -240, 4, dark, .3)
    part('drum'); drum('paper', paper, RD, YD - HD / 2, YD + HD / 2)
    if KIT: silver, hard = brushed('silver', (.95, .95, .95), .26, False, .15), metal('hard', (.95, .95, .95), .13)          # the watch gives them the colour of the look
    for k in range(PH if KIT else 1):
        if KIT: part(f'head{k}')
        ribbed('head', soft if not KIT else silver, YD + HD / 2 - .5, 238, 90, 3.2, RD + .8, .55)
        if KIT: roll(f'head{k}', 4. * k / PH)
    if KIT: part('')
    drum('bandtop', brass, RD + 2.2, YD + HD / 2 - 3, YD + HD / 2 + 1.5); drum('bandlow', brass, RD + 2.2, YD - HD / 2 - 1.5, YD - HD / 2 + 2)
    if KIT: part('clip')
    for a, w in ((60, 9),): t = np.radians(np.linspace(a - w / 2, a + w / 2, 12)); V = np.array([((RD + 2.6) * math.sin(q), y, (RD + 2.6) * math.cos(q) - RD) for y in (YD - HD / 2, YD + HD / 2) for q in t]); j = np.arange(11); mesh('clip', V, np.stack([j, j + 1, j + 13, j + 12], -1), brass if not KIT else hard, 0)                      # the brass strip that holds the paper
    for k in range(PH if KIT else 1):
        part(f'teeth{k}' if KIT else 'teeth'); ribbed('teeth', brass if not KIT else hard, 46.5, YD - HD / 2 - 1.5, 100, 7, RD - 1, .35)
        if KIT: roll(f'teeth{k}', 3.6 * k / PH)
    # the white plate with the time
    part(''); a = np.linspace(-79.2, 79.2, 200); R = 231; low = [(R * math.cos(math.radians(t)), R * math.sin(math.radians(t))) for t in np.linspace(-191.1, 11.1, 260)]; P = [(p[0], min(44.5, p[1])) for p in low]; holes = [disc(52.7, x, y, 200) for *_, x, y, _ in DIALS]; plate('face', [P] + holes, 0, 12, enamel, 2.6, 6); plate('foot', [P], -12, 8, dark, .3); plate('trim', [[(-226, 44.2), (226, 44.2), (226, 48.6), (-226, 48.6)]], 4, 11, brass, 1.8)
    for k, (t, x) in enumerate(() if KIT else zip('1008', (-133, -57, 57, 133))):
        for v, s in (('old', t), ('new', '9')) if k == 3 else (('', t),): part(f'd{k}{v}'); text(s, x, -9, 11.6, 137, black, 'bodonimoda_600', .9, .7, .25)
    part('colon'); [plate('colon', [disc(8.2, 0, y, 60)], 11.4, 2.2, black, .9) for y in (18, -36)]
    part('')
    if not KIT: text('WED 17 JUN', 0, -78, 11.8, 25, black, 'jost_600', .3, .12)
    for n, s, t, x, y, k in DIALS:
        lathe('floor', [(50.5, 5), (0, 5.6)], enamel, 200, 30, (x, y)); lathe('rim', [(46.8, 5), (47.8, 9), (49.6, 14.2), (51.8, 15.8), (54, 14.8), (55, 11.5)], brass, 240, 0, (x, y))
        for q in range(25): plate('tick', [shift(rr(1.5 if q % 6 == 0 else .8, 6 if q % 6 == 0 else 3.6, .3, 0, 43.4 if q % 6 == 0 else 44.4), x, y, -135 + 270 * q / 24)], 5.2, .35, black, .08)
        sign(s, x, y + 19.5, 5.4, 21 if n != 'heart' else 22, mat('red', '#c3122c', .25, 0., Coat_Weight=1.) if n == 'heart' else black, .8, .2) if not KIT else 0; text(t if not KIT else ' ', x, y - 10, 5.5, 40 if len(t) < 3 else 33, black, 'jost_600', .25, .1); part(f'n_{n}'); plate('needle', [[(x - 4.6, y + 32), (x + 4.6, y + 32), (x, y + 45)]], 8, 1.6, blue if n != 'heart' else mat('redn', '#c3122c', .2, .3, Coat_Weight=1.), .6); part('')
    # the pen: a post, a long thin arm, a small silver ink cup; on the post an enamel tag with the temperature of now
    X, Y = -150, 88; part('arm'); tx, ty_ = RD * math.sin(math.radians(-18.5)), PEN; tz = RD * math.cos(math.radians(-18.5)) - RD; q = np.linspace(0, 1, 30)[:, None]; A = np.array((X, Y, 17.)) * (1 - q) + np.array((tx, ty_, tz + 5)) * q; A[:, 2] += 9 * np.sin(np.pi * q[:, 0]); tube('arm', A, np.linspace(2.5, 1.2, 30), blue, 12); steel = metal('steel', (.9, .9, .92), .12); d = np.array((tx - X, ty_ - Y)); d /= np.linalg.norm(d); e = np.array((-d[1], d[0])); plate('cup', [[tuple(np.array((tx, ty_)) + d * a_ + e * b_) for a_, b_ in ((2.5, 0), (-7, 5.5), (-15, 5.5), (-15, -5.5), (-7, -5.5))]], tz + 2.5, 7, steel, 1.6); ball('ink', (tx + d[0] * 1.5, ty_ + d[1] * 1.5, tz + 1.2), 2., gloss('ink', ACC, .03))
    part('tag'); lathe('post', [(9, -80), (9, 14)], brass, 60, 30, (X, Y)); plate('tagrim', [rr(80, 40, 19.9, X, Y, 24)], 21, 5, brass, 1.8); plate('tag', [rr(72.5, 32.5, 16.2, X, Y, 24)], 22, 5.4, matte('tagw', WHITE, .5), 1.6); text('21°' if not KIT else ' ', X + 2, Y - .5, 27.8, 32, matte('tagb', BLACK, .6), 'jost_600', .25, .1)
    part(''); bz = lathe('bezel', [(229.5, -40), (229.5, 15), (230.6, 20), (233, 23.5), (236.4, 24), (239.4, 21), (240.8, 15), (241, -40)], brass, 480, 0); bz.visible_shadow = False
    studio(.95, 13, (1, .965, .91), 46)


def pose(n):
    if KIT: return
    q = n.new if n.i is not None else -9.; w = late(n, .10); whirl = 360 * ease((q + .62) / .74); lift = ease((q + .74) / .14) * (1 - ease((q - .12) / .18)); shake = .35 * math.sin(n.t * 23) * math.sin(n.t * 7.1) if n.i is not None else 0.
    roll('drum', -whirl + 21 * w); roll('teeth', -(n.tick + ease(n.f / .14)) * 6 - whirl + 21 * w)
    swing = 9 * late(n, .16) + shake + 5 * lift + 5 * spring(q - .2, 3., 5.); move('arm', a=-swing, about=(-150, 88, 0), z=9 * lift + 3 * abs(w)); move('tag', a=-3 * late(n, .22), about=(-150, 88, 0))
    for k, (p, s, t, x, y, f) in enumerate(DIALS): a = -135 + 270 * f + 34 * late(n, .08 + .06 * k) + (7 * n.pulse if p == 'heart' and n.i is not None else 0.) + 14 * spring(q - .05 * k, 2.6, 3.4); move(f'n_{p}', a=a, about=(x, y, 0))
    down, rise = ease((q + .08) / .08), ease((q + .05) / .12); move('d3old', z=-2.6 * down, show=q < 0); move('d3new', z=-2.6 * (1 - rise), show=q >= 0)
