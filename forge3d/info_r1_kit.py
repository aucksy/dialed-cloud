"""info_r1_kit.py: small helpers for the second drawings of stones, jewel, colourworks and daylight (they take it in with exec)."""
exec(open(os.path.join(HERE, 'info_b3kit.py'), encoding='utf8').read(), globals()); beamfade = fade
exec(open(os.path.join(HERE, 'info_b1_kit.py'), encoding='utf8').read(), globals())


def mth(m, op, a, b=None, c=None):
    n = node(m, 'Math', operation=op)
    for i, q in enumerate((a, b, c)):
        if q is None: continue
        if isinstance(q, (int, float)): n.inputs[i].default_value = q
        else: link(m, q, n.inputs[i])
    return n.outputs[0]


def value(m, tag, v): n = node(m, 'Value'); n.name = tag; n.outputs[0].default_value = v; return n.outputs[0]
def setv(m, tag, v): m.node_tree.nodes[tag].outputs[0].default_value = v
def glow_(m, c, k): p = psh(m); p.inputs['Emission Color'].default_value = hexc(c) if isinstance(c, str) else (*c, 1); p.inputs['Emission Strength'].default_value = k; return m


def teeth(R, N, depth=3.2, n=None):
    """the outline of a wheel with N fine teeth; R = the pitch circle"""
    O = []; f = 360 / N
    for i in range(N): O += [at((i + u) * f, R + v * depth)[:2] for u, v in ((-.36, -.62), (-.27, -.35), (-.13, .42), (-.06, .5), (.06, .5), (.13, .42), (.27, -.35), (.36, -.62))]
    return O


def spokes(r1, r0, arms, w1, w0, rc=4., a=0.):
    """the holes between `arms` thin spokes, w1 wide at the rim r1 and w0 at the hub r0, with round corners"""
    H = []
    for k in range(arms):
        a0, a1 = a + k * 360 / arms, a + (k + 1) * 360 / arms; g = lambda R, w: math.degrees(math.asin(w / 2 / R)); s1_, s0 = g(r1, w1), g(r0, w0); k1, k0 = math.degrees(rc / r1), math.degrees(rc * .6 / r0)
        A = [at(t, r1)[:2] for t in np.linspace(a0 + s1_ + k1, a1 - s1_ - k1, 24)]; B = [at(t, r0)[:2] for t in np.linspace(a1 - s0 - k0, a0 + s0 + k0, 10)]; c = [at(a1 - s1_, r1)[:2], at(a1 - s0, r0)[:2], at(a0 + s0, r0)[:2], at(a0 + s1_, r1)[:2]]
        e = lambda p, q, d: tuple(np.array(p) + (np.array(q) - np.array(p)) * d / np.linalg.norm(np.array(q) - np.array(p))); bz = lambda p, m_, q: [tuple((1 - t) ** 2 * np.array(p) + 2 * t * (1 - t) * np.array(m_) + t * t * np.array(q)) for t in np.linspace(0, 1, 6)[1:-1]]
        p1, p2, p3, p4 = e(c[0], c[1], rc), e(c[1], c[0], rc * .6), e(c[2], c[3], rc * .6), e(c[3], c[2], rc); H.append(A + bz(A[-1], c[0], p1) + [p1, p2] + bz(p2, c[1], B[0]) + B + bz(B[-1], c[2], p3) + [p3, p4] + bz(p4, c[3], A[0]))
    return H


