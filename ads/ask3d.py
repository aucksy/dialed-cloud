"""ads.ask3d: Blender draws the watch as a mark: the strap is the "?" and the "!".
blender -b --factory-startup -P ads/ask3d.py -- <out> <samples> <percent> [part of parts, as 0/4] [only these keys, with commas]
Straight from above, without perspective: the dial is a perfect round of PX dots, so the cut knows its place."""
import math, os, sys, time
import bpy
from mathutils import Matrix, Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import ask as A
argv = sys.argv[sys.argv.index('--') + 1:]; OUT, SPP, PCT = os.path.abspath(argv[0]), int(argv[1]), int(argv[2]); PART, PARTS = map(int, (argv[3] if len(argv) > 3 else '0/1').split('/')); ONLY = argv[4].split(',') if len(argv) > 4 else None
os.makedirs(OUT, exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
src = open(os.path.join(HERE, 'watch_src.py'), encoding='utf-8').read()
cut = lambda a, b: src[src.index(a):src.index(b)]
exec(cut('# ---------- shapes ----------', "strap = principled('strap'")); exec(cut("glass, N, Lk = new('glass')", '# ---------- the watch ----------'))
R = 1.0
exec(cut("lathe('edge'", 'TH = []'))
_b = black.node_tree.nodes['Principled BSDF'].inputs                      # the glass and the ring round the dial stay black: the dial brings its own light
_b['Base Color'].default_value = (.003, .003, .004, 1); _b['Roughness'].default_value = .9; _b['Specular IOR Level'].default_value = 0; _b['Coat Weight'].default_value = 0
bpy.data.objects['glass'].hide_render = True                                # its shine made the dark parts of the faces grey
lathe('dark', [(1.0, -.002), (.5, -.002), (.001, -.002)], black)
_lin = lambda c: c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4
hexc = lambda h: tuple(_lin(int(h[i:i + 2], 16) / 255) for i in (1, 3, 5))
FLOOR = -.62

# ---------- the room ----------
sc.world = bpy.data.worlds.new('w'); sc.world.use_nodes = True; N, Lk = sc.world.node_tree.nodes, sc.world.node_tree.links; bg = N['Background']
tc, sp, ra, lp, mx = (N.new('ShaderNode' + k) for k in ('TexCoord', 'SeparateXYZ', 'ValToRGB', 'LightPath', 'Mix'))      # metal sees a studio with bright and dark stripes, all other things soft light from all sides
Lk.new(tc.outputs['Generated'], sp.inputs[0]); Lk.new(sp.outputs[1], ra.inputs[0]); mx.data_type = 'RGBA'; mx.inputs[6].default_value = (.62, .62, .64, 1)
mp = N.new('ShaderNodeMapRange'); mp.inputs['From Min'].default_value = -1; Lk.new(sp.outputs[1], mp.inputs[0]); Lk.new(mp.outputs[0], ra.inputs[0])
E = ra.color_ramp.elements; E[0].position, E[0].color = 0, (.05, .05, .06, 1); E[1].position, E[1].color = 1, (.25, .25, .27, 1)
for p, v in ((.30, .10), (.40, 1.5), (.52, 1.2), (.58, .08), (.68, .16), (.75, 2.6), (.90, 1.9)): e = E.new(p); e.color = (v, v, v, 1)
Lk.new(lp.outputs['Is Glossy Ray'], mx.inputs[0]); Lk.new(ra.outputs[0], mx.inputs[7]); Lk.new(mx.outputs[2], bg.inputs[0])
wall = principled('wall', bump=(60, (1, 1, 1), .004, .25), Roughness=.9); wall.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = .15
obj('wall', [(-40, -40, FLOOR), (40, -40, FLOOR), (40, 40, FLOOR), (-40, 40, FLOOR)], [(0, 1, 2, 3)], wall)
SUN = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sc.collection.objects.link(SUN); SUN.data.angle = math.radians(3.5); SUN.data.energy = 2.6; SUN.visible_glossy = False
SUN.matrix_world = Vector((-.62, .60, 1.0)).to_track_quat('Z', 'Y').to_matrix().to_4x4()
rubber = principled('rubber', bump=(38, (1, 1, 1), .004, .2), Roughness=.40, Coat_Weight=.25, Coat_Roughness=.22); thread = principled('thread', Roughness=.6); hole = principled('hole', Base_Color=(.004, .004, .005, 1), Roughness=.6)

# ---------- the strap: its length never changes, only how much it bends ----------
STEM, RIGHT, TURN, TAIL, B1, B2 = .30, .95, 4.42, .28, math.radians(-46), math.radians(232)
LEN = STEM + RIGHT + TURN + TAIL; NP = 220; WIDE, HIGH = .50, .17
smooth = lambda x: (x := min(1, max(0, x))) * x * (3 - 2 * x)


def line(u):
    """the middle line: (x, y, direction) every LEN / NP"""
    k = lambda s: B1 / RIGHT * smooth((s - STEM + .15) / .3) * (1 - smooth((s - STEM - RIGHT + .2) / .4)) + B2 / TURN * smooth((s - STEM - RIGHT + .2) / .4) * (1 - smooth((s - LEN + TAIL + .1) / .2))
    x, y, t, d, P = 0., .98, math.pi / 2, LEN / NP, []
    for i in range(NP + 1): P.append((x, y, t)); t += k((i + .5) * d) * (1 - u) * d; x += math.cos(t) * d; y += math.sin(t) * d
    return P


def strap(u):
    P = line(u); V, F, m = [], [], 0
    for i, (x, y, t) in enumerate(P):
        s = i * LEN / NP; e = LEN - s; w = WIDE - .03 * smooth(s / LEN); w = w * math.sqrt(max(.0009, 1 - (1 - min(1, e / .42)) ** 2)) ** .9 if e < .42 else w      # a round end
        h = HIGH * (.75 + .25 * min(1, e / .3)); r = min(w * .5, h * .5) * .92; sec = []
        for cx, cy, a in ((w - r, h / 2 - r, 0), (-(w - r), h / 2 - r, 90), (-(w - r), -(h / 2 - r), 180), (w - r, -(h / 2 - r), 270)): sec += [(cx + r * math.cos(math.radians(a + q)), cy + r * math.sin(math.radians(a + q))) for q in range(0, 91, 15)]
        nx, ny = math.sin(t), -math.cos(t); z = -.24; m = len(sec); V += [(x + nx * a, y + ny * a, z + b + (.012 * (1 - (a / max(w, .01)) ** 2) if b > 0 else 0)) for a, b in sec]
    for i in range(NP): F += [(i * m + j, (i + 1) * m + j, (i + 1) * m + (j + 1) % m, i * m + (j + 1) % m) for j in range(m)]
    F += [tuple(range(m)), tuple(range(NP * m + m - 1, NP * m - 1, -1))]; out = [obj('strap', V, F, rubber, 40)]
    at = lambda s: P[min(NP, max(0, int(round(s / LEN * NP))))]; top = -.24 + HIGH / 2
    V, F = [], []; s = .30
    while s < LEN - .40:                                    # the seam
        x, y, t = at(s); c, n = (math.cos(t), math.sin(t)), (math.sin(t), -math.cos(t))
        for g in (1, -1):
            o = len(V); a = g * (WIDE - .03 * smooth(s / LEN) - .085)
            for k in range(7):
                q = (k / 6 - .5) * .085; r = .0135 * math.sqrt(max(.05, 1 - (2 * abs(k / 6 - .5)) ** 4))
                V += [(x + c[0] * q + n[0] * (a + r * math.cos(j * math.pi / 4)), y + c[1] * q + n[1] * (a + r * math.cos(j * math.pi / 4)), top + .003 + r * math.sin(j * math.pi / 4)) for j in range(8)]
            F += [(o + k * 8 + j, o + k * 8 + (j + 1) % 8, o + k * 8 + 8 + (j + 1) % 8, o + k * 8 + 8 + j) for k in range(6) for j in range(8)]
        s += .135
    out.append(obj('seam', V, F, thread, 60)); V, F = [], []
    for i in range(5):                                      # the holes near the end
        x, y, _ = at(LEN - .55 - .27 * i); o = len(V); V += [(x, y, top + .0155)] + [(x + .062 * math.cos(q * math.pi / 16), y + .062 * math.sin(q * math.pi / 16), top + .0155) for q in range(32)]; F += [(o, o + 1 + q, o + 1 + (q + 1) % 32) for q in range(32)]
    out.append(obj('holes', V, F, hole, 60)); return out


# short metal shoulders between the watch and its strap: they keep the dot apart from the hook
for x in (.60, -.60): sweep('lug', [(.86 + .42 * t, -.150 - .05 * t - .10 * t ** 2.2) for t in [i / 12 for i in range(13)]], [.085 - .02 * (i / 12) ** 2 for i in range(13)], [.19 - .07 * i / 12 for i in range(13)], polish, x, .42)

# ---------- the camera ----------
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; cam.data.ortho_scale = A.H / A.PX
cam.location = ((A.W / 2 - A.CX) / A.PX, (A.CY - A.H / 2) / A.PX, 12)
r = sc.render; r.engine = 'CYCLES'; c = sc.cycles; c.samples = SPP; c.use_denoising = True; c.max_bounces = 6; c.use_adaptive_sampling = True; r.resolution_x, r.resolution_y = A.W, A.H; sc.view_settings.view_transform = 'Standard'; r.image_settings.color_depth = '8'; r.film_transparent = False
try: c.denoiser = 'OPENIMAGEDENOISE'
except Exception: pass


def colours(s):
    for m, h in ((wall, s['room']), (rubber, s['strap'])): m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*hexc(h), 1)
    k = hexc(s['strap']); thread.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*[min(1, q * .5 + .5) for q in k], 1) if sum(k) < 1.6 else (*[q * .35 for q in k], 1)
    g = dict(SILVER=(.80, .80, .81), WARM=(.92, .66, .36), DARK=(.10, .10, .105))[s['case']]
    for m in (polish, satin): m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*g, 1)


BIG = float(os.environ.get('BIG', 2))
work = [(s, u, big) for s in A.S if not ONLY or s['k'] in ONLY for u, big in [(q, 0) for q in A.poses(s['k'])] + [(1., 1)]]
if os.environ.get('BIG'): work = [(s, 1., 1) for s in A.S if s['near']] + [(A.S[-1], 0., 2)]      # only the near ones, very fine
if os.environ.get('LOOK'): work = [(s, float(q), 0) for s in A.S if not ONLY or s['k'] in ONLY for q in os.environ['LOOK'].split(',')]
for i, (s, u, big) in enumerate(work):
    p = os.path.join(OUT, f"{s['k']}-{('', 'big', 'bend')[big] if big else f'{u:+.2f}'}.png")
    if i % PARTS != PART or os.path.exists(p): continue
    t = time.time(); colours(s); new_ = strap(u); r.resolution_percentage = int(PCT * (BIG if big else 1)); r.filepath = p; bpy.ops.render.render(write_still=True)
    for o in new_: d = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(d)
    print('##', os.path.basename(p), round(time.time() - t, 1), flush=True)
