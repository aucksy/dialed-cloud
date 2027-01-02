"""THE GIANT, second try: you float over the north pole of a ringed planet and the rings ARE the dial. The sun stands low, so the shadow of the planet falls over the rings like a wide dark hand: it is the hour. A small moon runs in the narrow gap, once a minute, and pulls waves into the edge behind it. The facts lie on the dark ring."""
exec(open(os.path.join(HERE, 'info_r4kit.py'), encoding='utf8').read(), globals())
LEAN, SWING, GLOW, EXP = 6., 0., .10, 0.
P = [dict(ink='#fff3dc', hand='#fff6e6', sun=(1., .95, .86), moon='#fff6e8', tint='#ffdba6'), dict(ink='#eef8ff', hand='#f4fbff', sun=(.92, .97, 1.), moon='#ffffff', tint='#bfe2ff'), dict(ink='#ffeee6', hand='#fff4ee', sun=(1., .93, .88), moon='#fff', tint='#ffc4b0'), dict(ink='#f7f5ef', hand='#fbfaf6', sun=(1., .98, .95), moon='#ffffff', tint='#ffffff')][look]
P['moon'] = '#fff6e8'; R, FLAT, EL, LANE = 63., .74, 17., 211.7; W = {}


def rings():
    """light and thickness come from one line of the picture: the way from the middle to the edge. The wave behind the small moon, the shine that glides like on a record and the ring of light at the new minute are made here."""
    m = bpy.data.materials.new('rings'); m.use_nodes = True; t = m.node_tree; t.nodes.remove(t.nodes['Principled BSDF']); c, s, l = node(m, 'TexCoord'), node(m, 'SeparateXYZ'), node(m, 'VectorMath', operation='LENGTH'); link(m, c.outputs['Object'], s.inputs[0]); link(m, c.outputs['Object'], l.inputs[0]); r = calc(m, 'DIVIDE', l.outputs['Value'], U); a = calc(m, 'DEGREES', calc(m, 'ARCTAN2', s.outputs[0], s.outputs[1]))
    v = node(m, 'Value'); W['sec'] = v.outputs[0]; d = calc(m, 'FLOORED_MODULO', calc(m, 'SUBTRACT', v.outputs[0], a), 360.); q = calc(m, 'SUBTRACT', r, LANE); near = calc(m, 'EXPONENT', calc(m, 'MULTIPLY', calc(m, 'MULTIPLY', q, q), -1 / 60.)); w = calc(m, 'MULTIPLY', calc(m, 'SINE', calc(m, 'MULTIPLY', d, math.radians(360 / 7.5))), calc(m, 'EXPONENT', calc(m, 'DIVIDE', d, -17.))); w = calc(m, 'MULTIPLY', calc(m, 'MULTIPLY', w, near), calc(m, 'MULTIPLY', calc(m, 'SIGN', q), 2.7)); r2 = calc(m, 'ADD', r, w)
    x = node(m, 'CombineXYZ'); link(m, calc(m, 'DIVIDE', calc(m, 'SUBTRACT', r2, 70.), 170.), x.inputs[0]); x.inputs[1].default_value = .5; i = node(m, 'TexImage', extension='CLIP', interpolation='Linear'); i.image = bpy.data.images.load(os.path.abspath(os.path.join(prep, 'ring.png'))); link(m, x.outputs[0], i.inputs[0])
    k = node(m, 'Value'); W['shine'] = k.outputs[0]; e = calc(m, 'MULTIPLY', calc(m, 'POWER', calc(m, 'MAXIMUM', calc(m, 'COSINE', calc(m, 'RADIANS', calc(m, 'SUBTRACT', a, k.outputs[0]))), 0.), 18.), .55); u = node(m, 'Value'); W['wave'] = u.outputs[0]; g = calc(m, 'DIVIDE', calc(m, 'SUBTRACT', r, u.outputs[0]), 7.); g = calc(m, 'MULTIPLY', calc(m, 'EXPONENT', calc(m, 'MULTIPLY', calc(m, 'MULTIPLY', g, g), -1.)), 1.1)
    df, em, ad, tr, mx = node(m, 'BsdfDiffuse'), node(m, 'Emission'), node(m, 'AddShader'), node(m, 'BsdfTransparent'), node(m, 'MixShader'); link(m, i.outputs[0], df.inputs[0]); link(m, i.outputs[0], em.inputs[0]); hh = math.radians(Now(36.).hour); t_ = calc(m, 'SUBTRACT', calc(m, 'RADIANS', a), hh); pp, qq = calc(m, 'MULTIPLY', r, calc(m, 'COSINE', t_)), calc(m, 'MULTIPLY', r, calc(m, 'SINE', t_)); A_ = R * math.sqrt(1 + (FLAT / math.tan(math.radians(EL))) ** 2); p1, q1 = calc(m, 'DIVIDE', pp, A_), calc(m, 'DIVIDE', qq, R); sq = lambda s: calc(m, 'MULTIPLY', s, s); f_ = calc(m, 'SQRT', calc(m, 'ADD', sq(p1), sq(q1))); gr = calc(m, 'DIVIDE', calc(m, 'SQRT', calc(m, 'ADD', sq(calc(m, 'DIVIDE', p1, A_)), sq(calc(m, 'DIVIDE', q1, R)))), f_); dd = calc(m, 'SUBTRACT', calc(m, 'DIVIDE', calc(m, 'SUBTRACT', f_, 1.), gr), 1.4); ln = calc(m, 'MULTIPLY', calc(m, 'MULTIPLY', calc(m, 'EXPONENT', calc(m, 'MULTIPLY', sq(dd), -1.1)), 2.3), calc(m, 'GREATER_THAN', pp, 0.)); link(m, calc(m, 'ADD', calc(m, 'ADD', e, g), ln), em.inputs[1]); link(m, df.outputs[0], ad.inputs[0]); link(m, em.outputs[0], ad.inputs[1]); link(m, i.outputs[1], mx.inputs[0]); link(m, tr.outputs[0], mx.inputs[1]); link(m, ad.outputs[0], mx.inputs[2]); link(m, mx.outputs[0], end(m)); return m


