"""cloth3.py: thick, sewn, lit cloth for watch dials.   blender -b -P cloth3.py -- <face> <look> <folder> out.png pixels samples
Each thread is real height in the mesh, folds and seams push the cloth, loose wool lies on it as real hair. cloth3_faces.py has the faces.
Units as in wow.py: 480 wide, the middle is 0,0, y goes UP, z comes to the eye."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
exec(compile(open(os.path.join(HERE, 'wow.py'), encoding='utf8').read().split('# ---------- the faces')[0], 'wow.py', 'exec'), globals())
from math import sin, cos, pi, radians, hypot
STEP = .48 if px >= 850 else .75; HA, MA, SA = 304, 48, 216
rng = np.random.default_rng(7)
C3 = lambda h: np.array(hexc(h)[:3], np.float32) if isinstance(h, str) else np.asarray(h, np.float32)


# ---------- the loom: a tile that repeats without a seam ----------
def pnoise(H, W, sy, sx, seed):
    """soft noise that repeats, about -1..1; sy, sx = size of the spots in pixels"""
    g = np.random.default_rng(seed).standard_normal((H, W)); fy, fx = np.fft.fftfreq(H)[:, None], np.fft.rfftfreq(W)[None]; a = np.fft.irfft2(np.fft.rfft2(g) * np.exp(-2 * pi ** 2 * ((fy * sy) ** 2 + (fx * sx) ** 2)), (H, W)); return (a / (a.std() + 1e-9)).astype(np.float32)


def runs(T):
    """down the columns of T (which repeats): where each float starts and how long it is"""
    n = len(T); Q = np.concatenate([T, T, T]); s = np.zeros(Q.shape, np.int32); e = np.zeros(Q.shape, np.int32) + 3 * n
    for j in range(1, 3 * n): s[j] = np.where(Q[j] == Q[j - 1], s[j - 1], j)
    for j in range(3 * n - 2, -1, -1): e[j] = np.where(Q[j] == Q[j + 1], e[j + 1], j + 1)
    return (s[n:2 * n] - n), (e - s)[n:2 * n]


class Weave:
    """T[j, i] = the long thread i lies on top of the cross thread j. warp[i], weft[j] = number of a colour. p = size of a thread in dial units, q = pixels for one thread"""
    def __init__(w, T, warp, weft, cols, p=4., q=12, seed=1, twist=.12, slub=.12, mel=.18, thin=.10, wob=.10, gold=(), ply=.62, soft=0.):
        nj, ni = T.shape; H, W = nj * q, ni * q; w.p, w.size = p, (ni * p, nj * p); y, x = np.meshgrid((np.arange(H) + .5) / q, (np.arange(W) + .5) / q, indexing='ij'); x = x + wob * pnoise(H, W, q * 7, q * 2, seed); y = y + wob * pnoise(H, W, q * 2, q * 7, seed + 1)
        i, j = np.floor(x).astype(int), np.floor(y).astype(int); fx, fy = x - i, y - j; i %= ni; j %= nj; s0, l0 = runs(T); s1, l1 = [a.T for a in runs(~T.T)]; on = T[j, i]
        u = np.where(on, fx, fy) * 2 - 1; L = np.where(on, l0[j, i], l1[j, i]); v = np.where(on, j - s0[j, i] + fy, i - s1[j, i] + fx) / L; r = np.random.default_rng(seed); kw, kf = r.normal(0, 1, ni), r.normal(0, 1, nj); own = np.where(on, kw[i], kf[j])
        fat = 1 + thin * np.where(on, pnoise(H, W, q * 9, q * .5, seed + 2), pnoise(H, W, q * .5, q * 9, seed + 3)); e = np.abs(2 * v - 1); near = np.clip((e - 1) * L / 2 + .62, 0, .62) / .62; fat = np.clip(fat, .6, 1.3) * 1.06 * (1 - .42 * near ** 2); ac = np.sqrt(np.clip(1 - np.abs(u / fat) ** 2.3, 0, 1)); al = np.sqrt(np.clip(1 - near ** 2.2, 0, 1)); al = al * (1 - .16 * e ** 2); s = np.where(on, y, x); tw = np.sin(2 * pi * (s / ply + np.arcsin(np.clip(u, -1, 1)) / pi * .9)); fib = np.where(on, pnoise(H, W, q * .8, q * .07, seed + 4), pnoise(H, W, q * .07, q * .8, seed + 5))
        h = ac * (.22 + .78 * al) * (1 + .5 * thin * own); h = h + ac * al * (twist * .5 * tw + .05 * fib); Y = np.stack([C3(c) for c in cols]); warp, weft = np.asarray(warp), np.asarray(weft); k = np.where(on, warp[j, i] if warp.ndim > 1 else warp[i], weft[j, i] if weft.ndim > 1 else weft[j]); c = Y[k] * ((1 + slub * .6 * own + mel * fib + twist * tw) * (.50 + .50 * np.clip(h, 0, 1)) * (1 + slub * .5 * pnoise(H, W, q * 5, q * 5, seed + 6)))[..., None]
        if soft: f = lambda a: a * (1 - soft) + np.fft.irfft2(np.fft.rfft2(a) * np.exp(-2 * pi ** 2 * (q * .55) ** 2 * (np.fft.fftfreq(H)[:, None] ** 2 + np.fft.rfftfreq(W)[None] ** 2)), (H, W)) * soft; h = f(h); c = np.stack([f(c[..., n]) for n in range(3)], -1)
        w.h, w.c, w.metal = h.astype(np.float32), np.clip(c, 0, 1).astype(np.float32), np.isin(k, gold).astype(np.float32) if len(gold) else None

    def at(w, u, v):
        """height at u, v (dial units)"""
        H, W = w.h.shape; a, b = (u / w.size[0]) % 1 * W - .5, (v / w.size[1]) % 1 * H - .5; i, j = np.floor(a).astype(int), np.floor(b).astype(int); f, g = a - i, b - j; q = lambda y, x: w.h[y % H, x % W]; return q(j, i) * (1 - f) * (1 - g) + q(j, i + 1) * f * (1 - g) + q(j + 1, i) * (1 - f) * g + q(j + 1, i + 1) * f * g

    def tint(w, u, v): H, W = w.h.shape; return w.c[((v / w.size[1]) % 1 * H).astype(int) % H, ((u / w.size[0]) % 1 * W).astype(int) % W]


IJ = lambda nj, ni: np.meshgrid(np.arange(nj), np.arange(ni), indexing='ij')
def twill(nj, ni, over=2, under=2, s=1): j, i = IJ(nj, ni); return (i - s * j) % (over + under) < over
def plain(nj, ni): j, i = IJ(nj, ni); return (i + j) % 2 == 0


def image(n, a):
    a = a if a.ndim == 3 else np.repeat(a[..., None], 3, -1); H, W = a.shape[:2]; im = bpy.data.images.new(n, W, H, float_buffer=True, alpha=False); im.colorspace_settings.name = 'Non-Color'; b = np.ones((H, W, 4), np.float32); b[..., :3] = a; im.pixels.foreach_set(b.ravel()); im.pack(); return im


def woolmat(n, W, rough=.85, sheen=.35, tint=1., spec=.25, bumpk=.35, coat=0., an=0., metal_rough=.32, glow=0.):
    m = mat(n, '#808080', rough, 0., Sheen_Weight=sheen, Sheen_Roughness=.45, Specular_IOR_Level=spec, Coat_Weight=coat, Coat_Roughness=.25, Anisotropic=an); q = node(m, 'UVMap'); f = lambda a, k: node(m, 'TexImage', extension='REPEAT', interpolation='Cubic', image=image(n + k, a)); c, h = f(W.c * tint, 'c'), f(W.h, 'h'); [link(m, q.outputs[0], t.inputs[0]) for t in (c, h)]; link(m, c.outputs[0], psh(m).inputs['Base Color']); bump(m, h.outputs[0], .010, bumpk)
    if W.metal is not None: g = f(W.metal, 'g'); link(m, q.outputs[0], g.inputs[0]); link(m, g.outputs[0], psh(m).inputs['Metallic']); r_ = node(m, 'MapRange'); r_.inputs['To Min'].default_value, r_.inputs['To Max'].default_value = rough, metal_rough; link(m, g.outputs[0], r_.inputs[0]); link(m, r_.outputs[0], psh(m).inputs['Roughness'])
    if glow: link(m, c.outputs[0], psh(m).inputs['Emission Color']); psh(m).inputs['Emission Strength'].default_value = glow
    return m


# ---------- flat shapes: how far inside the edge (outside = below 0) ----------
def far(X, Y, P, close=True):
    """distance to a line of points, and True inside when it is closed"""
    P = np.asarray(P, float); d, ins = np.full(X.shape, 1e9), np.zeros(X.shape, bool)
    for (a, b), (c, e) in zip(P, np.roll(P, -1, 0)) if close else zip(P[:-1], P[1:]):
        ex, ey = c - a, e - b; t = np.clip(((X - a) * ex + (Y - b) * ey) / (ex * ex + ey * ey + 1e-12), 0, 1); d = np.minimum(d, (X - a - ex * t) ** 2 + (Y - b - ey * t) ** 2)
        if close: ins ^= ((b > Y) != (e > Y)) & (X < (c - a) * (Y - b) / (e - b + 1e-12) + a)
    return np.sqrt(d), ins


def poly(P): return lambda X, Y: (lambda d, i: np.where(i, d, -d))(*far(X, Y, P))
def disc(r, x=0, y=0): return lambda X, Y: r - np.hypot(X - x, Y - y)
def rbox(w, h, r, x=0, y=0): return lambda X, Y: -(lambda a, b: np.hypot(np.maximum(a, 0), np.maximum(b, 0)) + np.minimum(np.maximum(a, b), 0) - r)(np.abs(X - x) - w / 2 + r, np.abs(Y - y) - h / 2 + r)
def curve(P, n=14, close=False):
    """a smooth line through points (Catmull-Rom)"""
    P = np.asarray(P, float); Q = np.vstack([P[-1:], P, P[:2]]) if close else np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); out = []
    for k in range(len(Q) - 3):
        a, b, c, d = Q[k:k + 4]; t = np.linspace(0, 1, n, endpoint=False)[:, None]; out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    return np.vstack(out + ([] if close else [P[-1:]]))
def walk(P, step, start=0., end=0.):
    """points at equal steps along a line, with the direction"""
    P = np.asarray(P, float); l = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; s = np.arange(start, l[-1] - end + 1e-6, step); f = lambda s: np.stack([np.interp(s, l, P[:, k]) for k in range(P.shape[1])], 1); T = f(s + .6) - f(s - .6); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9; return f(s), T
def ring(r, n=240, x=0, y=0): b = np.linspace(0, 2 * pi, n, endpoint=False); return np.stack([x + r * np.sin(b), y + r * np.cos(b)], 1)
def rr(w, h, r, x=0, y=0, n=8): return [(x + sx * (w / 2 - r) + r * cos(b), y + sy * (h / 2 - r) + r * sin(b)) for sx, sy, a in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for b in np.radians(a + np.linspace(0, 90, n))]


# ---------- cloth ----------
class Cloth:
    """one piece of cloth. inside(X, Y) = its shape, z(X, Y) = how it lies, edge = (width, drop) of the rolled edge, uv(X, Y) = where the threads run, amp = height of a thread, pits = [(x, y, radius, depth)]"""
    def __init__(s, n, W, m, inside=None, z=0., edge=(3., 4.), amp=1.2, uv=None, turn=0., pits=(), box=None, step=None, shift=(0, 0)):
        e = step or STEP; inside = inside or disc(243); b = box or (-244, -244, 244, 244); xs, ys = np.arange(b[0], b[2] + e, e), np.arange(b[1], b[3] + e, e); X, Y = np.meshgrid(xs, ys); d = inside(X, Y).astype(float); s.o, s.e = (b[0], b[1]), e; g = np.gradient(d, e); near = np.abs(d) < .75 * e; l = np.hypot(*g) + 1e-6; X, Y = np.where(near, X - d * g[1] / l, X), np.where(near, Y - d * g[0] / l, Y); ok = d > -.75 * e; d = np.where(near & (d < .4 * e), 0, d).clip(0)
        Z = z(X, Y) if callable(z) else np.full(X.shape, float(z)); Z = Z + edge[1] * (np.sqrt(1 - (1 - np.minimum(d / edge[0], 1)) ** 2) - 1)
        for x, y, r_, k in pits:
            i0, i1, j0, j1 = [int(np.clip(v, 0, m_)) for v, m_ in ((((x - 3 * r_) - b[0]) / e, len(xs)), (((x + 3 * r_) - b[0]) / e + 2, len(xs)), (((y - 3 * r_) - b[1]) / e, len(ys)), (((y + 3 * r_) - b[1]) / e + 2, len(ys)))]; q = np.s_[j0:j1, i0:i1]; Z[q] -= k * np.exp(-((X[q] - x) ** 2 + (Y[q] - y) ** 2) / r_ ** 2)
        a = radians(turn); uv = uv or (lambda X, Y: (X * cos(a) + Y * sin(a) + shift[0], -X * sin(a) + Y * cos(a) + shift[1])); s.uv, s.W, s.Z, s.inside, s.m, s.amp = uv, W, Z, inside, m, amp; A, B = uv(X, Y); H_ = W.at(A, B) if W else 0; nj, ni = X.shape; idx = np.arange(nj * ni).reshape(nj, ni); k = ok[:-1, :-1] & ok[1:, :-1] & ok[:-1, 1:] & ok[1:, 1:]; F = np.stack([idx[:-1, :-1][k], idx[:-1, 1:][k], idx[1:, 1:][k], idx[1:, :-1][k]], 1); used = np.zeros(nj * ni, bool); used[F] = True; new = np.cumsum(used) - 1; V = np.stack([X, Y, Z + amp * H_], -1).reshape(-1, 3)[used]; F = new[F]
        s.ob = mesh(n, V, F, m, 0); me = s.ob.data
        if W: uvl = me.uv_layers.new(name='UVMap'); q = np.stack([A / W.size[0], B / W.size[1]], -1).reshape(-1, 2)[used].astype(np.float32); vi = np.zeros(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', vi); uvl.data.foreach_set('uv', q[vi].ravel())

    def at(s, x, y):
        """height of the cloth under the threads' tops"""
        a, b = (np.asarray(x) - s.o[0]) / s.e, (np.asarray(y) - s.o[1]) / s.e; H, W = s.Z.shape; i, j = np.clip(np.floor(a).astype(int), 0, W - 2), np.clip(np.floor(b).astype(int), 0, H - 2); f, g = np.clip(a - i, 0, 1), np.clip(b - j, 0, 1); Z = s.Z; return Z[j, i] * (1 - f) * (1 - g) + Z[j, i + 1] * f * (1 - g) + Z[j + 1, i] * (1 - f) * g + Z[j + 1, i + 1] * f * g


