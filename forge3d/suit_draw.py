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


def make(name):
    if name in ('wool', 'fuzz'): return yarn(name, Roughness=.85, Specular_IOR_Level=.18, Sheen_Weight=.35, Sheen_Roughness=.45)
    if name == 'silk': return yarn(name, Roughness=.34, Specular_IOR_Level=.75, Sheen_Weight=.15)
    if name == 'lurex': return yarn(name, Metallic=1., Roughness=.30)
    if name == 'back': return bsdf(name, Base_Color=hexc(meta.get('back', '#050506')), Roughness=.9, Specular_IOR_Level=.05)[0]
    if name == 'pearl': return bsdf(name, Base_Color=hexc('#efe6da'), Roughness=.16, Specular_IOR_Level=.7, Coat_Weight=.6, Coat_Roughness=.03, Thin_Film_Thickness=420., Thin_Film_IOR=1.45)[0]
    if name == 'cloth_black': return bsdf(name, Base_Color=hexc('#1e1f25'), Roughness=.8, Specular_IOR_Level=.2, Sheen_Weight=.2)[0]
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
    LACQUER = dict(black='#050507', navy='#0a1330', wine='#3a0712', green='#06241b', ivory='#e8dfcd', onyx='#020203')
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
L.new(co.outputs['Generated'], sp.inputs[0]); L.new(sp.outputs[1], mr.inputs[0]); L.new(mr.outputs[0], rm.inputs[0]); L.new(rm.outputs[0], N['Background'].inputs[0]); e = rm.color_ramp.elements
for el, (p, v) in zip([e[0], e[1], e.new(.5), e.new(.62)], ((0, .01), (1, .5), (.475, .012), (.56, .34))): el.position, el.color = p, (v, v * 1.0, v * 1.04, 1)
lamp('key', 318, 41, (4.4, 4.4), 13.5, (1, .97, .925), see='matt')                 # the light on the cloth: low, so that each thread has a shadow
lamp('fill', 120, 55, (8, 8), .75, (.86, .92, 1), see='matt')
lamp('card', 320, 43, (4.6, 4.4), 4.2, (1, .97, .92), see='shine'); lamp('card2', 296, 27, (4.5, 2.6), 1.1, (1, .95, .88), see='shine'); lamp('card3', 352, 52, (4.5, 2.2), 1.5, see='shine')   # what the metal sees: windows with dark between them
lamp('top', 325, 73, (4.4, 2.6), 1.7, (1, .97, .92), see='shine'); lamp('tube', 330, 62, (6, .5), 11., see='shine'); lamp('side', 104, 38, (4.6, 2.4), 1.25, (.86, .93, 1), see='shine'); lamp('low', 205, 32, (6, 1.2), .8, (1, .90, .78), see='shine')

cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type, cam.data.ortho_scale = 'ORTHO', 4.8; cam.matrix_world = Matrix.Translation((0, 0, 20))
view = (sys.argv[sys.argv.index('--') + 1:] + ['top'])[4]
if view != 'top':                                                                  # a close look from the side, with a lens that is sharp only in one place: macro,x,y = the place
    _, fx, fy, *more = view.split(','); at = Vector((float(fx) * U, float(fy) * U, .1)); far = 9.; e, a = math.radians(38), math.radians(float(more[0]) if more else 200); eye = at + Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e))) * far
    z = (eye - at).normalized(); x = Vector((0, 0, 1)).cross(z).normalized(); cam.matrix_world = Matrix.Translation(eye) @ Matrix((x, z.cross(x), z)).transposed().to_4x4()
    cam.data.type, cam.data.lens, cam.data.sensor_width = 'PERSP', 85, 32; cam.data.dof.use_dof, cam.data.dof.focus_distance, cam.data.dof.aperture_fstop = True, far, .35
sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.device, cy.samples, cy.use_adaptive_sampling, cy.adaptive_threshold = 'CPU', spp, True, .015; cy.use_denoising, cy.denoiser = True, 'OPENIMAGEDENOISE'; cy.max_bounces, cy.diffuse_bounces, cy.glossy_bounces, cy.transparent_max_bounces = 5, 3, 4, 4; cy.caustics_reflective = cy.caustics_refractive = False; cy.sample_clamp_indirect = 6; cy.pixel_filter_type, cy.filter_width = 'BLACKMAN_HARRIS', 1.3
try: sc.cycles_curves.shape, sc.cycles_curves.subdivisions = 'THICK', 2
except Exception as x: print('## curves:', x)
sc.view_settings.view_transform, sc.view_settings.exposure = 'Khronos PBR Neutral', meta.get('exposure', 0.); im = sc.render.image_settings; im.file_format, im.color_mode, im.color_depth, im.compression = 'PNG', 'RGBA', '8', 30
sc.render.film_transparent = True; sc.render.resolution_x = sc.render.resolution_y = px; sc.render.filepath = os.path.abspath(out); bpy.ops.render.render(write_still=True); print(f'## {out} {time.time() - t0:.0f}s', flush=True)
