"""ads.where3d: Blender draws seven places. In each one stands the same watch; through its glass you come into the next.
blender -b --factory-startup -P ads/where3d.py -- <dials> <out> <samples> <percent> [part/parts]     LOOK=seconds,seconds
Out: <picture>-<place>.png (two of them while a window is open).   x right, y up, z to the eye; the middle of the dial is the middle of its world."""
import math, os, random, sys, time
import bpy
import numpy as np
from mathutils import Matrix, Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import where as A
argv = sys.argv[sys.argv.index('--') + 1:]; DIALS, OUT = map(os.path.abspath, argv[:2]); SPP, PCT = int(argv[2]), int(argv[3]); PART, PARTS = map(int, (argv[4] if len(argv) > 4 else '0/1').split('/'))
os.makedirs(OUT, exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; TAU = 2 * math.pi
src = open(os.path.join(HERE, 'watch_src.py'), encoding='utf-8').read(); exec(src[src.index('# ---------- shapes ----------'):src.index('# ---------- the phone')])
lin = lambda h: tuple((lambda c: c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4)(int(h[i:i + 2], 16) / 255) for i in (1, 3, 5))
C4 = lambda h: (*lin(h), 1)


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
    def m(s, op, *a): return s('Math', *a, operation=op).outputs[0]
    def to(s, a, n, k): s.L.new(a, n.inputs[k])
    def ramp(s, x, *stops):
        n = s('ValToRGB', x); e = n.color_ramp.elements
        while len(e) < len(stops): e.new(.5)
        for q, (p, c) in zip(e, stops): q.position = p; q.color = C4(c) if isinstance(c, str) else c if isinstance(c, tuple) else (c, c, c, 1)
        return n.outputs[0]
    def mix(s, f, a, b, kind='MIX'):
        n = s.N.new('ShaderNodeMix'); n.data_type = 'RGBA'; n.blend_type = kind
        for i, v in ((0, f), (6, a), (7, b)):
            if hasattr(v, 'is_output'): s.L.new(v, n.inputs[i])
            else: n.inputs[i].default_value = C4(v) if isinstance(v, str) else v
        return n.outputs[2]
    def noise(s, v, scale, detail=4, rough=.5, w=None):
        n = s('TexNoise', v, noise_dimensions='4D' if w is not None else '3D'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail; n.inputs['Roughness'].default_value = rough
        if w is not None: s.L.new(w, n.inputs['W']) if hasattr(w, 'is_output') else setattr(n.inputs['W'], 'default_value', w)
        return n.outputs[0]
    def bump(s, h, dist, p, strength=1.):
        b = s('Bump'); b.inputs['Distance'].default_value = dist; b.inputs['Strength'].default_value = strength; s.to(h, b, 'Height'); s.to(b.outputs[0], p, 'Normal'); return b
    def scaled(s, v, x, y, z): return s('VectorMath', v, (x, y, z), operation='MULTIPLY').outputs[0]


CLOCKS = []      # value nodes that hold the second
def second(n): v = n.N.new('ShaderNodeValue'); CLOCKS.append(v.outputs[0]); return v.outputs[0]


# ---------- the watch: one and the same steel for all seven ----------
for o in list(bpy.data.objects):
    if o.name.split('.')[0] in ('coin', 'strap', 'thread', 'disc'): bpy.data.objects.remove(o)
def setp(m, **kw):
    for k, v in kw.items(): m.node_tree.nodes['Principled BSDF'].inputs[k.replace('_', ' ')].default_value = v
setp(polish, Base_Color=(.80, .795, .785, 1), Roughness=.09); setp(black, Base_Color=(.004, .004, .004, 1), Roughness=.35, Specular_IOR_Level=.2); setp(satin, Base_Color=(.70, .695, .685, 1), Roughness=.27)
PARTS_ = [(o.data, o.matrix_world.copy(), o.name.split('.')[0]) for o in bpy.data.objects if o.parent == WATCH]; DIALMESH = face_.data
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
SWEEP_LIKE = (sweep, principled, obj)
LC, LA, LB = -1.55, 1.62, 1.62; BASE = -LB - .065                             # the strap is a closed loop: the watch stands on it
def loop(name, mat, seam):
    a0 = math.asin(.985 / LB); a = np.linspace(a0, TAU / 2 * 2 - a0, 150); p = [(LB * math.sin(q), LC + LA * math.cos(q)) for q in a]; u = np.linspace(0, 1, 150); e = np.minimum(u, 1 - u); half = .565 - .07 * np.clip(e / .2, 0, 1); thick = .15 - .03 * np.clip(e / .2, 0, 1)
    o = [sweep('strap', p, list(half), list(thick), mat, 0., .8)]; P = np.array(p); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; V, F = [], []
    for at in np.arange(.12, s[-1] - .1, .088):
        y, z, h, th = (np.interp(at, s, q) for q in (P[:, 0], P[:, 1], half, thick)); y2, z2 = np.interp(at + .01, s, P[:, 0]), np.interp(at + .01, s, P[:, 1]); d = np.array([y2 - y, z2 - z]); d /= np.linalg.norm(d); n = np.array([y, z - LC]); n /= np.linalg.norm(n)
        for x in (h - .07, -h + .07):
            b = len(V)
            for k in range(7):
                w = (k / 6 - .5) * .058; r = .0095 * math.sqrt(max(.05, 1 - (2 * abs(k / 6 - .5)) ** 4))
                for j in range(8): q = th / 2 + r * math.sin(j * math.pi / 4); V.append((x + r * math.cos(j * math.pi / 4), y + d[0] * w + n[0] * q, z + d[1] * w + n[1] * q))
            F += [(b + k * 8 + j, b + k * 8 + (j + 1) % 8, b + k * 8 + 8 + (j + 1) % 8, b + k * 8 + 8 + j) for k in range(6) for j in range(8)]
    return o + [obj('thread', V, F, seam, 60)]
def leather(name, h, grain=.5, rough=.46, **kw): return principled(name, bump=(34, (1, 1, 1), .006, grain), **{**dict(Base_Color=C4(h), Roughness=rough, Coat_Weight=.12, Coat_Roughness=.35, Sheen_Weight=.10), **kw})
#        strap, seam, how much the dial takes of the room's light, how much it shines itself
LOOKS = (('#e9e2d2', '#1f7f6c', .55, .62), ('#d9826a', '#fff0e2', .55, .62), ('#0c6f6c', '#f2e6c8', .50, .68), ('#1f5a36', '#efe6c6', .55, .62), ('#a3201c', '#f4ead8', .40, .74), ('#26282d', '#f08a2c', .18, .88), ('#7a4a26', '#e9c48c', .22, .86))


class Place:
    """everything of one world, and its watch"""
    def __init__(s, k):
        s.k, s.live, s.tick = k, [], []; was = set(bpy.data.objects); s.hub = bpy.data.objects.new(f'hub{k}', None); sc.collection.objects.link(s.hub)
        for me, mw, name in PARTS_: o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); o.parent = s.hub; o.matrix_local = mw; o.visible_shadow = name != 'glass'
        st, th, a, b = LOOKS[k]
        for o in loop('strap', leather(f'strap{k}', st), principled(f'thread{k}', Base_Color=C4(th), Roughness=.55, Sheen_Weight=.3)): o.parent = s.hub
        m, N, Lk = new(f'dial{k}'); N.remove(N['Principled BSDF']); n = Net(m); s.img = n('TexImage', interpolation='Cubic', extension='EXTEND'); g = s.img.outputs[0]; df = n('BsdfDiffuse', n('VectorMath', g, (a,) * 3, operation='MULTIPLY').outputs[0]); e = n('Emission', g, b); Lk.new(n('AddShader', df.outputs[0], e.outputs[0]).outputs[0], N['Material Output'].inputs[0])
        me = DIALMESH.copy(); me.materials.clear(); me.materials.append(m); o = bpy.data.objects.new('dial', me); sc.collection.objects.link(o); o.parent = s.hub; o.location = (0, 0, .004)
        s.world = bpy.data.worlds.new(f'world{k}'); s.world.use_nodes = True; s.focus, s.open = 0., .06; WORLDS[k](s); s.all = [o for o in bpy.data.objects if o not in was]
    def show(s, on):
        for o in s.all: o.hide_render = not on


def lamp(name, kind, at, to, energy, color=(1, 1, 1), glossy=False, **kw):
    o = bpy.data.objects.new(name, bpy.data.lights.new(name, kind)); sc.collection.objects.link(o); o.data.energy = energy; o.data.color = color; o.matrix_world = Matrix.Translation(at) @ (Vector(at) - Vector(to)).to_track_quat('Z', 'Y').to_matrix().to_4x4(); o.visible_glossy = glossy; o.visible_camera = False
    for k, v in kw.items(): setattr(o.data, k, v)
    return o
def softbox(at, size, power, color=(1, 1, 1)):
    """a lamp that only steel and glass see"""
    o = lamp('box', 'AREA', at, (0, 0, 0), power, color, True, shape='RECTANGLE', size=size[0], size_y=size[1]); o.visible_diffuse = False; o.visible_transmission = False; return o
def boxes(k=1., warm=(1, 1, 1)): return [softbox((-9, 8, 7), (5, 8), 620 * k, warm), softbox((10, -1, 5), (1.6, 11), 260 * k), softbox((0, 13, 3), (9, 3), 300 * k, warm)]
def quad(name, c, u, v, mat, n=(1, 1)):
    c, u, v = map(np.array, (c, u, v)); a, b = n; V = [tuple(c + u * (2 * i / a - 1) + v * (2 * j / b - 1)) for j in range(b + 1) for i in range(a + 1)]; return obj(name, V, [(j * (a + 1) + i, j * (a + 1) + i + 1, (j + 1) * (a + 1) + i + 1, (j + 1) * (a + 1) + i) for j in range(b) for i in range(a)], mat, uvs=[(i / a, j / b) for j in range(b + 1) for i in range(a + 1)])
def block(x0, x1, y0, y1, z0, z1, mat, r=.05, name='block'):
    me = bpy.data.meshes.new(name); me.from_pydata([(x, y, z) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)], [], [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    b = o.modifiers.new('b', 'BEVEL'); b.width = min(r, .49 * min(x1 - x0, y1 - y0, z1 - z0)); b.segments = 2 if min(x1 - x0, y1 - y0, z1 - z0) < .05 else 4; me.materials.append(mat); me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(50)); return o
def put(o, at=(0, 0, 0), rot=(0, 0, 0), s=1.): o.location = at; o.rotation_euler = [math.radians(q) for q in rot]; o.scale = (s,) * 3 if np.isscalar(s) else s; return o


def sky(pl, stops, clouds=None, strength=1., air=None, gloss=1., scale=9., cover=(.50, .68), drift=.004, top=.30):
    """a sky by height (0 = the horizon, 1 = the upper edge of the picture), with soft clouds. air = light for cloth and stone if it shall differ"""
    n = Net(pl.world); d = n('TexCoord').outputs['Generated']; x = n('SeparateXYZ', d); h = n.m('DIVIDE', x.outputs[1], top); col = n.ramp(h, *stops)
    if clouds:
        t = second(n); v = n('VectorMath', n.scaled(d, 1., 2.3, 1.), n('CombineXYZ', n.m('MULTIPLY', t, drift)).outputs[0], operation='ADD').outputs[0]; f = n.noise(v, scale, 7, .56); f = n('MapRange', f, *cover, 0., 1., interpolation_type='SMOOTHSTEP').outputs[0]; low = n('MapRange', n.noise(n('VectorMath', v, (0, -.022, 0), operation='ADD').outputs[0], scale, 7, .56), cover[0], cover[1] + .1, 0., 1.).outputs[0]
        fade_ = n('MapRange', h, .02, .16, 0., 1.).outputs[0]; col = n.mix(n.m('MULTIPLY', f, fade_), col, n.mix(low, clouds[0], clouds[1]))
    bg = n.N['Background']; n.to(col, bg, 0); lp = n('LightPath'); s = n.mix(lp.outputs['Is Camera Ray'], (gloss,) * 3 + (1,), (strength,) * 3 + (1,)); s = n.mix(lp.outputs['Is Diffuse Ray'], s, ((air if air is not None else strength),) * 3 + (1,)); n.to(s, bg, 1)


def ocean(pl, y, colour, wave=1., tile=46., rep=(5, 9), near=-7., rough=.05, speed=1., wind=9., seed=3):
    bpy.ops.mesh.primitive_plane_add(size=1); o = bpy.context.object; m = o.modifiers.new('o', 'OCEAN'); m.geometry_mode = 'GENERATE'; m.repeat_x, m.repeat_y = rep; m.resolution = m.viewport_resolution = 11; m.spatial_size = int(tile); m.size = 1.; m.wave_scale = wave; m.choppiness = 1.1; m.wind_velocity = wind; m.wave_scale_min = .02; m.random_seed = seed; m.wave_alignment = .25
    w = principled(f'water{pl.k}', Base_Color=C4(colour), Roughness=rough, IOR=1.333, Specular_IOR_Level=.5); n = Net(w); n.bump(n.noise(n.scaled(n('TexCoord').outputs['Object'], .8, 1.6, 1.), 2.2, 5, .6, w=second(n)), .05, n.N['Principled BSDF'], .5); o.data.materials.append(w)
    bpy.context.view_layer.update(); o.rotation_euler = (-math.pi / 2, 0, 0); o.location = (-tile * (rep[0] / 2 - .5), y, near - tile / 2); pl.tick.append(lambda t: setattr(m, 'time', 4 + t * speed)); return o, w


def frond(L=5., n=34, droop=.55, width=1.5, mat=None, seed=0, name='frond', thin=.085):
    """one palm leaf: along x, hanging in -y; its leaves stand in the x-z plane with a soft V"""
    r = random.Random(seed); V, F = [], []; at = lambda u: np.array([L * u * (1 - .12 * u), L * (.28 * u - droop * u * u), 0.])
    for i in range(61):
        u = i / 60; q = at(u); w = .045 * (1 - .85 * u); V += [tuple(q + np.array([0, w * .6, 0])), tuple(q + np.array([0, -w * .4, w])), tuple(q + np.array([0, -w * .4, -w]))]
    F += [(3 * i + a, 3 * i + 3 + a, 3 * i + 3 + (a + 1) % 3, 3 * i + (a + 1) % 3) for i in range(60) for a in range(3)]
    for i in range(n):
        u = .14 + .86 * i / (n - 1); q = at(u); tx = at(min(1, u + .01)) - at(u - .01); tx /= np.linalg.norm(tx); l = width * (math.sin(math.pi * (.12 + .86 * u)) ** .7 + .10) * r.uniform(.92, 1.05)
        for sd in (1, -1):
            d = tx * (.62 + .5 * u) + np.array([0, .16 + r.uniform(-.06, .06), 0]) + np.array([0, 0, sd]) * (1. - .35 * u); d /= np.linalg.norm(d); up = np.array([0, 1., 0]); ac = np.cross(d, up); ac /= np.linalg.norm(ac); b = len(V)
            for j in range(9):
                v = j / 8; c = q + d * l * v + np.array([0, -.30 * l * v * v, 0]); w = thin * (1 - (2 * max(0, v - .25) / 1.5) ** 1.6) * min(1, .45 + 3 * v) * (L / 5); w = max(w, .002); V += [tuple(c - ac * w + up * w * .5), tuple(c), tuple(c + ac * w + up * w * .5)]
            F += [(b + 3 * j + a, b + 3 * j + a + 1, b + 3 * j + 4 + a, b + 3 * j + 3 + a) for j in range(8) for a in (0, 1)]
    return obj(name, V, F, mat, 80)
def leafmat(name, a='#1f6a2c', b='#7fb23c', glow=.35):
    m = principled(name, Roughness=.38, Specular_IOR_Level=.45); n = Net(m); p = n.N['Principled BSDF']; f = n.noise(n('TexCoord').outputs['Object'], 1.1, 3); col = n.ramp(f, (.3, a), (.72, b)); n.to(col, p, 'Base Color'); tr = n('BsdfTranslucent', col); n.L.new(n('MixShader', glow, p.outputs[0], tr.outputs[0]).outputs[0], n.N['Material Output'].inputs[0]); return m


# ---------- 0: an open window by the sea ----------
def sea(pl):
    sky(pl, ((0., '#cfe6f2'), (.10, '#a5d3ee'), (.42, '#4fa3de'), (1., '#1f74c4')), ('#ffffff', '#d5e2ee'), air=.85, scale=10.5, cover=(.55, .72))
    lamp('sun', 'SUN', (-7, 9, 8), (0, 0, 0), 3.4, (1., .95, .86), angle=math.radians(1.2)); lamp('glitter', 'SUN', (-3.2, 7., -20), (0, 0, 0), 1.6, (1, .97, .9), True, angle=math.radians(5)); boxes(.8, (1., .97, .92)); ocean(pl, -13., '#05506e', 1.1, rep=(4, 12), near=-12.)
    wall = principled('plaster', Base_Color=C4('#f1ebdf'), Roughness=.85); n = Net(wall); co = n('TexCoord').outputs['Object']; n.bump(n.noise(co, 1.6, 8, .62), .10, n.N['Principled BSDF'], .55)
    block(-9, 9, BASE - .55, BASE, -3.9, 2.2, wall, .10, 'sill'); block(-9, 9, -12, BASE - .62, -3.4, 1.2, wall, .1)
    green = principled('shutter', Base_Color=C4('#17806b'), Roughness=.42, Coat_Weight=.15, bump=(20, (1, 12, 1), .004, .4)); iron = principled('iron', Base_Color=(.02, .02, .022, 1), Roughness=.5, Metallic=.6)
    for s in (1, -1):
        e = bpy.data.objects.new('hinge', None); sc.collection.objects.link(e); ps = [block(0, .20, BASE, 9, -.07, .07, green, .02), block(2.0, 2.2, BASE, 9, -.07, .07, green, .02), block(.2, 2.0, BASE, BASE + .22, -.06, .06, green, .02)]
        for i in range(50): q = block(.18, 2.02, -.085, .085, -.018, .018, green, .010); q.rotation_euler = (math.radians(-38), 0, 0); q.location = (0, BASE + .36 + .19 * i, 0); q.data.transform(Matrix()); ps.append(q)
        ps += [block(-.10, .55, y - .05, y + .05, .07, .12, iron, .015) for y in (-.9, 2.9)]
        for q in ps: q.parent = e
        put(e, (s * 1.52, 0, -2.2), (0, -62 if s > 0 else 180 + 62, 0))
    # a branch with pink flowers hangs in from above
    r = random.Random(4); pink = principled('pink', Roughness=.55, Sheen_Weight=.3); n = Net(pink); inf = n('ObjectInfo').outputs['Random']; col = n.ramp(inf, (0., '#c2185b'), (.55, '#e8367f'), (1., '#ff7fb0')); p = n.N['Principled BSDF']; n.to(col, p, 'Base Color'); tr = n('BsdfTranslucent', col); n.L.new(n('MixShader', .45, p.outputs[0], tr.outputs[0]).outputs[0], n.N['Material Output'].inputs[0]); gr = leafmat('bougain', '#2c6a2a', '#6fa63a')
    def petal(w, L, mat, name): q = [(x, y) for y in np.linspace(0, 1, 8) for x in (-1, 0, 1)]; return obj(name, [(w * x * math.sin(math.pi * (.06 + .9 * y)) ** .8, L * y, .16 * L * (abs(x) * .8 + y * y * 1.1)) for x, y in q], [(3 * j + a, 3 * j + a + 1, 3 * j + a + 4, 3 * j + a + 3) for j in range(7) for a in (0, 1)], mat, 80).data
    P, G = petal(.15, .34, pink, 'petal'), petal(.11, .36, gr, 'leaf'); [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.data in (P, G)]; pl.sway = bpy.data.objects.new('branch', None); sc.collection.objects.link(pl.sway); pl.sway.location = (-2.1, 4.3, -1.2)
    def bit(me, c, e, s): o = bpy.data.objects.new('bit', me); sc.collection.objects.link(o); o.parent = pl.sway; o.location = c; o.rotation_euler = e; o.scale = (s,) * 3
    for i in range(74):
        u = r.random(); c = np.array([.15 + 1.5 * u + r.gauss(0, .16), -.35 - 1.05 * (1 - u) ** 1.2 * 1.3 - .35 * u + r.gauss(0, .20), r.gauss(0, .22)]); yaw = r.uniform(0, TAU); el = r.uniform(.3, 1.3)
        if i % 5 == 4: bit(G, c, (r.uniform(-.8, .8), r.uniform(-.8, .8), r.uniform(0, TAU)), r.uniform(.8, 1.2)); continue
        M = Matrix.Rotation(r.uniform(-.9, .9), 3, 'X') @ Matrix.Rotation(r.uniform(-.9, .9), 3, 'Y')
        for j in range(3): bit(P, c, (M @ Matrix.Rotation(TAU * j / 3 + yaw, 3, 'Z') @ Matrix.Rotation(.75, 3, 'X')).to_euler(), r.uniform(.8, 1.1))
    pl.tick.append(lambda t: setattr(pl.sway, 'rotation_euler', (0, .05 * math.sin(t * .9), .030 * math.sin(t * 1.25 + .4)))); pl.open = .045


# ---------- 1: a sun court, seen from above ----------
def court(pl):
    sky(pl, ((0., '#bfe0f5'), (1., '#5aa9e0')), ('#ffffff', '#e6eef5'), strength=1., air=.62, gloss=.9, scale=3., top=1., cover=(.48, .66)); G = LC - LA - .10
    stone = principled('court', Roughness=.62, Specular_IOR_Level=.35); n = Net(stone); p = n.N['Principled BSDF']; co = n('TexCoord').outputs['Object']; s = n('SeparateXYZ', co); r = n('VectorMath', co, operation='LENGTH').outputs['Value']; a = n.m('DIVIDE', n.m('ARCTAN2', s.outputs[1], s.outputs[0]), TAU / 12)
    grain = n.ramp(n.noise(co, 9, 9, .7), (.3, '#eba78f'), (.7, '#f6c6b2')); chips = n('TexVoronoi', co); chips.inputs['Scale'].default_value = 16; ch = n.m('LESS_THAN', chips.outputs[0], .20); grain = n.mix(n.m('MULTIPLY', ch, .5), grain, n.ramp(n('SeparateXYZ', chips.outputs[1]).outputs[0], (0., '#fff1e4'), (.5, '#c9735b'), (1., '#fbdac8')))
    wob = lambda x, e, c: n.m('SUBTRACT', 1., n('MapRange', n.m('ABSOLUTE', n.m('SUBTRACT', x, c)), e, e + .012, 0., 1.).outputs[0]); joints = None
    ja = n.m('MULTIPLY', n.m('ABSOLUTE', n.m('SUBTRACT', n.m('FRACT', a), .5)), n.m('MULTIPLY', r, TAU / 12)); ja = n.m('LESS_THAN', ja, .016)
    for c in (1.3, 4.55, 6.2, 7.8, 9.4): q = wob(r, .014, c); joints = q if joints is None else n.m('MAXIMUM', joints, q)
    band_ = n.m('MAXIMUM', wob(r, .10, 1.93), wob(r, .10, 3.52)); col = n.mix(n.m('MAXIMUM', joints, ja), grain, '#8a4a3a'); col = n.mix(band_, col, n.mix(.25, '#fff4e6', grain)); n.to(col, p, 'Base Color'); n.bump(n.m('MULTIPLY', n.m('MAXIMUM', joints, ja), -1.), .02, p, .8)
    quad('court', (0, 0, G), (30, 0, 0), (0, 30, 0), stone)
    water = principled('mirror', Base_Color=C4('#2b86c4'), Roughness=.03, IOR=1.6, Specular_IOR_Level=1.); n = Net(water); p = n.N['Principled BSDF']; co = n('TexCoord').outputs['Object']; n.bump(n.noise(co, 2.2, 3, .5, w=second(n)), .03, p, .35); f = n.noise(n('VectorMath', co, n('CombineXYZ', n.m('MULTIPLY', second(n), .05)).outputs[0], operation='ADD').outputs[0], .55, 7, .58); n.to(n.ramp(f, (.46, '#2486d0'), (.66, '#b5d8f0')), p, 'Base Color')
    lathe('ring', [(3.28, 0), (2.06, 0)], water).location = (0, 0, G + .012)
    marble = principled('curb', Base_Color=C4('#fdf3e6'), Roughness=.4)
    for c in (1.98, 3.36): lathe('curb', rounded([(c + .085, -.02), (c + .085, .09), (c - .085, .09), (c - .085, -.02)], .03), marble).location = (0, 0, G)
    boat = principled('boat', Base_Color=C4('#d8452c'), Roughness=.4); sail = principled('sail', Base_Color=(.95, .93, .88, 1), Roughness=.7); pl.boat = bpy.data.objects.new('boat', None); sc.collection.objects.link(pl.boat); h = obj('hull', [(x * .30, y * .11 * math.cos(x * 1.35) ** .8, z) for z in (0, .09) for x, y in [(math.cos(i / 24 * TAU), math.sin(i / 24 * TAU)) for i in range(24)]], [(i, (i + 1) % 24, 24 + (i + 1) % 24, 24 + i) for i in range(24)] + [tuple(range(24, 48))], boat); h.parent = pl.boat; q = obj('sail', [(-.16, 0, .12), (.20, 0, .12), (.02, 0, .62)], [(0, 1, 2)], sail); q.parent = pl.boat
    def go(t): w = math.pi / 2 - TAU * (15 + t - .6) / 60; pl.boat.location = (2.72 * math.cos(w), 2.72 * math.sin(w), G + .03); pl.boat.rotation_euler = (0, 0, w - math.pi / 2)
    pl.tick.append(go); lamp('sun', 'SUN', (-7.5, 5.2, 6.2), (0, 0, 0), 4.3, (1., .90, .74), angle=math.radians(.8)); boxes(.8, (1., .93, .85))
    m = leafmat('palm1'); pl.palm = bpy.data.objects.new('palm', None); sc.collection.objects.link(pl.palm); pl.palm.location = (-8.7, 9.0, 3.2)         # only its shade is in the picture
    for i in range(8): o = frond(5.2, 30, .35, 1.5, m, i); o.parent = pl.palm; o.rotation_euler = (math.pi / 2, 0, TAU * i / 8 + .3); o.visible_camera = False; o.visible_glossy = False
    pl.tick.append(lambda t: setattr(pl.palm, 'rotation_euler', (0, 0, .07 * math.sin(t * .8)))); pl.focus, pl.open = -.3, .05


# ---------- 2: a pool, seen from above ----------
def pool(pl):
    sky(pl, ((0., '#d9f2f2'), (1., '#8fd2df')), strength=1., air=.55, gloss=.6, top=1.); floor = new('pool'); m, N, Lk = floor; N.remove(N['Principled BSDF']); n = Net(m); co = n('TexCoord').outputs['Object']; t = second(n)
    wob = n('VectorMath', n('TexNoise', co, noise_dimensions='4D').outputs[1], (.5, .5, .5), operation='SUBTRACT'); nn = [q for q in n.N if q.type == 'TEX_NOISE'][0]; nn.inputs['Scale'].default_value = .42; nn.inputs['Detail'].default_value = 1.5; n.to(n.m('MULTIPLY', t, .35), nn, 'W'); v = n('VectorMath', co, n.scaled(wob.outputs[0], 1.1, 1.1, 0), operation='ADD').outputs[0]
    s = n('SeparateXYZ', v); edge = lambda x, k, w: n('MapRange', n.m('ABSOLUTE', n.m('SUBTRACT', n.m('FRACT', n.m('DIVIDE', x, k)), .5)), .5 - w, .5, 0., 1.).outputs[0]; grid = n.m('MAXIMUM', edge(s.outputs[0], .62, .045), edge(s.outputs[1], .62, .045)); cell = n('TexWhiteNoise', n('VectorMath', n('VectorMath', v, (.62,) * 3, operation='DIVIDE').outputs[0], (0, 0, .5), operation='ADD').outputs[0]); fl = n('VectorMath', n('VectorMath', v, (.62, .62, 1e6), operation='DIVIDE').outputs[0], operation='FLOOR').outputs[0]; n.to(fl, cell, 0)
    col = n.mix(grid, n.ramp(cell.outputs[0], (0., '#0b8f8c'), (.5, '#12a5a0'), (1., '#2bbab2')), '#0a6f72')
    def net(scale, sp, off): w2 = n('TexVoronoi', n('VectorMath', n('VectorMath', co, n.scaled(wob.outputs[0], 1.9, 1.9, 0), operation='ADD').outputs[0], n('CombineXYZ', off, off, n.m('DIVIDE', n.m('MULTIPLY', t, sp), scale)).outputs[0], operation='ADD').outputs[0], voronoi_dimensions='3D', feature='SMOOTH_F1'); w2.inputs['Scale'].default_value = scale; w2.inputs['Smoothness'].default_value = .25; return n.m('POWER', n('MapRange', w2.outputs[0], .12, .78, 0., 1.).outputs[0], 3.6)
    c = n.m('ADD', net(.62, .55, 0.), n.m('MULTIPLY', net(1.05, .7, 7.), .6)); lit = n.m('ADD', .50, n.m('MULTIPLY', c, 2.3)); r = n('VectorMath', co, operation='LENGTH').outputs['Value']; lit = n.m('MULTIPLY', lit, n('MapRange', r, 2.5, 9.5, 1.08, .72).outputs[0])
    d = n('BsdfDiffuse', col); e = n('Emission', col, n.m('MULTIPLY', lit, .62)); Lk.new(n('AddShader', d.outputs[0], e.outputs[0]).outputs[0], N['Material Output'].inputs[0]); quad('pool', (0, 0, -7.4), (22, 0, 0), (0, 22, 0), m)
    m, N, Lk = new('surface'); N.remove(N['Principled BSDF']); n = Net(m); co = n('TexCoord').outputs['Object']; t = second(n); r = n('VectorMath', co, operation='LENGTH').outputs['Value']; h = n.m('ADD', n.noise(co, .95, 3, .5, w=n.m('MULTIPLY', t, .5)), n.m('MULTIPLY', n.m('SINE', n.m('SUBTRACT', n.m('MULTIPLY', r, 7.), n.m('MULTIPLY', t, 4.2))), n.m('MULTIPLY', .05, n.m('EXPONENT', n.m('MULTIPLY', n.m('SUBTRACT', r, 1.2), -.55)))))
    b = n('Bump'); b.inputs['Distance'].default_value = .32; n.to(h, b, 'Height'); fr = n('Fresnel', 1.33); n.to(b.outputs[0], fr, 'Normal'); tr = n('BsdfTransparent', (.80, .97, .96, 1)); gl = n('BsdfGlossy'); gl.inputs['Roughness'].default_value = .03; n.to(b.outputs[0], gl, 'Normal'); Lk.new(n('MixShader', n.m('MULTIPLY', fr.outputs[0], 1.6), tr.outputs[0], gl.outputs[0]).outputs[0], N['Material Output'].inputs[0]); o = quad('surface', (0, 0, -.46), (22, 0, 0), (0, 22, 0), m); o.visible_shadow = False
    stone = principled('travertine', Roughness=.6); n = Net(stone); p = n.N['Principled BSDF']; n.to(n.ramp(n.noise(n.scaled(n('TexCoord').outputs['Object'], 1, 5, 1), 1.4, 9, .65), (.3, '#b98d62'), (.7, '#ead2ac')), p, 'Base Color'); lathe('rim', rounded([(16, .2), (7.4, .2), (7.4, -7.4)], .25), stone)
    white = principled('frangipani', Roughness=.5, Subsurface_Weight=.25, Subsurface_Radius=(.1, .08, .05)); n = Net(white); p = n.N['Principled BSDF']; rr = n('VectorMath', n('TexCoord').outputs['Object'], operation='LENGTH').outputs['Value']; n.to(n.ramp(rr, (.05, '#f5a81c'), (.24, '#ffe08a'), (.42, '#fffaf0')), p, 'Base Color'); V, F = [], []
    for j in range(5):
        M = Matrix.Rotation(TAU * j / 5, 3, 'Z'); b0 = len(V)
        for iy in range(12):
            y = iy / 11
            for ix in range(9): x = ix / 4 - 1; w = .235 * math.sin(math.pi * (.07 + .86 * y)) ** .75 * (.55 + .6 * y); V.append(tuple(M @ Vector((w * x + .09 * y * y, .60 * y, .05 + .10 * y + .10 * y * y * x * .9 + .05 * x + .05 * abs(x) * y))))
        F += [(b0 + iy * 9 + ix, b0 + iy * 9 + ix + 1, b0 + iy * 9 + ix + 10, b0 + iy * 9 + ix + 9) for iy in range(11) for ix in range(8)]
    f0 = obj('flower', V, F, white, 80)
    for k, (x, y, s_, a) in enumerate(((1.22, 3.02, .9, 20), (-1.35, -1.95, .86, 70), (.75, -2.35, .62, 140), (-3.8, 4.6, 1., 10), (4.1, -5.2, 1., 80))):
        o = f0 if not k else bpy.data.objects.new('flower', f0.data)
        if k: sc.collection.objects.link(o)
        put(o, (x, y, -.44), (0, 0, a), s_); pl.tick.append(lambda t, o=o, x=x, y=y, a=a, k=k: (setattr(o, 'location', (x + .07 * math.sin(t * .5 + k), y + .05 * math.cos(t * .42 + k), -.44 + .02 * math.sin(t * 1.4 + k))), setattr(o, 'rotation_euler', (.05 * math.sin(t * 1.2 + k), .05 * math.cos(t + k), math.radians(a) + .10 * math.sin(t * .3 + k)))))
    lamp('sun', 'SUN', (-5, 6.5, 9), (0, 0, 0), 3.0, (1., .96, .88), angle=math.radians(3)); boxes(.9); pl.open = .05


# ---------- 3: between palms under white iron and glass ----------
def garden(pl):
    sky(pl, ((0., '#a9d2e8'), (.35, '#5fa9dc'), (1., '#2f7fc4')), ('#ffffff', '#dfe8ef'), air=.95, scale=7., cover=(.46, .66))
    lamp('sun', 'SUN', (6.5, 9.5, 5.5), (0, 0, 0), 3.6, (1., .96, .86), angle=math.radians(1.)); boxes(.75)
    iron = principled('white iron', Base_Color=(.86, .87, .84, 1), Roughness=.4); Z = -34.
    bar = lambda P, r: sweep3(P, r, iron)
    for x in np.arange(-15, 15.1, 2.5): bar([(x, -14, Z), (x, 30, Z)], .13 if round(x / 2.5) % 3 else .30)
    for y in np.arange(-13, 30, 3.4): bar([(-16, y, Z), (16, y, Z)], .12)
    for R_ in (5.2, 7.5, 12.6): bar([(R_ * math.cos(q), 5.5 + R_ * math.sin(q), Z + .3) for q in np.linspace(0, math.pi, 40)], .24)
    marble = principled('marble', Roughness=.16, Coat_Weight=.3); n = Net(marble); p = n.N['Principled BSDF']; co = n('TexCoord').outputs['Object']; w = n('TexWave', n('VectorMath', co, n.scaled(n('TexNoise', co).outputs[1], 2.2, 2.2, 2.2), operation='ADD').outputs[0]); w.inputs['Scale'].default_value = .32; n.to(n.ramp(w.outputs[1], (0., '#cfd3cd'), (.10, '#ecece6'), (1., '#f5f4ee')), p, 'Base Color')
    o = lathe('table', rounded([(1e-3, 0), (4.3, 0), (4.3, -.34), (1e-3, -.34)], .08), marble); put(o, (0, BASE, -1.6), (-90, 0, 0)); block(-.5, .5, -16, BASE - .3, -2.1, -1.1, iron, .2)
    dark = leafmat('leaf a', '#0f4a22', '#3f8a35'); light_ = leafmat('leaf b', '#2a7a30', '#9cc84a', .45); pl.f = []
    def hang(x, y, z, L, rz, ry, mat, seed, rx=0., droop=.5): o = frond(L, 34, droop, L * .30, mat, seed); M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(ry), 4, 'Y') @ Matrix.Rotation(math.radians(rz), 4, 'Z') @ Matrix.Rotation(math.radians(rx), 4, 'X'); o.matrix_world = M; pl.f.append((o, M, seed)); return o
    r = random.Random(11)
    for k, (x, y, z, L, rz, ry, rx) in enumerate(((-3.4, 1.0, -3.4, 4.2, 18, 10, 62), (-3.5, -1.0, -3.0, 3.6, -2, 15, 50), (-3.2, -2.2, -2.4, 3.0, 16, 20, 70), (3.5, .2, -3.8, 4.0, 14, 172, 60), (3.3, -1.6, -3.0, 3.2, 12, 165, 66), (3.9, 3.0, -4.5, 4.6, -12, 176, 48), (-4.0, 3.4, -4.6, 4.4, -14, 4, 52))): hang(x, y, z, L, rz, ry, light_ if k % 2 else dark, k, rx)
    for k in range(20): s = -1 if k % 2 else 1; hang(s * r.uniform(4.2, 7.5), r.uniform(-7, 4.5), r.uniform(-22, -9), r.uniform(5, 8), r.uniform(-8, 42), (180 if s > 0 else 0) + r.uniform(-25, 25), dark if r.random() < .6 else light_, 20 + k, r.uniform(25, 75))
    for k in range(4): hang((-1, 1, -1, 1)[k] * 4.6, 4.6 + .6 * k, 3.4 - k, 4.4, -25, (0, 180, 20, 160)[k], dark, 50 + k, 30).visible_camera = False     # only their shade falls on the watch and the table
    def breeze(t):
        for o, M, s in pl.f: o.matrix_world = M @ Matrix.Rotation(.022 * math.sin(t * 1.1 + s * 1.7), 4, 'Z') @ Matrix.Rotation(.03 * math.sin(t * .8 + s), 4, 'X')
    pl.tick.append(breeze); pl.open = .11
