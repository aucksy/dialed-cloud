"""LIBRARY: a round white book shelf in the morning. Four large cloth volumes are the time, stamped in gold; the titles of the other books are the facts; a cat sleeps on the top shelf and its tail moves. When the wrist turns, the loose books lean to the other side."""
PARTS = 'APART' in globals()                                                          # taken apart for the watch (info_parts.py)
LEAN, SWING, GLOW, EXP = 10., 28., .1, .4
CASE, VOL, INK, BOOKS = [('#efe8da', '#173f38', (1., .80, .46), ('#a5322c', '#1f3d63', '#d79a35', '#5f8a74', '#e3d6bd', '#c9694a', '#6d4660', '#29524a')), ('#5a3a26', '#7a1f2a', (1., .80, .46), ('#23404a', '#d9c7a4', '#8a5a2c', '#37584a', '#b9853f', '#4a2a38', '#ded3bd', '#6b2f22')), ('#1c2f3a', '#e8dfcc', (.16, .20, .24), ('#e58f6d', '#f0c46a', '#8fb5a6', '#d6dfe2', '#c96f7c', '#6d8fae', '#efe6d4', '#b9c77f')), ('#1a1a1c', '#1b1b1e', (.92, .74, .44), ('#26262b', '#3a2a22', '#20302c', '#2c2434', '#322a20', '#1e2a36', '#3a3430', '#2a2020'))][look]
LOOSE = [('a', -141, -5, 90, [(26, 66, 1), (31, 84, 6), (24, 100, 2), (27, 92, 5)]), ('b', -122, -86, -186, [(13, 78, 3), (14, 84, 4)]), ('c', 86, 122, -186, [(15, 82, 5), (12, 76, 1)])]      # part, from, to, floor, books (wide, high, colour)



def cut(d, x, y):
    """the gold print of one figure, alone"""
    m = cloth(f'gold{d}', VOL, 'foilp.png'); i = picture(m, f'cut{d}.png'); i.image.colorspace_settings.name = 'Non-Color'; p = psh(m); p.inputs['Base Color'].default_value = (*INK, 1); [m.node_tree.links.remove(l) for l in list(m.node_tree.links) if l.to_node == p and l.to_socket.name in ('Base Color', 'Roughness', 'Metallic')]; p.inputs['Roughness'].default_value, p.inputs['Metallic'].default_value = .34, .55 if sum(INK) > 1 else 0.; link(m, i.outputs[0], p.inputs['Alpha']); book(x - 30.1, x + 30.1, -62, 71, -3.9, m, bulge=4.5)


APART = dict(live=('t3new',), base=dict(w=(0, -1, 1), lean=False), figures=dict(make=cut, at=[(-30.5, 0)]), layers=dict(book=dict(parts=('t3old',), also=True), gap=dict(parts=('*',), also=True, clear=False, t=39.), cat=dict(parts=('cat',), also=True), tail=dict(parts=('tail',), shade=True), tip=dict(parts=('tip',), shade=True),
             **{f'{p}{i}': dict(parts=(f'{p}{i}',)) for p, *_, B in LOOSE for i in range(len(B))}, left=dict(parts=('[abc][0-9]',), shade=True, t=37.), right=dict(parts=('[abc][0-9]',), shade=True, t=38.)))      # info_parts.py: t = 37, 38: the loose books lean to the left, to the right


