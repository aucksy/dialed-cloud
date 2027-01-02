"""ON ICE: a frozen lake from above in the hour before sunrise. The time lies dark blue in the ice, the facts too. A skater in a red coat skates the seconds round it: her blade draws the minute ring, with a small loop at each fifth second, and the line fades slowly. At the new minute she jumps and turns in the air and the figure below changes. The wrist lets light run under the ice; bubbles, cracks and figures shift against each other."""
exec(compile(open(os.path.join(HERE, 'info_w3_kit.py'), encoding='utf8').read(), 'info_w3_kit.py', 'exec'), globals())
LEAN, SWING, GLOW, EXP = 12., 30., .12, .15
INK = ('#04162c', '#0c3a3c', '#2c2150', '#eaf6ff')[look]; COAT = ('#d8231f', '#e0542a', '#b8234a', '#e8382c')[look]
RA = 198.
F, TR, LV, DUST = {}, [], [], []


def _way(s):
    k = math.floor(s / 5 + .5); d = s - 5 * k; w = .62; q = min(1., max(0., (d + w) / (2 * w))); f = 2 * math.pi * q; out_ = math.copysign(max(0., abs(d) - w), d); near = mix(0, d * .35, 1.) if abs(d) < w else math.copysign(w * .35, d) + out_ * (2.5 - .35 * w) / (2.5 - w); a = math.radians(6 * (5 * k + near)); rho = 11. if k % 3 == 0 else 7.5
    c, t = (math.sin(a), math.cos(a)), (math.cos(a), -math.sin(a)); e, g = rho * (1 - math.cos(f)), rho * math.sin(f); return RA * c[0] - e * c[0] + g * t[0], RA * c[1] - e * c[1] + g * t[1]


def way(s):
    """where her blade is at the second s, and where she goes: a wide ring, and a small loop at each fifth second = the marks of the dial"""
    (x, y), (x0, y0), (x1, y1) = _way(s), _way(s - .03), _way(s + .03); return x, y, math.degrees(math.atan2(x1 - x0, y1 - y0))


def glassice(n):
    m = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; t.nodes.remove(t.nodes['Principled BSDF']); a, b, x, f = node(m, 'BsdfTransparent'), node(m, 'BsdfGlossy'), node(m, 'MixShader'), node(m, 'Fresnel'); c, q, bm = node(m, 'TexCoord'), node(m, 'TexNoise'), node(m, 'Bump'); q.inputs['Scale'].default_value, q.inputs['Detail'].default_value = 2.2, 5.; bm.inputs['Distance'].default_value, bm.inputs['Strength'].default_value = .012, .5; b.inputs['Roughness'].default_value = .10; f.inputs[0].default_value = 1.5
    link(m, c.outputs['Object'], q.inputs['Vector']); link(m, q.outputs[0], bm.inputs['Height']); [link(m, bm.outputs[0], k.inputs['Normal']) for k in (b, f)]; link(m, f.outputs[0], x.inputs[0]); link(m, a.outputs[0], x.inputs[1]); link(m, b.outputs[0], x.inputs[2]); link(m, x.outputs[0], next(q for q in t.nodes if q.bl_idname == 'ShaderNodeOutputMaterial').inputs[0]); return m


def clear(n, c, al, rough=.6, glow=0.): m = mat(n, c, rough, 0., Emission_Color=c, Emission_Strength=glow); psh(m).inputs['Alpha'].default_value = al; return m


