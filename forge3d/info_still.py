"""STILL, second try: a hand-made bowl of burnt clay with a golden lip, full of black water. The evening sky, the moon and a branch in blossom lie in it. A drop falls each second; its rings run out and break the picture. Golden hands float over it and see themselves in the water."""
exec(open(os.path.join(HERE, 'info_r4kit.py'), encoding='utf8').read(), globals())
LEAN, SWING, GLOW, EXP = 5., 16., .12, 0.
P = [dict(gold=(1., .76, .40), ink='#17213c', pet=('#d8648a', '#ffe3e6'), bark='#1c1210'), dict(gold=(.93, .94, .95), ink='#e9efe9', pet=('#e8b84a', '#fffbe6'), bark='#12160f'), dict(gold=(1., .66, .50), ink='#ffd9c4', pet=('#b05ad0', '#f6e4ff'), bark='#140f1a'), dict(gold=(.9, .91, .93), ink='#fdf6ea', pet=('#c83a3a', '#ffd9cc'), bark='#0c0c0e')][look]
RW, H_ = 186., 150.; W = {}


def seen(o, camera=True, glossy=True): o.visible_camera, o.visible_glossy = camera, glossy; o.visible_diffuse = False; o.visible_shadow = camera; return o
def water():
    """black water: a mirror for what hangs over it, with a deep colour below"""
    m = bpy.data.materials.new('water'); m.use_nodes = True; t = m.node_tree; t.nodes.remove(t.nodes['Principled BSDF']); a, b, x, d, l, e = node(m, 'Emission'), node(m, 'BsdfGlossy'), node(m, 'MixShader'), node(m, 'TexCoord'), node(m, 'VectorMath', operation='LENGTH'), node(m, 'MixRGB'); b.inputs['Roughness'].default_value = .0; b.inputs[0].default_value = (1, 1, 1, 1); x.inputs[0].default_value = .74
    link(m, d.outputs['Object'], l.inputs[0]); r = calc(m, 'DIVIDE', l.outputs['Value'], U); v = node(m, 'Value'); W['gold'] = v.outputs[0]; g = calc(m, 'DIVIDE', calc(m, 'SUBTRACT', r, v.outputs[0]), 9.); g = calc(m, 'EXPONENT', calc(m, 'MULTIPLY', calc(m, 'MULTIPLY', g, g), -1.)); link(m, g, e.inputs[0]); e.inputs[1].default_value = hexc('#060b16'); e.inputs[2].default_value = (1.6, .95, .38, 1); link(m, e.outputs[0], a.inputs[0]); link(m, a.outputs[0], x.inputs[1]); link(m, b.outputs[0], x.inputs[2]); link(m, x.outputs[0], end(m)); return m


NR, NA = 200, 360
def skin(t):
    """the water at the time t: the rings of the last five drops, each runs out, gets longer and weaker, and a breath of wind"""
    r = np.linspace(.5, RW, NR)[:, None]; a = np.linspace(0, 2 * np.pi, NA, endpoint=False)[None]; h = np.zeros((NR, NA)); u = (t + .16) % 1.
    for j in range(6):
        g = u + j; r0, lam, w, s = 5 + 47 * g ** .94, 8.5 + 4.6 * g, 9 + 7.5 * g, .105 * math.exp(-.72 * g) * ease(g / .1); q = r - r0 + (.5 + .5 * g) * np.sin(3 * a + j * 2.1) * .5; h += s * lam / 6.283 * np.cos(6.283 * q / lam) * np.exp(-(np.abs(q) / w) ** 1.9)
    x, y = r * np.sin(a), r * np.cos(a); h += .02 * np.sin(x / 13. + y / 21. + t * 1.05) + .02 * np.sin(-x / 23. + y / 12. + t * 1.05 * 2); h *= 1 - ease_np((r - RW + 14) / 14) * .6; return np.stack([x, y, h], -1).reshape(-1, 3)
def ease_np(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)


