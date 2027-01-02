"""w3 kit: people made of soft limbs that take any pose, words that sit exactly where they should, a wipe, flat pictures with holes. A face runs it with exec; info.py stands before it."""
_zero = {}


def word(t, x, y, z, cap, m, font='barlowsemicondensed_700', thick=.6, bevel=.12, align='C', wide=None, a=0., gap=1., grow=0.):
    """words whose capitals are `cap` high, the middle of them exactly at x,y (align L or R: x is that edge)"""
    def box(o): bpy.context.view_layer.update(); b = np.array([v[:] for v in o.bound_box]); return b.min(0), b.max(0)
    if font not in _zero:
        c = bpy.data.curves.new('z', 'FONT'); c.body, c.size = '0', 1.; c.font = bpy.data.fonts.load(os.path.join(HERE, 'fonts', font + '.ttf'), check_existing=True); o = bpy.data.objects.new('z', c); col.objects.link(o); lo, hi = box(o); _zero[font] = (lo[1], hi[1]); bpy.data.objects.remove(o)
    lo, hi = _zero[font]; c = bpy.data.curves.new(t, 'FONT'); c.body, c.size, c.space_character = t, cap * U / (hi - lo), gap; c.font = bpy.data.fonts.load(os.path.join(HERE, 'fonts', font + '.ttf'), check_existing=True); c.resolution_u = 16; o = bpy.data.objects.new(f'{TAG}|{t}' if TAG else t, c); col.objects.link(o); p, q = box(o)
    k = min(1., wide * U / (q[0] - p[0])) if wide else 1.; s = c.size; X = {'C': (p[0] + q[0]) / 2, 'L': p[0], 'R': q[0]}[align] * k; Y = (lo + hi) / 2 * s; c.extrude, c.bevel_depth, c.bevel_resolution, c.offset = thick * U, bevel * U, 3, grow * U; c.materials.append(m)
    A = math.radians(-a); o.scale, o.rotation_euler = (k, 1, 1), (0, 0, A); o.location = (x * U - X * math.cos(A) + Y * math.sin(A), y * U - X * math.sin(A) - Y * math.cos(A), z * U); return o


def wipe(m, along=(0, 1)):
    """the stuff m is only there where  x * along[0] + y * along[1] > cut;  set it with cut(m, value, side)"""
    c, d, g = node(m, 'TexCoord'), node(m, 'VectorMath', operation='DOT_PRODUCT'), node(m, 'MapRange'); geo = node(m, 'NewGeometry'); d.inputs[1].default_value = (along[0] / U, along[1] / U, 0); link(m, geo.outputs['Position'], d.inputs[0]); link(m, d.outputs['Value'], g.inputs[0]); g.name = 'wipe'; link(m, g.outputs[0], psh(m).inputs['Alpha']); cut(m, -9999); return m


def cut(m, v, side=1, soft=3.): g = m.node_tree.nodes['wipe']; a, b = (v - soft, v + soft); g.inputs[1].default_value, g.inputs[2].default_value, g.inputs[3].default_value, g.inputs[4].default_value = a, b, (0. if side > 0 else 1.), (1. if side > 0 else 0.)


def card(n, f, m, w=480., h=None, x=0., y=0., z=0., k=1.):
    """a flat picture with its own holes (png with alpha) as the stuff m, at the height z"""
    h = h or w; i = picture(m, f, w, h, x, y); q = node(m, 'Math', operation='MULTIPLY'); q.inputs[1].default_value = k; q.name = 'alpha'; link(m, i.outputs['Alpha'], q.inputs[0]); link(m, q.outputs[0], psh(m).inputs['Alpha']); c = (x, y); return mesh(n, [(x - w / 2, y - h / 2, z), (x + w / 2, y - h / 2, z), (x + w / 2, y + h / 2, z), (x - w / 2, y + h / 2, z)], [(0, 1, 2, 3)], m, 0)


# ---------- people ----------
_hemi = [(-90, 0), (-55, 0), (-25, 0), (0, 0), (0, 1), (25, 1), (55, 1), (90, 1)]; _sg = 14; _ag = np.linspace(0, 2 * np.pi, _sg, endpoint=False)
_V = lambda *p: np.array(p, float)
def _unit(v): return v / (np.linalg.norm(v) + 1e-9)


