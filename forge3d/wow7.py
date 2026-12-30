# wow7.py: the second round (30 Dec 2026). wow.py reads this file, so all its tools are here.
import numpy as np


def tint(o, C):
    """a colour for each corner of a mesh; hue(m) reads it"""
    me = o.data; at_ = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); C = np.asarray(C, np.float32); C = np.c_[C, np.ones(len(C), np.float32)] if C.shape[1] == 3 else C; at_.data.foreach_set('color', C.ravel()); return o


def hue(m, to='Base Color'): a = node(m, 'Attribute', attribute_name='Col'); link(m, a.outputs[0], psh(m).inputs[to]); return a
def lins(*h): return np.array([hexc(c)[:3] for c in h])
def ramp(t, C): C = np.asarray(C); q = np.clip(t, 0, .99999) * (len(C) - 1); i = q.astype(int); f = (q - i)[..., None]; return C[i] * (1 - f) + C[i + 1] * f


def turned(m, k=.8, d=.004, s=.35):
    """fine marks of the lathe: the shine becomes a fan"""
    t = node(m, 'Tangent', direction_type='RADIAL', axis='Z'); psh(m).inputs['Anisotropic'].default_value = k; link(m, t.outputs[0], psh(m).inputs['Tangent'])
    c, v, n = node(m, 'TexCoord'), node(m, 'VectorMath', operation='LENGTH'), node(m, 'TexNoise'); n.noise_dimensions = '1D'; link(m, c.outputs['Object'], v.inputs[0]); link(m, v.outputs['Value'], n.inputs['W']); n.inputs['Scale'].default_value, n.inputs['Detail'].default_value = 42, 2; bump(m, n.outputs[0], d, s); return n


def inked(m, f, ink, metal_too=True):
    """a print in a metal: figures filled with paint"""
    i = photo(m, f, True); x = node(m, 'MixRGB'); b = psh(m).inputs['Base Color']; c = tuple(b.default_value); link(m, i.outputs[0], x.inputs[0]); x.inputs[1].default_value, x.inputs[2].default_value = c, hexc(ink); link(m, x.outputs[0], b)
    if metal_too: s = node(m, 'Math', operation='MULTIPLY_ADD'); link(m, i.outputs[0], s.inputs[0]); s.inputs[1].default_value, s.inputs[2].default_value = -psh(m).inputs['Metallic'].default_value, psh(m).inputs['Metallic'].default_value; link(m, s.outputs[0], psh(m).inputs['Metallic'])
    return i


def baton(n, a, L, w, z, m, core=None, tail=30, h=3., tip=10, gap=2.2):
    """a hand like a long bar with a cut tip and polished slopes; core = what lies in its middle"""
    A = math.radians(-a); R = np.array([[math.cos(A), -math.sin(A), 0], [math.sin(A), math.cos(A), 0], [0, 0, 1]])
    out = lambda e: [(-w + e, -tail + e), (w - e, -tail + e), (w - e, L - tip - e * .4), (0, L - e * 1.5), (-w + e, L - tip - e * .4)]
    def solid(rings, m, nm): V = np.array([(x, y, zz) for P, zz in rings for x, y in P]); k = len(rings[0][0]); F = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(len(rings) - 1) for j in range(k)]; o = mesh(nm, V @ R.T + (0, 0, z), F, m, 1); b = (len(rings) - 1) * k; mesh(nm, V[b:] @ R.T + (0, 0, z), [(0, 1, 2), (0, 2, 4), (2, 3, 4)], m, 1); return o
    solid([(out(0), 0), (out(0), h * .45), (out(gap), h)], m, n)
    if core: g = lambda e: [(-w + e, -tail * 1. + e * 1.2), (w - e, -tail * 1. + e * 1.2), (w - e, L - tip - e * .4), (0, L - e * 1.5), (-w + e, L - tip - e * .4)]; solid([(g(gap + .5), h - .2), (g(gap + .5), h + .25), (g(gap + 1.), h + .6)], core, n + 'c')


def rich(n, a, L, w, z, m, edge, tail=28, h=3.6):
    """a sword hand of gold: a flat polished top, cut sides, and a dark edge below, so it is easy to read on a rich dial"""
    A = math.radians(-a); R = np.array([[math.cos(A), -math.sin(A), 0], [math.sin(A), math.cos(A), 0], [0, 0, 1]]); half = [(w * .26, -tail * .72), (w * .42, 0), (w, L * .76)]; out = lambda e, f=0.: [(x + e, y + (e * -1 if q == 0 else 0)) for q, (x, y) in enumerate(half)] + [(0, L + e * 3.4)] + [(-x - e, y + (e * -1 if q == 0 else 0)) for q, (x, y) in list(enumerate(half))[::-1]]
    k = 7; side = lambda q, kk=7: [(q * kk + j, q * kk + (j + 1) % kk, (q + 1) * kk + (j + 1) % kk, (q + 1) * kk + j) for j in range(kk)]; V = np.array([(x, y, zz) for e, zz in ((1.7, -1.5), (1.7, .4), (1.2, .8)) for x, y in out(e)]); mesh(n + 'e', V @ R.T + (0, 0, z), side(0) + side(1), edge, 1); mesh(n + 'e', V[14:] @ R.T + (0, 0, z), [(0, 1, 5), (0, 5, 6), (1, 2, 4), (1, 4, 5), (2, 3, 4)], edge, 1)
    up_ = h + w * .24; V = np.array([(x, y, zz) for e, zz in ((0, .8), (0, h * .55)) for x, y in out(e)] + [(0, -tail * .72, h * .75), (0, 0, h + w * .10), (0, L * .76, up_)]); mesh(n, V @ R.T + (0, 0, z), side(0), m, 1); mesh(n, V[7:] @ R.T + (0, 0, z), [(0, 1, 8), (0, 8, 7), (1, 2, 9), (1, 9, 8), (2, 3, 9), (3, 4, 9), (4, 5, 8), (4, 8, 9), (5, 6, 7), (5, 7, 8)], m, 1)


def dome(k=1., c=(1, .97, .92)): lamp(318, 66, (5, 5), 2.1 * k, c, see='shine'); lamp(140, 62, (4, 3), .55 * k, c, see='shine')          # light for gold hands: one side bright, one side deep


def moon(az, el, d, b, c=(1, 1, 1)):
    """a round lamp with a soft edge, seen only in shine"""
    for k, w in ((1., .30), (.86, .30), (.70, .4), (.5, .5)): o = lamp(az, el, (d * k, d * k), b * w, c, dist=11 + k * .02, see='shine'); o.data.shape = 'ELLIPSE'