def fuzz(S, n, L=(4, 9), r=.09, way=None, spread=pi, lift=(.05, .5), curl=.25, color=None, k=1.25, seed=3, mat_=None, keep=None):
    """loose wool on a piece of cloth: real hair. way(x, y) = the angle in which it was brushed"""
    g = np.random.default_rng(seed); x, y = g.uniform(-240, 240, (2, n)); q = (S.inside(x, y) > .5) & (np.hypot(x, y) < 241)
    if keep: q &= keep(x, y)
    x, y = x[q], y[q]; n = len(x); K = 6; l = g.uniform(*L, n) / (K - 1); a = (way(x, y) if way else 0) + g.normal(0, spread, n) if spread < 3 else g.uniform(0, 7, n); up = g.uniform(*lift, n); P = np.zeros((n, K, 3), np.float32); c = g.normal(0, curl, n); u, v = S.uv(x, y); top = S.W.at(u, v) * S.amp; P[:, 0] = np.stack([x, y, S.at(x, y) + top * .8], 1); h = P[:, 0, 2].copy()
    for t in range(1, K): x = x + l * np.cos(a); y = y + l * np.sin(a); h = h + l * up * (1 - 1.5 * t / K); P[:, t] = np.stack([x, y, np.maximum(h, S.at(x, y) + S.amp * .7)], 1); a = a + c + g.normal(0, curl * .5, n)
    col_ = (S.W.tint(u, v) if color is None else np.tile(C3(color), (n, 1))) * k * g.uniform(.7, 1.3, (n, 1)); hc = bpy.data.hair_curves.new('fuzz'); hc.add_curves([K] * n); hc.points.foreach_set('position', (P * U).ravel()); A = hc.attributes.new('radius', 'FLOAT', 'POINT'); A.data.foreach_set('value', np.tile(np.linspace(1, .35, K), n).astype(np.float32) * r * U); A = hc.attributes.new('tone', 'FLOAT_COLOR', 'CURVE'); A.data.foreach_set('color', np.concatenate([col_, np.ones((n, 1))], 1).astype(np.float32).ravel())
    m = mat_ or mat('fuzz', '#808080', .7, 0., Sheen_Weight=.2, Specular_IOR_Level=.2); t = node(m, 'Attribute', attribute_name='tone'); link(m, t.outputs[0], psh(m).inputs['Base Color']); hc.materials.append(m); o = bpy.data.objects.new('fuzz', hc); col.objects.link(o); return o


