"""info_b3kit.py: small helpers of batch 3 (cupola, nightsky, worldtime, observatory). A face takes them with  exec(open(os.path.join(HERE, 'info_b3kit.py'), encoding='utf8').read(), globals())"""


def cap(s): return ord(s) if False else s


def roundpoly(P, r, n=7):
    """the outline P with round corners (r = one number, or one for each corner)"""
    out, k = [], len(P); R = r if isinstance(r, (list, tuple)) else [r] * k
    for i in range(k):
        a, b, c = [np.array(P[(i + j) % k][:2], float) for j in (-1, 0, 1)]; u, v = a - b, c - b; lu, lv = np.linalg.norm(u), np.linalg.norm(v); q = min(R[i], lu * .45, lv * .45)
        for t in np.linspace(0, 1, n): out.append(tuple((1 - t) ** 2 * (b + u / lu * q) + 2 * t * (1 - t) * b + t * t * (b + v / lv * q)))
    return out


def cell(a, half, r0, r1, gap, r=8., n=22):
    """a window between r0 and r1 round the angle a; `gap` = the even width of the bar between two neighbours"""
    q = lambda R: half - math.degrees(math.asin(gap / 2 / R)); A1, A0 = q(r1), q(r0); k = r / r1 * 57.3; k0 = r / r0 * 57.3
    out = [at(t, r1)[:2] for t in np.linspace(a - A1 + k, a + A1 - k, n)]; B = lambda p, c, s: [tuple((1 - t) ** 2 * np.array(p) + 2 * t * (1 - t) * np.array(c) + t * t * np.array(s)) for t in np.linspace(0, 1, 7)[1:-1]]
    c = [at(a + A1, r1)[:2], at(a + A0, r0)[:2], at(a - A0, r0)[:2], at(a - A1, r1)[:2]]; e = lambda p, s, d: tuple(np.array(p) + (np.array(s) - np.array(p)) * d / np.linalg.norm(np.array(s) - np.array(p)))
    p1, p2 = e(c[0], c[1], r), e(c[1], c[0], r); p3, p4 = at(a + A0 - k0, r0)[:2], at(a - A0 + k0, r0)[:2]; p5, p6 = e(c[2], c[3], r), e(c[3], c[2], r)
    return out + B(out[-1], c[0], p1) + [p1, p2] + B(p2, c[1], p3) + [at(t, r0)[:2] for t in np.linspace(a + A0 - k0, a - A0 + k0, n)] + B(p4, c[2], p5) + [p5, p6] + B(p6, c[3], out[0])


def beam(n, color='#ffffff', k=2.):
    """light that can fade to nothing: fade(m, 0 .. 1)"""
    m = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; t.nodes.remove(t.nodes['Principled BSDF']); a, b, x = node(m, 'BsdfTransparent'), node(m, 'Emission'), node(m, 'MixShader'); x.name = 'fade'; x.inputs[0].default_value = 1.; b.inputs[0].default_value = hexc(color); b.inputs[1].default_value = k; b.name = 'lit'
    link(m, a.outputs[0], x.inputs[1]); link(m, b.outputs[0], x.inputs[2]); link(m, x.outputs[0], next(q for q in t.nodes if q.bl_idname == 'ShaderNodeOutputMaterial').inputs[0]); return m


def fade(m, v): m.node_tree.nodes['fade'].inputs[0].default_value = min(1., max(0., v))


def image(m, f, w=None, h=None, uv=False, x=0., y=0., data=False):
    """a picture as a node: over a flat field w x h, or by the uv of the mesh"""
    i = node(m, 'TexImage', extension='CLIP' if not uv else 'EXTEND', interpolation='Cubic'); i.image = bpy.data.images.load(os.path.abspath(os.path.join(prep, f)), check_existing=True); c = node(m, 'TexCoord')
    if data: i.image.colorspace_settings.name = 'Non-Color'
    if uv: link(m, c.outputs['UV'], i.inputs[0])
    else: q = node(m, 'Mapping'); h = h or w; q.inputs['Scale'].default_value, q.inputs['Location'].default_value = (1 / (w * U), 1 / (h * U), 1), (.5 - x / w, .5 - y / h, 0); link(m, c.outputs['Object'], q.inputs[0]); link(m, q.outputs[0], i.inputs[0])
    return i


def decal(n, f, w, h=None, k=0., fade_=1., x=0., y=0.):
    """a picture with see-through parts: k = 0 painted, k > 0 it shines"""
    m = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; i = image(m, f, w, h, x=x, y=y); a, s, u = node(m, 'BsdfTransparent'), node(m, 'MixShader'), node(m, 'Math', operation='MULTIPLY'); u.name = 'fade'; u.inputs[0].default_value = fade_; link(m, i.outputs[1], u.inputs[1])
    if k: b = node(m, 'Emission'); b.inputs[1].default_value = k; link(m, i.outputs[0], b.inputs[0]); t.nodes.remove(t.nodes['Principled BSDF'])
    else: b = psh(m); link(m, i.outputs[0], b.inputs['Base Color'])
    link(m, u.outputs[0], s.inputs[0]); link(m, a.outputs[0], s.inputs[1]); link(m, b.outputs[0], s.inputs[2]); link(m, s.outputs[0], next(q for q in t.nodes if q.bl_idname == 'ShaderNodeOutputMaterial').inputs[0]); return m


def leaf(n, L, w, m, h=4., tail=0., z=0., root=3., wide=.42, inlay=None, seg=64):
    """a watch hand that points to 12: a long leaf with a ridge, both sides polished; inlay = second stuff for a thin field in the middle"""
    q = np.linspace(0, 1, seg); y = -tail + (L + tail) * q; b = np.clip(q / wide, 0, 1); e = np.clip((1 - q) / (1 - wide), 0, 1); W = np.where(q < wide, root + (w - root) * np.sin(b * np.pi / 2) ** 1.5, w * np.sin(e * np.pi / 2) ** .92) + .25
    V, F = [], []; prof = [(-1, 0), (-1, .28), (0, 1), (1, .28), (1, 0)]
    for yy, ww in zip(y, W): V += [(s * ww, yy, z + h * (.25 + .75 * ww / w) * t) for s, t in prof]
    for i in range(seg - 1): F += [(i * 5 + j, i * 5 + j + 1, i * 5 + j + 6, i * 5 + j + 5) for j in range(4)]
    o = mesh(n, V, np.array(F)[:, ::-1], m, 12)
    if inlay:
        a, c = int(seg * .2), int(seg * .86); P = [(-W[i] * .5, y[i]) for i in range(a, c)] + [(W[i] * .5, y[i]) for i in range(a, c)][::-1]; plate(n + 'in', [P], z + h * .5, h * .66, inlay, .3, 2)
    return o


def person(x, y, z, a, shirt, k=1., head='#3a2418', walk=0.):
    """a tiny person seen from above: 9 high at k = 1"""
    M = lambda q: (x + q[0] * k, y + q[1] * k); r = math.radians(a); c, s = math.cos(r), math.sin(r); R = lambda u, v: M((u * c + v * s, -u * s + v * c)); V = [(1.15, .85, 0), (1.45, .95, 2.5), (1.35, .85, 4.5), (1.9, .95, 6.4), (1.2, .8, 7.2), (.5, .5, 7.5)]; t = np.linspace(0, 2 * np.pi, 16, endpoint=False)
    loft('body', [([R(p * math.cos(i), q * math.sin(i)) for i in t], z + h * k) for p, q, h in V], shirt, 0., 2, 0); ball('head', (x, y, z + 8.4 * k), .95 * k, matte('hair', head, .7), seg=12)
