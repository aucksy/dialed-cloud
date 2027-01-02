"""DEEP SIX: a round block of white satin ceramic with six round wells, each with its own width, depth and colour. The biggest holds the time. A red ball rolls in a groove round the edge: the seconds. When the wrist turns you look into the wells: the deep ones show their wall, the flat ones do not."""
LEAN, SWING, GLOW, EXP = 10., 26., 0., .80
BASE, HIGH = -1.05, 3.6                                                            # you never look quite straight down: always a little from the upper left, so the sunny wall of the deep wells shows
WHITE, TIME, HANDC, TXT = [('#fdf9ef', '#0a1234', '#ffffff', '#14161c'), ('#23252b', '#f0ede6', '#14161c', '#f6f4ee'), ('#f3e3d6', '#143a34', '#fff8ec', '#2a1c16'), ('#dfe6ee', '#1b2a5e', '#ffffff', '#141d3c')][look]
C6 = [('#1f38e0', '#ffc600', '#ec2027', '#2fcf9f', '#ff7448'), ('#ff5a36', '#ffd23a', '#e9e6df', '#3ec8c0', '#6f8cff'), ('#d8512f', '#f2b53a', '#8d2a3c', '#7fae8e', '#e79a86'), ('#ff6a3d', '#ffd84a', '#d62f5b', '#27b7c4', '#7a5be0')][look]
TW = (-11., 25., 118., 22.)                                                          # the well of the time: x, y, radius, depth
W = [('steps', 77., -128., 50., 56., 0, '#ffffff', '6,432', .643), ('sun', 144., -53., 43., 10., 1, '#14161c', '21°', .68), ('heart', 156.5, 31., 35.5, 34., 2, '#ffffff', '68', .30), ('battery', -23.5, -149.5, 46., 24., 3, '#0b1f1a', '78%', .78), ('date', -108.5, -114., 39.5, 4., 4, '#ffffff', '17', None)]

APART = dict(live=('x[0-4]', 'said'), base=dict(clear=True, w=(0,)), turn=dict(hour=8, min=8, sec=8),      # info_parts.py: for the watch. deep = the wells as you see them when the wrist is turned furthest: only their walls show, beside the floors that slide
             layers=dict(well=dict(parts=('well',)), deep=dict(parts=('block', 'well', 'w[0-4]', 'lens'), w=(-1,), clear=False, also=True), hub=dict(parts=('hub',)), **{f'w{i}': dict(parts=(f'w{i}',)) for i in range(5)}, lens=dict(parts=('lens',)), **{f'nd{i}': dict(parts=(f'nd{i}',)) for i in range(4)}))

def lacquer(n, c, k=.0): m = mat(n, c, .34, 0., Coat_Weight=1., Coat_Roughness=.03, Coat_IOR=1.7); p = psh(m); p.inputs['Emission Color'].default_value = hexc(c); p.inputs['Emission Strength'].default_value = k; return m


def round_text(t, x, y, r, a, size, m, font, z=-.05):
    """words that run round a middle, letter by letter, their middle at the angle a"""
    def wide(q): o = text(q + 'I', 0, 0, 0, size, m, font, .1, .0); bpy.context.view_layer.update(); w = o.dimensions[0] / U; bpy.data.objects.remove(o); return w
    P = [wide(t[:i]) for i in range(len(t) + 1)]; full = P[-1] - P[0]
    for i, c in enumerate(t):
        if c != ' ': u = (P[i] + P[i + 1]) / 2 - P[0] - full / 2; q = a + math.degrees(u / r); X, Y = at(q, r)[:2]; o = text(c, x + X, y + Y, z, size, m, font, .25, .12); o.rotation_euler[2] = math.radians(-q)