def build():
    global JAG
    r = np.random.default_rng(8); d = mat('deep', '#000000', 1., 0.); i = picture(d, 'deep.png', 520); link(d, i.outputs[0], psh(d).inputs['Emission Color']); psh(d).inputs['Emission Strength'].default_value = .78; psh(d).inputs['Base Color'].default_value = (0, 0, 0, 1)
    for l in list(d.node_tree.links):
        if l.to_socket == psh(d).inputs['Base Color']: d.node_tree.links.remove(l)
    plate('deep', [disc(300)], -62, 2, d, .1); g = mat('glow', '#000000', 1., 0., Emission_Color='#dff6ff', Emission_Strength=.62); part('glow'); card('glow', 'glow.png', g, 480, z=-50); part('')
    def flat(n, f, z, glow=0.): m = mat(n, '#ffffff', .8, 0., Emission_Color=INK, Emission_Strength=glow); return card(n, f, m, 480, z=z)
    flat('fix', 'fix.png', -17, .25); part('old'); flat('eight', 'eight.png', -16.7, .25); part('new'); flat('nine', 'nine.png', -16.4, .25); part('')
    card('behind', 'behind.png', mat('behind', '#ffffff', .7, 0., Emission_Color='#f4fcff', Emission_Strength=.35), 480, z=-22)
    ink = mat('ink', INK, .7, 0., Emission_Color=INK, Emission_Strength=.25); W = lambda t, x, y, cap=19.5, al='L': word(t, x, y, -9, cap, ink, 'barlowsemicondensed_700', .05, .02, align=al); S = lambda n, x, y, s=23: sign(n, x, y, -9, s, ink, .1, .02)
    W('WED 17 JUN', 0, 122, 19.5, 'C'); S('sun', -84, 84); W('21°', -67, 84); S('battery', 31, 84); W('78%', 45, 84); S('steps', -92, -84); W('6,432', -78, -84); S('heart', 35, -84); W('68', 51, -84); S('event', -52, -120); W('Lunch 12:30', -36, -120, 17.5)
    card('milk', 'milk.png', mat('milk', '#ffffff', .8), 480, z=-4)
    bub = [clear(f'bub{k}', '#f4fbff', a, .5, .5) for k, a in enumerate((.75, .5, .32))]                                                     # frozen bubbles: flat discs over each other, as in real lakes
    for cx, cy, n, s in ((-112, 116, 9, 15), (116, 112, 7, 12), (118, -108, 10, 15), (-122, -112, 8, 13), (-206, 70, 10, 17), (196, -96, 12, 19), (60, -207, 10, 20), (-70, 208, 9, 17), (206, 66, 7, 13), (-198, -88, 6, 12)):
        for j in range(n):
            x, y = cx + r.normal(0, s * .7), cy + r.normal(0, s * .7); R_ = r.uniform(1.4, 5.6) * (1 if j else 1.3); z = -r.uniform(2, 9)
            for k in range(int(r.integers(1, 5))): rr_ = R_ * r.uniform(.7, 1.15); ball('bubble', (x + r.normal(0, .8), y + r.normal(0, .8), z), rr_, bub[min(2, k)], (1, 1, .16), seg=20); z -= r.uniform(4, 11)
    for k, q in enumerate(json.load(open(os.path.join(prep, 'cracks.json')))):                                                                  # real sheets that go down into the ice
        P = np.array(q['p']); n = len(P)
        if n < 4: continue
        T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9; Nn = np.column_stack([-T[:, 1], T[:, 0]]); dep = q['deep'] * np.linspace(1, .25, n) * (.7 + .5 * np.abs(np.sin(np.arange(n) * .37 + k))) * np.clip((np.hypot(P[:, 0], P[:, 1]) - 150) / 35, .01, 1); V = []
        for j in range(5): u = j / 4; off = Nn * (q['tilt'] * 4 * u + 1. * np.sin(np.arange(n) * .5 + u * 2) * u)[:, None]; V.append(np.column_stack([P + off, -.4 - dep * u]))
        m = clear(f'sheet{k}', '#f4fcff', .20 * min(1, q['w'] + .2), .5, .55); i_, j_ = np.meshgrid(np.arange(4), np.arange(n - 1), indexing='ij'); mesh('sheet', np.concatenate(V), np.stack([i_ * n + j_, i_ * n + j_ + 1, (i_ + 1) * n + j_ + 1, (i_ + 1) * n + j_], -1).reshape(-1, 4), m, 0)
    card('top', 'top.png', mat('top', '#ffffff', .75, 0.), 480, z=-.25); plate('ice', [disc(262)], -.2, .2, glassice('ice'), .01)
    for k in range(20): LV.append(clear(f'line{k}', '#ffffff', mix(.13, .98, (k / 19) ** 1.2), .6, mix(.05, .55, k / 19)))
    for k in range(360):                                                                                                                         # her line: a piece each sixth of a second
        Q = [way((k + j / 4) / 6) for j in range(5)]; V = []
        for x, y, a in Q: w = .95; c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); V += [(x - w * c, y + w * s, .12), (x + w * c, y - w * s, .12)]
        o = mesh('tr', V, [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(4)], LV[0], 0); TR.append(o)
    for o in col.objects:
        if any(k in o.name for k in ('sheet', 'bubble', 'behind', 'milk', 'glow', 'top', 'fix', 'eight', 'nine')) or o.name.split('.')[0] == 'tr': o.visible_shadow = False
    shore(r); red = matte('coat', COAT, .75, .5); F['s'] = Fig('skater', [matte('skin', '#eab896', .5), red, matte('tights', '#26324a', .6), matte('knit', '#fff6e6', .8, .4), gloss('skate', '#ffffff', .2), matte('hair', '#5a3420', .6), matte('scarf', '#fff6e6', .8, .4), metal('blade', STEEL, .2)])
    sp = clear('dust', '#ffffff', .95, .5, .8)
    for k in range(46): part(f'dust{k}'); ball('d', (0, 0, 0), r.uniform(.5, 1.5), sp, seg=8); DUST.append((r.uniform(0, 360), r.uniform(12, 52), r.uniform(8, 36)))
    part(''); sun(52, 23, 3.0, (1, .80, .66), 2.5); sky('#6f93b8', '#c9d9ea', .80); lamp(50, 34, (9, 1.2), 2.2, (1, .84, .74), see='shine')


