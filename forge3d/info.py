"""info.py: one kit for the faces full of information (night of 30 December 2026).   blender -b -P info.py -- <face> <look> <pixels> <samples> <out folder> <shot> [<shot> ...]
Each face is one file, forge3d/info_<face>.py. It has  build()  (makes all things once) and  pose(n)  (puts the moving parts where they are at the moment n).
Shots:  s = the still picture, 10:08:36 | w-1 w-.5 w1 = the same with the wrist turned left or right | t61.2 = another second | f0-29 = pictures 0 to 29 of the film (120 pictures, 20 a second:
10:08:57 to 10:09:03, the new minute comes at picture 60; from 62 to 112 the wrist turns right, back, left, back).
Units: the round screen is 480 wide, the middle is 0,0, y goes UP, z comes to the eye (0 = the plane of the dial; the kit looks from far above). Angles are degrees clockwise from 12.
From wow.py you have: mat noise photo bump node link psh mesh lathe tube ball text lamp sky studio at hexc and GOLD ROSE STEEL BRASS COPPER. New here: everything below."""
import json, os, sys
_a = sys.argv[sys.argv.index('--') + 1:]; SHOTS = _a[5:]; sys.argv = sys.argv[:sys.argv.index('--') + 1] + [_a[0], _a[1], 'prep', _a[4], _a[2], _a[3]]; HERE = os.path.dirname(os.path.abspath(__file__)); os.environ.pop('KIT', None)
exec(compile(open(os.path.join(HERE, 'wow.py'), encoding='utf8').read().split('EXP, GLOW, LENS = 0., 0., []')[0], 'wow.py', 'exec'), globals())

# a face may change these in its file or in build()
EXP = 0.        # light of the whole picture, in stops
GLOW = 0.       # 0 .. 1: soft light round very bright things
LEAN = 7.       # how far (degrees) you look round a corner when the wrist turns: deep things move against high things. 0 = none, 12 = a lot
SWING = 24.     # how far the lamps go round when the wrist turns
GLASS = False   # True when light must go through real glass (slower)
D = dict(steps=6432, goal=64, heart=68, battery=78, temp=21, high=24, low=14, rain=10, mail=2, event='Lunch', event_at='12:30', sunrise='5:24', sunset='19:16', week=25, day='WED', date=17, month='JUN', city='NYC', city_time='00:38', moon=.93, km=4.8)


class Now:
    """the moment: t = seconds since 10:08:00, w = the wrist -1 .. 1, i = number of the film picture (or None)"""
    def __init__(n, t, w=0., i=None):
        T = 36480 + t; n.t, n.w, n.i = t, w, i; n.s = T % 60; n.tick = int(n.s + 1e-6); n.f = n.s - n.tick; n.m = T / 60 % 60; n.h = T / 3600 % 24; n.M, n.H = int(n.m + 1e-7), int(n.h); n.digits = f'{n.H:02d}{n.M:02d}'; n.old = '1008'; n.text = f'{n.H}:{n.M:02d}'
        n.hour, n.minute, n.second = T / 3600 % 12 * 30, n.m * 6, n.s * 6                # the angles of three hands (second = smooth; tick * 6 = jumps)
        n.new = t - 60.                                                                   # seconds since the new minute; below 0 = it comes soon
        n.beat = T * 68 / 60 % 1.; n.pulse = math.exp(-((n.beat - .12) / .07) ** 2) + .45 * math.exp(-((n.beat - .32) / .07) ** 2)      # the heart: 0 .. 1
        n.steps = D['steps'] + (max(0, int(t - 57 + 1e-6)) if t >= 57 else 0)


ease = lambda x: (lambda q: q * q * (3 - 2 * q))(min(1., max(0., x)))                 # 0 .. 1, soft at both ends
mix = lambda a, b, k: a + (b - a) * k
spring = lambda x, hz=1.6, damp=2.2: math.exp(-damp * x) * math.sin(2 * math.pi * hz * x) if x > 0 else 0.      # a thing that swings out after a push x seconds ago
late = lambda n, by: math.sin(2 * math.pi * wristway(n.i - by * 20)) if n.i is not None and 62 <= n.i - by * 20 <= 112 else (0. if n.i is not None else n.w)      # the wrist as it was `by` seconds ago: things that hang follow late


