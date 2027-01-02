"""ABOVE THE CLOUDS: the nose of an aeroplane before sunrise. Under you a sea of clouds, and thin mint light on the glass writes the time, the steps (a tape that runs) and the day.
THE HORIZON STAYS LEVEL when the wrist turns: the whole world rolls behind the writing."""
exec(open(os.path.join(HERE, 'info_w1kit.py'), encoding='utf8').read(), globals())
LEAN, SWING, GLOW, EXP = 0., 0., .34, 0.
HOR, CY, F_ = -66., 36., 'sairasemicondensed_600'; BANK = 24.
MINT = ['#a8ffd6', '#bdfff0', '#ffffff', '#9dffd0'][look]


def rod(P, w=1.8):
    """a thin line of light through these points"""
    o = []
    for (a, b), (c, d) in zip(P, P[1:]): L = math.hypot(c - a, d - b); o.append(shift(rr(w, L + w * .8, w * .45), (a + c) / 2, (b + d) / 2, math.degrees(math.atan2(c - a, d - b))))
    return o


def rods(n, L, z, m, w=1.8):
    for i, P in enumerate(L): plate(n, [P_ for P_ in rod(P, w)][:1] if len(P) == 2 else rod(P, w), z + i * .002, .3, m, .05)


def build():
    sky('#000000', '#000000', 0.)
    for p, z in (('sky', -9), ('far', -7), ('mid', -5), ('near', -3)): part(p); flat(p, 620, 620, 0, 0, z, film_(p, p + '.png', None if p == 'sky' else p + '_a.png', 620))
    m, soft_, warm = light('mint', MINT, 1.5), light('mint2', MINT, .95), light('trail', '#ffd8bf', .95); new = light('mintnew', MINT, 1.5)
    h, o_ = bare('halo'); x = node(h, 'MixShader'); e = node(h, 'Emission'); e.inputs[0].default_value = hexc('#1c1c44'); link(h, tex(h, 'halo.png', 620, 620, 0, 0, True).outputs[0], x.inputs[0]); link(h, node(h, 'BsdfTransparent').outputs[0], x.inputs[1]); link(h, e.outputs[0], x.inputs[2]); link(h, x.outputs[0], o_); part(''); flat('halo', 620, 620, 0, 0, -1, h)
    part('jet'); plate('jet', [[(0, .9), (0, -.9), (-150, -2.1), (-150, 2.1)]], -8.5, .2, warm, .02); part('')
    part('hor'); rods('hor', [[(s * 116, HOR), (s * 168, HOR)] for s in (1, -1)] + [[(s * 116, HOR), (s * 116, HOR - 7)] for s in (1, -1)], 0, m, 1.9); part('')
    rods('wing', [[(-50, HOR), (-16, HOR)], [(16, HOR), (50, HOR)], [(-16, HOR), (-16, HOR - 6)], [(16, HOR), (16, HOR - 6)]], 1, m, 2.3); plate('dot', [disc(4.6, 0, HOR, 40), disc(2.5, 0, HOR, 40)], 1, .3, m, .05)
    part('told'); T('10:08', 0, CY, 2, 92, m, F_, gap=.94, grow=.5); part('tnew'); T('10:09', 0, CY, 2, 92, new, F_, gap=.94, grow=.5); part('')
    # the day, as the heading
    T('WED 17 JUN', 0, 169, 2, 20.5, m, F_); plate('caret', [[(0, 137), (-5.5, 128), (5.5, 128)]], 2, .3, m, .05)
    for i in range(-9, 10): part(f'h{i}'); plate('tick', [rr(1.7, 10 if i % 3 == 0 else 6, .6, i * 11, 145 if i % 3 == 0 else 143)], 2, .3, soft_, .05)
    # two tapes
    part('')
    for s, name, val in ((-1, 'steps', '6,432'), (1, 'sun', '21°')):
        x0, x1 = s * 151, s * 217; part(''); sign(name, s * 176, CY + 92, 2, 25, m, .3, .05); w = 1.8
        plate('box', [[(s * 146, CY), (s * 155, CY + 15.5), (x1, CY + 15.5), (x1, CY - 15.5), (s * 155, CY - 15.5)], [(s * 148.4, CY), (s * 155.8, CY + 13.7), (x1 - s * w, CY + 13.7), (x1 - s * w, CY - 13.7), (s * 155.8, CY - 13.7)]], 2, .3, m, .05)
        part('val' + name); T(val, s * 186, CY, 2, 16.6 if s < 0 else 18.5, m, F_)
        for i in range(-7, 8):
            part(f'{name}{i}'); big = i % 2 == 0; plate('tick', [rr(11 if big else 6, 1.7, .6, s * (151 + (5.5 if big else 3)), 0)], 2, .3, soft_, .05)
            if big: t = f'{6400 + 50 * i:,}' if s < 0 else f'{21 + i // 2}°'; T(t, s * 168, 0, 2, 13, soft_, F_, 'RIGHT' if s < 0 else 'LEFT')
    part(''); fact('heart', '68', -112, -122, 2, 19.5, m, F_); fact('battery', '78%', 0, -122, 2, 19.5, m, F_); fact('drop', '10%', 112, -122, 2, 19.5, m, F_); fact('event', 'Lunch 12:30', 0, -164, 2, 19.5, m, F_)


def pose(n):
    a = -BANK * n.w; c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); t = (n.i or 0) / 20
    for p, v in (('sky', 0.), ('far', .004), ('mid', .013), ('near', .034)): k = math.exp(v * t); d = HOR * (1 - k); move(p, a, d * s, d * c, k=k)
    move('hor', a); new = n.new; move('told', show=new < 0); move('tnew', show=new >= 0)
    for m in ('mint', 'mintnew'): pass
    shine(bpy.data.materials['mintnew'], 1.5 + 2.2 * math.exp(-max(0, new) / .22) * (new >= 0))
    f = (n.s % 1) if n.i is not None else .4
    for i in range(-9, 10): move(f'h{i}', x=-11 * 3 * ((n.s / 3) % 1), show=abs(i * 11 - 33 * ((n.s / 3) % 1)) < 99)
    for name, s, v in (('steps', -1, (n.steps - 6400) / 50), ('sun', 1, 0.)):
        for i in range(-7, 8):
            y = (i - v) * 17.5
            if name == 'sun': y = (i - 0.) * 17.5
            move(f'{name}{i}', y=CY + y, show=17 < abs(y) < 76 if i % 2 == 0 else 17 < abs(y) < 80)
    say('valsteps', f'{n.steps:,}'); q = (new + 2.6) / 5.; move('jet', 72, -190 + 420 * q, 88 + 136 * q, k=(.3 + .7 * ease(q * 2), 1, 1), show=n.i is not None and 0 < q < 1)
    for o in of('jet'): o.matrix_world = Matrix.Translation(Vector((-190 + 400 * q, 96 + 90 * q, 0)) * U) @ Matrix.Rotation(math.atan2(90, 400), 4, 'Z') @ Matrix.Scale(.25 + .75 * ease(q * 1.6), 4, Vector((1, 0, 0))) @ _first[o.name]
