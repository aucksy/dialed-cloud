"""PASSPORT: a page of the Republic of Now, full of stamps. The big dark blue one is the time; each other stamp is a fact. Sixty small wax dots at the edge count the seconds, a real rubber stamp brings the new minute, and the wrist wakes a swallow of hologram foil that flies over the page."""
exec(compile(open(os.path.join(HERE, 'info_b5_kit.py'), encoding='utf8').read(), 'info_b5_kit.py', 'exec'), globals())
LEAN, SWING, GLOW, EXP = 9., 40., .15, .30
NAVY = [(.005, .012, .105), (.05, .006, .17), (.21, .006, .035), (.006, .06, .09)][look]; COVER = ['#5a1020', '#14234f', '#0f3b33', '#3b1650'][look]

KIT = 'At12' in globals()          # info_parts.py takes this face apart for the watch
APART = dict(base=dict(w=(0, -1, 1), lean=False), layers=dict(stamp=dict(parts=('stamp',), shade=True), dots=dict(parts=('dot[0-9]*',), shade=True, t=59.9)))


def blank(n, c):
    i = bpy.data.images.new(n, 8, 8, alpha=True); i.pixels = list(c) * 64; return i


def build():
    global OBJ, FLAT, HOLO, TIME, WET
    m = mat('page', '#ffffff', .55, 0., Coat_Roughness=.08, Coat_IOR=1.6); a, s, t, h, hh = print_(m, 'page.png'), print_(m, 'page.png' if KIT else 'stamps.png'), print_(m, 'page.png' if KIT else 'time_old.png', data=not KIT), print_(m, 'page.png' if KIT else 'holo_s.png'), print_(m, 'page_h.png', data=True); HOLO, TIME = h, t; p = psh(m)
    if KIT: s.image, t.image, h.image = blank('w', (1, 1, 1, 1)), blank('k', (0, 0, 0, 1)), blank('n', (0, 0, 0, 0))      # the watch prints the stamps, the time and the bird
    c = mixc(m, h.outputs[1], a.outputs[0], h.outputs[0]); c = mixc(m, 1., c, s.outputs[0], 'MULTIPLY'); c = mixc(m, t.outputs[0], c, (*NAVY, 1)); k = node(m, 'Math', operation='MULTIPLY'); k.inputs[1].default_value = .30; link(m, h.outputs[1], k.inputs[0]); c = mixc(m, k.outputs[0], c, h.outputs[0]); link(m, c, p.inputs['Base Color'])
    e = node(m, 'Math', operation='MULTIPLY'); e.inputs[1].default_value = .30; link(m, h.outputs[1], e.inputs[0]); link(m, e.outputs[0], p.inputs['Emission Strength']); link(m, h.outputs[0], p.inputs['Emission Color'])          # the foil sends light back
    WET = node(m, 'Math', operation='MULTIPLY'); WET.inputs[1].default_value = 0.; q = node(m, 'Math', operation='ADD'); link(m, t.outputs[0], WET.inputs[0]); link(m, WET.outputs[0], q.inputs[0]); link(m, h.outputs[1], q.inputs[1]); link(m, q.outputs[0], p.inputs['Coat Weight']); bump(m, hh.outputs[0], .02, .55)
    part('page'); OBJ, FLAT = sheet('page', m, 232.5, 80); r = np.hypot(FLAT[:, 0], FLAT[:, 1]); FLAT[:, 2] = 1.2 * np.sin(FLAT[:, 0] / 58 + .6) * np.sin(FLAT[:, 1] / 75 + 1.) - 2.2 * (r / 232) ** 8
    part(''); lea = grain(mat('cover', COVER, .42, 0., Coat_Weight=.3, Coat_Roughness=.25), 95, .55, .012); lathe('cover', [(200, -9), (231, -8), (233, -1), (234.5, 2.2), (237, 3.2), (239.4, 2), (240.6, -2), (240.8, -14)], lea, 360, 0); lathe('gilt', [(234.7, 2.1), (235, 3.3), (236.2, 3.8), (237.2, 3.7), (237.6, 2.6)], metal('gilt', (1., .76, .38), .2), 360)
    for i in range(3): plate('leaves', [disc(231.6 - .5 * i, 0, 0, 240)], -5.5 - 1.6 * i, 1.1, matte('leaf', '#e9dccb', .7), .2)
    wax, hole = mat('wax', ('#c3122c', '#3a0f6e', '#7a0f2a', '#0b3f4a')[look], .18, 0., Coat_Weight=1., Coat_Roughness=.05), matte('hole', '#6d5a58', .8)
    for i in range(60): x, y, _ = at(i * 6, 225.6); part(''); plate('hole', [disc(1.25, x, y, 20)], .2, .5, hole, .1); part(f'dot{i}'); ball('dot', (x, y, .9), 3.2 if i % 5 else 4.2, wax, (1, 1, .55), seg=20)
    # the rubber stamp: rubber, block of beech, brass band, turned handle
    part('stamp'); A = -2.4; wd = wood('block', '#8a5026', '#d79a5c', 4, .8, .9); wd2 = mat('grip', ('#7a1522', '#1d2f66', '#134a3e', '#4a1d66')[look], .3, 0., Coat_Weight=1., Coat_Roughness=.05); brass = brushed('band', (1., .79, .44), .25, True)
    R = lambda w, h, r: shift(rr(w, h, r, n=10), a=A); loft('rubber', [(R(374, 156, 14), 1), (R(374, 156, 14), 6)], matte('rubber', '#7c2b31', .7)); loft('block', [(R(380, 162, 14), 6), (R(384, 166, 16), 10), (R(384, 166, 16), 36), (R(381, 163, 16), 41), (R(374, 156, 15), 44.5), (R(366, 148, 14), 45.5)], wd, 0, 8, 0)
    lathe('band', [(47, 45), (47, 50), (44, 53), (38, 53)], brass, 200); lathe('grip', [(38, 53), (36, 62), (27, 74), (22, 92), (25, 108), (36, 122), (41, 138), (39, 152), (31, 162), (18, 168), (0, 170)], wd2, 200, 0)
    for x in (-150, 150): lathe('screw', [(9, 45), (9, 47.5), (7.5, 49), (0, 49)], brass, 60, 30, (x, 6 * (1 if x < 0 else -1)))
    studio(.72, 14, (1, .965, .92), 46); sun(318, 42, 1.5, (1, .95, .86), 3.)