# ---------- thread ----------
def yarnmat(n, c, rough=.55, sheen=.3, metal=0.): m = mat(n, c, rough, metal, Sheen_Weight=sheen, Specular_IOR_Level=.4); return m


def rope(P, r, m, lay=2.6, ply=2, seg=8, close=False):
    """a thread of two or three plies that turn round each other"""
    P, _ = walk(P, max(.35, r * .35)); n = len(P); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9; A = np.cross(T, (0, 0, 1.)); A /= np.linalg.norm(A, axis=1, keepdims=True) + 1e-9; B = np.cross(T, A); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    for k in range(ply): b = (l / (lay * r) * 1. + k / ply) * 2 * pi; tube('thread', P + r * .5 * (np.cos(b)[:, None] * A + np.sin(b)[:, None] * B), r * .62, m, seg)


def stitches(S, path, m, L=9., gap=4., r=1.3, up=1.1, start=2., z=None):
    """a row of stitches that lie on the cloth and go down into it"""
    P, T = walk(path, L + gap, start)
    for p, t in zip(P, T): s = np.linspace(-.5, .5, 9); q = p + np.outer(s * L, t[:2]); h = (S.at(q[:, 0], q[:, 1]) if z is None else z) + S.amp * .7; h = h + up * (1 - (np.abs(s) * 2) ** 4) - (r + .9) * (np.abs(s) * 2) ** 6; rope(np.column_stack([q, h]), r, m)
