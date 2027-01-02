"""BOUNDARY: a cricket ground from straight above in low evening sun. The time is painted white on the mown grass, left and right of the clay pitch. A batsman hits, the red ball runs to the rope and a fielder runs after it. The score boards with their hung number plates are the facts. At the new minute a six flies into the crowd and the umpire lifts both arms. The wrist swings the sun and all shadows."""
exec(compile(open(os.path.join(HERE, 'info_w3_kit.py'), encoding='utf8').read(), 'info_w3_kit.py', 'exec'), globals())
LEAN, SWING, GLOW, EXP = 5., 46., 0., .15
Q = [dict(board='#1d2b24', tin='#f7f3e6', ink='#17201c', stand='#e6dcc6', crowd=('#f4efe2', '#e9b04a', '#2f5d8c', '#d9593f', '#f6d9c2', '#8fb7c9')), dict(board='#23303f', tin='#f5f1e6', ink='#16202c', stand='#dfe0dc', crowd=('#ffffff', '#3b6ea5', '#f0c15a', '#e8e0d0', '#7fb0a0', '#c96a5a')), dict(board='#3a2a20', tin='#f7efdc', ink='#2a1c14', stand='#ead9b8', crowd=('#ffffff', '#d98b3a', '#7a4a30', '#c94a3a', '#f0dcc0', '#8a9a60')), dict(board='#20242a', tin='#f2f2ec', ink='#1a1d22', stand='#d8dcdc', crowd=('#ffffff', '#4a90a0', '#f2c260', '#e07a60', '#e8e4da', '#5a6e90'))][look]
AX, AY, EE = 236., 113., 2.6
HUNG = []
FIELD = [(0, 93, 180), (24, 96, 190), (-62, 86, 150), (-152, 80, 130), (78, 88, 205), (168, 73, 235), (-168, -75, 60), (-92, -86, 40), (166, -76, 300)]      # those who wait: x, y, where they look
F = {}


def oval(d=0., n=240):
    t = np.linspace(0, 2 * math.pi, n, endpoint=False); c, s = np.cos(t), np.sin(t); return [(float(x), float(y)) for x, y in zip((AX + d) * np.sign(c) * np.abs(c) ** (2 / EE), (AY + d) * np.sign(s) * np.abs(s) ** (2 / EE))]


def paint(m):
    """white paint on grass: a little green comes through"""
    wipe(m); g = m.node_tree.nodes['wipe']; c, t, r, u = node(m, 'NewGeometry'), node(m, 'TexNoise'), node(m, 'MapRange'), node(m, 'Math', operation='MULTIPLY'); t.inputs['Scale'].default_value, t.inputs['Detail'].default_value = 38., 4.; link(m, c.outputs['Position'], t.inputs['Vector']); link(m, t.outputs[0], r.inputs[0]); r.inputs[1].default_value, r.inputs[2].default_value, r.inputs[3].default_value, r.inputs[4].default_value = .34, .50, .55, 1.; link(m, g.outputs[0], u.inputs[0]); link(m, r.outputs[0], u.inputs[1]); link(m, u.outputs[0], psh(m).inputs['Alpha']); return m


