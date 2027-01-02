"""STILL, second try: a bowl of black lacquer, polished like a mirror, with one slim golden lip. In the water lie only the evening sky and one dark branch. A drop falls each second with a clear crown; its rings run out and break the picture. Slim golden hands float over it and see themselves."""
exec(open(os.path.join(HERE, 'info_r4kit.py'), encoding='utf8').read(), globals())
LEAN, SWING, GLOW, EXP, GLASS = 5., 16., .10, 0., True
P = [dict(gold=(1., .76, .40), body='#050507', pet=('#e58aa2', '#fff1ee')), dict(gold=(.93, .94, .95), body='#04110d', pet=('#e8c868', '#fffbe9')), dict(gold=(1., .66, .50), body='#16060a', pet=('#c98ae0', '#fbf0ff')), dict(gold=(.92, .93, .95), body='#08090c', pet=('#e88a72', '#fff3ec'))][look]
RW, H_ = 186., 150.; W = {}
# for the watch (info_parts.py): the bowl with its hole; the middle of the water with one drop, a row of pictures; the drop alone; the quiet water. Sky, branch and the rings outside are worked out by forge/still_art.py with the same water
WATCH, ROW, FLAT = 'ONLY' in globals(), 10, 100.
if WATCH: APART = dict(mirror=('heaven',), live=('branch', '*im', 'facts'), base=dict(clear=True, w=(0, -1, 1)), turn=dict(hour=8, minute=8),
                       layers={**{f'row{i:02d}': dict(parts=('water', 'heaven', 'crown', 'b[0-9]*', 'jet'), t=36 + i / ROW + .05 - .16, box=(-84, -84, 84, 84)) for i in range(ROW)}, 'flat': dict(parts=('water', 'heaven'), t=FLAT), 'drop': dict(parts=('water', 'heaven', 'drop'), t=2 * FLAT, box=(-20, -20, 20, 20)), 'petal': dict(parts=('petal',)), 'lip': dict(parts=('lip', 'marks', 'water', 'heaven'), t=FLAT)})


def seen(o, camera=True, glossy=True): o.visible_camera, o.visible_glossy = camera, glossy; o.visible_diffuse = False; o.visible_shadow = camera; return o
def water():
    """black water: a mirror for what hangs over it, with a deep colour below"""
    m = bpy.data.materials.new('water'); m.use_nodes = True; t = m.node_tree; t.nodes.remove(t.nodes['Principled BSDF']); a, b, x, d, l, e = node(m, 'Emission'), node(m, 'BsdfGlossy'), node(m, 'MixShader'), node(m, 'TexCoord'), node(m, 'VectorMath', operation='LENGTH'), node(m, 'MixRGB'); b.inputs['Roughness'].default_value = .0; b.inputs[0].default_value = (1, 1, 1, 1); x.inputs[0].default_value = .74
    link(m, d.outputs['Object'], l.inputs[0]); r = calc(m, 'DIVIDE', l.outputs['Value'], U); v = node(m, 'Value'); W['gold'] = v.outputs[0]; g = calc(m, 'DIVIDE', calc(m, 'SUBTRACT', r, v.outputs[0]), 4.); g = calc(m, 'EXPONENT', calc(m, 'MULTIPLY', calc(m, 'MULTIPLY', g, g), -1.)); link(m, g, e.inputs[0]); e.inputs[1].default_value = hexc('#060b16'); e.inputs[2].default_value = (1.6, .95, .38, 1); link(m, e.outputs[0], a.inputs[0]); link(m, a.outputs[0], x.inputs[1]); link(m, b.outputs[0], x.inputs[2]); link(m, x.outputs[0], end(m)); return m


