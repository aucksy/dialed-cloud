"""info_w2kit.py: what rain, nighttrain, viewfinder and lift share: a second photo studio (bake) for landscapes and rooms, flat light pictures (screen), trees, grass, round things that stand upright."""
RNG = np.random.default_rng(7)


def bake(f, W, H, spp, make, pos=(0, 0, 160), fov=45., horizon=.4, alpha=True, exp=0., look_='AgX - Medium High Contrast', clip=9e5, only=None):
    """make() builds a place with x right, y away from you, z up (dial units); this takes its photo W x H points to prep/f"""
    global sc, col, TAG; keep, TAG = (sc, col, TAG), ''; S = bpy.data.scenes.new('bake'); sc, col = S, S.collection; make(); c = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); col.objects.link(c); S.camera = c; d = c.data; d.sensor_fit, d.angle, d.clip_start, d.clip_end, d.shift_y = 'HORIZONTAL', math.radians(fov), .01, clip * U, (.5 - horizon) * H / W; c.location, c.rotation_euler = Vector(pos) * U, (math.pi / 2, 0, 0)
    r = S.render; r.engine = 'CYCLES'; r.film_transparent = alpha; y = S.cycles; y.device, y.samples, y.use_adaptive_sampling, y.adaptive_threshold, y.use_denoising, y.denoiser = 'CPU', spp, True, .02, True, 'OPENIMAGEDENOISE'; y.max_bounces, y.diffuse_bounces, y.glossy_bounces, y.transmission_bounces, y.transparent_max_bounces = 5, 2, 3, 3, 8; y.caustics_reflective = y.caustics_refractive = False; y.sample_clamp_indirect = 4
    S.view_settings.view_transform = 'AgX' if look_ else 'Standard'
    if look_: S.view_settings.look = look_
    S.view_settings.exposure = exp; im = r.image_settings; im.file_format, im.color_mode, im.color_depth = 'PNG', 'RGBA' if alpha else 'RGB', '8'; r.resolution_x, r.resolution_y = W, H; r.filepath = os.path.abspath(os.path.join(prep, f))
    if only: r.use_border, r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = True, *only      # only this part of the photo (0 .. 1), the rest stays empty
    bpy.ops.render.render(write_still=True, scene=S.name); print(f'## baked {f} {time.time() - t0:.0f}s', flush=True)
    for o in list(col.objects): bpy.data.objects.remove(o)
    bpy.data.scenes.remove(S); sc, col, TAG = keep


def facet(n, V, F, m, sharp=30):
    """mesh() for quads and triangles together: a triangle is a quad that says its last point twice"""
    T = [t for a, b, c, d in np.asarray(F) for t in ((a, b, c), (a, c, d)) if len(set(t)) == 3]; return mesh(n, V, T, m, sharp)


def heaven(low, mid, high, k=1., at_=(.0, .18, .8)):
    """the light of a whole sky: colour at the horizon, a little over it, and high up"""
    W = bpy.data.worlds.new('w'); sc.world = W; W.use_nodes = True; N, L = W.node_tree.nodes, W.node_tree.links; c, s, r = (N.new('ShaderNode' + q) for q in ('TexCoord', 'SeparateXYZ', 'ValToRGB')); L.new(c.outputs['Generated'], s.inputs[0]); L.new(s.outputs[2], r.inputs[0]); L.new(r.outputs[0], N['Background'].inputs[0]); N['Background'].inputs[1].default_value = k; e = r.color_ramp.elements; e[0].position, e[1].position = at_[0], at_[2]; e[0].color, e[1].color = hexc(low), hexc(high); q = e.new(at_[1]); q.color = hexc(mid)


def hazed(m, color, d0, d1, most=.9):
    """far things fade into the air"""
    t = m.node_tree; o = next(q for q in t.nodes if q.bl_idname == 'ShaderNodeOutputMaterial'); s = o.inputs[0].links[0].from_socket; c, r, e, x = node(m, 'CameraData'), node(m, 'MapRange'), node(m, 'Emission'), node(m, 'MixShader'); r.inputs[1].default_value, r.inputs[2].default_value, r.inputs[4].default_value = d0 * U, d1 * U, most; e.inputs[0].default_value = hexc(color); link(m, c.outputs['View Distance'], r.inputs[0]); link(m, r.outputs[0], x.inputs[0]); link(m, s, x.inputs[1]); link(m, e.outputs[0], x.inputs[2]); link(m, x.outputs[0], o.inputs[0]); return m


def painted(n, rough=.9, **kw):
    """stuff whose colour comes from the points of the mesh"""
    m = mat(n, '#808080', rough, 0., **kw); a = node(m, 'Attribute'); a.attribute_name = 'Col'; link(m, a.outputs[0], psh(m).inputs['Base Color']); return m


