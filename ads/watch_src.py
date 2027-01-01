"""ads.watch: Blender draws the watch. blender -b -P ads/watch.py -- work.json dials/index.json out/ [samples] [percent]"""
import json, math, os, sys, time
import bpy
from mathutils import Matrix, Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shots, story

argv = sys.argv[sys.argv.index('--') + 1:]
work, index, OUT = json.load(open(argv[0])), json.load(open(argv[1])), os.path.abspath(argv[2])
SAMPLES, PERCENT = int(argv[3]) if len(argv) > 3 else 64, int(argv[4]) if len(argv) > 4 else 100
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.world = bpy.data.worlds.new('w')
sc.world.use_nodes = True
wn, wl = sc.world.node_tree.nodes, sc.world.node_tree.links
lp, wm = wn.new('ShaderNodeLightPath'), wn.new('ShaderNodeMath')   # a weak grey room that only metal and glass can see
wm.operation, wm.inputs[1].default_value = 'MULTIPLY', 0.075
# in the stories the room is light above and black below, so that round metal is never one flat colour (slope 0: even, as in the first films)
tc, sx_, mrg, slope, wm2 = wn.new('ShaderNodeTexCoord'), wn.new('ShaderNodeSeparateXYZ'), wn.new('ShaderNodeMapRange'), wn.new('ShaderNodeMix'), wn.new('ShaderNodeMath')
mrg.interpolation_type, mrg.inputs['From Min'].default_value, mrg.inputs['From Max'].default_value, mrg.inputs['To Min'].default_value, mrg.inputs['To Max'].default_value = 'SMOOTHSTEP', -.35, .95, .06, 2.2
wm2.operation = 'MULTIPLY'
slope.inputs[0].default_value, slope.inputs[2].default_value = 0.0, 1.0
wl.new(tc.outputs['Generated'], sx_.inputs[0]); wl.new(sx_.outputs[1], mrg.inputs[0]); wl.new(mrg.outputs[0], slope.inputs[3])
wl.new(lp.outputs['Is Glossy Ray'], wm.inputs[0]); wl.new(wm.outputs[0], wm2.inputs[0]); wl.new(slope.outputs[0], wm2.inputs[1])
wd, wa = wn.new('ShaderNodeMath'), wn.new('ShaderNodeMath'); wd.operation, wa.operation = 'MULTIPLY', 'ADD'; wd.inputs[1].default_value = 0.0
wl.new(lp.outputs['Is Diffuse Ray'], wd.inputs[0]); wl.new(wm2.outputs[0], wa.inputs[0]); wl.new(wd.outputs[0], wa.inputs[1]); wl.new(wa.outputs[0], wn['Background'].inputs[1])
wn['Background'].inputs[0].default_value = (1.0, 0.95, 0.9, 1)


