"""draw.py: Blender draws the watch cases and the 3D figures.
blender -b -P forge3d/draw.py -- cases out orb,forge   |   -- figures shapes out puff 0123
The dial is 1.0 wide from the middle to its edge. A case is drawn with an empty dial (see-through), the glass light lies on top."""
import json, math, os, sys, time
import bpy
import numpy as np
from mathutils import Matrix, Vector

argv = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.world = bpy.data.worlds.new('w'); sc.world.use_nodes = True
lin = lambda c: c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4
hexc = lambda h, k=1: (*(lin(int(h.lstrip('#')[i:i + 2], 16) / 255) * k for i in (0, 2, 4)), 1)


# ---------- shapes ----------
def obj(name, verts, faces, mat, angle=30, smooth=True):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts], [], [tuple(f) for f in faces]); me.validate()
    if smooth: me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(angle))
    for m in (mat if isinstance(mat, list) else [mat]): me.materials.append(m)
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o


def rounded(pts, r, n=7):
    out = [pts[0]]
    for a, b, c in zip(pts, pts[1:], pts[2:]):
        a, b, c = Vector(a), Vector(b), Vector(c); d = min(r, (a - b).length * .48, (c - b).length * .48)
        p, q = b + (a - b).normalized() * d, b + (c - b).normalized() * d
        out += [tuple(p * (1 - t) ** 2 + b * 2 * t * (1 - t) + q * t * t) for t in (i / n for i in range(n + 1))]
    return out + [pts[-1]]


cushion = lambda n, k=1.0: lambda a: k / (abs(math.cos(a)) ** n + abs(math.sin(a)) ** n) ** (1 / n)


def loft(name, prof, mat, shape=None, seg=720, wob=None, angle=30):
    """prof = (r, z, b): b = 0 round, 1 = the full shape (a cushion)"""
    V, F, m = [], [], len(prof)
    for i in range(seg):
        a = 2 * math.pi * i / seg; s = shape(a) if shape else 1
        for r, z, *b in prof:
            k = r * (1 + (s - 1) * (b[0] if b else 0)) * (wob(a, r, z) if wob else 1); V.append((k * math.cos(a), k * math.sin(a), z))
    for i in range(seg):
        j = (i + 1) % seg; F += [(i * m + k, j * m + k, j * m + k + 1, i * m + k + 1) for k in range(m - 1)]
    return obj(name, V, F, mat, angle)


def pill(name, size, r, mat, at, n=10, rot=None):
    """a soft box: a cube that is made round by its distance"""
    x, y, z = (s / 2 for s in size); r = min(r, x, y, z)
    bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; o.name = name; o.scale = size; bpy.ops.object.transform_apply(scale=True)
    b = o.modifiers.new('b', 'BEVEL'); b.width, b.segments = r, n; o.data.shade_smooth(); o.data.materials.append(mat)
    o.matrix_world = Matrix.Translation(at) @ (rot or Matrix()); return o


def band(name, path, half, thick, mat, rnd=.85, sect=None):
    """a strap along a path in the y-z plane; sect(i, k) = extra height (ribs)"""
    V, F = [], []; m = 0
    for i, (y, z) in enumerate(path):
        a, b = path[max(0, i - 1)], path[min(len(path) - 1, i + 1)]; t = Vector((b[0] - a[0], b[1] - a[1])).normalized(); n = Vector((-t[1], t[0]))
        w, h = half[i], thick[i] / 2; r = h * rnd; sec = []
        for cx, cy, s in ((w - r, h - r, 0), (-(w - r), h - r, 90), (-(w - r), -(h - r), 180), (w - r, -(h - r), 270)): sec += [(cx + r * math.cos(math.radians(s + k)), cy + r * math.sin(math.radians(s + k))) for k in range(0, 91, 15)]
        top = [(x, h) for x in np.linspace(w - r, -(w - r), 26)[1:-1]]; sec = sec[:7] + top + sec[7:]; m = len(sec)
        for sx, sy in sec:
            e = sect(i, sx / w) if sect and sy > h * .9 else 0; V.append((sx, y + n[0] * (sy + e), z + n[1] * (sy + e)))
    L = len(path)
    for i in range(L - 1): F += [(i * m + k, i * m + (k + 1) % m, (i + 1) * m + (k + 1) % m, (i + 1) * m + k) for k in range(m)]
    F += [tuple(range(m)), tuple(range((L - 1) * m, L * m))]
    return obj(name, V, F, mat, 40)


