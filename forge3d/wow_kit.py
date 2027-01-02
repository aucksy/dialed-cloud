# wow_kit.py: a "never seen" face taken apart, for a real watch face. wow.py runs it when KIT=1. `out` is a folder. The boxes have y going UP, as in hero_kit.py.
import json

LAMPS = [dict(out=f'base{n}', lamp=d) for n, d in enumerate((0, -20, 20))]
turned = lambda p, n=8: [dict(out=f'{p}-{k}', show=[p], lamp=-360 / n * k, clear=True) for k in range(n)]      # the part stays at 12, the lamp goes round it
alone = lambda *p: [dict(out=q, show=[q], clear=True) for q in p]
glow = lambda p, more=24: [dict(out=p, show=[p], more=more, box=p), dict(out=p + '-under', show=[], more=more, box=p)]      # with and without: the difference is the part and its light
SHOTS = dict(chateau=turned('hour') + turned('minute') + alone('cap') + LAMPS[:1],
             inlay=LAMPS + turned('hour') + turned('minute') + turned('second', 4) + alone('cap'),
             lens=LAMPS + alone('mins', 'hours'),
             radio=LAMPS + glow('hour') + glow('minute') + glow('second', 8),
             shell=LAMPS + alone('pearl') + [dict(out=f'room{h}', room=h) for h in range(1, 13)],
             knot=[dict(s, ghost=['knot']) for s in LAMPS] + [dict(out=f'knot-{n}', show=['knot'], lamp=d, clear=True) for n, d in enumerate((0, -20, 20))] + alone('bead'),      # ghost: it throws its shadow, but it is not in the picture
             tesla=LAMPS + [s for q in range(4) for p in ('hour', 'minute') for s in glow(f'{p}{q}', 44)],
             velo=LAMPS + turned('riders', 12),
             prism=LAMPS + glow('hour', 90) + glow('minute', 90) + alone('cap'),
             lock=[dict(out=f'base{n}', lamp=d, keep=['plate']) for n, d in enumerate((0, -20, 20))] + [dict(out=f'plate{n}', show=['plate'], lamp=d, clear=True) for n, d in enumerate((0, -20, 20))],
             astro=[dict(s, keep=['sun']) for s in LAMPS] + turned('hour') + turned('minute') + turned('second'),
             aloft=[dict(out='land', wide=1.15)] + alone(*[f'b{q}' for q in range(6)]),
             pond=[dict(s, keep=['calm']) for s in LAMPS] + [dict(out='duck', show=['duck'])] + [dict(out='lotus' + e, show=s, keep=['calm'], more=14, box='lotus') for e, s in (('', ['lotus']), ('-under', []))])

# the faces whose time stands in figures (figkit): SHEET=none draws the bare dial and the small things that move, 0 .. 4 two figures each, sea the water
FIG = dict(pins=LAMPS, ferro=LAMPS, caravan=LAMPS + [dict(out=f'camels-{k}{e}', show=s, lamp=-22.5 * k, more=34, box='camels') for k in range(16) for e, s in (('', ['camels']), ('-under', []))],
           beach=LAMPS + glow('crab', 20), party=LAMPS + alone('band0', 'band1') + [dict(out='conf', show=['conf'], clear=True)], quill=LAMPS + alone(*[f'flower{q}' for q in range(6)]), melt=LAMPS + glow('drop', 14))
SHOTS.update(globals().get('MYSHOTS') or {})      # a scene may bring its own list, and each(shot) = what it does before a picture
if SHEET: SHOTS[name] = FIG[name] if SHEET == 'none' else [dict(out='sea' if SHEET == 'sea' else 'fig' + SHEET)]