def pits(path, L=9., gap=4., start=2., r=3., k=1.6): P, T = walk(path, L + gap, start); return [(*(p + o * (L / 2 + gap / 2) * t), r, k) for p, t in zip(P, T) for o in (1,)]


def chainstitch(S, path, m, L=10., w=2.5, r=1.15):
    P, T = walk(path, L, 2)
    for p, t in zip(P, T):
        n = np.array([-t[1], t[0]]); a = np.linspace(-.12, 1.12, 13)
        for sd in (1, -1): b = np.sin(np.clip(a, 0, 1) * pi) ** .6 * w * sd; q = p + np.outer(a * L, t) + np.outer(b, n); h = S.at(q[:, 0], q[:, 1]) + S.amp * .6 + .6 + 1.2 * np.sin(np.clip(a, 0, 1) * pi) + np.where(a > .75, .9, 0); rope(np.column_stack([q, h]), r, m)


# ---------- metal, horn, pearl ----------
def slab(loops, z, th, bev, m, res=3):
    """a flat plate with a soft edge. The first line is the shape, the others are holes"""
    c = bpy.data.curves.new('slab', 'CURVE'); c.dimensions, c.fill_mode, c.extrude, c.bevel_depth, c.bevel_resolution, c.offset = '2D', 'BOTH', max(.001, (th / 2 - bev)) * U, bev * U, res, -bev * U
    for P in loops: P = np.asarray(P, float); s = c.splines.new('POLY'); s.points.add(len(P) - 1); s.points.foreach_set('co', np.column_stack([P * U, np.zeros(len(P)), np.ones(len(P))]).astype(np.float32).ravel()); s.use_cyclic_u = True
    o = bpy.data.objects.new('slab', c); o.location.z = (z + th / 2) * U; c.materials.append(m); col.objects.link(o); return o


