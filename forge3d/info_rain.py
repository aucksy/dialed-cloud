"""RAINY WINDOW: warm inside, a canal street in the blue hour outside, and somebody wrote the time into the fog of the glass. Through the strokes you look out clearly. Drops run; at the new minute the last figure fogs over and a finger writes the next one."""
exec(compile(open(os.path.join(HERE, 'info_w2kit.py'), encoding='utf8').read(), 'info_w2kit.py', 'exec'), globals())
LEAN, SWING, GLOW, EXP = 4., 22., .18, .12
W = {}


def clear_of(m, when, mask, k, soft=.02):
    """how clean the glass is where `mask` was touched before the moment k"""
    a = calc(m, 'SUBTRACT', k, when); return calc(m, 'MULTIPLY', mask, calc(m, 'MINIMUM', calc(m, 'MAXIMUM', calc(m, 'DIVIDE', a, soft), 0.), 1.))


def window():
    m, o = bare('fog'); out_, q1 = image(m, 'rain_out.png', 640, 640, 0, 0); soft, q2 = image(m, 'rain_fog.png', 640, 640, 0, 0); ink, when, run, rw, thick = [image(m, f'rain_{f}.png', 480, 480, 0, 0, data=True)[0] for f in ('ink', 'when', 'run', 'runwhen', 'thick')]; W['slide'] = [q1, q2]
    sep = lambda i: (lambda s: (link(m, i.outputs[0], s.inputs[0]), s.outputs)[1])(node(m, 'SeparateColor')); I, T, R, RT = sep(ink), sep(when), sep(run), sep(rw); W['fade8'], W['write9'] = num(m, 1.), num(m, 0.); W['r'], W['rf'] = [num(m) for _ in range(3)], [num(m) for _ in range(3)]
    c = calc(m, 'MAXIMUM', I[0], calc(m, 'MULTIPLY', I[1], W['fade8'].outputs[0])); c = calc(m, 'MAXIMUM', c, clear_of(m, T[2], I[2], W['write9'].outputs[0]))
    for i in range(3): a = clear_of(m, RT[i], R[i], W['r'][i].outputs[0], .01); old = calc(m, 'MAXIMUM', calc(m, 'SUBTRACT', 1., calc(m, 'MULTIPLY', calc(m, 'SUBTRACT', W['r'][i].outputs[0], RT[i]), 1.5)), .25); c = calc(m, 'MAXIMUM', c, calc(m, 'MULTIPLY', calc(m, 'MULTIPLY', a, old), W['rf'][i].outputs[0]))
    f = calc(m, 'MULTIPLY', calc(m, 'SUBTRACT', 1., c), thick.outputs[0]); edge = calc(m, 'MULTIPLY', calc(m, 'MULTIPLY', c, calc(m, 'SUBTRACT', 1., c)), 4.)      # the fog stands a little thicker where the finger pushed it
    k = blend(m, f, out_.outputs[0], soft.outputs[0]); k = blend(m, calc(m, 'MULTIPLY', edge, .16), k, '#eef4f8'); shown(m, o, k); card('glass', 484, 484, 0, 0, 0, m)


def water():
    """a drop: it shows the whole street small and upside down, dark at the rim, with one warm and one cold point of light"""
    m = mat('drop', '#000000', .04, 0., Specular_IOR_Level=.6); g, s, i = node(m, 'NewGeometry'), node(m, 'SeparateXYZ'), node(m, 'TexImage', extension='EXTEND', interpolation='Cubic'); i.image = bpy.data.images.load(os.path.abspath(os.path.join(prep, 'rain_out.png')), check_existing=True); link(m, g.outputs['Normal'], s.inputs[0]); c = node(m, 'CombineXYZ')
    link(m, calc(m, 'SUBTRACT', .5, calc(m, 'MULTIPLY', s.outputs[0], .42)), c.inputs[0]); link(m, calc(m, 'SUBTRACT', .47, calc(m, 'MULTIPLY', s.outputs[1], .36)), c.inputs[1]); link(m, c.outputs[0], i.inputs[0]); rim = calc(m, 'POWER', s.outputs[2], .55); k = blend(m, 1., i.outputs[0], '#ffffff'); q = node(m, 'MixRGB', blend_type='MULTIPLY'); q.inputs[0].default_value = 1.; link(m, i.outputs[0], q.inputs[1]); link(m, rim, q.inputs[2]); link(m, q.outputs[0], psh(m).inputs['Emission Color']); psh(m).inputs['Emission Strength'].default_value = 1.9; return m


def drop(x, y, r, m, seg=20, tall=1.16):
    """one drop on the glass: flat, heavier below"""
    u, v = np.meshgrid(np.linspace(0, 2 * np.pi, seg, endpoint=False), np.linspace(0, np.pi / 2, 8)); X, Y, Z = np.sin(v) * np.cos(u), np.sin(v) * np.sin(u), np.cos(v); X = X * (1 - .16 * np.clip(Y, 0, 1)); Y = Y * np.where(Y > 0, tall * 1.1, tall * .95); return np.stack([x + r * X, y + r * Y, .3 + r * .62 * Z], -1).reshape(-1, 3)


