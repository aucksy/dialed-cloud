"""ONE LINE: a round slide rule, seen near. Eight engraved rings turn round an axle at the left; under one glass bar with one red line you read everything: 10, 08, 36, steps, heart, weather, battery, day."""
exec(compile(open(os.path.join(HERE, 'info_b1_kit.py'), encoding='utf8').read(), 'info_b1_kit.py', 'exec'), globals())
LEAN, SWING, GLASS, EXP = 7., 40., True, .36
PARTS = 'ONLY' in globals()                                                          # taken apart for the watch (info_parts.py): blank rings, the bar alone, all prints and words are live
APART = dict(live=('word', 'hourA', 'minA', 'minB', 'secA', 'secB', 'secT', 'line'), base=dict(w=(0, -1, 1), lean=False), layers=dict(bar=dict(parts=('bar',), shade=True)))
RULE = json.load(open(os.path.join(HERE, 'info_data', 'b1_rule.json'))); S = json.load(open(os.path.join(HERE, 'info_data', 'b1_shapes.json'))); C = (-236., 0.); ORDER = list(RULE['rings'])
HB = 61.; PITCH = 118.; STEP = {k: 360 / v[2] for k, v in RULE['rings'].items()}
SAY = dict(steps=('steps', '6432', 'STEPS'), heart=('heart', '68', 'BPM'), temp=('sun', '21°', 'NOW'), batt=('battery', '78', '%'), day=(None, '17', 'JUN'))


def build():
    T, ON = RULE['tone'][look], RULE['on'][look]; steel = cut('steel', STEEL, .22, .08, 'brush', 0, .2); plate('floor', [disc(240)], -20, 6, mat('floor', '#141313', .6), .4)
    global INKS; INKS = {}
    for i, k in enumerate(ORDER):
        r0, r1, *_, col, _f = RULE['rings'][k]; z = 17 - 2.1 * i; m = mat('ring' + k, T[col] if PARTS else '#ffffff', .34, 0., Coat_Weight=.35, Coat_Roughness=.12); PARTS or picture(m, 'rule.png', 960, 960, *C); part('' if PARTS else k); plate(k, [disc(r1, *C, n=720), disc(r0, *C, n=720)], z - 12, 12, m, .7, 2); part('')
        # what lies under the glass: the same ring, larger
        b = [(C[0] + math.sqrt(max(0., r * r - y * y)), y) for r, Y in ((r1 - .5, np.linspace(-HB, HB, 40)), (r0 + .5, np.linspace(HB, -HB, 40))) for y in Y]; big = mat('big' + k, RULE['lens'][look][col], .5); part('bar'); plate('big' + k, [b], z + .2, 20.6 - z, big, .3, 1); part(''); ink = INKS[k] = clip(mat('ink' + k, ON[col] if col in ('red', 'dark') or look else '#050505', .5, 0., Specular_IOR_Level=.2), -HB, HB); kk = .92 if k == 'steps' else 1.; x = C[0] + (r0 + r1) / 2
        if k in ('hour', 'min'):
            for q, t in (('A', '10' if k == 'hour' else '08'), ('B', '09')):
                if k == 'hour' and q == 'B': continue
                part(k + q); put(t, x - (3 if k == 'min' else 0), 0, 84, ink, 21.2, 'show', thick=1.2, bevel=.25, gap=.02)
        elif k == 'sec':
            for q in 'AB': part(k + q); live('36', x - 3, 0, 26, ink, 21.4, 'bigshouldersdisplay_800', .8)
            part('secT')
            for j in range(-14, 15): plate('t', [rr(5 if j % 5 == 0 else 3, 1.1, .3, C[0] + r1 - (4 if j % 5 == 0 else 3), j * 6.)], 21, .4, ink, .05, 1)
        else:
            s, v, w = SAY[k]; part('word')
            if s: sign(s, x, 34, 21, 21, ink, .6, .1)
            else: put('WED', x - 1, 34, 13, ink, 21, 'show', thick=.5)
            put(v, x + (2 if '°' in v else 0), 0, 26, ink, 21, 'show', thick=.6, gap=.03, k=kk); put(w, x - (1 if k == 'day' else 0), -32, 11, ink, 21, 'show', thick=.5, gap=.06)
        part('')
    red = mat('red', RULE['red'][look], .3, 0., Coat_Weight=.6); part('line'); plate('line', [rr(466, 1.7, .3)], 21, .5, red, .1, 1)
    part('bar'); g = mat('glass', '#ffffff', .015, 0., Transmission_Weight=1., IOR=1.39); o = plate('glass', [S['rule_bar']], 23.2, 12, g, 3.6, 5); o.visible_shadow = o.visible_diffuse = False
    for y in (-67.5, 67.5): c = math.sqrt(233.2 ** 2 - (abs(y) + 3.) ** 2); plate('rail', [rr(2 * c, 5.4, 1.2, 0, y)], 19, 18, steel, 1.3, 3)
    part(''); lathe('hub', [(0, 27), (9, 27), (9.5, 26), (9.5, 24), (21, 24), (26, 22), (28.5, 18), (28.5, 0)], spun('hub', STEEL, *C), 200, xy=C)
    lathe('rim', [(233.5, -10), (233.5, 20), (234.5, 21.5), (238.5, 21.5), (240.5, 19), (240.5, -10)], steel, 360)
    glints(7., 60.); studio(.95, 13, (1, .965, .91), 46); lamp(20, 64, (7, .9), 3., see='shine')


def pose(n):
    glint(n); M = max(0., n.new); k = ease(M / .3); over = 1 + .09 * spring(M - .12, 2.6, 5.) if M > 0 else 1; go = k * over; sway = lambda i: 2.4 * late(n, .05 + .035 * i) if n.i is not None else 0.
    val = dict(hour=(n.h % 12 - 0) , min=8 + go if n.i is not None else 8, sec=n.s / 5, steps=6.432 * 2, heart=(68 + .5 * n.pulse - 40) / 5, temp=(21 + 10) / 2.5, batt=78 / 5, day=16)
    for i, q in enumerate(() if PARTS else ORDER): move(q, a=-val[q] * STEP[q] + sway(i), about=C)
    y = go * PITCH; move('minA', y=y, show=y < PITCH * .98); move('minB', y=y - PITCH, show=y > .5)
    s, f = n.tick, n.f; e = ease((f - .62) / .38); move('secA', y=66 * e); move('secB', y=66 * e - 66, show=e > .01); say('secA', f'{s:02d}'); say('secB', f'{(s + 1) % 60:02d}'); move('secT', y=(n.s * 30.) % 30.)
