"""METRO: the map of an own city railway on a sign of real enamel. The round line is the hour with its 12 stations; a small train runs round it once a minute. Six lines of thick glossy enamel end in six stations: each is a fact. The wrist lets the small trains roll along their lines."""
exec(open(os.path.join(HERE, 'info_b6kit.py'), encoding='utf8').read(), globals())
LEAN, SWING, GLOW, EXP = 9., 40., .12, .52
C = [dict(plate='#f3f1ea', ink='#14161d', red='#e0261f', sun='#f59a00', green='#12924f', blue='#1467c8', violet='#7b2fa8', teal='#0a8e98'),
     dict(plate='#142238', ink='#f1ede2', red='#ff5a4d', sun='#ffb52e', green='#35c27c', blue='#4aa3ff', violet='#b77bea', teal='#2cc4c4'),
     dict(plate='#f0e2c4', ink='#2a2320', red='#c23a26', sun='#e0941f', green='#4b8455', blue='#2c6e96', violet='#84476f', teal='#33837f'),
     dict(plate='#17181b', ink='#f4f1ea', red='#ff4438', sun='#ffc02e', green='#3ccb74', blue='#3f95ff', violet='#c069f2', teal='#26c9c9')][look]
RR, W = 221.5, 8.
# the six lines (points), colour, where the train may roll: (x0, x1, y) of the straight piece
LINES = [('red', [(-240, 129), (-116, 129), (-88, 157)], (-172, -124)), ('sun', [(240, 129), (46, 129), (18, 157)], (66, 166)),
         ('green', [(240, 64), (-93, 64), (-134, 105)], (-70, 180)), ('blue', [(240, 75), (84, 75), (54, 105)], (100, 184)),
         ('violet', [(-240, -64), (28, -64), (66, -102)], (-180, 12)), ('teal', [(-240, -75), (-163, -75), (-134, -104)], (-196, -170)),
         ('blue2', [(-240, -129), (-128, -129), (-102, -155)], (-172, -136)), ('red2', [(240, -129), (54, -129), (26, -157)], (74, 166))]
STOPS = [('heart', 'red', '68', -88, 155), ('sun', 'sun', '21°', 18, 155), ('steps', 'green', '6432', -134, 105), ('battery', 'blue', '78%', 54, 105), ('event', 'teal', '12:30', -134, -105), ('drop', 'blue', '10%', -102, -155), ('mail', 'red', '2', 26, -155)]
TIME = [('1', -130), ('0', -60), (':', -2), ('0', 55), ('8', 129)]


def car(x, y, a, L, B, z, m, roof, first=False):
    """one car of a train: a round white body, a coloured roof, grey fans"""
    s = lambda P: shift(P, x, y, a); plate('car', [s(rr(B, L, B * .38))], z, B * .62, m, B * .2, 4); plate('roof', [s(rr(B * .5, L * .72, B * .2))], z + B * .62 - .2, 1.2, roof, .45)
    if first: plate('nose', [s(rr(B * .62, L * .1, .8, 0, L * .40))], z + B * .62 - .5, .9, INK, .3)