def paint(o, rgb_): a = o.data.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); q = np.ones((len(o.data.vertices), 4), np.float32); q[:, :3] = rgb_; a.data.foreach_set('color', q.ravel()); return o


def land(n, X, Y, Z, rgb_, m):
    """a ground over the grid X, Y"""
    a, b = X.shape; i, j = np.meshgrid(np.arange(a - 1), np.arange(b - 1), indexing='ij'); k = (i * b + j).ravel(); return paint(mesh(n, np.stack([X, Y, Z], -1).reshape(-1, 3), np.stack([k, k + b, k + b + 1, k + 1], -1) if (X[1, 0] - X[0, 0]) >= 0 and (Y[0, 1] - Y[0, 0]) >= 0 else np.stack([k, k + 1, k + b + 1, k + b], -1), m, 0), np.asarray(rgb_).reshape(-1, 3))


def leaves(n, P, size, rgb_, m, flat=.0):
    """many small leaves at the points P; flat = how level they lie"""
    k = len(P); a = RNG.normal(size=(k, 3)); a[:, 2] *= 1 - flat; a /= np.linalg.norm(a, axis=1, keepdims=True); b = np.cross(a, RNG.normal(size=(k, 3))); b /= np.linalg.norm(b, axis=1, keepdims=True); s = (np.broadcast_to(size, (k,)) * RNG.uniform(.6, 1.3, k))[:, None]; V = np.stack([P - a * s, P - b * s * .6, P + a * s, P + b * s * .6], 1).reshape(-1, 3)
    return paint(mesh(n, V, np.arange(4 * k).reshape(-1, 4), m, 0), np.repeat(rgb_, 4, 0))