# ---------- 1 the combination cylinder ----------
def cipher():
    R, step = 250., 30.; from_ = [('#3a3f4a', '#fff1d6', GOLD), ('#c8ccd2', '#0d0f14', GOLD), ('#7a4a1e', '#fff1d6', GOLD), ('#102a4a', '#fff1d6', GOLD)][look]; steel = mat('drum', from_[0], .27, 1., Coat_Weight=.35, Coat_Roughness=.12); p = psh(steel)
    def wrap(m, f):
        c, s, a, ad, k, i = node(m, 'TexCoord'), node(m, 'SeparateXYZ'), node(m, 'Math', operation='ARCTAN2'), node(m, 'Math', operation='ADD'), node(m, 'CombineXYZ'), node(m, 'TexImage', extension='EXTEND', interpolation='Cubic'); link(m, c.outputs['Object'], s.inputs[0]); ad.inputs[1].default_value = R * U; link(m, s.outputs[2], ad.inputs[0]); link(m, s.outputs[1], a.inputs[0]); link(m, ad.outputs[0], a.inputs[1])
        u, v = node(m, 'Math', operation='MULTIPLY_ADD'), node(m, 'Math', operation='MULTIPLY_ADD'); link(m, s.outputs[0], u.inputs[0]); u.inputs[1].default_value, u.inputs[2].default_value = 1 / (524 * U), .5; link(m, a.outputs[0], v.inputs[0]); v.inputs[1].default_value, v.inputs[2].default_value = 1 / math.pi, .5; link(m, u.outputs[0], k.inputs[0]); link(m, v.outputs[0], k.inputs[1]); i.image = bpy.data.images.load(os.path.abspath(os.path.join(prep, f))); i.image.colorspace_settings.name = 'Non-Color'; link(m, k.outputs[0], i.inputs[0]); return i, a
    i, ang = wrap(steel, 'ink.png'); x = node(steel, 'MixRGB'); link(steel, i.outputs[0], x.inputs[0]); x.inputs[1].default_value = hexc(from_[0]); link(steel, x.outputs[0], p.inputs['Base Color']); x.inputs[2].default_value = hexc(from_[1])
    q = node(steel, 'Math', operation='SUBTRACT'); q.inputs[0].default_value = 1.; link(steel, i.outputs[0], q.inputs[1]); link(steel, q.outputs[0], p.inputs['Metallic']); q.use_clamp = True
    # the row of the time is a little brighter
    ab, lt, mu = node(steel, 'Math', operation='ABSOLUTE'), node(steel, 'Math', operation='LESS_THAN'), node(steel, 'Math', operation='MULTIPLY'); link(steel, ang.outputs[0], ab.inputs[0]); link(steel, ab.outputs[0], lt.inputs[0]); lt.inputs[1].default_value = .24; link(steel, lt.outputs[0], mu.inputs[0]); link(steel, i.outputs[0], mu.inputs[1]); p.inputs['Emission Color'].default_value = hexc(from_[1]); e = node(steel, 'Math', operation='MULTIPLY'); link(steel, mu.outputs[0], e.inputs[0]); e.inputs[1].default_value = .62 if look != 1 else 0.; link(steel, e.outputs[0], p.inputs['Emission Strength']); noise(steel, 7, 3, (70, 1.2, 1.2), .0032, .5)
    D = [(-192, -154), (-146, -80), (-72, -6), (6, 72), (80, 146), (154, 192)]; cut = load('cut.npy'); na, nx = 1700, 1180; X = np.linspace(-262, 262, nx); A = np.linspace(-96, 96, na); XX, AA = np.meshgrid(X, A); hgt = np.full(nx, -9.)
    for a, b in D: d = np.minimum(X - a, b - X); hgt = np.where(d > 0, -2.6 * np.clip(1 - d / 2.6, 0, 1) ** 1.6, hgt)
    H, W = cut.shape; py, px_ = np.clip(H / 2 - np.radians(AA) * H / math.pi, 0, H - 1.01), np.clip((XX + 262) / 524 * W, 0, W - 1.01); y0, x0 = py.astype(int), px_.astype(int); fy, fx = py - y0, px_ - x0; dig = (cut[y0, x0] * (1 - fx) + cut[y0, x0 + 1] * fx) * (1 - fy) + (cut[y0 + 1, x0] * (1 - fx) + cut[y0 + 1, x0 + 1] * fx) * fy; r = R + hgt[None] - 2.3 * np.clip(dig * 1.25, 0, 1) * (np.abs(AA) < 89); V = np.stack([XX, r * np.sin(np.radians(AA)), r * np.cos(np.radians(AA)) - R], -1).reshape(-1, 3); i_ = np.arange(na * nx).reshape(na, nx); mesh('drums', V, np.stack([i_[:-1, :-1], i_[:-1, 1:], i_[1:, 1:], i_[1:, :-1]], -1).reshape(-1, 4), steel, 40)
    go = mat('go', from_[2], .13, 1.)
    def knurl(x0, x1, up, n, deep, m):
        k = n * 6; a = np.linspace(-math.pi / 2, math.pi / 2, k + 1); t = np.clip(1.25 - np.abs(((np.arange(k + 1) / 6) % 1) - .5) * 3.2, 0, 1); pr = [(x0, -8, 0), (x0, up - 2.4, 0), (x0 + 1.6, up, 1), (x1 - 1.6, up, 1), (x1, up - 2.4, 0), (x1, -8, 0)]; V = np.concatenate([np.stack([np.full(k + 1, float(x)), (R + z - deep * (1 - t) * f) * np.sin(a), (R + z - deep * (1 - t) * f) * np.cos(a) - R], 1) for x, z, f in pr]); i, j = np.meshgrid(np.arange(len(pr) - 1), np.arange(k), indexing='ij'); w = k + 1; mesh('knurl', V, np.stack([i * w + j, (i + 1) * w + j, (i + 1) * w + j + 1, i * w + j + 1], -1).reshape(-1, 4), m, 25)
    for a, b in ((-153.6, -146.4), (-79.6, -72.4), (72.4, 79.6), (146.4, 153.6)): knurl(a, b, 5., 84, 1.5, go)
    knurl(-5.6, 5.6, 6., 1, 0., go); [ball('dot', (0, y, 5.6), 3.2, mat('red', '#e0202c', .08, 0., Coat_Weight=1.), (1, 1, .7), seg=32) for y in (-17, 17)]; dark = mat('end', '#4a4d55' if look != 1 else '#8a8d95', .30, 1.); [(knurl(a, b, 9., 1, 0., go), knurl(c, d, 7., 44, 4.5, dark)) for a, b, c, d in ((-200, -192.6, -264, -200.6), (192.6, 200, 200.6, 264))]
    # the crystal bar over the row of the time, held by two gold rails
    glass = mat('glass', '#ffffff', 0., 0., IOR=1.5, Transmission_Weight=1., Specular_IOR_Level=.6); hb, rr, z0 = 55., 78., 7.; t = np.linspace(-1, 1, 81); a = math.asin(hb / rr); pr = [(-hb, z0)] + [(rr * math.sin(a * q), z0 + 1.5 + rr * math.cos(a * q) - rr * math.cos(a)) for q in t] + [(hb, z0)]; k = len(pr); V = np.array([(x, y, z) for x in (-262., 262.) for y, z in pr]); o = mesh('bar', V, [(j, (j + 1) % k, k + (j + 1) % k, k + j) for j in range(k)], glass, 35); o.visible_shadow = False
    for s in (-1, 1): tube('rail', [(-262, s * 58.5, 11), (262, s * 58.5, 11)], 3.6, go, 32); tube('rail2', [(-262, s * 58.5, 5), (262, s * 58.5, 5)], 3.0, go, 24)
    sky('#08080a', '#7d8494', .75); lamp(322, 46, (5, 5), 7.5, (1, .97, .92), see='matt'); lamp(150, 60, (8, 8), 1.2, (.86, .92, 1), see='matt'); lamp(355, 42, (12, 2.4), 6., (1, .97, .92), see='shine'); lamp(350, 58, (12, 1.), 7, see='shine'); lamp(0, 13, (12, .7), 8, see='shine'); lamp(180, 40, (12, 1.6), 2.6, (1, .90, .78), see='shine'); lamp(180, 66, (12, .6), 2.4, (.9, .95, 1), see='shine'); lamp(180, 14, (12, 1.2), 2., (.8, .9, 1), see='shine')
    globals()['GLASS'] = True


