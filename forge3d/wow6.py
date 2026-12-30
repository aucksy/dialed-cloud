# wow6.py: the sixth set. wow.py reads this file.


def ribbon(n, lines, z0, z1, w, m, close=True):
    """strips of paper that stand on their edge. lines: lists of points (x, y)"""
    V, F, k = [], [], 0
    for P in lines:
        P = np.asarray(P, float); c = len(P); T = np.roll(P, -1, 0) - np.roll(P, 1, 0) if close else np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9; N = np.stack([-T[:, 1], T[:, 0]], 1) * w / 2; g = np.random.default_rng(c); top = z1 + .5 * g.uniform(-1, 1)
        V += [np.c_[P + N, np.full(c, z0)], np.c_[P + N, np.full(c, top)], np.c_[P - N, np.full(c, top)], np.c_[P - N, np.full(c, z0)]]; i = np.arange(c if close else c - 1); j = (i + 1) % c; F += [np.stack([k + a * c + i, k + a * c + j, k + b * c + j, k + b * c + i], 1) for a, b in ((0, 1), (1, 2), (2, 3))]; k += 4 * c
    return mesh(n, np.concatenate(V), np.concatenate(F), m, 40)


def quill():
    D = load('quill.npz'); IN, OUT, bg = [(('#ffffff', '#0f2f5e', '#1b6fb8', '#25b0b5', '#f6b62c', '#f2702e'), ('#ef4b5f', '#f7b52b', '#ff8fa8', '#5a49c9', '#2fa56b'), '#fbf5ea'), (('#ffffff', '#6a0f3c', '#d11f5b', '#ff6a5a', '#ffb347', '#fff0b8'), ('#ff7a9a', '#ffc845', '#fff3ec', '#e0325c', '#3f9a7a'), '#ffe9e2'), (('#24365e', '#fff4dc', '#ffc94d', '#ff8a3c', '#f0466a', '#8a3fd0'), ('#ffd45a', '#ff6a4a', '#7fd6ff', '#ff8fc0', '#4fd1a0'), '#14213d'), (('#ffffff', '#0b3b2e', '#1a7a55', '#57b56a', '#c8dc6a', '#fff3b0'), ('#ffffff', '#f3c33c', '#d8efe0', '#ff9a7a', '#1f8a5c'), '#e4f0e2')][look]
    paper = lambda n, c: mat(n, c, .75, 0., Specular_IOR_Level=.25, Subsurface_Weight=.0, Sheen_Weight=.25); b = paper('back', bg); noise(b, 120, 3, dist=.0025, k=.5); lathe('back', [(0, 0), (262, 0)], b, sharp=0); N = int(D['n'])
    for q in range(6): L = [D[f's{i}'] for i in range(N) if int(D[f'c{i}']) == q]; q and ribbon('fig', L, 0, (0, 17, 15.5, 14, 12.5, 11)[q], 1.05, paper(f'in{q}', IN[q])); not q and ribbon('fig0', L, 0, 9, 1.0, paper('in0', IN[0]))
    for q in range(5):
        L = [(D[f's{i}'], int(D[f'o{i}'])) for i in range(N) if int(D[f'c{i}']) == 10 + q]
        for h in (1, 2): S = [p for p, o in L if o == h]; S and ribbon('deco', S, 0, 9 if h == 1 else 13, .95, paper(f'out{q}{h}', OUT[q]), False)
    lathe('ring', [(233.4, 0), (233.4, 12), (234.6, 12), (234.6, 0)], paper('ring', IN[1]), 400); sky('#dfe6f4', '#ffffff', .62); lamp(316, 40, (1.6, 1.6), 125, (1, .95, .87), see='both', dist=13); lamp(130, 60, (8, 8), .7, (.85, .92, 1), see='matt')


