"""suit_draw.py: Blender lights and photographs a dial that suit_make.py made.   blender -b -P suit_draw.py -- dial.npz picture.png pixels samples"""
import json, math, os, sys, time
import bpy
import numpy as np
from mathutils import Matrix, Vector

src, out, px, spp = sys.argv[sys.argv.index('--') + 1:][:4]; px, spp = int(px), int(spp); t0 = time.time(); U = .01
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; D = np.load(src); meta = json.loads(str(D['meta']))
lin = lambda c: c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4
hexc = lambda h, k=1: (*(lin(int(h[i:i + 2], 16) / 255) * k for i in (1, 3, 5)), 1)


# ---------- what it is made of ----------
def bsdf(name, **kw):
    m = bpy.data.materials.new(name); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']
    for k, v in kw.items(): p.inputs[k.replace('_', ' ')].default_value = v
    return m, m.node_tree.nodes, m.node_tree.links, p


def yarn(name, **kw):
    m, N, L, p = bsdf(name, **kw); a = N.new('ShaderNodeAttribute'); a.attribute_type, a.attribute_name = 'GEOMETRY', 'col'; L.new(a.outputs['Color'], p.inputs['Base Color'])
    if 'Sheen_Weight' in kw: L.new(a.outputs['Color'], p.inputs['Sheen Tint'])
    return m


METAL = dict(gold=(1.0, .72, .35), rose=(.97, .58, .42), steel=(.86, .87, .89), pale=(.98, .86, .64), blue=(.012, .075, .36), bronze=(.72, .47, .27))


def picture(k):
    """a print: colours, and in the 4th channel where there is paint"""
    a = D[k]; n = a.shape[0]; im = bpy.data.images.new(k, n, n, alpha=True); im.alpha_mode = 'CHANNEL_PACKED'; im.pixels.foreach_set((a[::-1].astype(np.float32) / 255).ravel()); im.update(); im.pack(); return im


