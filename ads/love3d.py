"""ads.love3d: Blender draws "A love story. In numbers.": one gold watch with a leather strap in eight lights of one night.
blender -b --factory-startup -P ads/love3d.py -- <dials> <out> <samples> <percent> [part/parts]     LOOK=pictures"""
import math, os, random, sys, time
import bpy
from mathutils import Matrix, Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import love as A
argv = sys.argv[sys.argv.index('--') + 1:]; DIALS, OUT = map(os.path.abspath, argv[:2]); SPP, PCT = int(argv[2]), int(argv[3]); PART, PARTS = map(int, (argv[4] if len(argv) > 4 else '0/1').split('/'))
os.makedirs(OUT, exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
src = open(os.path.join(HERE, 'watch_src.py'), encoding='utf-8').read(); cut = lambda a, b: src[src.index(a):src.index(b)]
exec(cut('# ---------- shapes ----------', '# ---------- the phone'))
bpy.data.objects['coin'].hide_render = True
inp = lambda m, k: m.node_tree.nodes['Principled BSDF'].inputs[k]
for m in (polish, satin): inp(m, 'Base Color').default_value = (.93, .67, .36, 1)
FPX = 3000.; clear = lambda o: bpy.data.objects.remove(o)
em.inputs[1].default_value = 1.

# ---------- the world: only metal and glass see it, soft and dark ----------
sc.world = bpy.data.worlds.new('w'); sc.world.use_nodes = True; N, Lk = sc.world.node_tree.nodes, sc.world.node_tree.links; bg = N['Background']; lp, mx = N.new('ShaderNodeLightPath'), N.new('ShaderNodeMix'); mx.data_type = 'RGBA'
tc, sp, ra = N.new('ShaderNodeTexCoord'), N.new('ShaderNodeSeparateXYZ'), N.new('ShaderNodeValToRGB'); mp = N.new('ShaderNodeMapRange'); mp.inputs['From Min'].default_value = -1
Lk.new(tc.outputs['Generated'], sp.inputs[0]); Lk.new(sp.outputs[1], mp.inputs[0]); Lk.new(mp.outputs[0], ra.inputs[0]); Lk.new(lp.outputs['Is Glossy Ray'], mx.inputs[0]); Lk.new(ra.outputs[0], mx.inputs[7]); Lk.new(mx.outputs[2], bg.inputs[0])
E = ra.color_ramp.elements


def lamp(name, at, to, w, h):
    d = bpy.data.lights.new(name, 'AREA'); d.shape = 'RECTANGLE'; d.size, d.size_y = w, h; o = bpy.data.objects.new(name, d); sc.collection.objects.link(o); aim(o, at, to); return o


def aim(o, at, to): o.matrix_world = Matrix.Translation(at) @ (Vector(at) - Vector(to)).to_track_quat('Z', 'Y').to_matrix().to_4x4()
KEY, RIM, STRIP = lamp('key', (-3.6, 4.4, 4.5), (0, 0, 0), 2.6, 1.6), lamp('rim', (4.4, -1.5, 1.2), (0, 0, -.3), .5, 4), lamp('strip', (0, 0, 6), (0, 0, 0), 1.5, 4)

# ---------- eight lights ----------
# far = the colour behind, low and high | balls = (colour, how strong, how many, size, depth) | key, rim, strip = colour and strength | go = how far the balls move in a second
amber, candle, blue, red = (1, .50, .16), (1, .62, .28), (.22, .42, 1), (1, .10, .06)
ROOM = dict(
    table=dict(far=((.020, .004, .004), (.060, .012, .008)), balls=[(candle, 9, 9, .30, (-8, -12)), (amber, 5, 12, .20, (-10, -16)), (red, 3, 5, .22, (-9, -14))], key=((1, .80, .58), 60), rim=((1, .55, .25), 40), strip=(1, .86, .70), go=(.02, 0), leather=(.050, .010, .008)),
    rain=dict(far=((.004, .010, .024), (.010, .026, .062)), balls=[(blue, 7, 14, .26, (-8, -14)), ((.6, .8, 1), 6, 8, .18, (-9, -15)), (amber, 7, 5, .26, (-9, -13))], key=((.72, .84, 1), 70), rim=((.45, .65, 1), 60), strip=(.8, .9, 1), go=(0, -.05), leather=(.050, .010, .008)),
    street=dict(far=((.010, .008, .012), (.030, .018, .020)), balls=[(amber, 8, 12, .24, (-7, -12)), ((1, .85, .66), 8, 7, .20, (-8, -14)), (red, 7, 7, .20, (-7, -12)), ((.25, .9, .6), 5, 3, .24, (-9, -12))], key=((1, .84, .66), 70), rim=((1, .5, .2), 50), strip=(1, .9, .8), go=(-1.5, .04), leather=(.050, .010, .008)),
    gold=dict(far=((.008, .005, .002), (.022, .014, .005)), balls=[((1, .66, .26), 6, 16, .22, (-8, -15)), ((1, .8, .5), 8, 5, .14, (-9, -13))], key=((1, .80, .52), 60), rim=((1, .62, .24), 60), strip=(1, .85, .6), go=(0, .05), leather=(.050, .010, .008)),
    jewel=dict(far=((.016, .003, .022), (.040, .008, .050)), balls=[((.75, .12, .55), 5, 9, .34, (-8, -13)), ((.18, .5, .62), 5, 8, .26, (-9, -14)), ((1, .25, .28), 7, 6, .20, (-8, -12))], key=((1, .82, .80), 60), rim=((1, .35, .5), 60), strip=(1, .88, .86), go=(.05, .03), leather=(.050, .010, .008)),
    pool=dict(far=((.012, .007, .002), (.004, .007, .018)), balls=[((1, .60, .18), 9, 15, .20, (-9, -11)), ((1, .78, .42), 5, 8, .34, (-8, -14))], key=((1, .78, .46), 60), rim=((1, .62, .22), 70), strip=(1, .84, .56), go=(.03, 0), leather=(.050, .010, .008)),
    stars=dict(far=((.002, .004, .014), (.006, .010, .034)), balls=[((.8, .88, 1), 14, 60, .035, (-11, -19)), ((1, .8, .5), 9, 14, .045, (-9, -14)), ((.4, .5, 1), 9, 14, .05, (-12, -16))], key=((.9, .92, 1), 60), rim=((.6, .7, 1), 50), strip=(.9, .94, 1), go=(.02, .01), leather=(.050, .010, .008)),
    morning=dict(far=((.93, .66, .50), (.86, .86, .84)), balls=[((1, .97, .90), 1.6, 10, .50, (-8, -13)), ((1, .86, .74), 1.3, 8, .40, (-9, -12))], key=((1, .95, .86), 330), rim=((1, .90, .78), 160), strip=(1, 1, 1), go=(.02, 0), leather=(.80, .72, .60)))


def emitter(name, color, power):
    m, N, Lk = new(name); N.remove(N['Principled BSDF']); e = N.new('ShaderNodeEmission'); e.inputs[0].default_value, e.inputs[1].default_value = (*color, 1), power; Lk.new(e.outputs[0], N['Material Output'].inputs[0]); return m


far, N, Lk = new('far'); N.remove(N['Principled BSDF']); fe, fc, fs, fm = N.new('ShaderNodeEmission'), N.new('ShaderNodeTexCoord'), N.new('ShaderNodeSeparateXYZ'), N.new('ShaderNodeMix'); fm.data_type = 'RGBA'
Lk.new(fc.outputs['Window'], fs.inputs[0]); Lk.new(fs.outputs[1], fm.inputs[0]); Lk.new(fm.outputs[2], fe.inputs[0]); Lk.new(fe.outputs[0], N['Material Output'].inputs[0])
FAR = obj('far', [(-60, -60, -22), (60, -60, -22), (60, 60, -22), (-60, 60, -22)], [(0, 1, 2, 3)], far); FAR.visible_glossy = FAR.visible_diffuse = False
now, balls = [None], []


def room(s):
    if now[0] == s['room']: return
    now[0] = s['room']; q = ROOM[s['room']]; rnd = random.Random(s['room'] + '7')
    for o, *_ in balls: clear(o)
    balls.clear()
    for i, (c, p, n, r, (z0, z1)) in enumerate(q['balls']):
        kinds = [emitter('ball', c, p * w * (1 if s['room'] in ('stars', 'morning') else .42)) for w in (.45, .8, 1.3)]
        for _ in range(n):
            z = rnd.uniform(z0, z1); wide = (6.8 - z) * .24; me = bpy.data.meshes.new('ball'); k = r * rnd.uniform(.6, 1.35); me.from_pydata([(k * math.cos(j * math.pi / 16), k * math.sin(j * math.pi / 16), 0) for j in range(32)], [], [tuple(range(32))]); me.materials.append(kinds[rnd.randrange(3)])
            o = bpy.data.objects.new('ball', me); sc.collection.objects.link(o); o.visible_diffuse = False; balls.append((o, rnd.uniform(-1, 1) * wide, rnd.uniform(-.75, 1) * wide * 1.75, z, wide, rnd.uniform(0, 6.28), rnd.uniform(.7, 1.3)))
    fm.inputs[6].default_value, fm.inputs[7].default_value = (*[v * (.40 if s['room'] != 'morning' else .88) for v in q['far'][0]], 1), (*[v * (.45 if s['room'] != 'morning' else .90) for v in q['far'][1]], 1); inp(strap, 'Base Color').default_value = (*q['leather'], 1); inp(thread, 'Base Color').default_value = (.50, .30, .15, 1) if s['room'] != 'morning' else (.95, .90, .80, 1)
    day = s['room'] == 'morning'; mx.inputs[6].default_value = (.75, .74, .74, 1) if day else (.012, .012, .014, 1)
    for i, (p, v) in enumerate(((0, .03), (.36, .30), (.45, .010), (.57, .010), (.66, 1.1), (.80, .25), (1, .10)) if not day else ((0, .35), (.30, .9), (.45, .10), (.57, .10), (.66, 1.7), (.80, 1.1), (1, .8))):
        e = E[i] if i < len(E) else E.new(p); e.position = p; e.color = (*[v * w for w in q['key'][0]], 1)
    for o, k in ((KEY, 'key'), (RIM, 'rim')): o.data.color, o.data.energy = q[k][0], q[k][1] * (2.1 if s['room'] != 'morning' else .62)
    STRIP.data.color = q['strip']


# ---------- rain on the glass ----------
water, N, Lk = new('water'); b = N['Principled BSDF']; b.inputs['Base Color'].default_value = (1, 1, 1, 1); b.inputs['Roughness'].default_value = 0; b.inputs['IOR'].default_value = 1.33; b.inputs['Transmission Weight'].default_value = 1
rnd, V, F, seen = random.Random(5), [], [], []
while len(seen) < 95:
    r, a, k = 1.02 * math.sqrt(rnd.random()), rnd.uniform(0, 6.283), .010 + .040 * rnd.random() ** 3; x, y = r * math.cos(a), r * math.sin(a)
    if math.hypot(x + .54, y - .52) < .30 + k or any(math.hypot(x - u, y - v) < k + w + .01 for u, v, w in seen): continue
    seen.append((x, y, k)); z = .022 + .050 * (1 - min(1, r / 1.062) ** 2); o = len(V); st = rnd.uniform(1, 1.35)
    for i in range(9):
        t = i / 8 * math.pi / 2
        V += [(x + k * math.cos(t) * math.cos(j * math.pi / 12), y + st * k * math.cos(t) * math.sin(j * math.pi / 12), z + .5 * k * math.sin(t)) for j in range(24)]
    F += [(o + i * 24 + j, o + i * 24 + (j + 1) % 24, o + i * 24 + 24 + (j + 1) % 24, o + i * 24 + 24 + j) for i in range(8) for j in range(24)] + [tuple(o + 23 - j for j in range(24))]
RAIN = obj('rain', V, F, water, 60); RAIN.visible_shadow = False; RAIN.parent = WATCH

# ---------- the camera ----------
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; C = cam.data; C.sensor_fit = 'HORIZONTAL'; C.sensor_width = 36; C.lens = 36 * FPX / A.W; C.dof.use_dof = True; C.dof.aperture_fstop = .34; C.clip_end = 200
r = sc.render; r.engine = 'CYCLES'; c = sc.cycles; c.samples = SPP; c.use_denoising = True; c.max_bounces = 7 if os.environ.get('FINE') else 5; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 4; c.use_adaptive_sampling = True; c.adaptive_threshold = .02; r.use_persistent_data = True
r.resolution_x, r.resolution_y, r.resolution_percentage = A.W, A.H, PCT; sc.view_settings.view_transform = 'Standard'; r.image_settings.color_depth = '8'; r.image_settings.compression = 15
try: c.denoiser = 'OPENIMAGEDENOISE'
except Exception: pass

F = [int(x) for x in os.environ['LOOK'].split(',')] if os.environ.get('LOOK') else list(range(A.N)); F = [f for i, f in enumerate(F) if i * PARTS // len(F) == PART]; pic = None
for f in F:
    p = os.path.join(OUT, f'{f:04d}.png')
    if os.path.exists(p): continue
    t = time.time(); s = A.shot(f); room(s); q = ROOM[s['room']]; g = (f - s['a']) / A.FPS; u = (f - s['a']) / (s['e'] - s['a'])
    old = pic; pic = bpy.data.images.load(os.path.join(DIALS, f'{f:04d}.png')); img.image = pic
    if old: bpy.data.images.remove(old)
    yaw, pitch = A.turn(f); M = Matrix.Rotation(math.radians(yaw), 4, 'Y') @ Matrix.Rotation(math.radians(pitch), 4, 'X'); WATCH.matrix_world = M; DISC.matrix_world = M
    cx, cy, R = A.camera(f); D = FPX / R; cam.location = ((A.W / 2 - cx) / R, (cy - A.H / 2) / R, D); C.dof.focus_distance = D - (M @ Vector((s['fact'][0] * .6, s['fact'][1] * .6, 0))).z
    RAIN.hide_render = s['room'] != 'rain'; C.dof.aperture_fstop = 2.2 if s['room'] == 'stars' else .34
    for o, x, y, z, w, ph, sp in balls:
        x = (x + q['go'][0] * sp * g + w) % (2 * w) - w; o.location = (x + cam.location.x * .6, y + q['go'][1] * sp * g + cam.location.y * .6, z); k = 1 + (.10 * math.sin(7 * g * sp + ph) * math.sin(3.1 * g + 2 * ph) if s['room'] in ('table', 'pool') else .3 * math.sin(4 * g * sp + ph) if s['room'] == 'stars' else 0); o.scale = (k, k, k)
    x = -4.2 + 8.4 * u; aim(STRIP, (x + cam.location.x, 1.2, 6.2), (0, 0, 0)); STRIP.data.energy = (4.5 if s['room'] != 'morning' else 5) * (1 if s['room'] != 'gold' else .6 + 1.8 * A.ease((f - A.GOLDLIGHT) / 6))
    r.filepath = p; bpy.ops.render.render(write_still=True); print('##', f, round(time.time() - t, 1), flush=True)