# ---------- 2 the precious hi-fi ----------
def hifi():
    global GLOW; GLOW = .4; globals()['GLASS'] = True; al = mat('al', [(.86, .86, .87), (.95, .80, .56), (.10, .10, .11), (.86, .86, .87)][look], .25, 1.); inked(al, 'ink.png', '#15161a' if look != 2 else '#fff1d6'); turned(al); al2 = mat('al2', [(.90, .90, .91), (.96, .82, .60), (.14, .14, .15), (.9, .9, .91)][look], .2, 1.); turned(al2); pol_ = mat('pol', STEEL, .06, 1.); black = mat('black', '#030304', .4)
    lathe('plate', [(108, 6), (113, 6), (164.5, 6), (166.2, 5), (166.6, 3), (166.6, -14)], al, 720, 20); lathe('well', [(166, -12), (224, -12)], (lambda m: (link(m, photo(m, 'marks.png').outputs[0], psh(m).inputs['Emission Color']), setattr(psh(m).inputs['Emission Strength'], 'default_value', 1.55), m)[2])(mat('marks', '#020203', .35)), 360, 0)
    lathe('lip', [(166.6, 3.), (168.2, 4.6), (169.6, 3.), (169.6, -12)], pol_, 720, 20); lathe('rim', [(221.6, -12), (221.6, 3), (223.4, 5.4), (225.4, 6.2), (246, 6.2), (262, 0)], al2, 720, 20)
    N = mat('needle', '#ff2412', .3, 0., Emission_Color='#ff1808', Emission_Strength=3.2); part('minute'); mesh('m', [(x * math.cos(math.radians(MA)) + y * math.sin(math.radians(MA)), -x * math.sin(math.radians(MA)) + y * math.cos(math.radians(MA)), z) for x, y, z in ((-1.5, 160, -6), (1.5, 160, -6), (.8, 219, -6), (-.8, 219, -6), (0, 160, -4.4), (0, 219, -5))], [(0, 4, 5, 3), (4, 1, 2, 5), (3, 5, 2, 5)][:2], N, 0); part()
    g = bpy.data.materials.new('pane'); g.use_nodes = True; S, L = g.node_tree.nodes, g.node_tree.links; S.clear(); a, t, x, o = (S.new('ShaderNode' + s) for s in ('BsdfGlossy', 'BsdfTransparent', 'MixShader', 'OutputMaterial')); a.inputs['Roughness'].default_value = .0; fr = S.new('ShaderNodeFresnel'); fr.inputs[0].default_value = 1.5; L.new(fr.outputs[0], x.inputs[0]); L.new(t.outputs[0], x.inputs[1]); L.new(a.outputs[0], x.inputs[2]); L.new(x.outputs[0], o.inputs[0]); q = np.linspace(0, 1, 24); o = lathe('pane', [(169.6 + 52 * k, 3.2 + 3.4 * math.sin(math.pi * k)) for k in q], g, 360, 0); o.visible_shadow = False
    # the big knob: a side with cut diamonds, a turned top with a red line, a lit meter that stands still
    part('knob'); n, rows = 96, 14; k = n * 8; aa = np.linspace(0, 2 * np.pi, k, endpoint=False); lst = [(93.5, 47., 0.), (95.4, 45.8, 0.)] + [(96.2 + 11.5 * j / rows, 45. - 37 * j / rows, 1.) for j in range(rows + 1)] + [(108.4, 7, 0.), (108.4, 0, 0.)]; V = []
    for j, (r, z, f) in enumerate(lst): ph = aa * n / 2; w = np.maximum(np.abs(np.sin(ph + j * .55)), np.abs(np.sin(ph - j * .55))) ** 1.6; rr = r + f * (2.4 * w - 1.6); V.append(np.stack([rr * np.sin(aa), rr * np.cos(aa), np.full(k, z)], 1))
    i, j = np.meshgrid(np.arange(len(lst) - 1), np.arange(k), indexing='ij'); j2 = (j + 1) % k; mesh('side', np.concatenate(V), np.stack([i * k + j, i * k + j2, (i + 1) * k + j2, (i + 1) * k + j], -1).reshape(-1, 4)[:, ::-1], mat('side', [(.80, .80, .82), (.9, .72, .46), (.16, .16, .17), (.8, .8, .82)][look], .22, 1.), 30)
    lathe('top', [(60.5, 40), (60.5, 45.4), (61.8, 46.6), (63.4, 47), (92.4, 47), (93.6, 47)], al2, 720, 25); red = mat('red', '#e01a1e', .25, 0., Coat_Weight=1., Emission_Color='#ff1808', Emission_Strength=.35)
    A = math.radians(-HA); Rm = np.array([[math.cos(A), -math.sin(A), 0], [math.sin(A), math.cos(A), 0], [0, 0, 1]]); mesh('line', np.array([(-2.4, 64.5, 47.35), (2.4, 64.5, 47.35), (2.4, 94, 47.35), (-2.4, 94, 47.35), (2.4, 103, 40), (-2.4, 103, 40), (2.4, 107.5, 22), (-2.4, 107.5, 22)]) @ Rm.T, [(0, 1, 2, 3), (3, 2, 4, 5), (5, 4, 6, 7)], red, 0); part()
    lathe('meter ring', [(60.4, 30), (60.4, 48), (58.6, 49.6), (56.4, 49.6), (54.6, 47.6), (54.4, 30)], pol_, 480, 30); mm = mat('meter', '#0a0806', .5); ii = photo(mm, 'meter.png'); [q_ for q_ in mm.node_tree.nodes if q_.bl_idname == 'ShaderNodeMapping'][0].inputs['Scale'].default_value = (1 / 1.12, 1 / 1.12, 1); link(mm, ii.outputs[0], psh(mm).inputs['Emission Color']); psh(mm).inputs['Emission Strength'].default_value = .82; link(mm, ii.outputs[0], psh(mm).inputs['Base Color']); lathe('meter', [(0, 33), (56, 33)], mm, 200, 0); hd = [(55.6 * math.sin(v), 55.6 * math.cos(v)) for v in np.linspace(math.radians(109), math.radians(251), 80)]; hb = mat('hood', '#0b0b0c', .22, .3, Coat_Weight=.8, Coat_Roughness=.05); k = len(hd); mesh('hood', [(x, y, 42.) for x, y in hd] + [(x, y, 34.) for x, y in hd], [tuple(range(k))[::-1]], hb, 1); mesh('hood side', [(hd[0][0], hd[0][1], 42.), (hd[-1][0], hd[-1][1], 42.), (hd[-1][0], hd[-1][1], 33.), (hd[0][0], hd[0][1], 33.)], [(0, 1, 2, 3)], hb, 1); tube('hood edge', [(hd[0][0], hd[0][1], 42.2), (hd[-1][0], hd[-1][1], 42.2)], .8, pol_, 10); lit = mat('lit', '#ffdca0', .4, 0., Emission_Color='#ffc878', Emission_Strength=1.6); text('84%', 0, -33, 42.4, 15, lit, 'jost_600', .2, .05)
    b = -42 + .84 * 84; P = lambda r, z: (r * math.sin(math.radians(b)), r * math.cos(math.radians(b)) - 34, z); tube('needle', [P(6, 39), P(68, 39)], [.95, .45], mat('nd', '#0a0a0b', .3), 10); 
    sky('#0a0908', '#b8b4ac', .62); lamp(318, 44, (4.2, 4.2), 9.5, (1, .97, .925), see='matt'); lamp(125, 55, (8, 8), 1., (.86, .92, 1), see='matt'); lamp(322, 42, (2.8, 5), 13, (1, .96, .90), see='shine'); lamp(335, 66, (6, .7), 7., see='shine'); lamp(142, 44, (2.4, 4.6), 9, (1, .97, .93), see='shine'); lamp(80, 26, (3, 2), 1.6, (1, .93, .84), see='shine'); lamp(225, 28, (4, 1.6), 1.2, (1, .92, .82), see='shine')