def stuff(name, s):
    """a plate: metal or paint, a brush (sun rays, turned rings, straight lines), print on it, a polish over it"""
    m, N, L, p = bsdf(name, Roughness=s.get('rough', .4), Metallic=float(s.get('metal', 0)), Specular_IOR_Level=.5, Coat_Weight=s.get('coat', 0.), Coat_Roughness=.03, Coat_IOR=1.55, Anisotropic=s.get('aniso', 0.)); new = lambda k, **kw: (lambda n: ([setattr(n, a, b) for a, b in kw.items()], n)[1])(N.new('ShaderNode' + k)); co = new('TexCoord'); brush = s.get('brush')
    def num(op, a, b): n = new('Math', operation=op); [(L.new(v, n.inputs[i]) if hasattr(v, 'links') else setattr(n.inputs[i], 'default_value', v)) for i, v in enumerate((a, b))]; return n.outputs[0]
    if 'print' in s:
        mp = new('Mapping'); mp.inputs['Scale'].default_value = (.5 / s['r'] / U, .5 / s['r'] / U, 1); mp.inputs['Location'].default_value = (.5, .5, 0); im = new('TexImage', extension='EXTEND'); im.image = picture(s['print']); L.new(co.outputs['Object'], mp.inputs[0]); L.new(mp.outputs[0], im.inputs[0]); L.new(im.outputs[0], p.inputs['Base Color'])
        bare = num('SUBTRACT', 1., im.outputs[1]); L.new(num('MULTIPLY', bare, float(s.get('metal', 0))), p.inputs['Metallic']); L.new(num('ADD', num('MULTIPLY', bare, s.get('rough', .4) - .5), .5), p.inputs['Roughness'])
    else: p.inputs['Base Color'].default_value = hexc(s['base'])
    if 'lit' in s:                                                                 # a sheet of glass that shines: the picture is light
        mp = new('Mapping'); mp.inputs['Scale'].default_value = (.5 / s['r'] / U, .5 / s['r'] / U, 1); mp.inputs['Location'].default_value = (.5, .5, 0); im = new('TexImage', extension='EXTEND'); im.image = picture(s['lit']); L.new(co.outputs['Object'], mp.inputs[0]); L.new(mp.outputs[0], im.inputs[0]); L.new(im.outputs[0], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = s.get('power', 1.)
    if 'sheen' in s: p.inputs['Sheen Weight'].default_value, p.inputs['Sheen Roughness'].default_value, p.inputs['Sheen Tint'].default_value = s['sheen'], .4, hexc(s['base'])
    if 'emit' in s: p.inputs['Emission Color'].default_value, p.inputs['Emission Strength'].default_value = hexc(s['emit'][0]), s['emit'][1]
    h = None
    if brush in ('sun', 'round'):
        tg = new('Tangent', direction_type='RADIAL', axis='Z'); L.new(tg.outputs[0], p.inputs['Tangent']); p.inputs['Anisotropic Rotation'].default_value = .25 if brush == 'sun' else 0.
        if brush == 'sun': sp = new('SeparateXYZ'); L.new(co.outputs['Object'], sp.inputs[0]); no = new('TexNoise', noise_dimensions='1D'); L.new(num('MULTIPLY', num('ARCTAN2', sp.outputs[1], sp.outputs[0]), 130.), no.inputs['W']); no.inputs['Detail'].default_value = 4; h = no.outputs[0], .006, .35
    if brush == 'line':
        cx = new('CombineXYZ'); cx.inputs[1].default_value = 1; L.new(cx.outputs[0], p.inputs['Tangent']); mp2 = new('Mapping'); mp2.inputs['Scale'].default_value = (75, .9, 1); no = new('TexNoise'); no.inputs['Scale'].default_value, no.inputs['Detail'].default_value = 2., 4; L.new(co.outputs['Object'], mp2.inputs[0]); L.new(mp2.outputs[0], no.inputs['Vector']); h = no.outputs[0], .006, .45
    if s.get('grain'): no = new('TexNoise'); no.inputs['Scale'].default_value, no.inputs['Detail'].default_value = s['grain'][0] / 10, 3; L.new(co.outputs['Object'], no.inputs['Vector']); h = no.outputs[0], .01, s['grain'][1]
    if s.get('wrinkle'): vo = new('TexVoronoi', feature='SMOOTH_F1'); vo.inputs['Scale'].default_value = s['wrinkle']; L.new(co.outputs['Object'], vo.inputs['Vector']); h = vo.outputs[0], .6 / s['wrinkle'], .7
    if h: bu = new('Bump'); bu.inputs['Distance'].default_value, bu.inputs['Strength'].default_value = h[1], h[2]; L.new(h[0], bu.inputs['Height']); L.new(bu.outputs[0], p.inputs['Normal'])
    return m


def make(name):
    if name in meta.get('stuff', {}): return stuff(name, meta['stuff'][name])
    if name.startswith('lume_'): return bsdf(name, Base_Color=hexc(dict(green='#d3e8a8', cream='#f0dfb4', white='#eef0ea', ice='#d3ecf2')[name[5:]]), Roughness=.6, Specular_IOR_Level=.3, Emission_Color=hexc(dict(green='#b6e07a', cream='#f0d79a', white='#ffffff', ice='#9fe2f5')[name[5:]]), Emission_Strength=.05)[0]
    if name in ('wool', 'fuzz'): return yarn(name, Roughness=.85, Specular_IOR_Level=.18, Sheen_Weight=.35, Sheen_Roughness=.45)
    if name == 'silk': return yarn(name, Roughness=.34, Specular_IOR_Level=.75, Sheen_Weight=.15)
    if name == 'lurex': return yarn(name, Metallic=1., Roughness=.30)
    if name == 'back': return bsdf(name, Base_Color=hexc(meta.get('back', '#050506')), Roughness=.9, Specular_IOR_Level=.05)[0]
    if name == 'pearl': return bsdf(name, Base_Color=hexc('#efe6da'), Roughness=.16, Specular_IOR_Level=.7, Coat_Weight=.6, Coat_Roughness=.03, Thin_Film_Thickness=420., Thin_Film_IOR=1.45)[0]
    if name == 'pearl2': return bsdf(name, Base_Color=hexc('#f6ece2'), Metallic=.35, Roughness=.17, Specular_IOR_Level=.8, Coat_Weight=1., Coat_Roughness=.03, Thin_Film_Thickness=430., Thin_Film_IOR=1.45)[0]
    if name == 'cloth_black': return bsdf(name, Base_Color=hexc('#1e1f25'), Roughness=.8, Specular_IOR_Level=.2, Sheen_Weight=.2)[0]
    if name == 'cutice': return bsdf(name, Base_Color=(.80, .91, 1, 1), Roughness=.10, IOR=1.42, Transmission_Weight=.62, Specular_IOR_Level=.9, Coat_Weight=1., Coat_Roughness=.03, Emission_Color=hexc('#9cc8ff'), Emission_Strength=.10)[0]
    if name in ('diamond_ice', 'diamond_fire'): return bsdf(name, Base_Color=(.62, .80, 1, 1) if name[8:] == 'ice' else (1, .80, .62, 1), Metallic=1., Roughness=.02)[0]
    if name == 'diamond': return bsdf(name, Base_Color=(.93, .96, 1, 1), Metallic=1., Roughness=.02)[0]
    if name == 'cotton': return bsdf(name, Base_Color=hexc('#f1f0ec'), Roughness=.8, Specular_IOR_Level=.2, Sheen_Weight=.1)[0]
    if name == 'mop':                                                              # mother-of-pearl: soft clouds of pink and green under a polish
        m, N, L, p = bsdf(name, Roughness=.18, Specular_IOR_Level=.8, Coat_Weight=.8, Coat_Roughness=.04); co, mp, no, rm = (N.new('ShaderNode' + k) for k in ('TexCoord', 'Mapping', 'TexNoise', 'ValToRGB')); mp.inputs['Scale'].default_value = (2.0, 5.5, 1); no.inputs['Scale'].default_value, no.inputs['Detail'].default_value, no.inputs['Distortion'].default_value = 1.6, 3, 1.4
        L.new(co.outputs['Object'], mp.inputs[0]); L.new(mp.outputs[0], no.inputs['Vector']); L.new(no.outputs[0], rm.inputs[0]); L.new(rm.outputs[0], p.inputs['Base Color']); e = rm.color_ramp.elements
        for el, (q, h) in zip([e[0], e[1], e.new(.45), e.new(.55), e.new(.62)], ((.30, '#c9d8d6'), (.75, '#f3e6e4'), (.44, '#f4f1ea'), (.53, '#d8c9d6'), (.62, '#dfeee6'))): el.position, el.color = q, hexc(h)
        return m
    b, _, kind = name.partition('_')
    if b == 'enamel': return bsdf(name, Base_Color=hexc(dict(navy='#0a1b52', black='#15161a', green='#0b4a36', wine='#5e0f22')[kind]), Metallic=1., Roughness=.24, Coat_Weight=1., Coat_Roughness=.02, Coat_IOR=1.6)[0]
    if b == 'satin': return bsdf(name, Base_Color=hexc(dict(black='#0a0b0e', wine='#3c0a16', navy='#0a1024')[kind]), Roughness=.27, Specular_IOR_Level=1., IOR=1.7, Sheen_Weight=.12, Sheen_Roughness=.3, Sheen_Tint=hexc('#8f96a8'))[0]
    if b == 'leather':
        m, N, L, p = bsdf(name, Base_Color=hexc(dict(cognac='#6b2f12', dark='#38190b', black='#121112')[kind]), Roughness=.32, Specular_IOR_Level=.6, Coat_Weight=.6, Coat_Roughness=.12); co, vo, bu = (N.new('ShaderNode' + k) for k in ('TexCoord', 'TexVoronoi', 'Bump')); vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value = 34; bu.inputs['Distance'].default_value, bu.inputs['Strength'].default_value = .012, .35
        L.new(co.outputs['Object'], vo.inputs['Vector']); L.new(vo.outputs[0], bu.inputs['Height']); L.new(bu.outputs[0], p.inputs['Normal']); return m
    if b in METAL:
        m, N, L, p = bsdf(name, Base_Color=(*METAL[b], 1), Metallic=.55 if kind == 'satin' else 1., Roughness=.32 if kind == 'satin' else .055)
        if kind == 'satin':                                                        # fine lines of the brush
            co, mp, no, bu = (N.new('ShaderNode' + k) for k in ('TexCoord', 'Mapping', 'TexNoise', 'Bump')); mp.inputs['Scale'].default_value = (90, 1.2, 1); no.inputs['Scale'].default_value = 3; bu.inputs['Distance'].default_value, bu.inputs['Strength'].default_value = .004, .5
            L.new(co.outputs['Object'], mp.inputs[0]); L.new(mp.outputs[0], no.inputs['Vector']); L.new(no.outputs[0], bu.inputs['Height']); L.new(bu.outputs[0], p.inputs['Normal'])
        return m
    LACQUER = dict(black='#050507', navy='#0a1330', wine='#3a0712', green='#06241b', ivory='#e8dfcd', onyx='#020203', ruby='#a80a2c')
    return bsdf(name, Base_Color=hexc(LACQUER.get(name, name if name[0] == '#' else '#ff00ff')), Roughness=.22, Specular_IOR_Level=.5, Coat_Weight=1., Coat_Roughness=.025, Coat_IOR=1.6)[0]


made = {}
mat = lambda n: made.setdefault(n, None) or made.update({n: make(n)}) or made[n]


# ---------- the shapes ----------
for it in meta['items']:
    k = it['key']
    if it['kind'] == 'mesh':
        V, F = D[k + 'V'], D[k + 'F']; me = bpy.data.meshes.new(k); n, q = F.shape; me.vertices.add(len(V)); me.vertices.foreach_set('co', (V * U).ravel()); me.loops.add(n * q); me.loops.foreach_set('vertex_index', F.ravel()); me.polygons.add(n); me.polygons.foreach_set('loop_start', np.arange(0, n * q, q, dtype=np.int32))
        for m in it['mat']: me.materials.append(mat(m))
        if 'K' in it['names']: me.polygons.foreach_set('material_index', D[k + 'K'])
        me.update(calc_edges=True); me.validate(); me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(24 if it['mat'][0] != 'diamond' else 1)); o = bpy.data.objects.new(k, me)
    else:
        n, P, r, c = (D[k + s] for s in 'nPrc'); cu = bpy.data.hair_curves.new(k); cu.add_curves(n.tolist()); cu.attributes['position'].data.foreach_set('vector', (P * U).ravel()); a = cu.attributes.get('radius') or cu.attributes.new('radius', 'FLOAT', 'POINT'); a.data.foreach_set('value', r * U)
        a = cu.attributes.new('col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', c.ravel()); cu.materials.append(mat(it['mat'][0])); o = bpy.data.objects.new(k, cu)
    if 'org' in it: o.location = (it['org'][0] * U, it['org'][1] * U, 0)
    if it.get('quiet'): o.visible_glossy = False                                   # other metal does not show it
    o['part'] = it.get('part') or 'base'; o['mark'] = it.get('mark', 0)
    sc.collection.objects.link(o)