def tree(n, m, bark, kind='round', N=5000, dark=(.02, .05, .02), pale=(.10, .17, .05), seed=1):
    """one tree, 100 high, foot at 0,0,0"""
    g = np.random.default_rng(seed)
    if kind == 'pine':
        h = 1 - np.sqrt(g.random(N)); h = np.clip(.06 + .94 * h, 0, .995); tier = (h * 17) % 1; r = (1 - h) ** .92 * 23 * (1.08 - .5 * tier) * g.uniform(.25, 1, N) ** .45; a = g.uniform(0, 2 * np.pi, N); r *= 1 + .18 * np.sin(a * 5 + np.floor(h * 17) * 2.1); P = np.column_stack([r * np.cos(a), r * np.sin(a), h * 100 - r * .22]); q = np.clip(r / (23 * (1 - h) + 2), 0, 1) * (.55 + .45 * h); size = 2.1
    else:
        C = np.column_stack([g.normal(0, 13, 26), g.normal(0, 13, 26), g.uniform(38, 84, 26)]); C[:, :2] *= (1.25 - np.abs(C[:, 2:3] - 55) / 45); R = g.uniform(9, 17, 26); k = g.integers(0, 26, N); d = g.normal(size=(N, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); P = C[k] + d * (R[k] * g.uniform(.5, 1, N) ** .35)[:, None]; q = np.clip((P[:, 2] - 25) / 80 + .25 * d[:, 2], 0, 1) * np.clip(np.linalg.norm(P - (0, 0, 58), axis=1) / 30, .35, 1); size = 1.9
    c = np.array(dark) + (np.array(pale) - dark) * (q * g.uniform(.6, 1.25, N))[:, None]; o = leaves(n, P, size, c, m, .3); t = tube(n + 't', [(0, 0, -4), (.6, 0, 18), (-.5, .4, 44), (0, 0, 70)], [2.6, 2., 1.4, .5] if kind != 'pine' else [1.6, 1.3, .9, .4], bark, 7); return [o, t]


def plant(T, places):
    """copies of a tree (or anything) at (x, y, z, size, turn)"""
    for o in T:
        for x, y, z, s, a in places: q = bpy.data.objects.new(o.name + 'c', o.data); q.matrix_world = Matrix.Translation(Vector((x, y, z)) * U) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Scale(s, 4); col.objects.link(q)
        o.hide_render = True


def blades(n, X, Y, Z, H, W, rgb_, m, lean=.35, tip=(1.5, 1.45, 1.2)):
    """grass: thin bent blades with a point"""
    k = len(X); a, b = RNG.uniform(0, 2 * np.pi, k), RNG.uniform(0, 2 * np.pi, k); l = RNG.uniform(.1, 1, k) * lean; V = []; C = []
    for q in (0, .35, .7, 1.):
        c = np.column_stack([X + np.cos(a) * l * H * q ** 2, Y + np.sin(a) * l * H * q ** 2, Z + H * q * (1 - .3 * l * q)]); w = (W * (1 - q ** 1.6) * .5 + .02)[:, None] * np.column_stack([np.cos(b), np.sin(b), 0 * b]); V += [c - w, c + w]; C += [rgb_ * (1 + (np.array(tip) - 1) * q) * (.45 + .55 * q)] * 2
    V = np.stack(V, 1).reshape(-1, 3); C = np.stack(C, 1).reshape(-1, 3); i = np.arange(k)[:, None] * 8; F = np.concatenate([i + np.array([[2 * r, 2 * r + 1, 2 * r + 3, 2 * r + 2]]) for r in range(3)]); return paint(mesh(n, V, F, m, 0), C)


def leafmat(n, thin=.35, rough=.55):
    """leaves, petals, grass: light comes a little through"""
    m = painted(n, rough); t = m.node_tree; o = next(q for q in t.nodes if q.bl_idname == 'ShaderNodeOutputMaterial'); a = next(q for q in t.nodes if q.bl_idname == 'ShaderNodeAttribute'); b, x = node(m, 'BsdfTranslucent'), node(m, 'MixShader'); x.inputs[0].default_value = thin; link(m, a.outputs[0], b.inputs[0]); link(m, psh(m).outputs[0], x.inputs[1]); link(m, b.outputs[0], x.inputs[2]); link(m, x.outputs[0], o.inputs[0]); return m


def spun(n, prof, m, x=0., y=0., z=0., seg=128, sharp=30, squash=1.):
    """a round thing that STANDS on the dial: profile (radius, height), its axis goes up (y)"""
    a = np.linspace(0, 2 * np.pi, seg, endpoint=False); P = np.array(prof, float); k = len(P); V = np.stack([x + np.outer(P[:, 0], np.cos(a)), y + np.repeat(P[:, 1:2], seg, 1), z + squash * np.outer(P[:, 0], np.sin(a))], -1).reshape(-1, 3); i, j = np.meshgrid(np.arange(k - 1), np.arange(seg), indexing='ij'); j2 = (j + 1) % seg
    return mesh(n, V, np.stack([i * seg + j, (i + 1) * seg + j, (i + 1) * seg + j2, i * seg + j2], -1).reshape(-1, 4), m, sharp)


def card(n, w, h, x, y, z, m, fit=True):
    k = (2400 - z) / 2400 if fit else 1.; o = mesh(n, [((x - w / 2) * k, (y - h / 2) * k, z), ((x + w / 2) * k, (y - h / 2) * k, z), ((x + w / 2) * k, (y + h / 2) * k, z), ((x - w / 2) * k, (y + h / 2) * k, z)], [(0, 1, 2, 3)], m, 0); o.visible_shadow = o.visible_diffuse = False; return o


def image(m, f, w, h, x, y, z=0., fit=True, data=False):
    """a picture over the field w x h round x, y as a node (with its Mapping, so that it can slide)"""
    k = (2400 - z) / 2400 if fit else 1.; c, q, i = node(m, 'TexCoord'), node(m, 'Mapping'), node(m, 'TexImage', extension='EXTEND', interpolation='Cubic'); q.inputs['Scale'].default_value, q.inputs['Location'].default_value = (1 / (w * k * U), 1 / (h * k * U), 1), (.5 - x / w, .5 - y / h, 0); i.image = bpy.data.images.load(os.path.abspath(os.path.join(prep, f)), check_existing=True); link(m, c.outputs['Object'], q.inputs[0]); link(m, q.outputs[0], i.inputs[0])
    if data: i.image.colorspace_settings.name = 'Non-Color'
    return i, q


def bare(n):
    """an empty stuff: its output node is at [1]"""
    m = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; t.nodes.remove(t.nodes['Principled BSDF']); return m, next(q for q in t.nodes if q.bl_idname == 'ShaderNodeOutputMaterial')


def calc(m, op, a, b=None, c=None):
    """a small sum with sockets or numbers; gives a socket"""
    q = node(m, 'Math', operation=op)
    for i, v in enumerate((a, b, c)):
        if v is None: continue
        if isinstance(v, (int, float)): q.inputs[i].default_value = v
        else: link(m, v, q.inputs[i])
    return q.outputs[0]


def num(m, v=0.): q = node(m, 'Value'); q.outputs[0].default_value = v; return q
def blend(m, k, a, b):
    q = node(m, 'MixRGB'); q.inputs[0].default_value = k if isinstance(k, (int, float)) else 0
    for i, v in ((0, k), (1, a), (2, b)):
        if isinstance(v, str): q.inputs[i].default_value = hexc(v)
        elif not isinstance(v, (int, float)): link(m, v, q.inputs[i])
    return q.outputs[0]


def shown(m, out_, color, alpha=None, k=1.):
    """colour that shines as it is, with holes where alpha is 0"""
    e = node(m, 'Emission', name='E'); link(m, color, e.inputs[0]); e.inputs[1].default_value = k
    if alpha is None: link(m, e.outputs[0], out_.inputs[0]); return e
    t, x = node(m, 'BsdfTransparent'), node(m, 'MixShader'); link(m, alpha, x.inputs[0]); link(m, t.outputs[0], x.inputs[1]); link(m, e.outputs[0], x.inputs[2]); link(m, x.outputs[0], out_.inputs[0]); return e


def screen(n, f, w, h, x, y, z, alpha=True, k=1.):
    """a flat picture that shines"""
    m, o = bare(n); i, q = image(m, f, w, h, x, y, z); e = shown(m, o, i.outputs[0], i.outputs[1] if alpha else None, k); return card(n, w, h, x, y, z, m), e


def steam(n, w, h, x, y, z, k=2.6, color='#f4ece2'):
    """thin warm air over a cup; gives the node whose Location is its way (up = less y)"""
    m, o = bare(n); c, q, t = node(m, 'TexCoord'), node(m, 'Mapping'), node(m, 'TexNoise'); q.inputs['Scale'].default_value = (3.4, 1.15, 1); t.inputs['Scale'].default_value, t.inputs['Detail'].default_value, t.inputs['Distortion'].default_value = 1.3, 2.5, 1.6; link(m, c.outputs['Object'], q.inputs[0]); link(m, q.outputs[0], t.inputs['Vector']); s = node(m, 'SeparateXYZ'); link(m, c.outputs['Object'], s.inputs[0]); a, b = calc(m, 'DIVIDE', calc(m, 'SUBTRACT', s.outputs[0], x * U), w / 2 * U), calc(m, 'DIVIDE', calc(m, 'SUBTRACT', s.outputs[1], y * U), h / 2 * U)
    v = calc(m, 'MAXIMUM', calc(m, 'SUBTRACT', 1., calc(m, 'ADD', calc(m, 'MULTIPLY', a, a), calc(m, 'MULTIPLY', b, b))), 0.); f = calc(m, 'MULTIPLY', calc(m, 'MULTIPLY', v, calc(m, 'MAXIMUM', calc(m, 'SUBTRACT', t.outputs[0], .40), 0.)), k); r = node(m, 'RGB'); r.outputs[0].default_value = hexc(color); shown(m, o, r.outputs[0], f); card(n, w, h, x, y, z, m, False); return q


def points(f):
    """a picture as numbers: h x w x 4, light as it really is, colour times alpha"""
    i = bpy.data.images.load(os.path.abspath(os.path.join(prep, f)), check_existing=False); w, h = i.size; a = np.empty(w * h * 4, np.float32); i.pixels.foreach_get(a); bpy.data.images.remove(i); a = a.reshape(h, w, 4); c = a[..., :3]; a[..., :3] = np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4) * a[..., 3:]; return a