# ---------- materials ----------
def mat(name, bump=None, dots=None, **kw):
    m = bpy.data.materials.new(name); m.use_nodes = True; N, Lk = m.node_tree.nodes, m.node_tree.links; p = N['Principled BSDF']
    for k, v in kw.items(): p.inputs[k.replace('_', ' ')].default_value = v
    if bump:
        scale, stretch, dist, strength = bump
        co, mp, no, bu = (N.new('ShaderNode' + k) for k in ('TexCoord', 'Mapping', 'TexNoise', 'Bump')); mp.inputs['Scale'].default_value = stretch
        no.inputs['Scale'].default_value, no.inputs['Detail'].default_value = scale, 5; bu.inputs['Distance'].default_value, bu.inputs['Strength'].default_value = dist, strength
        Lk.new(co.outputs['Object'], mp.inputs[0]); Lk.new(mp.outputs[0], no.inputs['Vector']); Lk.new(no.outputs[0], bu.inputs['Height']); Lk.new(bu.outputs[0], p.inputs['Normal'])
    return m


def light(name, at, to, size, power, color=(1, 1, 1), spread=180):
    d = bpy.data.lights.new(name, 'AREA'); d.shape, d.size, d.size_y, d.energy, d.color, d.spread = 'RECTANGLE', size[0], size[1], power, color, math.radians(spread)
    o = bpy.data.objects.new(name, d); sc.collection.objects.link(o); z = (Vector(at) - Vector(to)).normalized(); u = Vector((0, 1, 0)) if abs(z.y) < .97 else Vector((0, 0, 1)); x = u.cross(z).normalized()
    o.matrix_world = Matrix.Translation(at) @ Matrix((x, z.cross(x), z)).transposed().to_4x4(); return o


