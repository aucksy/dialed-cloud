"""CLAY COURT: a red clay court from straight above. A tennis court has four service boxes and the time has four figures: each figure stands in its own box in white court paint. Two players keep a rally going, one stroke each second. At the new minute one of them serves an ace. The wrist swings the evening sun."""
exec(compile(open(os.path.join(HERE, 'info_w3_kit.py'), encoding='utf8').read(), 'info_w3_kit.py', 'exec'), globals())
LEAN, SWING, GLOW, EXP = 5., 46., 0., .15
Q = [dict(green='#12392c', pale='#fbf3e2', a='#fffdf6', b='#f5bf2e', shade='#1a4a38'), dict(green='#5a2d1c', pale='#fbf3e2', a='#fffdf6', b='#f08a5d', shade='#6e3a24'), dict(green='#16283c', pale='#fbf6ea', a='#fffdf6', b='#f2c230', shade='#1e3a56'), dict(green='#39404a', pale='#fbf3e6', a='#fffdf6', b='#8fb7c9', shade='#4a525e')][look]
F, H = {}, 54.
XS = [-26, 44, 52, -38, 10, -48, -44, 30, 38, 6]                                       # where each stroke is hit, from left to right


def dusty(m):
    wipe(m, (0, 1)); g = m.node_tree.nodes['wipe']; c, t, r, u = node(m, 'NewGeometry'), node(m, 'TexNoise'), node(m, 'MapRange'), node(m, 'Math', operation='MULTIPLY'); t.inputs['Scale'].default_value, t.inputs['Detail'].default_value = 30., 5.; link(m, c.outputs['Position'], t.inputs['Vector']); link(m, t.outputs[0], r.inputs[0]); r.inputs[1].default_value, r.inputs[2].default_value, r.inputs[3].default_value, r.inputs[4].default_value = .32, .48, .6, 1.; link(m, g.outputs[0], u.inputs[0]); link(m, r.outputs[0], u.inputs[1]); link(m, u.outputs[0], psh(m).inputs['Alpha']); return m


