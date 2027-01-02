"""MIXING DESK: the desk of a sound engineer from above, cream, walnut and brushed metal. Two meters with warm light show the heart and the way to the goal; five faders stand at the values of the day; the time is in the lit window. When the minute changes the last figure rolls and the faders greet it by themselves. The wrist throws the needles."""
PARTS = 'APART' in globals()                                                          # taken apart for the watch (info_parts.py)
LEAN, SWING, GLOW, EXP = 9., 34., .2, .5
APART = dict(live=('words', 'old', 'new'), base=dict(clear=True, w=(0, -1, 1), lean=False, behind=('win',)),
             layers=dict(win=dict(parts=('win',)), covers=dict(parts=('covers',), also=True), plain0=dict(parts=('plain0',)), plain1=dict(parts=('plain1',)), ledlit=dict(parts=('ledlit',)), leddark=dict(parts=('leddark',)), needle0=dict(parts=('needle0',)), caps=dict(parts=('cap?',), shade=True),
                         needle1=dict(parts=('needle1',)), **{f'cap{i}': dict(parts=(f'cap{i}',)) for i in range(5)}))
BODY, DARK = [('#f3ead6', '#1a1613'), ('#2b2d31', '#0e0f11'), ('#c3cdc6', '#16191a'), ('#c65a3a', '#1c1310')][look]
CAPS = ['#e4572e', '#f0a830', '#2f6fb2', '#3f8f6b', '#e9e4da']
#         word    number  place 0..1  x
STRIPS = [('SUN', '21°', .56, -136), ('RAIN', '10%', .10, -68), ('STEPS', '6432', .64, 0), ('BATT', '78', .78, 68), ('MAIL', '2', .22, 136)]
WX = (-135, -57, 57, 135); WY, WH = 27., 104.                                       # the window of the time
VU = ((-73, 128), (73, 128)); RO, GAP = 231., 0.


def cell(b, d, r, n=220):
    x0, x1, y0, y1 = [v + s * (d + r) if abs(v) < 239 else v for v, s in zip(b, (1, -1, 1, -1))]; R = RO - d - r; a = np.linspace(0, 2 * math.pi, 1440, endpoint=False); q = [(R * math.cos(t), R * math.sin(t)) for t in a]; q = [p for p in q if x0 <= p[0] <= x1 and y0 <= p[1] <= y1]
    for x in (x0, x1):
        if abs(x) < R: q += [(x, y) for y in (-math.sqrt(R * R - x * x), math.sqrt(R * R - x * x), y0, y1) if y0 - 1e-6 <= y <= y1 + 1e-6 and x * x + y * y <= R * R + 1e-3]
    for y in (y0, y1):
        if abs(y) < R: q += [(x, y) for x in (-math.sqrt(R * R - y * y), math.sqrt(R * R - y * y)) if x0 - 1e-6 <= x <= x1 + 1e-6]
    P = np.array(q); t = np.linspace(0, 2 * math.pi, n, endpoint=False); u = np.column_stack([np.cos(t), np.sin(t)]); return P[np.argmax(P @ u.T, 0)] + r * u


def lit(n, f, w, h, x, y, k): m = mat(n, '#000000', .6, 0.); i = picture(m, f, w, h, x, y); link(m, i.outputs[0], psh(m).inputs['Emission Color']); psh(m).inputs['Emission Strength'].default_value = k; return m
ends = lambda x: (-118., -145.) if abs(x) > 100 else (-118., -178. if abs(x) > 30 else -172.)          # the way of a fader: high end, low end


