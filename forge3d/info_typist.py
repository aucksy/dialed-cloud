"""TYPIST: a round field of sculpted key caps. Four big keys are the time, the small keys carry the facts, the long key is the date. Somebody types: one key goes down each second."""
LEAN, SWING, GLOW = 6., 26., .25
CAPS = [('#ece6d8', '#26262b', '#8fc9b4', '#f0826a', '#2b2c33'), ('#23252d', '#f1ece0', '#3b4a63', '#e2a13a', '#ece6d8'), ('#f6c9cf', '#54283a', '#bcd9ea', '#fff3dc', '#6a3550'), ('#f4f3ef', '#1c2f6b', '#2c49a8', '#e8432e', '#1c2f6b')][look]      # cap, ink, second colour, accent, dark cap
KEYS = {}                                                                          # name: (x, y, w, h)
FACTS = [('steps', 'steps', '6432', -121.5, 92, 1), ('heart', 'heart', '68', -40.5, 92, 3), ('temp', 'sun', '21°', 40.5, 92, 1), ('battery', 'battery', '78', 121.5, 92, 0), ('mail', 'mail', '2', -121.5, -92, 0), ('rain', 'drop', '10', -40.5, -92, 1), ('rise', 'sunrise', '5:24', 40.5, -92, 0), ('city', 'globe', '0:38', 121.5, -92, 1)]
ORDER = ['heart', 'city', 'steps', 'long', 'temp', 'mail', 'battery', 'rain', 'top', 'rise']


def key(p, x, y, w, h, cap, H=30., r=9.):
    """one cap: straight foot, a waist that leans in, a soft hollow top"""
    part(p); KEYS[p] = (x, y, w, h); R = [(rr(w, h, r, x, y, 10), 0.), (rr(w - .6, h - .6, r, x, y, 10), 3.)]
    for q in np.linspace(0, 1, 7)[1:]: k = 11.5 * q ** .8; R.append((rr(w - k, h - k, r + 1.5 * q, x, y + 1.2 * q, 10), 3 + (H - 5) * q))
    for q in np.linspace(0, 1, 5)[1:]: a = q * math.pi / 2; k = 11.5 + 4.4 * (1 - math.cos(a)); R.append((rr(w - k, h - k, r + 1.5, x, y + 1.2, 10), H - 2 + 2.2 * math.sin(a)))
    loft('cap', R, cap, dish=2.6, sharp=0); return x, y + 1.2, H - 2.2


def build():
    c = CAPS; stuff = [grain(matte(f'cap{i}', c[j], .46), 160, .10) for i, j in enumerate((0, 2, 4, 3))]; ink, pale = matte('ink', c[1], .5), matte('pale', c[0], .5); on = lambda k: pale if k == 2 else ink
    plate('floor', [disc(239)], -14, 4, mat('floor', '#0c0c10', .5), .5); g = light('under', '#ff6a3a', 1.); global UNDER; UNDER = g
    e = g.node_tree; rmp, sep, cc, mp = node(g, 'ValToRGB'), node(g, 'SeparateXYZ'), node(g, 'TexCoord'), node(g, 'MapRange'); mp.inputs[1].default_value, mp.inputs[2].default_value = -2.4, 2.4; link(g, cc.outputs['Object'], sep.inputs[0]); link(g, sep.outputs[0], mp.inputs[0]); link(g, mp.outputs[0], rmp.inputs[0]); q = rmp.color_ramp.elements; q[0].color, q[1].color = hexc(('#ff5a3c', '#ff9a2a', '#ff4f9a', '#ff4a2a')[look]), hexc(('#7a4bff', '#ff3d5a', '#5ab4ff', '#2f6bff')[look]); link(g, rmp.outputs[0], psh(g).inputs['Emission Color']); plate('glow', [disc(231)], -9.5, 1., g, .2)
    lathe('frame', [(233, -14), (233, 14), (234.5, 16.5), (238, 17), (240.5, 15), (241, -14)], brushed('frame', ('#cfc9bd', '#8d8f96', '#e7b7a4', '#c9ccd4')[look], .28, True), 360)
    for i, x in enumerate((-141, -49, 49, 141)):
        for v in ("old", "new") if i > 2 else ("old",): X, Y, z = key(f'd{i}{v}', x, 0, 90, 108, stuff[0], 34, 11); text('1008'[i] if v == 'old' else '1009'[i], X, Y - 1, z, 92, ink, 'manrope_800', .25, .12)
    for p, s, t, x, y, k in FACTS: X, Y, z = key(p, x, y, 79, 68, stuff[k]); sign(s, X - (0 if len(t) > 3 else 0), Y + 12.5, z - .3, 19, on(k), .6, .12); text(t, X, Y - 11, z, 26.5, on(k), 'manrope_800', .25, .1)
    X, Y, z = key('top', 0, 163, 158, 66, stuff[2]); sign('event', X - 50, Y, z - .3, 24, pale, .6, .12); text('Lunch', X + 15, Y + 11, z, 22, pale, 'manrope_800', .25, .1); text('12:30', X + 15, Y - 12, z, 25, pale, 'manrope_800', .25, .1)
    X, Y, z = key('long', 0, -163, 158, 66, stuff[0]); text('WED 17', X, Y, z, 31, ink, 'manrope_800', .25, .1)
    studio(.62, 13, (1, .96, .9), 44)


def pose(n):
    down = {}
    if n.i is None or n.i < 62 or n.i > 112 or True:
        q = n.f; down[ORDER[n.tick % len(ORDER)]] = 9. * ease(q / .09) * (1 - ease((q - .16) / .16))
    for p in KEYS:
        if p[0] == 'd' and p[1:2].isdigit(): continue
        move(p, z=-down.get(p, 0.))
    for i in range(4):
        new = n.new; fall = 24 * ease((new + .22) / .2) * (1 - ease((new - .04 - .07 * i) / .22)) if i > 2 else 0.; move(f'd{i}old', z=-fall, show=i < 3 or new < 0)
        if i > 2: move(f"d{i}new", z=-fall, show=new >= 0)
    shine(UNDER, 1.15 + .35 * n.pulse)