def sweep3(P, r, mat, m=10):
    P = [Vector(p) for p in P]; V, F = [], []
    for i, p in enumerate(P):
        d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); a = d.cross(Vector((0, 0, 1))).normalized(); b = d.cross(a); V += [tuple(p + a * r * math.cos(TAU * j / m) + b * r * math.sin(TAU * j / m)) for j in range(m)]
    for i in range(len(P) - 1): F += [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for j in range(m)]
    return obj('bar', V, F, mat, 50)


# ---------- 4: an island in the evening ----------
def island(pl):
    sky(pl, ((0., '#ffb27a'), (.10, '#f78f78'), (.28, '#a9618c'), (.60, '#46407e'), (1., '#191f4e')), ('#f7a08c', '#6a4b86'), strength=.95, air=.75, gloss=.85, scale=8., cover=(.50, .74)); ocean(pl, -5.2, '#07203a', 1.0, tile=40., rep=(4, 12), near=-2., rough=.07, seed=9)
    lamp('glow', 'SUN', (-5, 3.0, -9), (0, 0, 0), 2.4, (1., .58, .36), angle=math.radians(6)); lamp('moonside', 'SUN', (4, 6, 9), (0, 0, 0), .95, (.62, .72, 1.), angle=math.radians(12)); boxes(.5, (1., .80, .72))
    rock = principled('rock', Roughness=.30, Coat_Weight=.5, Coat_Roughness=.14); n = Net(rock); p = n.N['Principled BSDF']; co = n('TexCoord').outputs['Object']; f = n.noise(co, 1.3, 10, .62); n.to(n.ramp(f, (.3, '#161a22'), (.55, '#3a3f49'), (.8, '#6d6a6c')), p, 'Base Color'); n.bump(n.noise(co, 2.6, 12, .66), .25, p, .8)
    def boulder(x, y, z, s, seed):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=6, radius=1); o = bpy.context.object; me = o.data; P = np.array([v.co for v in me.vertices]); rr = np.random.default_rng(seed); k = np.zeros(len(P))
        for _ in range(26): d = rr.normal(size=3); d /= np.linalg.norm(d); k = np.maximum(k, (P @ d) - rr.uniform(.62, .86)) if _ else np.maximum(0, P @ d - .8); 
        cut_ = np.ones(len(P))
        for _ in range(30): d = rr.normal(size=3); d /= np.linalg.norm(d); c = P @ d; h = rr.uniform(.70, .93); cut_ = np.minimum(cut_, np.where(c > 1e-3, h / np.maximum(c, 1e-3), 9))
        Q = P * np.minimum(cut_, 1.)[:, None] * np.array(s); me.vertices.foreach_set('co', Q.astype(np.float32).ravel()); me.materials.append(rock); me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(40)); o.location = (x, y, z); return o
    top = boulder(0, BASE - 1.35, -1.7, (3.6, 1.6, 3.2), 5); bpy.context.view_layer.update(); hit = top.ray_cast(Vector((0, 9, 0)), Vector((0, -1, 0))); top.location.y += BASE - (top.location.y + hit[1].y) - .03
    for k in range(9): a = k * 2.4; boulder(4.3 * math.cos(a) * (1 + .3 * (k % 3)), BASE - 2.9 - .25 * (k % 4), -3 + 3.4 * math.sin(a), (1.9, 1.3, 1.7), 20 + k)
    # the tower
    X, Z, Y0, H_ = 3.75, -44., -6.5, 13.1; white = principled('tower', Base_Color=C4('#efe7dc'), Roughness=.6); red = principled('tower red', Base_Color=C4('#c62a20'), Roughness=.5); blackm = principled('rail', Base_Color=(.02, .02, .025, 1), Roughness=.4); hold = bpy.data.objects.new('tower', None); sc.collection.objects.link(hold); R_ = lambda u: 1.55 - .55 * u ** .8
    parts = [lathe('tower', [(R_(i / 5 + j / 40), H_ * (i / 5 + j / 40)) for j in range(9)], red if i % 2 else white, 96) for i in range(5)]; parts += [lathe('deck', rounded([(.5, H_ - .1), (1.42, H_), (1.42, H_ + .16), (.5, H_ + .2)], .04), blackm, 96), lathe('roof', rounded([(.98, H_ + 1.75), (1.02, H_ + 1.85), (.12, H_ + 2.55), (.06, H_ + 2.9), (1e-3, H_ + 2.95)], .04), red, 96)]
    parts += [block(.72 * math.cos(q) - .035, .72 * math.cos(q) + .035, .72 * math.sin(q) - .035, .72 * math.sin(q) + .035, H_ + .15, H_ + 1.8, blackm, .01) for q in np.arange(8) * TAU / 8]
    gm, N, Lk = new('lamp glow'); N.remove(N['Principled BSDF']); n = Net(gm); Lk.new(n('Emission', (1., .86, .55, 1), 26.).outputs[0], N['Material Output'].inputs[0]); parts.append(lathe('light', rounded([(1e-3, H_ + .45), (.36, H_ + .5), (.36, H_ + 1.5), (1e-3, H_ + 1.6)], .1), gm, 64))
    for o in parts: o.parent = hold
    put(hold, (X, Y0, Z), (-90, 0, 0)); islet = boulder(X - .4, Y0 - .3, Z, (6.5, 2.6, 4.), 77); pl.beam = bpy.data.objects.new('beam', None); sc.collection.objects.link(pl.beam); pl.beam.location = (X, Y0 + H_ + 1.0, Z)
    bm, N, Lk = new('beam'); N.remove(N['Principled BSDF']); n = Net(bm); x = n('SeparateXYZ', n('UVMap').outputs[0]); q = n.m('SUBTRACT', 1., n.m('ABSOLUTE', n.m('SUBTRACT', n.m('MULTIPLY', x.outputs[1], 2.), 1.))); e = n.m('MULTIPLY', n.m('POWER', q, 1.7), n.m('POWER', n.m('SUBTRACT', 1., x.outputs[0]), 1.6)); Lk.new(n('AddShader', n('BsdfTransparent').outputs[0], n('Emission', (1., .82, .52, 1), n.m('MULTIPLY', e, .95)).outputs[0]).outputs[0], N['Material Output'].inputs[0])
    for s in (1, -1): V = [(s * 30 * i / 20, (-1 if j == 0 else 1) * (.28 + 2.3 * i / 20), 0) for i in range(21) for j in (0, 1)]; o = obj('beam', V, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(20)], bm, uvs=[(i / 20, j) for i in range(21) for j in (0, 1)]); o.parent = pl.beam; o.visible_shadow = o.visible_diffuse = False
    def go(t): a = TAU * (t - 15.2) / 9.; pl.beam.scale = (max(.03, abs(math.cos(a))), 1, 1); pl.beam.rotation_euler = (0, 0, .10 * math.sin(a))
    pl.tick.append(go); pl.open = .06


