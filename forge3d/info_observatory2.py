"""OBSERVATORY: the sun court of an old observatory, straight from above on a clear morning. A tall brass needle stands on the axle of the hands; its shadow walks over the white marble with the seconds and points to the boat. A broad ring of still water mirrors the sky, two doves cross the court, a small boat sails round it once a minute. The numbers are cut into the paving and filled with dark bronze. When the wrist turns, the sun walks and every shadow with it."""
exec(open(os.path.join(HERE, 'info_r3kit.py'), encoding='utf8').read(), globals())
LEAN, SWING, GLOW, EXP = 9., 24., .0, .06; BRONZE = (.120, .066, .036)
INK, ROOF, SUNC, SAIL = [('#211611', '#8dbcab', (1, .91, .78), '#d8432b'), ('#0f1a2c', '#c9d3dc', (.88, .94, 1.), '#e0662c'), ('#2a1c0c', '#7f9f8a', (1, .87, .68), '#b83a2a'), ('#1c1430', '#c7b0a0', (1, .85, .80), '#d8506a')][look]
FONT = 'barlow_condensed_semibold'; RW = 127.6; NEEDLE = 126.
FACTS = [(0, None, 'WED 17'), (60, 'sun', '21°'), (120, 'heart', '68'), (180, 'steps', '6,432'), (240, 'battery', '78%'), (300, 'event', '12:30')]
DOVES = [(91., -141., 3., 1.35, 0.), (67., -200., 3., 1.0, .31)]; MIR = {}


def swell(G, d):
    """outlines a little larger by d units, their holes smaller: for the cut in the stone and the second line round a letter"""
    G = [np.array(fine(P, 2.), float) for P in G]; out = []
    inside = _in
    for i, P in enumerate(G):
        P = P[np.linalg.norm(P - np.roll(P, 1, 0), axis=1) > 1e-2]; hole = sum(inside(P[0], Q) for j, Q in enumerate(G) if j != i) % 2; b = np.roll(P, -1, 0); ccw = np.sum(P[:, 0] * b[:, 1] - b[:, 0] * P[:, 1]) > 0
        for _ in range(12):                                                          # points that would turn back on themselves go away
            e = np.roll(P, -1, 0) - P; e /= np.linalg.norm(e, axis=1, keepdims=True) + 1e-9; m = np.column_stack([e[:, 1], -e[:, 0]]) * (1 if ccw else -1); m0 = np.roll(m, 1, 0); k = m + m0; k /= np.maximum(1 + (m * m0).sum(1, keepdims=True), .45); R = P + k * d * (-1 if hole else 1); bad = ((np.roll(R, -1, 0) - R) * e).sum(1) < .02
            if not bad.any() or len(P) < 8: break
            keep = ~bad; keep[np.flatnonzero(bad)[1:][np.diff(np.flatnonzero(bad)) == 1]] = True; P = P[keep]
        out.append([tuple(q) for q in R])
    return out


def slab(a, G, pk, gp, bz):
    """one paving slab with the outlines G cut through it, brass line and bronze lie in the cut. If the cut fails the letters lie on the slab."""
    w = lambda r: 15 - math.degrees(.22 / r); S = [at(q, 193.2)[:2] for q in np.linspace(a - w(193.2), a + w(193.2), 60)] + [at(q, 145.8)[:2] for q in np.linspace(a + w(145.8), a - w(145.8), 60)]; ar = lambda P: abs(sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(P, P[1:] + P[:1]))) / 2; up = 1.1
    for d in ((.62, .5, .38) if G else ()):
        C = swell(G, d); o = plate('pave', [S] + C, -3, 4.2, pk, .30, 3); bpy.context.view_layer.update(); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = e.to_mesh(); top = sum(f.area for f in me.polygons if f.normal.z > .95) / U ** 2; e.to_mesh_clear(); par = lambda P, i: sum(_in(P[0], Q) for j, Q in enumerate(C) if j != i) % 2; want = ar(S) - sum(ar(P) * (-1 if par(P, i) else 1) for i, P in enumerate(C)); print(f'## slab {a} cut {d}: {top:.0f} of {want:.0f}', flush=True)
        if .90 < top / want < 1.02: up = 0.; break
        bpy.data.objects.remove(o)
    if up: plate('pave', [S], -3, 4.2, pk, .30, 3)
    if G: plate('brassline', swell(G, .56 if not up else .5), -.6 + up, 1.4, gp, .12, 1); plate('fact', swell(G, .06), -.5 + up, 1.55, bz, .28, 3)