def spin(P, a, x=0, y=0): b = radians(-a); P = np.asarray(P, float); return np.stack([P[:, 0] * cos(b) - P[:, 1] * sin(b) + x, P[:, 0] * sin(b) + P[:, 1] * cos(b) + y], 1)


def needle(a, prof, z, m, h=2.2, wall=1.4):
    """a hand with a ridge: prof = [(how far out, half width), ...]"""
    P = np.array(prof, float); n = len(P); hh = np.minimum(h, P[:, 1] * .75); V = np.concatenate([np.column_stack([-P[:, 1], P[:, 0], np.full(n, -wall)]), np.column_stack([-P[:, 1], P[:, 0], np.zeros(n)]), np.column_stack([0 * hh, P[:, 0], hh]), np.column_stack([P[:, 1], P[:, 0], np.zeros(n)]), np.column_stack([P[:, 1], P[:, 0], np.full(n, -wall)])]); V[:, :2] = spin(V[:, :2], a); V[:, 2] += z; i = np.arange(n - 1); return mesh('hand', V, np.concatenate([np.stack([k * n + i, (k + 1) * n + i, (k + 1) * n + i + 1, k * n + i + 1], 1) for k in range(4)])[:, ::-1], m, 12)


DAUPHINE = lambda L, w, t=24: [(-t, .4), (-t + 1, w * .45), (0, w), (L * .5, w * .55), (L - 1, .7), (L, .15)]
LANCE = lambda L, w, t=26: [(-t, w * .75), (0, w * .8), (L * .30, w), (L - 16, w * .82), (L - 1.2, .5), (L, .15)]
LEAF = lambda L, w, t=22: [(-t, 1.6), (6, 1.8)] + [(8 + (L - 8) * q, 1.5 + (w - 1.5) * sin(pi * min(1, q) ** .8) ** 1.3 * (1 - q * .15)) for q in np.linspace(.02, .985, 26)] + [(L, .15)]


