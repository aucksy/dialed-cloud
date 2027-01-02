"""tools of batch 5: a round sheet of paper that can bend (its print stays on it), prints on it, and two pictures of one stuff that change into each other. exec() it from a face file."""


FLIP = False


def sheet(n, m, r=239., rings=90, seg=360):
    """a round sheet as one skin; give it new points with bend(). Its print lies on it by uv (0 .. 1 over 480 x 480)"""
    q = np.linspace(0, 1, rings + 1)[1:] * r; a = np.linspace(0, 2 * np.pi, seg, endpoint=False); V = np.concatenate([[[0, 0, 0]], np.stack([np.outer(q, np.sin(a)), np.outer(q, np.cos(a)), np.zeros((rings, seg))], -1).reshape(-1, 3)]); i, j = np.meshgrid(np.arange(rings - 1), np.arange(seg), indexing='ij'); j2 = (j + 1) % seg
    F = np.stack([1 + i * seg + j, 1 + i * seg + j2, 1 + (i + 1) * seg + j2, 1 + (i + 1) * seg + j], -1).reshape(-1, 4); F = np.concatenate([F, np.stack([0 * np.arange(0, seg, 2), 1 + np.arange(2, seg + 2, 2) % seg, 1 + np.arange(1, seg, 2), 1 + np.arange(0, seg, 2)], -1)]); F = F[:, ::-1] if FLIP else F; o = mesh(n, V, F, m, 0); me = o.data; k = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', k); u = me.uv_layers.new(name='uv'); u.data.foreach_set('uv', (V[k, :2] / 480 + .5).astype(np.float32).ravel()); return o, V


def bend(o, V): me = o.data; me.vertices.foreach_set('co', (V * U).astype(np.float32).ravel()); me.update()


def curl(V, dir_, c, R):
    """the sheet rolls up from the side dir_ (degrees clockwise from 12): all that lies further than c from the middle goes round a roll with radius R and lies back on top"""
    u = np.array(at(dir_, 1)[:2]); d = V[:, :2] @ u - c; t = np.clip(d / R, 0, np.pi); rest = np.maximum(0, d - np.pi * R); along = np.where(d > 0, R * np.sin(t) - rest, d); W = V.copy(); W[:, :2] += ((along - d)[:, None]) * u; W[:, 2] += np.where(d > 0, R * (1 - np.cos(t)), 0); return W


def print_(m, f, w=480., h=None, x=0., y=0., data=False, ext='EXTEND'):
    """a picture on a sheet() by its uv; gives the picture node (.outputs[0] colour, [1] alpha)"""
    h = h or w; c, q, i = node(m, 'UVMap'), node(m, 'Mapping'), node(m, 'TexImage', extension=ext, interpolation='Cubic'); q.inputs['Scale'].default_value, q.inputs['Location'].default_value = (480 / w, 480 / h, 1), (.5 - (240 + x) / w, .5 - (240 + y) / h, 0); i.image = img(f, data); link(m, c.outputs[0], q.inputs[0]); link(m, q.outputs[0], i.inputs[0]); return i


def img(f, data=False):
    i = bpy.data.images.load(os.path.abspath(os.path.join(prep, f)), check_existing=True)
    if data: i.colorspace_settings.name = 'Non-Color'
    return i


def mixc(m, k, a, b, how='MIX'):
    x = node(m, 'Mix', data_type='RGBA', blend_type=how)
    if hasattr(k, 'is_output'): link(m, k, x.inputs[0])
    else: x.inputs[0].default_value = k
    for q, v in ((6, a), (7, b)):
        if hasattr(v, 'is_output'): link(m, v, x.inputs[q])
        else: x.inputs[q].default_value = v
    return x.outputs[2]


def when(n): return f'{n.i:03d}' if n.i is not None else 's' if abs(n.w) < .01 else f'w{n.w:g}'      # the name of the picture of this moment (prep makes one for each)
