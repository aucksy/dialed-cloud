"""wow_logo.py: the second logo ideas of Dialed, signs without letters, made of metal, enamel and stone.   blender -b -P wow_logo.py -- <scene> <look> <prep folder> out.png pixels samples
The shapes are the same as the flat marks (marks.py). The tools (mat, lathe, tube, lamp ...) are the first part of wow.py."""
import os, sys
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D); W = open(os.path.join(D, 'wow.py'), encoding='utf8').read(); G = globals(); __file__ = os.path.join(D, 'wow.py'); exec(compile(W[:W.index('# ---------- the faces')], 'wow.py', 'exec'), G)
W5 = open(os.path.join(D, 'wow5.py'), encoding='utf8').read(); exec(compile(W5[:W5.index('def logoA')], 'wow5.py', 'exec'), G)
import marks
at_ = lambda a, r, z=0.: (*marks.at(a, r), z); FINE = (1., .74, .40)


def rays(m, x0, y0, aniso=.85, bend=0.):
    """metal brushed in straight lines out of one point"""
    g, s, c, n = node(m, 'NewGeometry'), node(m, 'VectorMath', operation='SUBTRACT'), node(m, 'VectorMath', operation='CROSS_PRODUCT'), node(m, 'VectorMath', operation='NORMALIZE'); link(m, g.outputs['Position'], s.inputs[0]); s.inputs[1].default_value = (x0 * U, y0 * U, 0); link(m, s.outputs[0], c.inputs[0]); c.inputs[1].default_value = (0, 0, 1); link(m, c.outputs[0], n.inputs[0]); link(m, n.outputs[0], psh(m).inputs['Tangent']); psh(m).inputs['Anisotropic'].default_value = aniso


def ground(c, rough=.5, coat=.0, crough=.1, dist=0., scale=40, **kw):
    m = mat('ground', c, rough, 0., Coat_Weight=coat, Coat_Roughness=crough, **kw)
    if dist: noise(m, scale, 6, (1, 1, 1), dist, .5)
    return m


def floor(m, z=0.): return mesh('floor', [(-420, -420, z), (420, -420, z), (420, 420, z), (-420, 420, z)], [(0, 1, 2, 3)], m, 0)


def day(k=1., key=11., el=34, warm=(1, .955, .89), fill=.55, small=1.5, top='#e9eef6', low='#3c3833'):
    """a morning window: one warm light from the upper left with a soft shadow, a pale room all around"""
    sky(low, top, fill * 1.45); lamp(318, el, (small, small), 4.6 * key * k * (4.4 / small) ** 2 * .23, warm, see='matt', dist=12)
    lamp(318, 44, (5, 5), 3.6 * k, warm, see='shine'); lamp(300, 24, (6, 2.6), 2.2 * k, warm, see='shine'); lamp(330, 68, (7, 1.2), 4.5 * k, see='shine'); lamp(110, 34, (5, 2.5), .9 * k, (.86, .93, 1), see='shine'); lamp(210, 30, (6, 1.2), .8 * k, (1, .9, .78), see='shine')


def night(k=1., warm=(1, .95, .86)):
    """a jeweller's table: a large light from the upper left that fades, thin ones for the edges"""
    sky('#07070a', '#72757f', .65); lamp(318, 36, (2, 2), 80 * k, warm, see='matt', dist=12); lamp(120, 55, (8, 8), 1.1 * k, (.8, .88, 1), see='matt')
    for q, w in ((1., .5), (.75, .6), (.5, .7), (.28, .9)): lamp(320, 52, (7 * q, 6 * q), 2.2 * w * k, warm, dist=11 + q * .02, see='shine')
    lamp(150, 36, (7, 1.6), 1.8 * k, (1, .84, .62), see='shine'); lamp(180, 58, (8, 3), 1. * k, (1, .88, .7), see='shine'); lamp(62, 24, (.9, 7), 4. * k, (1, .92, .80), see='shine'); lamp(236, 24, (.8, 6), 3. * k, (1, .88, .72), see='shine')


def gold(n='gold', rough=.17, c=FINE, **kw): return mat(n, c, rough, 1., Coat_Weight=.3, Coat_Roughness=.06, **kw)


