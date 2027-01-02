"""LANES: a swimming pool from above in summer light. Four lanes, four figures of dark stone on the floor under moving water, a start block with a fact at both ends of each lane. Nets of light run over the floor; one swims for the seconds (a length in 30); a diver brings the new minute."""
exec(open(os.path.join(HERE, 'info_b6kit.py'), encoding='utf8').read(), globals())
LEAN, SWING, GLOW, EXP = 13., 14., .10, -.14
P = [dict(floor='#6fd3dc', ink='#061f45', cor='#ea4a2c', sea='#c9f3f3'), dict(floor='#e8a98f', ink='#5b1230', cor='#e8942a', sea='#ffe4d8', blue='#7a1f45'), dict(floor='#2a6fb8', ink='#112233', cor='#f39a1c', sea='#bcd8f6', blue='#e0452e'), dict(floor='#8fd8b0', ink='#0d3b2e', cor='#e8492e', sea='#dcf7e8', blue='#0e7a62')][look]
WALL, DEEP, SEA, X = 109., -48., -7., (-126., -42., 42., 126.)
BLOCKS = [('steps', '6432', 0, 1), ('heart', '68', 1, 1), ('sun', '21°', 2, 1), ('battery', '78%', 3, 1), ('mail', '2', 0, -1), ('drop', '10%', 1, -1), ('event', '12:30', 2, -1), ('sunrise', '5:24', 3, -1)]
W = {}


def tex(m, f, vec, tile, turn=0.):
    q, i = node(m, 'Mapping'), node(m, 'TexImage', extension='REPEAT' if tile < 400 else 'EXTEND', interpolation='Cubic' if tile > 400 else 'Linear'); q.inputs['Scale'].default_value = (1 / (tile * U), 1 / (tile * U), 1); q.inputs['Location'].default_value = (.5, .5, 0); q.inputs['Rotation'].default_value = (0, 0, math.radians(turn)); i.image = bpy.data.images.load(os.path.abspath(os.path.join(prep, f)), check_existing=True)
    if 'net' in f: i.image.colorspace_settings.name = 'Non-Color'
    link(m, vec, q.inputs[0]); link(m, q.outputs[0], i.inputs[0]); return i, q


def calc(m, op, a, b): q = node(m, 'Math', operation=op); [link(m, v, q.inputs[i]) if not isinstance(v, (int, float)) else setattr(q.inputs[i], 'default_value', v) for i, v in enumerate((a, b))]; return q.outputs[0]


def floor_stuff():
    m = matte('floor', P['floor'], .6); c = node(m, 'TexCoord').outputs['Object']; t = node(m, 'TexNoise', noise_dimensions='4D'); t.inputs['Scale'].default_value, t.inputs['Detail'].default_value = 2.6, 1.5; link(m, c, t.inputs['Vector']); W['time'] = t.inputs['W']
    a, b, v = node(m, 'VectorMath', operation='SUBTRACT'), node(m, 'VectorMath', operation='SCALE'), node(m, 'VectorMath', operation='ADD'); a.inputs[1].default_value = (.5, .5, .5); link(m, t.outputs['Color'], a.inputs[0]); link(m, a.outputs[0], b.inputs[0]); b.inputs['Scale'].default_value = .055; W['bend'] = b.inputs['Scale']; link(m, c, v.inputs[0]); link(m, b.outputs[0], v.inputs[1]); v = v.outputs[0]
    old, new = tex(m, 'floor_none.png' if 'ONLY' in globals() else 'floor_old.png', v, 480)[0], tex(m, 'floor_new.png', v, 480)[0]; x = node(m, 'MixRGB'); W['new'] = x.inputs[0]; x.inputs[0].default_value = 0.; link(m, old.outputs[0], x.inputs[1]); link(m, new.outputs[0], x.inputs[2]); link(m, x.outputs[0], psh(m).inputs['Base Color'])
    n0, W['n0'] = tex(m, 'net0.png', v, 230.); n1, W['n1'] = tex(m, 'net1.png', v, 260., 35.); q = calc(m, 'MINIMUM', n0.outputs[0], n1.outputs[0]); q = calc(m, 'MULTIPLY', q, q); q = calc(m, 'MULTIPLY', q, 7.5); link(m, x.outputs[0], psh(m).inputs['Emission Color']); link(m, q, psh(m).inputs['Emission Strength']); return m


