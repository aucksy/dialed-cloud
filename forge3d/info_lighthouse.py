"""LIGHTHOUSE: the top of a red and white lighthouse from straight above, at blue hour. In the middle the great crystal lens; its beam goes round over the sea and lights eight white stones, one after the other: on each stands one fact. New minute: two short flashes. Wrist: the prisms throw small rainbows, the sea lies deep below and moves against the tower."""
exec(open(os.path.join(HERE, 'info_b10_kit.py'), encoding='utf8').read(), globals())
LEAN, SWING, GLOW, EXP, GLASS = 8.5, 34., .22, .1, True
RED, INK, SEA, WARM, SEA2 = [('#dc3a1e', '#0b1c40', '#0d4a8c', '#ffb24d', '#2a80bc'), ('#1d6f78', '#0d2a40', '#123a5c', '#ffd9a0', '#2a6a90'), ('#e0a02a', '#221a10', '#2a3f7c', '#ffc46a', '#4a62a8'), ('#24305c', '#1a1440', '#4a2f6c', '#ffa08a', '#7a4a98')][look]
FACTS = [(None, 'WED 17', 0, 34), ('sun', '21°', 45, 35), ('battery', '78%', 90, 31), ('mail', '2', 135, 36), ('steps', '6,432', 180, 34), ('event', '12:30', 225, 29), ('heart', '68', 270, 35), ('drop', '10%', 315, 33)]
SZ, PZ = -96., -34.      # the sea, the top of the stones
ST, KEYL = [], {}


