"""LIDO, second try: a round thermal bath at dusk, from above. Lamps burn under the water in the wall, the figures lie on the floor in pale stone, thin steam goes over it, one white flower swims and turns once a minute. The facts are cut into the stone rim."""
exec(open(os.path.join(HERE, 'info_r4kit.py'), encoding='utf8').read(), globals())
LEAN, SWING, GLOW, EXP = 9., 14., .30, 0.
P = [dict(ink='#1d120c', lamp='#ffcf8a', core='#fff0d2', dusk=(1., .89, .74)), dict(ink='#231218', lamp='#ffc890', core='#fff0e0', dusk=(.85, .70, 1.)), dict(ink='#10161e', lamp='#ffe2b4', core='#fff8ea', dusk=(.7, .82, 1.)), dict(ink='#f3ecd8', lamp='#ffd98a', core='#fff3d0', dusk=(.7, .9, .95))][look]
RW, DEEP, SEA = 178., -36., -3.; W = {}; LAMP = []


def floor_stuff():
    m = bpy.data.materials.new('floor'); m.use_nodes = True; m.node_tree.nodes.remove(psh(m)); c = node(m, 'TexCoord').outputs['Object']; t = node(m, 'TexNoise', noise_dimensions='4D'); t.inputs['Scale'].default_value, t.inputs['Detail'].default_value = 2.3, 1.2; link(m, c, t.inputs['Vector']); W['time'] = t.inputs['W']
    a, b, v = node(m, 'VectorMath', operation='SUBTRACT'), node(m, 'VectorMath', operation='SCALE'), node(m, 'VectorMath', operation='ADD'); a.inputs[1].default_value = (.5, .5, .5); link(m, t.outputs['Color'], a.inputs[0]); link(m, a.outputs[0], b.inputs[0]); b.inputs['Scale'].default_value = .042; link(m, c, v.inputs[0]); link(m, b.outputs[0], v.inputs[1]); v = v.outputs[0]
    old, new = tex(m, 'floor_old.png', v, 480)[0], tex(m, 'floor_new.png', v, 480)[0]; x = node(m, 'MixRGB'); W['new'] = x.inputs[0]; x.inputs[0].default_value = 0.; link(m, old.outputs[0], x.inputs[1]); link(m, new.outputs[0], x.inputs[2])
    n0, W['n0'] = tex(m, 'net0.png', v, 230., 0., True, True); n1, W['n1'] = tex(m, 'net1.png', v, 270., 35., True, True); q = calc(m, 'MINIMUM', n0.outputs[0], n1.outputs[0]); q = calc(m, 'MULTIPLY', q, q); reach = tex(m, 'reach.png', c, 480, 0., True)[0]; e = node(m, 'Emission'); link(m, x.outputs[0], e.inputs[0]); link(m, calc(m, 'ADD', 1., calc(m, 'MULTIPLY', calc(m, 'MULTIPLY', q, 3.4), reach.outputs[0])), e.inputs[1]); link(m, e.outputs[0], end(m)); return m


def water():
    m = pane('water', '#f2fdfb', .4); t = m.node_tree.nodes; b = node(m, 'Bump'); c, z = node(m, 'TexCoord'), node(m, 'TexNoise', noise_dimensions='4D'); z.inputs['Scale'].default_value, z.inputs['Detail'].default_value = 3.6, 2.5; W['skin'] = z.inputs['W']; link(m, c.outputs['Object'], z.inputs['Vector']); b.inputs['Distance'].default_value, b.inputs['Strength'].default_value = .05, .8; link(m, z.outputs[0], b.inputs['Height'])
    for q in list(t):
        if q.bl_idname in ('ShaderNodeBsdfGlossy', 'ShaderNodeFresnel'): link(m, b.outputs[0], q.inputs['Normal'])
    return m


def flower(r):
    m = matte('petal', '#fffaf0', .5); u, s, k = node(m, 'TexCoord'), node(m, 'SeparateXYZ'), node(m, 'ValToRGB'); link(m, u.outputs['UV'], s.inputs[0]); link(m, s.outputs[0], k.inputs[0]); e = k.color_ramp.elements; e[0].position, e[1].position = .10, .52; e[0].color, e[1].color = hexc('#ffb21e'), hexc('#fffaf0'); link(m, k.outputs[0], psh(m).inputs['Base Color']); link(m, k.outputs[0], psh(m).inputs['Emission Color']); psh(m).inputs['Emission Strength'].default_value = .30; psh(m).inputs['Subsurface Weight'].default_value = .0; nu, nv = 14, 13
    for i in range(5):
        a = math.radians(i * 72); u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(-1, 1, nv), indexing='ij'); w = r * .40 * np.sin(np.pi * np.clip(u * .84 + .10, 0, 1)) ** .70; y = r * (.03 + .97 * u) - r * .05 * v ** 2; x = v * w + r * .16 * u ** 2; z = 1.5 + r * (.30 * u - .16 * u ** 2.2) + r * .13 * v * (1 - .3 * u) + .10 * r * v ** 2 * u; c, s_ = math.cos(a), math.sin(a); V = np.stack([x * c + y * s_, -x * s_ + y * c, z], -1).reshape(-1, 3); p, q = np.meshgrid(np.arange(nu - 1), np.arange(nv - 1), indexing='ij'); o = mesh('petal', V, np.stack([p * nv + q, p * nv + q + 1, (p + 1) * nv + q + 1, (p + 1) * nv + q], -1).reshape(-1, 4), m, 0); l = np.zeros(len(o.data.loops), np.int32); o.data.loops.foreach_get('vertex_index', l); o.data.uv_layers.new(name='map').data.foreach_set('uv', np.stack([u, v * .5 + .5], -1).reshape(-1, 2).astype(np.float32)[l].ravel())