def wristway(i): x = min(1., max(0., (i - 62) / 50)); return x - .55 * math.sin(2 * math.pi * x) / (2 * math.pi)
def film(i): return Now(57 + i / 20, math.sin(2 * math.pi * wristway(i)), i)


# ---------- parts that move ----------
_first = {}
of = lambda p: [o for o in col.objects if o.name.split('|')[0] == p and '|' in o.name]      # all things made after part('p')


def move(p, a=0., x=0., y=0., z=0., about=(0, 0, 0), k=1., tip=0., toward=0., show=True):
    """the part p: turned by a (clockwise) about a point, moved by x y z, k times its size, tipped by `tip` degrees toward the direction `toward`. Always from its first place."""
    c = Vector((about[0], about[1], about[2] if len(about) > 2 else 0)) * U; K = Matrix.Diagonal((k, k, k, 1)) if not isinstance(k, (tuple, list)) else Matrix.Diagonal((*k, 1)); ax = Vector((-math.cos(math.radians(toward)), math.sin(math.radians(toward)), 0))
    M = Matrix.Translation(c + Vector((x, y, z)) * U) @ Matrix.Rotation(math.radians(-a), 4, 'Z') @ Matrix.Rotation(math.radians(tip), 4, ax) @ K @ Matrix.Translation(-c)
    for o in of(p): o.matrix_world = M @ _first.setdefault(o.name, o.matrix_world.copy()); o.hide_render = not show


def say(p, words):
    """new words for the text in the part p"""
    for o in of(p):
        if o.type == 'FONT' and o.data.body != words: o.data.body = words


def shine(m, k):
    """how strong the light() material m shines now"""
    m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = k


# ---------- outlines (lists of points) and things made of them ----------
def rr(w, h, r, x=0., y=0., n=8): r = min(r, w / 2 - .01, h / 2 - .01); return [(x + sx * (w / 2 - r) + r * math.cos(a), y + sy * (h / 2 - r) + r * math.sin(a)) for sx, sy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for a in np.radians(np.linspace(a0, a0 + 90, n))]
def disc(r, x=0., y=0., n=128): return [(x + r * math.cos(a), y + r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]
def sector(a0, a1, r0, r1, n=48): q = np.linspace(a0, a1, n); return [at(a, r1)[:2] for a in q] + [at(a, r0)[:2] for a in q[::-1]]
def shift(P, x=0., y=0., a=0., k=1.): c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); return [(x + k * (p[0] * c + p[1] * s), y + k * (-p[0] * s + p[1] * c)) for p in P]


def plate(n, outlines, z, h, m, bevel=.8, res=3):
    """a flat piece with these outlines (an outline inside another one is a hole) that stands from z to z + h, with a soft edge `bevel`"""
    c = bpy.data.curves.new(n, 'CURVE'); c.dimensions, c.fill_mode = '2D', 'BOTH'; b = min(bevel, h * .49); c.extrude, c.bevel_depth, c.bevel_resolution, c.offset = (h / 2 - b) * U, b * U, res, -b * U
    for P in outlines: s = c.splines.new('POLY'); s.points.add(len(P) - 1); s.points.foreach_set('co', np.array([(p[0] * U, p[1] * U, 0, 1) for p in P], np.float32).ravel()); s.use_cyclic_u = True
    o = bpy.data.objects.new(f'{TAG}|{n}' if TAG else n, c); o.location = (0, 0, (z + h / 2) * U); c.materials.append(m); col.objects.link(o); return o


