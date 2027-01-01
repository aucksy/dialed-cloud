"""ads.broke3d: Blender draws the plate, the table, the gold and the watch.
blender -b --factory-startup -P ads/broke3d.py -- <dials> <out> <samples> <percent> [part/parts]     LOOK=pictures"""
import math, os, random, sys, time
import bpy
import numpy as np
from mathutils import Matrix, Vector, geometry
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import broke as A
argv = sys.argv[sys.argv.index('--') + 1:]; DIALS, OUT = map(os.path.abspath, argv[:2]); SPP, PCT = int(argv[2]), int(argv[3]); PART, PARTS = map(int, (argv[4] if len(argv) > 4 else '0/1').split('/'))
os.makedirs(OUT, exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; FPX = 3000.; T = A.T
src = open(os.path.join(HERE, 'watch_src.py'), encoding='utf-8').read(); cut = lambda a, b: src[src.index(a):src.index(b)]
exec(cut('# ---------- shapes ----------', '# ---------- the phone'))
inp = lambda m, k: m.node_tree.nodes['Principled BSDF'].inputs[k]
for o in list(bpy.data.objects):
    if o.name.split('.')[0] in ('coin', 'strap', 'thread'): bpy.data.objects.remove(o)
GOLD = (1., .70, .33)
for m, r in ((polish, .13), (satin, .26)): inp(m, 'Base Color').default_value = (*GOLD, 1); inp(m, 'Roughness').default_value = r


class Net:
    """a small help for nodes"""
    def __init__(s, m): s.N, s.L = m.node_tree.nodes, m.node_tree.links
    def __call__(s, kind, *ins, **kw):
        n = s.N.new('ShaderNode' + kind)
        for k, v in kw.items(): setattr(n, k, v)
        for i, v in enumerate(ins):
            if v is None: continue
            if hasattr(v, 'is_output'): s.L.new(v, n.inputs[i])
            else: n.inputs[i].default_value = v
        return n
    def math(s, op, *a): return s('Math', *a, operation=op).outputs[0]
    def to(s, a, n, k): s.L.new(a, n.inputs[k])


def picture(path, data=False): i = bpy.data.images.load(path, check_existing=True); i.colorspace_settings.name = 'Non-Color' if data else 'sRGB'; return i


# ---------- the glaze: white, two blue rings, a thin gold line that comes with the gold, and the facts ----------
M = os.path.join(HERE, 'maps'); D = np.load(os.path.join(M, 'plate.npz')); way = np.load(os.path.join(M, 'way.npy')).astype(np.float32); SEEDS = np.load(os.path.join(M, 'seeds.npy')); Q = {k: D[k].astype(np.float32) for k in ('z', 'bump', 'd', 'wide')}
glaze, N, Lk = new('glaze'); n = Net(glaze); p = N['Principled BSDF']; uv = n('UVMap').outputs[0]
tex = lambda im: n('TexImage', uv, image=im, extension='EXTEND', interpolation='Cubic')
ink = bpy.data.images.new('ink', 1440, 1440, alpha=False, float_buffer=False); ink.colorspace_settings.name = 'Non-Color'
run = n('Value'); run.outputs[0].default_value = -1; RUN = run.outputs[0]
c = n('Mix', data_type='RGBA'); INKT = tex(ink); n.to(INKT.outputs[0], c, 0); n.to(tex(picture(os.path.join(M, 'glaze.png'))).outputs[0], c, 6); c.inputs[7].default_value = (.0098, .0409, .1878, 1)
v = n('VectorMath', uv, (.5, .5, 0), operation='SUBTRACT').outputs[0]; r = n.math('MULTIPLY', n('VectorMath', v, operation='LENGTH').outputs['Value'], 480.); line = n.math('SUBTRACT', 1.5, n.math('ABSOLUTE', n.math('SUBTRACT', r, 229.5))); line = n('Clamp', line).outputs[0]
there = n('Clamp', n.math('MULTIPLY', n.math('SUBTRACT', RUN, n.math('ADD', tex(picture(os.path.join(M, 'way.png'), True)).outputs[0], .01)), 60.)).outputs[0]; g = n.math('MULTIPLY', line, there)
k = n('Mix', data_type='RGBA'); n.to(g, k, 0); n.to(c.outputs[2], k, 6); k.inputs[7].default_value = (*GOLD, 1); n.to(n('VectorMath', k.outputs[2], (.85, .85, .855), operation='MULTIPLY').outputs[0], p, 'Base Color'); n.to(g, p, 'Metallic'); p.inputs['Roughness'].default_value = .34; p.inputs['Coat Weight'].default_value = .9; p.inputs['Coat Roughness'].default_value = .09; p.inputs['Subsurface Weight'].default_value = .0
bn = n('TexNoise', uv); bn.inputs['Scale'].default_value = 9; bn.inputs['Detail'].default_value = 1; bu = n('Bump'); bu.inputs['Distance'].default_value = .010; bu.inputs['Strength'].default_value = .5; n.to(bn.outputs[0], bu, 'Height'); n.to(bu.outputs[0], p, 'Coat Normal')
bisque = principled('bisque', bump=(60, (1, 1, 1), .006, .9), Base_Color=(.80, .74, .65, 1), Roughness=.9)
gold = principled('honey', bump=(14, (1, 1, 1), .010, .35), Metallic=1., Roughness=.20, Base_Color=(1., .66, .27, 1))
U = 240.; BOTTOM = -11.                       # dots of the face for one unit; the table in dots under the middle of the plate


def at(q, x, y):
    """the value of a map at places (in dots of the face)"""
    m = len(q); i, j = np.clip((240 - y) * m / 480 - .5, 0, m - 1.001), np.clip((x + 240) * m / 480 - .5, 0, m - 1.001); a, b = i.astype(int), j.astype(int); u, v = i - a, j - b
    return q[a, b] * (1 - u) * (1 - v) + q[a + 1, b] * u * (1 - v) + q[a, b + 1] * (1 - u) * v + q[a + 1, b + 1] * u * v


def mesh(name, V, F, mats, which=None, uvs=None, sharp=40):
    me = bpy.data.meshes.new(name); me.from_pydata(np.asarray(V, float).tolist(), [], [tuple(map(int, f)) for f in F]); me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(sharp))
    for m in mats: me.materials.append(m)
    if which is not None: me.polygons.foreach_set('material_index', np.asarray(which, np.int32))
    if uvs is not None: q = np.zeros(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', q); me.uv_layers.new(name='uv').data.foreach_set('uv', np.asarray(uvs, np.float32)[q].ravel())
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o


rim = lambda R: -9 * np.clip((R - 228) / 9, 0, 1) ** 2
z3 = lambda z: (np.asarray(z) - BOTTOM) / U + .004
# the whole plate
rs = np.r_[np.linspace(4, 212, 40), np.linspace(214, 236, 23)]; aa = np.linspace(0, 2 * np.pi, 361)[:-1]; RR, AA = np.meshgrid(rs, aa, indexing='ij'); X, Y = (RR * np.cos(AA)).ravel(), (RR * np.sin(AA)).ravel(); Z = (13 * (RR / 231) ** 4 + rim(RR)).ravel(); m = 360
low = np.c_[233 * np.cos(aa[:360]), 233 * np.sin(aa[:360]), np.full(360, 13 - 11.)]; foot = np.c_[150 * np.cos(aa[:360]), 150 * np.sin(aa[:360]), np.full(360, BOTTOM + .2)]
V = np.r_[np.c_[X, Y, Z], [[0, 0, 0]], low, foot]; c0 = len(X); F = [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j)[::-1] for i in range(len(rs) - 1) for j in range(m)] + [(c0, j, (j + 1) % m) for j in range(m)] + [((len(rs) - 1) * m + j, (len(rs) - 1) * m + (j + 1) % m, c0 + 1 + (j + 1) % m, c0 + 1 + j)[::-1] for j in range(m)] + [(c0 + 1 + j, c0 + 1 + (j + 1) % m, c0 + 361 + (j + 1) % m, c0 + 361 + j)[::-1] for j in range(m)]
WHOLE = mesh('whole', np.c_[V[:, :2] / U, z3(V[:, 2])], F, [glaze], uvs=V[:, :2] / 480 + .5, sharp=60)


