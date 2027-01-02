"""info_w4kit.py: help for caravan, terraces, wind and lamps. The first half is plain numpy (also good for a quick look on the laptop), the second half needs the kit of info.py round it."""
import math
import numpy as np


def fog(n, seed, lo=2., hi=None, beta=2.2, sx=1., sy=1.):
    """soft noise n x n that repeats, middle 0, spread 1: waves from lo to hi over the field, beta = how soft; sx, sy above 1 = longer along that way"""
    g = np.random.default_rng(seed); f = np.fft.fft2(g.normal(size=(n, n))); k = np.fft.fftfreq(n) * n; r = np.hypot(k[None] * sx, k[:, None] * sy); a = np.where(r >= lo, np.maximum(r, 1e-6) ** (-beta / 2 - .5), 0.)
    if hi: a = a * np.exp(-(r / hi) ** 4)
    z = np.fft.ifft2(f * a).real; return (z - z.mean()) / z.std()


def net(n, span): v = np.linspace(-span / 2, span / 2, n); return np.meshgrid(v, v)
def look_up(Z, span, x, y):
    n = len(Z); u, v = [np.clip((np.asarray(q, float) / span + .5) * (n - 1), 0, n - 1.001) for q in (x, y)]; i, j = v.astype(int), u.astype(int); a, b = v - i, u - j; return (Z[i, j] * (1 - a) + Z[i + 1, j] * a) * (1 - b) + (Z[i, j + 1] * (1 - a) + Z[i + 1, j + 1] * a) * b


soft = lambda x, a=0., b=1.: (lambda q: q * q * (3 - 2 * q))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
rgb = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])
def ramp(v, stops): p = np.array([s[0] for s in stops]); c = np.array([rgb(s[1]) for s in stops]); return np.stack([np.interp(v, p, c[:, i]) for i in range(3)], -1)
def box(X, Y, w, h, r): qx, qy = np.abs(X) - w + r, np.abs(Y) - h + r; return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r      # distance from a box with round corners, below 0 = inside
def within(P, outlines):
    """which points lie inside these outlines (holes stay empty)"""
    k = np.zeros(len(P), bool); x, y = P[:, 0], P[:, 1]
    for o in outlines:
        a = np.array(o); b = np.roll(a, -1, 0)
        for (x0, y0), (x1, y1) in zip(a, b):
            if y0 != y1: k ^= ((y0 > y) != (y1 > y)) & (x < (x1 - x0) * (y - y0) / (y1 - y0) + x0)
    return k


def blur(A, s, px):
    """soft edges: s = how soft, px = size of one point"""
    f = [np.fft.fftfreq(k, px) for k in A.shape]; return np.fft.ifft2(np.fft.fft2(A) * np.exp(-2 * (np.pi * s) ** 2 * (f[0][:, None] ** 2 + f[1][None] ** 2))).real


# ---------- CARAVAN: the sand ----------
def sand(n=600, span=500.):
    """the heights, and how much each place is open sand (1) or the steep side (0)"""
    X, Y = net(n, span); th = np.arctan2(X - 35, Y - 35); big = fog(n, 3, 2, 9, 2.4); low = fog(n, 8, 3, 22, 2.)
    def dune(cx, cy, R, H, mid, wide, wob, run=85., steep=.64):
        t = np.arctan2(X - cx, Y - cy); s = np.hypot(X - cx, Y - cy) - R + wob * np.sin(2 * t + 2.2) + 1.5 * big; d = np.angle(np.exp(1j * (t - math.radians(mid)))); h = H * np.exp(-(d / wide) ** 2); up = h * np.exp(np.minimum(s, 0) / run); down = h - steep * s; f = 7.; down = f * np.log1p(np.exp(np.clip(down / f, -30, 30))); return np.where(s < 0, up, np.minimum(down, h)), (s > .6) & (steep * s < h + 3)
    a, sa = dune(30, 42, 222, 40, 222, 1.02, 9); b, sb = dune(190, 60, 408, 22, 297, .26, 5, 60.); Z = np.maximum(a, 0) + np.maximum(b, 0) * (~sa) + 3.2 * big * .6 + .8 * low; slip = soft((sa | sb).astype(float)); open_ = 1 - slip
    w = ((X + Y) * .7071 + 17 * fog(n, 21, 1, 4, 2.6) + 1.1 * fog(n, 5, 8, 20, 2.)) / 7.; p = w % 1.; r = np.where(p < .68, p / .68, (1 - p) / .32); r = r * r * (3 - 2 * r); amp = .46 * np.clip(.62 + .38 * fog(n, 31, 2, 8, 2.), .04, 1.3) * open_; return Z + amp * r + .10 * fog(n, 77, 60, None, .5), open_


