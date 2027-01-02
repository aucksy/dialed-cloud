"""KINTSUGI: a white plate that broke and was mended with gold. Each piece carries one fact in blue brush figures. A light runs through the gold seams from the place where it broke; the wrist lets it flow like water."""
LEAN, SWING, GLOW, EXP = 5., 46., .25, .25

KIT = 'At12' in globals()          # info_parts.py takes this face apart for the watch
APART = dict(base=dict(w=(0, -1, 1), lean=False), turn=dict(hour=8, minute=8, second=4), layers=dict(cap=dict(parts=('cap',), shade=True), lit=dict(parts=('plate',), also=True, t=999)))      # lit = the plate with all its seams alight: minus the plate = the light alone


def build():
    z = np.load(os.path.join(prep, 'z.npy')); n = len(z); v = (np.arange(n) + .5) * 480 / n - 240; X, Y = np.meshgrid(v, -v); keep = np.hypot(X, Y) < 236.5; i, j = np.meshgrid(np.arange(n - 1), np.arange(n - 1), indexing='ij'); ok = keep[:-1, :-1] & keep[1:, :-1] & keep[:-1, 1:] & keep[1:, 1:]; F = np.stack([i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1], -1)[ok]; use = np.zeros(n * n, bool); use[F.ravel()] = True; new = np.cumsum(use) - 1; V = np.stack([X, Y, z], -1).reshape(-1, 3)[use]
    m = mat('plate', '#ffffff', .30, 0., Coat_Weight=1., Coat_Roughness=.035, Coat_IOR=1.55); p = psh(m); a = picture(m, 'glaze.png' if not KIT else 'glaze_kit.png'); vec = a.inputs[0].links[0].from_socket
    def tex(f): t = node(m, 'TexImage', extension='EXTEND', interpolation='Linear'); t.image = bpy.data.images.load(os.path.abspath(os.path.join(prep, f)), check_existing=True); t.image.colorspace_settings.name = 'Non-Color'; link(m, vec, t.inputs[0]); return t.outputs[0]
    g, w = tex('gold.png'), tex('way.png'); x = node(m, 'Mix', data_type='RGBA'); x.inputs[7].default_value = (1., .70, .30, 1); link(m, g, x.inputs[0]); link(m, a.outputs[0], x.inputs[6]); link(m, x.outputs[2], p.inputs['Base Color']); link(m, g, p.inputs['Metallic'])
    r = node(m, 'MapRange'); r.inputs[3].default_value, r.inputs[4].default_value = .30, .24; link(m, g, r.inputs[0]); link(m, r.outputs[0], p.inputs['Roughness']); c = node(m, 'MapRange'); c.inputs[3].default_value, c.inputs[4].default_value = 1., 0.; link(m, g, c.inputs[0]); link(m, c.outputs[0], p.inputs['Coat Weight'])
    global AT, POW, ALL                                                              # the light in the seams: where it is, how strong, and how strong everywhere
    def pulse(): at_, b, q, e = node(m, 'Value'), node(m, 'Math', operation='SUBTRACT'), node(m, 'Math', operation='MULTIPLY'), node(m, 'Math', operation='POWER'); s = node(m, 'Math', operation='MULTIPLY'); s.inputs[1].default_value = 13.; link(m, w, b.inputs[0]); link(m, at_.outputs[0], b.inputs[1]); link(m, b.outputs[0], s.inputs[0]); link(m, s.outputs[0], q.inputs[0]); link(m, s.outputs[0], q.inputs[1]); e.inputs[0].default_value = .3679; link(m, q.outputs[0], e.inputs[1]); k = node(m, 'Math', operation='MULTIPLY'); link(m, e.outputs[0], k.inputs[0]); return at_, k
    A, B = pulse(), pulse(); AT, POW = (A[0], B[0]), (A[1], B[1]); s, s2, s3 = node(m, 'Math', operation='ADD'), node(m, 'Math', operation='ADD'), node(m, 'Math', operation='MULTIPLY'); link(m, A[1].outputs[0], s.inputs[0]); link(m, B[1].outputs[0], s.inputs[1]); link(m, s.outputs[0], s2.inputs[0]); ALL = s2; link(m, s2.outputs[0], s3.inputs[0]); link(m, g, s3.inputs[1]); link(m, s3.outputs[0], p.inputs['Emission Strength']); p.inputs['Emission Color'].default_value = (1., .46, .05, 1.); part('plate'); mesh('plate', V, new[F], m, 0); part('')
    gold = metal('gold', (1., .74, .38), .17); lathe('edge', [(236, 2), (237, 5), (239, 5.5), (240.5, 4), (241, -8), (236, -8)], gold, 360)
    blue = metal('blue', ((.035, .10, .40), (1., .78, .42), (.03, .22, .24), (.42, .05, .12))[look], .16); part('hour'); hand('h', 0, 108, 8.6, 20, blue, 24, 5.); part('minute'); hand('m', 0, 172, 6.6, 27, blue, 28, 4.4); part('second'); tube('s', [(0, -44, 34), (0, 186, 34)], [1.5, .55], gold, 12); lathe('w', [(0, 36.2), (3.6, 35.6), (5.6, 34), (5.6, 32.6)], gold, 48, 30, (0, -44)); part('cap' if KIT else ''); lathe('cap', [(0, 40), (4, 39.6), (7.4, 37.6), (8.2, 35), (8.2, 16)], gold, 96)
    studio(.95, 14, (1, .965, .92), 44)


def pose(n):
    if KIT:
        for p in POW: p.inputs[1].default_value = 0.
        ALL.inputs[1].default_value = .95 if n.t > 900 else 0.; return
    move('hour', a=n.hour); move('minute', a=n.minute); move('second', a=n.second)
    q = n.t % 2 / 2 if n.i is not None else .42; AT[0].outputs[0].default_value = 1.25 * q - .1; POW[0].inputs[1].default_value = 1.15; AT[1].outputs[0].default_value = .5 + .55 * n.w; POW[1].inputs[1].default_value = 1.9 * min(1, abs(n.w) * 4)
    ALL.inputs[1].default_value = .95 * math.exp(-((n.new - .35) / .4) ** 2) if n.i is not None else 0.