def blade(L, w, z, h, m, tail=24, wide=.30, neck=.62, end=.5, rim=None, over=2.4, line=None, lw=2.6, tip=0.):
    """a broad cut hand that points to 12: two polished sides that meet in a sharp ridge, one light, one dark. w = half its width; rim = stuff of the dark edge below it; line = stuff of the inlay on the ridge"""
    S = [(-tail, w * end), (0, w * neck), (wide * L, w), (L - tip, .25 + tip * .35), (L, .2)] if tip else [(-tail, w * end), (0, w * neck), (wide * L, w), (L, .25)]; V, F = [], []; top = lambda q: h * (.30 + .70 * q / w)
    for y, q in S: V += [(-q, y, z), (-q, y, z + h * .30), (0, y, z + top(q)), (q, y, z + h * .30), (q, y, z)]
    for i in range(len(S) - 1): F += [(i * 5 + j, i * 5 + j + 1, i * 5 + j + 6, i * 5 + j + 5) for j in range(4)]
    F = np.array(F)[:, ::-1]; mesh('blade', V, F, m, 2); k = len(V); mesh('end', [V[0], V[1], V[2], V[3], V[4]], [(0, 1, 2, 3)], m, 1); mesh('end2', [V[0], V[2], V[3], V[4]], [(0, 1, 2, 3)], m, 1)
    if rim:
        o = over; P = [(-S[0][1] - o, -tail - o), (S[0][1] + o, -tail - o), (S[1][1] + o, 0), (w + o, wide * L)] + [(q + o * .8, y) for y, q in S[3:-1]] + [(.5, L + o * 1.9), (-.5, L + o * 1.9)] + [(-q - o * .8, y) for y, q in S[3:-1]][::-1] + [(-w - o, wide * L), (-S[1][1] - o, 0)]; plate('rim', [P], z - 1.6, 2.6, rim, .7, 3)
    if line:
        a, b = L * .20, L * .80; f = lambda y: np.interp(y, [q[0] for q in S], [q[1] for q in S]); r = lw / 2; zt = lambda y: z + top(f(y)); n = 30; Y = np.linspace(a, b, n); W = np.minimum(r, f(Y) * .5); dz = .5; V = []; [V.extend([(-q, y, zt(y) - h * .7 * q / w - .6), (-q, y, zt(y) + dz * .6), (q, y, zt(y) + dz * .6), (q, y, zt(y) - h * .7 * q / w - .6)]) for y, q in zip(Y, W)]; F = [(i * 4 + j, i * 4 + j + 1, i * 4 + j + 5, i * 4 + j + 4) for i in range(n - 1) for j in range(3)]; mesh('line', V, np.array(F)[:, ::-1], line, 20)


def frost(n, color, rough=.42, k=.35, scale=150., edge=.09):
    """frosted precious metal: a fine even sparkle on the flat side, all slanted edges polished"""
    m = cut(n, color, rough, edge, 'blast', 0, k, scale / 105.); return m


def window_light(lit_, z=300., az=315., el=40.):
    """a wall with holes before the sun: only the outlines lit_ (given where they fall on the dial) are in the light. Its own part: `shade`"""
    global TAG; old = TAG; TAG = 'shade'; d = z / math.tan(math.radians(el)); a = math.radians(az); dx, dy = d * math.sin(a), d * math.cos(a); o = plate('shade', [rr(3400, 3400, 1, dx, dy)] + [shift(P, dx, dy) for P in lit_], z, 3, matte('shadem', '#000000'), .1); o.visible_camera = o.visible_glossy = o.visible_diffuse = o.visible_transmission = False; TAG = old; return o


def band(x=-1.75, y=1.75, a=45., L=7., w=1.3, k=1., color=(1, .98, .94)):
    """a long soft band of light in the polish (x, y = where it hangs, 10.5 over the dial; it lies on the dial at 70 % of that): five strips in each other make its edges soft"""
    for i in range(5):
        d = bpy.data.lights.new('band', 'AREA'); q = w * (1 - i * .19); d.shape, d.size, d.size_y, d.color = 'RECTANGLE', L, q, color; d.energy = k * .2 * math.pi * L * q; o = bpy.data.objects.new('band', d); col.objects.link(o); o.matrix_world = Matrix.Translation((x, y, 10.5 + i * .01)) @ Matrix.Rotation(math.radians(a), 4, 'Z'); o.visible_diffuse = o.visible_camera = False


def handmat(n, c, rough=.30, spec=.30):
    """the stuff of a hand that must stay dark: it takes the shape of the light but never becomes a white mirror"""
    return mat(n, c, rough, 0., Specular_IOR_Level=spec)


def stripes(m, a=45., period=26., k=.0045):
    """fine watchmaker's stripes under the frost of the stuff m: a row of very flat arches, period wide"""
    c, d, b = node(m, 'TexCoord'), node(m, 'VectorMath', operation='DOT_PRODUCT'), node(m, 'Bump'); q = math.radians(a); d.inputs[1].default_value = (math.cos(q), math.sin(q), 0); link(m, c.outputs['Object'], d.inputs[0]); h = mth(m, 'ABSOLUTE', mth(m, 'SINE', mth(m, 'MULTIPLY', d.outputs['Value'], math.pi / (period * U)))); b.inputs['Distance'].default_value, b.inputs['Strength'].default_value = k, 1.; link(m, h, b.inputs['Height']); o = next(x for x in m.node_tree.nodes if x.bl_idname == 'ShaderNodeBump' and x != b); link(m, b.outputs[0], o.inputs['Normal']); return m