def bars(m, r0, r1, w, z, h=3.4, skip=(), double=True, thread=None, S=None):
    """twelve cut bars. thread = they are sewn on"""
    for k in range(12):
        if k in skip: continue
        for off in ((-w * .8, w * .8) if k == 0 and double else (0,)):
            a = w * .5; V = []
            for (x, y, q) in ((-a, r0, 0), (a, r0, 0), (a, r1, 0), (-a, r1, 0), (-a, r0, h * .55), (a, r0, h * .55), (a, r1, h * .55), (-a, r1, h * .55), (0, r0 + a * .9, h), (0, r1 - a * .9, h)): X = spin([(x + off, y)], k * 30)[0]; V.append((*X, z + q))
            mesh('bar', V[:8], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m, 5); mesh('bar', V, [(4, 5, 8), (5, 6, 9), (6, 7, 9), (7, 4, 8), (5, 9, 8), (7, 8, 9)], m, 5)
            if thread:
                for y in (r0 + (r1 - r0) * .27, r1 - (r1 - r0) * .27):
                    for dy in (-1.1, 1.1): b = np.linspace(-1, 1, 15); q = spin(np.column_stack([off + b * (a + 2.2), np.full(15, y + dy)]), k * 30); rope(np.column_stack([q, z - 1.5 + (h + 2.6) * np.sqrt(np.clip(1 - b ** 4, 0, 1))]), .85, thread)