def sky(stops, strength=1.0):
    """the room that metal sees: a soft stack of light and dark from below to above"""
    N, Lk = sc.world.node_tree.nodes, sc.world.node_tree.links; bg = N['Background']; co, sp, rm, mp = (N.new('ShaderNode' + k) for k in ('TexCoord', 'SeparateXYZ', 'ValToRGB', 'MapRange'))
    mp.inputs['From Min'].default_value = -1; Lk.new(co.outputs['Generated'], sp.inputs[0]); Lk.new(sp.outputs[1], mp.inputs[0]); Lk.new(mp.outputs[0], rm.inputs[0]); Lk.new(rm.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = strength
    e = rm.color_ramp.elements
    while len(e) < len(stops): e.new(.5)
    for el, (p, v) in zip(e, stops): el.position, el.color = p, (v, v, v * 1.02, 1)


def engine(samples, w, h):
    sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.device, cy.samples, cy.use_adaptive_sampling, cy.adaptive_threshold = 'CPU', samples, True, .02
    cy.use_denoising, cy.denoiser = True, 'OPENIMAGEDENOISE'; cy.max_bounces, cy.glossy_bounces, cy.transparent_max_bounces = 8, 6, 8; cy.caustics_reflective = cy.caustics_refractive = False; cy.sample_clamp_indirect = 8
    sc.render.film_transparent = True; sc.view_settings.view_transform = 'Khronos PBR Neutral'; sc.render.use_persistent_data = True
    im = sc.render.image_settings; im.file_format, im.color_mode, im.color_depth, im.compression = 'PNG', 'RGBA', '8', 40; sc.render.resolution_x, sc.render.resolution_y = w, h


cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam


# ==================== the cases ====================
def glass(prof):
    m = bpy.data.materials.new('glass'); m.use_nodes = True; N, Lk = m.node_tree.nodes, m.node_tree.links; N.remove(N['Principled BSDF'])
    fr, tr, gl, mx = (N.new('ShaderNode' + k) for k in ('Fresnel', 'BsdfTransparent', 'BsdfGlossy', 'MixShader')); fr.inputs[0].default_value, gl.inputs['Roughness'].default_value = 1.45, .02
    Lk.new(fr.outputs[0], mx.inputs[0]); Lk.new(tr.outputs[0], mx.inputs[1]); Lk.new(gl.outputs[0], mx.inputs[2]); Lk.new(mx.outputs[0], N['Material Output'].inputs[0]); return loft('glass', prof, m)


def hole(z=-.006):
    m = bpy.data.materials.new('hole'); m.use_nodes = True; N, Lk = m.node_tree.nodes, m.node_tree.links; N.remove(N['Principled BSDF']); h = N.new('ShaderNodeHoldout'); Lk.new(h.outputs[0], N['Material Output'].inputs[0])
    loft('hole', [(1.0, z), (.001, z)], m)


def lugs(s, x, y0, far, z0, drop, w0, w1, h0, h1, m, rnd=.7, n=40):
    """an arm for the strap: it bends down and ends round"""
    T = np.linspace(0, 1, n); end = np.sqrt(np.maximum(.02, 1 - np.maximum(0, (T - .90) / .10) ** 2))
    b = band('lug', [(s * (y0 + far * t), z0 - .03 * t - drop * t ** 2.3) for t in T], list((w0 + (w1 - w0) * T ** 1.6) * end), list((h0 + (h1 - h0) * T) * end), m, rnd); b.location.x = x


def dome(r, z, up, n=40): return [(max(1e-4, r * k / n), z + up * (1 - (k / n) ** 2) ** (.8 if up > .15 else 1)) for k in range(n, -1, -1)]


def wrap(s, y0, z0, far=5.2, drop=2.75, n=90):
    """the way of a strap round a wrist: s = 1 above, -1 below"""
    return [(s * (y0 + far * math.sin(a)), z0 - drop + drop * math.cos(a)) for a in np.linspace(0, 1.35, n)]


def straps(kind, y0, z0, w0, w1, th, m, extra=None):
    for s in (1, -1):
        p = wrap(s, y0, z0); half = [w1 + (w0 - w1) * math.exp(-i / 13) for i in range(len(p))]; thick = [th * (.86 + .14 * math.exp(-i / 10)) for i in range(len(p))]
        rib = None
        if kind == 'ribs':
            # deep soft grooves across, a flat field at the sides
            rib = lambda i, x: -.052 * (max(0, math.cos(i * 2 * math.pi / 7.5)) ** 3) * max(0, 1 - abs(x) ** 8 * 2.2) if i > 5 else 0
        if kind == 'pad':
            rib = lambda i, x: .040 * math.cos(x * math.pi / 2) ** .6 * min(1, i / 5) if abs(x) < 1 else 0
        band('strap', p, half, thick, m, .9, rib)
        if extra: extra(s, p, half, thick)


def stitches(m):
    def go(s, p, half, thick):
        V, F = [], []; d, at = 0, .16
        for i in range(len(p) - 1):
            L = math.dist(p[i], p[i + 1]); ty, tz = (p[i + 1][0] - p[i][0]) / L, (p[i + 1][1] - p[i][1]) / L
            while at < d + L:
                u = at - d
                for x in (half[i] - .075, -half[i] + .075):
                    o = len(V)
                    for k in range(7):
                        q = (k / 6 - .5) * .066; r = .0125 * math.sqrt(max(.06, 1 - (2 * abs(k / 6 - .5)) ** 4)); up = thick[i] / 2 + .016
                        V += [(x + r * math.cos(j * math.pi / 4), p[i][0] + ty * (u + q) - s * tz * (up + r * math.sin(j * math.pi / 4)), p[i][1] + tz * (u + q) + s * ty * (up + r * math.sin(j * math.pi / 4))) for j in range(8)]
                    F += [(o + k * 8 + j, o + k * 8 + (j + 1) % 8, o + k * 8 + 8 + (j + 1) % 8, o + k * 8 + 8 + j) for k in range(6) for j in range(8)]
                at += .098
            d += L
        obj('thread', V, F, m, 60)
    return go


BLACK = dict(Base_Color=(.0015, .0015, .0018, 1), Roughness=.10)


def orb():
    """a pebble of glass: the dome goes over the edge into the polished body; round crown"""
    al = mat('al', Base_Color=hexc('#c9ccd2'), Metallic=1.0, Roughness=.16); st = mat('band', bump=(60, (1, 1, 1), .003, .25), Base_Color=hexc('#2b2e36'), Roughness=.52, Sheen_Weight=.15)
    loft('edge', [(.998, -.004), (1.06, -.004), (1.15, -.045), (1.185, -.11)], mat('black', **BLACK))
    glass([(1.215, -.15), (1.205, -.085), (1.175, -.02), (1.12, .035)] + dome(1.05, .075, .085))
    loft('body', rounded([(1.196, -.10), (1.222, -.125), (1.232, -.18), (1.20, -.32), (1.08, -.47), (.80, -.55), (.1, -.56)], .06), al)
    c = loft('crown', rounded([(.001, .135), (.07, .13), (.118, .10), (.124, .0), (.06, -.02), (.06, -.10)], .03), al, seg=240, wob=lambda a, r, z: 1 - (.022 * (.5 + .5 * math.cos(a * 40)) ** 2 if r > .1 else 0)); c.matrix_world = Matrix.Translation((1.215, .0, -.20)) @ Matrix.Rotation(math.radians(90), 4, 'Y')
    pill('button', (.05, .34, .085), .025, al, (1.105, .60, -.215), rot=Matrix.Rotation(math.radians(29), 4, 'Z'))
    straps('plain', .96, -.30, .80, .70, .17, st)


def forge():
    """a big cushion of sandblasted titanium, a raised round ring, orange crown between two buttons, ribbed orange band"""
    ti = mat('ti', bump=(150, (1, 1, 1), .0016, .30), Base_Color=hexc('#a39d94'), Metallic=1.0, Roughness=.34); ti2 = mat('ti2', bump=(3, (1, 1, 1), .001, .1), Base_Color=hexc('#b4aea5'), Metallic=1.0, Roughness=.20)
    st = mat('band', bump=(70, (1, 1, 1), .003, .2), Base_Color=hexc('#e2560f'), Roughness=.55, Sheen_Weight=.1); hot = mat('hot', Base_Color=hexc('#ff6310'), Roughness=.34, Coat_Weight=.4)
    sq = cushion(3.4)
    loft('edge', [(.998, -.004), (1.085, -.004)], mat('black', **BLACK)); glass([(1.08, 0.)] + dome(1.075, .015, .012))
    loft('ring', rounded([(1.078, -.02), (1.078, .055), (1.10, .075), (1.195, .062), (1.225, .02), (1.235, -.03)], .014), ti2)
    loft('ticks', [(1.236, -.03), (1.25, -.035)], mat('dark', Base_Color=(.006, .006, .007, 1), Roughness=.5))
    loft('body', rounded([(1.245, -.03, 0), (1.262, -.018, .10), (1.335, -.035, 1), (1.40, -.085, 1), (1.415, -.17, 1), (1.40, -.38, 1), (1.27, -.52, 1), (.2, -.55, 1)], .035), ti, sq)
    x = 1.415
    c = loft('crown', rounded([(.001, .185), (.118, .185), (.142, .165), (.142, .035), (.09, .02), (.09, -.10)], .016), ti2, seg=240, wob=lambda a, r, z: 1 - (.05 * (.5 + .5 * math.cos(a * 26)) ** 4 if r > .13 else 0)); c.matrix_world = Matrix.Translation((x - .02, 0, -.215)) @ Matrix.Rotation(math.radians(90), 4, 'Y')
    r = loft('hotring', rounded([(.146, .070), (.153, .066), (.153, .044), (.146, .040)], .003), hot, seg=240); r.matrix_world = Matrix.Translation((x - .02, 0, -.215)) @ Matrix.Rotation(math.radians(90), 4, 'Y')
    for y in (.54, -.54):
        pill('button', (.13, .36, .17), .035, ti2, (x + .012, y, -.215), rot=Matrix.Rotation(math.radians(9 if y > 0 else -9), 4, 'Z'))
    pill('guard', (.10, 1.62, .27), .05, ti, (x - .055, 0, -.215))
    straps('ribs', 1.20, -.26, .98, .84, .22, st)


def atelier():
    """round steel with a turning ring with a coin edge; stitched leather"""
    st = mat('steel', Base_Color=hexc('#d6d7da'), Metallic=1.0, Roughness=.085); sat = mat('satin', bump=(10, (1, 1, 60), .003, .3), Base_Color=hexc('#c6c7ca'), Metallic=1.0, Roughness=.24); le = mat('leather', bump=(42, (1, 1, 1), .012, .55), Base_Color=hexc('#4a2a17'), Roughness=.42, Coat_Weight=.12)
    loft('edge', [(.998, -.004), (1.05, -.004)], mat('black', **BLACK)); glass([(1.045, 0.)] + dome(1.04, .012, .010))
    ring = mat('ring', bump=(4, (1, 1, 1), .001, .1), Base_Color=hexc('#1b1c20'), Metallic=1.0, Roughness=.20)
    loft('in', rounded([(1.043, -.02), (1.043, .060), (1.052, .074)], .008), st)
    loft('slope', rounded([(1.052, .074), (1.075, .098), (1.198, .128), (1.212, .120)], .010), ring)
    # small cut marks in the ring, one for each minute
    V, F = [], []
    for i in range(60):
        a = math.pi / 2 - i * math.pi / 30; r0, r1, w = (1.092, 1.182, .0085) if i % 5 == 0 else (1.136, 1.176, .0045)
        q = lambda r, s: (r * math.cos(a) - s * math.sin(a), r * math.sin(a) + s * math.cos(a), .098 + (r - 1.075) / .123 * .030 + .0022); o = len(V); V += [q(r0, -w), q(r1, -w), q(r1, w), q(r0, w)]; F.append((o, o + 1, o + 2, o + 3))
    obj('cuts', V, F, mat('cut', Base_Color=hexc('#e8e6df'), Metallic=.4, Roughness=.3), smooth=False)
    loft('coin', rounded([(1.212, .120), (1.236, .104), (1.240, .02), (1.222, .006)], .010), st, seg=1920, wob=lambda a, r, z: 1 - (.0135 * (.5 + .5 * math.cos(a * 120)) ** 2.5 if r > 1.23 else 0), angle=60)
    loft('body', rounded([(1.205, .006), (1.205, -.008), (1.245, -.018), (1.262, -.06), (1.262, -.24), (1.20, -.36), (.2, -.40)], .022), sat)
    for y in (.52, -.52):
        a = math.asin(y / 1.30); pill('button', (.10, .30, .115), .042, st, (1.292 * math.cos(a), y, -.14), rot=Matrix.Rotation(a, 4, 'Z'))
    for s in (1, -1):
        for x in (.725, -.725): lugs(s, x, .90, .44, -.13, .32, .112, .070, .20, .12, st, .5)
    straps('pad', 1.03, -.23, .635, .54, .155, le, stitches(mat('thread', Base_Color=hexc('#c9a27c'), Roughness=.6, Sheen_Weight=.4)))


def circle():
    """thin and round, flat buttons, soft one-colour band"""
    al = mat('al', bump=(140, (1, 1, 1), .0008, .2), Base_Color=hexc('#bfc3ca'), Metallic=1.0, Roughness=.27); pol = mat('pol', Base_Color=hexc('#d4d7dc'), Metallic=1.0, Roughness=.10); st = mat('band', bump=(70, (1, 1, 1), .002, .2), Base_Color=hexc('#d9d4cb'), Roughness=.6, Sheen_Weight=.15)
    loft('edge', [(.998, -.004), (1.125, -.004)], mat('black', **BLACK)); glass([(1.122, 0.)] + dome(1.115, .012, .010))
    loft('rim', rounded([(1.120, -.015), (1.120, .012), (1.132, .020), (1.158, .004), (1.170, -.025)], .008), pol)
    loft('body', rounded([(1.170, -.025), (1.184, -.05), (1.190, -.12), (1.180, -.25), (1.10, -.35), (.2, -.38)], .035), al)
    for y in (.44, -.44):
        a = math.asin(y / 1.20); pill('button', (.065, .30, .090), .030, pol, (1.205 * math.cos(a), y, -.135), rot=Matrix.Rotation(a, 4, 'Z'))
    for s in (1, -1):
        for x in (.695, -.695): lugs(s, x, .90, .34, -.14, .25, .122, .070, .17, .10, al, .8)
    straps('plain', 1.0, -.21, .60, .56, .14, st)


def square():
    """a flat cushion with a round glass on it; two pill buttons; band as wide as the cushion's side"""
    al = mat('al', bump=(140, (1, 1, 1), .0008, .2), Base_Color=hexc('#c3c6cc'), Metallic=1.0, Roughness=.30); pol = mat('pol', Base_Color=hexc('#d6d9de'), Metallic=1.0, Roughness=.12); st = mat('band', bump=(70, (1, 1, 1), .002, .2), Base_Color=hexc('#3c4558'), Roughness=.58, Sheen_Weight=.15); sq = cushion(3.1)
    loft('edge', [(.998, .036), (1.095, .036)], mat('black', **BLACK)); glass([(1.092, .040)] + dome(1.085, .052, .010))
    loft('rim', rounded([(1.092, .0), (1.092, .052), (1.104, .060), (1.128, .044), (1.140, .0)], .009), pol)
    loft('gap', [(1.139, .002), (1.150, .0)], mat('dark', Base_Color=(.01, .01, .012, 1), Roughness=.5))
    loft('body', rounded([(1.146, .002, 0), (1.162, .010, .15), (1.240, -.004, 1), (1.300, -.050, 1), (1.312, -.12, 1), (1.29, -.25, 1), (1.18, -.35, 1), (.2, -.38, 1)], .040), al, sq)
    for y in (.40, -.40): pill('button', (.075, .30, .095), .032, pol, (1.318, y, -.135), rot=Matrix.Rotation(math.radians(5 if y > 0 else -5), 4, 'Z'))
    straps('plain', 1.10, -.20, .80, .62, .145, st)


def cases(out, names):
    W, H = 1400, 1800; engine(144, W, H)
    sky([(0, .02), (.30, .10), (.46, .55), (.53, .12), (.72, .45), (.86, 1.6), (1, .8)], .72)
    light('key', (-3.6, 4.6, 6.5), (0, 0, 0), (3.4, 2.4), 520, (1, .985, .96)); light('fill', (5.5, -1.0, 5.0), (0, 0, 0), (1.6, 5), 130, (.90, .95, 1)); light('rim', (4.6, 4.8, 1.2), (0, 0, -.2), (.8, 5), 210); light('left', (-6, -1.8, 1.4), (0, 0, -.2), (.7, 5), 130); light('low', (0, -6.5, 2.6), (0, 0, -.2), (5, .8), 90)
    views = {'front': (0, 0, 14.0, 124), 'turn': (-24, 13, 14.0, 124)}
    for name in names:
        for o in [o for o in sc.collection.objects if o.type == 'MESH']: bpy.data.objects.remove(o)
        globals()[name](); hole(.032 if name == 'square' else -.006)
        for v, (az, el, dist, lens) in views.items():
            t0 = time.time(); az, el = math.radians(az), math.radians(el); d = Vector((math.sin(az) * math.cos(el), -math.sin(el), math.cos(az) * math.cos(el))); x = Vector((0, 1, 0)).cross(d).normalized(); y = d.cross(x)
            cam.matrix_world = Matrix.Translation(d * dist) @ Matrix((x, y, d)).transposed().to_4x4(); cam.data.sensor_fit, cam.data.sensor_width, cam.data.lens = 'VERTICAL', 36, lens; cam.data.sensor_height = 36
            sc.render.filepath = os.path.join(out, f'{name}-{v}.png'); bpy.ops.render.render(write_still=True)
            from bpy_extras.object_utils import world_to_camera_view
            z = .038 if name == 'square' else 0; q = [world_to_camera_view(sc, cam, Vector(p)) for p in ((-1, 1, z), (1, 1, z), (1, -1, z), (-1, -1, z))]
            json.dump([[p.x * W, (1 - p.y) * H] for p in q], open(os.path.join(out, f'{name}-{v}.json'), 'w')); print(f'## {name}-{v} {time.time() - t0:.0f}s', flush=True)


# ==================== the figures ====================
def figures(src, out, kind, ds):
    """Each figure from straight above, as parts that the watch colours itself:
    -shade = white matt clay (how light each place is) · -l -m -r = only the shine, light from the left, middle, right · -cast = only the shadow on the plate · -two = the yarns of the second colour"""
    S = 480; engine(96, S, S); cam.data.type, cam.data.ortho_scale = 'ORTHO', 2.4; cam.matrix_world = Matrix.Translation((0, 0, 8)); im = sc.render.image_settings; sc.view_settings.view_transform = 'Raw' if False else 'Standard'
    floor = obj('floor', [(-9, -9, 0), (9, -9, 0), (9, 9, 0), (-9, 9, 0)], [(0, 1, 2, 3)], mat('floor', Base_Color=(.6, .6, .6, 1), Roughness=1.0)); floor.is_shadow_catcher = True
    sky([(0, .25), (.4, .45), (.6, .8), (1, 1.1)], .55)
    L = {'l': [light('l1', (-3.6, 2.6, 4.2), (0, 0, 0), (2.4, 1.0), 260)], 'r': [light('r1', (3.6, 2.6, 4.2), (0, 0, 0), (2.4, 1.0), 260)], 'm': [light('m1', (-1.4, 4.4, 4.6), (0, 0, 0), (3.0, 1.1), 280)]}
    low = light('low', (0, -5.0, 3.0), (0, 0, 0), (6, 1.6), 26)
    clay = mat('clay', Base_Color=(.80, .80, .80, 1), Roughness=.9, Specular_IOR_Level=0.0); wet = mat('wet', Base_Color=(0, 0, 0, 1), Roughness=.13 if kind == 'puff' else .45, Specular_IOR_Level=.5, Coat_Weight=1.0 if kind == 'puff' else 0, Coat_Roughness=.04)
    yarn = mat('yarn', bump=(90, (1, 1, 1), .004, .6), Base_Color=(.80, .80, .80, 1), Roughness=.8, Specular_IOR_Level=0.0, Sheen_Weight=.25)
    glow = lambda v: (lambda m: (m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].__setattr__('default_value', (0, 0, 0, 1)), m.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].__setattr__('default_value', 0), m.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].__setattr__('default_value', (v, v, v, 1)), m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].__setattr__('default_value', 1), m)[-1])(mat(f'glow{v}'))
    white, black = glow(1), glow(0)

    tone = None

    def shot(name, side, o, mats, room=True, floor_=False, seen=True):
        t0 = time.time(); o.data.materials.clear()
        for m in mats: o.data.materials.append(m)
        if tone is not None: o.data.polygons.foreach_set('material_index', tone)  # clear() forgets which yarn has which colour
        for z, ls in L.items():
            for x in ls: x.hide_render = z != side
        low.hide_render = not room; sc.world.node_tree.nodes['Background'].inputs[1].default_value = .55 if room else .0; floor.hide_render = not floor_; o.visible_camera = seen
        sc.render.filepath = os.path.join(out, name + '.png'); bpy.ops.render.render(write_still=True); print(f'## {name} {time.time() - t0:.0f}s', flush=True)

    for d in ds:
        q = np.load(f'{src}/{kind}{d}.npz'); o = obj('figure', q['v'], q['f'], [clay], 70)
        tone = q['k'] if kind == 'rope' else None
        base = [yarn, yarn] if kind == 'rope' else [clay]
        shot(f'{kind}{d}-shade', 'm', o, base, floor_=False)
        shot(f'{kind}{d}-cast', 'm', o, base, floor_=True, seen=False)
        if kind == 'rope': shot(f'{kind}{d}-two', 'm', o, [black, white], room=False)
        for side in 'lmr' if kind == 'puff' else 'm': shot(f'{kind}{d}-{side}', side, o, [wet] * len(base), room=kind == 'puff')
        json.dump(dict(wide=float(q['wide']), ends=[list(map(float, e)) for e in q['ends']] if 'ends' in q else []), open(os.path.join(out, f'{kind}{d}.json'), 'w')); bpy.data.objects.remove(o)