NR, NA = 200, 360
def skin(t):
    """the water at the time t: the rings of the last five drops, each runs out, gets longer and weaker, and a breath of wind"""
    r = np.linspace(.5, RW, NR)[:, None]; a = np.linspace(0, 2 * np.pi, NA, endpoint=False)[None]; h = np.zeros((NR, NA)); u = (t + .16) % 1.
    for j in range(1 if WATCH else 6):
        g = u + j; r0, lam, w, s = 5 + 47 * g ** .94, 8.5 + 4.6 * g, 9 + 7.5 * g, .105 * math.exp(-.72 * g) * ease(g / .1); q = r - r0 + (.5 + .5 * g) * np.sin(3 * a + j * 2.1) * .5; h += s * lam / 6.283 * np.cos(6.283 * q / lam) * np.exp(-(np.abs(q) / w) ** 1.9)
    if WATCH and t >= FLAT: h *= 0; u = .9
    h -= 3.2 * np.exp(-(r / 15.) ** 2) * ease(u / .1) * (1 - ease((u - .25) / .2)); x, y = r * np.sin(a), r * np.cos(a); h += (not WATCH) * (.02 * np.sin(x / 13. + y / 21. + t * 1.05) + .02 * np.sin(-x / 23. + y / 12. + t * 1.05 * 2)); h *= 1 - ease_np((r - RW + 14) / 14) * .6; return np.stack([x, y, h], -1).reshape(-1, 3)
def ease_np(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)


CG = np.random.default_rng(6); NC = 13; CA = np.arange(NC) * 2 * np.pi / NC + CG.normal(0, .10, NC); CH = CG.uniform(.5, 1.2, NC); SEG = 312; LV = np.r_[np.linspace(0, 1, 14), np.linspace(1, 0, 14)]; SIDE = np.r_[np.ones(14), -np.ones(14)]
def CR(a): return sum(h * np.exp(-((((a - c + np.pi) % (2 * np.pi)) - np.pi) / .105) ** 2) for c, h in zip(CA, CH))
def crown(u):
    """the crown of the drop: a clear wall with an outer and an inner skin that rises, opens and falls, with thirteen uneven points"""
    a = np.linspace(0, 2 * np.pi, SEG, endpoint=False); q = min(1., u / .40); R, H = 11 + 21 * q ** .6, 23 * math.sin(math.pi * min(1, q)) ** .8 if q < 1 else .01; sp = CR(a); V = []
    for l, s in zip(LV, SIDE): th = (1.5 - .75 * l + .5 * sp * l) * (1 if 0 < l < 1 or l == 0 else .55); r = R * (.80 + .30 * l ** 1.7) + 6.5 * l ** 2 * sp + 3.5 * math.exp(-l * 9) * s + th * s; V.append(np.stack([r * np.sin(a), r * np.cos(a), .15 + H * l * (.62 + .62 * sp * l)], -1))
    return np.concatenate(V)


def petal(L):
    """one petal: hollow like a small boat, thin, a notch at the wide end"""
    nu, nv = 30, 25; u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(-1, 1, nv), indexing='ij'); w = L * .37 * np.sin(np.pi * np.clip(u * .80 + .06, 0, 1)) ** .85; y = L * (u - .5) - L * .10 * np.exp(-(v / .22) ** 2) * u ** 9 - L * .05 * v ** 2 * u; x = v * w; z = .9 + L * (.17 * v ** 2 * (.5 + .7 * u) + .30 * (u - .42) ** 2 + .012 * np.sin(v * 9) * u); p, q = np.meshgrid(np.arange(nu - 1), np.arange(nv - 1), indexing='ij'); return np.stack([x, y, z], -1).reshape(-1, 3), np.stack([p * nv + q, p * nv + q + 1, (p + 1) * nv + q + 1, (p + 1) * nv + q], -1).reshape(-1, 4), np.stack([u, v * .5 + .5], -1).reshape(-1, 2)


def withuv(o, UV): q = np.zeros(len(o.data.loops), np.int32); o.data.loops.foreach_get('vertex_index', q); o.data.uv_layers.new(name='map').data.foreach_set('uv', np.asarray(UV, np.float32)[q].ravel()); return o