def rim(m, r=234., z=0., top=9.): lathe('rim', [(r - 1.5, z - 8), (r - 1.2, top - 2.2), (r, top), (r + 2, top + 1), (r + 5, top - .6), (r + 9, top - 5), (r + 9, -12)], m, 540)


def cap(m, z, r=6.): lathe('cap', [(0, z + 2.4), (r * .30, z + 2.4), (r * .34, z + 1.9), (r * .46, z + 1.9), (r * .50, z + 2.6), (r * .74, z + 2.6), (r, z + .6), (r, z - 10)], m, 64)


def date(x, y, z, frame, plate, ink, t='WED 17', w=62, h=24, size=14.5, r=5., font='outfit_600'):
    slab([rr(w, h, r, x, y), rr(w - 5, h - 5, r - 1.6, x, y)], z - 3, 6.4, .9, frame); slab([rr(w - 4, h - 4, r - 1.4, x, y)], z - 3, 3.4, .2, plate); text(t, x, y, z + 1.0, size, ink, font, .5, .22)


def button(x, y, z, r, m, thread, holes=4, turn=20, dish=.16, eye=.115, far_=.24, wrap=1.2, face=None, step=.32):
    a = np.radians(turn + np.arange(holes) * 360 / holes); H = [(x + far_ * r * sin(b), y + far_ * r * cos(b)) for b in a]
    def zz(X, Y):
        q = np.hypot(X - x, Y - y) / r; h = r * (dish * np.exp(-((q - .80) / .13) ** 2) + dish * .35 * np.exp(-(q / .6) ** 4)) + (face(X, Y) if face else 0)
        for hx, hy in H: h = h - 4.5 * np.clip((eye * r - np.hypot(X - hx, Y - hy)) / .5 + .5, 0, 1)
        return z + r * .20 + h
    s = Cloth('button', None, m, disc(r, x, y), zz, (r * .16, r * .30), 0, box=(x - r - 1, y - r - 1, x + r + 1, y + r + 1), step=step)
    for i in ((0, 2), (1, 3)) if holes == 4 else ((0, 1),):
        p, q = np.array(H[i[0]]), np.array(H[i[1]]); d = (q - p) / hypot(*(q - p)); n = np.array([-d[1], d[0]])
        for o in (-.9, 0, .9): t = np.linspace(0, 1, 13); c = p + np.outer(t, q - p) + o * n; rope(np.column_stack([c, z + r * .20 + r * dish * .35 - 1.8 + 3. * np.clip(np.sin(pi * t), 0, 1) ** .45 + (.6 if i[0] else 0)]), .75 * wrap, thread)
    return s


def horn(n, a='#2a1509', b='#8a5a2c', k=2.2, rough=.16):
    """horn or tortoise: brown clouds under a polish"""
    m = mat(n, a, rough, 0., Coat_Weight=.7, Coat_Roughness=.05); c, q, r = node(m, 'TexCoord'), node(m, 'TexNoise'), node(m, 'ValToRGB'); q.inputs['Scale'].default_value, q.inputs['Detail'].default_value, q.inputs['Distortion'].default_value = k, 4, 1.4; link(m, c.outputs['Object'], q.inputs['Vector']); link(m, q.outputs[0], r.inputs[0]); e = r.color_ramp.elements; e[0].position, e[1].position, e[0].color, e[1].color = .36, .68, hexc(a), hexc(b); link(m, r.outputs[0], psh(m).inputs['Base Color']); return m


def pearl(n, k=2.4):
    """mother of pearl: pale clouds of rose, green and blue"""
    m = mat(n, '#f1efe9', .16, 0., Coat_Weight=1., Coat_Roughness=.04, Specular_IOR_Level=.7); c, q, r = node(m, 'TexCoord'), node(m, 'TexNoise'), node(m, 'ValToRGB'); q.inputs['Scale'].default_value, q.inputs['Detail'].default_value, q.inputs['Distortion'].default_value = k, 3, 2.6; link(m, c.outputs['Object'], q.inputs['Vector']); link(m, q.outputs[0], r.inputs[0]); e = r.color_ramp.elements; e[0].position, e[1].position, e[0].color, e[1].color = .28, .74, hexc('#cfe6e2'), hexc('#ecd3e2')
    for p, h in ((.40, '#f7f4ec'), (.50, '#d9d3ee'), (.60, '#fbf3e4')): x = e.new(p); x.color = hexc(h)
    link(m, r.outputs[0], psh(m).inputs['Base Color']); return m