def drops(n, L, m, seg=20):
    V, F = [], []
    for i, (x, y, r) in enumerate(L): a, b = np.meshgrid(np.arange(7), np.arange(seg), indexing='ij'); b2 = (b + 1) % seg; V.append(drop(x, y, r, m, seg, 1.16 if r > 1.6 else 1.)); F.append(np.stack([a * seg + b, (a + 1) * seg + b, (a + 1) * seg + b2, a * seg + b2], -1).reshape(-1, 4) + i * 8 * seg)
    o = mesh(n, np.concatenate(V), np.concatenate(F), m, 0); o.visible_shadow = False; return o


def build():
    J = json.load(open(os.path.join(prep, 'rain.json'))); W['ways'] = [np.array(w) for w in J['ways']]; part(''); window(); w = water(); B = J['beads']; drops('beads', [b[:3] for b in B if not b[3]], w, 10)
    part('b8'); [b for b in B if b[3]] and drops('beads8', [b[:3] for b in B if b[3]], w, 10); part(''); D_ = J['drops']
    for i, (x, y, r) in enumerate(D_): part('b8' if i == J['n8'] else 'b9' if i > J['n8'] else f'hang{i}'); drops('d', [(x, y, r)], w, 28)
    g = np.random.default_rng(4); W['free'] = []
    for i, (x, y, r) in enumerate([(-196, 84, 5.4), (-204, 20, 3.6), (203, 96, 4.6), (209, 26, 6.), (196, -40, 3.8), (-188, -58, 4.6), (-20, 214, 4.4), (118, 196, 5.2), (-112, 148, 3.6), (148, 152, 3.8), (4, 104, 3.2), (20, -62, 4.2), (-28, -112, 4.8), (172, -96, 5.), (-178, 128, 3.2)]): part(f'free{i}'); drops('f', [(x, y, r), (x + g.uniform(-7, 7), y + r * 2.4, r * .42)], w, 28); W['free'].append((x, y, r))
    for i in range(3): part(f'run{i}'); drops('r', [(0, 0, (5.6, 5., 4.8)[i])], w, 28)
    part('')                                                                # the sill of painted wood, a warm cup
    p = gloss('paint', '#efe4d2', .22); psh(p).inputs['Coat Weight'].default_value = .35; grain(p, 30, .05); plate('sill', [rr(620, 20, 5, 0, -180)], 2, 44, p, 4.5, 5); plate('front', [rr(620, 70, 1, 0, -222)], 2, 30, p, 1.); plate('bead', [rr(620, 6, 3, 0, -196)], 30, 5, p, 2.4, 4)
    e = gloss('cup', '#d8492f', .08); inn = gloss('inn', '#f6ead8', .1); z = 24; spun('cup', [(0, -169.5), (15, -169.5), (17, -168.5), (18, -166), (21.5, -160), (25.5, -150), (28, -138), (29, -126), (29.6, -117), (29.9, -115.2), (29.4, -114.4), (28.6, -115), (28, -118), (26, -140), (0, -160)], e, 0, 0, z, 160, 40, .62); a = np.linspace(-1.35, 1.35, 30); tube('ear', [(27 + 15 * math.cos(t) - (2 if abs(t) > 1.2 else 0), -139 + 13.5 * math.sin(t), z + 2) for t in a], [3.1 - .7 * math.cos(t) for t in a], e, 14)
    part('steam'); W['steam'] = steam('steam', 62, 80, 0, -80, 30)
    part(''); sky('#2a1c12', '#31425c', .55); lamp(232, 34, (4, 3), 5.2, (1, .74, .46)); lamp(150, 50, (5, 2), 1.5, (1, .80, .58)); lamp(20, 30, (6, 2), 1.3, (.55, .74, 1)); lamp(318, 60, (1.2, 1.2), 9., (1, .86, .66), see='shine')


def pose(n):
    w = n.w; t = n.t; new = n.new
    for q in W['slide']: q.inputs['Location'].default_value[0] = .5 - .035 * w
    W['fade8'].outputs[0].default_value = 1 - ease((new + .75) / .6); W['write9'].outputs[0].default_value = ease((new + .12) / .85) * 1.06 if new > -.12 else 0.; move('b8', show=new < -.35); move('b9', show=new > .8)
    for i, (per, at0) in enumerate(((7.5, 2.9), (9., 6.2), (6.2, 1.1))):                                # three drops run: they wait, then they go on
        u = ((t + at0) / per) % 1.; v = u * 1.25; v = min(1.02, v - .022 * math.sin(2 * math.pi * v * 7)); P = W['ways'][i]; j = min(len(P) - 1, max(0, v) * (len(P) - 1)); a, b = P[int(j)], P[min(len(P) - 1, int(j) + 1)]; x, y = a + (b - a) * (j - int(j)); move(f'run{i}', x=x + 0, y=y, show=0 < v < 1.); W['r'][i].outputs[0].default_value = v; W['rf'][i].outputs[0].default_value = 1 - ease((u - .80) / .18)
    lag = late(n, .12)
    for i, (x, y, r) in enumerate(W['free']): k = r / 5.; d = (8 + 9 * k) * lag; move(f'free{i}', x=d, y=-abs(d) * .45, a=-24 * lag, about=(x, y))
    for i in range(3): x, y, r = 0, 0, 0; move(f'hang{i}', x=3.5 * lag, y=-.5 * abs(lag), k=1.)
    W['steam'].inputs['Location'].default_value = (.25 * lag, -.32 * t, .11 * t)
