"""small helpers of the batch w1 (3 January 2027): words by their true height, bodies along x and y, flat pictures with see-through parts"""
_cap = {}


def cap(font):
    """(height, middle) of a figure of size 1 in this font"""
    if font not in _cap: P = np.array([p for o in glyphs('0', 0, 0, 100., font) for p in o]); _cap[font] = (np.ptp(P[:, 1]) / 100, (P[:, 1].max() + P[:, 1].min()) / 200)
    return _cap[font]


def T(t, x, y, z, H, m, font='barlowsemicondensed_700', align='CENTER', thick=.3, bevel=.08, gap=1., grow=0.):
    """words whose figures are H high, their middle at y; z = their foot"""
    h, c = cap(font); s = H / h; o = text(t, x, y - c * s, z + thick + bevel, s, m, font, thick, bevel, grow, 2, align); o.data.space_character = gap; return o


def wide(t, H, font='barlowsemicondensed_700', gap=1.): P = np.array([p for o in glyphs(t, 0, 0, H / cap(font)[0], font, 'LEFT', gap) for p in o]); return P[:, 0].max()


def fact(s, t, x, y, z, H, m, font='barlowsemicondensed_700', size=None, space=7., m2=None, h=.5):
    """sign and number as one group, its middle at x"""
    k = size or H * 1.25; w = wide(t, H, font); a = x - (k + space + w) / 2; sign(s, a + k / 2, y, z, k, m2 or m, h, .08); return T(t, a + k + space, y, z, H, m, font, 'LEFT')


def turny(n, prof, m, x=0., z=0., y=0., seg=72, sharp=30):
    """a round body whose axis goes up (y): prof = [(radius, y), ...]"""
    o = lathe(n, prof, m, seg, sharp); o.data.transform(Matrix.Translation(Vector((x, y, z)) * U) @ Matrix.Rotation(math.radians(-90), 4, 'X')); return o


def turnx(n, prof, m, x=0., y=0., z=0., seg=72, sharp=30):
    o = lathe(n, prof, m, seg, sharp); o.data.transform(Matrix.Translation(Vector((x, y, z)) * U) @ Matrix.Rotation(math.radians(90), 4, 'Y')); return o


def prism(n, P, x0, x1, m, b=.8):
    """an outline [(y, z), ...] that stands along x"""
    P = np.array(P, float); c = P.mean(0); d = P - c; r = np.linalg.norm(d, axis=1, keepdims=True); I = c + d * (1 - b / np.maximum(r, b)); k = len(P); V = []
    for q, x in ((c + 0 * d, x0), (I, x0), (P, x0 + b), (P, x1 - b), (I, x1), (c + 0 * d, x1)): V.append(np.column_stack([np.full(k, x), q]))
    i, j = np.meshgrid(np.arange(5), np.arange(k), indexing='ij'); j2 = (j + 1) % k; return mesh(n, np.concatenate(V), np.stack([i * k + j, i * k + j2, (i + 1) * k + j2, (i + 1) * k + j], -1).reshape(-1, 4), m, 30)


def tex(m, f, w, h, x, y, data=False):
    c, q, i = node(m, 'TexCoord'), node(m, 'Mapping'), node(m, 'TexImage', extension='CLIP' if data else 'EXTEND', interpolation='Cubic'); q.inputs['Scale'].default_value, q.inputs['Location'].default_value = (1 / (w * U), 1 / (h * U), 1), (.5 - x / w, .5 - y / h, 0); i.image = bpy.data.images.load(os.path.abspath(os.path.join(prep, f)), check_existing=True)
    if data: i.image.colorspace_settings.name = 'Non-Color'
    link(m, c.outputs['Object'], q.inputs[0]); link(m, q.outputs[0], i.inputs[0]); return i


def bare(n): m = bpy.data.materials.new(n); m.use_nodes = True; m.node_tree.nodes.remove(m.node_tree.nodes['Principled BSDF']); return m, next(q for q in m.node_tree.nodes if q.bl_idname == 'ShaderNodeOutputMaterial').inputs[0]


def film_(n, rgb, a, w, h=None, x=0., y=0., k=1., add=False):
    """a flat picture that shines by itself; a = the picture of what is there (white) and what you look through (black); add = light that only comes on top"""
    h = h or w; m, out_ = bare(n); e = node(m, 'Emission'); e.inputs[1].default_value = k; link(m, tex(m, rgb, w, h, x, y).outputs[0], e.inputs[0])
    if add: s = node(m, 'AddShader'); link(m, e.outputs[0], s.inputs[0]); link(m, node(m, 'BsdfTransparent').outputs[0], s.inputs[1]); link(m, s.outputs[0], out_)
    elif a: s = node(m, 'MixShader'); link(m, tex(m, a, w, h, x, y, True).outputs[0], s.inputs[0]); link(m, node(m, 'BsdfTransparent').outputs[0], s.inputs[1]); link(m, e.outputs[0], s.inputs[2]); link(m, s.outputs[0], out_)
    else: link(m, e.outputs[0], out_)
    return m


def flat(n, w, h, x, y, z, m): o = mesh(n, [(x - w / 2, y - h / 2, 0), (x + w / 2, y - h / 2, 0), (x + w / 2, y + h / 2, 0), (x - w / 2, y + h / 2, 0)], [(0, 1, 2, 3)], m, 0); o.location.z = z * U; o.visible_shadow = o.visible_diffuse = o.visible_glossy = False; return o


def water(n, tint='#ffffff', ior=1.33, veil=.80):
    """clear water or glass whose shadow stays light"""
    m = mat(n, tint, .0, 0., Transmission_Weight=1., IOR=ior); t = m.node_tree; o = next(q for q in t.nodes if q.bl_idname == 'ShaderNodeOutputMaterial'); x, l, b = node(m, 'MixShader'), node(m, 'LightPath'), node(m, 'BsdfTransparent'); b.inputs[0].default_value = (veil, veil, veil, 1); link(m, l.outputs['Is Shadow Ray'], x.inputs[0]); link(m, psh(m).outputs[0], x.inputs[1]); link(m, b.outputs[0], x.inputs[2]); link(m, x.outputs[0], o.inputs[0]); return m


def drops(n, L, z, m, k=36, seed=1):
    """drops of water on a pane, as one thing: L = [(x, y, r, high, long), ...]"""
    R = np.random.default_rng(seed); V, F, s = [], [], 0; q = np.array([0, .25, .45, .62, .76, .87, .95, 1.]); a = np.linspace(0, 2 * math.pi, k, endpoint=False)
    for x, y, r, h, e in L:
        p = R.uniform(0, 6.3, 3); w = 1 + .07 * np.sin(2 * a + p[0]) + .05 * np.sin(3 * a + p[1]) + .025 * np.sin(5 * a + p[2]); H = h * r * (1 - q ** 2.5) ** .6
        X = x + np.outer(q, r * w * np.cos(a)); Y = np.outer(q, r * w * np.sin(a)); Y = y + np.where(Y > 0, Y * e, Y); Z = np.repeat(z + H[:, None], k, 1); V.append(np.stack([X, Y, Z], -1).reshape(-1, 3)); i, j = np.meshgrid(np.arange(len(q) - 1), np.arange(k), indexing='ij'); j2 = (j + 1) % k; F.append(s + np.stack([i * k + j, (i + 1) * k + j, (i + 1) * k + j2, i * k + j2], -1).reshape(-1, 4)); s += len(q) * k
    return mesh(n, np.concatenate(V), np.concatenate(F), m, 0)