def build():
    cer = mat('ceramic', WHITE, .34, 0., Coat_Weight=.8, Coat_Roughness=.12); wall = mat('wall', WHITE, .5, 0.); st = metal('steel', (.90, .905, .92), .09); ink = matte('ink', TXT, .6); F = 'outfit_600'
    part('block'); H = [disc(r, x, y, 220) for x, y, r in [TW[:3]] + [w[1:4] for w in W]]; plate('top', [disc(208, n=360)] + H, -8, 8, cer, 2.2, 6); part('well'); plate('deep', [disc(207, n=200)] + [disc(q[3] + .6, q[1], q[2], 160) for q in [('', *TW[:3])] + W], -74, 66.4, wall, .1); part('block')
    g = [(208.0, -4), (208.0, -1.2), (208.6, -.2), (209.6, 0)] + [(218.4 - 7.4 * math.cos(t), -.2 - 7. * math.sin(t)) for t in np.linspace(.12, math.pi - .12, 26)] + [(227.2, .1)] + [(230 + 9.6 * math.sin(t), -9.4 + 9.6 * math.cos(t)) for t in np.linspace(-.2, .75, 16)] + [(246, -5.), (285, -8)]; lathe('rim', g, cer, 360, 40)
    lathe('channel', [(209.6, -3), (209.6, .3), (210.2, .8), (211.2, .5)] + [(218.4 - 6.9 * math.cos(t), -.4 - 6.6 * math.sin(t)) for t in np.linspace(.1, math.pi - .1, 26)] + [(225.6, .5), (226.6, .8), (227.2, .3), (227.2, -3)], metal('chan', (.88, .89, .91), .16), 360, 40)
    for x, y, r in [TW[:3]] + [w[1:4] for w in W]: lathe('edge', [(r - 2., -9), (r - 2., -1.6)] + [(r - .1 + 1.95 * math.sin(t), -1.5 + 2.0 * math.cos(t)) for t in np.linspace(-1.4, 1.4, 10)] + [(r + 1.8, -4)], st, 200, 40, (x, y))
    # what is cut into the ceramic and filled with colour
    part('said')
    round_text('Lunch', -6, 12, 162, 314, 37, matte('red0', C6[2], .6), F); round_text('12:30', -6, 12, 162, 343.5, 37, ink, F); q = 13; X, Y = at(q, 163)[:2]; sign('mail', X - 6, Y + 12, -.3, 32, matte('blue0', C6[0], .6), .7, .15, q); round_text('2', -6, 12, 162, q + 12.5, 40, ink, F); part('block')
    lathe('thread', [(205.6, -1), (205.6, .3), (206.2, .7), (207.6, .7), (208.2, .3), (208.2, -1)], st, 360, 30)
    for i in range(60): plate('tick', [shift(rr(3.2 if i % 5 == 0 else 1.3, 6.4 if i % 5 == 0 else 4.4, .5, 0, 200.4), 0, 0, i * 6)], -.2, .45, ink, .1)
    # five wells: a lacquer floor, a number, a sign and a needle that stands out of the wall
    for i, (s, x, y, r, d, k, c, t, v) in enumerate(W):
        z = -d; X, Y = x, y; x, y = x + .11 * d, y - .09 * d; part(f'w{i}'); plate('floor', [disc(r + 1, X, Y, 160)], z - 3, 3, lacquer(f'f{i}', C6[k], .10), .05); m = mat(f'n{i}', c, .35, 0., Coat_Weight=.7, Coat_Roughness=.08); e = psh(m); e.inputs['Emission Color'].default_value = hexc(c); e.inputs['Emission Strength'].default_value = .25 if c == '#ffffff' else 0.
        if s == 'date': part(f'x{i}'); text('WED', x, y + 16, z + .3, 25, m, F, .4, .2); text(t, x, y - 11, z + .3, 40, m, F, .4, .2); continue
        part(f'x{i}')
        big = {'steps': 36, 'sun': 39, 'heart': 37, 'battery': 38}[s]; up = {'steps': 20, 'sun': 20, 'heart': 16, 'battery': 18}[s]; q = 1.12 if s in ('battery', 'steps') else 1.
        sign(s, x, y + up, z - .1, {'steps': 28, 'sun': 27, 'heart': 21, 'battery': 25}[s] * q, m, 1., .25); text(t, x + (4 if '°' in t else 0), y - {'steps': 10, 'sun': 11, 'heart': 12, 'battery': 11}[s], z + .3, big, m, F, .4, .2)
        part(f'w{i}')
        for p in (-135, 135): plate('end', [disc(1.7, *shift([(0, r - 7)], X, Y, p)[0], 24)], z - .1, .8, m, .2)
        part(f'nd{i}'); plate('needle', [shift([(-4., r + .5), (-1.4, r - 13), (1.4, r - 13), (4., r + .5)], X, Y, -135 + 270 * v)], z + min(6., d * .45), 1.8, m, .5, 3)
    # the time
    x, y, r, d = TW; hc = mat('hands', HANDC, .35, 0., Coat_Weight=.8, Coat_Roughness=.06); e = psh(hc); e.inputs['Emission Color'].default_value = hexc(HANDC); e.inputs['Emission Strength'].default_value = .22; part('lens'); plate('floor', [disc(r + 1, x, y, 200)], -d - 3, 3, lacquer('time', TIME, .02), .05)
    for i in range(60):
        b = i % 5 == 0; plate('bar', [shift([shift([p], 0, r - (15 if b else 9))[0] for p in rr(7.4 if b else 1.8, 20 if b else 5, 2.6 if b else .7)], x, y, i * 6)], -d - .1, 1.4 if b else .6, hc, .4)

    def hd(p, L, w, z, tail): part(p); plate('hand', [rr(2 * w, L + tail, w, x, y + (L - tail) / 2, 14)], z, 3.2, hc, 1.2, 4)
    hd('hour', 67, 7.4, -d + 4, 17); hd('min', 103, 5.4, -d + 9.5, 20); part('hub'); lathe('hub', [(10.5, -d), (10.5, -d + 14.2), (9.6, -d + 15.2), (0, -d + 15.4)], hc, 80, 30, (x, y)); lathe('pin', [(4.4, -d + 15), (4.4, -d + 16.4), (3.7, -d + 17), (0, -d + 17.2)], lacquer('red1', C6[2]), 60, 30, (x, y))
    part('sec'); ball('ball', (0, 218.4, 1.2), 8., lacquer('red2', C6[2], .08), seg=56)
    sky('#4a4f5a', '#f2f1ee', .30); lamp(343, 52, (1.1, 1.1), 128., (1, .965, .915), see='matt'); lamp(146, 62, (9, 9), .34, (.88, .94, 1), see='matt')
    for az, el, w, h, k, c in ((344, 50, 6, 1.6, 5., (1, .98, .95)), (344, 66, 7, .4, 9., (1, .98, .95)), (146, 42, 6, .7, 4., (.93, .97, 1)), (251, 36, 5, .8, 3., (1, .96, .9))): lamp(az, el, (w, h), k, c, see='shine')
    # a window behind you: it lies as a soft shine in the deep lacquer
    for dx in (-.40, .40):
        for dy in (-.52, .52): d = bpy.data.lights.new('win', 'AREA'); d.shape, d.size, d.size_y, d.energy, d.color = 'RECTANGLE', .72, .96, (.42) * math.pi * .69, (.80, .90, 1); o = bpy.data.objects.new('win', d); col.objects.link(o); o.location = (.81 + dx * .89 + dy * .454, -1.05 - dx * .454 + dy * .89, 10.5); o.rotation_euler[2] = math.radians(-27); o.visible_diffuse = o.visible_camera = False


def pose(n):
    c = sc.camera
    if not c.constraints: q = c.constraints.new('LIMIT_LOCATION'); q.use_min_y = q.use_max_y = True; q.min_y = q.max_y = HIGH; c.data.shift_y = -HIGH / 4.8
    b = n.i is None; c = TW[:2]; sa = n.second; step = 6 * (ease(n.new / .4) + .10 * spring(n.new - .3, 3., 6.)) if n.new >= 0 else 0.
    move('hour', n.hour, about=c); move('min', n.minute if b else 48 + step, about=c); move('sec', sa); move('lens', 5 * spring(n.new, 1.3, 2.6), about=c)
    for i, w in enumerate(W):
        if w[8] is None: continue
        move(f'nd{i}', 0. if b else (4 * n.pulse if w[0] == 'heart' else 0) + 8 * spring(n.new - .12 * i, 2., 3.) + 4 * late(n, .12), about=w[1:3])
    n.w += BASE