# ---------- 3 the sun catcher ----------
def suncatcher():
    global EXP; EXP = .38; globals()['GLASS'] = True; m = mat('plaster', ['#ece2d4', '#ece2d4', '#dcc0b4', '#c4ccd6'][look], .78, 0., Sheen_Weight=.15, Specular_IOR_Level=.3); i = photo(m, 'light.png'); link(m, i.outputs[0], psh(m).inputs['Emission Color']); psh(m).inputs['Emission Strength'].default_value = 1.35; noise(m, 95, 4, dist=.0045, k=.6)
    lathe('dial', [(138, -2.2), (143, -.2), (146, 0), (226, 0), (229, 1.2), (231, 4), (235, 6.4), (242, 7), (262, 7)], m, 480, 0); go = mat('go', GOLD, .11, 1.); lathe('wire', [(142.4 + 1.1 * math.cos(b), .6 + 1.1 * math.sin(b)) for b in np.linspace(0, 6.2832, 13)], go, 480, 0)
    N, na, nr = 72, 72 * 14, 70; aa, rr = np.meshgrid(np.linspace(0, 2 * np.pi, na, endpoint=False), np.linspace(0, 139, nr), indexing='xy'); f = np.abs(np.cos(aa * N / 2)) ** .8; V = np.stack([rr * np.sin(aa), rr * np.cos(aa), -2.6 + 2.3 * f * (rr / 139) ** 1.1 + 2.2 * (1 - (rr / 139) ** 2)], -1).reshape(-1, 3); i, j = np.meshgrid(np.arange(nr - 1), np.arange(na), indexing='ij'); j2 = (j + 1) % na; mesh('fan', V, np.stack([i * na + j, i * na + j2, (i + 1) * na + j2, (i + 1) * na + j], -1).reshape(-1, 4)[:, ::-1], m, 0)
    glass = mat('glass', '#ffffff', 0., 0., IOR=1.22, Transmission_Weight=1., Specular_IOR_Level=1., Coat_Weight=1., Coat_Roughness=0., Coat_IOR=1.7); p = psh(glass); o_ = glass.node_tree.nodes['Material Output']; lp, t, x = node(glass, 'LightPath'), node(glass, 'BsdfTransparent'), node(glass, 'MixShader'); t.inputs[0].default_value = (.93, .93, .94, 1); link(glass, lp.outputs['Is Shadow Ray'], x.inputs[0]); link(glass, t.outputs[0], x.inputs[2]); link(glass, x.outputs[0], o_.inputs[0]); rf, gs, fr, k2, m2 = node(glass, 'BsdfRefraction'), node(glass, 'BsdfGlossy'), node(glass, 'LayerWeight'), node(glass, 'Math', operation='MULTIPLY_ADD'), node(glass, 'MixShader'); rf.inputs['IOR'].default_value, rf.inputs['Roughness'].default_value = 1.24, 0.; rf.inputs[0].default_value = (1.12, 1.13, 1.17, 1); gs.inputs['Roughness'].default_value = 0.; fr.inputs[0].default_value = .45; k2.inputs[1].default_value, k2.inputs[2].default_value = .7, .09; k2.use_clamp = True; link(glass, fr.outputs[0], k2.inputs[0]); link(glass, k2.outputs[0], m2.inputs[0]); link(glass, rf.outputs[0], m2.inputs[1]); link(glass, gs.outputs[0], m2.inputs[2]); link(glass, m2.outputs[0], x.inputs[1])
    def crystal(a, r0, r1, w, h, z):
        """a six sided needle of glass that lies on the dial"""
        A = math.radians(-a); R = np.array([[math.cos(A), -math.sin(A), 0], [math.sin(A), math.cos(A), 0], [0, 0, 1]]); cr = [(-w, h * .42), (-w * .52, h), (w * .34, h * .96), (w, h * .52), (w * .5, 0), (-w * .55, 0)]; tip = w * 3.4; V = [(x, r0 + tip, zz) for x, zz in cr] + [(x, r1 - 7, zz) for x, zz in cr] + [(0, r0, h * .45)] + [(x * .9, r1, zz) for x, zz in cr]; F = [(j, (j + 1) % 6, 6 + (j + 1) % 6, 6 + j) for j in range(6)]; mesh('crystal', np.array(V) @ R.T + (0, 0, z), F, glass, 1); mesh('crystal tip', np.array(V) @ R.T + (0, 0, z), [(12, (j + 1) % 6, j) for j in range(6)], glass, 1)
        ys = [r1 - 12, r1 - 11.4, r1 - 10, r1 - 9.4, r1 - 8.8, r1 - 3, r1 - 1, r1 + .6, r1 + 1]; tube('cap', np.array([(0, y, h * .52) for y in ys]) @ R.T + (0, 0, z), np.array([1.0, 1.16, 1.16, 1.0, 1.08, 1.08, .98, .7, .05]) * w, go, 40)
    for q in range(12): crystal(q * 30, 152 if q % 3 else 144, 222, 6.4 if q % 3 else 7.8, 10 if q % 3 else 12, .4)
    for q in range(60): q % 5 and ball('min', at(q * 6, 218, .6), 1.25, go, (1, 1, .7), seg=16)
    ink = mat('ink', '#0a1830', .22, .75, Coat_Weight=.5, Coat_Roughness=.05); part('hour'); hand('h', HA, 124, 8.2, 13, ink, 28, 4.6); part('minute'); hand('m', MA, 194, 6.6, 19, ink, 32, 4.2); part('second'); tube('s', [at(SA, -40, 25), at(SA, 188, 25)], .9, go, 10); part('cap'); lathe('cap', [(0, 32), (6, 31.6), (8.6, 30), (9, 27), (9, 8)], go, 96, 30); part()
    sky('#8794ac', '#e6ebf6', .56); lamp(304, 27, (.75, .75), 1150, (1, .89, .73), see='matt', dist=16); lamp(120, 60, (8, 8), .35, (.8, .88, 1), see='matt'); lamp(312, 30, (5, 3), 5, (1, .95, .88), see='shine'); lamp(340, 62, (6, .7), 14, see='shine'); lamp(80, 24, (.7, 5), 9, see='shine'); lamp(200, 30, (5, .7), 6, (1, .9, .8), see='shine')