def build():
    part('water'); fl = floor_stuff(); lathe('floor', [(.01, DEEP), (90, DEEP), (153, DEEP), (153.3, -22), (160.5, -22), (160.8, -12), (171, -12)], fl, 240, 30).scale = (RW / 167, RW / 167, 1); a = disc(RW + 1.5, n=240); mesh('sea', [(0, 0, SEA)] + [(*p, SEA) for p in a], [(0, i + 1, (i + 1) % 240 + 1) for i in range(240)], water(), 0); part('')
    st_ = mat('stone', '#c9b79d', .55, 0., Coat_Weight=.22, Coat_Roughness=.3); picture(st_, 'stone.png', 480); bump(st_, image(st_, 'stone_h.png', 480, data=True).outputs[0], .03, .7)
    lathe('lip', [(RW, -14), (RW, 1), (RW + 1.2, 3.4), (RW + 3.4, 4.4), (RW + 17, 4.6), (RW + 17.6, 4.4)], st_, 480, 35); lathe('rim', [(RW + 17.6, 0), (RW + 17.6, 10.5), (RW + 18.6, 12.4), (RW + 20.6, 13.2), (RW + 78, 14.2), (RW + 86, 6)], st_, 480, 35)
    brass = metal('brass', (.80, .60, .34), .25)
    for i in range(12):
        x, y, _ = at(i * 30, RW + 10.2); m = light(f'l{i}', P['core'], 1.3); LAMP.append((m, [])); lathe('cup', [(5.3, 4.2), (5.3, 5.6), (4.2, 5.9), (3.9, 4.9)], brass, 40, xy=(x, y)); ball('glow', (x, y, 4.6), 3.9, m, (1, 1, .45), seg=28)
        for r, z, e, s in ((RW + 8.5, 15, .34, .06), (RW - 5, 9, .42, .08)): p = at(i * 30, r, z); d = bpy.data.lights.new('lamp', 'POINT'); d.energy, d.color, d.shadow_soft_size = e, hexc(P['lamp'])[:3], s; o = bpy.data.objects.new('lamp', d); o.location = [v * U for v in p]; o.visible_camera = o.visible_glossy = False; col.objects.link(o); LAMP[-1][1].append((d, e))
    ink = mat('ink', P['ink'], .75); z = 13.75; r = RW + 41.
    for a, s, t in ((-45, 'sun', '21°'), (0, None, 'WED 17'), (45, 'heart', '68')): around(t, a, r, 20.5, z, ink, 'jost_600', 1.05, False, s, 25)
    for a, s, t in ((135, 'battery', '78%'), (180, 'steps', '6,432'), (225, 'mail', '2')): around(t, a, r, 20.5, z, ink, 'jost_600', 1.05, True, s, 25)
    part('flower'); flower(19.); part('')
    for i, (z_, k) in enumerate(((6, .17), (22, .17), (40, .15))): part(f's{i}'); m = decal(f's{i}', 'steam.png', 400, k=.62); W[f's{i}'] = m; o = mesh('steam', [(-200, -200, z_), (200, -200, z_), (200, 200, z_), (-200, 200, z_)], [(0, 1, 2, 3)], m, 0); o.visible_shadow = o.visible_glossy = o.visible_diffuse = False; fade_(m, k)
    part(''); sky('#0b1220', '#6f86b4', .75); lamp(318, 36, (5, 5), 15.5, P['dusk'], see='matt'); lamp(120, 55, (8, 8), 1.4, (.75, .80, 1), see='matt'); lamp(285, 24, (5, 3), 1.3, (1, .72, .55), see='shine'); lamp(330, 58, (5, 1.), 1.6, P['dusk'], see='shine')


def fade_(m, v): m.node_tree.nodes['fade'].inputs[0].default_value = v
def pose(n):
    k = n.new; W['new'].default_value = ease((k + .1) / .9); W['time'].default_value = n.t * .42; W['skin'].default_value = n.t * .5; w = n.w
    W['n0'].inputs['Location'].default_value = (.5 + n.t * .012 + .05 * w, .5 + n.t * .008, 0); W['n1'].inputs['Location'].default_value = (.5 - n.t * .010 + .05 * w, .5 + n.t * .011, 0)
    for i, (m, L) in enumerate(LAMP):
        d = (n.s / 5 - i) % 12; v = .62 + .75 * max(0., 1 - min(d, 12 - d)) ** 1.2 if k < 0 or k > 1.6 else .62 + .9 * math.exp(-((k * 7.5 - min(i, 12 - i) - .5) / 1.1) ** 2) + .4 * (i == 0) * ease(k); shine(m, 1.75 * v); [setattr(q, 'energy', e * v * 1.25) for q, e in L]
    v = n.t * 2 * math.pi / 12; move('flower', n.second, x=76 + 3 * math.sin(v), y=-112 + 2.4 * math.cos(v * 2), z=SEA, tip=3 * math.sin(v * 3), toward=n.t * 40)
    for i, (sx, sy, q) in enumerate(((5, 2, .5), (-4, 3, .4), (3, -4, .3))): move(f's{i}', a=(1.1, -.8, .7)[i] * n.t + 40 * i, x=(6 + 5 * i) * w)