def cloth(n, color, foil=None, print_=INK):
    """book cloth with fine threads; where the picture `foil` is white the cloth is stamped with metal"""
    m = mat(n, color, .72, 0., Sheen_Weight=.25); p = psh(m); c, q, t, b = node(m, 'TexCoord'), node(m, 'Mapping'), node(m, 'TexNoise'), node(m, 'Bump'); q.inputs['Scale'].default_value = (70, 26, 26); t.inputs['Scale'].default_value = 1.; link(m, c.outputs['Object'], q.inputs[0]); link(m, q.outputs[0], t.inputs['Vector']); b.inputs['Distance'].default_value, b.inputs['Strength'].default_value = .006, .5; link(m, t.outputs[0], b.inputs['Height']); link(m, b.outputs[0], p.inputs['Normal'])
    if foil:
        i = picture(m, foil); i.image.colorspace_settings.name = 'Non-Color'
        for l in list(m.node_tree.links):
            if l.to_node == p and l.to_socket.name == 'Base Color': m.node_tree.links.remove(l)
        x, r = node(m, 'Mix', data_type='RGBA'), node(m, 'MapRange'); x.inputs[6].default_value, x.inputs[7].default_value = hexc(color), (*print_, 1); link(m, i.outputs[0], x.inputs[0]); link(m, x.outputs[2], p.inputs['Base Color']); r.inputs[3].default_value, r.inputs[4].default_value = .72, .34; link(m, i.outputs[0], r.inputs[0]); link(m, r.outputs[0], p.inputs['Roughness']); k = node(m, 'Math', operation='MULTIPLY'); k.inputs[1].default_value = .55 if print_ is INK and sum(print_) > 1 else 0.; link(m, i.outputs[0], k.inputs[0]); link(m, k.outputs[0], p.inputs['Metallic'])
    return m


def book(x0, x1, y0, y1, z, m, lying=False, deep=52, bulge=3.6):
    """one book seen from its spine: a round back, a groove at both sides, soft ends"""
    w, h = (y1 - y0, x1 - x0) if lying else (x1 - x0, y1 - y0); u = np.linspace(-1, 1, 41); g = np.abs(np.abs(u) * w / 2 - (w / 2 - 4.2)); Z = z + bulge * (np.sqrt(np.clip(1.12 - u * u, 0, 1)) - .35) / .7 - 1.5 * np.exp(-(g / 1.5) ** 2); prof = np.column_stack([u * w / 2, Z]); prof = np.vstack([[-w / 2, z - deep], [-w / 2, z - 3], prof[1:-1], [w / 2, z - 3], [w / 2, z - deep]]); V = []
    for t, d in ((-h / 2, 2.4), (-h / 2 + .5, .9), (-h / 2 + 1.6, 0), (h / 2 - 1.6, 0), (h / 2 - .5, .9), (h / 2, 2.4)): q = prof.copy(); q[:, 1] -= d; q[:, 0] *= 1 - d / w * .5; V.append(np.column_stack([q[:, 0], np.full(len(q), t), q[:, 1]]))
    V.insert(0, V[0] * (1, 1, 0) + (0, 0, z - deep)); V.append(V[-1] * (1, 1, 0) + (0, 0, z - deep)); V = np.array(V); r, k = V.shape[:2]; V = V.reshape(-1, 3); V = V[:, [1, 0, 2]] * (1, -1, 1) if lying else V; V = V + ((x0 + x1) / 2, (y0 + y1) / 2, 0); i, j = np.meshgrid(np.arange(r - 1), np.arange(k - 1), indexing='ij'); return mesh('book', V, np.stack([i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j], -1).reshape(-1, 4), m, 50)