def build():
    body = grain(mat('body', BODY, .40, 0., Coat_Weight=.3, Coat_Roughness=.2), 150, .10); dark, ink = gloss('dark', DARK, .12), matte('ink', '#1c1714', .5); alu = brushed('alu', (.84, .83, .80), .26); nut = wood('nut', '#3b1f10', '#8a5229', 90, 1.2, .8); tape = grain(matte('tape', '#f6f0e0', .7), 120, .2); black = matte('black', '#0a0908', .6); amber = light('amber', (1., .50, .12), 3.); chrome = metal('chrome', (.9, .9, .92), .12)
    plate('floor', [disc(236)] + ([rr(396, WH + 4, 9, 0, WY)] if PARTS else []), -26, 3, black, .3); holes = [rr(392, WH, 9, 0, WY)] + [rr(120, 74, 8, *c) for c in VU] + [rr(6.4, ends(x)[0] - ends(x)[1] + 16, 3.1, x, sum(ends(x)) / 2) for *_, x in STRIPS]
    plate('body', [cell((-202, 202, -240, 240), 0, 6)] + holes, -18, 26, body, 1.6, 4)
    for b in ((-240, -203, -240, 240), (203, 240, -240, 240)): plate('cheek', [cell(b, 0, 1.4)], -18, 31, nut, 1.3, 4)
    lathe('frame', [(231.5, -20), (231.5, 10), (233, 13), (237, 13.6), (240.4, 11), (241, 6), (241, -20)], brushed('frame', (.60, .55, .47), .28, True), 360)
    # the time, black on lit paper; the last figure is on a drum
    part('win'); plate('win', [rr(396, WH + 3, 9, 0, WY)], -15, 1, lit('winp', 'time.png', 400, 112, 0, WY, 1.12), .1); part(''); plate('winrim', [rr(399, WH + 7, 12, 0, WY), rr(392, WH, 9, 0, WY)], 7, 3.2, dark, 1.2)
    part('words')
    for c, x in zip('100', WX): text(c, x, WY - 2, -13.8, 138, ink, 'jost_600', .3, .05)
    for y in (20, -22): plate('colon', [disc(7.4, 0, WY + y, 40)], -13.8, .5, ink, .1)
    for p, c in (('old', '8'), ('new', '9')): part(p); text(c, WX[3], WY - 2, -13.8, 138, ink, 'jost_600', .3, .05)
    part('')
    # the meters
    for j, ((x, y), f, s, t) in enumerate(zip(VU, ('heart.png', 'goal.png'), ('heart', 'flag'), ('68', '64%'))):
        if PARTS: part(f'plain{j}'); plate('face', [rr(124, 78, 8, x, y)], -11, 1, lit(f'vup{j}', 'plain.png', 126, 78, x, y, 1.05), .1)      # the scale without numbers: for the data of another app
        part(''); plate('face', [rr(124, 78, 8, x, y)], -11, 1, lit(f'vu{j}', f, 126, 78, x, y, 1.05), .1); plate('vurim', [rr(127, 81, 11, x, y), rr(120, 74, 8, x, y)], 7, 3.2, dark, 1.2); part('covers'); plate('cover', [rr(122, 26, 6, x, y - 25.5)], -4, 7, dark, 1.4); X = x - (20 if j == 0 else 27); part('words'); sign(s, X, y - 23.5, 3., 20, amber, .3, .05); text(t, x + (11 if j == 0 else 12), y - 24, 3., 28, amber, 'jost_600', .2, .04)
        part(f'needle{j}'); P = (x, y - 30); plate('needle', [[(P[0] - .95, P[1]), (P[0] + .95, P[1]), (P[0] + .45, P[1] + 54), (P[0] - .45, P[1] + 54)]], -6.4, .8, matte('needlem', '#120c08', .4), .1); part(''); plate('vuglass', [rr(121, 75, 8, x, y)], 6.4, .5, pane(f'pane{j}', '#ffffff', .8), .1)
    # five strips
    for i, (w, t, v, x) in enumerate(STRIPS):
        hi, lo = ends(x); part(''); L = -46 - (lo - 12); plate('strip', [rr(61, L, 5, x, -46 - L / 2), rr(6.4, hi - lo + 16, 3.1, x, (hi + lo) / 2)], 8, 1.4, alu, .5); plate('slotf', [rr(8, hi - lo + 18, 3, x, (hi + lo) / 2)], -20, 2, black, .1)
        plate('tape', [shift(rr(55, 18, .6), x, -57.5, (1.6, -1.3, .8, -1.8, 1.1)[i])], 9.4, .5, tape, .1); part('words'); text(w, x, -58, 9.9, 18.5, ink, 'marker_400', .08, .02); part(''); plate('disp', [rr(56, 27, 4, x, -83)], 9.4, 1.6, dark, .6); part('words'); text(t, x, -83.5, 11., 27 if len(t) < 4 else 25, amber, 'jost_600', .2, .04); part('')
        for q in np.linspace(hi, lo, 5 if hi - lo > 40 else 3): plate('tick', [rr(6, 1.1, .3, x - 11, q), rr(6, 1.1, .3, x + 11, q)], 9.4, .15, ink, .02)
        part(f'cap{i}'); Y = mix(lo, hi, v); m = gloss(f'cap{i}', CAPS[i], .12); loft('cap', [(rr(29, 19, 3.4, x, Y), 11), (rr(29, 19, 3.4, x, Y), 14), (rr(26.6, 15.5, 3., x, Y), 23), (rr(25.4, 14.2, 2.6, x, Y), 24.4), (rr(24, 13, 2.2, x, Y), 24.8)], m, dish=2., sharp=35); plate('capl', [rr(24.6, 2., .5, x, Y)], 23.4, 1.5, matte('capw', '#fffaf0' if i != 4 else '#e4572e', .4), .2); plate('neck', [rr(4, 8, 1, x, Y)], -4, 16, chrome, .3)
    # the row of small lamps: one more lights up every five seconds
    global LEDS; LEDS = []
    part('')
    for i in range(12): x = -165 + i * 30; m = light(f'led{i}', (1., .16, .05) if i > 9 else (1., .55, .12), .1); None if PARTS else LEDS.append(m); lathe('ledr', [(3.6, 7), (3.6, 9.4), (4.6, 9.8), (5.6, 8.8), (5.8, 7)], chrome, 40, 40, (x, -36.5)); ball('led', (x, -36.5, 8.2), 3.4, m, (1, 1, .6), seg=20)
    if PARTS:                                                                             # the same lamps once more, all on
        for lay, k in (('ledlit', 1.1), ('leddark', .03)):                                      # clear orange and red, never nearly white; dark at rest (build33/DESK-BEAT.txt, part 2)
          part(lay)
          for i in range(12): x = -165 + i * 30; m = light(f'{lay}{i}', (1., .03, .01) if i > 9 else (1., .27, .005), k); lathe('ledr', [(3.6, 7), (3.6, 9.4), (4.6, 9.8), (5.6, 8.8), (5.8, 7)], chrome, 40, 40, (x, -36.5)); ball('led', (x, -36.5, 8.2), 3.4, m, (1, 1, .6), seg=20)
        part('')
    # words on tape: the next event above, the day below
    plate('tape', [shift(rr(132, 26, .8), 0, 194, -1.)], 8, .5, tape, .1); part('words'); text('LUNCH 12:30', 0, 193.5, 8.5, 25, ink, 'marker_400', .08, .02); part(''); plate('tape', [shift(rr(82, 24, .8), 0, -208, 1.2)], 8, .5, tape, .1); part('words'); text('WED 17', 0, -208.5, 8.5, 24, ink, 'marker_400', .08, .02); part('')
    studio(.74, 15, (1, .95, .87), 42)


