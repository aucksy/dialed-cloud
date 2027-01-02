"""STONE GARDEN: a raked garden of white gravel from above in the morning. Eight flat river stones carry the facts in gold leaf; black lacquer hands, brass pins; a ladybird walks round once a minute; the shadow of a maple branch moves over the white; on the wrist the sun goes round and all shadows swing."""
import json
exec(open(os.path.join(HERE, 'info_b3kit.py'), encoding='utf8').read(), globals())
LEAN, SWING, GLOW, EXP = 5., 52., .0, .0
LAC, BUGC, LEAFC, SUNC = [('#120d0c', '#d3200f', '#c8200f', (1, .93, .80)), ('#e9e2d2', '#e23a1a', '#e2661a', (.96, .95, 1.)), ('#14202c', '#d3200f', '#a81c2a', (1, .90, .74)), ('#0f1722', '#e0a11a', '#d8a31c', (.92, .95, 1.))][look]
TONE = ['#37393a', '#39423b', '#45413c', '#4a3a36', '#333536', '#424444', '#363736', '#474440']
FACTS = [(None, 'WED 17', 32), ('sun', '21°', 36), ('battery', '78%', 34), ('heart', '68', 37), ('steps', '6,432', 37), ('mail', '2', 37), ('event', '12:30', 35), ('drop', '10%', 34)]
HT = 13.
PARTS = 'ONLY' in globals()                                                          # info_parts.py takes it apart: then the sun throws no shadow of stones, bars and branch on the gravel (the watch moves those shadows itself); t = 1000: no sun at all = what lies in the shade
APART = dict(live=('facts',), base=dict(w=()), layers=dict(sand=dict(parts=('ground',), cast=('stones', 'marks'), w=(0, -1, 1), lean=False), dusk=dict(parts=('ground',), cast=('stones', 'marks'), t=1000., lean=False), stones=dict(parts=('stones', 'marks'), behind=('ground',), w=(0, -1, 1), lean=False), leaf=dict(parts=('leaf',), lean=False), hub=dict(parts=('hub',), lean=False), branch=dict(parts=('branch',), wide=1.5, lean=False)), turn=dict(hour=8, min=8, bug=8))


def riverstone(n, c):
    m = mat(n, c, .34, 0., Coat_Weight=.35, Coat_Roughness=.18); q, t, r, w = node(m, 'TexCoord'), node(m, 'TexNoise'), node(m, 'ValToRGB'), node(m, 'TexNoise'); t.inputs['Scale'].default_value, t.inputs['Detail'].default_value, t.inputs['Roughness'].default_value = 11., 14., .80; link(m, q.outputs['Object'], t.inputs['Vector']); e = r.color_ramp.elements; a = np.array(hexc(c)[:3]); e[0].position, e[1].position = .32, .72; e[0].color, e[1].color = (*(a * .60), 1), (*(a * 1.9), 1); link(m, t.outputs[0], r.inputs[0]); link(m, r.outputs[0], psh(m).inputs['Base Color'])
    w.inputs['Scale'].default_value, w.inputs['Detail'].default_value = 45., 6.; link(m, q.outputs['Object'], w.inputs['Vector']); bump(m, w.outputs[0], .006, .35); return m