def build():
    case = matte('case', CASE, .42); grain(case, 40, .05); back = matte('back', CASE, .7); brass = brushed('brass', GOLD, .24, True); ch = lambda y, r=226: math.sqrt(r * r - y * y)
    plate('back', [disc(236)], -70, 4, back, .2); lathe('ring', [(224, -68), (224, 6), (225.5, 8.5), (237.5, 8.5), (240, 6.5), (241, 0), (241, -68)], case, 360)
    for y0, y1 in ((78, 87), (-71, -62), (-195, -186)): h = min(ch(y0), ch(y1)); plate('shelf', [rr(2 * h, y1 - y0, 1.4, 0, (y0 + y1) / 2)], -67, 71, case, 1.2)
    part(''); f0, f1 = ('foilp.png',) * 2 if PARTS else ('foil0.png', 'foil1.png'); vol = cloth('vol', VOL, f0); vnew = cloth('vnew', VOL, f1)
    for i in range(4):
        for v in ('old', 'new') if i == 3 else ('old',): part(f't{i}{v}'); book(-121.6 + 61 * i, -61.4 + 61 * i, -62, 71, -4, vnew if v == 'new' else vol, bulge=4.5)
    part('stack'); ink = lambda c: (1., .97, .90) if sum(hexc(BOOKS[c])[:3]) < 1.5 else (.10, .13, .14)
    for i, (c, a, b) in enumerate(((0, -213, -128), (4, -210, -131), (7, -214, -127), (1, -209, -130))): y = 62 - 31 * i; book(a, b, y - 30.6, y, -6 + (i % 2) * 2, cloth(f's{i}', BOOKS[c], f0, ink(c)), True)
    for i, (c, a, b) in enumerate(((2, -74, 74), (5, -81, 81), (3, -89, 89))): y = -83 - 34.4 * i; book(a, b, y - 34, y, -5 + (i % 2) * 2, cloth(f'l{i}', BOOKS[c], f0, ink(c)), True)
    for p, a, b, y, B in LOOSE:
        for i, (w, h, c) in enumerate(B): part(f'{p}{i}'); book(0, w, y, y + h, -8, cloth(f'{p}{i}', BOOKS[c]), bulge=3); band = metal('band', GOLD, .3); [plate('band', [rr(w - 7, q, .3, w / 2, y + t)], -8, 3.7, band, .1) for t, q in ((h - 12, 2), (h - 16, .9), (14, 2), (18, .9))]
    # the small painting of the weather in a brass frame
    part('frame'); m = mat('view', '#ffffff', .5); picture(m, 'viewp.png' if PARTS else 'view.png', 72, 92, 176, -11); plate('view', [rr(72, 92, .5, 176, -11)], -22, 2, m, .2); X = 176; plate('frame', [rr(83, 103, 3, X, -11), rr(70, 90, 1, X, -11)], -22, 8, brushed('fr', GOLD, .22, False, .15), 2.4)
    # the cat
    part('cat'); fur = mat('fur', '#1d1c20', .46, 0., Sheen_Weight=.9); B = bpy.data.metaballs.new('cat'); B.resolution = B.render_resolution = .035; B.threshold = .3; o = bpy.data.objects.new('cat|body', B); B.materials.append(fur); col.objects.link(o)
    for x, y, z, r, s in ((86, 108, -24, 30, (1.5, .86, .9)), (112, 107, -22, 26, (1., .9, .9)), (56, 107, -18, 22, (1., .85, .9)), (32, 105, -12, 21, (1.08, .92, 1.)), (44, 94, -6, 11, (1.7, .6, .8)), (106, 94, -8, 12, (1.7, .6, .8))): e = B.elements.new(type='ELLIPSOID'); e.co = (x * U, y * U, z * U); e.radius = r * U * 1.35; e.size_x, e.size_y, e.size_z = s
    if PARTS:                                                                             # info_parts.py hides and shows only real bodies
        bpy.context.view_layer.update(); M = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); M.materials.clear(); M.materials.append(fur); col.objects.link(bpy.data.objects.new('cat|mesh', M)); bpy.data.objects.remove(o)
    for x, a in ((21, -16), (41, 14)): plate('ear', [shift([(-6.5, 0), (6.5, 0), (1, 14), (-1, 14)], x, 118, a)], -14, 5, fur, 2.2)
    lid = matte('lid', '#8d857a', .6)
    for x in (24.5, 39): tube('eye', [(x + 4.2 * math.cos(t), 105.5 + 2.4 * math.sin(t), 6.5) for t in np.linspace(math.pi, 2 * math.pi, 9)], .65, lid, 8)
    q = lambda t: (127 + 5 * math.sin(t * 3.2), 101 - 62 * t, 4 + 9 * ease(t * 3)); part('tail'); tube('tail', [(120, 101, -18), (124, 102, -6)] + [q(t) for t in np.linspace(0, .68 if PARTS else .6, 14)], 5.6, fur, 16); part('tip'); T = np.linspace(.55, 1.15, 14); tube('tip', [q(t) for t in T], 5.6 * np.sqrt(np.clip(1 - np.linspace(0, .97, 14) ** 6, .02, 1)), fur, 16); ball('joint', q(.6), 5.6, fur)
    global TIP; TIP = q(.6); studio(.85, 15, (1, .945, .86), 45)


