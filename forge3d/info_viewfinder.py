"""VIEWFINDER: you look through a fine old camera at a mountain lake in the morning. The wrist pulls the focus: one way the wild flowers near you are sharp, the other way the boat. At the new minute the shutter closes and opens once."""
exec(compile(open(os.path.join(HERE, 'info_w2kit.py'), encoding='utf8').read(), 'info_w2kit.py', 'exec'), globals())
LEAN, SWING, GLOW, EXP = 5., 20., .12, .14
W = {}; HZ = -12.; CW, CH, CB = 520., 420., -150.                                    # the photo on the dial: width, height, its lower edge
SKYC = ('#dcebf0', '#8fc0dd', '#2a70b4'); SUN = (232, 30, 4.4, (1, .91, .76))


def height(d, x, y): X, Y, Z = d['X'], d['Y'], d['Z']; i = np.clip(((x - X[0, 0]) / (X[1, 0] - X[0, 0])).astype(int), 0, X.shape[0] - 1); j = np.clip(((y - Y[0, 0]) / (Y[0, 1] - Y[0, 0])).astype(int), 0, X.shape[1] - 1); return Z[i, j]


def lake(ship=False):
    d = np.load(os.path.join(prep, 'vf_far.npz')); g = np.random.default_rng(3); X, Y, Z = d['X'], d['Y'], d['Z']; gx, gy = np.gradient(Z, X[1, 0] - X[0, 0], Y[0, 1] - Y[0, 0]); s = np.hypot(gx, gy); nz = g.normal(size=Z.shape); top = Z.max(); q = lambda a: np.clip(a, 0, 1)[..., None]; snow = q((Z / top - .50 + .03 * nz - .30 * np.clip(s - .6, 0, 1)) * 9); wd = q((.34 - Z / top - .35 * np.clip(s - .7, 0, 1) + .03 * nz) * 9); c = np.array([.20, .19, .185]) * (1 + .12 * nz[..., None]); c = c * (1 - snow) + np.array([.86, .88, .92]) * snow; meadow = q((np.sin(X / 130 + Y / 210) + np.sin(Y / 95) - .75) * 3); c = c * (1 - wd) + (np.array([.030, .060, .026]) * (1 - meadow) + np.array([.11, .17, .045]) * meadow) * wd
    land('alps', X, Y, Z, c, hazed(painted('alps'), '#a9c9de', 2300, 9000, .58)); leaf = hazed(leafmat('leaf', .2), '#a9c9de', 2300, 9000, .58); bark = mat('bark', '#2a1f18', .9); T = [tree(f'p{i}', leaf, bark, 'pine', 1500, (.010, .030, .016), (.055, .105, .042), i) for i in range(3)]; k = 9000; x, y = g.uniform(-1500, 1500, k) * 1.2, 2400 + 1300 * g.random(k) ** 1.5; z = height(d, x, y); m = (np.sin(x / 130 + y / 210) + np.sin(y / 95) - .75) < g.uniform(-.1, .35, k); ok = (z > 1) & m; x, y, z = x[ok], y[ok], z[ok]
    for i in range(3): plant(T[i], [(x[j], y[j], z[j] - 2, g.uniform(.38, .78), g.uniform(0, 6)) for j in range(i, len(x), 3)])
    w = mat('water', '#06202a', .02, 0., Specular_IOR_Level=.75); c, a, b, n1, n2, r = node(w, 'TexCoord'), node(w, 'Mapping'), node(w, 'Mapping'), node(w, 'TexNoise'), node(w, 'TexNoise'), node(w, 'MapRange'); a.inputs['Scale'].default_value, b.inputs['Scale'].default_value = (.9, 3.4, 1), (.12, .5, 1); link(w, c.outputs['Object'], a.inputs[0]); link(w, c.outputs['Object'], b.inputs[0]); link(w, a.outputs[0], n1.inputs['Vector']); link(w, b.outputs[0], n2.inputs['Vector']); n1.inputs['Scale'].default_value, n1.inputs['Detail'].default_value = 2.2, 3.; n2.inputs['Scale'].default_value = .8; r.inputs[1].default_value, r.inputs[2].default_value, r.inputs[3].default_value, r.inputs[4].default_value = .45, .65, .06, .34; link(w, n2.outputs[0], r.inputs[0]); p = node(w, 'Bump'); p.inputs['Distance'].default_value = .02; link(w, n1.outputs[0], p.inputs['Height']); link(w, r.outputs[0], p.inputs['Strength']); link(w, p.outputs[0], psh(w).inputs['Normal']); mesh('lake', [(-4000, 60, 0), (4000, 60, 0), (4000, 3200, 0), (-4000, 3200, 0)], [(0, 1, 2, 3)], w, 0)
    if ship: boat(26, 640, 24)
    heaven(*SKYC, .8, (0., .10, .36)); sun(*SUN, .8)