def maple(k, x, y, z, a, m, curl=2.2, vein=None, up=1):
    """a leaf of the red maple: seven points, a stalk, a soft bend"""
    T = [(0, 1.), (40, .93), (82, .74), (127, .40)]; P = []
    side = []
    for i, (b, L) in enumerate(T):
        v0 = (b + (T[i - 1][0] if i else -40)) / 2; v1 = (b + T[i + 1][0]) / 2 if i < 3 else 158; w0, w1 = .30 if i < 3 else .24, (.30, .28, .22, .13)[i]
        if i: side += [(v0, w0)]
        side += [(b - 13 * (1 if i else 0) - (0 if i else -.01), L * .58), (b - 9, L * .60), (b - 6, L * .80), (b, L), (b + 6, L * .80), (b + 9, L * .60), (b + 13, L * .58)] if i else [(0, 1.), (6, .80), (9, .62), (13, .58)]
    side += [(158, .12), (180, .10)]; full = side + [(-b, r) for b, r in side[1:-1]][::-1]; Q = [at(b, r * k)[:2] for b, r in full]; n = 12; V, F = [], []; c = len(Q)
    for j in range(n):
        s = 1 - j / n
        for i, p in enumerate(Q): r = math.hypot(*p) * s; V.append((p[0] * s, p[1] * s, curl * (r / k) ** 2 * up + .5 * math.sin(i * .9) * s))
    for j in range(n - 1): F += [(j * c + i, j * c + (i + 1) % c, (j + 1) * c + (i + 1) % c, (j + 1) * c + i) for i in range(c)]
    r = np.array(V); A = math.radians(-a); R = np.array([[math.cos(A), -math.sin(A), 0], [math.sin(A), math.cos(A), 0], [0, 0, 1]]); mesh('leaf', r @ R.T + (x, y, z), F, m, 0); pt = lambda p, h: tuple(R @ np.array([p[0], p[1], h]) + (x, y, z)); tube('stalk', [pt((0, 0), .4), pt((.02 * k, -.5 * k), 1.6), pt((.12 * k, -.95 * k), .8)], .035 * k, vein or m, 8)
    if vein:
        for b, L in [(0, .93), (40, .86), (-40, .86), (82, .68), (-82, .68), (127, .34), (-127, .34)]: tube('vein', [pt(at(b, L * k * q)[:2], curl * (L * q) ** 2 + .35) for q in np.linspace(0, 1, 6)], np.linspace(.028, .008, 6) * k, vein, 6)


def moss(C):
    """low soft cushions of moss: 9,000 tiny tips, dark at the foot, lighter on the top, thin at the edge"""
    g = np.random.default_rng(4); c = np.array([at(a, r)[:2] for a, r, *_ in C]); R = np.array([q[2] for q in C]); H = np.array([q[3] for q in C]); p = g.uniform(-34, 34, (26000, 2)) + c[g.integers(0, len(C), 26000)]; d = np.sqrt(((p[:, None] - c[None]) ** 2).sum(-1)) / R; h = (H * np.sqrt(np.clip(1 - d ** 2, 0, 1))).max(1); m = d.min(1); keep = (np.hypot(*p.T) < 242) & (m < 1.12 + g.normal(size=len(p)) * .07) & (g.random(len(p)) < np.clip((1.25 - m) / .4, .1, 1)); p, h, m = p[keep][:9000], h[keep][:9000], m[keep][:9000]
    n, k = 6, 4; u, v = np.meshgrid(np.linspace(0, 2 * np.pi, n, endpoint=False), np.linspace(0, np.pi, k)); S = np.stack([np.sin(v) * np.cos(u), np.sin(v) * np.sin(u), 1.5 * np.cos(v)], -1).reshape(-1, 3); i, j = np.meshgrid(np.arange(k - 1), np.arange(n), indexing='ij'); j2 = (j + 1) % n; F = np.stack([i * n + j, (i + 1) * n + j, (i + 1) * n + j2, i * n + j2], -1).reshape(-1, 4); kind = g.choice(3, len(p), p=[.45, .33, .22]); s = g.uniform(.5, .95, len(p)) * np.clip(1.35 - .5 * m, .6, 1.2); z = h + .8 + g.uniform(-.5, .5, len(p))
    for q, col_ in enumerate(('#46521f', '#5b6628', '#333f17')): w = np.flatnonzero(kind == q); V = S[None] * s[w][:, None, None] + np.column_stack([p[w], z[w]])[:, None]; mesh('moss', V.reshape(-1, 3), (F[None] + (np.arange(len(w)) * len(S))[:, None, None]).reshape(-1, 4), matte(f'moss{q}', col_, .95, .4), 0)


def gravel(m):
    global GH, GI, GO, GR; h = np.load(os.path.join(prep, 'gravel.npy')); N = len(h); v = ((np.arange(N) + .5) / N - .5) * 500; X, Y = np.meshgrid(v, v); keep = X * X + Y * Y < 247 ** 2; I = np.full((N, N), -1, np.int32); I[keep] = np.arange(keep.sum()); V = np.stack([X[keep], Y[keep], h[keep]], -1); q = np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]], -1).reshape(-1, 4); q = q[(q >= 0).all(1)]; GO = mesh('gravel', V, q, m, 0); GR = np.hypot(V[:, 0], V[:, 1]); GH = V.astype(np.float32); print('gravel', len(V))