def apart(n):
    """for the watch: the loose books stand upright, each alone; the tail hangs straight"""
    s = {37: -1., 38: 1.}.get(int(n.t), 0.)
    for p, a, b, y, B in LOOSE:
        for i, (w, h, c) in enumerate(B):
            W = [q[0] for q in B]; A = {'a': 14., 'b': 7., 'c': 7.}[p]; g = math.radians(A * s); c_ = math.cos(g); left = a + max(0, -math.sin(g)) * B[0][1] + sum(W[:i]) / c_; right = b - max(0, math.sin(g)) * B[-1][1] - sum(W[i + 1:]) / c_ - w * c_; move(f'{p}{i}', a=math.degrees(g), about=(w if s > 0 else 0, y), x=mix(left, right, (s + 1) / 2) + (w * c_ - w if s > 0 else 0))
    move('tail'); move('tip'); move('cat'); move('t3old', show=int(n.t) != 39)      # t = 39: the last volume is out


def pose(n):
    if PARTS: return apart(n)
    for p, a, b, y, B in LOOSE:
        W = [w for w, h, c in B]; A = {'a': 14., 'b': 7., 'c': 7.}[p]
        for i, (w, h, c) in enumerate(B):
            s = late(n, .06 + .05 * i) if n.i is not None else n.w; s = -.9 + 1.9 * ease((s + .35) / .9) if n.i is not None or n.w else -.9; s += .05 * spring(n.f, 2, 3) * (n.i is not None); g = math.radians(A * s); c_ = math.cos(g); H = B[-1][1] if s > 0 else B[0][1]; k = (s + 1) / 2; left = a + max(0, -math.sin(g)) * H + sum(W[:i]) / c_; right = b - max(0, math.sin(g)) * H - sum(W[i + 1:]) / c_ - w * c_; x = mix(left, right, k)
            move(f'{p}{i}', a=math.degrees(g), about=(w if s > 0 else 0, y), x=x + (w * c_ - w if s > 0 else 0))
    u = 5 * math.sin(math.pi * n.t) if n.i is None else 7 * math.sin(math.pi * n.t) * ease((n.f if n.tick % 2 else 1 - n.f) + .4) - 9 * late(n, .2); v = 13 * math.sin(math.pi * n.t - .9) - 7 * (late(n, .35) if n.i is not None else n.w)
    c = (124, 101); move('tail', a=u, about=c); r = math.radians(-u); dx, dy = TIP[0] - c[0], TIP[1] - c[1]; move('tip', a=u + v, about=TIP, x=dx * math.cos(r) - dy * math.sin(r) - dx, y=dx * math.sin(r) + dy * math.cos(r) - dy)
    move('cat', k=(1, 1 + .012 * math.sin(math.pi * n.t * .8), 1), about=(0, 87))
    e = ease((n.new + .5) / .3); go_ = ease((n.new + .25) / .4); move('t3old', z=85 * e, y=-40 * go_, x=330 * go_ ** 1.5, a=18 * go_, about=(91, 0), show=go_ < 1); i_ = ease((n.new + .1) / .4); d = ease((n.new - .2) / .25); move('t3new', z=85 * (1 - d), y=330 * (1 - i_) ** 1.5, a=-12 * (1 - i_), about=(91, 0), show=i_ > 0)