# ---------- 5: over the earth ----------
def stars(n, d, scale, thr, power=1.):
    v = n('TexVoronoi', d); v.inputs['Scale'].default_value = scale; w = n('SeparateXYZ', v.outputs[1]); k = n.m('POWER', w.outputs[0], 7.); return n.m('MULTIPLY', n('MapRange', v.outputs[0], thr * .25, thr, 1., 0., interpolation_type='SMOOTHSTEP').outputs[0], n.m('MULTIPLY', n.m('ADD', k, .05), power))
def space(pl):
    n = Net(pl.world); d = n('TexCoord').outputs['Generated']; lp = n('LightPath'); s = n.m('ADD', stars(n, d, 55., .055, 2.2), stars(n, d, 120., .075, .7)); sh = n.mix(lp.outputs['Is Camera Ray'], (.030, .045, .085, 1), n('CombineXYZ', s, s, n.m('MULTIPLY', s, 1.12)).outputs[0]); n.to(sh, n.N['Background'], 0); n.N['Background'].inputs[1].default_value = 1.
    img_ = lambda f: bpy.data.images.load(os.path.join(HERE, '..', 'maps', f)); ER, EC = 64., (0, 11.5 - 64., -96.)
    m, N, Lk = new('earth'); N.remove(N['Principled BSDF']); n = Net(m); uv = n('UVMap').outputs[0]; col = n('TexImage', uv, image=img_('earth.jpg'), extension='EXTEND').outputs[0]; cl = n('TexImage', n('VectorMath', uv, n('CombineXYZ', n.m('MULTIPLY', second(n), .0006)).outputs[0], operation='ADD').outputs[0], image=img_('clouds.jpg'), extension='EXTEND').outputs[0]; col = n('Gamma', col, 1.25).outputs[0]; col = n.mix(n.m('MULTIPLY', n.m('POWER', n('RGBToBW', cl).outputs[0], 1.7), .92), col, (.93, .95, 1., 1)); lw = n('LayerWeight', .5).outputs[1]; col = n.mix(n.m('MULTIPLY', n.m('POWER', lw, 9.), .6), col, (.35, .62, 1., 1)); Lk.new(n('Emission', col, 1.05).outputs[0], N['Material Output'].inputs[0])
    f_ = np.array([0, 0, 12.]) - np.array(EC); f_ /= np.linalg.norm(f_); u_ = np.array([0, f_[2], -f_[1]]); A_, B_ = np.meshgrid(np.linspace(-.35, .35, 97), np.linspace(-.28, 1.12, 161)); A_, B_ = A_.ravel(), B_.ravel()
    V = np.array(EC) + ER * (np.sin(A_)[:, None] * np.array([1., 0, 0]) + (np.cos(A_) * np.cos(B_))[:, None] * f_ + (np.cos(A_) * np.sin(B_))[:, None] * u_); obj('earth', [tuple(v) for v in V], [(97 * j + i, 97 * j + i + 1, 97 * j + 98 + i, 97 * j + 97 + i) for j in range(160) for i in range(96)], m, 180, uvs=[((80 + math.degrees(a) * 1.6 - 46) / 68, (min(57., 1 + math.degrees(b) * 1.05) + 24) / 82) for a, b in zip(A_, B_)])
    m, N, Lk = new('air'); N.remove(N['Principled BSDF']); n = Net(m); g = n('NewGeometry'); c = n.m('ABSOLUTE', n('VectorMath', g.outputs['Normal'], g.outputs['Incoming'], operation='DOT_PRODUCT').outputs['Value']); e = n.m('MULTIPLY', n.m('MULTIPLY', n.m('POWER', n('MapRange', c, 0., .20, 0., 1.).outputs[0], 2.2), n('MapRange', c, .20, .42, 1., .05).outputs[0]), 1.1); Lk.new(n('AddShader', n('BsdfTransparent').outputs[0], n('Emission', (.22, .52, 1., 1), e).outputs[0]).outputs[0], N['Material Output'].inputs[0])
    bpy.ops.mesh.primitive_uv_sphere_add(segments=256, ring_count=128, radius=ER * 1.018, location=EC); o = bpy.context.object; o.data.materials.append(m); o.data.shade_smooth(); o.visible_diffuse = False
    lamp('sun', 'SUN', (-7, 6, 5), (0, 0, 0), 3.6, (1., .98, .95), angle=math.radians(.6)); lamp('earthlight', 'AREA', (0, -9, -4), (0, 0, -1), 420, (.42, .66, 1.), True, shape='DISK', size=12); boxes(.45); pl.float = True; pl.open = .05


