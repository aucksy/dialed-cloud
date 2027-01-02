"""ads.cat3d: Blender draws the fashion show: seven watches walk on their own straps.
blender -b --factory-startup -P ads/cat3d.py -- <dials> <out> <samples> <percent> [part/parts]     LOOK=seconds,seconds"""
import math, os, sys, time
import bpy
import numpy as np
from mathutils import Matrix, Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import cat as A, cloth as K, apart
argv = sys.argv[sys.argv.index('--') + 1:]; DIALS, OUT = map(os.path.abspath, argv[:2]); SPP, PCT = int(argv[2]), int(argv[3]); PART, PARTS = map(int, (argv[4] if len(argv) > 4 else '0/1').split('/'))
os.makedirs(OUT, exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
src = open(os.path.join(HERE, 'watch_src.py'), encoding='utf-8').read(); cut = lambda a, b: src[src.index(a):src.index(b)]
exec(cut('# ---------- shapes ----------', '# ---------- the phone'))
TAU = 2 * math.pi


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


def image(name, a):
    """an array (row 0 at the bottom) as a picture with true numbers"""
    h, w = a.shape[:2]; i = bpy.data.images.new(name, w, h, alpha=True, float_buffer=True); i.colorspace_settings.name = 'Non-Color'; i.alpha_mode = 'CHANNEL_PACKED'; i.pixels.foreach_set(a.astype(np.float32).ravel()); i.update(); i.pack(); return i


# ---------- the case: one and the same steel for all seven ----------
for o in list(bpy.data.objects):
    if o.name.split('.')[0] in ('coin', 'strap', 'thread', 'lug'): bpy.data.objects.remove(o)
STEEL = (.80, .795, .785)
def setp(m, **kw):
    for k, v in kw.items(): m.node_tree.nodes['Principled BSDF'].inputs[k.replace('_', ' ')].default_value = v
setp(polish, Base_Color=(*STEEL, 1), Roughness=.085); setp(black, Base_Color=(.004, .004, .004, 1), Roughness=.35, Specular_IOR_Level=.2)
N, Lk = satin.node_tree.nodes, satin.node_tree.links; setp(satin, Base_Color=(.70, .695, .685, 1), Roughness=.27)
for k in N:
    if k.type == 'BUMP': k.inputs['Strength'].default_value = .22
brushed = principled('brushed', Metallic=1., Roughness=.30, Base_Color=(.74, .735, .725, 1)); n = Net(brushed); co = n('TexCoord').outputs['Object']; r = n('VectorMath', co, operation='LENGTH').outputs['Value']; q = n('CombineXYZ', n.math('MULTIPLY', r, 90.)); no = n('TexNoise', q.outputs[0]); no.inputs['Detail'].default_value = 3; bu = n('Bump'); bu.inputs['Strength'].default_value = .18; bu.inputs['Distance'].default_value = .004; n.to(no.outputs[0], bu, 'Height'); n.to(bu.outputs[0], n.N['Principled BSDF'], 'Normal')
lathe('back', rounded([(1.08, -.380), (1.00, -.402), (.90, -.402), (.885, -.392), (.868, -.402), (.50, -.408), (.485, -.398), (.47, -.404)], .006), brushed).parent = WATCH
lathe('sensor', [(.475, -.402), (.3, -.409), (.1, -.412), (1e-4, -.412)], principled('sensor', Base_Color=(.008, .008, .010, 1), Roughness=.06)).parent = WATCH
for s in (1, -1):
    for x in (.594, -.594):
        b = [i / 20 for i in range(21)]; sweep('lug', [(s * (.80 + .47 * t), -.150 - .03 * t - .22 * t ** 2.2) for t in b], [.092 - .026 * t * t for t in b], [.20 - .09 * t for t in b], polish, x, .42).parent = WATCH
CASE = [(o.data, o.matrix_world.copy(), o.name.split('.')[0]) for o in bpy.data.objects if o.parent == WATCH]; DIALMESH = face_.data
for o in list(bpy.data.objects): bpy.data.objects.remove(o)


class Case:
    """one case with its own dial"""
    def __init__(s, k):
        s.hub = bpy.data.objects.new(f'hub{k}', None); sc.collection.objects.link(s.hub); s.hub.rotation_mode = 'QUATERNION'; s.all = []
        for me, mw, name in CASE: o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); o.parent = s.hub; o.matrix_local = mw; o.visible_shadow = name != 'glass'; s.all.append(o)
        m, N, Lk = new(f'dial{k}'); N.remove(N['Principled BSDF']); n = Net(m); s.img = n('TexImage', interpolation='Cubic', extension='EXTEND'); g = s.img.outputs[0]; df = n('BsdfDiffuse', n('VectorMath', g, (.68,) * 3, operation='MULTIPLY').outputs[0]); e = n('Emission', g, .68); Lk.new(n('AddShader', df.outputs[0], e.outputs[0]).outputs[0], N['Material Output'].inputs[0])      # paint with the light of the room, and a little light of its own
        me = DIALMESH.copy(); me.materials.clear(); me.materials.append(m); o = bpy.data.objects.new('dial', me); sc.collection.objects.link(o); o.parent = s.hub; o.location = (0, 0, .004); s.all.append(o)
    def show(s, on):
        for o in s.all: o.hide_render = not on