def keep_points(a, f):
    h, w = a.shape[:2]; c = np.clip(a[..., :3] / np.maximum(a[..., 3:], 1e-4), 0, 1); c = np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055); i = bpy.data.images.new('k', w, h, alpha=True); i.pixels.foreach_set(np.concatenate([c, np.clip(a[..., 3:], 0, 1)], -1).astype(np.float32).ravel()); i.filepath_raw, i.file_format = os.path.abspath(os.path.join(prep, f)), 'PNG'; i.save(); bpy.data.images.remove(i)


def defocus(a, r, bright=0.):
    """out of focus: every point becomes a round spot with the radius r; bright things stay bright"""
    n = int(r) + 2; y, x = np.mgrid[-n:n + 1, -n:n + 1]; d = np.hypot(x, y); k = np.clip(r + .5 - d, 0, 1) * (.8 + .2 * (d / r) ** 3); k /= k.sum(); b = a.copy(); b[..., :3] *= 1 + bright * np.clip(b[..., :3].max(-1, keepdims=True) - .55, 0, 1); b = np.pad(b, ((n, n), (n, n), (0, 0)), 'edge'); S = b.shape[:2]; F = np.fft.rfft2(np.roll(np.pad(k, ((0, S[0] - k.shape[0]), (0, S[1] - k.shape[1]))), (-n, -n), (0, 1)))
    o = np.stack([np.fft.irfft2(np.fft.rfft2(b[..., c]) * F, S) for c in range(4)], -1); return np.clip(o[n:-n, n:-n], 0, None)


def focus(m, L, f):
    """L = pictures (nodes) from sharp to soft; f = socket 0 .. len(L) - 1. Gives colour and alpha."""
    c, a = L[0].outputs[0], L[0].outputs[1]
    for i, q in enumerate(L[1:]): k = calc(m, 'MINIMUM', 1., calc(m, 'MAXIMUM', 0., calc(m, 'SUBTRACT', f, float(i)))); c = blend(m, k, c, q.outputs[0]); a = calc(m, 'ADD', calc(m, 'MULTIPLY', a, calc(m, 'SUBTRACT', 1., k)), calc(m, 'MULTIPLY', q.outputs[1], k))
    return c, a
