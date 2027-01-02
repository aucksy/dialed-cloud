"""BLUEPRINT: the working drawing of a watch on blue paper. The dimensions are the facts: steps are the width, the heart is a diameter, 21 degrees is an angle of 21 degrees. The lower half has already become a real watch of brass and steel. Turn the wrist: the rest becomes real too, the parts lift off the paper one over the other, and throw shadows. A brass pencil draws each new minute."""
exec(compile(open(os.path.join(HERE, 'info_b5_kit.py'), encoding='utf8').read(), 'info_b5_kit.py', 'exec'), globals())
LEAN, SWING, GLOW, EXP = 9.5, 34., .12, .40
LINE = ('#f6fbff', '#1b2f66', '#fff3e8', '#f2fff8')[look]; KNOBS = []; HM, HH = 122, 84
LIFT = {1: (2.0, 20), 2: (5.5, 38), 3: (9, 56), 4: (12, 74), 5: (16.5, 90)}                                 # height of the layers: at rest and with the wrist turned


def drawn(n, f, color, rough, metal_=1., line=None):
    """a stuff that is a drawing on blue paper above a soft border, and the real metal below it"""
    m = mat(n, '#ffffff', rough, metal_); p = psh(m); a = picture(m, f) if f else None; g, d, k, c = node(m, 'NewGeometry'), node(m, 'VectorMath', operation='DOT_PRODUCT'), node(m, 'MapRange', interpolation_type='SMOOTHSTEP'), node(m, 'Math', operation='ADD'); d.inputs[1].default_value = (-.17, -.98, 0); link(m, g.outputs['Position'], d.inputs[0]); link(m, d.outputs['Value'], c.inputs[0]); KNOBS.append(c.inputs[1]); link(m, c.outputs[0], k.inputs[0]); k.inputs[1].default_value, k.inputs[2].default_value = -.10, .26; K = k.outputs[0]
    metalc = (*color, 1)
    if line: t = node(m, 'TexImage', extension='EXTEND', interpolation='Cubic'); t.image = img(line, True); link(m, a.inputs[0].links[0].from_socket, t.inputs[0]); metalc = mixc(m, t.outputs[0], (*color, 1), (.02, .05, .16, 1))
    link(m, mixc(m, K, a.outputs[0] if a else hexc(LINE), metalc), p.inputs['Base Color'])
    for s, v0, v1 in (('Metallic', 0., metal_), ('Roughness', .75, rough)): r = node(m, 'MapRange'); r.inputs[3].default_value, r.inputs[4].default_value = v0, v1; link(m, K, r.inputs[0]); link(m, r.outputs[0], p.inputs[s])
    return m