def _limb(a, b, ra, rb, slot, wide=None, k=1.):
    """a soft limb from a to b; `wide` = a direction in which it is k times as thick"""
    a, b = np.asarray(a, float), np.asarray(b, float); d = _unit(b - a) if np.linalg.norm(b - a) > 1e-6 else _V(0, 0, 1); u = _unit(np.cross(d, (0, 0, 1.)) if abs(d[2]) < .95 else np.cross(d, (1., 0, 0))); v = np.cross(d, u); W = []
    for g, e in _hemi: r = rb if e else ra; c = (b if e else a) + d * r * math.sin(math.radians(g)); W.append(c + r * max(math.cos(math.radians(g)), 1e-3) * (np.cos(_ag)[:, None] * u + np.sin(_ag)[:, None] * v))
    W = np.concatenate(W)
    if wide is not None: w = _unit(np.asarray(wide, float)); m = (a + b) / 2; W = W + ((W - m) @ w)[:, None] * w * (k - 1)
    return W, 'limb', slot


def _ell(c, u, v, w, slot):
    """a soft lens: middle c, the three half axes u v w"""
    g = np.radians([q[0] for q in _hemi[:4]] + [20, 45, 70, 90]); return np.concatenate([np.asarray(c) + math.sin(q) * np.asarray(w) + max(math.cos(q), 1e-3) * (np.cos(_ag)[:, None] * np.asarray(u) + np.sin(_ag)[:, None] * np.asarray(v)) for q in g]), 'limb', slot


def _ring(c, u, v, r, slot):
    """a thin ring with the half axes u, v (the head of a racket)"""
    c, u, v = map(np.asarray, (c, u, v)); w = _unit(np.cross(u, v)); q = np.linspace(0, 2 * np.pi, 32, endpoint=False); s = np.linspace(0, 2 * np.pi, 6, endpoint=False); P = c + np.cos(q)[:, None] * u + np.sin(q)[:, None] * v; N = np.array([_unit(p - c) for p in P]); return (P[:, None] + r * (np.cos(s)[None, :, None] * N[:, None] + np.sin(s)[None, :, None] * w)).reshape(-1, 3), 'ring', slot


def _faces(kind):
    k, s, closed = (8, _sg, False) if kind == 'limb' else (32, 6, True); i, j = np.meshgrid(np.arange(k if closed else k - 1), np.arange(s), indexing='ij'); i2, j2 = (i + 1) % k, (j + 1) % s; return np.stack([i * s + j, i * s + j2, i2 * s + j2, i2 * s + j], -1).reshape(-1, 4)


class Fig:
    """one figure: put(list of limbs) makes it, each later put() only moves its points"""
    def __init__(s, n, mats): s.n, s.mats, s.o = n, mats, None
    def put(s, L, show=True):
        V = np.concatenate([q[0] for q in L])
        if s.o is None:
            F, S, k = [], [], 0
            for W, kind, slot in L: f = _faces(kind); F.append(f + k); S += [slot] * len(f); k += len(W)
            s.o = mesh(s.n, V, np.concatenate(F), s.mats, 0, S)
        else: me = s.o.data; me.vertices.foreach_set('co', (V * U).astype(np.float32).ravel()); me.update()
        s.o.hide_render = not show


def _mid(a, b, l1, l2, pole):
    d = np.linalg.norm(b - a); n = _unit(b - a); d2 = min(d, (l1 + l2) * .999); x = (l1 * l1 - l2 * l2 + d2 * d2) / (2 * d2 + 1e-9); h = math.sqrt(max(0., l1 * l1 - x * x)); p = np.asarray(pole, float); p = _unit(p - n * (p @ n)); return a + n * x + p * h