def build():
    g = mat('clay', '#c4623a', .92, 0.); picture(g, 'ground.png'); h = photo(g, 'height.png', True); bump(g, h.outputs[0], .016, .6); plate('ground', [disc(262)], -4, 4, g, .1)
    w = [dusty(matte(f'paint{k}', '#fffcf2', .7)) for k in range(3)]; kw = dict(font='barlowsemicondensed_700', thick=.12, bevel=.05)
    for t, x, y in (('1', -40.5, 60), ('0', 40.5, 60), ('0', -40.5, -60)): word(t, x, y, .2, 99, w[0], **kw)
    part('old'); word('8', 40.5, -60, .2, 99, w[1], **kw); part('new'); word('9', 40.5, -60, .2, 99, w[2], **kw); part(''); word('WED 17 JUN', 0, 138.5, .2, 18.5, w[0], gap=1.06, **kw); word('LUNCH 12:30', 0, -138.5, .2, 18.5, w[0], gap=1.06, **kw)
    wh, post, mesh_ = mat('tape', '#ffffff', .5, 0., Emission_Color='#fff8ea', Emission_Strength=.25), gloss('post', Q['green'], .2), matte('net', '#15201c', .7)                                # the net, with every thread
    for i in range(61): x = -114 + 3.8 * i; tube('v', [(x, 0, .5), (x, 0, 15.)], .22, mesh_, 5)
    for i in range(5): tube('h', [(-114, 0, 1 + 3.2 * i), (114, 0, 1 + 3.2 * i)], .22, mesh_, 5)
    plate('band', [rr(229, 4.2, 1.)], 14, 2.6, wh, .6); plate('strap', [rr(3.2, 1.6, .5)], .5, 15, wh, .4); [lathe('post', [(0, 18), (2.2, 18), (2.9, 17), (2.9, 0)], post, 32, xy=(x, 0)) for x in (-116, 116)]
    gr, fr, pale = grain(gloss('board', Q['green'], .3), 40, .06), gloss('frame', Q['pale'], .25), matte('pale', Q['pale'], .5)                 # the boards beside the court
    for s, t, x, y in (('steps', '6432', -160, 78), ('heart', '68', -160, -78), ('sun', '21°', 160, 78), ('battery', '78', 160, -78)):
        plate('frame', [rr(82, 62, 5, x, y)], 3, 6, fr, 1.2); plate('board', [rr(77, 57, 3.5, x, y)], 3.6, 6, gr, .5); part('steps' if s == 'steps' else ''); sign(s, x, y + 14, 9.5, 24, pale, .6, .15); word(t, x + (2 if '°' in t else 0), y - 13, 9.6, 22, pale, 'barlowsemicondensed_700', .2, .08); part('')
        for q in (-1, 1): plate('foot', [rr(4, 70, 1, x + q * 30, y)], 0, 3.4, post, .5)
    skin = [matte(f'skin{k}', c, .5) for k, c in enumerate(('#c98a62', '#8a5638', '#b97a55'))]; white, yellow = matte('white', Q['a'], .6, .2), matte('yellow', Q['b'], .6, .2); shoe, hair, hair2 = matte('shoe', '#ffffff', .5), matte('hair', '#2c1d15', .6), matte('hair2', '#6b4326', .6); frame, grip = gloss('racket', '#22372f', .2), matte('grip', '#f4ead6', .6)
    strings = matte('strings', '#fffdf4', .6); psh(strings).inputs['Alpha'].default_value = .38; green = matte('kid', Q['shade'], .6, .2); navy = matte('navy', '#1f2c3a', .6)
    F['a'] = Fig('a', [skin[0], white, green, white, shoe, hair, frame, strings]); F['b'] = Fig('b', [skin[1], yellow, white, yellow, shoe, hair, frame, strings]); F['k1'], F['k2'] = Fig('k1', [skin[2], green, white, white, shoe, hair2, frame, grip]), Fig('k2', [skin[0], green, white, white, shoe, hair, frame, grip]); F['u'] = Fig('u', [skin[2], navy, matte('linen', '#e9dfc8', .6), white, shoe, hair, frame, grip])
    wd = wood('teak', '#a8703c', '#d9a468', 90, 1.2, .3); cx = -148                                                                                    # the high chair of the umpire and the bench under the parasol
    for x in (-12, 12):
        for y in (-10, 10): tube('leg', [(cx + x * 1.25, y * 1.3, 0), (cx + x * .85, y, 28)], 1.3, wd, 8)
    plate('seat', [rr(24, 24, 2, cx, 0)], 27, 2.4, wd, .6); plate('back', [rr(3, 25, 1, cx - 11.5, 0)], 29, 15, wd, .6); [plate('arm', [rr(20, 2.6, 1, cx + 1, s * 11.5)], 36, 1.6, wd, .5) for s in (-1, 1)]; [tube('step', [(cx + 16 - .3 * k, -7, 5 + 6 * k), (cx + 16 - .3 * k, 7, 5 + 6 * k)], 1.1, wd, 8) for k in range(4)]
    [plate('slat', [rr(3.4, 48, .8, 143 + 4.4 * k, 0)], 11, 1.8, wd, .4) for k in range(4)]; [plate('bl', [rr(14, 3, .6, 150, s * 18)], 0, 11, wd, .4) for s in (-1, 1)]; plate('towel', [rr(15, 11, 1.5, 149.5, -15)], 12.8, 1.6, yellow, .6); plate('bag', [rr(11, 15, 4, 150, 15)], 12.8, 8, green, 2.5)
    part('shadeX'); k = 16; V = [(174, 12, 34)]; R_ = 25.
    for r_, z in ((.35, 32.8), (.7, 29.8), (1., 25.5)): V += [(174 + R_ * r_ * (1 if j % 2 == 0 else .965) * math.cos(j * math.pi / k), 12 + R_ * r_ * (1 if j % 2 == 0 else .965) * math.sin(j * math.pi / k), z) for j in range(2 * k)]
    Fc = [(0, 1 + j, 1 + (j + 1) % (2 * k), 0) for j in range(2 * k)]; slot = [(j // 4) % 2 for j in range(2 * k)]
    for q in (0, 1): Fc += [(1 + q * 2 * k + j, 1 + (q + 1) * 2 * k + j, 1 + (q + 1) * 2 * k + (j + 1) % (2 * k), 1 + q * 2 * k + (j + 1) % (2 * k)) for j in range(2 * k)]; slot += [(j // 4) % 2 for j in range(2 * k)]
    Fc = Fc[2 * k:]; slot = slot[2 * k:]; mesh('parasol', V, Fc, [green, matte('cream', '#f7ecd2', .6, .2)], 12, slot); lathe('cap', [(0, 36), (2, 35.6), (9.6, 32.6), (9.6, 32)], green, 32, xy=(174, 12)); ball('knob', (174, 12, 36.5), 1.7, fr); part('')
    part('ball'); ball('ball', (0, 0, 0), 4.2, matte('felt', '#e4f23c', .6, .3)); part(''); sun(290, 32, 5.1, (1, .90, .74), 1.1); sky('#9aa9c0', '#c4d0e2', .60)


def racket(d, nrm):
    """a racket in the right hand: d = where its head points, nrm = where its strings look"""
    def f(h, W, D):
        a, n = _unit(D(d)), _unit(D(nrm)); n = _unit(n - a * (a @ n)); s = np.cross(a, n); m = h[1]; c = m + a * .36 * H; return [_limb(m - a * .05 * H, m + a * .24 * H, .020 * H, .016 * H, 6), _ring(c, a * .135 * H, s * .105 * H, .013 * H, 6), _ell(c, a * .130 * H, s * .100 * H, n * .004 * H, 7)]
    return f


WAIT = dict(pel=(0, -.03, .45), chest=(0, .09, .73), head=(0, .15, .85), lf=(-.15, .02, .03), rf=(.15, .02, .03), lh=(-.02, .26, .56), rh=(.05, .22, .52))
BACK = dict(pel=(0, 0, .46), chest=(.02, .04, .76), head=(0, .09, .88), tw=75, htw=40, lf=(-.10, .18, .03), rf=(.10, -.14, .03), lh=(.10, .30, .66), rh=(.34, -.22, .62))
HIT = dict(pel=(0, .04, .46), chest=(.02, .12, .76), head=(0, .17, .88), tw=5, htw=0, lf=(-.10, .22, .03), rf=(.10, -.16, .05), lh=(-.24, .12, .66), rh=(.28, .28, .58))
OVER = dict(pel=(0, .06, .48), chest=(.0, .13, .78), head=(0, .18, .90), tw=-65, htw=-20, lf=(-.10, .20, .03), rf=(.06, -.18, .09), lh=(-.24, .0, .62), rh=(-.20, .22, .88))
TOSS = dict(tw=60, htw=40, pel=(0, 0, .47), chest=(.02, -.02, .78), head=(0, .02, .91), lh=(-.04, .22, 1.10), rh=(.26, -.20, .86), lf=(-.08, .14, .03), rf=(.08, -.14, .03))
SMASH = dict(tw=-5, pel=(0, .10, .54), chest=(0, .17, .84), head=(-.02, .2, .96), lh=(-.14, .16, .62), rh=(.12, .30, 1.20), elbow=(0, 0, 1), lf=(-.08, .16, .08), rf=(.08, -.22, .22))
SWG = [(-.30, WAIT, (-.35, .6, .7), (1, 0, .1)), (-.16, BACK, (.55, -.8, .3), (0, 1, 0)), (0., HIT, (1, .12, .05), (0, 1, .1)), (.18, OVER, (-.6, -.3, .7), (0, 1, .2)), (.48, WAIT, (-.35, .6, .7), (1, 0, .1))]
SRV = [(-.85, WAIT, (-.35, .6, .7), (1, 0, .1)), (-.40, TOSS, (.2, -.5, .9), (1, 0, 0)), (-.13, TOSS, (.3, -.7, -.5), (1, 0, 0)), (0., SMASH, (.05, .3, 1.), (0, 1, 0)), (.20, OVER, (-.5, .3, -.8), (0, 1, .2)), (.7, WAIT, (-.35, .6, .7), (1, 0, .1))]


def swing(S, t):
    for (t0, P0, d0, n0), (t1, P1, d1, n1) in zip(S, S[1:]):
        if t <= t1: k = ease((t - t0) / (t1 - t0)); return blend(P0, P1, k), _V(*d0) * (1 - k) + _V(*d1) * k + 1e-4, _V(*n0) * (1 - k) + _V(*n1) * k + 1e-4
    return S[-1][1:]


def player(f, n, side):
    """side 0: below, strikes at even seconds; 1: above, at odd seconds"""
    t = n.t; k = int(math.floor((t + .5 - side) / 2 + .25)) * 2 + side; k = k if t < k + .5 else k + 2; dt = t - k; x1, x0 = XS[k % 10], XS[(k - 2) % 10]; S = SWG; film_ = n.i is not None; hand_ = 17. if side == 0 else -17.; y = (-196, 196)[side]
    if film_ and side == 0 and 58.5 < t < 61.2: S, k, dt = SRV, 60, t - 60; x1, x0 = XS[0], XS[8]
    if film_ and side == 1 and 58.4 < t < 61.5: dt = -.9; x1 = x0 = XS[9 if t < 59.5 else 1]; x1 += 14 * ease((t - 60.1) / .2) * (1 - ease((t - 60.7) / .5))
    q = ease((dt + 1.45) / 1.2) if S is SWG else ease((dt + 1.6) / .7); X = mix(x0, x1, q) - hand_; P, d, nr = swing(S, dt); go = math.sin(math.pi * q) * min(1., abs(x1 - x0) / 30)
    if 0 < q < 1 and dt < -.2: s = math.sin(t * 15); P = blend(P, {**P, 'lf': (-.14 + .05 * s, .12 * s, .05 + .06 * max(0, s)), 'rf': (.14 + .05 * s, -.12 * s, .05 + .06 * max(0, -s))}, go)
    P = {**P, 'elbow': P.get('elbow', (0, -1, -.3))}; F[f].put(body(X, y, 0 if side == 0 else 180, H, P, 'cap' if side == 0 else 'hair', tool=racket(d, nr)))


def ball_at(n):
    t = n.t; k = int(math.floor(t)); q = t - k; side = k % 2; A, B = (XS[k % 10], XS[(k + 1) % 10]); ya, yb = (-190, 190) if side == 0 else (190, -190)
    if n.i is not None:
        if 58 <= t < 60:
            if t < 59.2: q = t - 58; return mix(XS[8], 70, q), mix(-190, 212, q), 3.4 + 60 * q * (1.1 - q), t < 59.05
            q = t - 59.2; return XS[0] - 8, -192, 26 + 120 * q * (.95 - q), t > 59.3
        if 60 <= t < 62: q = (t - 60) / .5; return mix(XS[0] - 8, -62, q), mix(-192, 108, q), max(3.4, 42 * (1 - q)) if q < 1 else 3.4 + 40 * (q - 1) * (1.9 - q), q < 1.55
    b = .74; z = 15 * (1 - q / b) + 78 * (q / b) * (1 - q / b) if q < b else 62 * (q - b) * (1.25 - q); return mix(A, B, q), mix(ya, yb, q), 3.4 + max(0., z), True


def pose(n):
    bx, by, bz, on = ball_at(n); move('ball', x=bx, y=by, z=bz, show=on); player('a', n, 0); player('b', n, 1); tw = mix(0, 26, .5 + .5 * math.sin(math.pi * (n.t + .5)))
    KID = dict(pel=(0, -.06, .22), chest=(0, .10, .46), head=(0, .17, .58), lf=(-.08, .14, .03), rf=(.10, -.10, .03), lh=(-.08, .24, .26), rh=(.10, .24, .26)); a = 16 * by / 181
    F['k1'].put(body(-124, 12, 90 - a, 37, {**KID, 'tw': -a * .5}, 'cap')); F['k2'].put(body(124, -13, 270 + a, 37, {**KID, 'tw': a * .5}, 'cap'))
    F['u'].put(body(-147, 0, 90 - a * 1.6, 42, dict(pel=(0, -.08, .09), chest=(0, -.08, .40), head=(0, -.04, .53), lf=(-.08, .24, -.16), rf=(.08, .24, -.16), lh=(-.13, .14, .18), rh=(.13, .14, .18)), 'brim', z=28)); move('shadeX', a=1.5 * math.sin(n.t * .8) + 8 * late(n, .2), about=(174, 12))
    w = bpy.data.materials; v = mix(-125, 5, ease((n.new - .05) / .35)); cut(w['paint0'], -9999); cut(w['paint1'], v if n.new > 0 else -9999, 1); cut(w['paint2'], v if n.new < .45 else 9999, -1); move('old', show=n.new < .45); move('new', show=n.new > 0)