def still_(o): o.visible_shadow = o.visible_diffuse = False; return o
def pointer(n, L, w, z, tail, lume, edge, hole=0.):
    """a broad hand: a dark metal body with a fine light edge, filled with a pale field that glows"""
    out_ = roundpoly([(-w * .36, -tail), (w * .36, -tail), (w * .5, L * .80), (0, L), (-w * .5, L * .80)], (w * .3, w * .3, 5, .8, 5)); q = 3.; in_ = roundpoly([(-w * .36 + q, 21), (w * .36 - q, 21), (w * .5 - q, L * .80 - .6), (0, L - q * 2.6), (-w * .5 + q, L * .80 - .6)], (2, 2, 4, .6, 4)); still_(plate(n, [out_], z, 2.2, edge, .8, 3)); still_(plate(n + 'in', [in_], z + 1.9, .9, lume, .2, 2))


def build():
    ink = light('ink', P['ink'], .95); az = Now(36.).hour + 180.; sun(az, EL, 11.5, P['sun'], .3); sky('#040507', '#07090d', .6)
    part('rings'); mesh('ring', [(-242, -242, 0), (242, -242, 0), (242, 242, 0), (-242, 242, 0)], [(0, 1, 2, 3)], rings(), 0); part('')
    part('planet'); p = matte('planet', '#d8c8a8', .85); psh(p).inputs['Specular IOR Level'].default_value = .05; picture(p, 'planet.png', 2 * R * 1.02); ball('planet', (0, 0, 0), R, p, (1, 1, FLAT), seg=200); part('')
    air = bpy.data.materials.new('air'); air.use_nodes = True; o = still_(ball('air', (0, 0, 0), R * 1.012, air, (1, 1, FLAT), seg=160)); t = air.node_tree; t.nodes.remove(t.nodes['Principled BSDF']); w, a, b, x = node(air, 'LayerWeight'), node(air, 'BsdfTransparent'), node(air, 'BsdfDiffuse'), node(air, 'MixShader'); w.inputs[0].default_value = .16; b.inputs[0].default_value = hexc('#a9cfe6'); link(air, calc(air, 'MULTIPLY', w.outputs['Facing'], .55), x.inputs[0]); link(air, a.outputs[0], x.inputs[1]); link(air, b.outputs[0], x.inputs[2]); link(air, x.outputs[0], end(air))
    g = np.random.default_rng(4); V, F = [], []
    for i in range(260):
        r, a = 240 * math.sqrt(g.uniform(.08, 1)), g.uniform(0, 360); x, y, _ = at(a, r); s = g.choice((.35, .45, .6, .8), p=(.35, .3, .23, .12)); k = len(V); V += [(x - s, y, -60), (x, y - s, -60), (x + s, y, -60), (x, y + s, -60)]; F.append((k, k + 1, k + 2, k + 3))
    mesh('stars', V, F, light('star', '#dfe8ff', .75), 0)
    # the edge: sixty fine lines, twelve strong ones
    for i in range(60): b = i % 5 == 0; plate('tick', [shift(rr(3.4 if b else 1.1, 10 if b else 5, .5 if not b else 1.2, 0, 232.5 if b else 233.5), a=i * 6)], 1., .6, ink if b else light('ink2', P['ink'], .55) if i == 1 else bpy.data.materials['ink2'], .1)
    for a, s, t in ((-36, 'sun', '21°'), (0, None, 'WED 17'), (36, 'heart', '68')): around(t, a, 170.4, 20.5, 2., ink, 'jost_600', 1.03, False, s, 25)
    for a, s, t in ((138.5, 'battery', '78%'), (180, 'steps', '6,432'), (221.5, 'mail', '2')): around(t, a, 170.4, 20.5, 2., ink, 'jost_600', 1.03, True, s, 25)
    [still_(o) for o in col.objects if any(q.material == ink for q in o.material_slots)]
    lume = light('lume', P['hand'], .96); edge = mat('edge', '#15120f', .3, .6)
    part('hour'); pointer('hour', 132, 20, 60, 20, lume, edge); part('minute'); pointer('minute', 205, 15.5, 64, 24, lume, edge); part('')
    still_(lathe('hub', [(0, 70), (5.4, 70), (6.6, 69), (6.6, 60)], lume, 64)); still_(lathe('hubr', [(6.6, 69.2), (9., 69.2), (9.6, 68.4), (9.6, 58)], edge, 64))
    part('moon'); mo = matte('moon', P['moon'], .9); psh(mo).inputs['Emission Color'].default_value = hexc(P['moon']); psh(mo).inputs['Emission Strength'].default_value = .55; noise(mo, 60, 3, (1, 1, 1), .01, .5); ball('moon', (0, LANE, 3), 5., mo, seg=40); part('')


def pose(n):
    move('hour', n.hour); move('minute', n.minute); move('moon', n.second); W['sec'].default_value = n.second; move('planet', n.t * .5)
    W['shine'].default_value = (Now(36.).hour + 180. - 34. - 62. * n.w) % 360; W['wave'].default_value = 60 + 230 * n.new / 1.5 if 0 <= n.new < 1.5 else -200.