CASES = [Case(k) for k in range(7)]


# ---------- the straps ----------
def leather(name, h, grain=.5, rough=.48): return principled(name, bump=(34, (1, 1, 1), .006, grain), Base_Color=(*K.lin(h), 1), Roughness=rough, Coat_Weight=.12, Coat_Roughness=.35, Sheen_Weight=.10)
# lining, thread, height of the cloth's own shape, and how the cloth takes the light
LOOKS = dict(Camel=('#b98a57', '#f3e3c3', .012, dict(Roughness=.95, Sheen_Weight=.30, Sheen_Roughness=.45, Sheen_Tint=(1., .86, .66, 1), Specular_IOR_Level=.15)),
             Silk=('#0a5a40', '#1f9870', .10, dict(Roughness=.27, Metallic=.60, Anisotropic=.55, Sheen_Weight=.12, Sheen_Roughness=.3, Sheen_Tint=(.5, 1., .8, 1), Specular_IOR_Level=.6)),
             Tartan=('#4a2145', '#e6b75a', .016, dict(Roughness=.90, Sheen_Weight=.35, Sheen_Roughness=.5, Sheen_Tint=(.9, .8, 1., 1), Specular_IOR_Level=.2)),
             Linen=('#d8c4a0', '#2848a8', .016, dict(Roughness=.88, Sheen_Weight=.10, Specular_IOR_Level=.2)),
             Denim=('#9a5527', '#e08a4c', .014, dict(Roughness=.86, Sheen_Weight=.12, Specular_IOR_Level=.2)),
             Corduroy=('#6a2a14', '#f0a860', .010, dict(Roughness=.88, Sheen_Weight=.55, Sheen_Roughness=.35, Sheen_Tint=(1., .66, .42, 1), Specular_IOR_Level=.12)),
             Flannel=('#701f2c', '#d8283c', .010, dict(Roughness=.95, Sheen_Weight=.40, Sheen_Roughness=.5, Sheen_Tint=(.95, .95, 1., 1), Specular_IOR_Level=.15)))
LINING = {k: leather(f'lining {k}', v[0]) for k, v in LOOKS.items()}; THREADS = {k: principled(f'thread {k}', Base_Color=(*K.lin(v[1]), 1), Roughness=.55, Sheen_Weight=.3) for k, v in LOOKS.items()}; HOLE = principled('hole', Base_Color=(.010, .008, .007, 1), Roughness=.8); RAW, CL = {}, {}