# ---------- 4 the spiral of pearl ----------
def nautilus():
    global GLOW; GLOW = .35; K = load('hour.npy'); G_ = load('gold.npy'); h = float(load('half.npy')[0]); ho = 10; mm = []
    for n_ in ('nacre', 'lit'):
        m = mat(n_, '#ffffff', .24, 0., Coat_Weight=.9, Coat_Roughness=.04, Specular_IOR_Level=.7); paint(m, 'nacre.png', h); mm.append(m)
        if n_ == 'lit': [m.node_tree.links.remove(q_) for q_ in list(psh(m).inputs['Base Color'].links)]; psh(m).inputs['Base Color'].default_value = hexc('#b8560e'); paint(m, 'nacre.png', h, to='Emission Color'); x = node(m, 'MixRGB', blend_type='MULTIPLY'); x.inputs[0].default_value = 1.; e = psh(m).inputs['Emission Color']; f = e.links[0].from_socket; v_ = node(m, 'RGBToBW'); link(m, f, v_.inputs[0]); g_ = node(m, 'Math', operation='MULTIPLY_ADD'); link(m, v_.outputs[0], g_.inputs[0]); g_.inputs[1].default_value, g_.inputs[2].default_value = 1.9, .02; link(m, g_.outputs[0], x.inputs[1]); x.inputs[2].default_value = hexc(['#ff9628', '#ff8a1c', '#ff9628', '#ff9628'][look]); link(m, x.outputs[0], e); psh(m).inputs['Emission Strength'].default_value = 2.4
        c, a, i = node(m, 'TexCoord'), node(m, 'Mapping'), node(m, 'TexImage', extension='EXTEND', interpolation='Cubic'); w = 2 * h * U; a.inputs['Scale'].default_value, a.inputs['Location'].default_value = (1 / w, 1 / w, 1), (.5, .5, 0); i.image = bpy.data.images.load(os.path.abspath(os.path.join(prep, 'silk.png'))); i.image.colorspace_settings.name = 'Non-Color'; link(m, c.outputs['Object'], a.inputs[0]); link(m, a.outputs[0], i.inputs[0]); bump(m, i.outputs[0], .010, .35)
    go = mat('go', GOLD, .12, 1.); slot = np.where(G_, 2, np.where(K == ho, 1, 0)); field('shell', m=[*mm, go], slot=slot.astype(np.int32), keep=224.5)
    rim = mat('rim', GOLD, .16, 1.); inked(rim, 'ink.png', '#2a1606'); turned(rim, .7, .003, .3); lathe('rim', [(222, -6), (222.5, 2.4), (224, 3.4), (236.5, 3.4), (238, 4.4), (240, 5), (262, 5)], rim, 720, 25)
    M = load('mid.npy'); num = mat('num', '#2a1408', .14, 1.) if look != 1 else mat('num', (1., .80, .46), .25, .8, Emission_Color='#ffd890', Emission_Strength=.55)
    for q in range(1, 13): a = q * 30; x, y, _ = at(a, 200 if q != 1 else 206); text(str(q), x, y, .2, 25 if q > 2 else 22, num if q != ho else mat('num2', '#2a1006', .2, .6), 'bodonimoda_600', .8, .3, .15)
    pearl = mat('pearl', '#fff6ee', .10, 0., Coat_Weight=1., Coat_Roughness=.0, Thin_Film_Thickness=420., Thin_Film_IOR=1.4, Sheen_Weight=.4, Subsurface_Weight=.0); part('pearl'); ball('pearl', at(MA, 226, 9), 12, pearl, seg=96); part()
    dome(.35); studio(1.05, 14, low=42); lamp(60, 50, (3, 3), 2.0, (1, .92, .9), see='shine')


# ---------- 5 the engine ----------
def turbine():
    N = 20; r0, r1 = 46., 199.; ns, nc = 90, 34; s = np.linspace(0, 1, ns)[:, None]; r = r0 + (r1 - r0) * s; ch = 34 + 62 * s ** .9 - 8 * s ** 6; be = np.radians(47 + 27 * s ** .8); sw = np.radians(-10 + 34 * s ** 1.7 - 13 * np.sin(s * math.pi)); u = np.linspace(0, 1, nc)
    up = np.r_[u, u[::-1]][None]; side = np.r_[np.ones(nc), -np.ones(nc)][None]; th = .045 * ch * (1 - .55 * s) * 2.2 * np.sqrt(np.clip(up, 0, 1)) * (1 - up) ** .8; cam_ = .085 * ch * 4 * up * (1 - up); X = (up - .42) * ch; Y = cam_ + side * th; T = X * np.sin(be) - Y * np.cos(be); Zz = -(X * np.cos(be)) + Y * np.sin(be); th_ = sw + T / r; P = np.stack([r * np.sin(th_), r * np.cos(th_), Zz - 6 - 10 * (1 - s)], -1); C0 = lins(*[('#c9c4ba', '#d9c38a', '#e0a83c', '#c2572e', '#a02a6e', '#5a2bb8', '#2447d8', '#1f8ae0', '#5fd0e6'), ('#20222a', '#2b2f3a', '#3a4150', '#4a5466', '#66738a', '#8a98b0', '#aab6c8', '#c8d2de', '#e6ecf2'), ('#c9c4ba', '#e8c890', '#f0a850', '#e87838', '#d04838', '#a02c48', '#702058', '#481858', '#301048'), ('#c9c4ba', '#cfd8c0', '#8fd0b0', '#38b0a8', '#1878a8', '#1848a0', '#282888', '#481878', '#701868')][look]); g = np.random.default_rng(2)
    met = mat('blade', '#ffffff', .27, 1., Coat_Weight=.25, Coat_Roughness=.05); hue(met); noise(met, 3, 3, (26, 26, 26), .0016, .35); part('fan')
    for b in range(N):
        A = 2 * math.pi * b / N + math.radians(4); R = np.array([[math.cos(A), math.sin(A), 0], [-math.sin(A), math.cos(A), 0], [0, 0, 1]]); V = (P @ R.T).reshape(-1, 3); w = 2 * nc; i, j = np.meshgrid(np.arange(ns - 1), np.arange(w), indexing='ij'); j2 = (j + 1) % w; o = mesh('blade', V, np.stack([i * w + j, i * w + j2, (i + 1) * w + j2, (i + 1) * w + j], -1).reshape(-1, 4), met, 0); t = s * 1.02 + .10 * (up - .5) * np.sin(s * 3) + .03 * np.sin(up * 5 + s * 6 + b) + .02 * g.normal() + .10 * (1 - up) ** 6; tint(o, ramp(np.clip(t, 0, 1), C0).reshape(-1, 3))
    # the spinner with its snail line
    na, nr = 720, 160; q = np.linspace(0, 1, nr); prof = 47 * q, 40 * (1 - q ** 1.9) - 2; aa = np.linspace(0, 2 * np.pi, na, endpoint=False); V = np.stack([np.outer(prof[0], np.sin(aa)), np.outer(prof[0], np.cos(aa)), np.repeat(prof[1][:, None], na, 1)], -1).reshape(-1, 3); i, j = np.meshgrid(np.arange(nr - 1), np.arange(na), indexing='ij'); j2 = (j + 1) % na; an = np.repeat(aa[None], nr, 0); rr = np.repeat(q[:, None], na, 1); ph = (an / (2 * math.pi) - 1.15 * rr) % 1; line = (np.minimum(ph, 1 - ph) < .105 * np.clip((.93 - rr) * 5, 0, 1)) & (rr > .16); sp, wh = mat('spin', '#0d0f14', .38, .5), mat('white', '#fff8ea', .4, 0.); mesh('spinner', V, np.stack([i * na + j, i * na + j2, (i + 1) * na + j2, (i + 1) * na + j], -1).reshape(-1, 4)[:, ::-1], [sp, wh], 0, line[:-1].astype(np.int32).ravel()); part()
    dk = mat('dark', '#08090c', .45, .6); lathe('back', [(0, -78), (205, -78)], dk); st = mat('stator', '#3a3f4a', .35, 1.)
    for b in range(36): a = b * 10; p, q_ = np.array(at(a, 40, -62)), np.array(at(a + 9, 204, -62)); tube('st', [p, q_], [1.5, 3.2], st, 8)
    ring = mat('ring', [(.055, .058, .068), (.2, .21, .23), (.055, .058, .068), (.055, .058, .068)][look], .30, 1.); inked(ring, 'ink.png', '#fff6e6'); turned(ring); pol_ = mat('pol', STEEL, .07, 1.); lathe('duct', [(202, -78), (202, 3), (203.4, 6.4), (205.5, 7.4), (207.4, 6.4), (208.2, 4)], pol_, 720, 25); lathe('ring', [(208, -2), (208.4, 4), (209.4, 5), (236, 5), (237.6, 6), (262, 6)], ring, 720, 25)
    for q in range(12): x, y, _ = at(q * 30 + 15, 214.2); lathe('bolt', [(0, 8.4), (2.2, 8.2), (2.9, 7.2), (2.9, 5)], pol_, 6, 10, xy=(x, y))
    fr, lume = mat('frame', '#101116', .16, .9, Coat_Weight=1., Coat_Roughness=.02), mat('lume', '#fffaf0', .35, 0., Coat_Weight=.5, Emission_Color='#fff4dc', Emission_Strength=.30); part('hour'); baton('h', HA, 140, 9.6, 44, fr, lume, -45, 3.6, 13, 2.); part('minute'); baton('m', MA, 200, 7.6, 54, fr, lume, -45, 3.4, 12, 1.9); part('cap'); part()
    sky('#4a4d58', '#ffffff', 1.25); lamp(318, 41, (4.4, 4.4), 12, (1, .97, .925), see='matt'); lamp(320, 52, (5, 5), 4.5, (1, .97, .925), see='shine'); lamp(330, 76, (5, 1.4), 9, see='shine'); lamp(120, 40, (4, 2.4), 3, (.86, .93, 1), see='shine'); lamp(20, 34, (3, 3), 3.4, (1, .95, .9), see='shine'); lamp(180, 48, (5, 2), 2.4, (.9, .95, 1), see='shine'); lamp(262, 40, (1.2, 5), 4., see='shine')


