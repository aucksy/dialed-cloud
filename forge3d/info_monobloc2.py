"""MONOBLOC, second try: really ONE block of near-black graphite titanium, each milled edge is one bright polished line. A shallow basin of three milled steps, and in it the time: deep pockets cut with one round cutter. The light is hidden at the foot of the walls and washes over the floor. The facts are cut into the same block with a finer cutter.
Seconds: a light runs in the groove round the edge. New minute: the floor of the figure comes up until the metal is closed, then the new figure sinks in."""
exec(compile(open(os.path.join(HERE, 'info_b1_kit.py'), encoding='utf8').read(), 'info_b1_kit.py', 'exec'), globals())
LEAN, SWING, GLOW, EXP = 12., 46., .16, .20
BODY, WALL, FAR = [((.080, .080, .084), '#ffe9c0', '#dc6a14'), ((.74, .75, .77), '#eafcff', '#2f9be8'), ((.06, .06, .066), '#ffffff', '#8f9bb4'), ((.80, .55, .36), '#fff4d6', '#f0a02c')][look]
CUT = json.load(open(os.path.join(HERE, 'info_data', 'r2_cutter.json')))
YT, HT = 0., 112.
FACTS = [('heart', '68', -106, 152, 113, 26), ('sun', '21°', 0, 165, 122, 30), ('battery', '78%', 106, 152, 113, 27), ('steps', '6432', -106, -107, -144, 25), ('mail', '2', 0, -109, -148, 25), ('drop', '10%', 106, -107, -144, 25)]


def mill(t, x, y, h, kind='text', gap=.10):
    """the outlines of a word in the letters of the round cutter; h = cap height"""
    p, out = 0., []
    for c in t: w, R = CUT[kind][c]; out += [[(p + a, b) for a, b in q] for q in R]; p += w + (gap if c != ' ' else 0)
    X = [a for q in out for a, _ in q]; m = (min(X) + max(X)) / 2; return [[(x + (a - m) * h, y + (b - .5) * h) for a, b in q] for q in out]


def time_(t, y, h, gap=.135, colon=.17, side=.155):
    W = [CUT['bold'][c][0] for c in t]; L = sum(W) + 2 * gap + 2 * side + colon; p, out = -L / 2, []
    for i, c in enumerate(t):
        out.append([[((p + a) * h, y + (b - .5) * h) for a, b in q] for q in CUT['bold'][c][1]]); p += W[i] + (gap if i != 1 else 0)
        if i == 1: mid = (p + side + colon / 2) * h; p += colon + 2 * side
    return out, mid


def ring_light(n):
    """the light in the groove: a head that runs with the seconds and leaves a soft glow behind it"""
    m = light(n, WALL, 1.); c, s, a, d, e = node(m, 'TexCoord'), node(m, 'SeparateXYZ'), node(m, 'Math', operation='ARCTAN2'), node(m, 'Math', operation='DIVIDE'), node(m, 'Math', operation='FRACT'); link(m, c.outputs['Object'], s.inputs[0]); link(m, s.outputs[0], a.inputs[0]); link(m, s.outputs[1], a.inputs[1]); link(m, a.outputs[0], d.inputs[0]); d.inputs[1].default_value = 2 * math.pi; link(m, d.outputs[0], e.inputs[0])
    b = node(m, 'Math', operation='SUBTRACT'); link(m, e.outputs[0], b.inputs[1]); g = node(m, 'Math', operation='GREATER_THAN'); link(m, b.outputs[0], g.inputs[0]); g.inputs[1].default_value = 0.; k = node(m, 'Math', operation='MULTIPLY'); link(m, b.outputs[0], k.inputs[0]); k.inputs[1].default_value = -13.; x = node(m, 'Math', operation='EXPONENT'); link(m, k.outputs[0], x.inputs[0])
    u = node(m, 'Math', operation='MULTIPLY_ADD'); link(m, x.outputs[0], u.inputs[0]); u.inputs[1].default_value, u.inputs[2].default_value = 1.8, .34; v = node(m, 'Math', operation='MULTIPLY_ADD'); link(m, u.outputs[0], v.inputs[0]); link(m, g.outputs[0], v.inputs[1]); v.inputs[2].default_value = .03; link(m, v.outputs[0], psh(m).inputs['Emission Strength'])
    r = node(m, 'ValToRGB'); q = r.color_ramp.elements; q[0].color, q[1].color = hexc(FAR), hexc(WALL); q[0].position, q[1].position = .0, .7; link(m, x.outputs[0], r.inputs[0]); link(m, r.outputs[0], psh(m).inputs['Emission Color']); return b.inputs[0], v.inputs[2]


def block(P, m):
    """the floor of the basin: the pocket of each figure is cut twice, first wide and flat, then narrow and deep, so you see a true step round each figure"""
    o = plate('ledge', P, -5, 7.2, m, 1.3, 4); o.data.offset -= 4.2 * U; plate('bar', P, -34, 29.5, m, 1.6, 4)