def build():
    global FRESH; FRESH = False; gm = mat('gravel', '#efe9de', .82, 0.); picture(gm, 'gravel.png', 500); part('ground'); gravel(gm); brass = metal('brass', (.93, .66, .28), .20); gold = metal('leaf gold', (1., .76, .36), .26); noise(gold, 26., 4., (1, 1, 1), .006, .35); psh(gold).inputs['Emission Color'].default_value = hexc('#e8a93e'); psh(gold).inputs['Emission Strength'].default_value = .42
    O = json.load(open(os.path.join(prep, 'stones.json')))
    for i, (P, (s, t, size)) in enumerate(zip(O, FACTS)):
        P = np.array(P); c = P.mean(0); m = riverstone(f'stone{i}', TONE[i]); w = np.ptp(P, 0) / 2
        ins = lambda d: c + (P - c) * (1 - d / np.hypot(*(P - c).T))[:, None]; H = [(2.0, -2), (.4, 1.5), (0, 4), (.5, 7), (1.8, 9.4), (3.8, 11.2), (6.4, 12.3), (9.5, 12.8)]; part('stones'); loft(f'stone{i}', [(ins(d), z * 1.35) for d, z in H], m, .0, 6, 0); top = 17.28; part('facts')
        G = glyphs(t, c[0], c[1] + (0 if s is None else -12.5), size, 'jost_600'); plate('words', G, top - .8, 1.25, gold, .3, 2)
        if s: plate('sign', [shift(p, c[0], c[1] + 18, 0, 22) for p in SIGNS[s]], top - .8, 1.25, gold, .3, 2)
    part('marks')
    # the hours: twelve brass bars in the smooth ring, the minutes: small black pebbles
    peb = mat('pebble', '#17181a', .3, 0., Coat_Weight=.4)
    for i in range(60):
        a = i * 6
        if i % 5: ball('peb', (*at(a, 122)[:2], 2.6), 1.75, peb, (1, 1, .8), seg=14)
        else: plate('bar', [shift(rr(4.6, 16, 2.2), *at(a, 122)[:2], a)], 0, 5.2, brass, 1.6, 4)
    # moss at the lower left edge
    part('ground'); moss([(238, 240, 21, 6.5), (228, 243, 15, 5), (247, 246, 13, 4.5), (220, 246, 11, 3.6), (233, 224, 9, 3.4), (252, 249, 9, 3)])
    red = mat('maple', LEAFC, .42, 0., Sheen_Weight=.3, Subsurface_Weight=.0); noise(red, 9., 5., (1, 1, 1), .012, .4); vein = matte('vein', '#7d0f0a', .5); part('leaf'); maple(32, 0, 0, 0, 0, red, 4.6, vein)
    # the ladybird
    part('bug'); bc = gloss('bug', BUGC, .04); bk = gloss('black', '#0b0b0c', .1); ball('body', (0, 0, 2.6), 5.8, bc, (1, 1.12, .72), seg=32); ball('head', (0, 6.4, 2.2), 2.8, bk, (1.1, .8, .8), seg=20); plate('seam', [rr(.6, 12, .2, 0, -.3)], 6.0, .95, bk, .1)
    for x, y in ((2.5, 2.5), (-2.5, 2.5), (2.9, -2.1), (-2.9, -2.1)): ball('dot', (x, y, 2.6 + 4.2 * math.sqrt(max(0, 1 - (x / 5.8) ** 2 - (y / 6.5) ** 2)) - .3), 1.25, bk, (1, 1, .5), seg=12)
    for u in (-1, 1):
        for y, e in ((3, 5), (0, 0), (-3, -4.6)): tube('leg', [(u * 4, y, 2), (u * 7.2, e, 2.4), (u * 8., e * 1.15, 0)], .42, bk, 6)
    # the hands: black lacquer with a brass line and a brass end
    lac = gloss('lacquer', LAC, .03)
    for p, L, w, z in (('hour', 80, 16, 9.5), ('min', 120, 13.5, 14.5)):
        part(p); T = [(-w / 2 * .82, -24), (w / 2 * .82, -24), (w / 2, 0), (w / 2 * .86, L - 8), (w * .1, L), (-w * .1, L), (-w / 2 * .86, L - 8), (-w / 2, 0)]; P = roundpoly(T, [4, 4, 2, 6, 1, 1, 6, 2], 9); plate(p, [P], z, 4., lac, 1.7, 5); plate('line', [rr(w * .15, L * .52, w * .07, 0, L * .62)], z + 3.4, .95, gold, .25, 2)
    part('hub'); lathe('hub', [(13, 13), (13, 20), (12.4, 21), (11.4, 21.2), (11, 20.6)], brass, 96); lathe('pebble', [(11.2, 20)] + [(11.2 * math.cos(t), 20.4 + 3.6 * math.sin(t)) for t in np.linspace(.05, 1.57, 14)], lac, 96, 0); ball('dot', (0, 0, 23.6), 2.6, gold, (1, 1, .5), seg=20)
    # the branch that is only seen as a shadow
    part('branch'); bl = matte('branch', '#000000'); g = np.random.default_rng(12); tube('twig', [(-330, 40, 0), (-230, 62, 0), (-165, 44, 6), (-110, 58, 2)], [4, 3, 2, 1], bl, 6); tube('twig', [(-230, 62, 0), (-190, 105, 4), (-140, 128, 4)], [2.5, 1.7, .8], bl, 6)
    for x, y, k, a in ((-122, 56, 34, 70), (-160, 22, 30, 140), (-188, 78, 33, 10), (-140, 134, 34, 50), (-196, 128, 32, -30), (-222, 34, 24, 170), (-236, 92, 25, -10), (-262, 60, 26, 80)): maple(k, x, y, g.uniform(-8, 8), a, bl, 2)
    for o in of('branch') if not PARTS else (): o.visible_camera = o.visible_glossy = o.visible_diffuse = False
    part(''); sky(('#93a3bd', '#59657c', '#a99a88', '#8a94a8')[look], ('#dfe9f6', '#aebfd8', '#f3e6cf', '#e4ecf6')[look], .72); global SUN; SUN = sun(318, 35, 4.2, SUNC, 1.2)
    if PARTS:
        c = bpy.data.collections.new('blockers'); [c.objects.link(o) for o in col.objects if o.type in ('MESH', 'CURVE') and o.name.split('|')[0] not in ('stones', 'marks', 'branch')]; SUN.light_linking.blocker_collection = c