# ---------- TERRACES: a hill of water ----------
STEP, CUT = 12., (0., 43., 84., 128., 174., 222.)
def hill(n=640, span=500.):
    """heights of the land, heights of the water, the warped distance from the middle pool, number of the ring"""
    X, Y = net(n, span); big = fog(n, 14, 2, 5, 2.6); mid = fog(n, 40, 3, 9, 2.8); d = box(X, Y + 7 * np.sin(X / 62 + .5), 189, 78, 70) + 3.2 * mid; k = soft(d, -4, 70); e = d + k * (15 * big + 4 * mid) + 7 * k * np.sin(3 * np.arctan2(X, Y) + .6); ring = np.zeros_like(e, int)
    for t in CUT: ring += e > t
    top = -STEP * ring; Z = top - 1.6; W = top.astype(float); shore = np.full_like(e, 99.)
    for i, t in enumerate(CUT): q = e - t; u = -STEP * i; b = (q > -10) & (q < 5.5); Z = np.where(b, np.interp(q, [-10, -6.6, -5, -1.8, -.6, 5.5], [u - 1.6, u + 2., u + 2.7, u + 2.7, u + 1.9, u - STEP - 1.6]), Z); W = np.where((q > -3) & (q < 30), u - STEP, W); shore = np.minimum(shore, np.minimum(np.abs(q + 10), np.abs(q - 5.5)))
    A, R = np.degrees(np.arctan2(X, Y)) % 360, np.hypot(X, Y)                            # small banks across: each ring falls into pools
    for i, deg in ((1, 40), (1, 150), (1, 208), (1, 326), (2, 64), (2, 172), (2, 236), (2, 302), (3, 128), (3, 190), (3, 344), (4, 20), (4, 212)):
        s = np.abs(np.angle(np.exp(1j * np.radians(A - deg - 5 * mid * .6))) * R) ; u = -STEP * i; b = (ring == i) & (s < 5.2); Z = np.where(b, np.maximum(Z, np.interp(s, [0, 2., 5.2], [u + 2.1, u + 1.9, u - 1.6])), Z)
    return Z + .22 * fog(n, 9, 40, None, .6), W, e, ring


def clouds(look, n=900):
    """the sky that lies in the water (span 620, so that it can slide)"""
    X, Y = net(n, 620); a = fog(n, 51, 2, 90, 2.5, 1.35, .8); b = fog(n, 52, 3, 160, 2.1, 1.3, .8); c = .74 * a + .38 * b; far = (X * .62 + Y * .78) / 310
    if look == 0: S = ramp(far + .12 * a, [(-1.1, '#7c8cc4'), (-.55, '#b59ccb'), (-.1, '#eeb0b8'), (.35, '#ffc6a2'), (.9, '#ffe3b4')]); hi, lo = '#ffe9d6', '#d98fa6'
    elif look == 1: S = ramp(far, [(-1.1, '#4f9fe0'), (.9, '#8ccaf3')]); hi, lo = '#ffffff', '#b9cde0'
    elif look == 2: S = ramp(far + .1 * a, [(-1.1, '#4d3f78'), (-.5, '#a04a72'), (0, '#ea6a45'), (.5, '#ffa040'), (1., '#ffd477')]); hi, lo = '#ffc98a', '#8d3f5e'
    else: S = ramp(far, [(-1.1, '#0b1230'), (.9, '#23366b')]); hi, lo = '#6f83b8', '#16214a'
    m = soft(c, .05, 1.25)[..., None] * (.80, .95, .8, .5)[look] * (1 - .72 * soft(-box(X, Y, 200, 90, 70), -20, 20))[..., None]; sh = soft(np.roll(c, (9, 7), (0, 1)) - c, -.35, .45)[..., None]; S = S * (1 - m) + m * (rgb(hi) * (1 - sh) + rgb(lo) * sh); sx, sy, sr = ((188, 62, 9), (170, 120, 10), (-178, 66, 11), (150, 128, 17))[look]; r = np.hypot(X - sx, Y - sy); g = np.exp(-(r / 42) ** 1.2)[..., None]; c0 = rgb(('#fff0c8', '#ffffff', '#ffe08a', '#dfe7ff')[look]); S = 1 - (1 - S) * (1 - (.75, .6, .8, .35)[look] * g * c0); S = S + (1.02 * c0 - S) * (1 - soft(r, sr - 1.5, sr + 1.5))[..., None]; return np.clip(S, 0, 1)