# the pieces
def inside(P, x, y):
    a, b = P, np.roll(P, -1, 0); o = np.zeros(len(x), bool)
    for (x0, y0), (x1, y1) in zip(a, b):
        if y0 != y1: o ^= ((y0 > y) != (y1 > y)) & (x < (x1 - x0) * (y - y0) / (y1 - y0) + x0)
    return o


PIECE = []; rnd = random.Random(11); jit = np.random.default_rng(4); BLOW = np.array((-14., 7.)) / U
for i in range(12):
    loop = D[f'{i}_0'].astype(float); n0 = len(loop)
    if ((np.roll(loop, -1, 0) - loop)[:, 1] * (np.roll(loop, -1, 0) + loop)[:, 0]).sum() < 0: loop = loop[::-1]      # counter-clockwise
    more = [D[f'{i}_{j}'].astype(float) for j in range(1, 5)]; x0, y0 = loop.min(0); x1, y1 = loop.max(0); gx, gy = np.meshgrid(np.arange(x0, x1, 5.), np.arange(y0, y1, 5.)); gr = np.c_[gx.ravel(), gy.ravel()] + jit.normal(0, .4, (gx.size, 2)); core = D[f'{i}_4'].astype(float)
    big = D[f'{i}_4n']; gr = gr[inside(core[:big[0]], *gr.T)] if len(big) else gr[:0]; P = np.concatenate([loop, *more, gr]); res = geometry.delaunay_2d_cdt([Vector(q) for q in P], [(j, (j + 1) % n0) for j in range(n0)], [], 0, 1e-4)
    vs, tri, org = np.array([tuple(q) for q in res[0]]), np.array([f for f in res[2] if len(f) == 3]), res[3]; cen = vs[tri].mean(1); tri = tri[inside(loop, *cen.T)]; a = vs[tri]; ccw = (a[:, 1, 0] - a[:, 0, 0]) * (a[:, 2, 1] - a[:, 0, 1]) - (a[:, 1, 1] - a[:, 0, 1]) * (a[:, 2, 0] - a[:, 0, 0]) > 0; tri = np.where(ccw[:, None], tri, tri[:, ::-1])
    where = {o: k for k, os_ in enumerate(org) for o in os_ if o < n0}; ring = np.array([where[j] for j in range(n0)]); R = np.hypot(*vs.T); e = np.clip(at(Q['d'], *vs.T) - at(Q['wide'], *vs.T), 0, 50); z = at(Q['z'], *vs.T) + rim(R) - .9 * np.exp(-e / 1.3); outer = R > 234.6; lip = np.zeros(len(vs), bool); lip[ring] = True; z[lip & ~outer] -= .45
    nv = len(vs); bot = np.c_[vs, np.maximum(z - 10.5, BOTTOM)]; V = [np.c_[vs, z], bot]; walls, rows = [ring], [.12, .35, .6, .85]
    nrm = np.roll(loop, -1, 0) - np.roll(loop, 1, 0); nrm = np.c_[nrm[:, 1], -nrm[:, 0]] / np.maximum(np.hypot(*nrm.T), 1e-6)[:, None]; off = 2 * nv; rough = ~outer[ring]
    for h in rows:
        q = vs[ring] - nrm * (jit.normal(0, .22, n0) + .5 * h)[:, None] * np.where(rough, 1, .0)[:, None]; zt, zb = z[ring], bot[ring, 2]; V.append(np.c_[q, zt + (zb - zt) * h]); walls.append(np.arange(off, off + n0)); off += n0
    walls.append(ring + nv); F = [tuple(t) for t in tri] + [tuple(t[::-1] + nv) for t in tri]; W = [0] * len(tri) + [0] * len(tri)
    for u, l in zip(walls, walls[1:]):
        for j in range(n0): q = (j + 1) % n0; F.append((u[j], l[j], l[q], u[q])); W.append(0 if outer[ring[j]] else 1)
    V = np.concatenate(V); cx, cy = loop.mean(0) / U; world = np.c_[V[:, :2] / U, z3(V[:, 2])]; cz = world[:, 2].mean(); local = world - (cx, cy, cz)
    o = mesh(f'piece{i}', local, F, [glaze, bisque], W, V[:, :2] / 480 + .5, 38)
    # where it lies when it is broken: away from the blow, turned a little, its outer rim on the table
    dx, dy = np.array((cx, cy)) - BLOW; r = math.hypot(dx, dy); small = i > 9; k = .175 if not small else .24; to = np.array((dx * k + rnd.uniform(-.018, .018), dy * k + rnd.uniform(-.018, .018))); yaw = math.radians((rnd.uniform(3, 8) if not small else rnd.uniform(14, 26)) * (-1) ** i)
    lean = Matrix.Rotation(math.radians(-3.2 if i not in (8, 9) else rnd.uniform(-1, 1)), 4, Vector((-dy / r, dx / r, 0))); rot = Matrix.Rotation(yaw, 4, 'Z') @ lean; lowz = (np.array(rot.to_3x3()) @ local.T)[2].min(); PIECE.append(dict(o=o, c=Vector((cx, cy, cz)), to=to, rest=-lowz + .003, rot=rot.to_quaternion(), r=r, spin=rnd.uniform(-1, 1)))