def pose(n):
    global FRESH; SUN.data.energy = 0. if n.t >= 1000 else 4.2; t = n.t; a = n.second; i = n.i; w = n.w; st = n.minute if n.new < 0 else 54. - 6 * (1 - ease(n.new / .35)) + .7 * spring(n.new - .3, 2.2, 6.) if n.i is not None else n.minute
    if n.i is not None and n.new < 0: st = 48.
    if n.i is None: st = n.M * 6. if n.minute else 0.                              # info_parts.py: all hands at 12
    move('hour', n.hour); move('min', st); r = 224; x, y = at(a, r)[:2]; ph = t * 2.2 * math.pi if not PARTS else 0.; on = math.exp(-((((a - 236 + 180) % 360) - 180) / 9.) ** 2); move('bug', a + 90 + 7 * math.sin(ph), x, y, 1.6 + .25 * abs(math.sin(ph)) + 5.5 * on)
    move('leaf', -38 + 16 * late(n, .25) + 1.2 * math.sin(t * 1.12), *(lambda p: (p[0] + 9 * late(n, .25), p[1] - 2.5 * late(n, .25)))(at(247, 201)), 4.6); q = 2 * math.pi * (i if i is not None else 0) / 112; move('branch', 1.4 * math.sin(q), 4 * math.sin(q + .6), 3 * math.sin(2 * q), 92, about=(-330, 40))
    # the new minute: a fresh wave runs out through the raked lines
    k = n.new if i is not None else -1
    if 0 <= k < 1.7: V = GH.copy(); R = 10 + 150 * ease(k / 1.7) ** .9; V[:, 2] += 6. * (1 - k / 1.7) ** .6 * np.exp(-((GR - R) / 8.) ** 2) * (GR < 150); wr(V); FRESH = True
    elif FRESH: wr(GH); FRESH = False


def wr(V): GO.data.vertices.foreach_set('co', (V * U).ravel()); GO.data.update()