# ---------- from here on inside Blender ----------
def paint(name, A, data=False):
    """a picture out of numbers (rows from below): h x w x 3 or x 4, 0 .. 1"""
    h, w = A.shape[:2]; B = np.ones((h, w, 4), np.float32); B[..., :A.shape[2]] = A; i = bpy.data.images.new(name, w, h, alpha=True, float_buffer=bool(data))
    if data: i.colorspace_settings.name = 'Non-Color'
    i.pixels.foreach_set(B.ravel()); i.update(); i.pack(); return i


def lay(m, img, w, h=None, x=0., y=0., axes='xy'):
    """that picture flat over the field w x h round x,y of stuff m: gives the picture node and its map (slide it: q.inputs['Location'])"""
    h = h or w; c, q, i = node(m, 'TexCoord'), node(m, 'Mapping'), node(m, 'TexImage', extension='EXTEND', interpolation='Cubic'); q.inputs['Scale'].default_value, q.inputs['Location'].default_value = (1 / (w * U), 1 / (h * U), 1), (.5 - x / w, .5 - y / h, 0); i.image = img; s = c.outputs['Object']
    if axes != 'xy': a, b = node(m, 'SeparateXYZ'), node(m, 'CombineXYZ'); link(m, s, a.inputs[0]); [link(m, a.outputs['xyz'.index(k)], b.inputs[j]) for j, k in enumerate(axes)]; s = b.outputs[0]
    link(m, s, q.inputs[0]); link(m, q.outputs[0], i.inputs[0]); return i, q


def land(name, Z, span, m, keep=None, R=246.):
    """a field of heights as a body"""
    n = len(Z); X, Y = net(n, span); k = X * X + Y * Y < R * R; k = k if keep is None else k & keep; I = np.full((n, n), -1, np.int32); I[k] = np.arange(k.sum()); q = np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]], -1).reshape(-1, 4); q = q[(q >= 0).all(1)]; return mesh(name, np.stack([X[k], Y[k], Z[k]], -1), q, m, 0)


def put(p, x=0., y=0., z=0., a=0., pre=None, k=1., show=True):
    """the part p stands at x y z and looks toward a; pre = something done to it before"""
    M = Matrix.Translation(Vector((x, y, z)) * U) @ Matrix.Rotation(math.radians(-a), 4, 'Z') @ Matrix.Scale(max(k, 1e-3), 4)
    if pre is not None: M = M @ pre
    for o in of(p): o.matrix_world = M @ _first.setdefault(o.name, o.matrix_world.copy()); o.hide_render = not show


def swing(x, y, z, deg, axis='X'): v = Vector((x, y, z)) * U; return Matrix.Translation(v) @ Matrix.Rotation(math.radians(deg), 4, axis) @ Matrix.Translation(-v)


