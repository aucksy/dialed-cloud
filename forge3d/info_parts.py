"""info_parts.py: takes a scene of info.py apart for the watch.   blender -b -P info_parts.py -- <face> <look> <pixels> <samples> <out folder> [<name> ...]      (names = only these pictures)
In the cloud: a job line  parts <face> <look> <pixels> <samples> [<name> ...]   (pixels = 480 x a whole number; first 960 24, then 1440 96). info_take.py reads what comes out.

The scene file says in one dict what is what (all names are those of part('..'); * works; leave out what you do not need):
APART = dict(
  live=('facts', 'colon'),                       never drawn: the watch writes these words
  base=dict(clear=True, w=(0, -1, 1), behind=('win',)),   behind: these parts are not drawn, but their light still falls on the ground |           the ground = all that no line names. clear: what is behind it can be seen. w: the wrist (0 = base0, -1 = base1, 1 = base2)
  layers=dict(earth=dict(parts=('earth', 'air'), wide=1.3), key=dict(parts=('key',), shade=True)),      parts that slide, swing or fade, each alone, see-through.
                                                 wide = a larger picture than the dial | w = as above | shade=True: its true shadow on the ground, a picture of its own | t = seconds since 10:08:00 | lean=False: only the lamps go with the wrist | behind=('earth',): these stand behind it and cut it (else you see the far side of a clear ball) | cast=('stones',): these are not seen, but their shadow falls on it | also=True: only one more picture, its parts stay in the ground too | box=(x0, y0, x1, y1): only this piece of the dial
  turn=dict(hour=8, min=8, sec=4),               hands: they lie at 12, under so many places of the lamp. The dial stays in their mirror. (n=1: once)
  mirror=('heaven',),                            what the hands of `turn` see in their mirror although it is a part of its own (never seen by the camera): it goes round with the lamp
  figures=dict(make=digit, at=[(x, y), ...]))    figures 0 to 9 in the matter of the face: digit(d, x, y) makes one. Each is drawn at the first place, with its shadow; `at` = all places
The shadow of a hand is made by info_take.py from its outline, because it must not turn with the hand."""
import os
_h = os.path.dirname(os.path.abspath(__file__)); exec(compile(open(os.path.join(_h, 'info.py'), encoding='utf8').read().split('# ---------- the picture ----------')[0], 'info.py', 'exec'), globals())
from fnmatch import fnmatch
from bpy_extras.object_utils import world_to_camera_view
ONLY = SHOTS; APART = {}


class At12(Now):
    """the usual moment, but every hand points to 12"""
    def __init__(n, t=36., w=0.): super().__init__(t, w); n.hour = n.minute = n.second = 0.