def glyphs(t, x, y, size, font='outfit_600', align='CENTER', gap=1., n=7):
    """the outlines of words: holes for plate() (figures milled into metal), or thin inlays"""
    c = bpy.data.curves.new('g', 'FONT'); c.body, c.size, c.align_x, c.align_y, c.space_character = t, size, align, 'CENTER', gap; c.font = bpy.data.fonts.load(os.path.join(HERE, 'fonts', font + '.ttf'), check_existing=True); o = bpy.data.objects.new('g', c); col.objects.link(o); bpy.context.view_layer.update(); q = o.to_curve(bpy.context.evaluated_depsgraph_get()); out = []
    for s in q.splines:
        P, k = [], len(s.bezier_points); B = s.bezier_points
        for i in range(k):
            a, b = B[i], B[(i + 1) % k]; p0, p1, p2, p3 = [np.array(v[:2]) for v in (a.co, a.handle_right, b.handle_left, b.co)]; flat = abs(np.cross(p1 - p0, p3 - p0)) + abs(np.cross(p2 - p0, p3 - p0)) < 1e-3 * size
            for u in ([0.] if flat else np.linspace(0, 1, n, endpoint=False)): P.append((1 - u) ** 3 * p0 + 3 * (1 - u) ** 2 * u * p1 + 3 * (1 - u) * u * u * p2 + u ** 3 * p3)
        if len(P) > 2: out.append([(x + p[0], y + p[1]) for p in P])
    o.to_curve_clear(); bpy.data.objects.remove(o); return out


SIGNS = json.load(open(os.path.join(HERE, 'info_data', 'signs.json')))                # snow air alarm battery sleep bolt calendar message cloud run steps event heart flag flame mail note moon bell globe clock thermometer umbrella drop sun sunrise
def sign(name, x, y, z, size, m, h=1., bevel=.25, a=0.): return plate(name, [shift(P, x, y, a, size) for P in SIGNS[name]], z, h, m, bevel, 2)


def loft(n, rings, m, dish=0., inner=8, sharp=40):
    """a body from outlines that lie over each other, [(outline, z), ...] from low to high, all with the same number of points; its top is closed, `dish` = how deep it is hollow"""
    V = [np.column_stack([np.array(P)[:, :2], np.full(len(P), z)]) for P, z in rings]; k = len(rings[0][0]); P, z = np.array(rings[-1][0])[:, :2], rings[-1][1]; c = P.mean(0)
    for q in np.linspace(1, 0, inner + 1)[1:]: V.append(np.column_stack([c + (P - c) * max(q, 1e-3), np.full(k, z - dish * (1 - q * q))]))
    r = len(V); i, j = np.meshgrid(np.arange(r - 1), np.arange(k), indexing='ij'); j2 = (j + 1) % k; return mesh(n, np.concatenate(V), np.stack([i * k + j, i * k + j2, (i + 1) * k + j2, (i + 1) * k + j], -1).reshape(-1, 4), m, sharp)


# ---------- stuff ----------
def metal(n, color=STEEL, rough=.18, **kw): return mat(n, color, rough, 1., **kw)


def brushed(n, color=STEEL, rough=.26, round_=False, k=.25, fine=1.):
    """metal with fine lines: straight along x, or round the middle"""
    m = mat(n, color, rough, 1.); c, t = node(m, 'TexCoord'), node(m, 'TexNoise'); t.inputs['Detail'].default_value = 4.
    if round_: s, l, r, b = node(m, 'SeparateXYZ'), node(m, 'VectorMath', operation='LENGTH'), node(m, 'CombineXYZ'), None; link(m, c.outputs['Object'], l.inputs[0]); link(m, l.outputs['Value'], r.inputs[0]); link(m, r.outputs[0], t.inputs['Vector']); t.inputs['Scale'].default_value = 60. * fine
    else: q = node(m, 'Mapping'); q.inputs['Scale'].default_value = (.35, 60. * fine, 1.); link(m, c.outputs['Object'], q.inputs[0]); link(m, q.outputs[0], t.inputs['Vector']); t.inputs['Scale'].default_value = 1.
    bump(m, t.outputs[0], .004, k); return m


def gloss(n, color, rough=.05): return mat(n, color, .35, 0., Coat_Weight=1., Coat_Roughness=rough, Coat_IOR=1.6)      # enamel, lacquer, glaze, painted metal
def matte(n, color, rough=.6, sheen=0.): return mat(n, color, rough, 0., Sheen_Weight=sheen)                               # paper, rubber, soft plastic
def light(n, color, k=4.): return mat(n, '#000000', .6, 0., Emission_Color=color if isinstance(color, str) or len(color) == 4 else (*color, 1.), Emission_Strength=k)                     # shines by itself; shine(m, k) changes it