def shore(r):
    """snow at the edge, some firs, a jetty with a lamp"""
    a = np.linspace(0, 2 * np.pi, 400, endpoint=False); w = sum(r.normal(0, 1) * np.cos(k * a + r.uniform(0, 6.3)) / k ** .9 for k in range(2, 26)); w = w / w.std(); bank = lambda q, c, s: np.exp(-(((np.degrees(q) - c + 180) % 360 - 180) / s) ** 2); R_ = np.maximum(209., 248 - 36 * bank(a, 322, 30) - 34 * bank(a, 124, 34) + 2.2 * w); inner = [(float(R * math.sin(t)), float(R * math.cos(t))) for R, t in zip(R_, a)]; sn = mat('snow', '#f6fbff', .8, 0., Subsurface_Weight=.2); noise(sn, 9, 5., (1, 1, 1), .05, .5)
    plate('snow', [disc(290), inner], -2, 9, sn, 4.2, 6); plate('snow2', [disc(290), [(x * 1.045 + 1, y * 1.045) for x, y in inner]], 2, 11, sn, 4.5, 6)
    fir, tip = matte('fir', '#1d4038', .8, .2), sn
    for ang, d, R0, h in ((308, 232, 17, 42), (321, 226, 22, 54), (334, 235, 16, 38), (343, 240, 12, 30), (98, 234, 18, 44), (109, 240, 13, 32), (150, 236, 16, 38)):
        x, y = d * math.sin(math.radians(ang)), d * math.cos(math.radians(ang)); t0 = r.uniform(0, 6)
        for k in range(5):
            f = 1 - k / 5.4; V, n = [], 44; zz = 9 + h * k / 5.6; jag = lambda j, s: R0 * f * (1 if j % 4 == 0 else .80 if j % 2 else .62) * s * (1 + .10 * math.sin(j * 2.3 + k))
            for s, dz in ((1., 0.), (.72, h * .11), (.05, h * .30)): V += [(x + jag(j, s) * math.cos(j * 2 * math.pi / n + t0 + k), y + jag(j, s) * math.sin(j * 2 * math.pi / n + t0 + k), zz + dz) for j in range(n)]
            mesh('fir', V, [(q * n + j, q * n + (j + 1) % n, (q + 1) * n + (j + 1) % n, (q + 1) * n + j) for q in range(2) for j in range(n)], [fir, tip], 0, [1 if q == 1 and (j // 4 + k) % 3 else 0 for q in range(2) for j in range(n)])
    wd = wood('jetty', '#5a4030', '#93704f', 128, 1.4, .1); A = math.radians(128); ux, uy = math.sin(A), math.cos(A)                                       # the jetty
    for k in range(7): c = 212 + 7.2 * k; plate('plank', [shift(rr(27 + r.uniform(-1.5, 1.5), 6.2, .8), c * ux, c * uy, 128 + r.uniform(-1.5, 1.5))], 7, 2.4, wd, .5)
    for s in (-1, 1): X, Y = 213 * ux + s * 11 * uy, 213 * uy - s * 11 * ux; lathe('pile', [(0, 15), (2, 14.6), (2.4, 13.8), (2.4, -4)], wd, 24, xy=(X, Y)); ball('cap', (X, Y, 15), 2.5, sn, (1, 1, .5), seg=16)
    X, Y = 224 * ux - 5 * uy, 224 * uy + 5 * ux; br = metal('lamp', '#3b3a3a', .35); lathe('lamp', [(0, 12), (5, 12), (5, 9.4)], br, 32, xy=(X, Y)); ball('flame', (X, Y, 17), 3.6, light('flame', '#ffb04a', 34.), (1, 1, 1.25), seg=20); [tube('bar', [(X + 4.6 * math.cos(q), Y + 4.6 * math.sin(q), 11), (X + 4.6 * math.cos(q), Y + 4.6 * math.sin(q), 23)], .5, br, 6) for q in np.linspace(0, 2 * math.pi, 5)[:-1]]; lathe('hat', [(1.2, 27), (2.2, 25.4), (3.2, 24.2), (3.2, 23.4)], br, 32, xy=(X, Y))


GLIDE = dict(pel=(0, -.03, .53), chest=(0, .23, .68), head=(0, .36, .77), lf=(-.05, -.50, .60), rf=(0, .01, .05), lh=(-.37, .26, .74), rh=(.37, .20, .74), knee=(0, .4, 1), elbow=(0, -.3, -1))
PUSH = dict(pel=(0, 0, .47), chest=(0, .14, .74), head=(0, .22, .88), lf=(-.24, -.26, .10), rf=(.02, .05, .05), lh=(-.34, .10, .58), rh=(.20, .30, .62), knee=(0, 1, .3))
SPIN = dict(pel=(0, 0, .52), chest=(0, .02, .82), head=(0, .03, .95), lf=(-.03, .03, .05), rf=(.05, -.02, .03), lh=(.05, .15, .70), rh=(-.05, .17, .66), elbow=(0, .3, -.6))
OPEN = dict(pel=(0, 0, .50), chest=(0, .05, .79), head=(0, .08, .92), lf=(-.10, -.34, .24), rf=(.02, .02, .05), lh=(-.42, .08, .78), rh=(.42, .08, .78))


def pose(n):
    s = n.t % 60; x, y, a = way(n.t); j = n.new; H = 84.; fly = min(1., max(0., (j + .12) / .84)) if n.i is not None else 0.; up = 4 * fly * (1 - fly); turn = 720 * ease(fly) if 0 < fly < 1 else 0.; sw = .5 + .5 * math.sin(math.radians(6 * n.t * 12 - 140)); P = blend(GLIDE, PUSH, .85 * ease((sw - .72) / .28)); k = ease((j + .5) / .3) * (1 - ease((j - 1.25) / .5)) if n.i is not None else 0.
    P = blend(P, OPEN, k); P = blend(P, SPIN, ease(fly / .2) * (1 - ease((fly - .78) / .2)) if 0 < fly < 1 else 0.); P = {**P, 'chest': (P['chest'][0] + .05, *P['chest'][1:])}
    def extra(h, W, D):
        q = {**REST, **P}; c, hd = np.array(q['chest'], float), np.array(q['head'], float); m = (c + hd) / 2 - .01; fl = .07 * math.sin(n.t * 7); return [_limb(W(m + _V(-.05, -.02, 0)), W(m + _V(.05, -.02, 0)), .040 * H, .040 * H, 6), _limb(W(m + _V(.03, -.06, 0)), W(m + _V(.09 + fl, -.22, -.02)), .016 * H, .020 * H, 6, wide=D((1, 0, 0)), k=1.5)] + [_limb(W(np.array(q[f], float) + _V(0, -.07, -.04)), W(np.array(q[f], float) + _V(0, .11, -.04)), .009 * H, .009 * H, 7) for f in ('lf', 'rf')]
    c, p = np.array(P['chest'], float), np.array(P['pel'], float); d = _unit(p - c); F['s'].put(body(x, y, a + turn, H, P, 'knit', skirt=(d * .17 + _V(0, 0, -.05), .185), tool=extra, z=24 * up, long_hair=True))
    for k, o in enumerate(TR): age = (s - k / 6) % 60; o.material_slots[0].link = 'OBJECT'; o.material_slots[0].material = LV[int(19.99 * max(0., 1 - age / 60) ** .85)]
    q = ease((j - .05) / .5); al = bpy.data.materials; al['eight'].node_tree.nodes['alpha'].inputs[1].default_value = 1 - q; al['nine'].node_tree.nodes['alpha'].inputs[1].default_value = q; move('old', z=-26 * q, show=q < 1); move('new', z=-26 * (1 - q), show=q > 0)
    lx, ly, _ = way(60.7)
    for k, (b, v, h) in enumerate(DUST): t = j - .70 - .05 * (k % 3); e = 1 - math.exp(-3 * max(0, t)); r_ = v * e; move(f'dust{k}', x=lx + r_ * math.sin(math.radians(b)), y=ly + r_ * math.cos(math.radians(b)), z=max(.5, 4 * h * t * (1 - t) if t < 1 else .5), k=max(.01, 1 - max(0, t - .5) / .9), show=0 < t < 1.4)
    w = n.w; move('glow', x=95 - 210 * w + 8 * math.sin(n.t * .5), y=90 - 60 * w, k=1.15 + .25 * abs(w)); shine(bpy.data.materials['flame'], 34 + 4 * math.sin(n.t * 11) + 3 * math.sin(n.t * 17.3))