# ---------- shapes ----------
def obj(name, verts, faces, mat, angle=32, uvs=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.shade_smooth()
    me.set_sharp_from_angle(angle=math.radians(angle))
    if uvs:
        lay = me.uv_layers.new(name='uv')
        for l in me.loops:
            lay.data[l.index].uv = uvs[l.vertex_index]
    me.materials.append(mat)
    o = bpy.data.objects.new(name, me)
    sc.collection.objects.link(o)
    return o


def rounded(pts, r, n=7):
    """A line with round corners: only round corners catch light."""
    out = [pts[0]]
    for a, b, c in zip(pts, pts[1:], pts[2:]):
        a, b, c = Vector(a), Vector(b), Vector(c)
        d = min(r, (a - b).length * .48, (c - b).length * .48)
        p, q = b + (a - b).normalized() * d, b + (c - b).normalized() * d
        out += [tuple(p * (1 - t) ** 2 + b * 2 * t * (1 - t) + q * t * t) for t in (i / n for i in range(n + 1))]
    return out + [pts[-1]]


def lathe(name, prof, mat, seg=384, wob=None):
    V, F = [], []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        k = wob(a) if wob else 1
        V += [(r * k * math.cos(a), r * k * math.sin(a), z) for r, z in prof]
    m = len(prof)
    for i in range(seg):
        j = (i + 1) % seg
        F += [(i * m + k, j * m + k, j * m + k + 1, i * m + k + 1) for k in range(m - 1)]
    return obj(name, V, F, mat)


def sweep(name, path, half, thick, mat, x0=0.0, rnd=0.9):
    """A band with round edges along a path in the y-z plane."""
    V, F, ring = [], [], []
    for i, (y, z) in enumerate(path):
        a, b = path[max(0, i - 1)], path[min(len(path) - 1, i + 1)]
        t = Vector((b[0] - a[0], b[1] - a[1])).normalized()
        n = Vector((-t[1], t[0]))
        w, h = half[i], thick[i] / 2
        r = h * rnd
        sec = []
        for cx, cy, s in ((w - r, h - r, 0), (-(w - r), h - r, 90), (-(w - r), -(h - r), 180), (w - r, -(h - r), 270)):
            sec += [(cx + r * math.cos(math.radians(s + k)), cy + r * math.sin(math.radians(s + k))) for k in range(0, 91, 15)]
        m = len(sec)
        V += [(x0 + sx, y + n[0] * sy, z + n[1] * sy) for sx, sy in sec]
    L = len(path)
    for i in range(L - 1):
        F += [(i * m + k, i * m + (k + 1) % m, (i + 1) * m + (k + 1) % m, (i + 1) * m + k) for k in range(m)]
    F += [tuple(range(m)), tuple(range((L - 1) * m, L * m))]
    return obj(name, V, F, mat, 50)


# ---------- materials ----------
def new(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    return m, m.node_tree.nodes, m.node_tree.links


def principled(name, bump=None, **kw):
    m, N, Lk = new(name)
    p = N['Principled BSDF']
    for k, v in kw.items():
        p.inputs[k.replace('_', ' ')].default_value = v
    if bump:
        scale, stretch, dist, strength = bump
        co, mp, no, bu = N.new('ShaderNodeTexCoord'), N.new('ShaderNodeMapping'), N.new('ShaderNodeTexNoise'), N.new('ShaderNodeBump')
        mp.inputs['Scale'].default_value = stretch
        no.inputs['Scale'].default_value, no.inputs['Detail'].default_value = scale, 4
        bu.inputs['Distance'].default_value, bu.inputs['Strength'].default_value = dist, strength
        Lk.new(co.outputs['Object'], mp.inputs[0]); Lk.new(mp.outputs[0], no.inputs['Vector']); Lk.new(no.outputs[0], bu.inputs['Height']); Lk.new(bu.outputs[0], p.inputs['Normal'])
    return m


polish = principled('polish', Metallic=1.0, Roughness=0.08)
satin = principled('satin', bump=(9, (1, 1, 60), 0.004, 0.35), Metallic=1.0, Roughness=0.24)
black = principled('black', Base_Color=(0.002, 0.002, 0.002, 1), Roughness=0.12)
strap = principled('strap', bump=(26, (1, 1, 1), 0.010, 0.55), Base_Color=(0.02, 0.02, 0.022, 1), Roughness=0.46, Sheen_Weight=0.25)

dial, N, Lk = new('dial')
N.remove(N['Principled BSDF'])
img, em = N.new('ShaderNodeTexImage'), N.new('ShaderNodeEmission')
img.interpolation, img.extension = 'Cubic', 'EXTEND'
Lk.new(img.outputs[0], em.inputs[0]); Lk.new(em.outputs[0], N['Material Output'].inputs[0])

glass, N, Lk = new('glass')
N.remove(N['Principled BSDF'])
fr, tr, gl, mx = N.new('ShaderNodeFresnel'), N.new('ShaderNodeBsdfTransparent'), N.new('ShaderNodeBsdfGlossy'), N.new('ShaderNodeMixShader')
fr.inputs[0].default_value, gl.inputs['Roughness'].default_value = 1.58, 0.0
Lk.new(fr.outputs[0], mx.inputs[0]); Lk.new(tr.outputs[0], mx.inputs[1]); Lk.new(gl.outputs[0], mx.inputs[2]); Lk.new(mx.outputs[0], N['Material Output'].inputs[0])

# ---------- the watch ----------
R = 1.0
ring = [(0, 0)] + [(R * k / 24, 0) for k in range(1, 25)]
seg = 256
V, F = [(0, 0, 0)], []
for r in (0.5, 1.0):
    V += [(r * math.cos(2 * math.pi * i / seg), r * math.sin(2 * math.pi * i / seg), 0) for i in range(seg)]
F = [(0, 1 + i, 1 + (i + 1) % seg) for i in range(seg)] + [(1 + i, 1 + seg + i, 1 + seg + (i + 1) % seg, 1 + (i + 1) % seg) for i in range(seg)]
face_ = obj('dial', V, F, dial, uvs=[(0.5 + x / 2, 0.5 + y / 2) for x, y, z in V])
seen_ = set(bpy.data.objects)
lathe('edge', [(0.997, -0.004), (1.07, -0.004)], black)
# from the rim to the middle: so the outside looks out. The other way round it is a mirror from 45 degrees on.
lathe('glass', [(1.066, 0.0)] + [(max(1e-4, 1.062 * k / 40), 0.020 + 0.050 * (1 - (k / 40) ** 2)) for k in range(40, -1, -1)], glass)
lathe('bezel', rounded([(1.062, -0.02), (1.062, 0.034), (1.085, 0.046), (1.175, 0.004), (1.205, -0.055)], 0.016), polish)
lathe('groove', rounded([(1.205, -0.055), (1.186, -0.066), (1.186, -0.078), (1.212, -0.088)], 0.006), black)
lathe('body', rounded([(1.212, -0.088), (1.222, -0.13), (1.222, -0.27), (1.13, -0.37), (0.2, -0.40)], 0.035), satin)
crown = lathe('crown', rounded([(0.001, 0.150), (0.085, 0.150), (0.108, 0.135), (0.108, 0.03), (0.06, 0.02), (0.06, -0.06)], 0.012), polish, 288,
              lambda a: 1 - 0.020 * (0.5 + 0.5 * math.cos(a * 36)) ** 3)
crown.matrix_world = Matrix.Translation((1.225, 0, -0.185)) @ Matrix.Rotation(math.radians(90), 4, 'Y')
TH = []
for s in (1, -1):
    a = [math.radians(k) for k in range(0, 101, 2)]
    p = [(s * (0.98 + 4.7 * math.sin(k)), -2.92 + 2.70 * math.cos(k)) for k in a]
    half, thick = [0.565 - 0.10 * min(1, i / 26) for i in range(len(a))], [0.14 - 0.045 * min(1, i / 16) for i in range(len(a))]
    sweep('strap', p, half, thick, strap)
    d, at = 0.0, 0.30     # the seam: short threads along both sides
    for i in range(len(p) - 1):
        L = math.hypot(p[i + 1][0] - p[i][0], p[i + 1][1] - p[i][1])
        ty, tz = (p[i + 1][0] - p[i][0]) / L, (p[i + 1][1] - p[i][1]) / L
        while at < d + L:
            u = at - d
            TH.append((p[i][0] + ty * u, p[i][1] + tz * u, ty, tz, half[i] - 0.062, thick[i] / 2, s))
            at += 0.082
        d += L
    for x in (0.672, -0.672):
        b = [i / 16 for i in range(17)]
        q = [(s * (0.80 + 0.50 * t), -0.150 - 0.03 * t - 0.27 * t ** 2.2) for t in b]
        sweep('lug', q, [0.100 - 0.030 * t * t for t in b], [0.20 - 0.095 * t for t in b], polish, x, 0.42)
V, F = [], []
for y, z, ty, tz, hx, up, s in TH:
    ny, nz = -tz * s, ty * s        # away from the strap, to the eye
    for x in (hx, -hx):
        o = len(V)
        for k in range(7):
            u = (k / 6 - .5) * 0.054
            r = 0.0085 * math.sqrt(max(0.05, 1 - (2 * abs(k / 6 - .5)) ** 4))
            V += [(x + r * math.cos(j * math.pi / 4), y + ty * u + ny * (up + r * math.sin(j * math.pi / 4)), z + tz * u + nz * (up + r * math.sin(j * math.pi / 4))) for j in range(8)]
        F += [(o + k * 8 + j, o + k * 8 + (j + 1) % 8, o + k * 8 + 8 + (j + 1) % 8, o + k * 8 + 8 + j) for k in range(6) for j in range(8)]
thread = principled('thread', Roughness=0.6, Sheen_Weight=0.4)
obj('thread', V, F, thread, 60)


def hook(name, parts):
    e = bpy.data.objects.new(name, None)
    sc.collection.objects.link(e)
    for o in parts:
        o.parent = e
    return e


watch_parts = [o for o in bpy.data.objects if o not in seen_]
WATCH = hook('watch', watch_parts)
gold_ = principled('gold', Metallic=1.0, Roughness=0.10, Base_Color=(0.90, 0.66, 0.40, 1))
coin = lathe('coin', rounded([(0.996, 0.004), (1.0, 0.020), (1.030, 0.020), (1.030, -0.030), (0.0, -0.034)], 0.008), gold_)      # the thin gold edge of a dial that flies
DISC = hook('disc', [face_, coin])


# ---------- the phone: no maker, a thin frame. Its screen is 412 x 892 dp of the real app; one unit is the radius of the dial on the page "On its way" ----------
DP = 128.6
PW_, PH_, PR_ = 412 / DP, 892 / DP, 0.36
PY_ = -(446 - 262.2) / DP          # the middle of that dial is the middle of the world


def slab(name, rings, mat, seg=28, uv=False, angle=32):
    """Round rectangles, one inside the other: (how much wider than the screen, z)."""
    V, F, U = [], [], []
    for d, z in rings:
        w, h, r = PW_ / 2 + d, PH_ / 2 + d, max(1e-3, PR_ + d)
        for cx, cy, a0 in ((w - r, h - r, 0), (-(w - r), h - r, 90), (-(w - r), -(h - r), 180), (w - r, -(h - r), 270)):
            for i in range(seg + 1):
                a = math.radians(a0 + 90 * i / seg)
                x, y = cx + r * math.cos(a), cy + r * math.sin(a)
                V.append((x, y + PY_, z)); U.append((0.5 + x / PW_, 0.5 + y / PH_))
    m = 4 * (seg + 1)
    for k in range(len(rings) - 1):
        F += [(k * m + i, k * m + (i + 1) % m, (k + 1) * m + (i + 1) % m, (k + 1) * m + i) for i in range(m)]
    F += [tuple(range((len(rings) - 1) * m, len(rings) * m))] if not uv else [tuple(range(m))]
    return obj(name, V, F, mat, angle, U if uv else None)


page, N, Lk = new('page')
N.remove(N['Principled BSDF'])
pimg, pem = N.new('ShaderNodeTexImage'), N.new('ShaderNodeEmission')
pimg.interpolation, pimg.extension = 'Cubic', 'EXTEND'
Lk.new(pimg.outputs[0], pem.inputs[0]); Lk.new(pem.outputs[0], N['Material Output'].inputs[0])
frame_ = principled('frame', Metallic=1.0, Roughness=0.13, Base_Color=(0.42, 0.37, 0.315, 1))
rim_ = principled('black glass', Base_Color=(0.0015, 0.0015, 0.0015, 1), Roughness=0.05)
B, TK = 0.060, 0.30
prof = rounded([(B, 0.0), (B + 0.040, -0.020), (B + 0.066, -0.075), (B + 0.066, -TK + 0.075), (B + 0.040, -TK + 0.020), (B - 0.02, -TK)], 0.030, 6)
phone_parts = [slab('screen', [(0.0, 0.0)], page, uv=True),
               slab('border', [(B + 0.002, -0.004), (0.0, -0.004)], rim_),
               slab('frame', prof, frame_),
               slab('cover', [(B, 0.006), (B - 0.012, 0.012), (0.0, 0.013)], glass)]
for y0, y1 in ((0.62, 1.16), (-0.36, 0.24)):      # the keys at the right side
    x, r, V, F = PW_ / 2 + B + 0.066, 0.030, [], []
    for yy, k in ((y0, 0), (y0 + 0.02, 1), (y1 - 0.02, 1), (y1, 0)):
        V += [(x - 0.01 + (0.020 + 0.012) * k * max(0, math.cos(a)) - 0.004, yy, -TK / 2 + 0.050 * math.sin(a) * (0.55 + 0.45 * k)) for a in (math.radians(-90 + 180 * i / 14) for i in range(15))]
    F = [(j * 15 + i, j * 15 + i + 1, j * 15 + 16 + i, j * 15 + 15 + i) for j in range(3) for i in range(14)]
    phone_parts.append(obj('key', V, F, frame_, 40))
PHONE = hook('phone', phone_parts)


def pose(e, at=(0, 0, 0), yaw=0, pitch=0, roll=0, about=(0, 0, 0)):
    """Turn round the point about (yaw: left and right, pitch: up and down), then go to at."""
    r = Matrix.Rotation(math.radians(yaw), 4, 'Y') @ Matrix.Rotation(math.radians(pitch), 4, 'X') @ Matrix.Rotation(math.radians(roll), 4, 'Z')
    e.matrix_world = Matrix.Translation(Vector(at) + Vector(about)) @ r @ Matrix.Translation(-Vector(about))


def show(parts, on):
    for o in parts:
        o.hide_render = not on



# ---------- the room ----------
wall, N, Lk = new('wall')
bs = N['Principled BSDF']
bs.inputs['Roughness'].default_value = 0.95
co, ln, mr, hue = N.new('ShaderNodeTexCoord'), N.new('ShaderNodeVectorMath'), N.new('ShaderNodeMath'), N.new('ShaderNodeEmission')
ln.operation = 'DOT_PRODUCT'   # r squared
mr.operation, mr.inputs[1].default_value = 'MULTIPLY', -1 / 3.4 ** 2
pw, ad, mu = N.new('ShaderNodeMath'), N.new('ShaderNodeAddShader'), N.new('ShaderNodeMath')
pw.operation, pw.inputs[0].default_value, mu.operation = 'POWER', math.e, 'MULTIPLY'
Lk.new(co.outputs['Object'], ln.inputs[0]); Lk.new(co.outputs['Object'], ln.inputs[1]); Lk.new(ln.outputs['Value'], mr.inputs[0]); Lk.new(mr.outputs[0], pw.inputs[1]); Lk.new(pw.outputs[0], mu.inputs[0])
Lk.new(mu.outputs[0], hue.inputs['Strength']); Lk.new(bs.outputs[0], ad.inputs[0]); Lk.new(hue.outputs[0], ad.inputs[1]); Lk.new(ad.outputs[0], N['Material Output'].inputs[0])
w = 40
back = obj('wall', [(-w, -w, 0), (w, -w, 0), (w, w, 0), (-w, w, 0)], [(0, 1, 2, 3)], wall)


popwall, N, Lk = new('popwall')          # one colour; the next one grows as a disc from the middle
pb = N['Principled BSDF']; pb.inputs['Roughness'].default_value = 1.0; pb.inputs['Specular IOR Level'].default_value = 0.0
geo, sxy, lx, edge_, pmix = N.new('ShaderNodeNewGeometry'), N.new('ShaderNodeSeparateXYZ'), N.new('ShaderNodeMath'), N.new('ShaderNodeMapRange'), N.new('ShaderNodeMix')
yy = N.new('ShaderNodeCombineXYZ'); vl = N.new('ShaderNodeVectorMath'); vl.operation = 'LENGTH'
lx.operation, pmix.data_type = 'SUBTRACT', 'RGBA'
edge_.inputs['From Min'].default_value, edge_.inputs['From Max'].default_value = -.008, .008
Lk.new(geo.outputs['Position'], sxy.inputs[0]); Lk.new(sxy.outputs[0], yy.inputs[0]); Lk.new(sxy.outputs[1], yy.inputs[1]); Lk.new(yy.outputs[0], vl.inputs[0])
Lk.new(vl.outputs['Value'], lx.inputs[0]); Lk.new(lx.outputs[0], edge_.inputs[0]); Lk.new(edge_.outputs[0], pmix.inputs[0]); Lk.new(pmix.outputs[2], pb.inputs['Base Color'])
flat = obj('popwall', [(-w, -w, 0), (w, -w, 0), (w, w, 0), (-w, w, 0)], [(0, 1, 2, 3)], popwall)
flat.matrix_world = Matrix.Translation((0, 0, -1.55)); flat.hide_render = True
SUN = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sc.collection.objects.link(SUN)
SUN.data.angle = math.radians(2.2); SUN.hide_render = True; SUN.visible_glossy = False      # no white dot in the glass
SUN.matrix_world = Vector((-.50, .62, 1.0)).to_track_quat('Z', 'Y').to_matrix().to_4x4()


def bright(st):
    """On or off: the room, the sun, the air (light from all sides) and what the metal sees."""
    p = st.get('pop'); on = bool(p)
    flat.hide_render = SUN.hide_render = not on; back.hide_render = on
    wd.inputs[1].default_value = st.get('air', 0) if on else 0.0
    wn['Background'].inputs[0].default_value = (*st['tint'], 1) if on else (1.0, 0.95, 0.9, 1)
    for n in BOX: BOX[n][0].visible_diffuse = BOX[n][0].visible_shadow = not on      # the lamps throw no shadow in the sun
    if on:
        pmix.inputs[6].default_value, pmix.inputs[7].default_value = (*p['b'], 1), (*p['a'], 1); lx.inputs[1].default_value = p['r']; SUN.data.energy = st['sun']


def swing(two, parts=()):
    """The watch moves while the lens is open: a soft edge, as from a camera."""
    for e in (WATCH, DISC): e.animation_data_clear()
    sc.render.use_motion_blur = bool(two)
    if not two: return
    sc.render.motion_blur_shutter = 1.0; sc.render.motion_blur_position = 'CENTER'
    for e in parts:
        e.rotation_mode = 'QUATERNION'; q0 = None
        for fr, q in ((0, two[0]), (2, two[1])):
            pose(e, **q); l, r, s = e.matrix_world.decompose()
            if q0 and q0.dot(r) < 0: r.negate()
            q0 = r.copy(); e.location, e.rotation_quaternion, e.scale = l, r, s
            for k in ('location', 'rotation_quaternion'): e.keyframe_insert(k, frame=fr)
        a = e.animation_data.action
        cs = a.fcurves if hasattr(a, 'fcurves') and len(a.fcurves) else [c for l in a.layers for s_ in l.strips for b in s_.channelbags for c in b.fcurves]
        for c in cs:
            for k in c.keyframe_points: k.interpolation = 'LINEAR'
    sc.frame_set(1)


def softbox(name):
    m, N, Lk = new(name)
    N.remove(N['Principled BSDF'])
    e, t, uv, sp = N.new('ShaderNodeEmission'), N.new('ShaderNodeBsdfTransparent'), N.new('ShaderNodeUVMap'), N.new('ShaderNodeSeparateXYZ')
    Lk.new(uv.outputs[0], sp.inputs[0])
    prev = None
    for ax in (0, 1):   # soft to all four sides
        a, b = N.new('ShaderNodeMath'), N.new('ShaderNodeMapRange')
        a.operation, a.inputs[1].default_value = 'PINGPONG', 0.5
        b.interpolation_type, b.inputs['From Max'].default_value = 'SMOOTHSTEP', 0.42
        Lk.new(sp.outputs[ax], a.inputs[0]); Lk.new(a.outputs[0], b.inputs[0])
        if prev:
            k = N.new('ShaderNodeMath'); k.operation = 'MULTIPLY'
            Lk.new(prev.outputs[0], k.inputs[0]); Lk.new(b.outputs[0], k.inputs[1]); prev = k
        else:
            prev = b
    g = N.new('ShaderNodeMath'); g.operation = 'MULTIPLY'
    Lk.new(prev.outputs[0], g.inputs[0]); Lk.new(g.outputs[0], e.inputs['Strength']); Lk.new(e.outputs[0], N['Material Output'].inputs[0])
    o = obj(name, [(-.5, -.5, 0), (.5, -.5, 0), (.5, .5, 0), (-.5, .5, 0)], [(0, 1, 2, 3)], m, uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
    o.visible_camera = False
    return o, e, g


BOX = {k: softbox(k) for k in ('key', 'rim', 'top', 'low', 'edge1', 'edge2', 'edge3', 'run')}      # the last four only in the stories


def aim(o, at, to, size, up=(0, 1, 0)):
    z = (Vector(at) - Vector(to)).normalized()     # the light side is -z of the plane, planes shine to both sides
    up = Vector(up) if abs(z.dot(Vector(up))) < 0.97 else Vector((0, 0, 1))
    x = up.cross(z).normalized()
    y = z.cross(x)
    o.matrix_world = Matrix.Translation(at) @ Matrix((x, y, z)).transposed().to_4x4() @ Matrix.Diagonal((*size, 1, 1))


cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
sc.collection.objects.link(cam)
sc.camera = cam
cam.data.sensor_fit = 'HORIZONTAL'
cam.data.dof.use_dof = True
cam.data.dof.aperture_blades = 0

sc.render.engine = 'CYCLES'
cy = sc.cycles
cy.device, cy.samples, cy.use_adaptive_sampling, cy.adaptive_threshold = 'CPU', SAMPLES, True, 0.03
cy.use_denoising, cy.denoiser = True, 'OPENIMAGEDENOISE'
cy.max_bounces, cy.glossy_bounces, cy.transparent_max_bounces, cy.caustics_reflective = 6, 4, 6, False
cy.sample_clamp_indirect = 6
sc.render.use_persistent_data = True
sc.view_settings.view_transform = 'Khronos PBR Neutral'
sc.render.image_settings.file_format, sc.render.image_settings.compression = 'PNG', 30
sc.render.dither_intensity = 1.0
sc.render.resolution_percentage = PERCENT


def put(node, path):
    old, node.image = node.image, bpy.data.images.load(path)
    if old:
        bpy.data.images.remove(old)


def place(st, path, sky, W, H, screen=None):
    if path:
        put(img, path)
        img.image.colorspace_settings.name = 'sRGB'
    if screen:
        put(pimg, screen)
        pem.inputs['Strength'].default_value = st['phone'].get('glow', 1.0)
        pose(PHONE, **{k: st['phone'][k] for k in ('at', 'yaw', 'pitch', 'roll', 'about') if k in st['phone']})
    show(phone_parts, bool(screen))
    show(watch_parts, st.get('watch', True) is not False)
    swing(None); pose(WATCH, **(st['watch'] if isinstance(st.get('watch'), dict) else {}))
    bright(st)
    show([face_], path is not None)
    show([coin], bool(st.get('coin')))
    pose(DISC, **(st['disc'] if isinstance(st.get('disc'), dict) else {}))
    if st.get('move'): swing(st['move'], (WATCH, DISC) if st.get('disc') == st.get('watch') else (WATCH,))      # the screen goes with the watch
    em.inputs['Strength'].default_value = st['glow']
    c = st['case']
    for m, r in ((polish, c['rough']), (satin, c['side'])):
        p = m.node_tree.nodes['Principled BSDF']
        p.inputs['Base Color'].default_value, p.inputs['Roughness'].default_value = (*c['color'], 1), r
    strap.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*st['strap'], 1)
    thread.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*(min(.8, 2.6 * c + 0.035) for c in st['strap']), 1)
    col, k = st['halo']
    col = tuple(sky) if col == 'sky' else col
    light = st['set'] != 'dark'
    bs.inputs['Base Color'].default_value = (*(shots.hexc(st['set']) if light else (0.004, 0.004, 0.005)), 1)
    g_ = 0.3 * col[0] + 0.59 * col[1] + 0.11 * col[2]
    col = tuple(0.41 * c + 0.59 * g_ * w_ for c, w_ in zip(col, (1.12, 1.0, 0.9)))     # calm colours
    hue.inputs[0].default_value = (*col, 1)
    mu.inputs[1].default_value = 0.0 if light else 0.46 * k
    wm.inputs[1].default_value = st.get('room', 0.075)
    slope.inputs[0].default_value = st.get('slope', 0)
    cy.adaptive_threshold = 0.012 if st.get('dark', 0) > .5 else 0.03      # in the dark each grain is seen
    for n in BOX:
        at, to, size, color, power, *up = st.get(n, story.OFF)
        o, e, g = BOX[n]
        o.hide_render = power <= 0
        aim(o, at, to, size, *up)
        e.inputs[0].default_value = (*color, 1)
        g.inputs[1].default_value = power
    q = st['cam']
    az, el = math.radians(q['az']), math.radians(q['el'])
    dirn = Vector((math.sin(az) * math.cos(el), -math.sin(el), math.cos(az) * math.cos(el)))
    at = Vector(q['at'])
    pos = at + dirn * q['dist']
    x = Vector((0, 1, 0)).cross(dirn).normalized()
    y = dirn.cross(x)
    cam.matrix_world = Matrix.Translation(pos) @ Matrix((x, y, dirn)).transposed().to_4x4() @ Matrix.Rotation(math.radians(q['roll']), 4, 'Z')
    if light:
        back.matrix_world = Matrix.Translation((0, 0, -1.55))
    else:   # the glow stays behind the watch, seen from the camera
        far, wide_ = st.get('wall', (5, 1))
        back.matrix_world = Matrix.Translation(at * (0 if far == 5 else 1) - dirn * far + y * 0.25) @ Matrix((x, y, dirn)).transposed().to_4x4() @ Matrix.Diagonal((wide_, wide_, 1, 1))
    cam.data.lens = q['lens']
    cam.data.shift_x, cam.data.shift_y = -q['shift'][0], -q['shift'][1]
    cam.data.dof.focus_distance = (pos - Vector(q['focus'])).dot(dirn)
    cam.data.dof.aperture_fstop = q['lens'] / 1000 / (2 * q['blur'])
    sc.render.resolution_x, sc.render.resolution_y = W, H


for kind, name, f in work:
    t0 = time.time()
    if kind == 'reel':
        st, W, H, out = shots.REELS[name][0](f), *shots.SIZE.get(name, (1080, 1920)), f'{name}-{f:04d}.png'
    else:
        st, W, H = shots.STILLS[name]
        out = f'{name}.png'
    path, sky, screen = index[f'{kind}/{name}/{f}']
    cy.seed = f
    cy.samples = SAMPLES if kind == 'reel' or PERCENT < 100 else max(96, SAMPLES)
    place(st, path, sky, W, H, screen)
    sc.render.filepath = os.path.join(OUT, out)
    bpy.ops.render.render(write_still=True)
    print(f'## {out} {time.time() - t0:.1f}s', flush=True)