def grain(m, scale=120., k=.15, dist=.004):
    """a fine even grain on any stuff: bead blast, paper, soft plastic"""
    noise(m, scale, 2., (1, 1, 1), dist, k); return m


def wood(n, dark='#3a2012', pale='#7d4d2b', a=0., scale=1., gloss_=.5):
    m = mat(n, dark, .42, 0., Coat_Weight=gloss_, Coat_Roughness=.16); c, q, t, w, r = node(m, 'TexCoord'), node(m, 'Mapping'), node(m, 'TexNoise'), node(m, 'TexNoise'), node(m, 'ValToRGB'); q.inputs['Scale'].default_value, q.inputs['Rotation'].default_value = (.55 * scale, 7. * scale, 1.), (0, 0, math.radians(-a)); link(m, c.outputs['Object'], q.inputs[0]); link(m, q.outputs[0], t.inputs['Vector']); t.inputs['Scale'].default_value, t.inputs['Detail'].default_value, t.inputs['Distortion'].default_value = 1.6, 7., 1.1
    e = r.color_ramp.elements; e[0].position, e[1].position, e[0].color, e[1].color = .34, .68, hexc(dark), hexc(pale); link(m, t.outputs[0], r.inputs[0]); link(m, r.outputs[0], psh(m).inputs['Base Color']); q2 = node(m, 'Mapping'); q2.inputs['Scale'].default_value, q2.inputs['Rotation'].default_value = (4. * scale, 130. * scale, 1.), (0, 0, math.radians(-a)); link(m, c.outputs['Object'], q2.inputs[0]); link(m, q2.outputs[0], w.inputs['Vector']); bump(m, w.outputs[0], .003, .3); return m


def pane(n, tint='#ffffff', shine_=1.):
    """thin clear glass that only mirrors the lamps: quick, and all below stays sharp"""
    m = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; t.nodes.remove(t.nodes['Principled BSDF']); a, b, x, f, u = node(m, 'BsdfTransparent'), node(m, 'BsdfGlossy'), node(m, 'MixShader'), node(m, 'Fresnel'), node(m, 'Math', operation='MULTIPLY'); a.inputs[0].default_value = hexc(tint); b.inputs['Roughness'].default_value = .02; f.inputs[0].default_value = 1.5; u.inputs[1].default_value = shine_
    link(m, f.outputs[0], u.inputs[0]); link(m, u.outputs[0], x.inputs[0]); link(m, a.outputs[0], x.inputs[1]); link(m, b.outputs[0], x.inputs[2]); link(m, x.outputs[0], next(q for q in t.nodes if q.bl_idname == 'ShaderNodeOutputMaterial').inputs[0]); return m


def picture(m, f, w=480., h=None, x=0., y=0.):
    """a picture from info_<face>_prep.py (folder prep) as the colour of the stuff m, laid flat over the field w x h round x,y"""
    h = h or w; c, q, i = node(m, 'TexCoord'), node(m, 'Mapping'), node(m, 'TexImage', extension='EXTEND', interpolation='Cubic'); q.inputs['Scale'].default_value, q.inputs['Location'].default_value = (1 / (w * U), 1 / (h * U), 1), (.5 - x / w, .5 - y / h, 0); i.image = bpy.data.images.load(os.path.abspath(os.path.join(prep, f)), check_existing=True); link(m, c.outputs['Object'], q.inputs[0]); link(m, q.outputs[0], i.inputs[0]); link(m, i.outputs[0], psh(m).inputs['Base Color']); return i


# ---------- light ----------
def sun(az=315., el=40., k=4., color=(1, .95, .86), soft=1.5):
    """true sunlight with clear shadows; soft = how soft their edge is (degrees)"""
    d = bpy.data.lights.new('sun', 'SUN'); d.energy, d.angle, d.color = k, math.radians(soft), color; o = bpy.data.objects.new('sun', d); a, e = math.radians(az), math.radians(el); v = Vector((math.cos(e) * math.sin(a), math.cos(e) * math.cos(a), math.sin(e))); o.matrix_world = v.to_track_quat('Z', 'Y').to_matrix().to_4x4(); col.objects.link(o); return o