def boat(x, y, turn):
    """a small red rowing boat of wood with two oars"""
    red, ins, wd = gloss('red', '#c8281c', .2), mat('ins', '#b98754', .5), wood('bw', '#8a5a30', '#c99a62', 0, 2.); s = np.linspace(-1, 1, 60); u = np.linspace(-1, 1, 25); S, V = np.meshgrid(s, u, indexing='ij')
    def hull(o): b = (18 - o) * np.clip(1 - np.abs(S) ** 2.5, 0, 1) ** .72 * (1 - .18 * np.clip(-S, 0, 1)); k = 11 + 6.5 * np.abs(S) ** 2.4; lo = -3 + o + 7 * np.abs(S) ** 4; return np.stack([S * (48 - o), b * np.sign(V) * np.abs(V) ** .62, lo + (k - lo) * np.abs(V) ** 2.2], -1)
    P, Q = hull(0), hull(1.3); i, j = np.meshgrid(np.arange(59), np.arange(24), indexing='ij'); k = (i * 25 + j).ravel(); F = np.stack([k, k + 25, k + 26, k + 1], -1); O = [mesh('hull', P.reshape(-1, 3), F, red, 0), mesh('in', Q.reshape(-1, 3), F[:, ::-1], ins, 0)]
    for v in (0, -1): O.append(tube('gun', [(*p[:2], p[2] + .4) for p in P[:, v]], 1.15, mat('gun', '#f2e6cf', .4), 8))
    for a, w in ((-26, 12.5), (0, 16), (25, 12.5)): O.append(mesh('seat', [(a - 4, -w, 7), (a + 4, -w, 7), (a + 4, w, 7), (a - 4, w, 7), (a - 4, -w, 8.4), (a + 4, -w, 8.4), (a + 4, w, 8.4), (a - 4, w, 8.4)], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], wd, 1))
    for e in (-1, 1): O.append(tube('oar', [(6, e * 6, 12), (4, e * 18, 13.4), (-6, e * 46, 3)], .8, wd, 8)); O.append(mesh('blade', [(-5, e * 44, 4.6), (-8, e * 45, 4.2), (-13, e * 62, -1.5), (-9, e * 63, -1.5)], [(0, 1, 2, 3)], wd, 0))
    M = Matrix.Translation(Vector((x, y, 0)) * U) @ Matrix.Rotation(math.radians(turn), 4, 'Z')
    for o in O: o.matrix_world = M @ o.matrix_world


def petal(L, wd, cup, droop, tooth=0., a=7, b=5):
    """one petal that grows along +x from the middle, as a small grid"""
    u, v = np.meshgrid(np.linspace(0, 1, a), np.linspace(-1, 1, b), indexing='ij'); w = wd * np.sin(np.pi * np.clip(.10 + .82 * u, 0, 1)) ** .55; x = L * u * (1 + tooth * np.cos(v * 9) * u ** 3); return np.stack([x, v * w, cup * u * (1 - .35 * u) + .25 * wd * v * v - droop * u ** 2.5], -1)


