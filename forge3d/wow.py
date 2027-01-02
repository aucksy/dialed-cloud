"""wow.py: Blender builds, lights and photographs a "never seen" face.   blender -b -P wow.py -- <scene> <look> <prep folder> out.png pixels samples
Units: 480 wide = the round screen, the middle is 0,0, y goes UP, z comes to the eye. wow_prep.py makes the shapes and prints before."""
import bpy, math, os, sys, time
import numpy as np
from mathutils import Matrix, Vector

name, look, prep, out, px, spp = sys.argv[sys.argv.index('--') + 1:][:6]; look, px, spp = int(look), int(px), int(spp); U = .01; t0 = time.time(); HERE = os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; col = sc.collection
lin = lambda c: c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4
hexc = lambda h, k=1: (*(lin(int(h[i:i + 2], 16) / 255) * k for i in (1, 3, 5)), 1)
at = lambda a, r, z=0.: (r * math.sin(math.radians(a)), r * math.cos(math.radians(a)), z)
load = lambda f: np.load(os.path.join(prep, f))
KIT = os.environ.get('KIT') == '1'; SHEET = os.environ.get('SHEET', ''); TAG = ''; HA, MA, SA = (0, 0, 0) if KIT else (304, 48, 216); SPOT = {}      # KIT: every moving part lies at 12 and is photographed alone (wow_kit.py)


def part(p=''):
    """all that is made from now on belongs to this moving part ('' = the dial that stands still)"""
    global TAG; TAG = p


# ---------- stuff ----------
def mat(n, base='#808080', rough=.4, metal=0., **kw):
    m = bpy.data.materials.new(n); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value = hexc(base) if isinstance(base, str) else (*base, 1); p.inputs['Roughness'].default_value, p.inputs['Metallic'].default_value = rough, metal
    for k, v in kw.items(): p.inputs[k.replace('_', ' ')].default_value = hexc(v) if isinstance(v, str) else v
    return m


def node(m, k, **kw):
    n = m.node_tree.nodes.new('ShaderNode' + k)
    for a, b in kw.items(): setattr(n, a, b)
    return n


def link(m, a, b): m.node_tree.links.new(a, b)
def psh(m): return m.node_tree.nodes['Principled BSDF']


def bump(m, src, dist, k): b = node(m, 'Bump'); b.inputs['Distance'].default_value, b.inputs['Strength'].default_value = dist, k; link(m, src, b.inputs['Height']); link(m, b.outputs[0], psh(m).inputs['Normal'])


def noise(m, scale, detail=3., stretch=(1, 1, 1), dist=.01, k=.4):
    c, q, n = node(m, 'TexCoord'), node(m, 'Mapping'), node(m, 'TexNoise'); q.inputs['Scale'].default_value = stretch; n.inputs['Scale'].default_value, n.inputs['Detail'].default_value = scale, detail; link(m, c.outputs['Object'], q.inputs[0]); link(m, q.outputs[0], n.inputs['Vector']); bump(m, n.outputs[0], dist, k); return n


def photo(m, f, data=False):
    """a picture that lies over the whole 480 dial"""
    c, q, i = node(m, 'TexCoord'), node(m, 'Mapping'), node(m, 'TexImage', extension='EXTEND', interpolation='Cubic'); q.inputs['Scale'].default_value, q.inputs['Location'].default_value = (1 / 4.8, 1 / 4.8, 1), (.5, .5, 0); i.image = bpy.data.images.load(os.path.abspath(os.path.join(prep, f)))
    if data: i.image.colorspace_settings.name = 'Non-Color'
    link(m, c.outputs['Object'], q.inputs[0]); link(m, q.outputs[0], i.inputs[0]); return i


GOLD, ROSE, STEEL, BRASS, COPPER = (1., .72, .35), (.97, .58, .42), (.86, .87, .89), (.86, .60, .27), (.95, .43, .24)