ORDER = [9, 8, 7, 0, 1, 2, 10, 3, 4, 5, 6, 11]
for k, i in enumerate(ORDER): PIECE[i]['go'] = T['home'] + .125 * k
CR = []
for k in range(20):
    a = rnd.uniform(0, 6.283); s = rnd.uniform(.004, .010); V = [(s * math.cos(u) * rnd.uniform(.5, 1.2), s * math.sin(u) * rnd.uniform(.5, 1.2), h * s * rnd.uniform(.6, 1)) for h in (0, .8) for u in (0, 1.3, 2.5, 3.8, 5.1)]; F = [(4, 3, 2, 1, 0), (5, 6, 7, 8, 9)] + [(j, (j + 1) % 5, 5 + (j + 1) % 5, 5 + j) for j in range(5)]
    o = mesh('crumb', V, F, [bisque if k % 3 else glaze], uvs=[(.5, .3)] * 10); w = rnd.random() ** .7; CR.append(dict(o=o, at=BLOW + np.array((math.cos(a), math.sin(a))) * w * .12, to=BLOW + np.array((math.cos(a), math.sin(a))) * (.12 + 1.15 * w), turn=rnd.uniform(-9, 9), up=rnd.uniform(.05, .25)))

# the gold: a skin over all seams; where it has not run yet it lies under the table
n_ = len(Q['d']); v = (np.arange(n_) + .5) * 480 / n_ - 240; GX, GY = np.meshgrid(v, -v); keep = (Q['d'] < Q['wide'] + .8) & (np.hypot(GX, GY) < 234.5); i, j = np.meshgrid(np.arange(n_ - 1), np.arange(n_ - 1), indexing='ij'); ok = keep[:-1, :-1] & keep[1:, :-1] & keep[:-1, 1:] & keep[1:, 1:]; F = np.stack([i * n_ + j, (i + 1) * n_ + j, (i + 1) * n_ + j + 1, i * n_ + j + 1], -1)[ok]; use = np.zeros(n_ * n_, bool); use[F.ravel()] = True; new_ = np.cumsum(use) - 1; GX, GY = GX.ravel()[use], GY.ravel()[use]
body = np.sqrt(np.clip(1 - (Q['d'] / Q['wide']) ** 2, 0, 1)).ravel()[use]; GZ = Q['z'].ravel()[use] + rim(np.hypot(GX, GY)) - 1.7 + 1.5 * body + Q['bump'].ravel()[use] * .95; idx = np.clip(((240 - GY) * len(way) / 480).astype(int), 0, len(way) - 1), np.clip(((GX + 240) * len(way) / 480).astype(int), 0, len(way) - 1); GW = at(way, GX, GY) * 298; GM = (Q['d'] / Q['wide']).ravel()[use]
SEAM = mesh('seam', np.c_[GX / U, GY / U, np.full(len(GX), -.1)], new_[F], [gold], sharp=180); SEAM.hide_render = True