def foil(ch, size, m, seed=0, frames=46):
    """a figure of foil, blown up with air (cloth with pressure): folds come by themselves at the seams"""
    o = text(ch, 0, 0, 0, size, m, 'outfit_600', 3.2, 0., 5.); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); q = bpy.data.objects.new('foil', me); col.objects.link(q); r = q.modifiers.new('r', 'REMESH'); r.mode, r.voxel_size, r.use_smooth_shade = 'VOXEL', .021, True; bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(q.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(q); q = bpy.data.objects.new('foil', me); col.objects.link(q)
    c = q.modifiers.new('c', 'CLOTH'); s = c.settings; s.quality, s.mass, s.air_damping = 8, .25, 2.; s.tension_stiffness = s.compression_stiffness = 38; s.shear_stiffness, s.bending_stiffness = 22, .02; s.use_pressure, s.uniform_pressure_force, s.shrink_min = True, 13., -.10; s.effector_weights.gravity = 0.; c.collision_settings.use_collision = False; c.point_cache.frame_start, c.point_cache.frame_end = 1, frames; sc.gravity = (0, 0, 0)
    for f in range(1, frames + 1): sc.frame_set(f)
    me = bpy.data.meshes.new_from_object(q.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(q); q = bpy.data.objects.new('foil', me); col.objects.link(q); u = q.modifiers.new('s', 'SUBSURF'); u.levels = u.render_levels = 2; me.shade_smooth(); me.materials.clear(); me.materials.append(m); n = len(me.vertices); V = np.zeros(n * 3, np.float32); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3) / U; print('## foil', ch, n, V.min(0).round(), V.max(0).round(), flush=True); return q


def party():
    C, A, B, K = [((1., .70, .30), '#ff7fae', '#ff3f7d', ('#ffd34d', '#ffffff', '#39c6ff', '#ff5a3c')), ((.90, .92, .96), '#22408f', '#0b1440', ('#8fd0ff', '#ffffff', '#ffcf5a', '#c48cff')), ((1., .22, .50), '#ffc24a', '#ff8a2a', ('#ffffff', '#ff3f7d', '#7a4bff', '#20c5b0')), ((1., .70, .30), '#1c1c22', '#060608', ('#ffd34d', '#c79a3a', '#ffffff', '#8a8a92'))][look]
    m = mat('back', A, .45); c, s, r, mr = node(m, 'TexCoord'), node(m, 'SeparateXYZ'), node(m, 'ValToRGB'), node(m, 'MapRange'); link(m, c.outputs['Object'], s.inputs[0]); mr.inputs['From Min'].default_value, mr.inputs['From Max'].default_value = -2.4, 2.4; link(m, s.outputs[1], mr.inputs[0]); link(m, mr.outputs[0], r.inputs[0]); e = r.color_ramp.elements; e[0].color, e[1].color = hexc(B), hexc(A); link(m, r.outputs[0], psh(m).inputs['Base Color']); lathe('back', [(0, -58), (262, -58)], m)
    f = mat('foil', C, .085, 1., Coat_Weight=1., Coat_Roughness=.02); G = load('seed.npy'); lines = [('1', -50, 88, 4), ('0', 44, 84, -5), ('0', -50, -82, 5), ('8', 50, -86, -4)]
    for i, (ch, x, y, a) in enumerate(lines): o = foil(ch, 214, f, i); o.location = (x * U, y * U, (12 if i % 2 else 2) * U); o.rotation_euler = (math.radians(3), math.radians(-3 if i % 2 else 3), math.radians(a))
    cf = [mat(f'c{i}', c_, .25, .7) for i, c_ in enumerate(K)]
    for q in range(150):
        u = G[q]; a, r_ = u[0] * 360, 60 + 180 * u[1] ** .6; x, y, _ = at(a, r_); s_ = 2.2 + 2.6 * u[2]; R = Matrix.Rotation(u[3] * 6.28, 4, 'Z') @ Matrix.Rotation(1.1 * (u[4] - .5), 4, 'X') @ Matrix.Rotation(1.1 * (u[5] - .5), 4, 'Y')
        o = lathe('conf', [(0, 0), (s_, 0)], cf[q % 4], 20, 0) if q % 3 else mesh('conf', [(-s_ * 1.7, -s_ * .5, 0), (s_ * 1.7, -s_ * .5, 0), (s_ * 1.7, s_ * .5, 0), (-s_ * 1.7, s_ * .5, 0)], [(0, 1, 2, 3)], cf[q % 4], 0); o.matrix_world = Matrix.Translation((x * U, y * U, (-54 + 6 * u[4]) * U)) @ R
    sat = mat('satin', [(1., .86, .60), (.86, .90, 1.), (1., .95, .9), (1., .80, .45)][look], .22, .6)
    for i, (x, y) in enumerate(((-62, -146), (52, -150))): t = np.linspace(0, 1, 160); tube('band', [(x + (3 + 7 * v) * math.sin(15 * v + i), y - 86 * v, -20 - 20 * v + (3 + 7 * v) * math.cos(15 * v + i)) for v in t], .8, sat, 8)
    h = lambda q: hexc(q)[:3]; bands([(0, B), (.36, A), (.47, '#ffffff'), (.50, '#ffffff'), (.515, '#2a1020'), (.60, B), (.78, A), (1, '#ffffff')], .8); lamp(318, 46, (4.5, 4.5), 9.5, (1, .97, .93), see='matt'); lamp(130, 60, (8, 8), .9, see='matt'); lamp(320, 42, (3.2, 3.2), 9, see='shine'); lamp(345, 64, (6, .5), 15, see='shine'); lamp(96, 26, (1.4, 5), 8, h(K[2]), see='shine'); lamp(232, 26, (5, 1.4), 7, h(K[0]), see='shine'); lamp(40, 34, (2.4, .8), 9, see='shine'); lamp(180, 50, (4, .4), 7, see='shine')