# ---------- 6: between stars ... which are a screen on a desk ----------
def desk(pl):
    n = Net(pl.world); pl.air = n.N['Background']; pl.air.inputs[0].default_value = (.80, .88, 1., 1); DY = -6.0; ZS = -13.; pl.lamps = []
    m, N, Lk = new('screen'); N.remove(N['Principled BSDF']); n = Net(m); co = n('TexCoord').outputs['Object']; col = n('TexImage', n('VectorMath', co, (1 / 28, 1 / 28, 0), (.5, .5, 0), operation='MULTIPLY_ADD').outputs[0], image=bpy.data.images.load(os.path.join(HERE, '..', 'maps', 'saturn.jpg')), interpolation='Cubic', extension='EXTEND').outputs[0]
    gl = n('BsdfGlossy', (.002, .002, .002, 1)); gl.inputs['Roughness'].default_value = .22; Lk.new(n('AddShader', n('Emission', col, 1.25).outputs[0], gl.outputs[0]).outputs[0], N['Material Output'].inputs[0]); X0, X1, Y0, Y1 = -11.6, 9.4, -4.6, 9.3; pl.screen = quad('screen', ((X0 + X1) / 2, (Y0 + Y1) / 2, ZS), ((X1 - X0) / 2, 0, 0), (0, (Y1 - Y0) / 2, 0), m); pl.wide = quad('wide', (0, 0, ZS), (14, 0, 0), (0, 14, 0), m)
    bez = principled('monitor', Base_Color=(.022, .023, .026, 1), Roughness=.42)
    for b in ((X0 - .35, X0, Y0 - .75, Y1 + .35), (X1, X1 + .35, Y0 - .75, Y1 + .35), (X0, X1, Y1, Y1 + .35), (X0, X1, Y0 - .75, Y0)): block(*b, ZS - .5, ZS + .12, bez, .05)
    metal = principled('stand', Metallic=1., Base_Color=(.5, .5, .52, 1), Roughness=.35); block(-2.6, .6, DY, Y0 - .3, ZS - 1.4, ZS - .7, metal, .1); block(-4., 2., DY, DY + .14, ZS - 3, ZS + 1.4, metal, .06)
    wood = principled('desk', Roughness=.42, Coat_Weight=.15); n = Net(wood); p = n.N['Principled BSDF']; w = n.noise(n.scaled(n('TexCoord').outputs['Object'], .10, 1., 1.6), 1.5, 9, .6); n.to(n.ramp(w, (.3, '#b08a5e'), (.7, '#d8b78a')), p, 'Base Color'); block(-30, 30, DY - .8, DY, -24, 9, wood, .08)
    wall = principled('office wall', Base_Color=C4('#c9ccc9'), Roughness=.9); quad('wall', (0, 10, -25), (40, 0, 0), (0, 30, 0), wall); paper = principled('paper', Base_Color=C4('#f2efe6'), Roughness=.8)
    # the heap of files under the watch
    r = random.Random(8); y = DY; cols = ('#2f5f8f', '#d9d4c6', '#a8342c', '#e0a93a', '#eeeadf', '#3b6f56', '#d9d4c6', '#55585e'); hs = [.62, .50, .74, .46, .58, .66, .40]; k = (BASE - DY) / sum(hs)
    for i, h in enumerate(hs):
        h *= k; e = bpy.data.objects.new('file', None); sc.collection.objects.link(e); ps = [block(-3.3, 3.3, 0, .07, -2.3, 2.3, principled(f'f{i}', Base_Color=C4(cols[i]), Roughness=.55, bump=(40, (1, 1, 1), .004, .4)), .02), block(-3.3, 3.3, h - .07, h, -2.3, 2.3, bpy.data.materials[f'f{i}'], .02), block(-3.3, -3.2, 0, h, -2.3, 2.3, bpy.data.materials[f'f{i}'], .02)]; z = .09
        while z < h - .10: d = r.uniform(.018, .035); ps.append(block(-3.15, 3.18 + r.uniform(-.05, .05), z, z + d, -2.2, 2.20 + r.uniform(-.06, .06), paper, .004)); z += d + .004
        for q in ps: q.parent = e
        put(e, (r.uniform(-.25, .25), y, -1.5 + r.uniform(-.1, .1)), (0, r.uniform(-5, 5) if i < 6 else -2, 0)); y += h
    # notes on the screen's frame, a mug, keys, pens, a plant that has seen better days
    for x, yy, c, a in ((4.75, -1.7, '#ffd84a', 4), (5.0, -3.75, '#ff8fa8', -5), (-7.2, Y1 - .5, '#ffd84a', 3)):
        o = quad('note', (0, 0, 0), (.95, 0, 0), (0, .95, 0), principled('note' + c + str(x), Base_Color=C4(c), Roughness=.85), (6, 6)); put(o, (x, yy, ZS + .20), (-4, 0, a))
        for j, l in enumerate((.66, .50, .60)): q = quad('ink', (-.70 + l, .40 - .36 * j, .02), (l, 0, 0), (0, .035, 0), black); q.parent = o
    mug = principled('mug', Base_Color=C4('#f4f1ea'), Roughness=.18, Coat_Weight=.5); coffee = principled('coffee', Base_Color=C4('#2a1408'), Roughness=.08); g = bpy.data.objects.new('mug', None); sc.collection.objects.link(g)
    for o in (lathe('mug', rounded([(1e-3, 0), (.95, 0), (1.05, .15), (1.05, 2.5), (.95, 2.5), (.95, .2), (1e-3, .2)], .05), mug, 128), lathe('coffee', [(.95, 2.1), (1e-3, 2.1)], coffee, 64)): o.parent = g
    h_ = sweep3([(1.0 + .75 * math.sin(q), .0, 1.25 + .75 * math.cos(q)) for q in np.linspace(.15, math.pi - .15, 24)], .13, mug); h_.parent = g; put(g, (-2.55, BASE, -1.75), (-90, 205, 0), .60)
    keyc = principled('key', Base_Color=C4('#dcdcd8'), Roughness=.5); block(-10.5, -3.9, DY, DY + .35, -7.6, -3.2, principled('board', Base_Color=C4('#b9bab7'), Roughness=.5), .1)
    for a in range(12):
        for b_ in range(5): block(-10.3 + .53 * a, -9.86 + .53 * a, DY + .35, DY + .60, -7.4 + .82 * b_, -6.7 + .82 * b_, keyc, .05)
    pot = lathe('pens', rounded([(1e-3, 0), (.8, 0), (.8, 2.2), (.72, 2.2), (.72, .2), (1e-3, .2)], .04), principled('pot', Base_Color=C4('#3a3d42'), Roughness=.5), 96); put(pot, (-5.6, DY, -9.5), (-90, 0, 0))
    for i, c in enumerate(('#d33a2c', '#2a62b8', '#e6b422', '#222222')): a = i * 1.7; q = sweep3([(0, 0, 0), (0, 4.0 - .3 * i, 0)], .13, principled('pen' + c, Base_Color=C4(c), Roughness=.3)); put(q, (-5.6 + .3 * math.cos(a), DY + .2, -9.5 + .3 * math.sin(a)), (10 * math.sin(a), 0, -12 * math.cos(a)))
    pl.lamps = [(lamp('tube', 'AREA', (-3, 17, 4), (0, -2, -5), 1., (.90, .96, 1.), False, shape='RECTANGLE', size=16, size_y=5), 2500), (lamp('window', 'AREA', (16, 8, 6), (0, -2, -6), 1., (.80, .88, 1.), False, shape='RECTANGLE', size=7, size_y=9), 750)] + [(o, o.data.energy) for o in boxes(.55)[1:]]; pl.dim = [lamp('starlight', 'AREA', (-8, 7, 7), (0, 0, 0), 620, (1., .86, .66), True, shape='RECTANGLE', size=3, size_y=7), lamp('starlight2', 'AREA', (8, -2, 2), (0, 0, 0), 330, (.55, .68, 1.), True, shape='RECTANGLE', size=1.2, size_y=8)]; only = bpy.data.collections.new('only the watch'); [only.objects.link(o) for o in bpy.data.objects if o.parent == pl.hub]
    for o in pl.dim: o.light_linking.receiver_collection = only
    def go(t):
        k = A.light(t); pl.air.inputs[1].default_value = .02 + .40 * k; near = A.back(t) < .02; pl.wide.hide_render = not near; pl.screen.hide_render = near
        for o, e in pl.lamps: o.data.energy = e * k; o.hide_render = k == 0
    pl.tick.append(go); pl.open = .05