def pour(t):
    u = A.front(t); SEAM.hide_render = u <= 0; RUN.default_value = u * 1.06 - .03 if u > 0 else -1
    if u <= 0: return
    s = np.clip((u * 318 - GW - 3.2 * GM ** 2) / 8, 0, 1); k = np.sqrt(1 - (1 - s) ** 2); z = BOTTOM - 3 + (GZ - BOTTOM + 3) * k + .5 * np.exp(-((s - .9) / .3) ** 2) * (s > 0) * (u < 1)
    SEAM.data.vertices.foreach_set('co', np.c_[GX / U, GY / U, z3(z)].astype(np.float32).ravel()); SEAM.data.update()


def brush(t):
    """the facts that are there, each one drawn from left to right like with a brush"""
    global said
    k = tuple(round(A.fact(i, t), 3) for i in range(8))
    if k == said: return
    said = k; o = np.zeros_like(INK); y, x = np.mgrid[719.5:-720.5:-1, -719.5:720.5] / 3
    for i, u in enumerate(k):
        if not u: continue
        cx, cy = SEEDS[i][:2]; near = (abs(x - cx - (4 if i == 6 else 0)) < 62) & (abs(y - cy) < 46); wipe = np.clip((A.ease(u) * 1.5 - (x - cx + 55) / 110) / .5, 0, 1) if u < 1 else 1.; o = np.maximum(o, INK * near * wipe)
    a = np.ones((1440, 1440, 4), np.float32); a[..., :3] = o[::-1, :, None]; q = os.path.join(OUT, '..', f'ink{PART}-{abs(hash(k))}.png'); new_i = bpy.data.images.new('inknow', 1440, 1440, alpha=False); new_i.colorspace_settings.name = 'Non-Color'; new_i.pixels.foreach_set(a.ravel()); new_i.filepath_raw = q; new_i.file_format = 'PNG'; new_i.save(); old = INKT.image; INKT.image = bpy.data.images.load(q, check_existing=False); INKT.image.colorspace_settings.name = 'Non-Color'; bpy.data.images.remove(new_i); bpy.data.images.remove(old)      # a new FILE NAME each time: Blender keeps the first state of a name