def build():
    white = gloss('white', '#fbf9f2', .06); psh(white).inputs['Emission Color'].default_value = hexc('#ffe9cf'); psh(white).inputs['Emission Strength'].default_value = .20; red = grain(mat('deck', RED, .42, 0., Coat_Weight=.35, Coat_Roughness=.25), 55, .10, .006); ink = matte('ink', INK, .45); navy = gloss('navy', INK, .08); brass = metal('brass', (.95, .66, .28), .16); mark = matte('mark', '#fffaf0', .5); psh(mark).inputs['Emission Color'].default_value = hexc('#ffe9cf'); psh(mark).inputs['Emission Strength'].default_value = .20
    # the sea
    w = mat('sea', SEA, .16, 0., IOR=1.33, Coat_Weight=.0); s1, s2 = tiles(w, 'sea1.png', 260, 's1'), tiles(w, 'sea2.png', 170, 's2'); h = math_(w, 'ADD', math_(w, 'MULTIPLY', s1, .6), math_(w, 'MULTIPLY', s2, .4)); r = node(w, 'ValToRGB'); e = r.color_ramp.elements; e[0].position, e[1].position = .34, .68; e[0].color, e[1].color = hexc(SEA, .62), hexc(SEA2); link(w, h, r.inputs[0]); link(w, r.outputs[0], psh(w).inputs['Base Color']); bump(w, h, .16, 1.); plate('sea', [disc(420, n=96)], SZ - 3, 3, w, .1)
    # foam lies on the water, two layers that breathe against each other
    for p, f, z in (('foam', 'foam.png', .6), ('crest', 'crest.png', .9)): part(p); plate(p, [disc(256, n=96)], SZ + z, .1, decal(p, f, 520, fade_=.92), .01)
    part(''); g = np.random.default_rng(3); rk = mat('rock', '#4b4a50', .7, 0.); noise(rk, 5., 8., (1, 1, 1), .10, .9)
    # the rock and the foot of the tower
    n = 90; q = np.linspace(0, 360, n, endpoint=False); f = lambda s: 1 + .05 * np.sin(np.radians(q * 3 + s)) + .035 * np.sin(np.radians(q * 7 + 2 * s)) + .02 * g.normal(size=n)
    loft('rock', [([at(a, R * k)[:2] for a, k in zip(q, f(s))], z) for R, z, s in ((127, SZ - 6, 10), (124, SZ + 5, 14), (118, SZ + 14, 25), (108, SZ + 22, 40))], rk, 0, 4, 20); lathe('tower', [(112, SZ), (96, -40), (92, -14), (118, -6)], white, 180, 30)
    # eight stones that stand in the sea
    for i, (s, t, a, size) in enumerate(FACTS):
        m = mat(f'stone{i}', '#f4f3ee', .55, 0.); picture(m, 'paint.png', 500); grain(m, 70, .12, .006); psh(m).inputs['Emission Color'].default_value = hexc(WARM); psh(m).inputs['Emission Strength'].default_value = 0.; ST.append(m); P = cell(a, 22.5, 145, 210.5, 23, 15.); ped = matte(f'wet{i}', '#9fb0c4', .4); plate('foot', [cell(a, 22.5, 143.5, 212, 20.5, 16.)], SZ - 4, 11, ped, 2.5); plate('stone', [P], SZ + 4, PZ - SZ - 4, m, 2.6, 5)
        x, y = at(a, 178.5)[:2]
        if s is None: plate('num', glyphs(t, x, y, size, 'jost_600'), PZ - .2, .9, ink, .12)
        else: k = (0, 0, 0, 0, 0, 1, 0, 1)[i]; x += -3 * (a == 45) + 1.5 * k; plate('num', glyphs(t, x, y - 12.5, size, 'jost_600'), PZ - .2, .9, ink, .12); plate('sign', [shift(p, x, y + 16.5, 0, 22) for p in SIGNS[s]], PZ - .2, .9, ink, .12, 2)
    # the red gallery with its white rail
    lathe('deck', [(125, -9), (125, -1.2), (124, 0), (40, 0), (40, -14)], red, 360, 30); lathe('lip', [(126.6, -10), (126.6, .6), (125.8, 1.4), (123.2, 1.4), (122.6, .6), (122.6, -1)], white, 360, 25)
    seam = matte('seam', '#6d130d' if look == 0 else INK, .6)
    for i in range(24): a = i * 15 + 7.5; plate('seam', [shift(rr(.8, 44, .1), *at(a, 80)[:2], a)], -.2, .32, seam, .02)
    lathe('seam', [(101.8, .05), (101.8, .3), (102.6, .3), (102.6, .05)], seam, 240, 0)
    for i in range(60):
        a = i * 6
        if i % 5: plate('m', [shift(rr(1.9, 7.5, .4), *at(a, 114)[:2], a)], -.1, .8, mark, .1)
        else: plate('h', [shift(rr(6.2, 17, .8), *at(a, 109.4)[:2], a)], -.1, 1.6, white, .4)
    for z, q_ in ((13.5, 1.15), (7.5, .7)): lathe('rail', [(124.6 + q_ * math.cos(t), z + q_ * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 13)], white, 360, 0)
    for i in range(48): a = i * 7.5 + 3.75; p = at(a, 124.6)[:2]; tube('post', [(*p, 0), (*p, 13.5)], .75, white, 8)
    # the lens
    lathe('house', [(59, 0), (59, 5), (58, 6.4), (54.4, 6.4), (53.6, 5), (53.6, -20)], white, 240, 25); lathe('frame', [(53.8, 3), (53.8, 7.4), (53, 8.4), (50.8, 8.4), (50, 7.4), (50, -14)], brass, 240, 25)
    hot = light('hot', WARM, 1.6); KEYL['hot'] = hot; core = light('core', '#ffe9bd', 9.); KEYL['core'] = core; lathe('mirror', [(50, -9), (40, -19), (24, -25), (0, -27)], metal('mirror', (.62, .78, 1.), .12), 180, 0); lathe('fire', [(17, -23), (13, -20), (0, -19)], hot, 96, 0); ball('lamp', (0, 0, -15), 6.5, core)
    part('lens'); gl = mat('crystal', '#ffffff', .0, 0., Transmission_Weight=1., IOR=1.52); prof = [(50, -6)]; R = 50.
    for d in (6.6, 6.3, 6.0, 5.8, 5.5): prof += [(R - .25, -3.6 + (50 - R) * .10), (R - d + .35, 4.2 + (50 - R) * .12), (R - d, 3.9 + (50 - R) * .12)]; R -= d; prof += [(R - .05, -3.4 + (50 - R) * .10)]
    prof += [(R * math.cos(t), 1.2 + 7.5 * math.sin(t)) for t in np.linspace(.12, math.pi / 2, 12)]; prof[-1] = (0, 8.7); lathe('prisms', prof + [(0, -6), (50, -6)], gl, 180, 25)
    for i in range(12): a = i * 30 + 15; plate('rib', [shift(rr(1.1, 30, .4), *at(a, 35)[:2], a)], 3.4, 4.8, brass, .4)
    lathe('hubring', [(20.9, 3), (20.9, 7.6), (20.3, 8.2), (19.3, 8.2), (18.7, 7.6), (18.7, 3)], brass, 120, 25)
    # the hands
    for p, L, w_, z in (('hour', 80, 12.5, 15.5), ('min', 117, 9.8, 20.)): part(p); T = lambda L, w: roundpoly([(-w * .32, -25), (w * .32, -25), (w * .5, 0), (w * .5, L - 13), (0, L), (-w * .5, L - 13), (-w * .5, 0)], [2, 2, 3, 3, .8, 3, 3], 6); plate('edge', [T(L + 2.6, w_ + 4.2)], z, 2.2, navy, .6); plate('body', [T(L - 1, w_)], z + 1.6, 2.4, white, .9, 4); lathe('b', [(10.4, z), (10.4, z + 2.8), (9.6, z + 3.6), (0, z + 3.6)], navy, 96)
    part('hub'); lathe('cap', [(6.8, 20), (6.8, 26), (5.8, 27.2), (0, 27.6)], brass, 96)
    part('beam'); bm = addlight('beam', 'beam.png', 500, 1.); KEYL['beam'] = bm; plate('beam', [disc(249, n=96)], 11.6, .02, bm, .001)
    part('rain'); rn = addlight('rain', 'rain.png', 500, 0.); KEYL['rain'] = rn; plate('rain', [disc(249, n=96)], 9., .02, rn, .001)
    # the boat
    part('boat'); hull = [(0, 11), (2.6, 6), (3.6, 0), (3.2, -6), (2.2, -9), (-2.2, -9), (-3.2, -6), (-3.6, 0), (-2.6, 6)]; hull = roundpoly(hull, 1.6, 5); k = lambda s: [(p[0] * s * 1.25, p[1] * s * 1.25) for p in hull]; loft('hull', [(k(.7), 0), (k(1.), 4), (k(.98), 4.6)], white, 1.4, 4); plate('deck', [k(.78)], 3.4, .9, wood('teak', '#8a5a30', '#c08a50'), .1); V = [(0, 9.5, 5), (0, -9.5, 5.5), (0, -1.2, 26), (6.6, -3, 8)]; mesh('sail', V, [(0, 3, 2), (3, 1, 2)], matte('sail', '#fff8ea', .7), 0); lt = light('lantern', WARM, 14.); ball('lantern', (0, -8.4, 6.5), 1.25, lt, seg=12)
    part('wake'); 
    part(''); sky(('#23497f', '#2b5a78', '#5a4a80', '#6a3a80')[look], ('#a5c3ea', '#8fc0d4', '#c8a0b8', '#d890b0')[look], 1.2); sun(292, 24, 2.0, ((1, .66, .44), (1, .66, .45), (1, .55, .35), (1, .5, .4))[look], 3.); lamp(300, 12, (7, 1.6), 1.6, (1, .50, .26), see='shine'); lamp(80, 60, (4, 4), .5, (.7, .84, 1), see='shine')