WORLDS = (sea, court, pool, garden, island, space, desk); PLACES = {}


def place(k):
    if k not in PLACES: b = time.time(); PLACES[k] = Place(k); print('## place', A.FACES[k], round(time.time() - b, 1), flush=True)
    for q, p in PLACES.items(): p.show(q == k)
    sc.world = PLACES[k].world; return PLACES[k]


# ---------- camera ----------
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; C = cam.data; C.sensor_fit = 'HORIZONTAL'; C.sensor_width = 36; C.dof.use_dof = True; C.clip_end = 900; C.clip_start = .05; cam.rotation_mode = 'QUATERNION'; C.shift_y = (A.MID - A.H / 2) / A.W
r = sc.render; r.engine = 'CYCLES'; c = sc.cycles; c.samples = SPP; c.use_denoising = True; c.max_bounces = 6; c.diffuse_bounces = 2; c.glossy_bounces = 3; c.transparent_max_bounces = 10; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 3; c.sample_clamp_direct = 12; c.use_adaptive_sampling = True; c.adaptive_threshold = .03; r.use_persistent_data = False
r.resolution_x, r.resolution_y, r.resolution_percentage = A.W, A.H, PCT; sc.view_settings.view_transform = 'Khronos PBR Neutral'; r.image_settings.color_depth = '8'; r.image_settings.compression = 15; r.use_motion_blur = True; r.motion_blur_shutter = 1.; r.motion_blur_position = 'CENTER'; sc.render.fps = 30
try: c.denoiser = 'OPENIMAGEDENOISE'
except Exception: pass