def cloth(name, k):
    """the cloth, k times coarser"""
    if (name, k) in CL: return CL[name, k]
    if name not in RAW: RAW[name] = K.CLOTH[name]()
    _, _, deep, kw = LOOKS[name]; m = principled(f'cloth {name} {k}', **kw); n = Net(m); p = n.N['Principled BSDF']; t = n('TexImage', n('UVMap').outputs[0], image=image(f'{name}{k}', K.small(RAW[name], k)), extension='EXTEND', interpolation='Linear'); n.to(t.outputs[0], p, 'Base Color'); bu = n('Bump'); bu.inputs['Distance'].default_value = deep; bu.inputs['Strength'].default_value = .9; n.to(t.outputs[1], bu, 'Height'); n.to(bu.outputs[0], p, 'Normal')
    if name == 'Silk': tg = n('Tangent', direction_type='UV_MAP'); n.to(tg.outputs[0], p, 'Tangent')
    CL[name, k] = m; return m


def quads(n, m): i, j = np.meshgrid(np.arange(n - 1), np.arange(m), indexing='ij'); return np.stack([i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j], -1).reshape(-1, 4)


def mesh(name, V0, V1, F, mats, which=None, uv=None, caps=(), sharp=60):
    """a shape that goes from V0 to V1 while the lens is open"""
    nv, nf = len(V0), len(F); me = bpy.data.meshes.new(name); loops = np.concatenate([np.asarray(F, np.int32).ravel()] + [np.asarray(c, np.int32) for c in caps]); size = np.r_[np.full(nf, F.shape[1]), [len(c) for c in caps]].astype(np.int32); start = np.r_[0, np.cumsum(size)[:-1]].astype(np.int32)
    me.vertices.add(nv); me.vertices.foreach_set('co', np.asarray(V0, np.float32).ravel()); me.loops.add(len(loops)); me.loops.foreach_set('vertex_index', loops); me.polygons.add(len(size)); me.polygons.foreach_set('loop_start', start); me.polygons.foreach_set('loop_total', size)
    for m in mats: me.materials.append(m)
    if which is not None: me.polygons.foreach_set('material_index', np.r_[which, np.zeros(len(caps))].astype(np.int32))
    if uv is not None: me.uv_layers.new(name='uv').data.foreach_set('uv', np.asarray(uv, np.float32)[loops].ravel())
    me.update(calc_edges=True); me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(sharp)); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    if V1 is not None and np.abs(V1 - V0).max() > 2e-4:
        o.shape_key_add(name='a'); k = o.shape_key_add(name='b'); k.data.foreach_set('co', np.asarray(V1, np.float32).ravel()); k.slider_max = 1
        for f, v in ((0, 0.), (2, 1.)): k.value = v; k.keyframe_insert('value', frame=f)
        linear(me.shape_keys)
    TEMP.append(o); return o


def linear(x):
    a = x.animation_data.action
    for c in (a.fcurves if hasattr(a, 'fcurves') and len(a.fcurves) else [c for l in a.layers for s_ in l.strips for b in s_.channelbags for c in b.fcurves]):
        for k in c.keyframe_points: k.interpolation = 'LINEAR'


TEMP = []; TH = A.THICK; RE = TH * .44
def section(x0, bulge, name, up=TH / 2, low=TH / 2):
    """the cut through a strap at each place: x0 (n) half width, bulge (n) -> across (n, m), height (n, m), is it lining (m), how far round (n, m)"""
    fine = name == 'Corduroy'; q = np.linspace(1, -1, 150 if fine else 25); a = np.radians(np.linspace(90, 270, 13))[1:-1]; x0 = x0[:, None]; w = np.maximum(x0 - RE, x0 * .3); re = x0 - w
    top = w * q; e = np.clip(np.abs(top) / np.maximum(x0 - .078, .02), 0, 1); h = up + bulge[:, None] * (1 - e ** 3) + .006 * np.exp(-((np.abs(top) - x0 + .030) / .018) ** 2)
    if fine: r = np.abs((top / K.RIB + .5) % 1 - .5) * 2; h = h + .030 * (np.sqrt(np.clip(1 - r ** 2, 0, 1)) - .6) * np.clip((x0 - np.abs(top)) / .05, 0, 1)
    mid, half_ = (up - low) / 2, (up + low) / 2; left = -w + re * np.cos(a), mid + half_ * np.sin(a); bot = w * np.linspace(-1, 1, 15), np.full((1, 15), -low); rightx = w + re * np.cos(a + math.pi), mid + half_ * np.sin(a + math.pi)
    full = lambda p: np.broadcast_to(p, (len(x0), np.shape(p)[-1])); X = np.hstack([full(top), full(left[0]), full(bot[0]), full(rightx[0])]); Y = np.hstack([full(h), full(left[1]), full(bot[1]), full(rightx[1])]); n1, n2 = len(q), len(a); lining = np.zeros(X.shape[1], bool); lining[n1 + n2:n1 + n2 + 14] = True
    arc = np.linspace(0, 1, n2 + 1)[1:] * RE * 2.2; UU = np.hstack([full(top), -w - arc[:n2], full(-w * 1.0) - .1 + 0 * bot[0], w + arc[:n2][::-1]]); return X, Y, lining, UU