def build():
    gold = metal('gold', P['gold'], .14); lac = mat('lacquer', P['body'], .03, 0., Coat_Weight=.22, Coat_Roughness=.015, Coat_IOR=1.45, Specular_IOR_Level=.27)
    lathe('rim', ([(RW - 8, -30), (RW - 1, -2)] if not WATCH else [(RW - .2, -2)]) + [ (RW + 1.6, 9), (RW + 3.5, 11.6), (RW + 7, 12.5), (RW + 16, 12.7), (RW + 34, 12.5), (RW + 46, 11.4), (RW + 54, 7), (RW + 60, -12)], lac, 480, 60)
    a = np.linspace(0, 2 * np.pi, 480, endpoint=False); part('lip' if WATCH else ''); tube('lip', np.stack([(RW + 2.4) * np.sin(a), (RW + 2.4) * np.cos(a), np.full(480, 11.4)], -1), 1.9, gold, 16, True)
    part('water'); i, j = np.meshgrid(np.arange(NR - 1), np.arange(NA), indexing='ij'); j2 = (j + 1) % NA; W['o'] = mesh('water', skin(0.), np.stack([i * NA + j, (i + 1) * NA + j, (i + 1) * NA + j2, i * NA + j2], -1).reshape(-1, 4), water(), 0); part('')
    # what the water sees: the sky and one branch
    part('heaven'); sk = light('sky', '#ffffff', 1.2); i = image(sk, 'sky.png', 960); i.extension = 'EXTEND'; link(sk, i.outputs[0], psh(sk).inputs['Emission Color']); seen(mesh('sky', [(-2600, -2600, 1900), (2600, -2600, 1900), (2600, 2600, 1900), (-2600, 2600, 1900)], [(0, 1, 2, 3)], sk, 0), False)
    part('branch'); q = 240 * (1 + H_ / 2400.); seen(mesh('branch', [(-q, -q, H_), (q, -q, H_), (q, q, H_), (-q, q, H_)], [(0, 1, 2, 3)], decal('branch', 'branch.png', 2 * q, k=1.), 0), False)
    part('petal'); m = matte('petal', '#ffffff', .5); r, u, s = node(m, 'ValToRGB'), node(m, 'TexCoord'), node(m, 'SeparateXYZ'); link(m, u.outputs['UV'], s.inputs[0]); link(m, s.outputs[0], r.inputs[0]); e = r.color_ramp.elements; e[0].position, e[1].position = .0, .55; e[0].color, e[1].color = hexc(P['pet'][0]), hexc(P['pet'][1]); link(m, r.outputs[0], psh(m).inputs['Base Color']); link(m, r.outputs[0], psh(m).inputs['Emission Color']); psh(m).inputs['Emission Strength'].default_value = .5; V, F, UV = petal(36.); withuv(mesh('petal', V, F, m, 0), UV)
    # slim hands, and their image in the water
    pale = tuple(np.array(P['gold']) * .55 + np.array((1., .97, .86)) * .45); hg = metal('hands', pale, .16); psh(hg).inputs['Emission Color'].default_value = (*pale, 1); psh(hg).inputs['Emission Strength'].default_value = .68; gim = light('gim', tuple(np.array(P['gold']) * (.7, .55, .42)), .20)
    for p, L, w, t in (('hour', 124, 9.7, 46), ('minute', 178, 6.2, 46)):
        b = t + (L - t) * .24; V = np.array([(0, t, 0), (w, b, 0), (0, L, 0), (-w, b, 0), (0, b, 3.6)]); part(p); o = mesh(p, V + (0, 0, 30 if p == 'hour' else 35), [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], hg, 1); o.visible_glossy = False
        part(p + 'im'); seen(mesh('im', V * (.8, 1, 0) + (0, 0, 44), [(0, 1, 2, 3)], gim, 0), False)
    clear = mat('clear', '#ffffff', 0., 0., Transmission_Weight=1., IOR=1.36)
    part('crown'); k = len(LV); i, j = np.meshgrid(np.arange(k - 1), np.arange(SEG), indexing='ij'); j2 = (j + 1) % SEG; W['c'] = mesh('crown', crown(.16), np.stack([i * SEG + j, (i + 1) * SEG + j, (i + 1) * SEG + j2, i * SEG + j2], -1).reshape(-1, 4)[:, ::-1], clear, 0)
    for i in range(NC): part(f'b{i}'); ball('bead', (0, 0, 0), 3., clear, seg=24)
    part('jet'); lathe('jet', [(9, .2), (5.2, 4), (3.4, 11), (2.8, 20), (0, 23)][::-1], clear, 48); ball('jetb', (0, 0, 27), 5.4, clear, seg=32); part('drop'); ball('drop', (0, 0, 0), 7., clear, (1, 1, 1.12), seg=40); part('')
    # inlays of gold in the lacquer: twelve hours, four facts
    n0 = set(col.objects); leaf = metal('leaf', P['gold'], .3); psh(leaf).inputs['Emission Color'].default_value = (*P['gold'], 1); psh(leaf).inputs['Emission Strength'].default_value = .5
    part('marks' if WATCH else '')
    for i in range(12): plate('hour', [shift(rr(4. if i % 3 == 0 else 2.2, 12, .8, 0, RW + 11.8), a=i * 30)], 12.6, .5, leaf, .12)
    part('facts' if WATCH else '')
    around('WED 17', 0, RW + 32, 19.5, 12.6, leaf, 'jost_600', 1.06, thick=.15, bevel=.05); [around(t, a, RW + 32 + 2. * (s == 'battery'), 19.5, 12.6, leaf, 'jost_600', 1.06, True, s, 20.5 if s == 'battery' else 23, thick=.15, bevel=.05) for a, s, t in ((180, 'steps', '6,432'), (232, 'heart', '68'), (128, 'battery', '78%'))]
    part('')
    for o in set(col.objects) - n0: o.visible_shadow = False
    sky('#07080c', '#7f8ba0', .45); lamp(318, 40, (4.4, 4.4), 8., (1, .94, .86), see='matt'); lamp(120, 50, (8, 8), 1.2, (.7, .82, 1), see='matt'); lamp(320, 40, (4.6, 1.6), 6., (1, .95, .88), see='shine'); lamp(290, 26, (4.5, 1.2), 2., (1, .95, .9), see='shine'); lamp(60, 30, (4.5, 1.2), 2.6, (1, .86, .78), see='shine'); lamp(180, 26, (6, 1.), 1.6, (1., .72, .74), see='shine')


