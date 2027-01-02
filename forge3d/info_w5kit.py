"""info_w5kit.py: helpers of batch w5 (cafe, bonsai, sushi, herbarium).   exec(open(os.path.join(HERE, 'info_w5kit.py'), encoding='utf8').read(), globals())"""
CAP = {}
def capital(font):
    if font not in CAP: P = np.array([p for q in glyphs('H', 0, 0, 100, font) for p in q]); CAP[font] = ((P[:, 1].max() - P[:, 1].min()) / 100, (P[:, 1].max() + P[:, 1].min()) / 200)
    return CAP[font]


def put(t, x, y, high, z, m, font='jost_600', thick=.5, bevel=.2, a=0., align='CENTER', wide=1., gap=1., grow=0.):
    """words with this height of the capitals, the middle of the capitals at x,y, turned by a (clockwise); wide = narrower or wider letters"""
    k, c = capital(font); s = high / k; o = text(t, 0, 0, 0, s, m, font, thick, bevel, grow, 3, align); o.data.space_character = gap; r = math.radians(-a); d = -c * s; o.location = ((x - d * math.sin(r)) * U, (y + d * math.cos(r)) * U, z * U); o.rotation_euler = (0, 0, r); o.scale = (wide, 1, 1); return o


def cmesh(n, V, F, C, m, sharp=0):
    """a mesh with a colour (linear rgb) at each point"""
    o = mesh(n, V, F, m, sharp); me = o.data; a = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); C = np.asarray(C, np.float32); C = np.column_stack([C[:, :3], np.ones(len(C), np.float32)]); a.data.foreach_set('color', C.ravel()); return o


rgb = lambda h: np.array(hexc(h)[:3])
def painted(n, rough=.5, through=0., thin=0., coat=0., sheen=0., k=1., grain_=0.):
    """stuff that takes its colour from the points of a cmesh; through = light that shines through a leaf; thin = how much you see what lies under it"""
    m = mat(n, '#808080', rough, 0., Coat_Weight=coat, Coat_Roughness=.12, Sheen_Weight=sheen); t = m.node_tree; c = node(m, 'VertexColor', layer_name='Col'); p = psh(m); link(m, c.outputs[0], p.inputs['Base Color']); last = p.outputs[0]; end = next(q for q in t.nodes if q.bl_idname == 'ShaderNodeOutputMaterial').inputs[0]
    if grain_: noise(m, grain_, 3., (1, 1, 1), .006, .25)
    if through: a, x = node(m, 'BsdfTranslucent'), node(m, 'MixShader'); link(m, c.outputs[0], a.inputs[0]); x.inputs[0].default_value = through; link(m, last, x.inputs[1]); link(m, a.outputs[0], x.inputs[2]); last = x.outputs[0]
    if thin: a, x = node(m, 'BsdfTransparent'), node(m, 'MixShader'); link(m, c.outputs[0], a.inputs[0]); x.inputs[0].default_value = thin; link(m, last, x.inputs[1]); link(m, a.outputs[0], x.inputs[2]); last = x.outputs[0]
    link(m, last, end); return m


def sheet(n, f, nu, nv, m, close=False):
    """a skin: f(u, v) -> points (k, 3), colours (k, 3); u = -1 .. 1 across, v = 0 .. 1 along"""
    u, v = np.meshgrid(np.linspace(-1, 1, nu), np.linspace(0, 1, nv)); P, C = f(u.ravel(), v.ravel()); i, j = np.meshgrid(np.arange(nv - 1), np.arange(nu - 1), indexing='ij'); return cmesh(n, P, np.stack([i * nu + j, i * nu + j + 1, (i + 1) * nu + j + 1, (i + 1) * nu + j], -1).reshape(-1, 4), C, m)