def along(fr, s):
    """points, directions along, across and out at the places s"""
    Q, D, X, s0, sg = fr; g = lambda Z: np.stack([np.interp(s, s0, Z[:, j]) for j in range(3)], 1); q, d, x = g(Q), g(D), g(X); d /= np.linalg.norm(d, axis=1)[:, None]; n = np.cross(d, x) * sg; n /= np.linalg.norm(n, axis=1)[:, None]; return q, d, x, n


def capsules(fr, s, x, h, side, long_, r):
    """stitches: small round threads lying on the strap"""
    t = np.linspace(-1, 1, 6); rr = r * np.sqrt(np.clip(1 - np.abs(t) ** 3, .06, 1)); a = np.arange(6) * TAU / 6; o = []
    for k in range(6): q, d, xx, n = along(fr, s + t[k] * long_ / 2); o.append(q[:, None] + xx[:, None] * (x[:, None] + rr[k] * np.cos(a))[..., None] + n[:, None] * ((side * (h - (1 - math.sqrt(max(0., 1 - t[k] ** 2 * .9))) * r * .9))[:, None] + rr[k] * np.sin(a))[..., None])
    return np.stack(o, 1).reshape(-1, 3)


def strap(w, t0, t1, mip):
    name = w.look((t0 + t1) / 2); f0, f1 = w.frame(t0), w.frame(t1); LG = [apart.legs(w, t0, f0), apart.legs(w, t1, f1)]; bulge_ = dict(Silk=.050, Camel=.045, Corduroy=.03).get(name, .038)
    for i in (0, 1):
        L = A.LENGTH[i]; s0 = np.linspace(0, L, A.ROWS[i]); sg = (1, -1)[i]; FR = [(*q[i], s0, sg) for q in LG]; end = L if i == 0 else L - .17; s = np.r_[np.linspace(0, end - .32, A.ROWS[i]), end - .32 * (1 - np.linspace(0, 1, 26)[1:]) ** 1.6] if i == 0 else np.linspace(0, end, A.ROWS[i])
        hw = A.half(i, s); p = L - A.LEGLEN[i]; fade = np.clip(s / .25, 0, 1) * (1 - K.smooth(s, L * .30, L * .62)); X, Y, lining, UU = section(hw, bulge_ * fade, name); V = []
        for fr in FR: q, d, x, n = along(fr, s); V.append((q[:, None] + x[:, None] * X[..., None] + n[:, None] * Y[..., None]).reshape(-1, 3))
        m = X.shape[1]; F = quads(len(s), m); which = np.tile(lining, len(s) - 1); uv = np.stack([UU / K.WIDE + .5, np.broadcast_to((s[:, None] + (.0 if i else .31)) / K.LONG, UU.shape)], -1).reshape(-1, 2); F = F[:, ::-1] if i == 0 else F
        mesh('strap', *V, F, [cloth(name, mip), LINING[name]], which, uv, [range(m), range((len(s) - 1) * m, len(s) * m)])
        # the seam on both sides, above and below
        st = np.arange(.16, end - (.16 if i == 0 else .22), .098); hx = A.half(i, st) - .060; ok = hx > .10; st, hx = st[ok], hx[ok]; S4, X4, H4, side = np.tile(st, 4), np.r_[hx, -hx, hx, -hx], np.full(4 * len(st), TH / 2 + .004), np.r_[np.ones(2 * len(st)), -np.ones(2 * len(st))]
        V = [capsules(fr, S4, X4, H4, side[:], .066, .0108) for fr in FR]; n_ = len(S4); base = quads(6, 6); F = (base[None] + np.arange(n_)[:, None, None] * 36).reshape(-1, 4); mesh('thread', *V, F, [THREADS[name]])
        if i == 0:                                          # the holes
            V = []; hs = L - .72 - .17 * np.arange(5); a = np.arange(20) * TAU / 20
            for fr in FR: q, d, x, n = along(fr, hs); V.append(np.concatenate([q[:, None] + x[:, None] * (.030 * np.cos(a))[None, :, None] + d[:, None] * (.040 * np.sin(a))[None, :, None] + n[:, None] * sd * (TH / 2 + .0035) for sd in (1, -1)]).reshape(-1, 3))
            mesh('hole', *V, np.arange(10 * 20).reshape(10, 20), [HOLE])
        else:                                               # the loop and the buckle
            ss = L - .50 + np.array([0, .008, .03, .10, .122, .13]); g = np.array([-.014, -.004, 0, 0, -.004, -.014]); X, Y, lining, UU = section(A.half(1, ss) + .036 + g, np.zeros(6), 'x'); k = 1 + (.034 + g[:, None]) / (TH / 2); V = []
            for fr in FR: q, d, x, n = along(fr, ss); V.append((q[:, None] + x[:, None] * X[..., None] + n[:, None] * (Y * k)[..., None]).reshape(-1, 3))
            m = X.shape[1]; mesh('loop', *V, quads(6, m), [LINING[name]], None, None, [range(m), range(5 * m, 6 * m)]); V = []
            for fr in FR: q, d, x, n = along(fr, np.array([L - .10])); V.append(BUCKLE[0] @ np.stack([x[0], d[0], n[0]]) + q[0])
            mesh('buckle', *V, BUCKLE[1], [polish], sharp=50)