# ---------- 6 the garden ----------
def chateau():
    h = float(load('half.npy')[0]); m = mat('garden', '#ffffff', .85, 0., Specular_IOR_Level=.25, Sheen_Weight=.1); paint(m, 'col.png', h); field('garden', m=m, keep=262)
    wa = mat('water', '#1f8090', .03, 0., Specular_IOR_Level=.9, IOR=1.4, Coat_Weight=.5); n = noise(wa, 9, 3, dist=.02, k=.35); lathe('water', [(0, 2.6), (30.4, 2.6)], wa, 128, 0); stone = mat('stone', '#f6ecdb', .5); lathe('bowl', [(0, 9), (9, 9), (11.6, 11.4), (13, 11.4), (13.4, 10), (6, 6), (4, 2)], stone, 96, 30); lathe('bowlwater', [(0, 10.6), (11.8, 10.6)], wa, 96, 0)
    global EXP; EXP = .42; dome(1.5, (1, .95, .85)); LENS.append(15.); wh = mat('spray', '#ffffff', .3, 0., Emission_Color='#ffffff', Emission_Strength=.25); g = np.random.default_rng(3)
    for k in range(16): a = k * 22.5; t = np.linspace(0, 1, 30); [ball('d', at(a + g.normal(0, .5), 11 + 14.5 * v + g.normal(0, .15), 11 + 15 * v * (1 - v) * 1.7 - 8 * v), .36 * g.uniform(.6, 1.3), wh, seg=8) for v in t if g.random() < .85]
    for _ in range(170): ball('foam', at(g.uniform(0, 360), 26 + g.normal(0, .9), 2.7), g.uniform(.2, .62), wh, (1, 1, .4), seg=8)
    go = mat('go', (1., .68, .26), .20, 1.); dk = mat('dk', '#2a1a08', .3, .4); part('hour'); rich('h', HA, 118, 8.6, 25, go, dk, 26); part('minute'); rich('m', MA, 172, 7., 31, go, dk, 30); part('cap'); lathe('cap', [(0, 40), (4.6, 39), (7.6, 36), (8, 24)], go, 64); part()
    sky('#7f9ad0', '#dfe9ff', .50); lamp(306, 29, (.5, .5), 3300, (1, .88, .68), see='matt', dist=16); lamp(318, 40, (4, 3), 5, (1, .95, .86), see='shine'); lamp(345, 64, (6, .8), 9, see='shine')


