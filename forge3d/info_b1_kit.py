"""Batch 1 (fine metal): letters as outlines with exact sizes, milled metal with polished edges, spun metal, words that change, a whole dial that turns. Loaded by the faces with  exec(open(...))."""
B1 = json.load(open(os.path.join(HERE, 'info_data', 'b1_fonts.json'))); CAP = dict(saira=.7, din=.7, tall=.7, show=.8)


def word(t, x, y, h, font='din', align='CENTER', gap=0., k=1.):
    """the outlines of a word with the cap height h, its middle at x, y (k = narrower or wider)"""
    pen, out = 0., []
    for c in t:
        w, R = B1[font][c]; out += [[((pen + a) * k, b) for a, b in P] for P in R]; pen += w + gap
    X = [a for P in out for a, b in P]; o = {'CENTER': -(min(X) + max(X)) / 2, 'LEFT': -min(X), 'RIGHT': -max(X)}[align]; return [[(x + (a + o) * h, y + (b - .5) * h) for a, b in P] for P in out]


def row(t, x, y, h, font='saira', gap=.09, colon=.15, side=.16):
    """the figures of a time as separate outlines, evenly set round x; second result: the middle of the gap for the two dots"""
    W = [(lambda X: (min(X), max(X)))([a for P in B1[font][c][1] for a, b in P]) for c in t]; w = [b - a for a, b in W]; L = sum(w) + gap * 2 + colon + 2 * side; p = -L / 2; out = []
    for i, c in enumerate(t):
        out.append(word(c, x + (p + w[i] / 2) * h, y, h, font)); p += w[i] + (gap if i != 1 else 0)
        if i == 1: mid = x + (p + side + colon / 2) * h; p += colon + 2 * side
    return out, mid


def put(t, x, y, h, m, z, font='din', align='CENTER', thick=.6, bevel=.12, gap=0., a=0., k=1.): return plate(t, [shift(P, x, y, a) for P in word(t, 0, 0, h, font, align, gap, k)], z, thick, m, bevel, 1)


def live(t, x, y, h, m, z, file='barlowsemicondensed_700', cap=.7, align='CENTER'):
    """a word that say() can change; h = its cap height"""
    o = text(t, x, y - h / 2, z, h / cap, m, file, .2, .08, res=1, align=align); o.data.align_y = 'TOP_BASELINE'; return o


def cut(n, color=STEEL, flat=.4, edge=.1, kind='blast', a=0., k=.22, fine=1.):
    """milled metal: the flat side is blasted or brushed (lines in the direction a), every slanted edge is polished"""
    m = mat(n, color, flat, 1.); g, s, r, b, c, t = node(m, 'NewGeometry'), node(m, 'SeparateXYZ'), node(m, 'MapRange'), node(m, 'MapRange'), node(m, 'TexCoord'), node(m, 'TexNoise'); link(m, g.outputs['True Normal'], s.inputs[0])
    for q, lo, hi in ((r, edge, flat), (b, 0., k)): link(m, s.outputs[2], q.inputs[0]); q.inputs[1].default_value, q.inputs[2].default_value, q.inputs[3].default_value, q.inputs[4].default_value = .9, .985, lo, hi
    link(m, r.outputs[0], psh(m).inputs['Roughness'])
    if kind == 'blast': t.inputs['Scale'].default_value, t.inputs['Detail'].default_value = 105. * fine, 2.; link(m, c.outputs['Object'], t.inputs['Vector'])
    else: v, q = node(m, 'VectorRotate'), node(m, 'Mapping'); v.rotation_type = 'Z_AXIS'; v.inputs['Angle'].default_value = math.radians(a); q.inputs['Scale'].default_value = (.5, 62. * fine, 1.); link(m, c.outputs['Object'], v.inputs['Vector']); link(m, v.outputs[0], q.inputs[0]); link(m, q.outputs[0], t.inputs['Vector']); t.inputs['Scale'].default_value, t.inputs['Detail'].default_value = 1., 4.
    bump(m, t.outputs[0], .004, k); link(m, b.outputs[0], next(x for x in m.node_tree.nodes if x.bl_idname == 'ShaderNodeBump').inputs['Strength']); return m