def veil(n, color, img=None, span=480., k=1., glow=True):
    """a stuff you can look through: the picture's first colour says how thick it is; fade(m, k)"""
    m = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; t.nodes.remove(t.nodes['Principled BSDF']); a, b, x, u = node(m, 'BsdfTransparent'), node(m, 'Emission' if glow else 'BsdfDiffuse'), node(m, 'MixShader'), node(m, 'Math', operation='MULTIPLY'); b.inputs[0].default_value = hexc(color) if isinstance(color, str) else (*color, 1); u.name = 'FADE'; u.inputs[1].default_value = k; u.inputs[0].default_value = 1.; q = None
    if img: i, q = lay(m, img, span); link(m, i.outputs[0], u.inputs[0])
    link(m, u.outputs[0], x.inputs[0]); link(m, a.outputs[0], x.inputs[1]); link(m, b.outputs[0], x.inputs[2]); link(m, x.outputs[0], next(o for o in t.nodes if o.bl_idname == 'ShaderNodeOutputMaterial').inputs[0]); return m, q


def fade(m, k): m.node_tree.nodes['FADE'].inputs[1].default_value = k
def no_shadow(*O):
    for o in O: o.visible_shadow = False


def bent(P, az, r, low=False):
    """words (outlines made round 0,0) laid along a circle; low = read from inside, for the lower half"""
    s = -1 if low else 1; return [[at(az + s * math.degrees(x / r), r + s * y)[:2] for x, y in o] for o in P]


def fact(s, t, x, y, z, m, size=27., sig=18., font='barlowsemicondensed_700', gap=3., h=.9, row=False, sx=1.):
    """a sign over its number, or (row) the sign before it"""
    G = glyphs(t, 0, 0, size, font); xs = [p[0] for o in G for p in o]; ys = [p[1] for o in G for p in o]; cx, cy, w, hh = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, max(xs) - min(xs), max(ys) - min(ys)
    if s is None: O = [[(px - cx, py - cy) for px, py in o] for o in G]
    elif row: q = (sig + gap + w) / 2; O = [[(px - cx + q - w / 2, py - cy) for px, py in o] for o in G] + [shift(p, -q + sig / 2, 0, 0, sig) for p in SIGNS[s]]
    else: q = (sig + gap + hh) / 2; O = [[(px - cx, py - cy - q + hh / 2) for px, py in o] for o in G] + [shift(p, 0, q - sig / 2, 0, sig) for p in SIGNS[s]]
    return O if m is None else plate('fact', [[(x + sx * a, y + b) for a, b in o] for o in O], z, h, m, .2, 2)


def blades(name, P, z, g, length, m, n=3, lean=.45, wide=.9):
    """grass: n small blades at each point"""
    k = len(P); a = g.uniform(0, 2 * np.pi, (k, n)); L = length * g.uniform(.6, 1.15, (k, n)); u = np.stack([np.cos(a), np.sin(a)], -1); s = np.stack([-np.sin(a), np.cos(a)], -1) * wide / 2; b = np.asarray(P)[:, None]; zz = np.broadcast_to(np.asarray(z, float).reshape(-1, 1), (k, n)); t = b + u * (L * lean)[..., None]; V = np.stack([np.concatenate([b - s, zz[..., None] - .5], -1), np.concatenate([b + s, zz[..., None] - .5], -1), np.concatenate([t + s * .15, (zz + L)[..., None]], -1)], 2).reshape(-1, 3); c = m if isinstance(m, (list, tuple)) else [m]; return mesh(name, V, np.arange(k * n * 3).reshape(-1, 3), c, 0, np.repeat(g.integers(0, len(c), k), n))


# ---------- LAMPS: x, y, the way its flame looks, sign, words, where the words stand from the lamp, size of the lamp, kind of leaf
LAMPS = [(-132, 119, 320, 'steps', '6,432', 12, -50, 1.34, 0), (-30, 184, 60, None, 'WED 17', 84, -6, 1.02, 1), (142, 122, 250, 'heart', '68', -6, -49, 1.16, 2), (-112, -98, 25, 'battery', '78%', 84, -4, 1.10, 1), (104, -124, 335, 'sun', '21°', -2, -49, 1.36, 0)]