# ---------- 7 the stones ----------
def pave():
    global GLOW; GLOW = .35; globals()['GLASS'] = True; P = load('stones.npy'); C = lins(*[('#ffffff', '#eef9ff', '#bfe8ff', '#5cbcff', '#0f86ea', '#0650b8', '#03286e'), ('#ffffff', '#fff2f6', '#ffd0e0', '#ff86b4', '#f03a86', '#b8135e', '#6a0a3c'), ('#ffffff', '#f0fff8', '#b8f4d8', '#58d8a0', '#0fa868', '#067048', '#034028'), ('#ffffff', '#fffbe8', '#ffe9a0', '#ffc840', '#ff9010', '#d85808', '#8a2c04')][look])
    # a round cut: table, stars, kites, girdle, and the deep cone below
    K = 8; A = lambda n, o=0: (np.arange(n) + o) * 2 * math.pi / n; ring = lambda r, z, n, o=0: np.stack([r * np.sin(A(n, o)), r * np.cos(A(n, o)), np.full(n, z)], 1); V = np.concatenate([ring(.56, .30, 8), ring(.80, .17, 8, .5), ring(1., .02, 16), ring(1., -.03, 16), ring(.56, -.42, 8, 0), [[0, 0, -.82]]]); F = [(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 5), (0, 5, 6), (0, 6, 7)]; T, S_, G1, G2, L_ = 0, 8, 16, 32, 48
    for i in range(8):
        n_ = (i + 1) % 8; g = lambda q: G1 + q % 16; F += [(T + i, S_ + i, T + n_), (T + i, S_ + (i - 1) % 8, g(2 * i)), (T + i, g(2 * i), S_ + i), (S_ + i, g(2 * i), g(2 * i + 1)), (S_ + i, g(2 * i + 1), g(2 * i + 2))]; d = lambda q: G2 + q % 16; F += [(d(2 * i), L_ + i, d(2 * i + 1)), (d(2 * i + 1), L_ + i, L_ + n_), (d(2 * i + 1), L_ + n_, d(2 * i + 2)), (L_ + i, 56, L_ + n_)]
    for q in range(16): F += [(G1 + q, G2 + q, G1 + (q + 1) % 16), (G1 + (q + 1) % 16, G2 + q, G2 + (q + 1) % 16)]
    F = np.array(F)[:, ::-1]; low = V[F][:, :, 2].mean(1) < -.10; nv = len(V); a = np.radians(P[:, 5]); g = np.random.default_rng(4); tl = g.normal(0, .10, (len(P), 2)); X = V[None, :, 0] * np.cos(a)[:, None] - V[None, :, 1] * np.sin(a)[:, None]; Y = V[None, :, 0] * np.sin(a)[:, None] + V[None, :, 1] * np.cos(a)[:, None]; Z = V[None, :, 2] + X * tl[:, :1] + Y * tl[:, 1:]; r = P[:, 2:3]; big = P[:, 3] > 0; W = np.stack([X * r + P[:, :1], Y * r + P[:, 1:2], Z * r + 4 + 2.6 * big[:, None]], -1).reshape(-1, 3); FF = (F[None] + np.arange(len(P))[:, None, None] * nv).reshape(-1, 3)
    m = mat('stone', '#ffffff', 0., 0., IOR=1.7, Transmission_Weight=1., Specular_IOR_Level=1.); foil = mat('foil', '#ffffff', .03, 1.); hue(foil); o = mesh('stones', W, FF, [m, foil], 1, np.tile(low.astype(np.int32), len(P))); t = np.where(big, .02, P[:, 4]); c = ramp(t, C); tint(o, np.repeat(c, nv, 0)); o.visible_shadow = False
    wg = mat('wg', (.93, .94, .96), .14, 1.); dome(.9); bed = mat('bed', (.08, .11, .18), .3, 1.); lathe('bed', [(0, -4.2), (238, -4.2)], bed, 256, 0); z0 = -4.2
    # beads of metal between the stones, and a seat round each stone
    u = np.linspace(0, 2 * np.pi, 6, endpoint=False); B = [];
    for (x, y, rr, bg, *_), k in zip(P, range(len(P))):
        if bg: go = mat(f'bez', (1., .74, .40), .10, 1.); lathe('bezel', [(rr + .1, 2), (rr + .1, 6.6), (rr + .9, 7.6), (rr + 2., 6.6), (rr + 2.4, -4)], go, 96, 30, xy=(float(x), float(y)))
        elif rr > 2.4: n_ = 4 if rr < 7 else 6; B += [(x + (rr + .15) * math.cos(v), y + (rr + .15) * math.sin(v), min(1.5, rr * .17)) for v in np.arange(n_) * 2 * math.pi / n_ + a[k]]
    q = np.linspace(0, 2 * np.pi, 10, endpoint=False); tp = np.concatenate([[[0, 0, 1.]], *[np.stack([math.sin(e) * np.cos(q), math.sin(e) * np.sin(q), np.full(10, math.cos(e))], 1) for e in (.6, 1.15, 1.6)]]); j = np.arange(10); j2 = (j + 1) % 10; tf = np.concatenate([np.stack([np.zeros(10, int), 1 + j, 1 + j2], 1)] + [x_ for k in (0, 1) for x_ in (np.stack([1 + 10 * k + j, 11 + 10 * k + j, 11 + 10 * k + j2], 1), np.stack([1 + 10 * k + j, 11 + 10 * k + j2, 1 + 10 * k + j2], 1))]); B = np.array(B); mesh('beads', (tp[None] * B[:, 2, None, None] * (1, 1, 1.2) + np.c_[B[:, :2], np.full(len(B), 4.2)][:, None]).reshape(-1, 3), (tf[None] + np.arange(len(B))[:, None, None] * len(tp)).reshape(-1, 3), wg, 0)
    lathe('rim', [(236.6, -4), (236.8, 6), (238.4, 8), (241, 8.4), (262, 8.4)], mat('rim', '#0c1a44', .2, .9, Coat_Weight=1.), 480, 25); go = mat('hand', (1., .68, .30), .18, 1.); dk = mat('dk', '#0a0c18', .15, .6, Coat_Weight=1.); part('hour'); rich('h', HA, 122, 9., 16, go, dk, 28); part('minute'); rich('m', MA, 180, 7.4, 23, go, dk, 32); part('second'); part('cap'); lathe('cap', [(0, 31), (5, 30.4), (8.4, 28), (9, 10)], go, 96, 30); part()
    sky('#04060c', '#dfe9fb', 1.05); lamp(318, 46, (4, 4), 7, (1, .98, .95), see='matt')
    for az, el, sz, b in ((318, 48, 2.2, 14), (20, 62, 1.0, 30), (95, 50, 1.2, 16), (150, 66, .9, 26), (215, 44, 1.4, 12), (265, 62, 1., 24), (345, 30, 2.6, 7), (60, 26, 2.2, 6), (300, 76, .7, 34), (190, 80, .6, 30), (120, 24, 2, 6), (240, 22, 2, 6)): lamp(az, el, (sz, sz), b, see='shine')