def spun(n, color=STEEL, x=0., y=0., rough=.24, k=.2, aniso=.75):
    """metal turned on a lathe round x, y: fine circles, the light stands on it like a fan"""
    m = mat(n, color, rough, 1., Anisotropic=aniso); c, u, l, r, t, g = node(m, 'TexCoord'), node(m, 'VectorMath', operation='SUBTRACT'), node(m, 'VectorMath', operation='LENGTH'), node(m, 'CombineXYZ'), node(m, 'TexNoise'), node(m, 'Tangent', direction_type='RADIAL', axis='Z'); f = node(m, 'VectorMath', operation='MULTIPLY'); f.inputs[1].default_value = (1, 1, 0)
    u.inputs[1].default_value = (x * U, y * U, 0); link(m, c.outputs['Object'], u.inputs[0]); link(m, u.outputs[0], f.inputs[0]); link(m, f.outputs[0], l.inputs[0]); link(m, l.outputs['Value'], r.inputs[0]); link(m, r.outputs[0], t.inputs['Vector']); t.inputs['Scale'].default_value, t.inputs['Detail'].default_value = 55., 3.; bump(m, t.outputs[0], .003, k); link(m, g.outputs[0], psh(m).inputs['Tangent']); return m


def clip(m, lo, hi):
    """the stuff m is only there between the heights lo and hi of the screen"""
    t = m.node_tree; o = next(q for q in t.nodes if q.bl_idname == 'ShaderNodeOutputMaterial'); src = o.inputs[0].links[0].from_socket; g, s, a, c, x, e = node(m, 'NewGeometry'), node(m, 'SeparateXYZ'), node(m, 'Math', operation='SUBTRACT'), node(m, 'Math', operation='ABSOLUTE'), node(m, 'MixShader'), node(m, 'BsdfTransparent'); w = node(m, 'Math', operation='GREATER_THAN')
    link(m, g.outputs['Position'], s.inputs[0]); link(m, s.outputs[1], a.inputs[0]); a.inputs[1].default_value = (lo + hi) / 2 * U; link(m, a.outputs[0], c.inputs[0]); link(m, c.outputs[0], w.inputs[0]); w.inputs[1].default_value = (hi - lo) / 2 * U; link(m, w.outputs[0], x.inputs[0]); link(m, src, x.inputs[1]); link(m, e.outputs[0], x.inputs[2]); link(m, x.outputs[0], o.inputs[0]); return m


def fade(m, low, high, y0, y1):
    """the light() stuff m runs from the colour low (at the height y0) to high (at y1)"""
    r, s, c, p = node(m, 'ValToRGB'), node(m, 'SeparateXYZ'), node(m, 'TexCoord'), node(m, 'MapRange'); p.inputs[1].default_value, p.inputs[2].default_value = y0 * U, y1 * U; link(m, c.outputs['Object'], s.inputs[0]); link(m, s.outputs[1], p.inputs[0]); link(m, p.outputs[0], r.inputs[0]); e = r.color_ramp.elements; e[0].color, e[1].color = hexc(low), hexc(high); link(m, r.outputs[0], psh(m).inputs['Emission Color']); return m