def pose(n):
    i = n.i; f = i is not None; w = n.w; a = 216 + i * 360 / 112 if f else n.second; T = n.t; q = 2 * math.pi * (i if f else 0) / 112
    if 'spot' not in KEYL:      # the true light of the lamp (made here, so that the wrist does not turn it)
        d = bpy.data.lights.new('spot', 'SPOT'); d.color = hexc(WARM)[:3]; d.spot_size, d.spot_blend, d.shadow_soft_size = math.radians(30), 1., .05; o = bpy.data.objects.new('spot', d); col.objects.link(o); KEYL['spot'] = o
    k = n.new if f else -1; fl = 1. if k < 0 or k > .75 else (.05 if k < .12 or .30 < k < .45 else 1.75 if k < .30 or k < .62 else 1.75 - .75 * ease((k - .62) / .13)); o = KEYL['spot']; o.data.energy = 5200 * fl * U * U * 8
    v = Vector((*at(a, 1.)[:2], -.42)); o.matrix_world = Matrix.Translation(Vector(at(a, 48, 22)) * U) @ (-v).to_track_quat('Z', 'Y').to_matrix().to_4x4(); shine(KEYL['core'], 9. * fl); shine(KEYL['hot'], 1.6 * fl); lit(KEYL['beam'], .95 * fl); move('beam', a); move('lens', a)
    for j, m in enumerate(ST):
        d = (a - j * 45 + 180) % 360 - 180; e = math.exp(-(min(d, 0) / 9.) ** 2) if d < 0 else math.exp(-d / 42.); shine(m, .50 * e * (fl if abs(d) < 25 else 1))
    move('hour', n.hour); move('min', n.M * 6. if not f or k < 0 else 48 + 6 * ease(k / .35) + .7 * spring(k - .3, 2.2, 6.))
    W = bpy.data.materials['sea']; slide(W, 's1', .03 * math.sin(q) + .02 * w, .06 * math.cos(q) * .5); slide(W, 's2', -.04 * math.cos(q), .05 * math.sin(q)); move('foam', 0, k=1 + .006 * math.sin(q * 2)); move('crest', .8 * math.sin(q), 2.5 * math.sin(q), 2 * math.cos(q))
    lit(KEYL['rain'], 1.0 * ease((abs(w) - .12) / .6)); move('rain', -26 * w)
    b = 157.5 + 45 + (.5 * math.sin(q)); x, y = at(b, 228)[:2]; move('boat', b - 96 + 2 * math.sin(q * 2), x, y, SZ + .5, tip=4 * math.sin(q * 2) + 9 * late(n, .2), toward=b)