def bloom(kind, x, y, z, s, lean, turn, m, g):
    """a flower head that looks to you and up"""
    N = {'daisy': 19, 'blue': 15, 'yellow': 5}[kind]; V, C, F = [], [], []
    for i in range(N):
        P = {'daisy': lambda: petal(2.5 * g.uniform(.92, 1.06), .36, .25, .5), 'blue': lambda: petal(1.9 * g.uniform(.85, 1.1), .46, 1.15, .1, .09), 'yellow': lambda: petal(1.35, .78, .85, 0)}[kind](); t = 2 * np.pi * (i + g.uniform(-.2, .2)) / N; c, q = np.cos(t), np.sin(t); a, b = P.shape[:2]; R = P @ np.array([[c, q, 0], [-q, c, 0], [0, 0, 1]]); R[..., 2] += .05 * (i % 2); k = np.linspace(0, 1, a)[:, None, None]; col_ = {'daisy': lambda: np.array([.86, .86, .82]) * (.72 + .28 * k), 'blue': lambda: np.array([.055, .085, .52]) * (.7 + .7 * k), 'yellow': lambda: np.array([.88, .55, .02]) * (.8 + .25 * k)}[kind](); ii, jj = np.meshgrid(np.arange(a - 1), np.arange(b - 1), indexing='ij'); f = (ii * b + jj).ravel(); F.append(np.stack([f, f + b, f + b + 1, f + 1], -1) + sum(len(v) for v in V)); V.append(R.reshape(-1, 3)); C.append(np.broadcast_to(col_, (a, b, 3)).reshape(-1, 3))
    r = {'daisy': .72, 'blue': .5, 'yellow': .34}[kind]; cc = {'daisy': (.85, .48, .02), 'blue': (.16, .03, .26), 'yellow': (.70, .52, .03)}[kind]; n = 130; h = np.sqrt((np.arange(n) + .5) / n); t = np.arange(n) * 2.39996; D = np.column_stack([r * h * np.cos(t), r * h * np.sin(t), .12 + .34 * r * np.sqrt(1 - h * h * .9)])
    for d in D: e = .075 * r / .7; n0 = sum(len(v) for v in V); V.append(d + np.array([[e, 0, 0], [0, e, 0], [-e, 0, 0], [0, -e, 0], [0, 0, e * 2]])); C.append(np.array([cc]) * g.uniform(.6, 1.15) * np.ones((5, 1))); F.append(np.array([[0, 1, 4, 4], [1, 2, 4, 4], [2, 3, 4, 4], [3, 0, 4, 4]]) + n0)
    o = paint(facet(kind, np.concatenate(V), np.concatenate(F), m, 0), np.concatenate(C)); ax = Matrix.Rotation(math.radians(turn), 4, 'Z') @ Matrix.Rotation(math.radians(lean), 4, 'X'); o.matrix_world = Matrix.Translation(Vector((x, y, z)) * U) @ ax @ Matrix.Scale(s, 4); return ax @ Vector((0, 0, -1))