def unit(v): return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-9)
def leaves(n, P, N, D, size, C, m, lobes=((0, 1., .32),), fold=.16):
    """many small leaves in one mesh: P places, N the side that looks up, D where the tip points, size each, C colour each; lobes = (angle, length, half width) of each lobe; 5 lobes round = a blossom"""
    P, N, D, C = (np.asarray(q, float) for q in (P, N, D, C)); k = len(P); size = np.broadcast_to(np.asarray(size, float), (k,)); N = unit(N); D = unit(D - (D * N).sum(-1, keepdims=True) * N); S = np.cross(D, N); V, F, K = [], [], []; b = 0
    for a, L, w in lobes:
        a = math.radians(a); d = D * math.cos(a) + S * math.sin(a); s = np.cross(d, N); z = size[:, None]
        q = np.stack([P, P + z * (d * L * .5 + s * w - N * fold * .4), P + z * (d * L - N * fold), P + z * (d * L * .5 - s * w - N * fold * .4), P + z * (d * L * .52 + N * fold * .5)], 1); V.append(q.reshape(-1, 3)); i = b + np.arange(k)[:, None] * 5; F += [i + [0, 1, 4, 3], i + [1, 2, 3, 4]]; K.append(np.repeat(C, 5, 0) * np.tile([.86, 1.03, 1.1, 1.03, .92], k)[:, None]); b += 5 * k
    return cmesh(n, np.concatenate(V), np.concatenate(F), np.concatenate(K), m)


def line(P, n=40):
    """a soft curve through points of any length (x, y, z, radius ...): a natural cubic spline (Blender has no scipy)"""
    P = np.array(P, float); k = len(P); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[:, :3], axis=0), axis=1))]; h = np.diff(d); A = np.eye(k); R = np.zeros_like(P)
    for i in range(1, k - 1): A[i, i - 1:i + 2] = h[i - 1], 2 * (h[i - 1] + h[i]), h[i]; R[i] = 6 * ((P[i + 1] - P[i]) / h[i] - (P[i] - P[i - 1]) / h[i - 1])
    M = np.linalg.solve(A, R); x = np.linspace(0, d[-1], n); i = np.clip(np.searchsorted(d, x, side='right') - 1, 0, k - 2); H, a, b = h[i][:, None], (d[i + 1] - x)[:, None], (x - d[i])[:, None]
    return M[i] * a ** 3 / (6 * H) + M[i + 1] * b ** 3 / (6 * H) + (P[i] / H - M[i] * H / 6) * a + (P[i + 1] / H - M[i + 1] * H / 6) * b


def sunway(az, el): a, e = math.radians(az), math.radians(el); return np.array([math.cos(e) * math.sin(a), math.cos(e) * math.cos(a), math.sin(e)])
def high(x, y, z, az, el): v = sunway(az, el); return x + v[0] / v[2] * z, y + v[1] / v[2] * z      # where a thing hangs at the height z when its shadow shall lie at x,y
def unseen(o): o.visible_camera = o.visible_glossy = o.visible_diffuse = o.visible_transmission = False; return o      # it only throws a shadow


def fade(m, k): psh(m).inputs['Alpha'].default_value = min(1., max(0., k))
def panes(az, el, w, h, bar, k, color=(1, .98, .94), dist=11.):
    """the mirror image of a window with a cross in a glass: four small lamps that only shine"""
    for sx in (-1, 1):
        for sy in (-1, 1):
            o = lamp(az, el, (w, h), k, color, dist, 'shine'); o.matrix_world = o.matrix_world @ Matrix.Translation((sx * (w + bar) / 2, sy * (h + bar) / 2, 0))



def wave(seed, n=7, lo=1., hi=9.):
    """a quiet random curve: call it with an array"""
    g = np.random.default_rng(seed); A = [(g.normal() / n ** .5, g.uniform(lo, hi), g.uniform(0, 6.3)) for _ in range(n)]; return lambda x: sum(a * np.sin(f * x + p) for a, f, p in A)


def wide_of(t, high_, font='jost_600', wide=1.): P = [p[0] for q in glyphs(t, 0, 0, 100, font) for p in q]; return (max(P) - min(P)) / 100 * high_ / capital(font)[0] * wide      # how wide these words are