b_ = picture(os.path.join(DIALS, 'facts.png'), True); a = np.zeros(1440 * 1440 * 4, np.float32); b_.pixels.foreach_get(a); INK = a.reshape(1440, 1440, 4)[::-1, :, 0].copy(); said = None; brush(0)

# ---------- the table: washed linen ----------
g1 = np.linspace(-1, 1, 420); g1 = 9 * np.sign(g1) * np.abs(g1) ** 1.5; X, Y = np.meshgrid(g1, g1); R = np.hypot(X, Y); Z = np.zeros_like(X); fr = np.random.default_rng(21)
for x0, y0, ang, w, h in ((-1.9, 1.3, 58, .10, .055), (1.9, 1.9, -35, .13, .07), (2.0, -1.5, 40, .10, .05), (-1.7, -2.0, -28, .14, .075), (.6, 2.9, 8, .16, .08), (-.4, -2.9, -6, .15, .07), (-3.4, .2, 84, .2, .1), (3.3, .1, 96, .2, .1)):
    c_, s_ = math.cos(math.radians(ang)), math.sin(math.radians(ang)); al, ac = (X - x0) * c_ + (Y - y0) * s_, -(X - x0) * s_ + (Y - y0) * c_; ac = ac + .12 * np.sin(al * 1.7 + x0 * 3); Z += h * np.exp(-(ac / w) ** 2 / (1 + .25 * al ** 2)) * np.exp(-(al / 1.9) ** 2)
Z *= np.clip((R - 1.35) / .6, 0, 1) ** 2 * (3 - 2 * np.clip((R - 1.35) / .6, 0, 1)); q = len(g1); i, j = np.meshgrid(np.arange(q - 1), np.arange(q - 1), indexing='ij'); F = np.stack([i * q + j, i * q + j + 1, (i + 1) * q + j + 1, (i + 1) * q + j], -1).reshape(-1, 4)
linen, N, Lk = new('linen'); n = Net(linen); p = N['Principled BSDF']; co = n('TexCoord').outputs['Object']; wob = n('TexNoise', co); wob.inputs['Scale'].default_value = 3.5; wob.inputs['Detail'].default_value = 3
pos = n('VectorMath', co, n('VectorMath', n('VectorMath', wob.outputs[1], (.5, .5, .5), operation='SUBTRACT').outputs[0], (.035, .035, 0), operation='MULTIPLY').outputs[0], operation='ADD').outputs[0]; s = n('SeparateXYZ', pos); PX = math.pi / .0155
def thread_(a, along):
    """threads that run along one way: round, each with its own strength and its thick places"""
    wv = n.math('ABSOLUTE', n.math('SINE', n.math('MULTIPLY', a, PX))); mp = n('CombineXYZ'); n.to(n.math('MULTIPLY', n.math('FLOOR', n.math('MULTIPLY', a, PX / math.pi)), 7.31), mp, 0); n.to(n.math('MULTIPLY', along, 4.5), mp, 1); q = n('TexNoise', mp.outputs[0]); q.inputs['Scale'].default_value = 1.; q.inputs['Detail'].default_value = 2; return n.math('POWER', wv, .6), q.outputs[0]
ax, nx = thread_(s.outputs[0], s.outputs[1]); ay, ny = thread_(s.outputs[1], s.outputs[0]); over = n.math('SINE', n.math('MULTIPLY', s.outputs[0], PX)); over2 = n.math('SINE', n.math('MULTIPLY', s.outputs[1], PX)); ch = n.math('ADD', .5, n.math('MULTIPLY', .5, n.math('MULTIPLY', over, over2)))
hx, hy = n.math('MULTIPLY', ax, n.math('ADD', .45, ch)), n.math('MULTIPLY', ay, n.math('SUBTRACT', 1.45, ch)); h_ = n.math('MAXIMUM', n.math('MULTIPLY', hx, n.math('ADD', .55, nx)), n.math('MULTIPLY', hy, n.math('ADD', .55, ny)))
bu = n('Bump'); bu.inputs['Distance'].default_value = .0055; bu.inputs['Strength'].default_value = .55; n.to(h_, bu, 'Height'); n.to(bu.outputs[0], p, 'Normal')
tone = n('Clamp', n.math('ADD', n.math('MULTIPLY', h_, .45), n.math('ADD', n.math('MULTIPLY', nx, .32), n.math('MULTIPLY', ny, .32)))).outputs[0]; c = n('Mix', data_type='RGBA'); n.to(tone, c, 0); c.inputs[6].default_value, c.inputs[7].default_value = (.47, .40, .32, 1), (.86, .79, .69, 1); n.to(c.outputs[2], p, 'Base Color'); p.inputs['Roughness'].default_value = .92; p.inputs['Sheen Weight'].default_value = .15; p.inputs['Specular IOR Level'].default_value = .2
TABLE = mesh('table', np.c_[X.ravel(), Y.ravel(), Z.ravel()], F, [linen], sharp=180)