# ---------- 8 the feathers ----------
def plume():
    g = np.random.default_rng(6); PAL = [dict(green=('#062a16', '#0d6a3a', '#4fae4a'), teal=('#022a34', '#066a78', '#22b8a8'), blue=('#040c34', '#0a2690', '#1f6ae0'), gold=('#5a3208', '#c98a1e', '#ffd873')), dict(green=('#3a0a1c', '#9a1a3a', '#ff6a5a'), teal=('#4a0a3a', '#b0206a', '#ff70a0'), blue=('#2a0a4a', '#6020b0', '#b070ff'), gold=('#5a3208', '#c98a1e', '#ffd873'))][min(look, 1)]; PAL = {k: lins(*v) for k, v in PAL.items()}; Vs, Fs, Cs, Rv = [], [], [], []; base = 0
    def feather(a, r0, L, w, z0, z1, kind, curl=0., n=120, seed=0):
        """one feather: a shaft and 2 x n single barbs. It starts at r0 and is L long; z0, z1 = height of foot and tip"""
        nonlocal base
        q = np.random.default_rng(seed); t = np.linspace(.10, 1., n); m = 9; u = np.linspace(0, 1, m); wd = w * (1 + q.normal(0, .035, n)) * np.clip(np.sin(np.pi * np.clip(t * .93 + .05, 0, 1) ** 1.55), 0, 1) ** .62; A = math.radians(-a); R = np.array([[math.cos(A), -math.sin(A), 0], [math.sin(A), math.cos(A), 0], [0, 0, 1]]); bow = lambda v: curl * v * v
        up = lambda v: z0 + (z1 - z0) * v + 7 * np.sin(np.pi * v) * .5
        for s in (-1, 1):
            clump = np.cumsum(q.normal(0, 1, n)); clump = (clump - np.convolve(clump, np.ones(15) / 15, 'same')) * .010; lean = 1.02 - .52 * t + clump; W = wd[:, None] * u[None]; run = W * np.tan(lean)[:, None] * .82 + (W ** 2) / np.maximum(wd[:, None], 1) * .30; X = s * W; Y = r0 + t[:, None] * L * .80 + run * .62; hz = up(t)[:, None] + 1.2 * np.sin(u * 2.2)[None] - 2.6 * u[None] ** 2 + q.normal(0, .22, (n, 1)) * u[None]; X = X + bow(t)[:, None]
            thick = (.80 * L / n) * (.92 - .45 * u[None] ** 1.5) * (.70 + .35 * q.uniform(0, 1, (n, 1))); W = W; dx, dy = np.gradient(X, axis=1), np.gradient(Y, axis=1); ln = np.hypot(dx, dy) + 1e-6; nx, ny = -dy / ln, dx / ln; tilt = .75; P0 = np.stack([X - nx * thick * .62, Y - ny * thick * .62, hz - tilt * thick * .5 * s * -1 * s], -1); P1 = np.stack([X + nx * thick * .62, Y + ny * thick * .62, hz + tilt * thick * .5], -1); V = np.stack([P0, P1], 2).reshape(-1, 3)
            i, j = np.meshgrid(np.arange(n), np.arange(m - 1), indexing='ij'); b = i * m * 2 + j * 2; F = np.stack([b, b + 1, b + 3, b + 2], -1).reshape(-1, 4); lit = q.uniform(.62, 1.22, (n, 1)); tt = np.repeat(t[:, None], m, 1); uu = np.repeat(u[None], n, 0)
            if kind == 'eye':
                ex, ey = X - bow(.8), Y - (r0 + L * .66); e = np.hypot(ex / (w * .62), ey / (w * .74)); e2 = np.hypot(ex / (w * .62), (ey + w * .10) / (w * .74)); c = ramp(np.clip(.25 + .6 * uu + .15 * tt, 0, 1), PAL['green']); k1 = lambda lo, hi, v: 1 / (1 + np.exp((v - (lo + hi) / 2) / .025));
                for lim, col in ((1.18, PAL['gold'][1]), (1.00, PAL['gold'][2] * .9), (.86, PAL['gold'][0] * 1.2), (.78, PAL['teal'][2]), (.62, PAL['teal'][1])): f = k1(lim, lim, e)[..., None]; c = c * (1 - f) + col * f
                f = k1(.42, .42, e2)[..., None]; c = c * (1 - f) + PAL['blue'][0] * 1.1 * f; f = k1(.22, .22, e2)[..., None]; c = c * (1 - f) + PAL['blue'][1] * .5 * f
            else:
                key, edge = kind.split('-'); c = ramp(np.clip(.15 + .55 * tt + .35 * uu, 0, 1), PAL[key]); f = np.clip((np.maximum(uu ** 2 * .9, 0) + tt ** 6 * .9 - .55) / .4, 0, 1)[..., None]; c = c * (1 - f) + PAL[edge][2] * f
            c = c * lit[..., None]; C = np.repeat(c[:, :, None], 2, 2); C[:, :, 0] *= .72; Vs.append(V @ R.T); Fs.append(F + base); Cs.append(C.reshape(-1, 3)); base += len(V)
        v = np.linspace(0, .97, 26); Q = np.stack([bow(v), r0 + v * L * .76, up(v) + .8], 1) @ R.T; Rv.append((Q, 1.05 * (1 - v) + .16))
    z = 0
    def ring(n, off, r0, L, w, z0, z1, kind, nb, jit=1.): [feather(i * 360 / n + off + g.normal(0, .8) * jit, r0 + g.normal(0, 1.5) * jit, L, w * g.uniform(.96, 1.04), z0 + (i % 2) * .8, z1 + (i % 2) * .8, kind, g.normal(0, 3) * jit, nb, int(g.integers(1, 1e6))) for i in range(n)]
    ring(24, 7.5, 123, 146, 31, 2, 3, 'green-teal', 130); ring(12, 15, 104, 138, 34, 9, 10, 'teal-gold', 130); ring(12, 0, 98, 138, 36, 17, 19, 'eye', 150, .3); ring(24, 7.5, 74, 98, 23, 27, 27, 'teal-teal', 110); ring(24, 0, 56, 92, 21, 33, 34, 'blue-teal', 105); ring(20, 9, 34, 84, 19, 40, 41, 'blue-blue', 100); ring(16, 0, 16, 72, 17, 47, 49, 'blue-gold', 90); ring(12, 15, 4, 56, 14, 54, 56, 'blue-teal', 80)
    m = mat('barb', '#ffffff', .30, .72, Sheen_Weight=.25, Specular_IOR_Level=.6); hue(m); o = mesh('barbs', np.concatenate(Vs), np.concatenate(Fs), m, 0); tint(o, np.concatenate(Cs)); sh = mat('shaft', '#e8cf9a', .3, 0., Coat_Weight=.6); [tube('shaft', Q, w, sh, 8) for Q, w in Rv]; lathe('floor', [(0, -8), (262, -8)], mat('fl', '#02080a', .8)); print('## barbs', base)
    go = mat('go', (1., .68, .26), .20, 1.); dk = mat('dk', '#04120e', .15, .6, Coat_Weight=1.); dome(1.2); part('hour'); rich('h', HA, 122, 8.8, 74, go, dk, 28); part('minute'); rich('m', MA, 186, 7.2, 82, go, dk, 32); part('cap'); lathe('cap', [(0, 94), (5, 93.4), (8.6, 91), (9.2, 60)], go, 96, 30); part()
    studio(1.2, 17, low=44); lamp(40, 40, (3, 3), 3.5, (1, .96, .9), see='shine'); lamp(180, 50, (5, 2.4), 2.6, (.85, .95, 1), see='shine'); lamp(262, 44, (2, 5), 3., see='shine')


# ---------- 9 the window ----------
def rosace():
    global GLOW, EXP; GLOW = .45; EXP = .15; h = float(load('half.npy')[0]); st = mat('stone', '#ffffff', .82, 0., Specular_IOR_Level=.25); paint(st, 'stone.png', h); noise(st, 60, 4, dist=.006, k=.45); field('stone', m=st, keep=262); Z = load('z.npy')
    gl = mat('glass', '#050505', .5, 0., Coat_Weight=.22, Coat_Roughness=.02, Specular_IOR_Level=.1); paint(gl, 'glass.png', h, to='Emission Color'); pass
    dome(.9); psh(gl).inputs['Emission Strength'].default_value = 1.9; i = paint(gl, 'lead.png', h, data=True, to='Coat Roughness'); bump(gl, i.outputs[0], .02, .5); n = 2; lathe('glass', [(0, -28.4), (222, -28.4)], gl, 128, 0)
    go = mat('go', (1., .68, .26), .20, 1.); part('minute'); rich('m', MA, 212, 5.4, 14, go, mat('dk', '#1a1208', .2, .6), 36); part('cap'); lathe('cap', [(0, 24), (5, 23.4), (8.4, 21), (9, 4)], go, 96, 30); part()
    sky('#5a6478', '#eef2fa', .52); lamp(308, 33, (1.1, 1.1), 400, (1, .89, .72), see='matt', dist=14); lamp(130, 60, (8, 8), .5, (.85, .92, 1), see='matt'); lamp(318, 42, (4, 3), 4, (1, .95, .88), see='shine'); lamp(345, 64, (6, .7), 8, see='shine')