# ---------- shapes ----------
def mesh(n, V, F, m, sharp=30, slot=None):
    n = f'{TAG}|{n}' if TAG else n; V, F = np.asarray(V, np.float32), np.asarray(F, np.int32); me = bpy.data.meshes.new(n); k, q = F.shape; me.vertices.add(len(V)); me.vertices.foreach_set('co', (V * U).ravel()); me.loops.add(k * q); me.loops.foreach_set('vertex_index', F.ravel()); me.polygons.add(k); me.polygons.foreach_set('loop_start', np.arange(0, k * q, q, dtype=np.int32))
    for x in (m if isinstance(m, (list, tuple)) else [m]): me.materials.append(x)
    if slot is not None: me.polygons.foreach_set('material_index', np.asarray(slot, np.int32))
    me.update(calc_edges=True); me.validate(); me.shade_smooth()
    if sharp: me.set_sharp_from_angle(angle=math.radians(sharp))
    o = bpy.data.objects.new(n, me); col.objects.link(o); return o


def lathe(n, prof, m, seg=360, sharp=30, xy=(0, 0)):
    a = np.linspace(0, 2 * np.pi, seg, endpoint=False); P = np.array(prof, float); k = len(P); V = np.stack([np.outer(P[:, 0], np.sin(a)) + xy[0], np.outer(P[:, 0], np.cos(a)) + xy[1], np.repeat(P[:, 1:2], seg, 1)], -1).reshape(-1, 3); i, j = np.meshgrid(np.arange(k - 1), np.arange(seg), indexing='ij'); j2 = (j + 1) % seg
    return mesh(n, V, np.stack([i * seg + j, (i + 1) * seg + j, (i + 1) * seg + j2, i * seg + j2], -1).reshape(-1, 4)[:, ::-1], m, sharp)