def shade(n='shade', gaps=((-40, 60), (90, 170)), z=900., m=None):
    """a window in front of the sun: only bands of light fall on the dial (its own part, the camera does not see it)"""
    o = plate(n, [rr(4000, 4000, 1)] + [rr(b - a, 900, 2, (a + b) / 2, 0) for a, b in gaps], z, 4, m or matte('shade', '#000000')); o.visible_camera = o.visible_glossy = o.visible_diffuse = False; return o


# ---------- the picture ----------
def main():
    global TAG; exec(compile(open(os.path.join(HERE, f'info_{name}.py'), encoding='utf8').read(), f'info_{name}.py', 'exec'), globals()); build(); TAG = ''; bpy.context.view_layer.update(); print(f'## built {name}.{look} in {time.time() - t0:.0f}s, {len(col.objects)} things', flush=True); g = globals(); far = 24.
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); col.objects.link(cam); sc.camera = cam; cam.data.type, cam.data.sensor_width, cam.data.lens, cam.data.clip_end = 'PERSP', 4.8, far, 500; r = sc.render; r.engine = 'CYCLES'; cy = sc.cycles; cy.device, cy.samples, cy.use_adaptive_sampling, cy.adaptive_threshold = 'CPU', spp, True, .015; cy.use_denoising, cy.denoiser = True, 'OPENIMAGEDENOISE'; r.use_persistent_data = True
    cy.max_bounces, cy.diffuse_bounces, cy.glossy_bounces, cy.transmission_bounces, cy.transparent_max_bounces = (12, 3, 5, 10, 16) if g['GLASS'] else (6, 3, 4, 2, 10); cy.caustics_reflective = cy.caustics_refractive = False; cy.sample_clamp_indirect = 6; sc.view_settings.view_transform, sc.view_settings.exposure = 'Khronos PBR Neutral', g['EXP']; im = r.image_settings; im.file_format, im.color_mode, im.color_depth = 'PNG', 'RGB', '8'; r.resolution_x = r.resolution_y = px
    if g['GLOW']:
        sc.use_nodes = True; N, L = sc.node_tree.nodes, sc.node_tree.links; N.clear(); a, b, c = N.new('CompositorNodeRLayers'), N.new('CompositorNodeGlare'), N.new('CompositorNodeComposite'); b.glare_type, b.quality = 'BLOOM', 'HIGH'
        for k, v in (('Threshold', 1.), ('Strength', g['GLOW']), ('Size', .5)):
            if k in b.inputs: b.inputs[k].default_value = v
        L.new(a.outputs[0], b.inputs[0]); L.new(b.outputs[0], c.inputs[0])
    lights = [(o, o.matrix_world.copy()) for o in col.objects if o.type == 'LIGHT']; turn = [n for n in sc.world.node_tree.nodes if n.bl_idname == 'ShaderNodeVectorRotate'] if sc.world and sc.world.use_nodes else []; todo = []
    for q in SHOTS:
        if q[0] == 'f': a, _, b = q[1:].partition('-'); todo += [(f'f{i:03d}', film(i)) for i in range(int(a), int(b or a) + 1)]
        else: todo.append((q, Now(36.) if q == 's' else Now(36., float(q[1:])) if q[0] == 'w' else Now(float(q[1:]))))
    os.makedirs(out, exist_ok=True)
    for f, n in todo:
        pose(n); s = far * math.tan(math.radians(g['LEAN'] * n.w)); cam.matrix_world = Matrix.Translation((s, 0, far)); cam.data.shift_x = -s / 4.8                # you look from the side, the plane of the dial stays where it is
        for o, M in lights: o.matrix_world = Matrix.Rotation(math.radians(-g['SWING'] * n.w), 4, 'Z') @ M
        for k in turn: k.inputs['Angle'].default_value = math.radians(g['SWING'] * n.w)
        r.filepath = os.path.abspath(os.path.join(out, f'{name}.{look}.{f}.png')); bpy.ops.render.render(write_still=True); print(f'## {name}.{look}.{f} {time.time() - t0:.0f}s', flush=True)


main()