def pose(n):
    if KIT:
        for i in range(60): x, y, _ = at(i * 6, 225.6); move(f'dot{i}', z=-1.5, about=(x, y, 0), show=0 < i <= n.tick)
        move('stamp', z=1.5); return
    q = n.new if n.i is not None else -9.; s = when(n); HOLO.image = img(f'holo_{s}.png' if n.i is None or 61 <= n.i <= 112 else 'holo_s.png'); new = q >= 0; TIME.image = img(f'time_{"new" if new else "old"}.png', True); WET.inputs[1].default_value = .85 * math.exp(-max(0, q - .1) / .9) if new else 0.
    V = FLAT.copy(); X = V[:, 0] / 232; V[:, 2] += 15 * (n.w * X + abs(n.w)) * np.abs(X) ** 1.5 + 3 * abs(n.w) * np.sin(V[:, 1] / 60); V[:, 2] -= 5 * np.exp(-((q - .06) / .10) ** 2) * np.exp(-(V[:, 0] / 190) ** 6 - (V[:, 1] / 85) ** 6); bend(OBJ, V); move('page')
    c = n.tick if n.i is not None else 36
    for i in range(60): pop = 1. if n.i is None else min(1., .2 + n.f / .12) if i == c else 1.; x, y, _ = at(i * 6, 225.6); x_ = 15 * (n.w * x / 232 + abs(n.w)) * (abs(x) / 232) ** 1.5; move(f'dot{i}', z=x_ - 1.5, about=(x, y, 0), k=pop, show=(i <= c and i > 0) or c == 0 and False)
    come, go = ease((q + .50) / .44), ease((q - .05) / .40); away = 1 - come + go; move('stamp', x=230 * away ** 1.3, y=330 * away ** 1.3, z=620 * away ** .8 + 1.5, tip=14 * min(1, away * 3) * (1 - away * .5), toward=215, show=-.5 < q < .52)
