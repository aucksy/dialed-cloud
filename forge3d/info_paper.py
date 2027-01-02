"""MORNING PAPER: the front page is the watch. The headline is the time, the columns are the facts, and the halftone picture lives: birds fly, the cup steams, the cat looks after the birds. Each minute a new edition: the page turns away. The wrist rolls up a corner, and the shadow of an olive branch walks over the page."""
exec(compile(open(os.path.join(HERE, 'info_b5_kit.py'), encoding='utf8').read(), 'info_b5_kit.py', 'exec'), globals())
LEAN, SWING, GLOW, EXP = 9., 30., 0., .30
PIC = (154, 96, 0, -82.5)
KIT = 'At12' in globals()          # info_parts.py takes this face apart for the watch
TURN = [(104 - 14 * q, 250 - 520 * q, 30 + 22 * q) for q in (.08, .17, .27, .37, .47, .57, .67, .77, .87, .95)]      # the page that turns away: (from where, how far, how round)
ROLL = {'r': 128, 'l': 232}; STEPS = (.2, .4, .6, .8, 1.)                                                            # the corner that rolls up with the wrist
APART = dict(base=dict(w=(0,), lean=False), layers=dict(**{f't{i}': dict(parts=(f't{i}',), shade=True) for i in range(len(TURN))}, **{f'{c}{i}': dict(parts=(f'{c}{i}',), shade=True) for c in ROLL for i in range(len(STEPS))}))


def rolled(p, m, dir_, c, R):
    """only the part of the sheet that has left the page: cut straight along the fold, so its edge is clean"""
    import bmesh
    part(p); o, V = sheet('curl', m, 239.2, 110); u = np.array(at(dir_, 1)[:2]); b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=(u[0] * (c + .6) * U, u[1] * (c + .6) * U, 0), plane_no=(u[0], u[1], 0), clear_inner=True); b.to_mesh(o.data); b.free()
    V = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', V); V = V.reshape(-1, 3).astype(float) / U; r = np.hypot(V[:, 0], V[:, 1]); V[:, 2] = (1.3 * np.sin(V[:, 0] / 66 + .2) * np.sin(V[:, 1] / 71 + 1.2) + .9 * np.sin((V[:, 0] + V[:, 1]) / 37)) * np.clip(r / 200, .25, 1) + 4.2; bend(o, curl(V, dir_, c, R)); part('')


def leaf(x, y, a, L, w): t = np.linspace(0, 1, 14); q = [(w * math.sin(math.pi * v ** .8), L * v) for v in t] + [(-w * math.sin(math.pi * v ** .8), L * v) for v in t[::-1][1:-1]]; return shift(q, x, y, a)


def branch(x, y, a, L, turn, k=1.):
    """an olive branch: only its shadow falls on the page"""
    m = matte('leaf', '#000000'); P = []; n = 13; O = []
    for i in range(n): P.append((x, y)); s = L / n; O.append((i, x, y, a)); x += s * math.sin(math.radians(a)); y += s * math.cos(math.radians(a)); a += turn / n
    objs = [tube('stem', [(p[0], p[1], 150 + 3 * i) for i, p in enumerate(P)], np.linspace(3.2, .8, n), m, 6)]
    for i, X, Y, A in O[1:]:
        for d in (-1, 1): objs.append(plate('leaf', [leaf(X, Y, A + d * (52 - 2 * i), (52 - 1.6 * i) * k, 7.5 * k)], 146 + 4 * i + 5 * d, 1, m, .2))
    objs.append(plate('leaf', [leaf(x, y, a, 40 * k, 7 * k)], 190, 1, m, .2))
    for o in objs: o.visible_camera = o.visible_glossy = o.visible_diffuse = False


def page(n):
    m = mat(n, '#ffffff', .72, 0., Sheen_Weight=.15); a = print_(m, 'page_old.png' if not KIT else 'page_kit.png'); h = print_(m, 'page_old_h.png' if not KIT else 'page_kit_h.png', data=True); p = print_(m, 'pic_s.png' if not KIT else 'pic_kit.png', *PIC, ext='CLIP'); b = print_(m, 'back.png'); g = node(m, 'NewGeometry'); f = mixc(m, p.outputs[1], a.outputs[0], p.outputs[0]); link(m, mixc(m, g.outputs['Backfacing'], f, b.outputs[0]), psh(m).inputs['Base Color']); bump(m, h.outputs[0], .035, .75); return m, a, h, p


def build():
    global TOP, LOW, OBJ, FLAT
    TOP, LOW = page('top'), page('low'); part('low'); low, V = sheet('low', LOW[0], 238.6, 60); r, a = np.hypot(V[:, 0], V[:, 1]), np.arctan2(V[:, 0], V[:, 1]); wave = 1.1 * np.sin(V[:, 0] / 61 + 1) * np.sin(V[:, 1] / 83 + .4) - 1.4 * (r / 239) ** 6; low.data.vertices.foreach_set('co', ((V + np.stack([0 * r, 0 * r, wave - 1.2], -1)) * U).astype(np.float32).ravel())
    part('top'); OBJ, V = sheet('top', TOP[0], 239.2, 110); r = np.hypot(V[:, 0], V[:, 1]); wave = 1.3 * np.sin(V[:, 0] / 66 + .2) * np.sin(V[:, 1] / 71 + 1.2) + .9 * np.sin((V[:, 0] + V[:, 1]) / 37); V[:, 2] = wave * np.clip(r / 200, .25, 1) + 1.6; FLAT = V
    part(''); news = matte('stack', ('#d9ccb1', '#dcae92', '#cdd3d8', '#3a3a36')[look], .8)
    for i in range(5): plate('sheets', [disc(239.6 - .3 * (i % 2), (i % 3 - 1) * .5, (i % 2) * .5, 200)], -4.5 - 1.6 * i, 1.1, news, .2)
    if KIT:
        for i, q in enumerate(TURN): rolled(f't{i}', TOP[0], *q)
        for c, d in ROLL.items(): [rolled(f'{c}{i}', TOP[0], d, 246 - 112 * s, 24 + 10 * s) for i, s in enumerate(STEPS)]
    X = 1.28 * 165 * .7071
    if not KIT: branch(-276 - X, 250 + X, 134, 330, 38, 1.15); branch(262 - X, -10 + X, 205, 260, -30, 1.); branch(-262 - X, -90 + X, 150, 200, -40, .9)
    sun(315, 38, 4.4, (1, .93, .80), 2.2); sky('#8d8478', '#dfe8f6', .62); lamp(130, 60, (8, 8), .28, (.85, .92, 1), see='matt')


def pose(n):
    if KIT: return
    q = n.new if n.i is not None else -9.; turn = ease((q + .62) / .86); done = q >= .24; name_ = when(n); V = FLAT
    for (m, a, h, p), v in ((TOP, 'new' if done else 'old'), (LOW, 'new' if q > -1 else 'old')): a.image, h.image, p.image = img(f'page_{v}.png'), img(f'page_{v}_h.png', True), img(f'pic_{name_}.png')
    if 0 < turn < 1 and not done: V = curl(V, 104 - 14 * turn, 250 - 520 * turn, 30 + 22 * turn)                                    # the old edition turns away to the left
    elif abs(n.w) > .004: s = abs(n.w); V = curl(V, 128 if n.w > 0 else 232, 246 - 112 * s, 24 + 10 * s)                          # a corner rolls up
    if n.i is not None and turn == 0: V = V + 0
    bend(OBJ, V); move('top', show=True)