def build():
    P = json.load(open(os.path.join(prep, 'parts.json'))); paper = mat('paper', '#ffffff', .78, 0., Sheen_Weight=.1); i = picture(paper, 'base.png'); h = node(paper, 'TexImage', extension='EXTEND', interpolation='Cubic'); h.image = img('h.png', True); link(paper, i.inputs[0].links[0].from_socket, h.inputs[0]); bump(paper, h.outputs[0], .025, .7); plate('sheet', [disc(233, n=360)], -3, 3, paper, .3)
    steel, brass, gold = (.84, .85, .87), (1., .74, .36), (1., .62, .40); C_ = dict(case=(steel, .20), barrel=(brass, .22), crown=(brass, .22), third=(brass, .20), centre=(gold, .20), fourth=(brass, .20), escape=(steel, .16), balance=(gold, .18), ring=((.90, .91, .93), .34)); global PIV; PIV = {}
    for n, p in P.items():
        part(n); PIV[n] = (p['x'], p['y'], p['z'])
        if n[:5] == 'screw': plate(n, p['o'], 0, p['h'] + 1.5, SCREW, .8); continue
        c, r = C_[n]; m = drawn(n, f'p_{n}.png', c, r, line='ticks.png' if n == 'ring' else None)
        if n == 'balance': SCREW = drawn('screw', None, brass, .18)
        plate(n, p['o'], 0, p['h'], m, 1.1 if n in ('case', 'ring', 'balance') else .7)
        if n not in ('case', 'ring'): x, y = p['x'], p['y']; hub = drawn(f'hub_{n}', f'p_{n}.png', steel, .14); lathe('hub', [(5.2, p['h'] - .5), (5.2, p['h'] + 1.6), (4.4, p['h'] + 2.4), (0, p['h'] + 2.4)], hub, 60, 30, (x, y)); lathe('jewel', [(2.5, p['h'] + 2.3), (2.2, p['h'] + 2.9), (0, p['h'] + 3)], drawn(f'jewel_{n}', f'p_{n}.png', (.75, .02, .10), .06, 0.), 40, 30, (x, y))
    part('spring'); x, y = PIV['balance'][:2]; a = np.linspace(0, 5.5 * 2 * np.pi, 420); r = 7 + 18 * a / a[-1]; tube('spring', np.stack([x + r * np.sin(a), y + r * np.cos(a), 0 * a + 8.6], -1), .55, drawn('spring', None, (.05, .14, .55), .2), 6)
    white = mat('hand', LINE, .22, 0., Coat_Weight=1., Coat_Roughness=.06, Emission_Color=LINE, Emission_Strength=.10)
    def baton(L, w, t): tip = 15; return [(-w * .62, -t), (w * .62, -t), (w, 0), (w, L - tip), (0, L), (-w, L - tip), (-w, 0)]
    part('hour'); plate('h', [baton(HH, 8.6, 20), rr(3.6, HH - 38, 1.7, 0, HH / 2 + 2)], 0, 5, white, 1.); part('minute'); plate('m', [baton(HM, 6.3, 24), rr(2.8, HM - 42, 1.3, 0, HM / 2 + 3)], 0, 4.4, white, .9); part('cap'); lathe('cap', [(9.5, 0), (9.5, 9), (8.3, 11), (0, 11)], white, 90); lathe('pin', [(3.8, 11), (3.4, 12.2), (0, 12.4)], metal('pin', brass, .15), 60)
    # the edge: a steel ruler bent round, with sixty engraved lines; a bright line is drawn along it with the seconds
    part(''); rule = brushed('rule', (.80, .82, .85), .24, True, .3); lathe('rule', [(230.5, -3), (230.5, 3.4), (231.3, 4.4), (238.8, 4.4), (240.6, 2.6), (240.8, -8)], rule, 360); dark = matte('cut', '#0a1c38', .6)
    for i in range(60): plate('cut', [shift(rr(1.7 if i % 5 == 0 else .8, 5.6 if i % 5 == 0 else 3.6, .3, 0, 235 + (.0 if i % 5 == 0 else 1)), a=i * 6)], 4.3, .25, dark, .05)
    ink = light('drawn', LINE, .95)
    for i in range(60): part(f'arc{i}'); plate('arc', [sector(i * 6 - 6.05, i * 6, 225.9, 228.1, 12)], .1, .4, ink, .1)
    part('point'); ball('point', (0, 227, 1), 3.6, ink, (1, 1, .5))
    part('pencil'); lead, br, hexa = metal('lead', (.12, .12, .13), .3), metal('pbrass', (1., .75, .36), .16), mat('hexa', ('#f3efe6', '#1b2f66', '#23262e', '#e8b23a')[look], .3, 0., Coat_Weight=1., Coat_Roughness=.05); lathe('lead', [(.3, 0), (1.5, 8), (1.6, 16)], lead, 24); lathe('cone', [(1.8, 15), (3.6, 26), (8, 58), (9, 60), (9, 66), (8.4, 68)], br, 60)
    for z0, z1, r, m in ((68, 112, 8.6, None), (120, 330, 9.4, hexa)):
        if m: loft('hexa', [(disc(r - 1, n=6), z0), (disc(r, n=6), z0 + 3), (disc(r, n=6), z1)], m, 0, 4, 20)
        else: lathe('grip', [(r + (.9 if k % 2 else 0), z) for k, z in enumerate(np.linspace(z0, z1, 34))], br, 60, 20)
    lathe('ring', [(9.6, 112), (10.4, 114), (10.4, 119), (9.4, 121)], br, 60)
    studio(.72, 13, (1, .97, .93), 46); sun(322, 46, 1.9, (1, .96, .9), 2.2)


def pose(n):
    q = n.new if n.i is not None else -9.; s = abs(n.w); up = ease(s ** .8); full = 2.0 * up
    for k in KNOBS: k.default_value = full - .16
    z = {i: mix(a, b, up) for i, (a, b) in LIFT.items()}; beat = math.sin(2 * math.pi * n.t * 68 / 60); fine = lambda t: t - .2 * math.sin(2 * math.pi * t) / (2 * math.pi); tick = n.tick + ease(n.f / .12)
    turn = dict(balance=62 * beat, escape=tick * 24, fourth=-tick * 9, third=tick * 3, centre=-tick * 1.2, barrel=tick * .8, crown=-tick * 1.5)
    for p, (x, y, l) in PIV.items():
        a = turn.get(p, turn['balance'] if p[:5] == 'screw' else 0.); move(p, a=a, z=z[l], about=(*PIV['balance'][:2], 0) if p[:5] == 'screw' else (x, y, 0))
    move('spring', a=turn['balance'] * .5, z=z[4], about=(*PIV['balance'][:2], 0), k=(1 + .04 * beat, 1 + .04 * beat, 1))
    top = mix(21.5, 112, up); move('hour', a=n.hour, z=top); long_, ang = 1., n.M * 6
    if -.62 < q < .5: long_ = mix(1, .16, ease((q + .5) / .3)) if q < -.16 else mix(.16, 1, ease((q + .12) / .34)); ang = 48. if q < -.14 else 54.
    move('minute', a=ang, z=top + 6.5 + 14 * up, k=(1, long_, 1)); move('cap', z=top - 2 + 14 * up)
    r = HM * long_; far = 1 - ease((q + .85) / .34) + ease((q - .24) / .36); move('pencil', x=r * math.sin(math.radians(ang)) + 300 * far, y=r * math.cos(math.radians(ang)) - 170 * far, z=top + 12 + 14 * up + 120 * far, tip=64, toward=112, show=-.85 < q < .62)
    c = n.tick if n.i is not None else 36
    for i in range(60): move(f'arc{i}', show=0 < i <= c)
    move('point', a=c * 6 if n.i is None else (n.tick - 1 + ease(n.f / .15)) * 6 if n.tick else 354 + 6 * ease(n.f / .15))