def _in(p, Q): x, y = p; a, b = np.array(Q), np.roll(np.array(Q), -1, 0); c = (a[:, 1] > y) != (b[:, 1] > y); return np.sum(c & (x < (b[:, 0] - a[:, 0]) * (y - a[:, 1]) / np.where(b[:, 1] == a[:, 1], 1e-9, b[:, 1] - a[:, 1]) + a[:, 0])) % 2 == 1


def build():
    mb = mat('marble', '#f4efe6', .30, 0., Coat_Weight=.25, Coat_Roughness=.15); picture(mb, 'marble.png', 500); fl = mat('floor', '#f4efe6', .26, 0., Coat_Weight=.35, Coat_Roughness=.12); picture(fl, 'floor.png', 500)
    pk = mat('pink', '#e6b7a2', .68, 0.); picture(pk, 'pink.png', 500); bump(pk, image(pk, 'pink_h.png', 500, data=True).outputs[0], .010, .7); br = metal('brass', (1., .76, .38), .30); psh(br).inputs['Emission Color'].default_value = hexc('#d99a3c'); psh(br).inputs['Emission Strength'].default_value = .16; ink = mat('ink', INK, .32, 0., Coat_Weight=.5); gp = metal('brass2', (1., .74, .36), .16); dk = mat('edge', INK, .3, .6)
    part('court'); plate('floor', [disc(112.6, n=300)], -8, 8, fl, .5); lathe('curb1', [(112.6, -10), (112.6, .9), (113.3, 1.6), (116.2, 1.6), (117., .8), (117., -10)], mb, 360, 25)
    # still water: a true mirror, it shows the sky over the court
    wt = light('water', '#ffffff', .92); i = picture(wt, 'water.png', 300); link(wt, i.outputs[0], psh(wt).inputs['Emission Color']); [wt.node_tree.links.remove(l) for l in list(psh(wt).inputs['Base Color'].links)]; psh(wt).inputs['Coat Weight'].default_value = 1.; psh(wt).inputs['Coat Roughness'].default_value = .01; noise(wt, 7., 3., (1, 1, 1), .012, .25); i.extension = 'MIRROR'
    k = i.inputs['Vector'].links[0]; mp = MIR['map'] = k.from_node; so = k.from_socket; q1, q2, q3, q4 = node(wt, 'TexCoord'), node(wt, 'TexNoise'), node(wt, 'VectorMath', operation='SUBTRACT'), node(wt, 'VectorMath', operation='MULTIPLY_ADD'); q2.inputs['Scale'].default_value = 5.; q2.inputs['Detail'].default_value = 2.; q3.inputs[1].default_value = (.5, .5, .5); q4.inputs[1].default_value = (.016, .016, 0.); link(wt, q1.outputs['Object'], q2.inputs['Vector']); link(wt, q2.outputs['Color'], q3.inputs[0]); link(wt, q3.outputs[0], q4.inputs[0]); link(wt, so, q4.inputs[2]); link(wt, q4.outputs[0], i.inputs['Vector']); lathe('water', [(139., -4.6), (116.4, -4.6)], wt, 300, 0)
    lathe('curb2', [(138.4, -10), (138.4, .8), (139.2, 1.6), (142., 1.6), (142.8, 2.4), (145.4, 2.4), (146, 1.8), (146, -1)], mb, 360, 25); lathe('line', [(192.6, .6), (192.6, 1.8), (193, 2.1), (195.6, 2.1), (196, 1.8), (196, .6)], mb, 360, 25)
    for i in range(60):
        a = i * 6
        if i % 5: plate('m', [disc(.95, *at(a, 101.6)[:2], n=20)], -.2, .55, ink, .1)
        else: w = 5.4 if i % 15 else 6.6; plate('m', [shift([(-w / 2, 8), (-w / 2 * .55, -8), (w / 2 * .55, -8), (w / 2, 8)], *at(a, 99.2)[:2], a)], -.2, .7, ink, .12)
    # the numbers: cut into the stone, a thin brass line at the wall of the cut, dark bronze in it
    bz = metal('bronze', BRONZE, .34); psh(bz).inputs['Coat Weight'].default_value = .5; psh(bz).inputs['Coat Roughness'].default_value = .22
    for a, s, t in FACTS:
        x, y = at(a, 169.5)[:2]; y += -1. if a == 180 else 0.
        q = lambda v: x if a % 180 == 0 else math.copysign((math.sqrt(146. ** 2 - v * v) + math.sqrt(192.6 ** 2 - v * v)) / 2, x); xs = xn = q(y - 11.4 - (4 if y > 0 else -4))
        if not s: G = figure('WED', x, y + 11., 15., FONT, gap=1.10) + figure('17', x, y - 10., 20., FONT, gap=1.08)
        else: G = [shift(P, xs, y + 12., 0, 21) for P in SIGNS[s]] + figure(t, xn, y - 11.4, 15.8 if ':' in t else 18.2, FONT, gap=1.06 if ':' in t else 1.09)
        slab(a, G, pk, gp, bz); slab(a + 30, [], pk, gp, bz)
    plate('pave', [disc(250, n=300), disc(193.4, n=300)], -3, 4.2, pk, .30, 3)
    # the arcade: columns, a beam, a roof of old copper
    for R0 in (217.5, 233.):
        C = Pile(); t = np.linspace(0, 2 * np.pi, 12, endpoint=False)
        for k in range(72):
            x, y = at(k * 5 + 2.5, R0)[:2]; V = [(x + q * math.cos(u), y + q * math.sin(u), z) for q, z in ((1.7, 1), (1.7, 2.2), (1.25, 2.6), (1.1, 13.4), (1.8, 14.6)) for u in t]; C.add(V, [(i * 12 + j, i * 12 + (j + 1) % 12, (i + 1) * 12 + (j + 1) % 12, (i + 1) * 12 + j) for i in range(4) for j in range(12)])
        C.make('columns', mb, 40)
    lathe('beam', [(214.8, 14.4), (214.8, 17.6), (215.4, 18.4), (218.4, 18.4), (218.4, 17.4)], mb, 360, 25); lathe('beam2', [(231.4, 17.4), (231.4, 19.6), (235.4, 19.6), (236, 18.8), (236, 14.4), (214.8, 14.4)], mb, 360, 25); cu = mat('copper', ROOF, .5, .15, Coat_Weight=.2, Coat_Roughness=.3); noise(cu, 5., 5., dist=.004, k=.2)
    lathe('roof', [(218.2, 17.2), (224.6, 21.4), (225.4, 21.4), (231.6, 17.6)], cu, 360, 20); SE = Pile()
    for k in range(120):
        b = [shift(rr(.7, 6.4, .1, n=1), *at(k * 3, R1)[:2], k * 3) for R1 in (221.5, 228.4)]
        for q, s in zip(b, (1, -1)):
            P = np.array(q); rr_ = np.hypot(P[:, 0], P[:, 1]); z = np.where(rr_ < 225, 17.2 + (rr_ - 218.2) * .656, 21.4 - (rr_ - 225.4) * .613) + .55; m = len(P); SE.add([(*p, zz) for p, zz in zip(P, z)] + [(*p, zz - 1.) for p, zz in zip(P, z)], [(j, (j + 1) % m, m + (j + 1) % m, m + j) for j in range(m)]); SE.add([(*p, zz) for p, zz in zip(P, z)][:4], [(0, 1, 2, 3)])
    SE.make('seams', cu, 0); lathe('ridge', [(224.1, 21.), (224.1, 22.1), (224.6, 22.6), (225.4, 22.6), (225.9, 22.1), (225.9, 21.)], gp, 360, 25)
    # few people, true size
    cloth = {c: matte(c, c, .8) for c in ('#c8452f', '#f3ede0', '#27457a', '#d9a032', '#1f6a62')}; C = list(cloth.values())
    for i, (a, r_, h) in enumerate([(28, 163, 40), (31.5, 168, 210), (87, 178, 90), (208, 160, 20), (268, 166, 250), (335, 176, 130)]): person(*at(a, r_)[:2], 1.2, h, C[i % 5], 1.25)
    # the boat
    part('boat'); wd = matte('wood', '#7a4526', .5); H = [(-2.9, -6.4), (2.9, -6.4), (3.5, 0), (2.4, 5), (0, 8.6), (-2.4, 5), (-3.5, 0)]; k = route(H + H[:1], 3, 5)[:-1]; plate('hull', [k, [(p[0] * .7, p[1] * .78) for p in k]], -4.2, 3.4, wd, .4); plate('deck', [[(p[0] * .8, p[1] * .85) for p in k]], -4., 1.4, C[1], .1); tube('mast', [(0, .8, -2), (0, .8, 13)], .4, wd, 8); sl = matte('sail', SAIL, .7); u = np.linspace(0, 1, 9); mesh('sail', *strip([[(2.6 * math.sin(math.pi * q) * (1 - v * .7), 1.0 - (7.6 * (1 - v)) * q, 0 + 12.4 * v) for q in u] for v in u]), sl, 0); mesh('jib', *strip([[(1.3 * math.sin(math.pi * q) * (1 - v), 1.4 + 6.2 * (1 - v) * q, 0 + 11 * v) for q in u] for v in u]), C[1], 0)
    # two doves, high over the court
    wing = matte('dove', '#ffffff', .6); tipm = matte('dovetip', '#c9ccd2', .7); bk = matte('beak', '#d98a4a', .5)
    def feather(n, x, y, a, L, w, z, m): u = np.linspace(0, 1, 12); h = [w * math.sin(math.pi * min(1., .16 + .84 * v ** 1.5)) ** .7 / 2 for v in u]; plate(n, [shift([(q, v * L) for q, v in zip(h, u)] + [(-q, v * L) for q, v in zip(h[::-1], u[::-1])], x, y, a)], z, .30, m, .12, 1)
    for k in range(len(DOVES)):
        part(f'b{k}b'); ball('body', (0, 0, 0), 1., wing, (2.5, 6.4, 2.2), seg=32); ball('neck', (0, 5.4, .5), 1., wing, (1.5, 2.6, 1.5), seg=24); ball('head', (0, 7.6, .9), 1.45, wing, (1, 1.15, 1), seg=24); lathe('beak', [(.45, 0), (.01, 1.5)], bk, 12, 40, (0, 9.6, .8)); [feather('tail', q * .35, -4.6, 180 - q * 8, 9.4 - .25 * abs(q), 2.3, -.6 - .08 * abs(q), wing) for q in range(-3, 4)]
        for w_, e in (('l', -1), ('r', 1)):
            part(f'b{k}{w_}')
            for q in range(17):
                v = q / 16; bx = 1.2 + 12.4 * min(1, v * 1.15); by = 2.6 + 2.6 * math.sin(math.pi * min(1., v * 1.15) * .62) - 1.6 * v ** 3; an = 176 - 12 * v - 88 * max(0., v - .45) ** 1.25 / .55 ** 1.25; feather('f', e * bx, by, e * an, 7.4 + 3.2 * v + 1.6 * math.sin(math.pi * v), 2.3, .02 * q, wing if v < .8 else tipm)
            plate('arm', [[(e * x, y) for x, y in ((.4, 4.6), (5, 6.0), (10, 6.5), (14.4, 4.2), (13.6, 2.4), (8, 2.2), (.4, .2))]], .3, .8, wing, .36, 3)
    # hands, and the needle that stands on their axle
    part('hour'); blade('h', 76, 9.6, 4.6, 24, 5.2, 4.6, br, dk, 1.5, 1.2, .56); part('min'); blade('m', 109, 7.6, 3.8, 28, 10.6, 4.2, br, dk, 1.4, 1., .58); part('needle'); lathe('hub', [(10.6, 3), (10.6, 16.4), (9.8, 17.4), (7, 17.8), (6.4, 20)], dk, 120, 28); lathe('hub2', [(8.2, 17.6), (8.2, 19.8), (7.4, 20.8), (5, 21.4), (3.6, 24)], gp, 120, 28)
    lathe('needle', [(3.7, 23), (2.6, NEEDLE * .5), (1.7, NEEDLE - 16)], gp, 48, 28); ball('sun', (0, 0, NEEDLE - 14), 4.3, gp); lathe('tip', [(1.5, NEEDLE - 11), (0, NEEDLE)], gp, 24, 28); part('')
    sky(('#7f98bd', '#7f98bd', '#9a93a0', '#8a7fae')[look], ('#dcebfa', '#dcebfa', '#f3e6cf', '#f3d6e0')[look], .60); sun(331, 47, 4.1, SUNC, .55); lamp(331, 40, (4, 4), 3.4, SUNC, see='shine'); lamp(300, 62, (6, .6), 7., see='shine'); lamp(110, 40, (5, 2.4), 1.8, (.8, .9, 1), see='shine')