CG = np.random.default_rng(6); CA = np.arange(11) * 2 * np.pi / 11 + CG.normal(0, .13, 11); CH = CG.uniform(.45, 1.25, 11)
def CR(a): return sum(h * np.exp(-((((a - c + np.pi) % (2 * np.pi)) - np.pi) / .13) ** 2) for c, h in zip(CA, CH))
def crown(u):
    """the crown of the drop: a thin wall that rises, opens and falls, with fourteen points"""
    a = np.linspace(0, 2 * np.pi, 168, endpoint=False); q = min(1., u / .36); R, H = 6 + 17 * q ** .6, 15 * math.sin(math.pi * min(1, q * 1.02)) ** .8 if q < 1 else 0.; sp = CR(a); L = np.linspace(0, 1, 12); V = []
    for l in L: rr_ = R * (1 + .42 * l * l) + 2.2 * l * sp ** 2; V.append(np.stack([rr_ * np.sin(a), rr_ * np.cos(a), .2 + H * l * (.70 + .5 * sp ** 2 * l)], -1))
    return np.concatenate(V)


def petals(r, seed, turn=0.):
    """a blossom that looks at the water: five hollow petals. gives points, faces, uv"""
    g = np.random.default_rng(seed); V, F, UV = [], [], []; k = 0; nu, nv = 9, 9
    for i in range(5):
        a = math.radians(turn + i * 72 + g.normal(0, 4)); L, wd, up = r * g.uniform(.94, 1.06), r * g.uniform(.44, .5), g.uniform(.2, .5); u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(-1, 1, nv), indexing='ij'); w = wd * np.sin(np.pi * np.clip(u * .86 + .10, 0, 1)) ** .75; y = L * (.06 + .94 * u) - L * .11 * np.exp(-(v / .28) ** 2) * u ** 6; x = v * w; z = -(up * r * u ** 1.7 + .16 * r * v ** 2 * (1 - .3 * u) + .05 * r * np.sin(v * 5 + i) * u)
        c, s = math.cos(a), math.sin(a); V.append(np.stack([x * c + y * s, -x * s + y * c, z], -1).reshape(-1, 3)); p, q = np.meshgrid(np.arange(nu - 1), np.arange(nv - 1), indexing='ij'); F.append(np.stack([p * nv + q, p * nv + q + 1, (p + 1) * nv + q + 1, (p + 1) * nv + q], -1).reshape(-1, 4) + k); UV.append(np.stack([u, v * .5 + .5], -1).reshape(-1, 2)); k += nu * nv
    return np.concatenate(V), np.concatenate(F), np.concatenate(UV)


def petal_stuff(n, k, side):
    """thin and full of light: rose at the root, white at the edge; side = -1 seen from below (in the water), 1 from above"""
    m = matte(n, '#ffffff', .6); r, u, s = node(m, 'ValToRGB'), node(m, 'TexCoord'), node(m, 'SeparateXYZ'); link(m, u.outputs['UV'], s.inputs[0]); link(m, s.outputs[0], r.inputs[0]); e = r.color_ramp.elements; e[0].position, e[1].position = .04, .62; e[0].color, e[1].color = hexc(P['pet'][0]), hexc(P['pet'][1]); link(m, r.outputs[0], psh(m).inputs['Base Color']); link(m, r.outputs[0], psh(m).inputs['Emission Color'])
    g, d = node(m, 'NewGeometry'), node(m, 'VectorMath', operation='DOT_PRODUCT'); link(m, g.outputs['Normal'], d.inputs[0]); d.inputs[1].default_value = (-.62, .45, .64 * side); link(m, calc(m, 'MULTIPLY', calc(m, 'ADD', calc(m, 'MULTIPLY', calc(m, 'MAXIMUM', d.outputs['Value'], 0.), .80), .30), k), psh(m).inputs['Emission Strength']); return m


def withuv(o, UV): q = np.zeros(len(o.data.loops), np.int32); o.data.loops.foreach_get('vertex_index', q); o.data.uv_layers.new(name='map').data.foreach_set('uv', np.asarray(UV, np.float32)[q].ravel()); return o