def build():
    g = mat('grass', '#4b8a33', .85, 0., Sheen_Weight=.15); photo_ = picture(g, 'ground.png'); noise(g, 55, 4., (1.6, .5, 1), .012, .5); plate('ground', [disc(262)], -4, 4, g, .1)
    w = [paint(matte(f'paint{k}', '#fffdf4', .7)) for k in range(3)]; kw = dict(font='barlowsemicondensed_700', thick=.12, bevel=.05)
    word('10', -111, 0, .2, 116, w[0], wide=172, **kw); word('0', 67, 0, .2, 116, w[0], **kw); part('old'); word('8', 157, 0, .2, 116, w[1], **kw); part('new'); word('9', 157, 0, .2, 116, w[2], **kw); part('')
    tube('rope', [(x, y, 2.) for x, y in oval()], 2.3, grain(matte('rope', '#fffaf0', .6), 60, .5, .01), 10, True)
    st_ = [grain(matte(f'step{k}', tuple(hexc(Q['stand'])[i] * b for i in range(3)), .75), 40, .2) for k, b in enumerate((.70, .80, .90))]; big = [(300 * c, 300 * s) for c, s in [(math.cos(t), math.sin(t)) for t in np.linspace(0, 2 * math.pi, 180, endpoint=False)]]
    for k in range(8): plate(f'tier{k}', [big, oval(13 + 13 * k)], -2, 5 + 1.6 * k, st_[1 + k % 2], .5)
    crowd()
    bm, fr, tin, ink = grain(matte('board', Q['board'], .55), 30, .2), gloss('frame', '#f4ecd8', .2), gloss('tin', Q['tin'], .18), matte('ink', Q['ink'], .5); dark = metal('hook', STEEL, .3)
    for s in (1, -1):
        plate('frame', [rr(226, 92, 7, 0, s * 167)], 15, 4., fr, 1.); plate('board', [rr(219, 85, 4, 0, s * 167)], 15.5, 4.2, bm, .3)
        for x in (-88, 88): plate('leg', [rr(6, 6, 1, x, s * 128)], 0, 16, fr, .5)
    r = np.random.default_rng(3)
    def hang(t, x, y, cap=18.5, w=18., p=None):
        for i, c in enumerate(t):
            if c == ' ': x += w * .55; continue
            W = {':': .55, '°': .7, '%': 1.15, '1': 1.}.get(c, 1.) * w; X = x + W / 2; part(f'hung{len(HUNG)}'); HUNG.append((X, y)); a = r.uniform(-1.6, 1.6); plate('tin', [shift(rr(W - 1.6, cap + 8.5, 1.6), X, y, a)], 20.4, 1., tin, .35, 2); word(c, X, y - .4, 21.5, cap, ink, 'barlowsemicondensed_700', .1, .05, a=a, wide=W - 3)
            for q in (-1, 1): ball('pin', (X + q * W * .28, y + cap / 2 + 2.6, 21.5), .8, dark, seg=8)
            x += W; part('')
        return x
    pale = matte('pale', '#f6efdd', .5); sg = lambda n, x, y: sign(n, x, y, 19.9, 23, pale, .7, .15)
    def fact(s, t, x, y, p=None): sg(s, x + 12, y); hang(t, x + 27, y, 21.5, 20., p)
    hang('WED 17 JUN', -93, 184, 21.5, 20.); fact('sun', '21°', -97, 147); fact('drop', '10%', 16, 147); fact('steps', '6432', -97, -147, 'steps'); fact('heart', '68', 22, -147); fact('battery', '78', -97, -184); fact('mail', '2', 22, -184)
    skin, shoe = matte('skin', '#a8704a', .5), matte('shoe', '#ffffff', .5); wh, wh2, cap = matte('white', '#fffdf6', .6, .2), matte('white2', '#f3efe2', .6, .2), matte('cap', '#ecd9a8', .6); bat1, pad = matte('blue', '#2d5f97', .55), matte('pad', '#fffdf6', .5); wd = mat('willow', '#e6c48c', .45)
    team = [skin, wh, wh2, cap, shoe, shoe, wd, wd]; bats = [skin, bat1, pad, matte('helm', '#1f4673', .35), shoe, shoe, wd, mat('grip', '#22262c', .5)]; ump = [skin, matte('coat', '#26313d', .6), matte('trou', '#2a2c30', .6), cap, matte('bl', '#222222', .5), shoe, wd, wd]
    blue = team[:3] + [matte('navycap', '#27456b', .5)] + team[4:]
    for k in range(len(FIELD)): F[k] = Fig(f'f{k}', team if k % 3 else blue)
    F['run'], F['bowl'], F['bat'], F['non'], F['ump'] = Fig('run', team), Fig('bowl', team), Fig('bat', bats), Fig('non', bats), Fig('umpire', ump)
    for s in (1, -1):
        for x in (-3, 0, 3): tube('stump', [(x, 65 * s, 0), (x, 65 * s, 13)], .8, wd, 8)
        tube('bail', [(-3.4, 65 * s, 13.4), (3.4, 65 * s, 13.4)], .6, wd, 8)
    part('ball'); ball('ball', (0, 0, 0), 3.7, gloss('leather', '#c81f1a', .25)); part(''); sun(302, 31, 5.0, (1, .90, .72), 1.2); sky('#8fa6c4', '#b9cbe2', .62)