def pearl(n='pearl', c='#fbf3ea'):
    m = mat(n, c, .16, 0., Coat_Weight=.6, Coat_Roughness=.10, Subsurface_Weight=.25, Subsurface_Scale=.05, Sheen_Weight=.25, Specular_IOR_Level=.7); f, q = node(m, 'LayerWeight'), node(m, 'ValToRGB'); link(m, f.outputs['Facing'], q.inputs[0]); e = q.color_ramp.elements; e[0].color, e[1].color = hexc('#fffaf2'), hexc('#b9c4d6'); e[1].position = .95
    for p, h in ((.18, '#fff3e6'), (.36, '#fbdfd6'), (.55, '#e3dcea'), (.72, '#cfe0dc')): e.new(p).color = hexc(h)
    link(m, q.outputs[0], psh(m).inputs['Base Color']); link(m, q.outputs[0], psh(m).inputs['Emission Color']); psh(m).inputs['Emission Strength'].default_value = .16; return m


def moon():
    """a moon window: ivory enamel, a gold edge, a deep blue sky under it, a gold moon that comes up behind the hill"""
    Z = load('window.npz'); big = [(-420, -420), (420, -420), (420, 420), (-420, 420)]; iv = ground(['#efe6d3', '#e7e4dc'][look % 2], .30, .55, .07); plate('dial', [big, [tuple(p) for p in Z['w1']]], -4, 11.4, 1.2, iv, 6)
    g = gold(rough=.15, c=(1., .70, .34)); plate('edge', [[tuple(p) for p in Z['w1']], [tuple(p) for p in Z['w0']]], -4, 11.4, 1.5, g, 6)
    b = mat('sky', '#08205e', .22, .35, Coat_Weight=1., Coat_Roughness=.03); c, v, r = node(b, 'TexCoord'), node(b, 'TexVoronoi'), node(b, 'ValToRGB'); v.inputs['Scale'].default_value = 26; link(b, c.outputs['Object'], v.inputs['Vector']); link(b, v.outputs['Distance'], r.inputs[0]); e = r.color_ramp.elements; e[0].position, e[1].position, e[0].color, e[1].color = .05, .09, (1, .8, .5, 1), (*hexc('#0c2f8e')[:3], 1); x, gr, mx = node(b, 'SeparateXYZ'), node(b, 'ValToRGB'), node(b, 'MixRGB', blend_type='MULTIPLY'); link(b, c.outputs['Object'], x.inputs[0]); mr = node(b, 'MapRange'); link(b, x.outputs[1], mr.inputs[0]); mr.inputs['From Min'].default_value, mr.inputs['From Max'].default_value = -1.2, 1.15; link(b, mr.outputs[0], gr.inputs[0]); e = gr.color_ramp.elements; e[0].color, e[1].color = (1.25, 1.35, 1.3, 1), (.22, .22, .34, 1); mx.inputs[0].default_value = 1.; link(b, r.outputs[0], mx.inputs[1]); link(b, gr.outputs[0], mx.inputs[2]); link(b, mx.outputs[0], psh(b).inputs['Base Color']); floor(b, -8)
    s = marks.SKY; q = np.linspace(0, 1, 60); f = mat('moongold', (1., .69, .32), .27, 1., Coat_Weight=.5, Coat_Roughness=.05); noise(f, 3.2, 4, (1, 1, 1), .012, .35); lathe('moon', [(1e-3, 10)] + [(s['m'] * k, -3 + 13 * math.sqrt(1 - k ** 2.1)) for k in q[1:]] + [(s['m'], -8)], f, 256, 0).location = (s['mx'] * U, s['my'] * U, 0)
    for x, y, r_ in marks.STARS: ball('star', (x, y, -2), r_ * .82, g, (1, 1, .7), seg=48)
    day(1., 9.5, 36, fill=.8)