# ---------- the watch: the strap is closed, it stands on it ----------
leather = principled('leather', bump=(34, (1, 1, 1), .010, .45), Base_Color=(.155, .062, .026, 1), Roughness=.42, Sheen_Weight=.15, Coat_Weight=.15, Coat_Roughness=.3); cream = principled('cream', Base_Color=(.80, .68, .48, 1), Roughness=.6)
th = [math.radians(32 + 296 * k / 110) for k in range(111)]; path = [(1.74 * math.sin(a) * (1 + .03 * math.cos(a)), -.985 + .80 * math.cos(a)) for a in th]; mid = [min(k, 110 - k) for k in range(111)]; half = [.60 - .11 * min(1, k / 32) for k in mid]; thick = [.15 - .05 * min(1, k / 14) for k in mid]; STRAP = sweep('strap', path, half, thick, leather)
V, F, d, nxt = [], [], 0., .10
for k in range(len(path) - 1):
    (y0, z0), (y1, z1) = path[k], path[k + 1]; L = math.hypot(y1 - y0, z1 - z0); ty, tz = (y1 - y0) / L, (z1 - z0) / L; ny_, nz_ = -tz, ty
    if ny_ * y0 + nz_ * (z0 + .985) < 0: ny_, nz_ = -ny_, -nz_
    while nxt < d + L:
        u = nxt - d; y, z = y0 + ty * u, z0 + tz * u
        for x in (half[k] - .062, -half[k] + .062):
            o = len(V)
            for a in range(7):
                s = (a / 6 - .5) * .058; r = .0090 * math.sqrt(max(.05, 1 - (2 * abs(a / 6 - .5)) ** 4)); V += [(x + r * math.cos(j * math.pi / 4), y + ty * s + ny_ * (thick[k] / 2 + r * math.sin(j * math.pi / 4)), z + tz * s + nz_ * (thick[k] / 2 + r * math.sin(j * math.pi / 4))) for j in range(8)]
            F += [(o + a * 8 + j, o + a * 8 + (j + 1) % 8, o + a * 8 + 8 + (j + 1) % 8, o + a * 8 + 8 + j) for a in range(6) for j in range(8)]
        nxt += .086
    d += L
THREAD = obj('thread', V, F, cream, 60); STRAP.parent = THREAD.parent = WATCH
RING = bpy.data.objects.new('ring', None); sc.collection.objects.link(RING)
TOP = [o for o in bpy.data.objects if o.name.split('.')[0] in ('bezel', 'glass', 'edge', 'groove')]
for o in TOP: o.parent = RING; o.visible_shadow = o.name.split('.')[0] != 'glass'      # seen from below the glass would be a mirror and keep the sun out
lathe('lid', [(1e-4, -.092), (1.213, -.092)], satin).parent = WATCH; lathe('well', [(1e-4, -.088), (1.04, -.088)], black).parent = WATCH
LOW = [o for o in bpy.data.objects if o.parent == WATCH]
# the real dial: paint that the morning light falls on, and a little light of its own
N, Lk = dial.node_tree.nodes, dial.node_tree.links; n = Net(dial); gain = n('VectorMath', img.outputs[0], (1.05, 1.045, 1.035), operation='MULTIPLY').outputs[0]; df = n('BsdfDiffuse', gain); N.remove(em); e2 = n('Emission', gain, .16); ad = n('AddShader', df.outputs[0], e2.outputs[0]); tr_ = n('BsdfTransparent'); mix = n('MixShader', 0., tr_.outputs[0], ad.outputs[0]); SHOW = mix.inputs[0]; Lk.new(mix.outputs[0], N['Material Output'].inputs[0]); face_.parent = None; face_.visible_shadow = False

# ---------- morning light ----------
sc.world = bpy.data.worlds.new('w'); sc.world.use_nodes = True; N, Lk = sc.world.node_tree.nodes, sc.world.node_tree.links; n = Net(sc.world); bg = N['Background']; lp = n('LightPath'); s = n('SeparateXYZ', n('TexCoord').outputs['Generated']); ramp = n('ValToRGB', n.math('ADD', .5, n.math('MULTIPLY', .5, n.math('ADD', n.math('MULTIPLY', s.outputs[0], -.62), n.math('MULTIPLY', s.outputs[1], .62))))); E = ramp.color_ramp.elements
E[0].position, E[0].color = 0., (.16, .12, .09, 1); E[1].position, E[1].color = 1., (1.5, 1.42, 1.3, 1)
for pos_, c in ((.35, (.34, .28, .22, 1)), (.60, (.62, .58, .54, 1)), (.78, (1.1, 1.06, 1., 1))): E.new(pos_).color = c
mx = n('Mix', data_type='RGBA'); n.to(lp.outputs['Is Glossy Ray'], mx, 0); mx.inputs[6].default_value = (.60, .63, .68, 1); n.to(ramp.outputs[0], mx, 7); Lk.new(mx.outputs[2], bg.inputs[0]); bg.inputs[1].default_value = .62