def branch():
    """over the bowl, only the water sees it: one old branch with side twigs, blossoms and buds"""
    K = 1 + H_ / 2400.; g = np.random.default_rng(23); bark = mat('bark', P['bark'], .8, 0., Emission_Color=P['bark'], Emission_Strength=.8); pm = petal_stuff('petal', .95, -1); yel = light('dust', '#ffd36a', .9); red = light('stem', '#8a2a3c', .7); bud = petal_stuff('bud', .8, -1)
    def line(Q, r0, r1, n=40):
        Q = np.array(Q, float); t = np.linspace(0, len(Q) - 1, n); i = np.clip(t.astype(int), 0, len(Q) - 2); f = t - i; q = lambda j: Q[np.clip(j, 0, len(Q) - 1)]; f = f[:, None]; C = .5 * (2 * q(i) + (q(i + 1) - q(i - 1)) * f + (2 * q(i - 1) - 5 * q(i) + 4 * q(i + 1) - q(i + 2)) * f ** 2 + (3 * q(i) - q(i - 1) - 3 * q(i + 1) + q(i + 2)) * f ** 3); C += np.cumsum(g.normal(0, .28, C.shape), 0) * np.linspace(0, 1, n)[:, None]; seen(tube('twig', np.column_stack([C * K, H_ + 6 * np.sin(t)]), (np.linspace(r0, r1, n) * (1 + .12 * g.normal(size=n))) * K, bark, 10), False); return C
    turn = lambda Q: [(p[0] * .85 + p[1] * .53, -p[0] * .53 + p[1] * .85) for p in Q]
    main_ = line(turn([(215, 12), (158, -32), (112, -84), (52, -118), (-14, -132), (-66, -150)]), 5.2, 1.5, 70); subs = [line(turn(q), 2.4, .8) for q in ([(158, -32), (138, 6), (148, 44), (138, 78)], [(112, -84), (74, -66), (46, -70), (22, -58)], [(52, -118), (38, -146), (4, -164)], [(-14, -132), (-46, -112), (-84, -112)], [(128, -66), (132, -104), (104, -138)])]
    V, F, UV, k = [], [], [], 0; spots = []
    for C, n in [(main_, 15)] + [(s, 6) for s in subs]:
        for i in np.linspace(len(C) * (.22 if C is main_ else .35), len(C) - 1, n).astype(int): spots.append((C[i] + g.normal(0, 5.5, 2), g.uniform(10.5, 15.5)))
    keep = []
    for p, r in spots:
        if all(np.hypot(*(p - q)) > (r + s) * .62 for q, s in keep): keep.append((p, r))
    for j, (p, r) in enumerate(keep):
        v, f, uv = petals(r * K, j + 3, g.uniform(0, 72)); a, b = g.normal(0, .32, 2); v = v @ np.array([[1, 0, a], [0, 1, b], [-a, -b, 1]]).T + (p[0] * K, p[1] * K, H_ - 12 - g.uniform(0, 14)); V.append(v); F.append(f + k); UV.append(uv); k += len(v); z = v[:, 2].mean()
        for i in range(13): q = g.uniform(0, 6.28); d = r * g.uniform(.16, .46) * K; e = (p[0] * K + d * math.sin(q), p[1] * K + d * math.cos(q), z - 4.); seen(tube('thread', [(p[0] * K, p[1] * K, z), e], .28, red, 5), False); seen(ball('dust', e, .85, yel, seg=8), False)
    withuv(seen(mesh('blossom', np.concatenate(V), np.concatenate(F), pm, 0), False), np.concatenate(UV))
    for C in [main_] + subs:
        for _ in range(3): i = g.integers(len(C) // 2, len(C)); p = C[i]; q = p + g.normal(0, 8, 2); seen(tube('stem', [(*(p * K), H_), (*(q * K), H_ - 6)], .55, red, 6), False); seen(ball('bud', (*(q * K), H_ - 7), 3.3 * K, light('b', P['pet'][0], .8), (.85, 1.15, 1), seg=16), False)


def build():
    gold = metal('gold', P['gold'], .13); clay = mat('clay', '#6b3a26', .62, 0., Coat_Weight=.8, Coat_Roughness=.12); picture(clay, 'clay.png', 484); bump(clay, image(clay, 'clay_h.png', 484, data=True).outputs[0], .035, .8); ink = mat('ink', P['ink'], .35, 0.)
    lathe('rim', [(RW - 8, -30), (RW - 1, -2), (RW + 2.6, 9), (RW + 5, 12.2), (RW + 9, 12.6), (RW + 26, 11.6), (RW + 44, 8.5), (RW + 54, 3), (RW + 60, -12)], clay, 480, 60)
    a = np.linspace(0, 2 * np.pi, 480, endpoint=False); g = np.random.default_rng(5); wob = sum(g.uniform(.10, .5) * np.sin(k * a + g.uniform(0, 6)) for k in (2, 3, 5, 8, 13, 21)); tube('lip', np.stack([(RW + 3.6 + .35 * wob) * np.sin(a), (RW + 3.6 + .35 * wob) * np.cos(a), 11.6 + .3 * wob], -1), 3.1 + .28 * wob, gold, 16, True)
    part('water'); i, j = np.meshgrid(np.arange(NR - 1), np.arange(NA), indexing='ij'); j2 = (j + 1) % NA; W['o'] = mesh('water', skin(0.), np.stack([i * NA + j, (i + 1) * NA + j, (i + 1) * NA + j2, i * NA + j2], -1).reshape(-1, 4), water(), 0); part('')
    # what the water sees: the sky, the moon, the branch
    sk = light('sky', '#ffffff', 1.); i = image(sk, 'sky.png', 5200); i.extension = 'EXTEND'; link(sk, i.outputs[0], psh(sk).inputs['Emission Color']); o = mesh('sky', [(-2600, -2600, 1900), (2600, -2600, 1900), (2600, 2600, 1900), (-2600, 2600, 1900)], [(0, 1, 2, 3)], sk, 0); seen(o, False); q = 1 + 1900 / 2400.
    q = node(sk, 'Mapping'); [setattr(n.inputs['Scale'], 'default_value', (1 / 9.6, 1 / 9.6, 1)) for n in sk.node_tree.nodes if n.bl_idname == 'ShaderNodeMapping' and n != q]
    K = 1 + 170 / 2400.; mx, my, mr = -22 * K, 116 * K, 27 * K; seen(mesh('moon', [(mx - mr, my - mr, 170), (mx + mr, my - mr, 170), (mx + mr, my + mr, 170), (mx - mr, my + mr, 170)], [(0, 1, 2, 3)], decal('moon', 'moon.png', 2 * mr, k=1.25, x=mx, y=my), 0), False); branch()
    # petals that have fallen on the water
    lie = petal_stuff('lie', .42, 1); V, F, UV = petals(13.5, 77)
    for i, (x, y, a, k) in enumerate(((92, 118, 30, 1.7), (-146, 34, 200, 1.5), (-128, 14, 110, 1.3), (128, 22, 290, 1.4))): part(f'p{i}'); v = V[:81].copy(); v[:, 1] -= 7; v[:, 2] *= -.5; v[:, 2] += 1.6; c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); v = v * k; v = np.stack([v[:, 0] * c + v[:, 1] * s + x, -v[:, 0] * s + v[:, 1] * c + y, v[:, 2]], -1); o = withuv(mesh('fallen', v, F[:64], lie, 0), UV[:81]); o.visible_glossy = False
    # hands, and their image in the water
    for p, L, w, t in (('hour', 116, 12.5, 26), ('minute', 174, 9.5, 26)):
        part(p); hg = metal('hg' + p, P['gold'], .3); psh(hg).inputs['Emission Color'].default_value = (*P['gold'], 1); psh(hg).inputs['Emission Strength'].default_value = .16; P2 = [(0, t, 0), (w, t + (L - t) * .30, 0), (0, L, 0), (-w, t + (L - t) * .30, 0), (0, t + (L - t) * .30, 4.6)]; o = mesh(p, np.array(P2) + (0, 0, 20 if p == 'hour' else 26), [(0, 1, 4, 4), (1, 2, 4, 4), (2, 3, 4, 4), (3, 0, 4, 4)][:0] or [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], hg, 1); o.visible_glossy = False
        part(p + 'im'); g_ = light('gim', tuple(np.array(P['gold']) * (.62, .52, .5)), .26); o = mesh('im', np.array(P2) * (1, 1, 0) + (0, 0, 44), [(0, 1, 2, 3)], g_, 0); seen(o, False)
    part(''); clear = pane('drop', '#eef6ff', 2.6)
    for q in clear.node_tree.nodes:
        if q.bl_idname == 'ShaderNodeFresnel': q.inputs[0].default_value = 1.75
    part('crown'); i, j = np.meshgrid(np.arange(11), np.arange(168), indexing='ij'); j2 = (j + 1) % 168; W['c'] = mesh('crown', crown(.16), np.stack([i * 168 + j, (i + 1) * 168 + j, (i + 1) * 168 + j2, i * 168 + j2], -1).reshape(-1, 4), clear, 0); wet = mat('wet', '#dfeaf6', .04, .55, Coat_Weight=1.)
    for i in range(14): part(f'b{i}'); ball('bead', (0, 0, 0), 1.75, wet, seg=16)
    part('jet'); lathe('jet', [(6, .2), (3.4, 3), (2.2, 8), (2., 14), (0, 15)], clear, 48); ball('jetb', (0, 0, 18), 3.6, wet, seg=24); part('drop'); ball('drop', (0, 0, 0), 4.6, wet, (1, 1, 1.15), seg=32); part('')
    # the lip carries the hours, the rim four facts
    for i in range(12): p = at(i * 30, RW + 13.5); ball('hour', (*p[:2], 12.6), 3.4 if i % 3 else 5., gold, (1, 1, .55), seg=24)
    around('WED 17', 0, RW + 34, 20.5, 12.2, ink, 'jost_600', 1.05); [around(t, a, RW + 34, 20.5, 12.2, ink, 'jost_600', 1.05, True, s, 25) for a, s, t in ((180, 'steps', '6,432'), (232, 'heart', '68'), (128, 'battery', '78%'))]
    sky_ = sky('#101318', '#8d97a8', .5); lamp(318, 40, (4.4, 4.4), 9., (1, .95, .88), see='matt'); lamp(120, 50, (8, 8), .9, (.7, .82, 1), see='matt'); lamp(320, 40, (4.6, 4.4), 5., (1, .95, .88), see='shine'); lamp(290, 26, (4.5, 2.6), 1.6, (1, .95, .9), see='shine'); lamp(60, 30, (4.5, 2.4), 2.4, (1, .9, .8), see='shine'); lamp(180, 30, (6, 2), 1.4, (.8, .88, 1.), see='shine')


