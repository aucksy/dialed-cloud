"""BLUEPRINT, second try: one folded sheet of true blueprint paper. In the middle a watch in fine quiet lines, round it eight facts of one size in one ring, joined by one chain of dimension lines. Only the hands and the hour marks are solid: white and broad.
Turn the wrist: metal runs over the whole drawing, wheels, bridges, figures and dimension lines lift off the paper and throw shadows; then all of it lies down again and is a drawing. Seconds: a bright line is drawn along the edge."""
exec(compile(open(os.path.join(HERE, 'info_b1_kit.py'), encoding='utf8').read(), 'info_b1_kit.py', 'exec'), globals())
exec(compile(open(os.path.join(HERE, 'info_b5_kit.py'), encoding='utf8').read(), 'info_b5_kit.py', 'exec'), globals())
LEAN, SWING, GLOW, EXP = 10., 36., .10, .42
LINE, EDGE = [('#f8fbff', '#06204a'), ('#14265c', '#fffaf0'), ('#fff6ec', '#3a0812'), ('#f4fff9', '#04261e')][look]; KNOBS = []
LIFT = {1: 16, 2: 28, 3: 40, 4: 54, 5: 66, 0: 12}                                                         # how high each layer goes
RIDGE = lambda d, h: -h * (1 - np.exp(-np.sqrt(d * d + 5.) / 30.))
FOLD = lambda x, y: RIDGE(x + 63., 3.6) + RIDGE(y + 63., 3.)                                            # two soft folds: the paper stands up at the crease and lies flat between


def drawn(n, color, rough, ticks=False, metal_=1.):
    """a stuff that is a piece of the drawn sheet, and real metal when the wave has passed it"""
    m = mat(n, '#ffffff', rough, 1.); p = psh(m); a = picture(m, 'base.png'); g, d, k, c = node(m, 'NewGeometry'), node(m, 'VectorMath', operation='DOT_PRODUCT'), node(m, 'MapRange', interpolation_type='SMOOTHSTEP'), node(m, 'Math', operation='ADD'); d.inputs[1].default_value = (-.82, .57, 0); link(m, g.outputs['Position'], d.inputs[0]); link(m, d.outputs['Value'], c.inputs[0]); KNOBS.append(c.inputs[1]); link(m, c.outputs[0], k.inputs[0]); k.inputs[1].default_value, k.inputs[2].default_value = -.35, .35; K = k.outputs[0]; col_ = (*color, 1)
    if ticks: t = node(m, 'TexImage', extension='EXTEND', interpolation='Cubic'); t.image = img('ticks.png', True); link(m, a.inputs[0].links[0].from_socket, t.inputs[0]); col_ = mixc(m, t.outputs[0], col_, (.015, .04, .13, 1))
    link(m, mixc(m, K, a.outputs[0], col_), p.inputs['Base Color'])
    for s, v0, v1 in (('Metallic', 0., metal_), ('Roughness', .8, rough)): r = node(m, 'MapRange'); r.inputs[3].default_value, r.inputs[4].default_value = v0, v1; link(m, K, r.inputs[0]); link(m, r.outputs[0], p.inputs[s])
    return m