def ginkgo():
    """one leaf of gold on green lacquer"""
    lean, q = -16., 760; u = np.linspace(-1, 1, 1500); v = np.linspace(.0, 1, 260) ** .8; Uu, Vv = np.meshgrid(u, v, indexing='ij'); x, y = marks.leaf_at(Uu, Vv); a = math.radians(lean); X, Y = x * math.cos(a) + y * math.sin(a) + 8, -x * math.sin(a) + y * math.cos(a) + 6
    sm = lambda a_, b_, t: np.clip((t - a_) / (b_ - a_), 0, 1) ** 2 * (3 - 2 * np.clip((t - a_) / (b_ - a_), 0, 1)); tri = lambda t: np.abs((t % 1) * 2 - 1); fine = tri(Uu * 19) ** 1.4 * (1 - sm(.55, .75, Vv)) + tri(Uu * 38) ** 1.4 * sm(.55, .75, Vv)      # the veins divide in two, as in the real leaf
    H = 7 + 13 * Vv ** 1.6 * (.35 + .65 * np.abs(Uu) ** 1.6) + 3.2 * np.sin(Uu * 9.5 + .6) * Vv ** 2.4 + 1.15 * fine * sm(.02, .3, Vv) - 3.4 * np.exp(-(1 - Vv) / .010) - 3. * np.exp(-(1 - np.abs(Uu)) / .012); n, k = Uu.shape; i, j = np.meshgrid(np.arange(n - 1), np.arange(k - 1), indexing='ij'); mesh('leaf', np.stack([X, Y, H], -1).reshape(-1, 3), np.stack([i * k + j, (i + 1) * k + j, (i + 1) * k + j + 1, i * k + j + 1], -1).reshape(-1, 4), gold(rough=.23), 0)
    s = np.linspace(0, 1, 60); S = marks.turn([(30 * t ** 2, -54 - 104 * t) for t in s], lean); tube('stem', [(p[0] + 8, p[1] + 6, 8.5 + 5 * t * (1 - t) - 7 * np.exp(-(t / .10) ** 2)) for p, t in zip(S, s)], np.minimum(5.9 - 1.7 * s, 1.2 + 34 * s), gold('g2', .18), 24); ball('end', (S[-1][0] + 8, S[-1][1] + 6, 7), 3.5, gold('g3', .18))
    floor(ground(['#083f30', '#7c0f14'][look % 2], .34, .8, .10)); night(1.1)


def noon():
    """three round plates that touch at twelve o'clock: hour, minute, second"""
    R = (156., 110., 60.); top = 156.; disc = lambda n, r, z, h, m: lathe(n, [(1e-3, z + h), (r - 1.8, z + h), (r - .9, z + h - .3), (r - .25, z + h - 1.), (r, z + h - 2), (r, z)], m, 720, 40)
    g = mat('sun', FINE, .33, 1.); rays(g, 0, top, .9); o = disc('hour', R[0], 0, 13, g); b = mat('blue', '#1440c0', .36, 1., Coat_Weight=1., Coat_Roughness=.03); rays(b, 0, top, .85); o = disc('minute', R[1], 13, 11, b); o.location = (0, (top - R[1] - .8) * U, 0)
    e = gold('edge', .12); o = lathe('rim', [(R[1] - 2.6 + 2. * math.cos(t), 24 + 2. * math.sin(t)) for t in np.linspace(0, 6.283, 17)], e, 720, 0); o.location = (0, (top - R[1] - .8) * U, 0)
    p = pearl(); q = np.linspace(0, 1, 60); o = lathe('second', [(1e-3, 24 + 24)] + [(R[2] * k, 24 + 24 * math.sqrt(1 - k ** 2.1)) for k in q[1:]], p, 360, 0); o.location = (0, (top - R[2] - 3.) * U, 0)
    floor(ground(['#0b163c', '#e9e2d4'][look % 2], .42, .5, .16)); night(1.15)


def twelve():
    """twelve petals cut from white stone; the one of this hour is gold and has moved out"""
    st = mat('marble', '#f3eee6', .34, 0., Coat_Weight=.25, Coat_Roughness=.12, Subsurface_Weight=.12, Subsurface_Scale=.06); c, n, r = node(st, 'TexCoord'), node(st, 'TexNoise'), node(st, 'ValToRGB'); n.inputs['Scale'].default_value, n.inputs['Detail'].default_value, n.inputs['Distortion'].default_value = 1.5, 7, 1.6; link(st, c.outputs['Object'], n.inputs['Vector']); link(st, n.outputs[0], r.inputs[0]); e = r.color_ramp.elements; e[0].position, e[1].position, e[0].color, e[1].color = .40, .50, (*hexc('#ece7de')[:3], 1), (*hexc('#fbf8f3')[:3], 1); link(st, r.outputs[0], psh(st).inputs['Base Color'])
    g = gold(rough=.16); s, w = np.meshgrid(np.linspace(0, 1, 160), np.linspace(-1, 1, 90), indexing='ij'); f = np.sin(np.pi * s ** (math.log(.5) / math.log(.60)))
    for k in range(12):
        now = k == 1; o = 16. if now else 0.; x, y = 23.5 * f * w, 33 + o + 114 * s; z = 2 + 15 * np.clip(f, 0, 1) ** .55 * (1 - np.abs(w) ** 1.25) + 1.5 * (1 - w ** 8); a = math.radians(k * 30); X, Y = x * math.cos(a) + y * math.sin(a), -x * math.sin(a) + y * math.cos(a); m, q = s.shape; V = np.stack([X, Y, z], -1).reshape(-1, 3); i, j = np.meshgrid(np.arange(m - 1), np.arange(q - 1), indexing='ij'); mesh('petal', V, np.stack([i * q + j, i * q + j + 1, (i + 1) * q + j + 1, (i + 1) * q + j], -1).reshape(-1, 4), g if now else st, 24)
        E = np.r_[V.reshape(m, q, 3)[:, 0], V.reshape(m, q, 3)[::-1, -1]]; L = len(E); i = np.arange(L); j = (i + 1) % L; mesh('side', np.r_[E, E * (1, 1, 0) - (0, 0, 1)], np.stack([i, j, j + L, i + L], -1), g if now else st, 0)
    floor(ground(['#93b2a1', '#b4c4cf'][look % 2], .75, 0., dist=.006, scale=30)); day(1., 10.5, 30)