def keys(o, M0, M1):
    """from M0 to M1 while the lens is open"""
    o.rotation_mode = 'QUATERNION'; o.animation_data_clear(); q0 = None
    for f, M in ((0, M0), (2, M1)):
        l, q, s = M.decompose()
        if q0 and q0.dot(q) < 0: q.negate()
        q0 = q.copy(); o.location, o.rotation_quaternion = l, q
        for k in ('location', 'rotation_quaternion'): o.keyframe_insert(k, frame=f)
    a = o.animation_data.action
    for cu in (a.fcurves if hasattr(a, 'fcurves') and len(a.fcurves) else [x for l in a.layers for s_ in l.strips for b in s_.channelbags for x in b.fcurves]):
        for k in cu.keyframe_points: k.interpolation = 'LINEAR'


def eye(k, t): e, a, f = A.eye(k, t); z = (Vector(e) - Vector(a)).normalized(); x = Vector((0, 1, 0)).cross(z).normalized(); y = z.cross(x); return Matrix.Translation(e) @ Matrix((x, y, z)).transposed().to_4x4()
def body(k, t):
    """how the watch stands: still on its strap; in water and in space it floats"""
    a, b = A.turn(k, t); M = Matrix.Identity(4)
    if k == A.POOL: M = Matrix.Translation((.03 * math.sin(t * .9), .035 * math.sin(t * .7 + 1), .05 * math.sin(t * 1.3))) @ Matrix.Rotation(.045 * math.sin(t * .6), 4, 'Z') @ Matrix.Rotation(a * 2, 4, 'X') @ Matrix.Rotation(b, 4, 'Y')
    if k == A.SPACE: M = Matrix.Translation((.05 * math.sin(t * .6), .06 * math.sin(t * .8 + 1), 0)) @ Matrix.Rotation(.06 * math.sin(t * .5 + .6), 4, 'Z') @ Matrix.Rotation(a * 2.2, 4, 'X') @ Matrix.Rotation(b * 2.2, 4, 'Y')
    calm = 1 - A.soft((t - A.GO[k]) / .5) if k < 6 else 1.                    # before we fly in, it looks straight at us
    l, q, s = M.decompose(); return Matrix.Translation(l * calm) @ Matrix.Identity(3).to_quaternion().slerp(q, calm).to_matrix().to_4x4()