def kit():
    os.makedirs(out, exist_ok=True); bpy.context.view_layer.update(); things = [o for o in col.objects if o.type in ('MESH', 'FONT', 'CURVE')]; who = lambda o: o.name.split('|')[0] if '|' in o.name else ''; lights = [(o, o.matrix_world.copy()) for o in col.objects if o.type == 'LIGHT']; spin = [n for n in sc.world.node_tree.nodes if n.bl_idname == 'ShaderNodeVectorRotate']; glare = bool(GLOW); boxes = {}
    r.film_transparent = False; r.use_border = r.use_crop_to_border = True; r.resolution_x = r.resolution_y = px; k = px // 480
    def box(p, more=3):
        P = [o.matrix_world @ Vector(c) for o in things if who(o) == p for c in o.bound_box]; near = [LENS[0] / (LENS[0] + .2 - v.z) if LENS else 1 for v in P]; x, y = [v.x / U * k_ for v, k_ in zip(P, near)], [v.y / U * k_ for v, k_ in zip(P, near)]; b = [math.floor(min(x) - more), math.floor(min(y) - more), math.ceil(max(x) + more), math.ceil(max(y) + more)]; return [max(-240, b[0]), max(-240, b[1]), min(240, b[2]), min(240, b[3])]
    for s in SHOTS[name]:
        show, keep, clear, ghost = s.get('show', []), s.get('keep', []), s.get('clear', False), s.get('ghost', []); b = [-240, -240, 240, 240]; q = s.get('box') or (show[0] if clear and show else None)
        if q: b = boxes[q] = box(q, s.get('more', 3))
        for o in things: p = who(o); o.hide_render = bool(p) and p not in show and p not in keep and p not in ghost; o.visible_camera = (not clear or p in show) and p not in ghost
        for o, M in lights: o.matrix_world = Matrix.Rotation(math.radians(-s.get('lamp', 0)), 4, 'Z') @ M
        for n in spin: n.inputs['Angle'].default_value = math.radians(s.get('lamp', 0))
        if globals().get('each'): each(s)
        if name == 'shell':
            C, M_, Z = load('cell.npy'), load('mask.npy'), load('z.npy'); f = [o for o in things if o.name.startswith('shell')][0]; a = SLOT(s['room'] - 13 if 'room' in s else None); f.data.polygons.foreach_set('material_index', a); f.data.update()
        if name == 'prism' and s.get('box'):
            i = [n for n in bpy.data.materials['dial'].node_tree.nodes if n.bl_idname == 'ShaderNodeTexImage'][0]; f = os.path.join(prep, 'rainbow.png'); i.image = bpy.data.images.load(os.path.abspath(f if not show else f.replace('.png', f'-{show[0]}.png'))) if show else i.image; dark = not show; e = psh(bpy.data.materials['dial']).inputs['Emission Strength']; e.default_value = 0 if dark else 1.15
            for o in things: o.hide_render = o.hide_render or (not who(o) and o.name.startswith('g'))      # no hour marks in the picture of a hand
        w_ = s.get('wide', 1); cam.data.sensor_width = 4.8 * w_; r.resolution_x = r.resolution_y = round(px * w_)      # wide = more than the dial, for a floor that moves
        r.film_transparent = clear; im.color_mode = 'RGBA' if clear else 'RGB'; sc.use_nodes = glare and not clear; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = (b[0] + 240) / 480, (b[2] + 240) / 480, (b[1] + 240) / 480, (b[3] + 240) / 480; r.filepath = os.path.abspath(os.path.join(out, s['out'] + '.png')); bpy.ops.render.render(write_still=True); print(f"## {s['out']} {b} {time.time() - t0:.0f}s", flush=True)
    if name == 'inlay': import shutil; [shutil.copy(os.path.join(prep, q), out) for q in ('inlay-gold.png', 'inlay-map.png')]      # the gold lines and the stones, to draw light on them
    if SHEET in ('', 'none'): json.dump(dict(name=name, look=look, boxes=boxes, spots={k_: list(v) for k_, v in SPOT.items()}), open(os.path.join(out, 'kit.json'), 'w'))