REST = dict(pel=(0, 0, .5), chest=(0, .01, .80), head=(0, .03, .93), tw=0., htw=0., lh=(-.20, .05, .46), rh=(.20, .05, .46), lf=(-.07, 0, .03), rf=(.07, 0, .03), knee=(0, 1, .2), elbow=(0, -1, -.3))
def body(x, y, a, H, P={}, hat='brim', skirt=None, tool=None, z=0., long_hair=False, slim=1.):
    """the limbs of a person: he stands at x,y, looks to the angle a, is H high. P changes REST: places in (right, forward, up), 1 = his height. Stuffs: 0 skin 1 shirt 2 trousers 3 hat 4 shoes 5 hair or skirt 6 and 7 tool.
    tool(hands, W, D) gives more limbs: W = a place, D = a direction from his system to the world"""
    p = {**REST, **P}; A = math.radians(a); R = np.array([[math.cos(A), math.sin(A), 0], [-math.sin(A), math.cos(A), 0], [0, 0, 1]]); W = lambda q: _V(x, y, z) + H * (R @ np.asarray(q, float)); D = lambda q: R @ np.asarray(q, float); q = {k: np.asarray(v, float) for k, v in p.items()}; L = []; f = slim
    def side(w, t, up=0.): t = math.radians(t); return _V(w * math.cos(t), -w * math.sin(t), up)
    add = lambda *c, **k: L.append(_limb(W(c[0]), W(c[1]), c[2] * H, c[3] * H, c[4], **k)); T, G = float(p['tw']), float(p['htw']); up = _unit(q['chest'] - q['pel'])
    for s, ft in ((-1, q['lf']), (1, q['rf'])):
        h = q['pel'] + side(.055 * s, G); k = _mid(h, ft + _V(0, 0, .03), .25, .25, q['knee']); add(h, k, .072 * f, .052 * f, 2); add(k, ft + _V(0, 0, .03), .050 * f, .036 * f, 2); toe = ft + (_V(.015 * s, .075, 0) if ft[2] < .12 else _unit(ft - k) * .05); add(ft, toe, .036, .030, 4)
    add(q['pel'], q['pel'] + up * .05, .088 * f, .090 * f, 2, wide=D(side(1, G)), k=1.15); add(q['pel'] + up * .06, q['chest'] - up * .05, .086 * f, .100 * f, 1, wide=D(side(1, T)), k=1.22); sh = [q['chest'] + side(.120 * s, T) for s in (-1, 1)]; add(sh[0], sh[1], .060 * f, .060 * f, 1)
    for s, hd, S in ((-1, q['lh'], sh[0]), (1, q['rh'], sh[1])): e = _mid(S, hd, .165, .155, q['elbow'] + _V(.5 * s, 0, 0)); add(S, e, .050 * f, .042 * f, 1); add(e, hd, .038 * f, .030 * f, 1 if skirt else 0); add(hd, hd + _unit(hd - e) * .03, .034, .030, 0)
    add(q['chest'] + up * .03, q['head'] - up * .04, .038, .038, 0); hd, tilt = q['head'], _unit(q['head'] - q['chest']); add(hd - tilt * .01, hd + tilt * .015, .066, .068, 0); fw = _unit(_V(math.sin(math.radians(T * .4)), math.cos(math.radians(T * .4)), 0)); rt = np.cross(fw, tilt); rt = _unit(rt); fw2 = np.cross(tilt, rt)
    E = lambda c, u, v, w, s: L.append(_ell(W(c), D(u) * H, D(v) * H, D(w) * H, s))
    if hat == 'brim': E(hd + tilt * .030, rt * .112, fw2 * .122, tilt * .010, 3); E(hd + tilt * .045, rt * .074, fw2 * .080, tilt * .055, 3)
    elif hat == 'cap': E(hd + tilt * .022, rt * .074, fw2 * .077, tilt * .062, 3); E(hd + tilt * .030 + fw2 * .065, rt * .055, fw2 * .068, tilt * .009, 3)
    elif hat == 'knit': E(hd + tilt * .018, rt * .080, fw2 * .082, tilt * .075, 3); E(hd + tilt * .100, rt * .030, fw2 * .030, tilt * .030, 3)
    else: E(hd + tilt * .018 - fw2 * .012, rt * .074, fw2 * .074, tilt * .066, 5); E(hd + tilt * .03 - fw2 * .09, rt * .035, fw2 * .05, tilt * .035, 5)
    if long_hair: L.append(_limb(W(hd - fw2 * .05), W(hd - fw2 * .10 - tilt * .12), .050 * H, .030 * H, 5))
    if skirt: add(q['pel'] + up * .05, q['pel'] + np.asarray(skirt[0], float), .088, skirt[1], 1)
    if tool: L += tool([W(q['lh']), W(q['rh'])], W, D)
    return L


def run(u, lean=.06, arm=1.):
    """running: u = steps (1 = left and right)"""
    s, c = math.sin(2 * math.pi * u), math.cos(2 * math.pi * u); g = lambda s, c: (max(0., c) * .16 + .03); return dict(pel=(0, 0, .50 + .02 * abs(s)), chest=(0, lean, .80), head=(0, lean * 1.5, .93), tw=14 * s, lf=(-.05, .24 * s, g(s, c)), rf=(.05, -.24 * s, g(-s, -c)), lh=(-.17, lean - .20 * s * arm, .60 + .05 * s), rh=(.17, lean + .20 * s * arm, .60 - .05 * s))


READY = dict(pel=(0, -.05, .43), chest=(0, .12, .68), head=(0, .19, .79), lf=(-.14, 0, .03), rf=(.14, 0, .03), lh=(-.13, .20, .40), rh=(.13, .20, .40))
ARMSUP = dict(lh=(-.13, .02, 1.12), rh=(.13, .02, 1.12), elbow=(0, 0, 1))
def blend(a, b, k): a, b = {**REST, **a}, {**REST, **b}; return {q: tuple(np.asarray(a[q], float) * (1 - k) + np.asarray(b[q], float) * k) if not np.isscalar(a[q]) else a[q] * (1 - k) + b[q] * k for q in a}


def sea(seed=1): return np.random.default_rng(seed)