def pose(n):
    w = late(n, .10) if n.i is not None else n.w; w2 = late(n, .17) if n.i is not None else n.w; T = n.t; A = 46; g = 0. if n.i is None else 20 * spring(n.new, 2.2, 3.)
    a = -A + 2 * A * (28 / 120) + 5.5 * (n.pulse - .3); b = -A + 2 * A * .643 + 1.8 * math.sin(T * 2.1) + 1.2 * math.sin(T * 5.3)
    for j, (v, q) in enumerate(((a, w), (b, w2))): x, y = VU[j]; v, q, g = (0., 0., 0.) if PARTS else (v, q, g); move(f'needle{j}', a=max(-52., min(52., v - 46 * q + g * (1 if j else .8))), about=(x, y - 30))
    if n.i is not None:
        f = ease((n.new + .35) / .55); move('old', y=112 * f, show=f < 1); move('new', y=-112 * (1 - f), show=f > 0)
    else: move('new', show=False)
    for i, (*_, v, x) in enumerate(STRIPS):
        hi, lo = ends(x); q = 0. if n.i is None else math.exp(-((n.new - .25 - .13 * i) / .17) ** 2); move(f'cap{i}', y=(hi - lo) * ((1. - v) * q if v < .7 else (.25 - v) * q))
    for i, m in enumerate(LEDS if not PARTS else []): d = n.s - i * 5; shine(m, .12 if d < 0 else 3.2 if d >= 5 else 3.2 * (.35 + .65 * math.exp(-3.5 * n.f)))