def buckle():
    """a steel frame with a tongue: x across, y along (0 = .10 before the end), z out"""
    hw = float(A.half(1, np.array([A.LENGTH[1] - .2]))[0]); V, F = [], []
    def tube(P, r, flat=1., closed=True):
        P = np.array(P, float); n = len(P); T = np.roll(P, -1, 0) - np.roll(P, 1, 0) if closed else np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; side = np.cross(T, (0, 0, 1.)); side /= np.linalg.norm(side, axis=1)[:, None]; up = np.cross(side, T); a = np.arange(14) * TAU / 14; o = sum(len(v) for v in V); V.append((P[:, None] + side[:, None] * (np.cos(a) * np.broadcast_to(r, n)[:, None])[..., None] + up[:, None] * (np.sin(a) * np.broadcast_to(r, n)[:, None] * flat)[..., None]).reshape(-1, 3)); f = quads(n + 1, 14) % (n * 14) if closed else quads(n, 14); F.append(f + o)
    x0, y0, y1, r = hw + .085, -.13, .10, .09; P = [(cx + r * math.cos(a), cy + r * math.sin(a), 0) for cx, cy, b in ((x0 - r, y1 - r, 0), (-(x0 - r), y1 - r, 90), (-(x0 - r), y0 + r, 180), (x0 - r, y0 + r, 270)) for a in np.radians(np.linspace(b, b + 90, 9))]; tube(P, .040, .95)
    y = np.linspace(-.13, .125, 14); tube([(0, q, .052 + .012 * math.sin(math.pi * k / 13)) for k, q in enumerate(y)], .024 * np.sqrt(np.clip(1 - (np.abs(np.linspace(-1, 1, 14))) ** 8, .02, 1)), .8, False); return np.concatenate(V), np.concatenate(F)


BUCKLE = buckle()