def crowd():
    r = np.random.default_rng(11); cl = [matte(f'c{k}', c, .6) for k, c in enumerate(Q['crowd'])]; sk = [matte(f's{k}', c, .5) for k, c in enumerate(('#c98f68', '#8a5a3c', '#e0b08c', '#5f3e2a'))]; hr = [matte(f'h{k}', c, .6) for k, c in enumerate(('#2a1f1a', '#4a3324', '#f6f0e0', '#e9b04a', '#d9593f'))]; first = {}
    for k in range(8):
        o = oval(13 + 13 * k + 6.5, 2400); L = 0.; prev = o[0]
        for q in o[1:]:
            L += math.hypot(q[0] - prev[0], q[1] - prev[1]); prev = q
            if L < 10.5: continue
            L = r.uniform(-2, 1.); x, y = q
            if math.hypot(x, y) > 243 or (112 < abs(y) < 219 and abs(x) < 120) or r.random() < .16: continue
            z = 3 + 1.6 * k; a = math.degrees(math.atan2(-x * .35, -y)) + r.uniform(-20, 20); part(f'crowd{int((math.degrees(math.atan2(x, y)) % 360) // 12)}'); key = (int(r.choice(6, p=(.40, .12, .14, .09, .15, .10))), int(r.integers(4)), int(r.choice(5, p=(.36, .26, .22, .09, .07))))
            if key not in first:
                H = 23.; m = body(0, 0, 0, H, dict(pel=(0, 0, .22), chest=(0, .0, .52), head=(0, .02, .68), lf=(-.07, .26, .0), rf=(.07, .26, .0), lh=(-.10, .22, .30), rh=(.10, .22, .30)), 'brim' if key[2] > 1 else 'hair'); u = Fig('p', [sk[key[1]], cl[key[0]], cl[(key[0] + 2) % 6], hr[key[2]], hr[0], hr[key[2]], sk[0], sk[0]]); u.put(m); p = u.o; first[key] = p.data
            else: p = bpy.data.objects.new(f'{TAG}|p', first[key]); col.objects.link(p)
            p.matrix_world = Matrix.Translation(Vector((x, y, z)) * U) @ Matrix.Rotation(math.radians(-a), 4, 'Z')
    part('')


def blade(H, a):
    """a bat in both hands; a = its direction (right, forward, up)"""
    def f(h, W, D):
        m = (h[0] + h[1]) / 2; d = _unit(D(a)); n = _unit(np.cross(d, D((0, 1, 0)))); return [_limb(m - d * .07 * H, m + d * .10 * H, .020 * H, .020 * H, 7), _limb(m + d * .13 * H, m + d * .46 * H, .040 * H, .046 * H, 6, wide=n, k=1.25)]
    return f


STANCE = dict(pel=(0, -.03, .46), chest=(.05, .08, .73), head=(.02, .14, .86), tw=60, htw=60, lf=(-.02, .13, .03), rf=(.0, -.13, .03), lh=(.13, .15, .47), rh=(.15, .11, .44))
DRIVE = dict(pel=(0, .05, .46), chest=(.02, .14, .74), head=(0, .22, .86), tw=-35, htw=10, lf=(-.05, .26, .03), rf=(.05, -.18, .03), lh=(-.10, .34, .86), rh=(-.05, .36, .90))
BOWLED = dict(pel=(0, .05, .50), chest=(0, .20, .77), head=(0, .30, .86), tw=-40, lf=(-.05, .22, .03), rf=(.06, -.30, .16), lh=(-.20, -.10, .62), rh=(.02, .46, .58))
THROW = dict(tw=70, rh=(.24, -.16, 1.0), lh=(-.16, .26, .84), lf=(-.06, .14, .03), rf=(.07, -.14, .03))
H = 41.


