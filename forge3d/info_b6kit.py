"""info_b6kit.py: small helpers of batch 6 (pinball, pool, cargo, metro). A face takes them with  exec(open(os.path.join(HERE, 'info_b6kit.py'), encoding='utf8').read(), globals())"""
_caps = {}


def _box(L): P = np.array([p for q in L for p in q]); return P.min(0), P.max(0)


def figure(t, x, y, high, font, align='C', gap=1.):
    """the outlines of words whose capital letters are exactly `high` high, with their middle at x, y"""
    if font not in _caps: a, b = _box(glyphs('H', 0, 0, 100., font)); _caps[font] = (100. / (b[1] - a[1]), (a[1] + b[1]) / 200.)
    k, up = _caps[font]; s = high * k; L = glyphs(t, 0, 0, s, font, 'CENTER', gap); a, b = _box(L); dx = {'C': -(a[0] + b[0]) / 2, 'L': -a[0], 'R': -b[0]}[align]; return [[(x + dx + p[0], y - up * s + p[1]) for p in q] for q in L]


def wide(t, high, font, gap=1.): a, b = _box(figure(t, 0, 0, high, font, 'C', gap)); return b[0] - a[0]
def put(t, x, y, high, z, h, m, font, align='C', bevel=.4, gap=1.): return plate(t, figure(t, x, y, high, font, align, gap), z, h, m, bevel, 2)


def route(P, r=14, n=9):
    """a line with round corners"""
    out = [tuple(P[0])]
    for a, b, c in zip(P, P[1:], P[2:]):
        a, b, c = [np.array(q, float) for q in (a, b, c)]; u, v = a - b, c - b; q = min(r, np.linalg.norm(u) * .5, np.linalg.norm(v) * .5); p, s = b + u / np.linalg.norm(u) * q, b + v / np.linalg.norm(v) * q
        for t in np.linspace(0, 1, n): out.append(tuple((1 - t) ** 2 * p + 2 * t * (1 - t) * b + t * t * s))
    return out + [tuple(P[-1])]


def ribbon(P, w, cap=False):
    """the outline of a band w wide along the points P (cap = round ends)"""
    P = np.array(P, float)[:, :2]; T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9; N = np.column_stack([-T[:, 1], T[:, 0]]) * w / 2; A, B = P + N, P - N; q = np.radians(np.linspace(0, 180, 9)[1:-1])
    end = lambda c, d, n: [tuple(c + n * math.cos(a) + d * (w / 2) * math.sin(a)) for a in q] if cap else []
    return [tuple(p) for p in A] + end(P[-1], T[-1], N[-1]) + [tuple(p) for p in B[::-1]] + end(P[0], -T[0], -N[0])


def bow(a0, a1, r, n=40): return [at(a, r)[:2] for a in np.linspace(a0, a1, n)]


def studio6(k=1., key=13.5, warm=(1, .97, .925), low=41, glare=.3):
    """the studio of the kit, but the lamp almost overhead (it makes flat glossy things grey) shines only `glare` of its light"""
    sky('#050506', '#b9bcc2', .8 * k); lamp(318, low, (4.4, 4.4), key * k, warm, see='matt'); lamp(120, 55, (8, 8), .75 * k, (.86, .92, 1), see='matt'); lamp(320, 43, (4.6, 4.4), 4.2 * k, warm, see='shine'); lamp(296, 27, (4.5, 2.6), 1.1 * k, warm, see='shine'); lamp(352, 52, (4.5, 2.2), 1.5 * k, see='shine'); lamp(325, 66, (4.4, 1.6), 1.7 * k * glare, warm, see='shine'); lamp(330, 62, (6, .5), 11. * k * glare, see='shine'); lamp(104, 38, (4.6, 2.4), 1.6 * k, (.86, .93, 1), see='shine'); lamp(205, 32, (6, 1.2), 1.3 * k, (1, .9, .78), see='shine')


def mist(n, color='#ffffff', k=1.):
    """white that can fade to nothing: fade6(m, 0 .. 1)"""
    m = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; t.nodes.remove(t.nodes['Principled BSDF']); a, b, x = node(m, 'BsdfTransparent'), node(m, 'Emission'), node(m, 'MixShader'); x.name = 'fade'; b.inputs[0].default_value = hexc(color); b.inputs[1].default_value = k
    link(m, a.outputs[0], x.inputs[1]); link(m, b.outputs[0], x.inputs[2]); link(m, x.outputs[0], next(q for q in t.nodes if q.bl_idname == 'ShaderNodeOutputMaterial').inputs[0]); return m


def fade6(m, v): m.node_tree.nodes['fade'].inputs[0].default_value = min(1., max(0., v))