# ---------- the room: a raised white runway, white benches, a pleated curtain far behind ----------
RW, DROP, FAR = 5.2, .55, 30.
white = principled('runway', Base_Color=(.80, .79, .775, 1), Roughness=.42, Coat_Weight=.55, Coat_Roughness=.13, Coat_IOR=1.45); n = Net(white); p = n.N['Principled BSDF']; co = n('TexCoord').outputs['Object']
a = n('TexNoise', co); a.inputs['Scale'].default_value = 1.1; a.inputs['Detail'].default_value = 5; n.to(n('MapRange', a.outputs[0], .3, .7, .09, .20).outputs[0], p, 'Coat Roughness')      # where many feet have walked it shines less
def slab(x0, x1, y0, y1, z0, z1, mat, r=.03, name='slab'):
    bpy.ops.mesh.primitive_cube_add(size=1, location=((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)); o = bpy.context.object; o.scale = (x1 - x0, y1 - y0, z1 - z0); bpy.ops.object.transform_apply(location=True, scale=True); b = o.modifiers.new('b', 'BEVEL'); b.width = r; b.segments = 3; o.data.materials.append(mat); o.data.shade_smooth(); o.data.set_sharp_from_angle(angle=math.radians(50)); o.name = name; return o
y = -14.
while y < 27.: slab(-RW, RW, y + .004, y + 4.096, -DROP, 0, white, .010); y += 4.1
floor = principled('floor', Base_Color=(.47, .445, .415, 1), Roughness=.7); obj('floor', [(-60, -30, -DROP), (60, -30, -DROP), (60, 60, -DROP), (-60, 60, -DROP)], [(0, 1, 2, 3)], floor)
bench = principled('bench', Base_Color=(.80, .785, .76, 1), Roughness=.6)
for sx in (1, -1):
    for k in range(7): slab(*sorted((sx * 7.3, sx * 8.6)), 2. + 3.9 * k, 5.3 + 3.9 * k, -DROP, .45, bench, .05)
u = np.linspace(-34, 34, 2200); rr = np.random.default_rng(5); ph = np.interp(u, np.linspace(-34, 34, 60), np.cumsum(rr.uniform(.75, 1.25, 60)) * 1.05); pl = np.sin(ph * TAU); dy = .42 * np.sign(pl) * np.abs(pl) ** .75; Z = np.linspace(-DROP, 30, 12); amp = np.linspace(1.15, .75, 12)
V = np.stack([np.tile(u, 12), np.concatenate([FAR + dy * q for q in amp]), np.repeat(Z, len(u))], -1); m = len(u); i, j = np.meshgrid(np.arange(11), np.arange(m - 1), indexing='ij'); F = np.stack([i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j], -1).reshape(-1, 4)
curtain = principled('curtain', Base_Color=(.66, .625, .585, 1), Roughness=.9, Sheen_Weight=.25); TEMP_ = TEMP[:]; mesh('curtain', V, None, F, [curtain], sharp=180); TEMP.clear()
# the door the models come from: a tall white frame with soft light in it
glow = principled('glow', Base_Color=(.86, .85, .83, 1), Roughness=1., Emission_Color=(1., .955, .89, 1), Emission_Strength=.30); 
def arch(r, top, k): a = np.linspace(0, math.pi, 49); return [(r, k, -DROP)] + [(r * math.cos(q), k, top + r * math.sin(q)) for q in a] + [(-r, k, -DROP)]
P = arch(4.4, 10.6, 29.1); obj('glow', P, [tuple(range(len(P)))], glow); V = [p for r_, k in ((4.0, 29.2), (4.0, 26.9), (4.06, 26.82), (4.74, 26.82), (4.8, 26.9), (4.8, 29.2)) for p in arch(r_, 10.6, k)]; m = len(V) // 6; obj('arch', V, [(q * m + j, q * m + j + 1, (q + 1) * m + j + 1, (q + 1) * m + j) for q in range(5) for j in range(m - 1)], white, 50)

# ---------- light: one big soft lamp from the upper left, soft air, and a studio that only steel and glass can see ----------
h, w_ = 256, 512; ph, th = (np.arange(w_) + .5) / w_ * TAU - math.pi, ((np.arange(h) + .5) / h - .5) * math.pi; PH, THE = np.meshgrid(ph, th); DX, DY, DZ = -np.cos(PH) * np.cos(THE), np.sin(PH) * np.cos(THE), np.sin(THE)
def unit_(v): v = np.array(v, float); return v / np.linalg.norm(v)
def box(d, wide, high, soft_=.05):
    """a soft lamp seen from the middle: direction, half width and half height"""
    d = unit_(d); r = unit_(np.cross(d, (0, 0, 1))); up = np.cross(r, d); c = DX * d[0] + DY * d[1] + DZ * d[2]; x, y = (DX * r[0] + DY * r[1]) / np.maximum(c, .05), (DX * up[0] + DY * up[1] + DZ * up[2]) / np.maximum(c, .05); g = lambda v, e: 1 - K.smooth(np.abs(v), e - soft_, e + soft_); return np.where(c > .05, g(x, wide) * g(y, high), 0)
def env(name, a, warm=(1., .985, .96)): return image(name, np.dstack([a * warm[0], a * warm[1], a * warm[2], np.ones_like(a)]))
g = .20 + .55 * K.smooth(DZ, .0, .9) + .10 * K.smooth(-DZ, .0, .5); g = g * (1 - .86 * np.exp(-((DX / .55) ** 2 + ((DZ - .0) / .50) ** 2) * (DY < 0) - 9. * (DY >= 0))); g = g + 4.6 * box((-.95, -.75, .60), .50, .62, .16) + 2.4 * box((1.25, -.55, .25), .13, .9) + 1.4 * box((.2, -.5, 1.3), .9, .16)
d = .34 + .42 * K.smooth(DZ, -.3, .9) + .30 * np.exp(-((DX + .6) ** 2 + (DY + .6) ** 2 + (DZ - .5) ** 2) / .6)
sc.world = bpy.data.worlds.new('w'); sc.world.use_nodes = True; n = Net(sc.world); ge, de = n('TexEnvironment', None, image=env('shine', g)), n('TexEnvironment', None, image=env('air', d, (1., .99, .975))); mx = n('Mix', data_type='RGBA'); n.to(n('LightPath').outputs['Is Glossy Ray'], mx, 0); n.to(de.outputs[0], mx, 6); n.to(ge.outputs[0], mx, 7); n.to(mx.outputs[2], n.N['Background'], 0); n.N['Background'].inputs[1].default_value = float(os.environ.get('AIR', 1.))


def lamp(name, kind, at, to, energy, color=(1, 1, 1), **kw):
    o = bpy.data.objects.new(name, bpy.data.lights.new(name, kind)); sc.collection.objects.link(o); o.data.energy = energy; o.data.color = color; o.matrix_world = Matrix.Translation(at) @ (Vector(at) - Vector(to)).to_track_quat('Z', 'Y').to_matrix().to_4x4(); o.visible_glossy = False
    for k, v in kw.items(): setattr(o.data, k, v)
    return o
lamp('key', 'SUN', (-7.5, -8., 11.), (0, 0, 0), float(os.environ.get('KEY', 2.1)), (1., .965, .915), angle=math.radians(15))
lamp('rim', 'SUN', (7., 9., 7.), (0, 0, 0), .55, (.93, .96, 1.), angle=math.radians(12))

# ---------- camera ----------
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; C = cam.data; C.sensor_fit = 'HORIZONTAL'; C.sensor_width = 36; C.dof.use_dof = True; C.clip_end = 200; C.clip_start = .05; cam.rotation_mode = 'QUATERNION'
r = sc.render; r.engine = 'CYCLES'; c = sc.cycles; c.samples = SPP; c.use_denoising = True; c.max_bounces = 5; c.diffuse_bounces = 3; c.glossy_bounces = 3; c.transparent_max_bounces = 8; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 4; c.use_adaptive_sampling = True; c.adaptive_threshold = .02; r.use_persistent_data = True
r.resolution_x, r.resolution_y, r.resolution_percentage = A.W, A.H, PCT; sc.view_settings.view_transform = 'Khronos PBR Neutral'; sc.view_settings.exposure = float(os.environ.get('EXPO', 0)); r.image_settings.color_depth = '8'; r.image_settings.compression = 15; r.use_motion_blur = True; r.motion_blur_shutter = 1.; r.motion_blur_position = 'CENTER'
try: c.denoiser = 'OPENIMAGEDENOISE'
except Exception: pass
FOCUS = [0, 1, 0, 1, 0]


def near(w, t): e, a, f = A.camera(t); O = w.frame(t)[0]; return f / float((O - e) @ A.unit(a - e))
def aperture(t):
    """how open the lens is: the far curtain is soft, all watches are sharp"""
    n = A.scene(t); return (.15, .15, .10, .09)[n] if n < 4 else .035 + .09 * A.soft((t - 18.6) / 1.2)


def keys(o, M0, M1):
    """from M0 to M1 while the lens is open"""
    o.animation_data_clear(); q0 = None
    for f, M in ((0, M0), (2, M1)):
        l, q, s = M.decompose()
        if q0 and q0.dot(q) < 0: q.negate()
        q0 = q.copy(); o.location, o.rotation_quaternion = l, q
        for k in ('location', 'rotation_quaternion'): o.keyframe_insert(k, frame=f)
    linear(o)


def hub(w, t): O, R, _ = w.frame(t); return Matrix(((*R[:, 0],), (*R[:, 1],), (*R[:, 2],))) if 0 else Matrix.Translation(O) @ Matrix(R.T.tolist()).to_4x4()
def eye(t): e, a, f = A.camera(t); return Matrix.Translation(e) @ (Vector(e) - Vector(a)).to_track_quat('Z', 'Y').to_matrix().to_4x4()


OLD = []
def scene(t):
    """all at the second t"""
    for o in TEMP:
        me = o.data; sk = me.shape_keys; act = sk.animation_data.action if sk and sk.animation_data else None; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
        if act: bpy.data.actions.remove(act)
    TEMP.clear(); n = A.scene(t); lo, hi = max(0, A.CUTS[n]), A.CUTS[n + 1] - 1e-4; t0, t1 = max(lo, t - .5 / A.FPS), min(hi, t + .5 / A.FPS); cast = A.cast(t); pose = (2.5, 6.5, 8.3, 11.8, 17.)[n]
    for k, cs in enumerate(CASES):
        cs.show(k < len(cast))
        if k >= len(cast): continue
        w = cast[k]; keys(cs.hub, hub(w, t0), hub(w, t1)); px = max(near(w, pose), near(w, 21.5) if n == 4 and not k else 0) * PCT / 100; px = max(px, near(w, t) * PCT / 100) if n == 0 and t < 1.5 else px; mip = next(q for q in (1, 2, 4, 8, 16) if K.S / q < px * 2.6 or q == 16); strap(w, t0, t1, mip)
        p = os.path.join(DIALS, f'{round(t * 1000):06d}-{w.look(t)}.png')
        if os.path.exists(p): i = bpy.data.images.load(p); OLD.append(i); cs.img.image = i
    keys(cam, eye(t0), eye(t1)); e, a, f = A.camera(t); C.lens = 36 * f / A.W; w = A.show()[n][FOCUS[n]]; O = w.frame(t)[0] if n or t > 1.35 else w.frame(t)[0] - (0, .1, 0); z = float((O + w.frame(t)[1][2] * .1 - e) @ A.unit(a - e)); C.dof.focus_distance = z + (1.4 * (1 - A.soft((t - 18.3) / .8)) if n == 4 else .25 if n in (2, 3) else 0); C.dof.aperture_fstop = C.lens * 1e-3 / aperture(t)
    sc.frame_set(1)
    for i in OLD[:-14]: bpy.data.images.remove(i); OLD.remove(i)


if __name__ == '__main__':
    T = [float(x) for x in os.environ['LOOK'].split(',')] if os.environ.get('LOOK') else [f / A.FPS for f in range(A.N)]; T = [t for i, t in enumerate(T) if i % PARTS == PART]
    for t in T:
        p = os.path.join(OUT, f'{round(t * A.FPS):04d}.png')
        if os.path.exists(p): continue
        b = time.time(); scene(t); g = time.time(); c.seed = round(t * A.FPS); r.filepath = p; bpy.ops.render.render(write_still=True); print('##', round(t, 3), round(g - b, 1), round(time.time() - b, 1), flush=True)