def build():
    global INK
    e = gloss('enamel', C['plate'], .03); picture(e, 'metro.png'); noise(e, 5., 1.5, (1, 1, 1), .02, .22); ink = INK = gloss('ink', C['ink'], .04); white = gloss('white', '#f7f6f2', .05); pale = gloss('pale', C['plate'], .05); steel = brushed('steel', (.80, .80, .78), .24, True); q = {k: gloss(k, C[k], .035) for k in ('red', 'sun', 'green', 'blue', 'violet', 'teal')}
    lathe('plate', [(.01, 0), (228, 0), (232, -.5), (235.5, -2.4), (238, -6), (239, -12)], e, 360, 60)
    plate('round', [disc(RR + W, n=360), disc(RR - W, n=360)], -.5, 5., ink, 1.8, 4)
    for n, P, _ in LINES: plate(n, [ribbon(route(P, 16), W, True)], -.5, 4.2, q[n.strip('2')], 1.7, 4)
    global LAMPS; LAMPS = light('lamp', C['red'], 1.3)
    for i in range(12):
        x, y = at(i * 30, RR)[:2]; plate('halt', [disc(6.2, x, y, 48)], 4.2, 1.1, pale, .4); part(f'halt{i}'); plate('here', [disc(10.4, x, y, 64)], 4.2, 2.2, white, .7); plate('dot', [disc(6.6, x, y, 48)], 6.2, .8, LAMPS, .3); part('')
    for s, c, t, x, y in STOPS:
        plate('stop', [rr(36, 36, 9.5, x, y, 10)], -.5, 7.5, white, 1.6, 4); plate('in', [rr(30.5, 30.5, 7, x, y, 10)], 6.4, 1.6, q[c], .6); sign(s, x, y, 7.8, 21, white, 1., .25); put(t, x + 24, y, 23.5, -.3, 2.8, ink, 'archivo_700', 'L', .6)
    # the date is the name plate of the last station
    plate('name', [rr(116, 36, 9.5, 94, -105, 10)], -.5, 7.5, ink, 1.6, 4); put('WED 17', 94, -105, 19.5, 6.7, 1.2, pale, 'archivo_700', bevel=.3)
    for x in (-190, 190): screw(x, 0, steel, ink)
    for i, (t, x) in enumerate(TIME):
        for v in (('old', 'new') if i == 4 else ('',)): part('fig' + v if v else ''); put('9' if v == 'new' else t, x, 0 if t != ':' else -1, 97, -.5, 9., ink, 'archivo_700', bevel=2.2)
    part('')
    for k in range(3):
        part(f'car{k}'); x, y = at(0, RR)[:2]; car(0, RR, 0 + 90, 31, 14.5, 5.6, white, q['red'], k == 0); part('')
    for n, P, (x0, x1) in LINES:
        part('t_' + n); y = P[0][1]; X = (x0 + x1) / 2
        for d in ((-10.5, 10.5) if x1 - x0 > 80 else (0,)): car(X + d, y, 90, 19.5, 9.5, 4., white, q[n.strip('2')])
        part('')
    studio6(.86, 15, (1, .97, .93), 40, .30)


def screw(x, y, steel, dark):
    lathe('washer', [(5, 0), (9.6, 0), (9.6, 1.2), (9, 1.8), (5, 1.8)], brushed('brass', BRASS, .3, True), 48, 30, (x, y)); lathe('screw', [(7.2, 1.5), (7.1, 2.8), (6, 4.4), (4, 5.4), (.01, 5.8)], steel, 48, 50, (x, y)); plate('slot', [shift(rr(12.6, 1.7, .4), x, y, 28)], 4.6, 1.35, dark, .1)


def pose(n):
    k = n.s / 5; j, f = divmod(k, 1.); a = 30 * (j + mix(f, ease(f), .45)); hour = n.H % 12
    for c in range(3): move(f'car{c}', a - c * 8.7)
    for i in range(12):
        q = n.new - .05 - i * .055 if n.i is not None else -1; on = i == hour or 0 <= q < .16 or .75 <= q < .9; move(f'halt{i}', show=on)
    shine(LAMPS, 1.25 + .25 * n.pulse)
    for i, (l, P, (x0, x1)) in enumerate(LINES):
        r = (x1 - x0) / 2 - (21 if x1 - x0 > 80 else 10); v = late(n, .06 + .05 * i); v = min(1., max(-1., .85 * math.sin(2 * math.pi * n.t / 9 + i * 1.9 + .6) * (1 - .8 * abs(v)) + v)); move('t_' + l, x=r * v)
    u = n.new; t = 0. if n.i is None else 90 * ease((u + .32) / .32) if u < 0 else -90 * (1 - ease(u / .3)) + 16 * spring(u - .3, 2.2, 5.)
    for v in ('old', 'new'): move('fig' + v, about=(129, 0, 4), tip=t, toward=90, z=34 * math.sin(math.radians(min(90, abs(t)))), show=(v == 'new') == (u >= 0))