# ==================== pieces of ice ====================
def ice(out, which):
    """Each piece from above, once over a black and once over a white floor: how much of the floor comes through = white - black. So it can lie in any drink."""
    S = 440; engine(420, S, S); cy = sc.cycles; cy.max_bounces = cy.transmission_bounces = 18; cy.transparent_max_bounces = 24; sc.view_settings.view_transform = 'Standard'; sc.render.film_transparent = False
    cam.data.type, cam.data.ortho_scale = 'ORTHO', 2.5; cam.matrix_world = Matrix.Translation((0, 0, 8))
    sky([(0, .10), (.35, .22), (.62, .55), (1, 1.1)], .85)
    light('key', (-2.6, 2.8, 4.6), (0, 0, 0), (2.6, 1.0), 420); light('side', (3.8, -1.0, 3.0), (0, 0, 0), (.7, 3.0), 150); light('rim', (-3.6, -2.6, 2.2), (0, 0, 0), (2.6, .5), 90, (.85, .95, 1))
    fl = bpy.data.materials.new('floor'); fl.use_nodes = True; N, Lk = fl.node_tree.nodes, fl.node_tree.links; N.remove(N['Principled BSDF']); em = N.new('ShaderNodeEmission'); Lk.new(em.outputs[0], N['Material Output'].inputs[0])
    obj('floor', [(-40, -40, -1.3), (40, -40, -1.3), (40, 40, -1.3), (-40, 40, -1.3)], [(0, 1, 2, 3)], fl)
    clear = mat('clear', Base_Color=(.965, .985, 1, 1), Roughness=.02, IOR=1.31, Transmission_Weight=1.0)
    air = mat('air', Base_Color=(1, 1, 1, 1), Roughness=.0, IOR=.763, Transmission_Weight=1.0)
    veil = bpy.data.materials.new('veil'); veil.use_nodes = True; N, Lk = veil.node_tree.nodes, veil.node_tree.links; N.remove(N['Principled BSDF'])
    tr, df, mx, no, rm = (N.new('ShaderNode' + k) for k in ('BsdfTransparent', 'Emission', 'MixShader', 'TexNoise', 'MapRange')); df.inputs[0].default_value = (.93, .97, 1, 1); df.inputs[1].default_value = .85
    no.inputs['Scale'].default_value = 5; rm.inputs['From Min'].default_value, rm.inputs['From Max'].default_value, rm.inputs['To Max'].default_value = .38, .74, .62
    Lk.new(no.outputs[0], rm.inputs[0]); Lk.new(rm.outputs[0], mx.inputs[0]); Lk.new(tr.outputs[0], mx.inputs[1]); Lk.new(df.outputs[0], mx.inputs[2]); Lk.new(mx.outputs[0], N['Material Output'].inputs[0])
    for c in which:
        rng = np.random.default_rng(int(c) * 7 + 3); t0 = time.time(); made = []
        hx, hy, hz, r = .84 + rng.uniform(-.05, .05), .84 + rng.uniform(-.05, .05), .72, .27; n = 90
        g = np.linspace(-1, 1, n); u, v = np.meshgrid(g, g, indexing='ij'); one = np.ones_like(u); V, F = [], []
        for k, (a, b, w) in enumerate(((u, v, one), (v, u, -one), (one, u, v), (-one, v, u), (v, one, u), (u, -one, v))):
            P = np.stack((a * hx, b * hy, w * hz), -1).reshape(-1, 3); core = np.clip(P, [-(hx - r), -(hy - r), -(hz - r)], [hx - r, hy - r, hz - r]); d = P - core
            d /= np.maximum(np.linalg.norm(d, axis=1), 1e-6)[:, None]; P = core + d * r
            wave = sum(A * np.sin(P @ np.array(q) + f) for A, q, f in ((.018, rng.uniform(-6, 6, 3), rng.uniform(0, 6)), (.012, rng.uniform(-11, 11, 3), rng.uniform(0, 6)), (.006, rng.uniform(-20, 20, 3), rng.uniform(0, 6))))
            P += d * wave[:, None]
            P[:, 2] -= .17 * np.exp(-((P[:, 0] - .04) ** 2 + (P[:, 1] + .03) ** 2) / .20) * np.clip(P[:, 2] / hz, 0, 1) ** 2  # the dent of a melting piece
            V.append(P); i, j = np.meshgrid(np.arange(n - 1), np.arange(n - 1), indexing='ij'); i, j = i.ravel(), j.ravel(); o = k * n * n
            F.append(np.stack((i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1), 1) + o)
        body = obj('ice', np.concatenate(V), np.concatenate(F), clear, 180)
        bpy.context.view_layer.objects.active = body; body.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=.0015); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT'); body.data.shade_smooth(); made.append(body)
        V, F = [], []                                                              # cracks: thin white veils from the middle to the outside
        for _ in range(24):
            a, e = rng.uniform(0, 2 * math.pi), rng.uniform(-.5, .5); L = rng.uniform(.28, .56); d = np.array((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e) * .7)); s = np.cross(d, rng.normal(size=3)); s /= np.linalg.norm(s); w = rng.uniform(.05, .13); m = 9; o = len(V)
            for q in range(m):
                t = q / (m - 1); mid = d * L * (.06 + t) + np.array((.03, -.02, -.05)); wd = w * math.sin(math.pi * min(1, t * .9 + .1)) * (1 + .3 * math.sin(q * 2.3 + a)); V += [mid + s * wd, mid - s * wd]
            F += [(o + 2 * q, o + 2 * q + 1, o + 2 * q + 3, o + 2 * q + 2) for q in range(m - 1)]
        made.append(obj('veils', V, F, veil, 180))
        for _ in range(46):                                                        # air bubbles, long ones point to the middle
            a, L = rng.uniform(0, 2 * math.pi), rng.uniform(.12, .58); z = rng.uniform(-.35, .3); rr = rng.uniform(.008, .028)
            bpy.ops.mesh.primitive_uv_sphere_add(radius=rr, segments=14, ring_count=8, location=(math.cos(a) * L, math.sin(a) * L, z)); b = bpy.context.object; b.scale = (rng.uniform(1, 2.6), 1, 1); b.rotation_euler = (0, 0, a); b.data.shade_smooth(); b.data.materials.append(air); made.append(b)
        root = bpy.data.objects.new('root', None); sc.collection.objects.link(root)
        for o in made: o.parent = root
        root.rotation_euler = (math.radians(rng.uniform(-13, 13)), math.radians(rng.uniform(-13, 13)), 0)
        for name, f in (('b', 0), ('w', 1)):
            em.inputs[1].default_value = f; sc.render.filepath = os.path.join(out, f'ice{c}-{name}.png'); bpy.ops.render.render(write_still=True); print(f'## ice{c}-{name} {time.time() - t0:.0f}s', flush=True)
        for o in made + [root]: bpy.data.objects.remove(o)


os.makedirs(argv[1] if argv[0] in ('cases', 'ice') else argv[2], exist_ok=True)
if argv[0] == 'cases': cases(os.path.abspath(argv[1]), argv[2].split(','))
elif argv[0] == 'ice': ice(os.path.abspath(argv[1]), argv[2])
else: figures(argv[1], os.path.abspath(argv[2]), argv[3], argv[4])