def hot(m, low, high, reach=12., lo=.42, hi=.93, boost=3.4):
    """the light() stuff m glows like a filament: `low` near walls, `high` far from them; what it throws on the walls is `boost` times stronger than what you see"""
    a, p, r, l, q, v = node(m, 'AmbientOcclusion', samples=8), node(m, 'MapRange'), node(m, 'ValToRGB'), node(m, 'LightPath'), node(m, 'MapRange'), node(m, 'VectorMath', operation='SCALE'); a.inputs['Distance'].default_value = reach * U; p.inputs[1].default_value, p.inputs[2].default_value = lo, hi; q.inputs[3].default_value, q.inputs[4].default_value = boost, 1.
    link(m, a.outputs['AO'], p.inputs[0]); link(m, p.outputs[0], r.inputs[0]); e = r.color_ramp.elements; e[0].color, e[1].color = hexc(low), hexc(high); link(m, l.outputs['Is Camera Ray'], q.inputs[0]); link(m, r.outputs[0], v.inputs[0]); link(m, q.outputs[0], v.inputs['Scale']); link(m, v.outputs[0], psh(m).inputs['Emission Color']); return m


def drum(n, x0, x1, y, z, R, m, seg=61, deg=60):
    """a piece of a figure wheel (axis lies along x, its highest line is at y, z)"""
    a = np.radians(np.linspace(-deg, deg, seg)); V = np.concatenate([np.column_stack([np.full(seg, x), y + R * np.sin(a), z - R + R * np.cos(a)]) for x in (x0, x1)]); i = np.arange(seg - 1); return mesh(n, V, np.stack([i, i + seg, i + seg + 1, i + 1], -1), m, 0)


def rolled(m, f, w, y, z, R, x=0.):
    """a picture (w wide, 2 pi R high) rolled round the figure wheel drum()"""
    c, s, a, b, t, k, u, i = node(m, 'TexCoord'), node(m, 'SeparateXYZ'), node(m, 'Math', operation='SUBTRACT'), node(m, 'Math', operation='SUBTRACT'), node(m, 'Math', operation='ARCTAN2'), node(m, 'CombineXYZ'), node(m, 'Mapping'), node(m, 'TexImage', extension='REPEAT', interpolation='Cubic'); link(m, c.outputs['Object'], s.inputs[0]); link(m, s.outputs[1], a.inputs[0]); a.inputs[1].default_value = y * U; link(m, s.outputs[2], b.inputs[0]); b.inputs[1].default_value = (z - R) * U; link(m, a.outputs[0], t.inputs[0]); link(m, b.outputs[0], t.inputs[1]); link(m, s.outputs[0], k.inputs[0]); link(m, t.outputs[0], k.inputs[1]); link(m, k.outputs[0], u.inputs[0])
    u.inputs['Scale'].default_value, u.inputs['Location'].default_value = (1 / (w * U), 1 / (2 * math.pi), 1), (.5 - x / w, .5, 0); i.image = bpy.data.images.load(os.path.abspath(os.path.join(prep, f)), check_existing=True); link(m, u.outputs[0], i.inputs[0]); link(m, i.outputs[0], psh(m).inputs['Base Color']); return i


def glints(k=6., wide=110., a=24., color='#fff6ea'):
    """two long bright strips high over the dial, only seen in the mirror of metal and glass: one runs over the face in each turn of the wrist"""
    global TAG; old, m = TAG, light('glint', color, k)
    for p in ('glintl', 'glintr'): TAG = p; o = plate('strip', [shift(rr(wide, 5000, 1), 0, 0, a)], 1500, 2, m, .5, 1); o.visible_camera = o.visible_diffuse = o.visible_shadow = o.visible_transmission = False
    TAG = old


def glint(n, far=600., run=930.):
    move('glintl', x=-far + run * n.w); move('glintr', x=far + run * n.w)


def whole(a, but=('back', 'glintl', 'glintr')):
    """after all move(): everything that is no lamp turns by a round the middle"""
    M = Matrix.Rotation(math.radians(-a), 4, 'Z')
    for o in col.objects:
        if o.type in ('LIGHT', 'CAMERA'): continue
        p, bar, _ = o.name.partition('|')
        if bar and p in but: continue
        b = _first.setdefault(o.name, o.matrix_world.copy()); o.matrix_world = M @ (o.matrix_world if bar and p in MOVED else b)
    MOVED.clear()


MOVED = set(); _mv = move
def move(p, *q, **k): MOVED.add(p); _mv(p, *q, **k)