def pose(n):
    u = (n.t + .16) % 1. if not (WATCH and n.t >= FLAT) else .71 + .1 * (n.t > FLAT); refresh(W['o'], skin(n.t)); on = u < .40; refresh(W['c'], crown(min(u, .399))); move('crown', show=on); q = u / .40
    for i in range(NC): k = CH[i] * .55 + .45; r = (30 + 30 * q * k) * (.55 + .45 * min(1, q * 2)); z = max(.5, 34 * k * math.sin(math.pi * min(1, .12 + .9 * q))); move(f'b{i}', x=r * math.sin(CA[i]), y=r * math.cos(CA[i]), z=z, k=.35 + .55 * k, show=on and q > .1)
    j = (u - .36) / .30; move('jet', k=(1, 1, max(.05, math.sin(math.pi * min(1, max(0, j))))), show=0 < j < 1); d = (u - .72) / .28; move('drop', z=300 * (1 - d * d) if d > 0 else 0, k=1.4 if -.6 < n.new < 0 else 1., show=d > 0)
    for p, a in (('hour', n.hour), ('minute', n.minute)): move(p, a); move(p + 'im', a, x=6. + 9 * n.w, y=-10.)
    move('heaven', x=170 * n.w, y=60 * n.w); move('branch', x=24 * n.w, y=6 * n.w); v = n.t * 2 * math.pi; move('petal', 118 + n.t * 6, x=-96 + 1.6 * math.sin(v / 5) + 7 * n.w, y=-62 + 1.4 * math.cos(v / 4), z=.35 * math.sin(v), tip=2.5 * math.sin(v - .6), toward=57)
    W['gold'].default_value = 5 + 47 * (n.new + .16) ** .94 * 1.6 if 0 <= n.new < 2.4 else -99.