def water():
    m = pane('water', P['sea'], .65); t = m.node_tree.nodes; b = node(m, 'Bump'); c, z = node(m, 'TexCoord'), node(m, 'TexNoise', noise_dimensions='4D'); z.inputs['Scale'].default_value, z.inputs['Detail'].default_value = 4.2, 3.; W['skin'] = z.inputs['W']; link(m, c.outputs['Object'], z.inputs['Vector']); b.inputs['Distance'].default_value, b.inputs['Strength'].default_value = .05, .9; link(m, z.outputs[0], b.inputs['Height'])
    for q in t:
        if q.bl_idname in ('ShaderNodeBsdfGlossy', 'ShaderNodeFresnel'): link(m, b.outputs[0], q.inputs['Normal'])
    return m


def rope(x, white, cor, all_=False):
    """a lane rope: round floats, three red, three white"""
    y = np.arange(-WALL + 2, WALL - 2, .5); f = (y + WALL) % 5.4 / 5.4; r = np.where(f < .86, 3.9 * np.clip(1 - (2 * f / .86 - 1) ** 8, .3, 1) ** .5, .9); k = ((y + WALL) // 5.4).astype(int) % 6 < (9 if all_ else 3); P3 = [(x, v, SEA + 1.2) for v in y]; tube('rope', P3, np.where(k, r, .5), cor, 14); tube('rope', P3, np.where(k, .5, r), white, 14)


def swimmer(p, cap, suit):
    """a small person that lies in the water, looks up (+y); arms are parts of their own"""
    skin = matte('skin', '#c98a63', .45); part(p); ball('head', (0, 14.2, 0), 3.7, cap, (1, 1.12, .9)); ball('chest', (0, 5, -.6), 5.6, skin, (1.02, 1.15, .5)); ball('hip', (0, -4, -.8), 4.4, suit, (.95, 1.35, .55)); part(p + '_l'); tube('leg', [(2.2, -7, -1), (2.7, -14, -1), (2.4, -20, -1.2), (3, -23.5, -1.2)], [2.2, 1.8, 1.2, .8], skin); part(p + '_r'); tube('leg', [(-2.2, -7, -1), (-2.7, -14, -1), (-2.4, -20, -1.2), (-3, -23.5, -1.2)], [2.2, 1.8, 1.2, .8], skin)
    for q, sx in (('_a', 5.2), ('_b', -5.2)): part(p + q); tube('arm', [(sx, 8, 0), (sx * 1.18, 13, .5), (sx * .95, 18.5, .4), (sx * .8, 23, .2)], [1.7, 1.5, 1.1, .8], skin); ball('hand', (sx * .78, 23.6, .2), 1.3, skin)
    part('')


def swim(p, x, y, z, a, f, k=1., show=True, arms=None):
    """the person p at x, y, looks to a; f = how many strokes"""
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); sw = 4 * math.sin(2 * math.pi * f); move(p, a=a + sw * .5, x=x, y=y, z=z, show=show)
    for q, sx, g in (('_a', 5.2, 0.), ('_b', -5.2, .5)): v = math.cos(2 * math.pi * (f + g)) if arms is None else arms; X, Y = sx * c + 8 * s, -sx * s + 8 * c; move(p + q, a=a, about=(sx, 8), x=x + X - sx, y=y + Y - 8, z=z + (2.5 if math.sin(2 * math.pi * (f + g)) < 0 else -1.5) * (arms is None), k=(1, v if abs(v) > .12 else .12, 1), show=show)
    for q, g in (('_l', 1), ('_r', -1)): X, Y = -7 * s, -7 * c; move(p + q, a=a + g * 5 * math.sin(6 * math.pi * f) * (arms is None), about=(0, -7), x=x + X, y=y + Y + 7, z=z, show=show)