def pose(n):
    u = (n.t + .16) % 1.; refresh(W['o'], skin(n.t)); on = u < .36; refresh(W['c'], crown(min(u, .359))); move('crown', show=on); q = u / .36
    for i in range(14):
        a = math.degrees(CA[i % 11]) + (i > 10) * 17.; k = CH[i % 11] * .55 + .45; r = (22 + 26 * q * k) * (.55 + .45 * min(1, q * 2)); z = max(.5, 23 * k * math.sin(math.pi * min(1, .12 + .9 * q))); move(f'b{i}', x=r * math.sin(math.radians(a)), y=r * math.cos(math.radians(a)), z=z, k=.35 + .55 * k, show=on and q > .1)
    j = (u - .34) / .30; move('jet', k=(1, 1, max(.05, math.sin(math.pi * min(1, max(0, j))))), show=0 < j < 1); d = (u - .72) / .28; move('drop', z=300 * (1 - d * d) if d > 0 else 0, k=1.45 if -.6 < n.new < 0 else 1., show=d > 0)
    for p, a in (('hour', n.hour), ('minute', n.minute)): move(p, a); move(p + 'im', a, x=7., y=-12.)
    for i in range(4): v = math.sin(n.t * 2 * math.pi / 3 + i * 1.7); move(f'p{i}', 2.5 * v, x=1.2 * v, y=.8 * math.cos(n.t * 2 * math.pi / 3 + i), about=((92, 118, 0), (-146, 34, 0), (-128, 14, 0), (128, 22, 0))[i])
    W['gold'].default_value = 5 + 47 * (n.new + .16) ** .94 * 1.6 if 0 <= n.new < 2.4 else -99.