def build():
    global PIV, UPS; J = json.load(open(os.path.join(prep, 'parts.json'))); P = J['parts']
    paper = mat('paper', '#ffffff', .8, 0., Sheen_Weight=.12, Specular_IOR_Level=.25); i = print_(paper, 'base.png'); g, d, c, k = node(paper, 'NewGeometry'), node(paper, 'VectorMath', operation='DOT_PRODUCT'), node(paper, 'Math', operation='ADD'), node(paper, 'MapRange', interpolation_type='SMOOTHSTEP'); d.inputs[1].default_value = (-.82, .57, 0); link(paper, g.outputs['Position'], d.inputs[0]); link(paper, d.outputs['Value'], c.inputs[0]); KNOBS.append(c.inputs[1]); link(paper, c.outputs[0], k.inputs[0]); k.inputs[1].default_value, k.inputs[2].default_value = -.35, .35; b = print_(paper, 'bare.png'); link(paper, mixc(paper, k.outputs[0], i.outputs[0], b.outputs[0]), psh(paper).inputs['Base Color']); h = print_(paper, 'h.png', data=True); bump(paper, h.outputs[0], .022, .6); o, V = sheet('sheet', paper, 233., 160, 480); W = V.copy(); W[:, 2] = FOLD(V[:, 0], V[:, 1]); bend(o, W)
    steel, brass, gold = drawn('steel', (.88, .89, .91), .16), drawn('brass', (1., .75, .37), .16), drawn('gold', (1., .63, .42), .16); tick = drawn('tick', (.90, .91, .93), .26, True); M = dict(barrel=brass, centre=gold, third=brass, fourth=brass, escape=steel, balance=gold, bridge1=steel, bridge2=steel, cock=steel, case=steel, ring=tick); pale = drawn('pale', (.97, .98, 1.), .24, metal_=.25); blue = drawn('blue', (.05, .16, .62), .18); ruby = mat('ruby', '#c00828', .05, 0., Coat_Weight=1., Emission_Color='#ff1038', Emission_Strength=.12); PIV, UPS = {}, []
    for n, p in P.items():
        part(n); PIV[n] = (p['x'], p['y'], p['z']); s = n[:5] == 'screw'; plate(n, p['o'], 0, p['h'], M.get(n, brass), .8 if not s else .9, 3)
        if n in ('barrel', 'centre', 'third', 'fourth', 'escape', 'balance'): x, y = p['x'], p['y']; r = {'barrel': 12, 'balance': 8}.get(n, 8); lathe('hub', [(r, p['h'] - .5), (r, p['h'] + 1.2), (r - .8, p['h'] + 2), (0, p['h'] + 2)], steel, 60, 30, (x, y))
    part('spring'); x, y = PIV['balance'][:2]; a = np.linspace(0, 6 * 2 * np.pi, 460); r = 7 + 18 * a / a[-1]; tube('spring', np.stack([x + r * np.sin(a), y + r * np.cos(a), 0 * a + 7.], -1), .6, blue, 6)
    part('jewels')
    for x, y in J['jewels']: lathe('set', [(6.2, 3.6), (6.2, 5.2), (5.2, 5.9), (4.2, 5.2), (4.2, 3.6)], brass, 48, 30, (x, y)); lathe('ruby', [(4.3, 4.8), (2.6, 5.4), (0, 5.6)], ruby, 40, 40, (x, y))
    part('chain')
    for c in J['dim']: plate('dim', [c], 0, 1.8, pale, .35, 2)
    for i, f in enumerate(J['facts']): part(f'fact{i}'); plate('fact', f['sign'] + f['word'], 0, 4.2, pale, .7, 3)
    # what is always solid: the hands, the hour marks, the edge
    part(''); white = mat('white', LINE, .16, 0., Coat_Weight=1., Coat_Roughness=.04, Emission_Color=LINE, Emission_Strength=.16); edge = mat('edge', EDGE, .3, 0., Coat_Weight=.6)
    part('marks')
    for i in range(12): big = i % 3 == 0; plate('mark', [shift(rr(6.6 if big else 4.2, 17 if big else 13, .8, 0, 117.6 if big else 119.6), a=i * 30)], 0, 3.4, white, 1.1, 2)
    def baton(w, L, t, g=0.): tip = w * 1.15; return [(-w * .72 - g, -t - g), (w * .72 + g, -t - g), (w + g, 6), (w + g, L - tip + g * .4), (0, L + g * 1.5), (-w - g, L - tip + g * .4), (-w - g, 6)]
    for n, w, L, t, z in (('hour', 9.6, 84, 24, 0), ('minute', 7.2, 126, 30, 7.5)): part(n); plate('edge', [baton(w, L, t, 1.5)], z, 2.6, edge, .6, 2); plate('hand', [baton(w, L, t)], z + 2., 4.2, white, 2.05, 1)
    part('cap'); lathe('cap', [(11, 0), (11, 15.4), (9.6, 17), (0, 17)], edge, 90); lathe('cap2', [(9.2, 16.6), (9.2, 18), (7.8, 19.2), (0, 19.4)], white, 90)
    part(''); lathe('rim', [(231, -14), (231, 3.4), (232, 4.8), (234, 5.4), (238.4, 4.2), (240.4, 1.6), (240.8, -14)], metal('rim', (.86, .88, .91), .10), 720, 0)
    ink = light('ink', LINE, 1.15)
    for i in range(60): part(f'arc{i}'); plate('arc', [sector(i * 6 - 6.05, i * 6, 217.4, 220.2, 12)], .2, .5, ink, .1)
    part('point'); ball('point', (0, 218.8, 1), 3.8, ink, (1, 1, .5))
    glints(1.6, 110.); studio(.72, 12.5, (1, .97, .93), 40); sun(318, 27, 2.5, (1, .96, .9), 2.)


def pose(n):
    q = n.new if n.i is not None else -9.; s = abs(n.w); up = ease(s ** .75); glint(n, 980., 1330.)
    for k in KNOBS: k.default_value = mix(-2.8, 2.9, ease(min(1., s * 1.35)))
    beat = math.sin(2 * math.pi * n.t * 68 / 60); tick = n.tick + ease(n.f / .12); on = s > .012
    turn = dict(balance=58 * beat, escape=tick * 24, fourth=-tick * 9, third=tick * 3, centre=-tick * 1.2, barrel=tick * .8)
    for p, (x, y, l) in PIV.items():
        z = float(FOLD(np.float64(x), np.float64(y))) * (1 - up) + LIFT[l] * up; b = PIV['balance']; a = turn['balance'] if p[:5] == 'screw' else turn.get(p, 0.); move(p, a=a * up, z=z, about=(b[0], b[1], 0) if p[:5] == 'screw' else (x, y, 0), show=on)
    b = PIV['balance']; move('spring', a=turn['balance'] * .5 * up, z=LIFT[3] * up, about=(b[0], b[1], 0), show=on and up > .15); move('jewels', z=LIFT[4] * up, show=on and up > .15); move('chain', z=LIFT[0] * up, show=on)
    for i in range(8): u = ease(min(1., up * 1.25) - .03 * (i % 4)) if on else 0.; move(f'fact{i}', z=13 * u, show=on)
    move('marks', z=mix(1.4, LIFT[5] + 3.6, up)); top = mix(6., 74, up); jump = ease((q + .02) / .16) - 1 + .30 * spring(q - .10, 3.2, 7.) if q > -.02 else -1.; m = 54. + 6 * jump if n.i is not None else n.M * 6; m = m if n.i is None or n.t >= 57 else 48.; move('hour', a=n.hour, z=top); move('minute', a=m, z=top); move('cap', z=top)
    c = n.tick if n.i is not None else 36
    for i in range(60): move(f'arc{i}', show=0 < i <= c)
    move('point', a=c * 6 if n.i is None else (n.tick - 1 + ease(n.f / .15)) * 6 if n.tick else 354 + 6 * ease(n.f / .15))