def tube(n, pts, r, m, seg=12, close=False):
    P = np.array(pts, float); k = len(P); T = np.gradient(P, axis=0) if not close else np.roll(P, -1, 0) - np.roll(P, 1, 0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9; up = np.where(np.abs(T[:, 2:3]) > .9, [[1., 0, 0]], [[0, 0, 1.]]); A = np.cross(T, up); A /= np.linalg.norm(A, axis=1, keepdims=True); B = np.cross(T, A); a = np.linspace(0, 2 * np.pi, seg, endpoint=False); R = np.broadcast_to(np.asarray(r, float), (k,))[:, None, None]
    V = (P[:, None] + R * (np.cos(a)[None, :, None] * A[:, None] + np.sin(a)[None, :, None] * B[:, None])).reshape(-1, 3); i, j = np.meshgrid(np.arange(k if close else k - 1), np.arange(seg), indexing='ij'); i2, j2 = (i + 1) % k, (j + 1) % seg; return mesh(n, V, np.stack([i * seg + j, i2 * seg + j, i2 * seg + j2, i * seg + j2], -1).reshape(-1, 4), m, 0)


def ball(n, p, r, m, s=(1, 1, 1), M=None, seg=32):
    u, v = np.meshgrid(np.linspace(0, 2 * np.pi, seg, endpoint=False), np.linspace(0, np.pi, seg // 2 + 1)); V = np.stack([np.sin(v) * np.cos(u) * s[0], np.sin(v) * np.sin(u) * s[1], np.cos(v) * s[2]], -1).reshape(-1, 3) * r; k = seg // 2 + 1; i, j = np.meshgrid(np.arange(k - 1), np.arange(seg), indexing='ij'); j2 = (j + 1) % seg; V = V + np.array(p); V = V @ M[0].T + M[1] if M else V
    return mesh(n, V, np.stack([i * seg + j, (i + 1) * seg + j, (i + 1) * seg + j2, i * seg + j2], -1).reshape(-1, 4), m, 0)


def text(t, x, y, z, size, m, font='outfit_600', thick=2., bevel=1., grow=0., res=6, align='CENTER'):
    c = bpy.data.curves.new(t, 'FONT'); c.body, c.size, c.align_x, c.align_y = t, size * U, align, 'CENTER'; c.font = bpy.data.fonts.load(os.path.join(HERE, 'fonts', font + '.ttf')); c.extrude, c.bevel_depth, c.bevel_resolution, c.offset, c.resolution_u = thick * U, bevel * U, res, grow * U, 24; o = bpy.data.objects.new(f'{TAG}|{t}' if TAG else t, c); o.location = (x * U, y * U, z * U); c.materials.append(m); col.objects.link(o); return o


def hand(n, a, L, w, z, m, tail=26, h=3.2):
    """a cut hand with a ridge in the middle"""
    P = [(0, -tail, 0), (w * .5, -tail * .4, 0), (w, 0, 0), (0, L, 0), (-w, 0, 0), (-w * .5, -tail * .4, 0)]; V = np.array(P + [(0, -tail + 5, h), (0, L - 8, h * .5), (0, 0, h)]) ; F = [(0, 1, 6), (1, 2, 8), (1, 8, 6), (2, 3, 7), (2, 7, 8), (3, 4, 7), (4, 8, 7), (4, 5, 8), (5, 6, 8), (5, 0, 6)]; A = math.radians(-a); R = np.array([[math.cos(A), -math.sin(A), 0], [math.sin(A), math.cos(A), 0], [0, 0, 1]]); return mesh(n, V @ R.T + (0, 0, z), F, m, 1)


# ---------- light ----------
def lamp(az, el, size, bright, color=(1, 1, 1), dist=11., see='both', aim=(0, 0, 0)):
    a, e = math.radians(az), math.radians(el); p = Vector((dist * math.cos(e) * math.sin(a), dist * math.cos(e) * math.cos(a), dist * math.sin(e))); d = bpy.data.lights.new('l', 'AREA'); d.shape, d.size, d.size_y, d.color = 'RECTANGLE', size[0], size[1], color; d.energy = bright * math.pi * size[0] * size[1]
    o = bpy.data.objects.new('l', d); col.objects.link(o); z = (p - Vector(aim)).normalized(); x = Vector((0, 0, 1)).cross(z).normalized(); o.matrix_world = Matrix.Translation(p) @ Matrix((x, z.cross(x), z)).transposed().to_4x4(); o.visible_diffuse, o.visible_glossy = see != 'shine', see != 'matt'; o.visible_camera = False; return o


def sky(low, high, k=1.):
    W = bpy.data.worlds.new('w'); sc.world = W; W.use_nodes = True; N, L = W.node_tree.nodes, W.node_tree.links; c, s, r = (N.new('ShaderNode' + q) for q in ('TexCoord', 'SeparateXYZ', 'ValToRGB')); m = N.new('ShaderNodeMapRange'); m.inputs['From Min'].default_value = -1; v = N.new('ShaderNodeVectorRotate'); v.rotation_type = 'Z_AXIS'; L.new(c.outputs['Generated'], v.inputs['Vector']); L.new(v.outputs[0], s.inputs[0]); L.new(s.outputs[1], m.inputs[0]); L.new(m.outputs[0], r.inputs[0]); L.new(r.outputs[0], N['Background'].inputs[0]); N['Background'].inputs[1].default_value = k; e = r.color_ramp.elements; e[0].color, e[1].color = hexc(low), hexc(high)


def studio(k=1., key=13.5, warm=(1, .97, .925), low=41):
    sky('#050506', '#b9bcc2', .8 * k); lamp(318, low, (4.4, 4.4), key * k, warm, see='matt'); lamp(120, 55, (8, 8), .75 * k, (.86, .92, 1), see='matt'); lamp(320, 43, (4.6, 4.4), 4.2 * k, warm, see='shine'); lamp(296, 27, (4.5, 2.6), 1.1 * k, warm, see='shine'); lamp(352, 52, (4.5, 2.2), 1.5 * k, see='shine'); lamp(325, 73, (4.4, 2.6), 1.7 * k, warm, see='shine'); lamp(330, 62, (6, .5), 11. * k, see='shine'); lamp(104, 38, (4.6, 2.4), 1.25 * k, (.86, .93, 1), see='shine'); lamp(205, 32, (6, 1.2), .8 * k, (1, .9, .78), see='shine')


EXP, GLOW, LENS = 0., 0., []


# ---------- the faces ----------
def pins():
    global EXP
    P, s = load('pins.npy'), float(load('pinstep.npy')[0]); RAMP = [('#27318f', '#5432b4', '#8a2f9a', '#e0567a', '#ff9d4a', '#ffd983'), ('#04302f', '#0b6a62', '#22a58a', '#8fd6a0', '#ffe08a', '#fff2c8'), ('#200a10', '#5a1020', '#a81f2c', '#e2562e', '#ff9a4a', '#ffe2a8'), ('#c9c3b8', '#d8cdbb', '#e8cfa8', '#e9b06a', '#d6843c', '#b85a22')][look]; R = s / math.sqrt(3) - .16; a = np.radians(np.arange(6) * 60 + 0); ring = np.stack([np.sin(a), np.cos(a)], 1); n = len(P); V = np.zeros((n, 19, 3), np.float32)
    for k, (r, dz) in enumerate(((R, None), (R, -1.1), (R - 1.0, 0.))): V[:, k * 6:k * 6 + 6, :2] = P[:, None, :2] + ring * r; V[:, k * 6:k * 6 + 6, 2] = -10 if dz is None else P[:, 2:3] + dz
    V[:, 18, :2], V[:, 18, 2] = P[:, :2], P[:, 2] + .12; j = np.arange(6); j2 = (j + 1) % 6; T = np.concatenate([np.stack([b * 6 + j, b * 6 + j2, (b + 1) * 6 + j2], 1) for b in (0, 1)] + [np.stack([b * 6 + j, (b + 1) * 6 + j2, (b + 1) * 6 + j], 1) for b in (0, 1)] + [np.stack([12 + j, 12 + j2, np.full(6, 18)], 1)])[:, ::-1]
    F = (T[None] + np.arange(n)[:, None, None] * 19).reshape(-1, 3); lev = np.clip((P[:, 2] - 4) / 52, 0, .999); G = np.stack([hexc(c)[:3] for c in RAMP]); q = lev * 5; i = q.astype(int); C = G[i] * (1 - (q - i)[:, None]) + G[np.minimum(i + 1, 5)] * (q - i)[:, None]; K = 18; km = [mat(f'p{t}', tuple(np.clip(np.stack([np.interp(t / (K - 1) * 5, range(6), G[:, c]) for c in range(3)]), 0, 1)), .24, .92, Coat_Weight=.5, Coat_Roughness=.08) for t in range(K)]; slot = np.repeat(np.round(lev * (K - 1)).astype(int), len(T)); mesh('pins', V.reshape(-1, 3), F, km, 20, slot); lathe('floor', [(0, -10), (260, -10)], mat('fl', '#000000', .9)); lathe('rim', [(236, 24), (238, 26), (252, 26)], mat('rim', '#0a0a0c', .3, 1.)); studio(1.45, 24, low=33); lamp(312, 26, (7, 5), 5., (1, .96, .9), see='shine'); LENS.append(8.5)


def ferro():
    D = load('ferro.npz') if SHEET != 'none' else None; C = [('#f3efe8', '#ff6a3c', '#5aa0ff'), ('#e2341b', '#ffb27a', '#ffd9c0'), ('#c9b8ff', '#ff5fa8', '#4de0ff'), ('#e8c46a', '#ff8a3c', '#fff2c8')][look]
    black = mat('oil', '#020204', .035, 0., Specular_IOR_Level=1., IOR=1.9, Coat_Weight=1., Coat_Roughness=.0); D and mesh('ferro', D['V'], D['F'], black, 0); m = mat('dish', C[0], .32, 0., Coat_Weight=.5, Coat_Roughness=.12); lathe('dish', [(0, 0), (200, 0), (222, 3), (236, 12), (246, 26), (260, 40)], m, sharp=0)
    sky('#1a1a22', '#f4f4f8', .55); lamp(320, 48, (4.5, 4.5), 9, (1, .98, .95), see='matt'); lamp(140, 60, (8, 8), 1.1, see='matt'); lamp(318, 40, (5, 3), 6., see='shine'); lamp(350, 66, (6, .6), 14., see='shine'); c = lambda h: hexc(h)[:3]; lamp(95, 24, (5, 3), 5., c(C[1]), see='shine'); lamp(235, 24, (5, 3), 5., c(C[2]), see='shine'); lamp(180, 40, (3, 1.4), 2.5, c(C[1]), see='shine')


def velo():
    t = mat('track', '#ffffff', .30, 0., Coat_Weight=.45, Coat_Roughness=.10); link(t, photo(t, 'velo.png').outputs[0], psh(t).inputs['Base Color']); q = np.linspace(0, 1, 40); lathe('track', [(0, 0), (127, 0)] + [(128 + 104 * k, 54 * k ** 1.55) for k in q], t, 720, 0); lathe('fence', [(232, 54), (232, 62), (234.5, 63.5), (237, 62), (237, 50), (262, 40)], mat('white', '#f2f2ee', .35, 0., Coat_Weight=.5), 360); lathe('rail', [(233 + 1.5 * math.cos(b), 70 + 1.5 * math.sin(b)) for b in np.linspace(0, 6.283, 13)], mat('steel', STEEL, .12, 1.), 360, 0)
    for k in range(48): p = at(k * 7.5, 233.5); tube('post', [(p[0], p[1], 60), (p[0], p[1], 70)], .8, mat('steel2', STEEL, .2, 1.), 8)
    skin, blk, wh = mat('skin', '#b9794f', .5), mat('tyre', '#0b0b0c', .35), mat('lid', '#ffffff', .12, 0., Coat_Weight=1.); suit = mat('suit', ['#e02a22', '#f5b81e', '#f4f4f0', '#ff6a1e'][look], .45, 0., Sheen_Weight=.3); short = mat('short', '#14161c', .5)
    def rider(a, r, phase, k=1.22):
        h = 54 * ((r - 128) / 104) ** 1.55; sl = math.atan(54 * 1.55 / 104 * ((r - 128) / 104) ** .55); A = math.radians(a); er, et = np.array([math.sin(A), math.cos(A), 0]), np.array([math.cos(A), -math.sin(A), 0]); lean = sl * .9; x = er * math.cos(lean) + np.array([0, 0, math.sin(lean)]); z = np.cross(x, et); z = z if z[2] > 0 else -z; M = (np.stack([x, et, z], 1) * k, er * r + np.array([0, 0, h])); b = lambda n, p, s, m: ball(n, (0, 0, 0), 1., m, s, (M[0], M[0] @ np.array(p, float) + M[1])); T = lambda n, P, rr, m: tube(n, np.array(P, float) @ M[0].T + M[1], rr, m, 10)
        for y in (-11, 11): w = np.linspace(0, 6.283, 40); T('wheel', [(0, y + 7 * math.cos(v), 7.2 + 7 * math.sin(v)) for v in w], .62, blk)
        T('disc', [(-.35, -11, 7.2), (.35, -11, 7.2)], 6.6, blk); T('frame', [(0, -11, 7), (0, -4, 16), (0, 7, 15), (0, 11, 7)], .8, suit); T('bar', [(-4, 9, 17), (4, 9, 17)], .55, blk)
        b('back', (0, -1.5, 23.5), (4.3, 8.2, 3.2), suit); b('hips', (0, -8, 20), (3.9, 4, 3.4), short); b('sh', (0, 4.6, 23.4), (5.2, 2.7, 2.6), suit); b('lid', (0, 9.4, 25), (2.5, 4.7, 2.7), wh); b('visor', (0, 12.2, 24.4), (2.0, 2.2, 1.9), blk)
        for s in (-1, 1): p = phase * s; T('arm', [(s * 4.6, 5, 22.6), (s * 5., 8.5, 18.6), (s * 1.8, 14.5, 18.6)], [1.45, 1.25, .95], skin); T('thigh', [(s * 2.4, -7, 19.5), (s * 3.3, .5 + 2 * p, 15.5 + 2.6 * p)], [2.7, 1.9], short); T('shin', [(s * 3.3, .5 + 2 * p, 15.5 + 2.6 * p), (s * 2.5, -3.4 + 2.5 * p, 6 + 4 * p)], [1.7, 1.1], skin); b('shoe', (s * 2.5, -1.9 + 2.5 * p, 5 + 4 * p), (1.2, 2.7, 1.1), wh)
    part('riders'); [rider((0 if KIT else 219) - g, 172, [1, -.6, .3, -1][i]) for i, g in enumerate((0, 17, 34, 51))]; part()
    sky('#30343c', '#cfe2ff', .55); s = lamp(312, 31, (.9, .9), 520, (1, .92, .78), see='matt', dist=12); lamp(120, 60, (9, 9), .7, (.8, .9, 1), see='matt'); lamp(316, 45, (6, 4), 2.2, (1, .96, .9), see='shine'); lamp(345, 70, (6, .7), 5, see='shine')


def inlay():
    m = mat('stone', '#ffffff', .16, 0., Coat_Weight=1., Coat_Roughness=.03, Coat_IOR=1.55); p = psh(m); c, g = photo(m, 'inlay.png'), photo(m, 'inlay-gold.png', True); x = node(m, 'MixRGB'); link(m, g.outputs[0], x.inputs[0]); link(m, c.outputs[0], x.inputs[1]); x.inputs[2].default_value = (*GOLD, 1); link(m, x.outputs[0], p.inputs['Base Color']); link(m, g.outputs[0], p.inputs['Metallic']); bump(m, g.outputs[0], .012, .55); lathe('dial', [(0, 0), (238, 0)], m, 256); lathe('rim', [(237, 0), (237.5, 5), (239, 6), (260, 6)], mat('rim', GOLD, .12, 1.)); G = mat('hand', GOLD, .06, 1.)
    K = mat('onyx', ['#050506', '#f4eef2', '#0a0205', '#f6f2ea'][look], .08, 0., Coat_Weight=1., Coat_Roughness=.0)      # black onyx on light stone, pearl on dark stone
    for p, A, L, w, z in (('hour', HA, 122, 16.5, 9), ('minute', MA, 188, 13., 15)): part(p); hand('g', A, L, w, z, G, 30); hand('k', A, L - 19, w * .60, z + 1.35, K, 14)
    part('second'); tube('s', [at(SA, -40, 19), at(SA, 196, 19)], .9, G, 10); part('cap'); lathe('cap', [(0, 24), (5, 23.4), (7.5, 21), (8, 8)], G, 64); part(); studio(1.)


def tesla():
    global GLOW; GLOW = 1.; T = load('tesla.npz'); C = [('#7a5cff', '#cfc4ff'), ('#25b6ff', '#d6f3ff'), ('#ff4fa0', '#ffe0ef'), ('#ffb03c', '#fff0cf')][look]; dark = mat('base', ['#3a3650', '#16414f', '#4d1a3c', '#40220f'][look], .30, 1., Coat_Weight=.6, Coat_Roughness=.05); noise(dark, 3, 2, (1, 1, 1), .003, .3); lathe('plate', [(0, 0), (212, 0), (222, 6), (238, 14), (262, 18)], dark, sharp=0); cu, br = mat('cu', COPPER, .14, 1.), mat('br', [BRASS, STEEL, ROSE, COPPER][look], .10, 1.)
    for r, z, w in ((203, 13, 6.5), (121, 10, 5.)): lathe('ring', [(r + w * math.cos(b), z + w * math.sin(b)) for b in np.linspace(0, 6.2832, 25)], br, 360, 0)
    for k in range(60):
        a = k * 6; p = at(a, 203, 21 if k % 5 == 0 else 19); ball('e', p, 8. if k % 5 == 0 else 2.8, br, seg=32)
    for k in range(12): tube('leg', [at(k * 30, 121, 9), at(k * 30, 121, 0)], 3, br)
    n = 74; tube('coil', [at(q * 360 * n / 40 / n, 0) for q in range(0)] or [((24 + 9 * math.cos(b * n)) * math.sin(b), (24 + 9 * math.cos(b * n)) * math.cos(b), 14 + 9 * math.sin(b * n)) for b in np.linspace(0, 2 * math.pi, n * 18, endpoint=False)], .72, cu, 8, True); lathe('core', [(24 + 8 * math.cos(b), 14 + 8 * math.sin(b)) for b in np.linspace(0, 6.2832, 25)], mat('core', '#1a0c06', .5), 128, 0); ball('top', (0, 0, 36), 17, br, seg=64); tube('neck', [(0, 0, 0), (0, 0, 24)], 7, cu)
    for i in range(int(T['n'])):
        w, d = float(T['w'][i]), int(T['d'][i]); P = T[f'p{i}']; part(str(T['who'][i])); e = mat(f'z{i}', '#000000', 1., 0., Emission_Color=C[1] if d == 0 else C[0], Emission_Strength=(60, 26, 14)[d]); tube('bolt', P, w * np.linspace(1.15, .55 if d == 0 else .2, len(P)), e, 8)
    part(); sky('#08080c', '#6a6a86', .6); lamp(300, 30, (7, 5), 2.2, (1, .93, .84), see='shine'); lamp(130, 30, (7, 4), 1.4, (1, .9, .8), see='shine'); lamp(320, 45, (5, 4), 1.6, (.9, .92, 1), see='shine'); lamp(335, 66, (6, .5), 5., see='shine'); lamp(100, 34, (4, 2), .9, hexc(C[0])[:3], see='shine'); lamp(320, 50, (5, 5), .8, see='matt')


def sand():
    B = [('#1b1410', '#f0b44a', '#ff9a3c'), ('#7a2f1c', '#ffe6c2', '#ff8a5c'), ('#0a2433', '#f5ead2', '#39b6d8'), ('#2a1030', '#ffb9a8', '#ff5f8f')][look]; back = mat('back', B[0], .5, 0., Coat_Weight=.4, Coat_Roughness=.2); c, no, rm = node(back, 'TexCoord'), node(back, 'VectorMath', operation='LENGTH'), node(back, 'ValToRGB'); link(back, c.outputs['Object'], no.inputs[0]); dv = node(back, 'Math', operation='DIVIDE'); link(back, no.outputs['Value'], dv.inputs[0]); dv.inputs[1].default_value = 2.5; link(back, dv.outputs[0], rm.inputs[0]); e = rm.color_ramp.elements; e[0].color, e[1].color = hexc(B[2]), (0, 0, 0, 1); e[1].position = .95; link(back, rm.outputs[0], psh(back).inputs['Emission Color']); psh(back).inputs['Emission Strength'].default_value = .55
    lathe('back', [(0, -30), (200, -30), (232, -18), (246, 0), (262, 10)], back, sharp=0); glass = mat('glass', '#ffffff', 0., 0., IOR=1.45, Transmission_Weight=1., Specular_IOR_Level=.7); D = load('glass.npz'); o = mesh('glass', D['V'], D['F'], glass, 0); o.visible_shadow = False
    m = mat('sand', B[1], .85, 0., Specular_IOR_Level=.3); p = psh(m); c, no, cr = node(m, 'TexCoord'), node(m, 'TexNoise'), node(m, 'ValToRGB'); no.inputs['Scale'].default_value, no.inputs['Detail'].default_value = 46, 2; link(m, c.outputs['Object'], no.inputs['Vector']); bump(m, no.outputs[0], .03, 1.); d = np.array(hexc(B[1])); e = cr.color_ramp.elements; e[0].position, e[1].position, e[0].color, e[1].color = .33, .66, (*d[:3] * .5, 1), (*np.minimum(d[:3] * 1.5, 1), 1); link(m, no.outputs[0], cr.inputs[0]); link(m, cr.outputs[0], p.inputs['Base Color']); link(m, cr.outputs[0], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = .16
    D = load('sand.npz'); V, F = D['V'].copy(), D['F']; X = V[F].mean(1); right = (X[:, 0] > 2) & (X[:, 1] < 0); cx = V[(V[:, 0] > 2) & (V[:, 1] < 0), 0].mean(); lev = lambda x: -88 + 10 * np.exp(-((x - cx) / 16) ** 2) - .10 * np.abs(x - cx); mesh('full', V, F[~right], m, 0); F = F[right]; W = V[F]; keep = (W[..., 1] < lev(W[..., 0])[..., None] if W.ndim == 2 else W[:, :, 1] < lev(W[:, :, 0])).any(1); F = F[keep]; u = np.unique(F); V[u, 1] = np.minimum(V[u, 1], lev(V[u, 0])); mesh('part', V, F, m, 0)
    q = np.linspace(0, 1, 30); tube('stream', [(cx + .5 * math.sin(9 * k), -20 - (lev(cx) * -1 - 24) * k, 2) for k in q], .8 + .7 * q, m)
    sky('#0a0806', '#c8b8a8', .5); lamp(318, 48, (4.5, 4.5), 12, (1, .96, .9), see='matt'); lamp(130, 55, (8, 8), 1.2, see='matt'); lamp(322, 36, (3, 2.2), 7, (1, .97, .92), see='shine'); lamp(350, 62, (6, .5), 14, see='shine'); lamp(90, 22, (.6, 5), 10, (1, .9, .8), see='shine'); lamp(270, 22, (.6, 5), 8, see='shine'); lamp(180, 26, (5, .7), 6, hexc(B[2])[:3], see='shine')


sys.path.insert(0, HERE); 
for f in ('wow2.py', 'wow3.py', 'wow4.py', 'wow5.py', 'wow6.py', 'wow7.py', 'wow8.py', 'wow9.py', 'wow_prism.py', 'wow_b33.py'): exec(compile(open(os.path.join(HERE, f), encoding='utf8').read(), f, 'exec'), globals())
globals()[name](); TAG = ''; print(f'## built {name} in {time.time() - t0:.0f}s', flush=True)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); col.objects.link(cam); sc.camera = cam; cam.data.type, cam.data.ortho_scale = 'ORTHO', 4.8; cam.matrix_world = Matrix.Translation((0, 0, 20)); r = sc.render
if LENS: cam.data.type, cam.data.sensor_width, cam.data.lens = 'PERSP', 4.8, LENS[0]; cam.matrix_world = Matrix.Translation((0, 0, LENS[0] + .2))      # the plane at z = 20 fills the picture
r.engine = 'CYCLES'; cy = sc.cycles; cy.device, cy.samples, cy.use_adaptive_sampling, cy.adaptive_threshold = 'CPU', spp, True, .015; cy.use_denoising, cy.denoiser = True, 'OPENIMAGEDENOISE'; g = name in ('sand', 'prism', 'acryl', 'lens', 'radio', 'logoE') or globals().get('GLASS', False); cy.max_bounces, cy.diffuse_bounces, cy.glossy_bounces, cy.transmission_bounces, cy.transparent_max_bounces = (12, 3, 5, 10, 16) if g else (6, 3, 4, 2, 6); cy.caustics_reflective = cy.caustics_refractive = False; cy.sample_clamp_indirect = 6
sc.view_settings.view_transform, sc.view_settings.exposure = 'Khronos PBR Neutral', EXP; im = r.image_settings; im.file_format, im.color_mode, im.color_depth = 'PNG', 'RGB', '8'; r.resolution_x = r.resolution_y = px; r.filepath = os.path.abspath(out)
if GLOW:                                                                           # a soft light round very bright things
    sc.use_nodes = True; N, L = sc.node_tree.nodes, sc.node_tree.links; N.clear(); a, b, c = N.new('CompositorNodeRLayers'), N.new('CompositorNodeGlare'), N.new('CompositorNodeComposite'); b.glare_type, b.quality = 'BLOOM', 'HIGH'
    for k, v in (('Threshold', 1.), ('Strength', .55), ('Size', .55)):
        if k in b.inputs: b.inputs[k].default_value = v
    L.new(a.outputs[0], b.inputs[0]); L.new(b.outputs[0], c.inputs[0])
if KIT: exec(compile(open(os.path.join(HERE, 'wow_kit.py'), encoding='utf8').read(), 'wow_kit.py', 'exec'), globals()); kit(); sys.exit()
bpy.ops.render.render(write_still=True); print(f'## {out} {time.time() - t0:.0f}s', flush=True)