def pose(n):
    u = (n.t + .4) % 6.; six = -.4 <= n.new < 5.6; hit = 1.; x0, y0 = 7., 53.                                     # one ball takes six seconds: bowled, hit, fetched, thrown back
    k = max(0., u - hit)
    if u < .45: bx, by, bz = mix(-6, -7, u / .45), mix(-112, -58, u / .45), 20 + 14 * ease(u / .45)
    elif u < hit: q = (u - .45) / .55; bx, by, bz = mix(-7, x0, q), mix(-50, y0, q), 4 + 30 * (1 - q) * abs(math.cos(q * 4.6))
    elif six: q = k / 1.35; bx, by, bz = mix(x0, 196, min(q, 1.1)), mix(y0, 122, min(q, 1.1)), 9 + 560 * max(0, q * (1 - q))
    elif k < 2.1: q = 1 - (1 - k / 2.1) ** 1.6; bx, by, bz = mix(x0, 138, q), mix(y0, -90, q), 3.7 + 9 * abs(math.sin(q * 15)) * (1 - q)
    else: q = min(1., max(0., (k - 2.7) / .9)); bx, by, bz = mix(138, -4, q), mix(-90, -100, q), mix(16, 24, q) + 60 * q * (1 - q)
    move('ball', x=bx, y=by, z=max(3.7, bz), show=not (six and k > 1.32))
    for i, (x, y, a) in enumerate(FIELD):
        s = math.sin(n.t * .9 + i * 2.1); q = ease((u - .2) / .5) * (1 - ease((u - 2.6) / .8)); look_ = math.degrees(math.atan2(bx - x, by - y)); F[i].put(body(x + 1.2 * s, y + .8 * math.cos(n.t * .7 + i), mix(a, a + ((look_ - a + 180) % 360 - 180), .8 * ease((u - 1) / .5)), H, blend({}, READY, q), 'brim' if i % 3 else 'cap'))
    q = ease((k - .15) / 1.9) if not six else .25 * ease((k - .2) / 1.); back = ease((k - 3.6) / 1.2) if not six else 0.; q2 = q * (1 - back); X, Y = mix(74, 131, q2), mix(-88, -88, q2); going = (.15 < k < 2.05 and not six) or k > 3.6; P = blend(run(n.t * 1.55, .12), {}, 0. if going and q2 < .98 else 1.)
    if not six and 2.1 < k < 3.2: P = blend(THROW, dict(tw=-40, rh=(-.05, .36, .72), chest=(0, .12, .8), head=(0, .18, .92)), ease((k - 2.55) / .2))
    F['run'].put(body(X, Y, 275 if 2.1 < k < 3.3 or back > 0 else 92, H, P, 'brim'))
    q = min(1., u / .5); by2 = mix(-118, -66, q) if u < 5 else mix(-66, -118, ease(u - 5)); done = ease((u - .5) / .25) * (1 - ease((u - 1.3) / .4)); F['bowl'].put(body(-11, by2, 0, H, blend(blend(run(n.t * 1.7, .1), {}, ease((u - 1.2) / .4) * (1 - ease((u - 4.9) / .1))), BOWLED, done), 'cap'))
    s = ease((u - .84) / .22); r = s * (1 - ease((u - 2.6) / .8)); tap = .05 * math.sin(n.t * 6) * (1 - s); P = blend(STANCE, DRIVE, r); F['bat'].put(body(-4, 55, 180, H, P, 'cap', tool=blade(H, (mix(-.1, -.5, r), mix(.05 + tap, .75, r), mix(-1, .55, r)))))
    q = ease((u - 1.1) / 1.5) * (1 - ease((u - 3.2) / 1.6)) * (0 if six else .35); F['non'].put(body(12, -56 + 30 * q, 0, H, blend(run(n.t * 1.4) if 0 < q < .34 else {}, {}, 0), 'cap', tool=blade(H, (.3, .3, -.9))))
    up = ease((n.new - 1.35) / .35) * (1 - ease((n.new - 3.4) / .4)); F['ump'].put(body(0, -97, 0, H, blend(dict(lh=(-.05, .12, .52), rh=(.05, .12, .52)), ARMSUP, up), 'brim'))
    w = bpy.data.materials; v = mix(-70, 70, ease((n.new + .1) / .6)); cut(w['paint0'], -9999); cut(w['paint1'], v if n.new > -.1 else -9999, 1); cut(w['paint2'], v if n.new < .55 else 9999, -1); move('old', show=n.new < .55); move('new', show=n.new > -.1)
    for i in range(30): t = n.new - 1.25 - abs(i * 12 + 6 - 58) % 360 / 420; move(f'crowd{i}', z=.5 * abs(math.sin(n.t * 2 + i)) + 9 * max(0., math.sin(min(1., max(0., t / .5)) * math.pi)))
    for i, (x, y) in enumerate(HUNG): q = ease((n.new - .05 - .022 * i) / .42) if n.i is not None else 0.; move(f'hung{i}', tip=360 * q, toward=180, about=(x, y, 21), z=15 * math.sin(math.pi * q))
