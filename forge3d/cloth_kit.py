"""cloth_kit.py: a cloth face of cloth3.py taken apart for a real watch face.   blender -b -P cloth_kit.py -- <face> <look> . <out folder> pixels samples
Pixels = 480 x a whole number. It draws: base0 (the dial without hands), and for each look with its own metal the hands at 12 under eight lamps, the seconds hand and the cap.
Look 0 also: glow (the same dial while all its gold thread shines) and mask (red = metal, green = the hour marks, blue = other metal parts). forge3d/cloth_take.py reads them."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); os.environ['KIT'] = '1'
exec(compile(open(os.path.join(HERE, 'cloth3.py'), encoding='utf8').read().split('EXP, METAL = 0., []')[0], 'cloth3.py', 'exec'), globals())
HA = MA = SA = 0; EXP, METAL = 0., []; HANDS = True


def smooth_mix(A, B, M, blur=.9, lift=.55):
    """weave B where the mask M (in fine pixels) is, else weave A: the edge of the pattern is smooth, it does not follow the steps of the threads"""
    H, W_ = M.shape; fy, fx = np.fft.fftfreq(H)[:, None], np.fft.rfftfreq(W_)[None]; g = lambda s: np.fft.irfft2(np.fft.rfft2(M.astype(np.float32)) * np.exp(-2 * pi ** 2 * s * s * (fy * fy + fx * fx)), (H, W_)).clip(0, 1).astype(np.float32)
    m = g(blur); fat = np.clip(g(4.) * 1.25, 0, 1) * m; A.c = A.c * (1 - m[..., None]) + B.c * m[..., None]; A.h = A.h * (1 - m) + (B.h * .8 + lift * fat) * m; A.metal = B.metal * m; return A


SHERWANI = [dict(silk=('#f7eed9', '#e6d9bb'), thread='#e2ad52', sat=('#f8f0dd', '#efe3c9'), metal=GOLD, zari=(.95, .68, .30), enamel='#5c0a1e', plate='#4a0818', knob=('#e2b45c', '#f0e2c2')),
            dict(silk=('#14214f', '#1c2c62'), thread='#e2ad52', sat=('#16245a', '#1d2e68'), metal=GOLD, zari=(.95, .68, .30), enamel='#f6ecd8', plate='#0a1230', knob=('#e2b45c', '#d8b870')),
            dict(silk=('#6b0f27', '#7d1733'), thread='#e2ad52', sat=('#72112b', '#841a37'), metal=GOLD, zari=(.95, .68, .30), enamel='#f6ecd8', plate='#33050f', knob=('#e2b45c', '#d8b870')),
            dict(silk=('#cde6d3', '#bad7c2'), thread='#8f9ba4', sat=('#d3e9d8', '#c0dbc8'), metal=STEEL, zari=(.84, .87, .91), enamel='#06402f', plate='#06352a', knob=('#dfe5ea', '#b9d4c0'))]


def sherwani():
    """ivory silk woven with gold thread, fabric buttons down the middle, a band collar; leaves sewn in gold mark the hours"""
    global EXP, HANDS; EXP = (.62, .5, .5, .55)[look]; C_ = SHERWANI[look]; HANDS = look != 2      # look 2 has the hands of look 1
    p, n, q8 = 1.25, 408, 8; f = p / q8; gx, gy = 85., 127.5; g = (np.arange(n * q8, dtype=np.float32) + .5) * f; X, Y = np.meshgrid(g, g); nx, ny = round(gx / f), round(gy / f)
    mango = curve([(0, -19), (-9, -16), (-13, -7), (-11.5, 3), (-4, 11), (5, 16), (12, 22), (17.5, 20), (17.5, 13.5), (13, 12.5), (12.5, 5), (12.8, -6), (9, -15.5)], 8, True)
    def bud(X, Y):
        d = np.where(far(X, Y, mango)[1], 1, -1) * far(X, Y, mango)[0]; q = (d > 0) & (d < 2.9); r_, a = np.hypot(X, Y + 5), np.arctan2(X, Y + 5); q |= (r_ < 7.4 * (.42 + .58 * np.abs(np.cos(2.5 * a)) ** .8)) & (r_ > 1.5); q |= (d < -2.4) & (d > -5.2) & (np.cos(np.arctan2(X, Y + 3) * 15) > .1) & (Y < 9); return q
    M = np.zeros(X.shape, bool); x0, y0 = np.meshgrid(g[:nx], g[:ny]); R = [at(k * 30, 206) for k in range(1, 12)]
    for ox, oy, sg in ((0, 0, 1), (gx / 2, gy / 2, -1)):
        one = bud(((x0 - ox + gx / 2) % gx - gx / 2) * sg, (y0 - oy + gy / 2) % gy - gy / 2); lx, ly = (X - ox + gx / 2) % gx - gx / 2, (Y - oy + gy / 2) % gy - gy / 2; cx, cy = (X - lx) % 510 - 255, (Y - ly - 60 + 255) % 510 - 255
        far_ = np.full(X.shape, 1e9, np.float32)
        for q in R: far_ = np.minimum(far_, np.hypot(cx - q[0], cy - q[1]))
        M |= np.tile(one, (4, 6)) & (far_ > 33)
    b = 2 * pi * Y / gy + pi / 2; s = gx / 4 * np.sin(b) * .92; k = 1 / np.sqrt(1 + (gx / 4 * .92 * 2 * pi / gy * np.cos(b)) ** 2)
    for w in ((X - gx / 4 - s) % gx, (X + gx / 4 + s) % gx): e = np.minimum(w, gx - w); M |= (e * k < 1.45) | (np.hypot(e * k - 4.6, (Y + 2.65) % 5.3125 - 2.65) < 1.3)
    j, i = IJ(n, n); A = Weave((i * 2 + j) % 5 != 0, np.zeros(n, int), np.ones(n, int), C_['silk'], p, q8, 4, slub=.05, mel=.07, twist=.05, thin=.06, wob=.06); B = Weave((i * 5 + j) % 13 == 0, np.zeros(n, int), np.ones(n, int), [C_['thread'], C_['thread']], p, q8, 5, slub=.05, mel=.07, twist=.05, thin=.05, wob=.04, gold=(0, 1)); W = smooth_mix(A, B, M)
    m = woolmat('jac', W, .46, .3, spec=.5, bumpk=.45, metal_rough=.30); pn = 200; Wp = Weave((IJ(pn, pn)[1] * 2 + IJ(pn, pn)[0]) % 5 != 0, np.zeros(pn, int), np.ones(pn, int), C_['sat'], 1.7, 9, 6, slub=.05, mel=.06, twist=.04, thin=.05); mp = woolmat('sat', Wp, .42, .3, spec=.5)
    U_ = Cloth('left', W, m, None, lambda X, Y: 1.5 * np.sin(X / 55) * np.cos(Y / 90), amp=.6, shift=(255, 60)); G, th = mat('gold', C_['metal'], .13, 1.), mat('zari', C_['zari'], .30, 1.); lf = mat('leaf', C_['zari'], .30, 1.)
    P = Cloth('placket', Wp, mp, rbox(40, 520, 1, 4, 0), lambda X, Y: 6 + 2.2 * np.sqrt(np.clip(1 - ((X - 4) / 21) ** 2, 0, 1)), (3, 6), .5, box=(-18, -244, 26, 244), pits=[(0, y, 13, 2) for y in (168, 112, 56, -56, -112 + 400, -168)])
    for x in (-15.5, 23.5): rope([(x, y, 8.2) for y in np.linspace(-244, 196, 200)], 1.7, th, 3.4, 3)
    c = lambda X, Y: Y - 188 - X * X / 260.; C = Cloth('band', Wp, mp, lambda X, Y: np.minimum(c(X, Y), 243 - np.hypot(X, Y)), lambda X, Y: 11 + 4 * np.exp(-c(X, Y) / 14), (4, 8), .5, box=(-140, 170, 140, 244)); q = np.linspace(-73, 73, 140); [rope(np.column_stack([q, 188 + q * q / 260 + o, 0 * q + 15.4]), 1.5, th, 3.4, 3) for o in (4, 8.5)]
    k = 40; Wb = Weave(plain(k, k), np.zeros(k, int), np.ones(k, int), C_['knob'], 1.5, 12, 9, gold=(0,)); mb = woolmat('btn', Wb, .5, .3, metal_rough=.3)
    for y in (168, 112, 56, -56): Cloth('knob', Wb, mb, disc(10.5, 0, y), lambda X, Y: 9 + 8.5 * np.sqrt(np.clip(1 - (X ** 2 + (Y - y) ** 2) / 112, 0, 1)), (1.5, 1.5), .45, box=(-12, y - 12, 12, y + 12), step=.3); rope(np.column_stack([ring(11.2, 90, 0, y), np.full(90, 9.4)]), 1.2, th, 3, 2)
    for k in range(1, 12):
        L, w = (34, 7.4) if k % 3 == 0 else (26, 5.6)
        for q in np.arange(-L / 2, L / 2, 1.75):
            h = w * max(.12, 1 - (2 * q / L) ** 2) ** .75
            for s in (1, -1): t = np.linspace(0, 1, 7); V = spin(np.column_stack([s * h * t, 206 + q + 4.5 * (.3 - t)]), k * 30); z = U_.at(V[:, 0], V[:, 1]) if k != 6 else 9.; tube('z', np.column_stack([V, z + 1. + 3.4 * np.sqrt(np.clip(1 - (2 * t - .9) ** 2 / 1.25, 0, 1))]), .95, lf, 8)
    x, y, w, h, r_ = 4, -112, 72, 27, 5.; slab([rr(w, h, r_, x, y), rr(w - 5, h - 5, r_ - 1.6, x, y)], 8, 6.4, .9, G); slab([rr(w - 4, h - 4, r_ - 1.4, x, y)], 8, 3.4, .2, mat('pl', C_['plate'], .3)); rim(G, top=16)      # the words of the date are live: the watch writes them
    R_ = mat('enamel', C_['enamel'], .08, 0., Coat_Weight=1., Coat_Roughness=.02)
    for a, L, w, z in (('hour', 122, 10.5, 24), ('minute', 184, 8.6, 29)): part(a); needle(0, LEAF(L, w), z, G, 2.2); needle(0, [(y + (6 if y < 60 else -5), max(.2, v - 2.4)) for y, v in LEAF(L, w)[2:-1]], z + 1.4, R_, 2.4, .1)
    part('second'); needle(0, [(-40, 1.3), (0, .9), (186, .45)], 33, G, .6, .8); part('cap'); cap(G, 32, 7); part(); daylight(13.5, 30)


# ---------- the camera ----------
globals()[name](); print(f'## built {name} in {time.time() - t0:.0f}s', flush=True)
things = [o for o in col.objects if o.type in ('MESH', 'CURVE', 'FONT', 'CURVES')]; who = lambda o: o.name.split('|')[0] if '|' in o.name else ''; mc = bpy.data.collections.new('metal')
for o in things:
    s = [m for m in getattr(o.data, 'materials', []) or [] if m]
    if s and s[0].use_nodes and 'Principled BSDF' in s[0].node_tree.nodes and psh(s[0]).inputs['Metallic'].default_value > .5: mc.objects.link(o)
for l in METAL: l.light_linking.receiver_collection = mc
o = lathe('black', [(240.4, 90), (350, 90)], mat('black', '#000000', 1., 0., Specular_IOR_Level=0.), 720); o.visible_shadow = o.visible_diffuse = o.visible_glossy = False; things.append(o); hood = o
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); col.objects.link(cam); sc.camera = cam; cam.data.type, cam.data.ortho_scale = 'ORTHO', 4.8; cam.matrix_world = Matrix.Translation((0, 0, 20)); r = sc.render; r.engine = 'CYCLES'; cy = sc.cycles; cy.device, cy.samples, cy.use_adaptive_sampling, cy.adaptive_threshold = 'CPU', spp, True, .012; cy.use_denoising, cy.denoiser = True, 'OPENIMAGEDENOISE'; cy.max_bounces, cy.diffuse_bounces, cy.glossy_bounces, cy.transmission_bounces = 6, 3, 4, 2; cy.caustics_reflective = cy.caustics_refractive = False; cy.sample_clamp_indirect = 6
sc.view_settings.view_transform, sc.view_settings.exposure = 'Khronos PBR Neutral', EXP; im = r.image_settings; im.file_format, im.color_mode, im.color_depth = 'PNG', 'RGB', '8'; r.resolution_x = r.resolution_y = px; r.use_border = r.use_crop_to_border = True; os.makedirs(out, exist_ok=True); bpy.context.view_layer.update()
lights = [(o, o.matrix_world.copy()) for o in col.objects if o.type == 'LIGHT']; turn = [n for n in sc.world.node_tree.nodes if n.bl_idname == 'ShaderNodeVectorRotate']; boxes = {}


def shot(file, show=None, lamp_=0.):
    """show = a moving part: it alone is seen, on nothing; the dial still stands in its mirror. lamp_ = the lamps go round by this angle"""
    b = [-240, -240, 240, 240]
    if show:
        P = [o.matrix_world @ Vector(c) for o in things if who(o) == show for c in o.bound_box]; b = boxes[show] = [math.floor(min(v.x for v in P) / U - 3), math.floor(min(v.y for v in P) / U - 3), math.ceil(max(v.x for v in P) / U + 3), math.ceil(max(v.y for v in P) / U + 3)]
    for o in things: p = who(o); o.hide_render = bool(p) and p != show; o.visible_camera = not show or p == show
    for o, M in lights: o.matrix_world = Matrix.Rotation(radians(-lamp_), 4, 'Z') @ M
    for n in turn: n.inputs['Angle'].default_value = radians(lamp_)
    r.film_transparent = bool(show); im.color_mode = 'RGBA' if show else 'RGB'; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = [(v + 240) / 480 for v in (b[0], b[2], b[1], b[3])]; r.filepath = os.path.abspath(os.path.join(out, file + '.png')); bpy.ops.render.render(write_still=True); print(f'## {file} {b} {time.time() - t0:.0f}s', flush=True)


shot('base0')
if HANDS:
    for p in ('hour', 'minute'): [shot(f'{p}-{k}', p, -45. * k) for k in range(8)]
    [shot(f'second-{k}', 'second', -90. * k) for k in range(4)]; shot('cap', 'cap')
if look == 0:
    more = [lamp(a, e, (5, 5), b, see='shine') for a, e, b in ((318, 74, 9), (318, 50, 7), (200, 66, 4), (60, 66, 4))]; lights += [(o, o.matrix_world.copy()) for o in more]; shot('glow'); [bpy.data.objects.remove(o) for o in more]; lights = lights[:-len(more)]
    for m in bpy.data.materials:                                                      # the mask: each metal shines in its own plain colour
        if not m.use_nodes or 'Principled BSDF' not in m.node_tree.nodes: continue
        t = m.node_tree; b = psh(m).inputs['Metallic']; e = t.nodes.new('ShaderNodeEmission'); c = t.nodes.new('ShaderNodeCombineColor'); v = b.default_value > .5
        if b.is_linked: t.links.new(b.links[0].from_socket, c.inputs[0]); m.name.startswith('btn') and t.links.new(b.links[0].from_socket, c.inputs[2])
        else: c.inputs[0].default_value, c.inputs[1].default_value, c.inputs[2].default_value = float(v), float(v and m.name.startswith('leaf')), float(v and not m.name.startswith('leaf'))
        t.links.new(c.outputs[0], e.inputs[0]); t.links.new(e.outputs[0], next(n for n in t.nodes if n.bl_idname == 'ShaderNodeOutputMaterial').inputs[0])
    sc.view_settings.view_transform, sc.view_settings.exposure = 'Raw', 0.; cy.samples, cy.use_denoising = 48, False; shot('mask')
json.dump(dict(name=name, look=look, boxes=boxes, px=px), open(os.path.join(out, 'kit.json'), 'w'))