def scene(k, t):
    pl = place(k)
    for v in CLOCKS: v.default_value = t
    for f in pl.tick: f(t)
    d = .5 / A.FPS; keys(cam, eye(k, t - d), eye(k, t + d)); keys(pl.hub, body(k, t - d), body(k, t + d)); e, a, f = A.eye(k, t); C.lens = 36 * f / A.W; z = Vector(e).length; C.dof.focus_distance = max(.5, z - pl.focus); C.dof.aperture_fstop = C.lens * 1e-3 / (2 * pl.open * (z / 12.3) ** .5)
    p = os.path.join(DIALS, f'{round(t * 1000):06d}-{k}.png')
    if os.path.exists(p):
        if pl.img.image: bpy.data.images.remove(pl.img.image)
        pl.img.image = bpy.data.images.load(p)
    sc.frame_set(1)


if __name__ == '__main__':
    T = [float(x) for x in os.environ['LOOK'].split(',')] if os.environ.get('LOOK') else [f / A.FPS for f in range(A.N)]; T = [t for i, t in enumerate(T) if i % PARTS == PART]
    for k, t in sorted((k, t) for t in T for k in A.seen(t)):
        p = os.path.join(OUT, f'{round(t * A.FPS):04d}-{k}.png')
        if os.path.exists(p): continue
        b = time.time(); scene(k, t); g = time.time(); c.seed = round(t * A.FPS); r.filepath = p; bpy.ops.render.render(write_still=True); print('##', k, round(t, 3), round(g - b, 1), round(time.time() - b, 1), flush=True)