def line():
    """one gold wire without an end, and a pearl on it"""
    P, X = marks.knot(**marks.LINE); n = len(P); X = sorted(X); x = np.array([c for c, o in X]); h = np.array([o for c, o in X], float); x3, h3 = np.r_[x - n, x, x + n], np.r_[h, h, h]; t = np.arange(n); i = np.searchsorted(x3, t, side='right') - 1; q = (t - x3[i]) / (x3[i + 1] - x3[i]); q = q * q * (3 - 2 * q); z = h3[i] * (1 - q) + h3[i + 1] * q; r = 8.4; pts = np.column_stack([P, 16 + z * 7.2])[::2]; tube('wire', pts, r, gold(rough=.21), 28, True)
    a, d, b = marks.BEAD; p = marks.bead(P); zz = pts[np.argmin(np.hypot(*(pts[:, :2] - p).T)), 2]; ball('bead', (*p, max(zz, b)), b, pearl(), seg=96); floor(ground(['#7c0c14', '#0a4a39'][look % 2], .36, .7, .12)); night(1.1)


def spring():
    """the balance spring, the heart of a watch: a thin band of blue steel round a ruby"""
    t = np.linspace(0, 1, 2600); a = 360 * 3.25 * t; a = a - a[-1] + 60; r = 34 + 116 * t; c = np.array([marks.at(x, y) for x, y in zip(a, r)]); T = np.gradient(c, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.column_stack([T[:, 1], -T[:, 0]]); w, h, z0, e = 4.4, 15., 7., 1.; S = [(-w, z0), (-w, z0 + h - e), (-w + .35 * e, z0 + h - .3 * e), (-w + e, z0 + h), (w - e, z0 + h), (w - .35 * e, z0 + h - .3 * e), (w, z0 + h - e), (w, z0)]; k, q = len(S), len(c); V = np.concatenate([np.column_stack([c + N * s, np.full(q, z)]) for s, z in S]); i, j = np.meshgrid(np.arange(k), np.arange(q - 1), indexing='ij'); i2 = (i + 1) % k; b = satin('blue steel', (.016, .05, .25), 330.); psh(b).inputs['Roughness'].default_value = .15; mesh('spring', V, np.stack([i * q + j, i * q + j + 1, i2 * q + j + 1, i2 * q + j], -1).reshape(-1, 4), b, 35)
    g = gold(rough=.12); s0 = marks.at(a[0], 34); tube('arm', [(s0[0] * .5, s0[1] * .5, 14), (*s0, 14)], 3.4, g, 20); lathe('collet', [(0, 20), (17, 20)] + [(21 + 3 * math.cos(x), 20 + 3 * math.sin(x)) for x in np.linspace(math.pi, 0, 14)] + [(24, 0)], g, 256, 40); p = marks.at(60, 150); lathe('stud', [(0, 25), (9.2, 25), (10.6, 24.4), (11.3, 23), (11.3, 0)], g, 128, 40).location = (p[0] * U, p[1] * U, 0)
    ru = mat('ruby', '#c4041c', .03, 0., IOR=1.76, Coat_Weight=1., Coat_Roughness=0., Emission_Color='#b00014', Emission_Strength=.12); q_ = np.linspace(0, 1, 40); lathe('ruby', [(1e-3, 29)] + [(17.6 * x, 20 + 9 * math.sqrt(1 - x ** 2.2)) for x in q_[1:]], ru, 128, 0)
    f = mat('silver', ['#e6ddcb', '#d9dde0'][look % 2], .42, .25, Coat_Weight=.3, Coat_Roughness=.12); noise(f, 60, 4, (1, 1, 1), .002, .4); floor(f); day(1., 10., 33)


globals()[name](); print(f'## built {name} in {time.time() - t0:.0f}s', flush=True); GLASS = False
exec(compile(W[W.index("cam = bpy.data.objects.new('cam'"):], 'wow.py', 'exec'), G)