def aim(o, a, to): o.matrix_world = Matrix.Translation(a) @ (Vector(a) - Vector(to)).to_track_quat('Z', 'Y').to_matrix().to_4x4()
SUN = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sc.collection.objects.link(SUN); DIR = Vector((-.74, .62, .78)).normalized(); aim(SUN, DIR * 10, (0, 0, 0)); SUN.data.energy = 3.15; SUN.data.color = (1., .91, .79); SUN.data.angle = math.radians(4.2)
WIN = bpy.data.objects.new('win', bpy.data.lights.new('win', 'AREA')); sc.collection.objects.link(WIN); WIN.data.shape = 'RECTANGLE'; WIN.data.size, WIN.data.size_y = 3.2, 3.2; aim(WIN, (-5.5, 5.5, 5.5), (0, 0, 0)); WIN.data.energy = 190; WIN.data.color = (1., .94, .86)
for ix in (0, 1):                             # the same window as the glaze and the gold see it: four soft panes
    for iy in (0, 1): d = bpy.data.lights.new('pane', 'AREA'); d.shape = 'RECTANGLE'; d.size, d.size_y = 1.16, 1.42; d.energy = 40; d.color = (1., .97, .92); o = bpy.data.objects.new('pane', d); sc.collection.objects.link(o); o.matrix_world = Matrix.Translation((-2.55 + 1.32 * ix, 3.65 + 1.58 * iy, 6.)); o.visible_diffuse = False
# the window and a branch before it: soft shadows on the cloth
shade = principled('shade', Base_Color=(.05, .05, .05, 1), Roughness=1.); up_ = Vector((0, 0, 1)); sx = up_.cross(DIR).normalized(); sy = DIR.cross(sx); far = DIR * 9.; GO = []
def board(x0, y0, x1, y1): o = obj('bar', [tuple(far + sx * x + sy * y) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], [(0, 1, 2, 3)], shade); GO.append(o)
for x in (-2.75, 2.55): board(x - .13, -9, x + .13, 9)
for y in (-2.5, 2.25): board(-9, y - .11, 9, y + .11)
V, F, lr = [], [], random.Random(8)
for bx, by, ba, bl in ((-3.6, 2.6, -35, 2.6), (-2.6, 3.6, -62, 2.4), (-4., .6, -8, 2.0)):
    for k in range(13):
        u = k / 12; px, py = bx + bl * u * math.cos(math.radians(ba)), by + bl * u * math.sin(math.radians(ba)); a = math.radians(ba + (48 if k % 2 else -48) + lr.uniform(-14, 14)); l, w = lr.uniform(.38, .6), lr.uniform(.10, .16); o = len(V); V += [(px + l * s_ * math.cos(a) - w * q_ * math.sin(a), py + l * s_ * math.sin(a) + w * q_ * math.cos(a)) for s_, q_ in ((0, 0), (.25, .8), (.55, 1), (.8, .6), (1, 0), (.8, -.6), (.55, -1), (.25, -.8))]; F.append(tuple(range(o, o + 8)))
LEAF = obj('leaf', [tuple(DIR * 11 + sx * x + sy * y) for x, y in V], F, shade); GO.append(LEAF)
for o in GO: o.visible_camera = o.visible_glossy = o.visible_diffuse = False

cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; C = cam.data; C.sensor_fit = 'HORIZONTAL'; C.sensor_width = 36; C.lens = 36 * FPX / A.W; C.dof.use_dof = True; C.dof.aperture_fstop = .95; C.clip_end = 200; C.clip_start = .05
r = sc.render; r.engine = 'CYCLES'; c = sc.cycles; c.samples = SPP; c.use_denoising = True; c.max_bounces = 7 if os.environ.get('FINE') else 5; c.transparent_max_bounces = 8; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 4; c.use_adaptive_sampling = True; c.adaptive_threshold = .02; r.use_persistent_data = True
r.resolution_x, r.resolution_y, r.resolution_percentage = A.W, A.H, PCT; sc.view_settings.view_transform = 'Khronos PBR Neutral'; sc.view_settings.exposure = float(os.environ.get('EXPO', 0)); r.image_settings.color_depth = '8'; r.image_settings.compression = 15
try: c.denoiser = 'OPENIMAGEDENOISE'
except Exception: pass
ALL = [q['o'] for q in PIECE] + [q['o'] for q in CR]