def flowers():
    g = np.random.default_rng(12); leaf, pet = leafmat('grass', .42), leafmat('petal', .45, .5); px = lambda X, Y, D: (X / 700 * D, D, 40 + (Y - HZ) / 700 * D)
    L = [('daisy', -196, -42, 88, 1.15), ('blue', -158, -66, 84, 1.25), ('daisy', -128, -102, 80, 1.05), ('yellow', -214, -96, 78, 1.3), ('yellow', -98, -126, 84, 1.15), ('blue', -226, -14, 96, 1.2), ('daisy', 176, -88, 84, 1.15), ('blue', 206, -50, 90, 1.25), ('yellow', 144, -122, 80, 1.2), ('daisy', 224, -112, 76, 1.), ('blue', 112, -138, 86, 1.05), ('yellow', 188, -20, 98, 1.05), ('daisy', -60, -142, 86, .9)]
    for i, (k, X, Y, D_, s) in enumerate(L):
        x, y, z = px(X, Y, D_); d = bloom(k, x, y, z, s, g.uniform(38, 72), g.uniform(-28, 28), pet, g); b = d * .9 * s; P = [(x + b[0] * q * (1 - q) * 3 + (x * .12 + g.uniform(-.4, .4)) * q * q, y + b[1] * q * (1 - q) * 3, z + b[2] * min(q * 4, 1) * .4 - 20 * q) for q in np.linspace(0, 1, 14)]; o = tube('stem', P, [.16 + .05 * q for q in np.linspace(0, 1, 14)], leaf, 7); paint(o, np.array([.09, .17, .045]))
    k = 2600; X = np.concatenate([g.normal(-205, 52, k // 2), g.normal(210, 46, k // 2)]); D_ = g.uniform(72, 120, k); dd = np.minimum(abs(X + 215), abs(X - 220)); tip = -142 + 92 * np.exp(-(dd / 62) ** 2) * g.uniform(.35, 1.05, k) + g.normal(0, 8, k); x, y, z = px(X, tip, D_); H = np.full(k, 16.) * g.uniform(.8, 1.2, k); blades('grass', x, y, z - H * .86, H, .42, np.array([[.085, .165, .035]]) * g.uniform(.55, 1.5, (k, 1)) * np.array([1, 1, 1]), leaf, .5)
    heaven('#dcebf0', '#a8cfe4', '#4d8fc8', 1.); sun(*SUN, 1.5)


def photos():
    f = 2 * math.degrees(math.atan(CW / 2 / 700)); h = (HZ - CB) / CH; A = dict(pos=(0, 0, 40), fov=f, horizon=h); ww, hh = 1560, 1260; bake('vf_far.png', ww, hh, 64, lake, **A); box = (.30, .78, .10, .322); bake('vf_ship.png', ww, hh, 64, lambda: lake(True), only=box, **A); bake('vf_near.png', ww, hh, 72, flowers, **A)
    a = points('vf_ship.png'); y, x = np.mgrid[0:hh, 0:ww]; x, y = x / ww, y / hh; k = np.minimum(np.minimum(x - box[0], box[1] - x) / .05, np.minimum(y - box[2], box[3] - y) / .05); k = np.clip(k, 0, 1)[..., None]; a *= k * k * (3 - 2 * k); keep_points(a, 'vf_boat.png'); s = ww / CW
    sky_ = points('vf_sky.png'); far_ = points('vf_far.png'); near_ = points('vf_near.png')
    for i, r in ((1, 3.2), (2, 9.)): keep_points(defocus(sky_, r * s, .3), f'vf_sky{i}.png'); keep_points(defocus(far_, r * s, .8), f'vf_far{i}.png'); keep_points(defocus(a, r * s * .9, .5), f'vf_boat{i}.png'); keep_points(defocus(near_, r * s * 1.15, .6), f'vf_near{i}.png')
    print(f'## photos {time.time() - t0:.0f}s', flush=True)


def layer(n, f, z, y, h, alpha=True, wave=0., part_=None):
    """one depth of the photo with its focus: three pictures from sharp to soft"""
    m, o = bare(n); L = [image(m, f'vf_{f}{i}.png', CW, h, 0, y, z) for i in ('', 1, 2)]; v = num(m); W[n] = v
    if wave:                                                                # the water never stands still
        c, s, t = L[0][1].inputs[0].links[0].from_node, node(m, 'SeparateXYZ'), node(m, 'TexNoise', noise_dimensions='4D'); link(m, c.outputs['Object'], s.inputs[0]); q = node(m, 'CombineXYZ'); link(m, calc(m, 'MULTIPLY', s.outputs[0], .5), q.inputs[0]); link(m, calc(m, 'MULTIPLY', s.outputs[1], 5.), q.inputs[1]); link(m, q.outputs[0], t.inputs['Vector']); t.inputs['Scale'].default_value = 3.; W.setdefault('wave', []).append(t.inputs['W']); d = calc(m, 'MAXIMUM', 0., calc(m, 'SUBTRACT', HZ * U - .03, s.outputs[1])); a = calc(m, 'MULTIPLY', calc(m, 'MULTIPLY', calc(m, 'SUBTRACT', t.outputs[0], .5), d), wave)
        for i, mp in L: e = node(m, 'VectorMath', operation='ADD'); b = node(m, 'CombineXYZ'); link(m, a, b.inputs[0]); link(m, calc(m, 'MULTIPLY', a, .25), b.inputs[1]); link(m, mp.outputs[0], e.inputs[0]); link(m, b.outputs[0], e.inputs[1]); link(m, e.outputs[0], i.inputs[0])
    c, a = focus(m, [q[0] for q in L], v.outputs[0]); shown(m, o, c, a if alpha else None); card(n, CW, h, 0, y, z, m)


def build():
    photos(); part('sky'); yc = CB + CH / 2; layer('sky', 'sky', -150, 120, 300, False); part(''); layer('far', 'far', -120, yc, CH, wave=.05); part('boat'); layer('boat', 'boat', -90, yc, CH, wave=.02); part('near'); layer('near', 'near', -30, yc, CH)
    part(''); R = 233.; a0 = math.asin(146 / R); r = 20.; cx, cy = math.sqrt((R - r) ** 2 - (146 - r) ** 2), -146 + r; t1 = math.atan2(cy, cx); hole = [(R * math.cos(a), R * math.sin(a)) for a in np.linspace(t1, math.pi - t1, 240)] + [(-cx + r * math.cos(a), cy + r * math.sin(a)) for a in np.linspace(math.pi - t1, 1.5 * math.pi, 14)[1:]] + [(cx + r * math.cos(a), cy + r * math.sin(a)) for a in np.linspace(-math.pi / 2, t1, 14)[:-1]]; plate('mask', [disc(250, n=300), hole], 0, 14, grain(matte('black', '#0b0c0d', .5), 120, .1), 3., 5)
    w = light('white', '#ffffff', 1.1); F_ = 'barlowsemicondensed_600'; W['tw'] = w
    for v, t in (('old', '10:08'), ('new', '10:09')): part(v); o = text(t, 0, 124, 2, 142, w, F_, .1, 0.); o.visible_shadow = False
    part(''); sh = bare('soft'); text('WED 17 JUN', 0, 196, 2, 27, w, F_, .1, 0.)
    th = .8; fr = light('line', '#ffffff', .85)
    for sx in (-1, 1):
        for sy in (-1, 1): X, Y = 26 + sx * 84, -56 + sy * 46; plate('mark', [[(X, Y), (X - sx * 15, Y), (X - sx * 15, Y - sy * th * 1.4), (X - sx * 1.4 * th, Y - sy * 1.4 * th), (X - sx * 1.4 * th, Y - sy * 13), (X, Y - sy * 13)][::sx * sy]], 1, .2, fr, 0.)
    g = light('mint', '#86ffc4', 1.15); W['g'] = g; B = 'barlowsemicondensed_600'
    q = light('quiet', '#f2f4f2', .92)
    def fact(s, t, x, y, k=30): sign(s, x, y, 15, 22, q, .1, 0.); text(t, x + 15, y - .5, 15, k, q, B, .05, 0., align='LEFT')
    fact('steps', '6,432', -124, -171); fact('heart', '68', -28, -171); fact('battery', '78%', 32, -171); fact('sun', '21°', 101, -171)
    for i in range(31): e = i % 5 == 0; plate('tick', [rr(1.5 if e else 1., 8 if e else 4.5, .3, -75 + 5 * i, -203)], 15, .1, q, 0.)      # the line of the light meter: here it counts the seconds
    part('mark'); plate('mark', [[(-4.5, -189), (4.5, -189), (0, -196.5)]], 15, .2, g, .1); plate('needle', [rr(1.8, 10, .4, 0, -203)], 15.3, .1, g, 0.)
    bl = [metal(f'bl{i}', (.045 + .02 * (i % 2),) * 3, .32) for i in range(8)]
    for i in range(8): part(f'blade{i}'); plate('blade', [[(-320, 0), (320, 0), (320, 420), (-320, 420)]], -20 + i * .9, .7, bl[i], .2)
    part(''); studio(.55, 9)


def pose(n):
    w, new = n.w, n.new; t = n.t - 36; a = ease(w / .8) if w > 0 else 0.; b = ease(-w / .8) if w < 0 else 0.                                  # right: the flowers; left: only the boat
    W['sky'].outputs[0].default_value = 2 * a + .9 * b; W['far'].outputs[0].default_value = 2 * a + .9 * b; W['boat'].outputs[0].default_value = 1.6 * a; W['near'].outputs[0].default_value = 2 * (1 - a) - .0 * b
    for q in W['wave']: q.default_value = .55 * n.t
    gone = new >= 0; move('mark', x=-75 + 2.5 * (n.s if new < 0 else max(new, 60 * (1 - ease(new / .5))) if new < .5 else new)); move('sky', x=.22 * (n.t - 36) - 14 * gone)
    move('boat', x=-30 * gone + .35 * t + 1.2 * math.sin(n.t * .8), y=.7 * math.sin(n.t * 1.7), a=.5 * math.sin(n.t * 1.2), about=(26, -56)); move('near', x=1.6 * math.sin(n.t * .9) + 1.2 * math.sin(n.t * 1.7), a=.25 * math.sin(n.t * 1.1), about=(0, -150)); k = ease((new + .24) / .17) * (1 - ease((new - .08) / .20))
    for i in range(8): an = i * 45 + 55 * k; d = mix(246., -6., k); q = math.radians(an); move(f'blade{i}', a=an, x=d * math.sin(q), y=d * math.cos(q), show=k > .002)
    move('old', show=new < 0); move('new', show=new >= 0)
