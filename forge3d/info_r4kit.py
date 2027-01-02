"""info_r4kit.py: helpers of the second try (neon2, lido, still, giant).   exec(open(os.path.join(HERE, 'info_r4kit.py'), encoding='utf8').read(), globals())"""
exec(open(os.path.join(HERE, 'info_b3kit.py'), encoding='utf8').read(), globals())


def calc(m, op, a, b=0.):
    q = node(m, 'Math', operation=op)
    for i, v in enumerate((a, b)):
        if isinstance(v, (int, float)): q.inputs[i].default_value = v
        else: link(m, v, q.inputs[i])
    return q.outputs[0]


def end(m): return next(q for q in m.node_tree.nodes if q.bl_idname == 'ShaderNodeOutputMaterial').inputs[0]
def tex(m, f, vec, tile, turn=0., data=False, wrap=False):
    """a picture `tile` units wide, laid by the vector vec (object space)"""
    q, i = node(m, 'Mapping'), node(m, 'TexImage', extension='REPEAT' if wrap else 'EXTEND', interpolation='Linear' if wrap else 'Cubic'); q.inputs['Scale'].default_value = (1 / (tile * U), 1 / (tile * U), 1); q.inputs['Location'].default_value = (.5, .5, 0); q.inputs['Rotation'].default_value = (0, 0, math.radians(turn)); i.image = bpy.data.images.load(os.path.abspath(os.path.join(prep, f)), check_existing=True)
    if data: i.image.colorspace_settings.name = 'Non-Color'
    link(m, vec, q.inputs[0]); link(m, q.outputs[0], i.inputs[0]); return i, q


CAP = {}
def capital(font):
    if font not in CAP: P = np.array([p for q in glyphs('H', 0, 0, 100, font) for p in q]); CAP[font] = ((P[:, 1].max() - P[:, 1].min()) / 100, (P[:, 1].max() + P[:, 1].min()) / 200)
    return CAP[font]


def put(t, x, y, high, z, m, font='jost_600', thick=.5, bevel=.2, a=0., align='CENTER'):
    """flat words with this height of the capitals, the middle of the capitals at x,y, turned by a"""
    k, c = capital(font); s = high / k; o = text(t, 0, 0, 0, s, m, font, thick, bevel, 0, 3, align); r = math.radians(-a); d = -c * s; o.location = ((x - d * math.sin(r)) * U, (y + d * math.cos(r)) * U, z * U); o.rotation_euler = (0, 0, r); return o


def around(t, a, r, high, z, m, font='jost_600', gap=1., flip=False, icon=None, isize=None, igap=.45, **kw):
    """words that follow a ring: the middle at the angle a, the middle of the capitals at the radius r; flip = for the lower half; icon = a sign before the words. Gives the half width in degrees."""
    s = high / capital(font)[0]; W_ = []
    for ch in t:
        P = [p for q in glyphs('H' + ch + 'H', 0, 0, 100, font) for p in q]; A = [p for q in glyphs('HH', 0, 0, 100, font) for p in q]; w = lambda P: max(p[0] for p in P) - min(p[0] for p in P); W_.append((w(P) - w(A)) / 100 * s * gap)
    I = (isize or high * 1.2) if icon else 0.; G = high * igap if icon else 0.; L = sum(W_) + I + G; u = -L / 2; d = 57.2958 / r; q = -1 if flip else 1; tw = 180 if flip else 0
    if icon: c = u + I / 2; p = at(a + q * c * d, r); sign(icon, p[0], p[1], z, I, m, kw.get('thick', .5) * 2, .2, a + q * c * d + tw); u += I + G
    for ch, w in zip(t, W_):
        c = u + w / 2; p = at(a + q * c * d, r)
        if ch != ' ': put(ch, p[0], p[1], high, z + kw.get('thick', .5), m, font, a=a + q * c * d + tw, **kw)
        u += w
    return L / 2 * d


def refresh(o, V):
    """new places for all points of a mesh (units)"""
    o.data.vertices.foreach_set('co', (np.asarray(V, np.float32) * U).ravel()); o.data.update()