def scene(f):
    t = f / A.FPS; b = T['land']; tau, Rc, cy, cz = A.camera(f); up = Vector((0, -math.sin(math.radians(tau)), math.cos(math.radians(tau)))); dist = FPX / Rc; mid = Vector((0, 0, cz)); cam.matrix_world = Matrix.Translation(mid + up * dist) @ Matrix.Rotation(math.radians(tau), 4, 'X'); C.shift_y = (cy - A.H / 2) / A.W; C.dof.focus_distance = dist
    # the whole plate comes down
    WHOLE.hide_render = t >= b; u = A.clamp(t / b); h = 1.05 * (1 - u ** 1.9); WHOLE.matrix_world = Matrix.Translation((0, 0, h)) @ Matrix.Rotation(math.radians(9 * (1 - u) ** .9 + .0), 4, 'X') @ Matrix.Rotation(math.radians(-8 * (1 - u) ** .9), 4, 'Y')
    lift = A.soft((t - T['lift']) / .68) * (A.DIAL + .22 - .058) - .22 * A.ease((t - 14.23) / .2); g = t - b
    for q in PIECE:
        o = q['o']; o.hide_render = t < b or t > 13.40
        if o.hide_render: continue
        k = (1 - math.exp(-g / .13)) * (1 - .0) if g < 2 else 1.; k *= 1 - A.ease((g - .9) / .01) * 0; hop = .10 * (.5 + .5 * q['r']) * max(0., math.sin(math.pi * A.clamp(g / .34))) ; w = A.soft((t - q['go']) / .58); k *= 1 - w; hop += .07 * math.sin(math.pi * w) if 0 < w < 1 else 0
        rot = Matrix.Identity(4).to_quaternion().slerp(q['rot'], k).to_matrix().to_4x4() @ Matrix.Rotation(math.radians(7 * q['spin'] * math.sin(math.pi * A.clamp(g / .34))), 4, 'X'); o.matrix_world = Matrix.Translation(q['c'] + Vector((q['to'][0] * k, q['to'][1] * k, (q['rest'] - q['c'].z) * k + hop + lift))) @ rot
    for q in CR:
        o = q['o']; o.hide_render = t < b or t > T['home'] + 1.3
        if o.hide_render: continue
        k = 1 - math.exp(-g / .17); w = A.soft((t - T['home'] - .5) / .8); p = q['at'] + (q['to'] - q['at']) * k * (1 - w); z = .004 + q['up'] * max(0., 1 - (2 * g / .42 - 1) ** 2) * (g < .42); o.matrix_world = Matrix.Translation((*p, z)) @ Matrix.Rotation(q['turn'] * k, 4, 'Z') @ Matrix.Scale(max(.001, 1 - w), 4)
    pour(t); SEAM.location = (0, 0, lift); SEAM.hide_render = SEAM.hide_render or t > 13.40; brush(t)
    # the watch
    on = t > T['lift']; slide = A.ease(1 - (1 - A.clamp((t - 13.23) / .95)) ** 2.2); WATCH.matrix_world = Matrix.Translation((0, -8.5 * (1 - slide), A.DIAL))
    down = A.soft((t - 13.60) / .95); RING.matrix_world = Matrix.Translation(Vector((0, 0, A.DIAL)) + up * 9.6 * (1 - down))
    for o in LOW: o.hide_render = not on
    for o in TOP: o.hide_render = not on or down <= 0
    face_.hide_render = not on; SHOW.default_value = A.ease((t - T['lift'] - .02) / .34); face_.matrix_world = Matrix.Translation((0, 0, .058 + lift))
    LEAF.location = sx * (.05 * math.sin(t * .9)) + sy * (.04 * math.sin(t * .7 + 1))


F = [int(x) for x in os.environ['LOOK'].split(',')] if os.environ.get('LOOK') else list(range(A.N)); F = [f for i, f in enumerate(F) if i * PARTS // len(F) == PART]; pic = None
for f in F:
    p = os.path.join(OUT, f'{f:04d}.png'); d = os.path.join(DIALS, f'{f:04d}.png')
    if os.path.exists(p): continue
    t = time.time()
    if os.path.exists(d):
        old = pic; pic = bpy.data.images.load(d); img.image = pic
        if old: bpy.data.images.remove(old)
    scene(f); r.filepath = p; bpy.ops.render.render(write_still=True); print('##', f, round(time.time() - t, 1), flush=True)