def walk(a):
    """the sun walks round the court with the seconds, so the shadow of the needle points to the second a (degrees). The kit turns the lamps for the wrist, this turns them once more."""
    if 'sun' not in MIR:
        e = MIR['sun'] = bpy.data.objects.new('walk', None); col.objects.link(e)
        for o in [o for o in col.objects if o.type == 'LIGHT']: c = o.constraints.new('CHILD_OF'); c.target = e; c.inverse_matrix = Matrix.Identity(4)
    MIR['sun'].matrix_world = Matrix.Rotation(math.radians(-(a - 151)), 4, 'Z')


def pose(n):
    walk(n.second)
    move('hour', n.hour); move('min', n.minute); a = n.second; x, y = at(a, RW)[:2]; move('boat', a + 90 + 3 * math.sin(n.t * 2.1), x, y, .3 * math.sin(n.t * 3), tip=3 + 5 * late(n, .2), toward=a, k=1.25)
    # the sky in the water: it drifts, and it slides against the stone when you look from the side
    MIR['map'].inputs['Location'].default_value = (.5 + .0016 * (n.t - 36) - .10 * n.w, .5 + .0007 * (n.t - 36), 0)
    # the doves cross the court every twelve seconds: they glide, then they beat their wings
    p = (n.t + 6) % 12 - 6; way = 60 * p + (34 * p * p if p > 0 else 0.)
    for k, (x0, y0, hd, s, ph) in enumerate(DOVES):
        a = math.radians(hd); X, Y = x0 + way * math.sin(a), y0 + way * math.cos(a); beat = ease(p / .5); f = 7 + 2 * math.sin(n.t * 2 + ph) + beat * 34 * math.sin((n.t * 3.6 + ph) * 2 * math.pi); on = max(abs(X), abs(Y)) < 290; B = Matrix.Translation((X * U, Y * U, (24 + 1.2 * math.sin(n.t * 1.6 + ph)) * U)) @ Matrix.Rotation(-a, 4, 'Z') @ Matrix.Rotation(math.radians(2.5 * math.sin(n.t * 1.3 + ph)), 4, 'Y') @ Matrix.Scale(s, 4)
        for q, e in (('b', 0), ('l', -1), ('r', 1)):
            for o in of(f'b{k}{q}'): o.matrix_world = B @ Matrix.Rotation(math.radians(-e * f), 4, 'Y') @ _first.setdefault(o.name, o.matrix_world.copy()); o.hide_render = not on