def main():
    global TAG; exec(compile(open(os.path.join(HERE, f'info_{name}.py'), encoding='utf8').read(), f'info_{name}.py', 'exec'), globals()); build(); g = globals(); K = g['APART']; far = 24.
    live, layers, turn, fig = K.get('live', ()), K.get('layers', {}), K.get('turn', {}), K.get('figures')
    if fig:
        for d in range(10): TAG = f'figure{d}'; fig['make'](d, *fig['at'][0])
    TAG = ''; bpy.context.view_layer.update(); print(f'## built {name}.{look} in {time.time() - t0:.0f}s', flush=True)
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); col.objects.link(cam); sc.camera = cam; cam.data.type, cam.data.lens, cam.data.clip_end = 'PERSP', far, 500; r = sc.render; r.engine = 'CYCLES'; cy = sc.cycles; cy.device, cy.samples, cy.use_adaptive_sampling, cy.adaptive_threshold = 'CPU', spp, True, .015; cy.use_denoising, cy.denoiser = True, 'OPENIMAGEDENOISE'; r.use_persistent_data = True
    cy.max_bounces, cy.diffuse_bounces, cy.glossy_bounces, cy.transmission_bounces, cy.transparent_max_bounces = (12, 3, 5, 10, 16) if g['GLASS'] else (6, 3, 4, 2, 10); cy.caustics_reflective = cy.caustics_refractive = False; cy.sample_clamp_indirect = 6; sc.view_settings.view_transform, sc.view_settings.exposure = 'Khronos PBR Neutral', g['EXP']; im = r.image_settings; im.file_format, im.color_depth = 'PNG', '8'; r.use_border = r.use_crop_to_border = True; os.makedirs(out, exist_ok=True)
    if K.get('glow'):
        sc.use_nodes = True; N_, L_ = sc.node_tree.nodes, sc.node_tree.links; N_.clear(); a, b, c = N_.new('CompositorNodeRLayers'), N_.new('CompositorNodeGlare'), N_.new('CompositorNodeComposite'); b.glare_type, b.quality = 'BLOOM', 'HIGH'
        for k, v in (('Threshold', 1.), ('Strength', K['glow']), ('Size', .5)):
            if k in b.inputs: b.inputs[k].default_value = v
        L_.new(a.outputs[0], b.inputs[0]); L_.new(b.outputs[0], c.inputs[0])
    lights = [(o, o.matrix_world.copy()) for o in col.objects if o.type == 'LIGHT']; spin_ = [n for n in sc.world.node_tree.nodes if n.bl_idname == 'ShaderNodeVectorRotate'] if sc.world and sc.world.use_nodes else []
    things = [o for o in col.objects if o.type in ('MESH', 'CURVE', 'FONT')]; who = lambda o: o.name.split('|')[0] if '|' in o.name else ''; seen = {o.name: (o.visible_camera, o.visible_shadow, o.visible_diffuse, o.visible_glossy) for o in things}; fits = lambda p, P: any(fnmatch(p, q) for q in P); moving = [q for L in layers.values() if not L.get('also') for q in L['parts']]
    named = lambda o: bool(who(o)) and (fits(who(o), moving) or fits(who(o), tuple(turn)) or who(o).startswith('figure') and bool(fig)); dead = lambda o: bool(who(o)) and fits(who(o), live) and not fits(who(o), moving); J = dict(name=name, look=look, px=px, pics={}, turn=turn, at=fig and fig['at'], away=[])

    def shot(file, show, n, clear=True, wide=1., lamp_=0., ghost=None, lean=True, raw=False, hole=(), box=None, stay=()):
        """show(o): the camera sees it. All other parts stay in the mirrors, but throw no shadow on it (an own shadow would turn with the hand). ghost(o): not seen, but its shadow is"""
        if ONLY and not any(fnmatch(file, q) for q in ONLY): return
        pose(n)
        for o in things:
            a = show(o); q = ghost and ghost(o); v = seen[o.name]; o.hide_render = o.hide_render or dead(o) or (named(o) and not a and not q and not fits(who(o), hole) and not (bool(who(o)) and fits(who(o), stay))); o.is_holdout = fits(who(o), hole); o.visible_camera = v[0] and (a or o.is_holdout); o.visible_shadow = v[1]; o.visible_diffuse, o.visible_glossy = (v[2], v[3]) if not q else (False, False)
        bpy.context.view_layer.update(); w = n.w; s = far * math.tan(math.radians(g['LEAN'] * w)) if lean else 0.; cam.data.sensor_width = 4.8 * wide; cam.matrix_world = Matrix.Translation((s, 0, far)); cam.data.shift_x = -s / (4.8 * wide); a = g['SWING'] * w + lamp_
        for o in things:                                                             # what a hand sees in its mirror goes round with the lamp
            if stay and who(o) and fits(who(o), stay): o.matrix_world = Matrix.Rotation(math.radians(-lamp_), 4, 'Z') @ o.matrix_world
        for o, M in lights: o.matrix_world = Matrix.Rotation(math.radians(-a), 4, 'Z') @ M
        for k in spin_: k.inputs['Angle'].default_value = math.radians(a)
        r.resolution_x = r.resolution_y = round(px * wide / 2) * 2; h = 240 * wide; b = [-h, -h, h, h]
        if wide == 1. and clear and not raw:                                          # only the piece where something is
            bpy.context.view_layer.update(); P = [world_to_camera_view(sc, cam, o.matrix_world @ Vector(c)) * 480 - Vector((240, 240, 0)) for o in things if show(o) and not o.hide_render for c in o.bound_box]; b = [max(-240, math.floor(min(v.x for v in P) - 4)), max(-240, math.floor(min(v.y for v in P) - 4)), min(240, math.ceil(max(v.x for v in P) + 4)), min(240, math.ceil(max(v.y for v in P) + 4))]      # as the camera sees it: deep things stand elsewhere
        if box: b = list(box)                                                        # a layer may name its own piece: box=(x0, y0, x1, y1)
        sc.use_nodes = bool(K.get('glow')) and not clear                              # APART glow=.3: the soft light round bright things, only on pictures without holes
        r.film_transparent = clear; im.color_mode = 'RGBA' if clear else 'RGB'; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = [(v + h) / (2 * h) for v in (b[0], b[2], b[1], b[3])]; r.filepath = os.path.abspath(os.path.join(out, file + '.png')); bpy.ops.render.render(write_still=True); J['pics'][file] = dict(box=b, clear=clear, w=w); print(f'## {file} {b} {time.time() - t0:.0f}s', flush=True)
        for o in things: o.hide_render = o.is_holdout = False

    ground = lambda o: not named(o) and not dead(o); B = {**dict(clear=False, w=(0,), t=36.), **K.get('base', {})}
    for w in B['w']: shot(f'base{ {0: 0, -1: 1, 1: 2}.get(w, w)}', ground, At12(B['t'], w), B['clear'], lean=B.get('lean', True), raw=True, hole=B.get('behind', ()))
    for p, L in layers.items():
        mine = lambda o, L=L: fits(who(o), L['parts'])
        for w in L.get('w', (0,)): shot(p + {0: '', -1: '1', 1: '2'}.get(w, str(w)), mine, At12(L.get('t', 36.), w), L.get('clear', True), L.get('wide', 1.), hole=L.get('behind', ()), lean=L.get('lean', True), ghost=(lambda o, L=L: fits(who(o), L['cast'])) if L.get('cast') else None, box=L.get('box'))
        if L.get('shade'): shot(f'{p}.on', ground, At12(L.get('t', 36.), 0), False, ghost=mine, raw=True); J['away'].append(p)
    for p, n in turn.items():
        for k in range(n): shot(f'{p}{k}' if n > 1 else p, lambda o, p=p: who(o) == p, At12(), lamp_=-360. / n * k, stay=K.get('mirror', ()))
    if fig:
        for d in range(10): mine = lambda o, d=d: who(o) == f'figure{d}'; shot(f'figure{d}', mine, At12()); shot(f'figure{d}.on', ground, At12(), False, ghost=mine, raw=True)
        J['away'] += [f'figure{d}' for d in range(10)]
    if J['away'] and B['clear']: shot('ground', ground, At12(), False, raw=True)          # the ground without the shadows, on black, to take them out
    json.dump(J, open(os.path.join(out, f'parts{"-" + ONLY[0].replace("*", "_") if ONLY else ""}.json'), 'w'))


main()