def build():
    ink = matte('ink', P['ink'], .8); psh(ink).inputs['Specular IOR Level'].default_value = .1; cor, white = gloss('coral', P['cor'], .12), gloss('white', '#f7f5ef', .12); block = grain(gloss('block', '#f8f6f0', .2), 90, .05); chrome = metal('chrome', (.9, .92, .94), .1)
    blue = gloss('blue', P.get('blue', '#1f58b8'), .12); f = floor_stuff(); part('pool')
    mesh('floor', [(-260, -150, DEEP), (260, -150, DEEP), (260, 150, DEEP), (-260, 150, DEEP)], [(0, 1, 2, 3)], f, 0); mesh('water', [(-260, -150, SEA), (260, -150, SEA), (260, 150, SEA), (-260, 150, SEA)], [(0, 1, 2, 3)], water(), 0); part('')
    tile = gloss('tile', '#2f9fb4', .1); dk = grain(matte('deck', '#e9dfcd', .7), 70, .08); picture(dk, 'deck.png'); stone = grain(matte('stone', '#f4eee2', .55), 70, .08)
    for s in (-1, 1):
        plate('deck', [rr(520, 180, .5, 0, s * (WALL + 98))], -9, 9, dk, .2); plate('edge', [rr(520, 9, 2, 0, s * (WALL + 3.6))], -8, 9.6, stone, 1.6, 4); plate('wall', [rr(520, 8, .5, 0, s * (WALL + 5.5))], DEEP - 2, -DEEP - 7, tile, .2)
    part('ropes')
    for x in (-168, -84, 0, 84, 168): rope(x, white, cor if not x else blue, not x); [(plate('hook', [rr(3, 7, .8, x, s * (WALL + 1.5))], 1., 1.6, chrome, .4)) for s in (-1, 1)]
    part('')
    for s, t, i, u in BLOCKS:
        x, y = X[i], u * 141.; plate('foot', [rr(58, 40, 6, x, y, 10)], 0, 12, cor, 1); plate('block', [rr(68, 53, 8, x, y, 12)], 10, 7, block, 1.8, 5)
        for q in (-1, 1): tube('bar', [(x + q * 25, y - u * 24, 12), (x + q * 25, y - u * 29, 11), (x + q * 25, y - u * 30.5, 6), (x + q * 25, y - u * 30.5, 0)], 1.5, chrome, 12)
        sign(s, x, y + 13, 16.9, 20, *(part('facts'), cor)[1:], .8, .2); put(t, x, y - 10.5, 21, 16.9, .8, ink, 'barlowsemicondensed_700', bevel=.2); part('')
    part('facts'); put('WED 17', 0, 199, 22, -.3, .9, ink, 'barlowsemicondensed_700', bevel=.2, gap=1.04); part('')
    # a life ring and two towels on the lower side
    part('ring'); q = np.linspace(0, 360, 97)
    for k in range(8): tube('buoy', [at(a, 17., 5.)[:3] for a in np.linspace(k * 45, k * 45 + 45, 14)], 5.4, white if k % 2 else cor, 20)
    tube('cord', [(*at(a, 23.6 + 1.2 * abs(math.sin(math.radians(a * 2))), 5)[:2], 5.) for a in q], .7, ink, 8); move('ring', y=-203); part('')
    for x, a, c in ((-72, 4, cor), (73, -5, ink)):
        cloth = matte('towel', '#f6efe2', .9, .5); plate('towel', [shift(rr(56, 26, 2), x, -200, a)], 0, 2.4, cloth, 1); [plate('stripe', [shift(rr(4.5, 25.6, .8, v, 0), x, -200, a)], 2.2, .5, c, .2) for v in (-20, -11, 11, 20)]
    part('beach'); BC = [white, cor, white, blue, white, gloss('sunny', '#f6b731', .1)]; u_, v_ = np.meshgrid(np.linspace(0, 2 * np.pi, 48, endpoint=False), np.linspace(0, np.pi, 25)); V = np.stack([np.sin(v_) * np.cos(u_), np.sin(v_) * np.sin(u_), np.cos(v_)], -1).reshape(-1, 3) * 15.; i, j = np.meshgrid(np.arange(24), np.arange(48), indexing='ij'); j2 = (j + 1) % 48; M_ = np.array(Matrix.Rotation(.6, 3, 'X')) if 'Matrix' in globals() else np.eye(3); mesh('beach', V @ M_.T, np.stack([i * 48 + j, (i + 1) * 48 + j, (i + 1) * 48 + j2, i * 48 + j2], -1).reshape(-1, 4), BC, 0, (j // 8).ravel()); part('')
    swimmer('one', cor, ink); swimmer('two', white, cor); foam = mat('foam', '#ffffff', .6, 0., Emission_Color='#eaffff', Emission_Strength=.25)
    part('wake'); R = np.random.default_rng(2)
    for i in range(46): u = (i / 46) ** .8; [ball('w', (s * (4 + 13 * u) + R.normal(0, .9), -10 - 52 * u + R.normal(0, 1.5), 0), 1.9 * (1 - u) ** .8 + .35, foam, (1.2, 1.6, .22), seg=10) for s in (-1, 1)]
    for i in range(26): ball('w', (R.normal(0, 3.4), -21 - abs(R.normal(0, 7)), 0), R.uniform(.6, 1.9), foam, (1.2, 1.2, .3), seg=10)
    for i in range(3): part(f'rings{i}'); w = W[f'mist{i}'] = mist(f'mist{i}', '#f2ffff', .95); lathe('wave', [(19.3, 0), (20., .4), (20.7, 0)], w, 120, 0)
    for i in range(22): part(f'drop{i}'); ball('d', (0, 0, 0), R.uniform(1., 2.5), foam, seg=12)
    part('')
    sky('#6fa8d8', '#dcebf5', .7); sun(334, 57, 4.4, (1, .95, .86), 1.2); lamp(330, 60, (2.5, 2.5), 9., (1, .97, .9), see='shine')


def pose(n):
    t = n.t; w = late(n, .1); d = W['time']; d.default_value = t * .55; W['skin'].default_value = t * .5; W['n0'].inputs['Location'].default_value = (.5 + .035 * t + .16 * w, .5 + .021 * t, 0); W['n1'].inputs['Location'].default_value = (.3 - .027 * t + .30 * w, .6 + .030 * t + .05 * w, 0)
    # one length in 30 seconds: up in the first half of the minute, down in the second
    L, x0 = 84., -198.; q = n.s / 30; up = q < 1; y = -L + 2 * L * q if up else L - 2 * L * (q - 1); a = 0. if up else 180.; turn = ease((n.s if up else n.s - 30) / .5)
    if turn < 1: a = a - 180 * (1 - turn)
    swim('one', x0, y, SEA + .6, a, t * .85); move('wake', a=a, x=x0, y=y, z=SEA + .5, k=(1, max(.15, turn), 1))
    u = n.new if n.i is not None else -9.; W['new'].default_value = ease((u + .02) / .3); W['bend'].default_value = .036 + .05 * abs(w) + .11 * math.exp(-((u - .25) / .3) ** 2)
    # the diver: runs over the deck, jumps from the fourth block, glides over the floor and away under the edge
    X4 = X[3]; k = [(-1.5, 150, 262, 19, 0), (-.72, 128, 160, 20, 0), (-.5, X4, 132, 30, 0), (-.25, X4, 100, 34, 1), (0., X4, 64, -6, 1), (.3, X4, 40, -22, 1), (1.9, X4, -150, -26, 1)]; T = [v[0] for v in k]; g = [float(np.interp(u, T, [v[j] for v in k])) for j in range(1, 5)]
    swim('two', g[0], g[1], g[2], 180. + 6 * (1 - g[3]), u * 1.6, show=-1.5 < u < 1.8, arms=1. if u > -.5 else None)
    for i in range(3): v = u - .16 * i; move(f'rings{i}', x=X4, y=58, z=SEA + .3, k=(.15 + 1.75 * v ** .75, .15 + 1.75 * v ** .75, max(.02, 1.6 * (1 - v / .85))) if v > 0 else 1., show=0 < v < .95); fade6(W[f'mist{i}'], .85 * (1 - ease(v / .9)))
    for i in range(22): r = np.random.default_rng(i); b, s, h = r.uniform(0, 360), r.uniform(22, 62), r.uniform(60, 130); v = u + .02; z = h * v - 190 * v * v; move(f'drop{i}', x=X4 + s * v * math.sin(math.radians(b)), y=60 + s * v * math.cos(math.radians(b)), z=SEA + z, show=v > 0 and z > -1)
    bw = late(n, .3); move('beach', x=199 + 13 * bw, y=-34 + 3 * math.sin(t * .9) + 26 * late(n, .5), z=SEA + 9, tip=60 * bw + 5 * math.sin(t * .7), toward=90, a=12 * math.sin(t * .4))
    move('ring', a=50 * late(n, .25), x=9 * late(n, .2), y=-203)


# ---------- for the watch (info_parts.py): the pool without its nets, without figures and without the shadow of the ropes; the swimmer, the diver, the ball and the drops as rows of small pictures.
# t of a layer = what is drawn: 1000 + k swimmer up, 1100 + k swimmer down (12 arm pictures a stroke), 1200 + k the diver runs (6), 1210 he glides, 1300 + k the ball rolls (-65 .. 65 degrees), 1400 + k the drops k / 10 seconds after the dive
APART = dict(live=('facts', 'rings*'), base=dict(clear=True, w=(0, -1, 1), lean=False), layers={
    'pool': dict(parts=('pool',), wide=1.1, t=2000.), 'poolr': dict(parts=('pool',), wide=1.1, t=2100.), 'ring': dict(parts=('ring',)), 'wake': dict(parts=('wake',), t=1000.),
    **{f'up{k}': dict(parts=('one', 'one_*'), t=1000. + k) for k in range(12)}, **{f'down{k}': dict(parts=('one', 'one_*'), t=1100. + k) for k in range(12)}, **{f'run{k}': dict(parts=('two', 'two_*'), t=1200. + k) for k in range(6)}, 'glide': dict(parts=('two', 'two_*'), t=1210.),
    **{f'ball{k}': dict(parts=('beach',), t=1300. + k) for k in range(14)}, **{f'drops{k}': dict(parts=('drop*',), t=1400. + k) for k in range(7)}})
if 'ONLY' in globals():
    pose_film = pose

    def pose(n):
        k = int(round(n.t)); m = bpy.data.materials['floor'].node_tree
        for q in [q for q in m.links if q.to_socket.name == 'Emission Strength']: m.links.remove(q)
        psh(bpy.data.materials['floor']).inputs['Emission Strength'].default_value = .16      # what the nets give everywhere
        if k < 1000: n.t = 36.; pose_film(n); W['bend'].default_value = .03; return
        n.t = 36.; pose_film(n); W['bend'].default_value = .03
        if k in (2000, 2100): move('ropes', show=k == 2100)
        elif k < 1200: swim('one', -198., 0., SEA + .6, 0. if k < 1100 else 180., (k % 100) / 12.); move('wake', a=0, x=-198., y=0, z=SEA + .5)
        elif k < 1300: swim('two', X[3], 20., 20., 180., (k % 100) / 6., show=True, arms=1. if k == 1210 else None)
        elif k < 1400: move('beach', x=199, y=-34, z=SEA + 9, tip=-65. + 10 * (k % 100), toward=90)
        else:
            v = (k % 100) / 10 + .05
            for i in range(22): r = np.random.default_rng(i); b, s, h = r.uniform(0, 360), r.uniform(22, 62), r.uniform(60, 130); z = h * v - 190 * v * v; move(f'drop{i}', x=X[3] + s * v * math.sin(math.radians(b)), y=60 + s * v * math.cos(math.radians(b)), z=SEA + z, show=z > -1)
