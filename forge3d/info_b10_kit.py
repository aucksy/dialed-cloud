"""info_b10_kit.py: small helpers for windrose and lighthouse (they take it in with exec)."""
exec(open(os.path.join(HERE, 'info_b3kit.py'), encoding='utf8').read(), globals())
outnode = lambda m: next(q for q in m.node_tree.nodes if q.bl_idname == 'ShaderNodeOutputMaterial')


def addlight(n, f=None, w=480., k=1., color='#ffffff'):
    """light that is only added to what lies below it: a picture (its brightness = the strength), k = how strong; lit(m, k) changes it"""
    m = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; t.nodes.remove(t.nodes['Principled BSDF']); a, b, x = node(m, 'BsdfTransparent'), node(m, 'Emission'), node(m, 'AddShader'); b.name = 'lit'; b.inputs[1].default_value = k; b.inputs[0].default_value = hexc(color)
    if f: link(m, image(m, f, w).outputs[0], b.inputs[0])
    link(m, a.outputs[0], x.inputs[0]); link(m, b.outputs[0], x.inputs[1]); link(m, x.outputs[0], outnode(m).inputs[0]); return m


def lit(m, k): m.node_tree.nodes['lit'].inputs[1].default_value = k


def tiles(m, f, w, tag):
    """a picture without seams that fills the whole plane; slide(m, tag, x, y) moves it"""
    c, q, i = node(m, 'TexCoord'), node(m, 'Mapping'), node(m, 'TexImage', extension='REPEAT', interpolation='Cubic'); q.name = tag; q.inputs['Scale'].default_value = (1 / (w * U), 1 / (w * U), 1); i.image = bpy.data.images.load(os.path.abspath(os.path.join(prep, f)), check_existing=True); i.image.colorspace_settings.name = 'Non-Color'; link(m, c.outputs['Object'], q.inputs[0]); link(m, q.outputs[0], i.inputs[0]); return i.outputs[0]


def slide(m, tag, x, y): m.node_tree.nodes[tag].inputs['Location'].default_value = (x, y, 0)


def math_(m, op, a, b=None, name_=None):
    n = node(m, 'Math', operation=op)
    if name_: n.name = name_
    for i, v in enumerate((a, b)):
        if v is None: continue
        if isinstance(v, (int, float)): n.inputs[i].default_value = v
        else: link(m, v, n.inputs[i])
    return n.outputs[0]


def swim(A, hz=.8, damp=.42, n_=240):
    """a thing that floats: the watch turns under it, it comes too late, goes past its place and settles. One number for each picture of the film (relative to the watch)."""
    om = 2 * math.pi * hz; x = v = 0.; R = []; W = lambda i: A * math.sin(2 * math.pi * wristway(i)); h = 1 / 400
    for i in range(121):
        R.append(x - W(i))
        for j in range(20): u = W(i + j / 20); v += h * (om * om * (u - x) - 2 * damp * om * v); x += h * v
    return R