print(f'## {len(meta["items"])} parts in {time.time() - t0:.0f}s', flush=True)


# ---------- the studio ----------
def lamp(name, az, el, size, bright, color=(1, 1, 1), dist=11., see='both', aim=(0, 0, 0)):
    """az = clock angle it comes from, el = height over the dial. bright = how bright the card itself looks."""
    a, e = math.radians(az), math.radians(el); p = Vector((dist * math.cos(e) * math.sin(a), dist * math.cos(e) * math.cos(a), dist * math.sin(e)))
    d = bpy.data.lights.new(name, 'AREA'); d.shape, d.size, d.size_y, d.color = 'RECTANGLE', size[0], size[1], color; d.energy = bright * math.pi * size[0] * size[1]
    o = bpy.data.objects.new(name, d); sc.collection.objects.link(o); z = (p - Vector(aim)).normalized(); x = Vector((0, 0, 1)).cross(z).normalized(); o.matrix_world = Matrix.Translation(p) @ Matrix((x, z.cross(x), z)).transposed().to_4x4()
    o.visible_diffuse, o.visible_glossy = see != 'shine', see != 'matt'; return o


W = bpy.data.worlds.new('w'); sc.world = W; W.use_nodes = True; N, L = W.node_tree.nodes, W.node_tree.links; co, sp, mr, rm = (N.new('ShaderNode' + k) for k in ('TexCoord', 'SeparateXYZ', 'MapRange', 'ValToRGB')); mr.inputs['From Min'].default_value = -1
sky = N.new('ShaderNodeMapping'); L.new(co.outputs['Generated'], sky.inputs[0]); L.new(sky.outputs[0], sp.inputs[0]); L.new(sp.outputs[1], mr.inputs[0]); L.new(mr.outputs[0], rm.inputs[0]); L.new(rm.outputs[0], N['Background'].inputs[0]); e = rm.color_ramp.elements
for el, (p, v) in zip([e[0], e[1], e.new(.5), e.new(.62)], ((0, .01), (1, .5), (.475, .012), (.56, .34))): el.position, el.color = p, (v, v * 1.0, v * 1.04, 1)
lamp('key', 318, 41, (4.4, 4.4), 13.5, (1, .97, .925), see='matt')                 # the light on the cloth: low, so that each thread has a shadow
lamp('fill', 120, 55, (8, 8), .75, (.86, .92, 1), see='matt')
lamp('card', 320, 43, (4.6, 4.4), 4.2, (1, .97, .92), see='shine'); lamp('card2', 296, 27, (4.5, 2.6), 1.1, (1, .95, .88), see='shine'); lamp('card3', 352, 52, (4.5, 2.2), 1.5, see='shine')   # what the metal sees: windows with dark between them
lamp('top', 325, 73, (4.4, 2.6), 1.7, (1, .97, .92), see='shine'); lamp('tube', 330, 62, (6, .5), 11., see='shine'); lamp('side', 104, 38, (4.6, 2.4), 1.25, (.86, .93, 1), see='shine'); lamp('low', 205, 32, (6, 1.2), .8, (1, .90, .78), see='shine')
if meta.get('swing'):                                                              # the wrist turns: all lamps go round the dial by so many degrees, clockwise
    for o in sc.objects:
        if o.name == 'key': o.location *= meta.get('bring', 1); o.data.energy *= meta.get('bring', 1) ** 2; sc.view_layers[0].update()   # bring: the lamp is nearer, so the side next to it is brighter
        if o.type == 'LIGHT': o.matrix_world = Matrix.Rotation(-math.radians(meta['swing']), 4, 'Z') @ o.matrix_world

cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type, cam.data.ortho_scale = 'ORTHO', 4.8; cam.matrix_world = Matrix.Translation((0, 0, 20))
view = (sys.argv[sys.argv.index('--') + 1:] + ['top'])[4]
if view == 'dark':                                                                 # the lights go out: only the paint glows, a little light stays on the metal
    for o in sc.objects:
        if o.type == 'LIGHT': o.data.energy *= .085
    N['Background'].inputs[1].default_value = .06
    for n, m in made.items():
        if n.startswith('lume_'): p = m.node_tree.nodes['Principled BSDF']; p.inputs['Emission Strength'].default_value = .9; p.inputs['Emission Color'].default_value = hexc(dict(green='#7dff9a', cream='#8dffb0', white='#6fd8ff', ice='#62d9ff')[n[5:]])
elif view not in ('top', 'kit'):                                                                  # a close look from the side, with a lens that is sharp only in one place: macro,x,y = the place
    _, fx, fy, *more = view.split(','); at = Vector((float(fx) * U, float(fy) * U, .1)); far = 9.; e, a = math.radians(38), math.radians(float(more[0]) if more else 200); eye = at + Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e))) * far
    z = (eye - at).normalized(); x = Vector((0, 0, 1)).cross(z).normalized(); cam.matrix_world = Matrix.Translation(eye) @ Matrix((x, z.cross(x), z)).transposed().to_4x4()
    cam.data.type, cam.data.lens, cam.data.sensor_width = 'PERSP', 85, 32; cam.data.dof.use_dof, cam.data.dof.focus_distance, cam.data.dof.aperture_fstop = True, far, .35
sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.device, cy.samples, cy.use_adaptive_sampling, cy.adaptive_threshold = 'CPU', spp, True, .015; cy.use_denoising, cy.denoiser = True, 'OPENIMAGEDENOISE'; cy.max_bounces, cy.diffuse_bounces, cy.glossy_bounces, cy.transparent_max_bounces = 5, 3, 4, 4; cy.caustics_reflective = cy.caustics_refractive = False; cy.sample_clamp_indirect = 6; cy.pixel_filter_type, cy.filter_width = 'BLACKMAN_HARRIS', 1.3
try: sc.cycles_curves.shape, sc.cycles_curves.subdivisions = 'THICK', 2
except Exception as x: print('## curves:', x)
sc.view_settings.view_transform, sc.view_settings.exposure = 'Khronos PBR Neutral', meta.get('exposure', 0.); im = sc.render.image_settings; im.file_format, im.color_mode, im.color_depth, im.compression = 'PNG', 'RGBA', '8', 30
sc.render.film_transparent = True; sc.render.resolution_x = sc.render.resolution_y = px
if view != 'kit': sc.render.filepath = os.path.abspath(out); bpy.ops.render.render(write_still=True); print(f'## {out} {time.time() - t0:.0f}s', flush=True); sys.exit()


# ---------- a watch in parts (kit.py): out = a folder ----------
sc.render.use_persistent_data = True; lights = [(o, o.matrix_world.copy(), o.data.energy) for o in sc.objects if o.type == 'LIGHT']; r = sc.render; r.use_border = r.use_crop_to_border = True
glow = {n: (m.node_tree.nodes['Principled BSDF'], hexc(dict(green='#7dff9a', cream='#8dffb0', white='#6fd8ff', ice='#62d9ff')[n[5:]])) for n, m in made.items() if n.startswith('lume_')}; day = {n: (p.inputs['Emission Strength'].default_value, tuple(p.inputs['Emission Color'].default_value)) for n, (p, _) in glow.items()}
for s in meta['shots']:
    for o in sc.objects:
        if 'part' in o: here = o['part'] == (s['part'] or 'base') and (not s.get('only') or bool(o[s['only']])); o.hide_render = not here and o['part'] not in s.get('cast', ()); o.visible_camera = here   # cast: only its shadow is there
    dark = s.get('view') == 'dark'; q = math.radians(s['rot']); sky.inputs['Rotation'].default_value = (0, 0, q); N['Background'].inputs[1].default_value = .06 if dark else 1.
    for o, m, e in lights: o.matrix_world = Matrix.Rotation(-q, 4, 'Z') @ m; o.data.energy = e * (.085 if dark else 1)
    for n, (p, c) in glow.items(): p.inputs['Emission Strength'].default_value, p.inputs['Emission Color'].default_value = (.9, c) if dark else day[n]
    x0, y0, x1, y1 = s['box']; r.border_min_x, r.border_min_y, r.border_max_x, r.border_max_y = ((v + 240) / 480 for v in (x0, y0, x1, y1)); r.filepath = os.path.abspath(os.path.join(out, s['out'] + '.png')); bpy.ops.render.render(write_still=True); print(f"## {s['out']} {time.time() - t0:.0f}s", flush=True)