def leather(n, c='#8a5227', rough=.42): m = mat(n, c, rough, 0., Specular_IOR_Level=.45, Coat_Weight=.15, Coat_Roughness=.3); noise(m, 26, 5, (1, 1, 1), .012, .5); return m


def daylight(key=15., low=30, k=1., warm=(1, .955, .89), size=2.6, fill=.6):
    """low sun from the upper left over the cloth; long soft windows for the metal"""
    sky('#0b0b0d', '#c4c9d2', fill * k); lamp(316, low, (size, size), key * k * (4.4 / size) ** 2 * 1.45, warm, see='matt', dist=12); METAL.append(lamp(300, 87, (7, 7), 1.5 * k, warm, see='shine')); [METAL.append(lamp(a, 40, (4.6, 3), b * k, (1, .88, .72), see='shine')) for a, b in ((255, 1.7), (156, 1.9), (22, 1.5), (90, 1.2))]; lamp(120, 58, (8, 8), .8 * k, (.84, .91, 1), see='matt'); lamp(318, 43, (4.8, 4.4), 4.4 * k, warm, see='shine'); lamp(296, 27, (4.5, 2.6), 1.2 * k, warm, see='shine'); lamp(352, 52, (4.5, 2.2), 1.6 * k, see='shine'); lamp(325, 73, (4.4, 2.6), 1.8 * k, warm, see='shine'); lamp(330, 62, (6, .5), 11 * k, see='shine'); lamp(104, 38, (4.6, 2.4), 1.3 * k, (.86, .93, 1), see='shine'); lamp(205, 32, (6, 1.2), .9 * k, (1, .9, .78), see='shine')


EXP, METAL = 0., []      # METAL = lamps that only metal sees, so that silk and horn keep their depth
exec(compile(open(os.path.join(HERE, 'cloth3_faces.py'), encoding='utf8').read(), 'cloth3_faces.py', 'exec'), globals())
globals()[name](); print(f'## built {name} in {time.time() - t0:.0f}s', flush=True)
mc = bpy.data.collections.new('metal')
for o in list(col.objects):
    s = [m for m in getattr(o.data, 'materials', []) or [] if m]
    if s and s[0].use_nodes and 'Principled BSDF' in s[0].node_tree.nodes and psh(s[0]).inputs['Metallic'].default_value > .5: mc.objects.link(o)
for l in METAL: l.light_linking.receiver_collection = mc
o = lathe('black', [(240.4, 90), (350, 90)], mat('black', '#000000', 1., 0., Specular_IOR_Level=0.), 720); o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); col.objects.link(cam); sc.camera = cam; cam.data.type, cam.data.ortho_scale = 'ORTHO', 4.8; cam.matrix_world = Matrix.Translation((0, 0, 20)); r = sc.render; r.engine = 'CYCLES'; cy = sc.cycles; cy.device, cy.samples, cy.use_adaptive_sampling, cy.adaptive_threshold = 'CPU', spp, True, .012; cy.use_denoising, cy.denoiser = True, 'OPENIMAGEDENOISE'; cy.max_bounces, cy.diffuse_bounces, cy.glossy_bounces, cy.transmission_bounces = 6, 3, 4, 2; cy.caustics_reflective = cy.caustics_refractive = False; cy.sample_clamp_indirect = 6; sc.cycles_curves.shape = 'RIBBONS'
sc.view_settings.view_transform, sc.view_settings.exposure = 'Khronos PBR Neutral', EXP; im = r.image_settings; im.file_format, im.color_mode, im.color_depth = 'PNG', 'RGB', '8'; r.resolution_x = r.resolution_y = px; r.filepath = os.path.abspath(out); bpy.ops.render.render(write_still=True); print(f'## {out} {time.time() - t0:.0f}s', flush=True)