def build():
    global HOTS, HEAD, REST; body = cut('body', BODY, .34, .055, 'blast', 0, .20, 1.); tone = [cut(f'body{i}', tuple(c * k for c in BODY), .32, .05, 'blast', 0, .20, 1.) for i, k in enumerate((.82, .66, .50))]; pol = metal('edge', (.90, .87, .82), .10); deep = metal('deep', tuple(c * .5 for c in BODY), .4); flat = lambda G: [p for g in G for p in g]
    (F, cx), (N, _) = time_('1008', YT, HT), time_('1009', YT, HT); r = HT * .085; colon = [disc(r, cx, YT + 23, 48), disc(r, cx, YT - 23, 48)]
    # the basin: three steps, each edge is a polished line. The floor of the basin carries the time
    A, B, C = rr(414, 172, 62, 0, YT, 24), rr(400, 158, 55, 0, YT, 24), rr(386, 144, 48, 0, YT, 24); word_ = []
    for s, t, x, ys, yn, hs in FACTS: word_ += [shift(P, x, ys, 0, hs) for P in SIGNS[s]] + mill(t, x + (3 if '°' in t else 0), yn, 28)
    word_ += mill('WED 17', 0, -189, 20, gap=.13)
    o = plate('top', [disc(219.5, n=360), A] + word_, 0, 13, body, 1.0, 3); o.data.offset -= .45 * U; [plate('line', [rr(w + 4, h + 4, r + 2, 0, YT, 24), rr(w - 1, h - 1, r - .5, 0, YT, 24)], z - 7, 7.6, pol, 1.1, 4) for w, h, r, z in ((414, 172, 62, 13), (400, 158, 55, 9.4), (386, 144, 48, 5.8))]; plate('s1', [rr(430, 188, 70, 0, YT, 24), B], -4, 13.4, tone[0], 2.2, 4); plate('s2', [rr(416, 174, 63, 0, YT, 24), C], -6, 11.8, tone[1], 2.2, 4)
    base = [rr(402, 160, 56, 0, YT, 24)]
    part('barold'); block(base + flat(F) + colon, tone[2]); part('barnew'); block(base + flat(N) + colon, tone[2]); part('')
    plate('foot', [disc(238)], -60, 8, deep, .5)
    HOTS = {q: hot(mat('hot' + q, tuple(c * .4 for c in BODY), .5, 1., Emission_Strength=1.), WALL, FAR, 10.5, .46, .99, 2.6) for q in ('main', 'last')}
    plate('floor', flat(F[:3]) + colon, -29, 3, HOTS['main'], .1); part('d8'); plate('d8', F[3], -29, 3, HOTS['last'], .1); part('d9'); plate('d9', N[3], -29, 3, HOTS['last'], .1); part('')
    fact = light('fact', '#ffd090' if not look else WALL, 1.3); hot(fact, '#ffdca6' if not look else WALL, '#f58a2c' if not look else FAR, 2.6, .35, .85, 2.4)
    plate('lit', [disc(218), rr(424, 182, 67, 0, YT, 24)], 1, 1.4, fact, .1)
    # the groove with the running light, twelve polished bridges for the hours, the outer wall
    HEAD, REST = ring_light('ringlight'); gl = bpy.data.materials['ringlight']; lathe('gl', [(218, 1), (232, 1)], gl, 360)
    lathe('wall', [(228.5, -8), (228.5, 11.6), (229.4, 12.9), (231, 13.2), (234.4, 13.2), (239.4, 8.4), (240.4, 6.), (240.4, -40)], body, 720, 25)
    lathe('lip', [(228.1, 9), (228.1, 12.8), (229., 13.8), (230.4, 13.8), (231.2, 12.8)], pol, 720, 25)
    for i in range(12): big = i % 3 == 0; plate('bridge', [shift(rr(9 if big else 4.6, 11.4, 1.2, 0, 224), 0, 0, i * 30)], 3, 9.8, pol, .9, 3)
    glints(2.6, 120.); studio(1.0, 13, (1, .97, .93), 40); lamp(330, 80, (5, 3.4), 1.0, (1, .97, .93), see='shine'); [lamp(a, 14, (9, 1.6), k, (1, .98, .95), see='shine') for a, k in ((325, 5.5), (145, 2.6))]


def pose(n):
    glint(n, 980., 1330.); new = n.new; up = ease((new + .6) / .55) * (1 - ease((new - .05) / .5)); lift = 28.4 * up; dark = 1 - ease((new + .5) / .35) + ease((new - .1) / .5)
    move('barold', show=new < 0); move('barnew', show=new >= 0); move('d8', z=lift, show=new < 0); move('d9', z=lift, show=new >= 0)
    breath = 1 + .05 * n.pulse; shine(HOTS['main'], 1.15 * breath); shine(HOTS['last'], 1.15 * breath * min(1., max(0., dark)))
    HEAD.default_value = n.s / 60; REST.default_value = .03 + (.5 * (1 - ease(new / 1.2)) if 0 <= new else 0.)
