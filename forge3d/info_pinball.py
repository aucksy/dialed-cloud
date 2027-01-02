"""PINBALL "Night Swim": a round pinball table at night. The time glows in the middle of the field. Four lamps with caps are four facts; a chrome ball runs round and hits one each second, and it lights up. Two small balls in the tray are the two messages: they roll where the wrist leans. A new minute runs through all lamps."""
exec(open(os.path.join(HERE, 'info_b6kit.py'), encoding='utf8').read(), globals())
LEAN, SWING, GLOW, EXP = 11., 34., .30, .36
P = [dict(hot='#ff3d08', cor='#ea4227', cr='#ffedcb', navy='#0a1c4a', fig='#ffb257', blue='#1d6fc0'), dict(hot='#ff7a10', cor='#e8842a', cr='#ffedcb', navy='#2a0d33', fig='#ff9ec0', blue='#a8386f'), dict(hot='#ff4a10', cor='#ef6a3d', cr='#fff0cf', navy='#06302a', fig='#bff5c8', blue='#2a9a80'), dict(hot='#ff3d08', cor='#e2452c', cr='#ffe9c4', navy='#1c1316', fig='#ffc24d', blue='#8e3b32')][look]
CX, CY, RC = 104., 117., 41.; BA = math.degrees(math.atan2(CX, CY)); ORB = 211.5
CAPS = [('sun', '21°', 1, 1, 'cr'), ('battery', '78', 1, -1, 'cor'), ('heart', '68', -1, -1, 'cr'), ('steps', '6432', -1, 1, 'cor')]      # in the order of the ball
TIME = [('1', -122), ('0', -59), (':', -3), ('0', 53), ('8', 127)]; F = 'rubik_700'
L = {}
# for the watch (info_parts.py): the table with its lamps low (base), all lamps lit, all bulbs hot (forge/pinball_art.py cuts the light out of these two); caps, balls, flippers and the ten figures alone
WATCH, LIT, HOT = 'ONLY' in globals(), 100., 200.
if WATCH: APART = dict(live=('facts',), glow=.30, base=dict(clear=False, w=(0, -1, 1), lean=False),
                       layers={'lit': dict(parts=('', 'cap?r'), also=True, clear=False, t=LIT), 'hot': dict(parts=('', 'cap?r'), also=True, clear=False, t=HOT), 'caps': dict(parts=('cap?',), shade=True), **{f'cap{i}': dict(parts=(f'cap{i}',)) for i in range(4)}, **{f'caplit{i}': dict(parts=(f'cap{i}',), t=LIT) for i in range(4)},
                               **{k: dict(parts=(k,), shade=True) for k in ('fl', 'fr', 'ball', 'wait0')}, 'colon': dict(parts=('colon',)), 'spare': dict(parts=('wait1',))},
                       figures=dict(make=lambda d, x, y: digit(str(d), x, y), at=[(TIME[0][1], 0), (TIME[1][1], 0), (TIME[3][1], 0), (TIME[4][1], 0)]))


def digit(t, x, y):
    g = L['d' + t] = light('d' + t, P['fig'], 1.12); link(g, picture(g, f'glow_{"dots" if t == ":" else "d" + t}.png', 100, 130, x, y).outputs[0], psh(g).inputs['Emission Color']); O = [[(x + .79 * p[0], p[1]) for p in q] for q in figure(t, 0, 0 if t != ':' else -3, 101, F)]; plate('glass', O, .5, 5.2, g, 1.5, 3); [tube('edge', [(p[0], p[1], 2.2) for p in thin(q)], 1.35, CHROME, 8, True) for q in O]


def cap(i, s, t, x, y, c):
    """a pop bumper: a dark foot, a chrome ring, a body that lets light through, a wide soft cap"""
    k = f'cap{i}'; lathe('foot', [(47, 0), (47, 2.4), (45, 3.4), (40, 3.4)], DARK, 128, 30, (x, y)); lathe('rubber', [(39, 3), (41, 5), (41.6, 8), (41, 11), (39, 13)], CREAM, 128, 0, (x, y)); g = L[k + 'b'] = light(k + 'b', '#ffb45c', 2.); lathe('body', [(34, 3), (34, 24)], g, 96, 30, (x, y)); part(k + 'r'); lathe('ring', [(37.5, 14.5), (43.5, 14.5), (45, 15.8), (45, 17), (43.5, 18.2), (37.5, 18.2)], CHROME, 128, 40, (x, y)); part(k)
    m = L[k] = mat(k, P[c], .32, 0., Coat_Weight=1., Coat_Roughness=.05, Emission_Color=P[c] if c == 'cr' else P['hot'], Emission_Strength=.3); top = [(RC * math.cos(q), 26 + 11 * math.sin(q)) for q in np.linspace(0, math.pi / 2, 12)]; top = [(RC - 1.5, 23.4)] + [(r, z) for r, z in top if r > 29.5] + [(29.5, 35.8), (28.6, 36.6), (.01, 36.6)]; lathe('cap', top, m, 160, 28, (x, y)); lathe('trim', [(29.4, 35.4), (30, 36.6), (31.1, 36.9), (32, 36.4), (32.4, 35)], CHROME, 128, 0, (x, y))
    if WATCH: part('facts')
    ink = NAVY if c == 'cr' else LIT_; sign(s, x, y + 13.5, 36.4, 18, ink, .9, .2); put(t, x, y - 8.5, 19.5 if len(t) < 4 else 17.5, 36.4, .9, ink, 'barlowsemicondensed_700', bevel=.2); part('')


def build():
    global CHROME, DARK, CREAM, NAVY
    global LIT_; LIT_ = light('lit', '#fff6e6', 1.7); CHROME, DARK, CREAM, NAVY = metal('chrome', (.95, .96, .98), .07), gloss('dark', '#0a1026', .1), gloss('cream', P['cr'], .1), matte('navy', P['navy'], .4); cor = gloss('coral', P['cor'], .06); field = gloss('field', '#0b2050', .04); picture(field, 'field.png')
    lathe('field', [(.01, 0), (224, 0)], field, 360); lathe('wall', [(223.5, -1), (223.5, 15), (225, 16.4), (227, 16.4)], CHROME, 360, 40); lathe('rim', [(226.5, 15), (227.4, 17.5), (229, 18.4), (236, 18.4), (238.4, 17), (240, 12)], gloss('rim', P['navy'], .05), 360, 40)
    # warm bulbs in the rim
    for i in range(36): a = i * 10 + 5; x, y = at(a, 232.6)[:2]; g = L[f'rim{i}'] = light(f'rim{i}', '#ffb45c', 2.); lathe('ring', [(3.6, 18.2), (3.5, 19.3), (2.7, 19.6), (2.5, 18.9)], CHROME, 24, 0, (x, y)); lathe('bulb', [(2.6, 18.4), (2.2, 19.6), (1.2, 20.4), (.01, 20.6)], g, 20, 0, (x, y))
    for i, (s, t, u, v, c) in enumerate(CAPS): cap(i, s, t, u * CX, v * CY, c)
    # the time: glowing glass in chrome frames
    if WATCH: part('colon'); digit(':', -3, 0); part('')
    for i, (t, x) in enumerate(TIME if not WATCH else ()):
        for v in (('old', 'new') if i == 4 else ('',)):
            g = L[f'fig{i}{v}'] = light(f'fig{i}{v}', P['fig'], 1.5); part('f' + v if v else ''); link(g, picture(g, f'glow_{v or "old"}.png').outputs[0], psh(g).inputs['Emission Color']); O = figure('9' if v == 'new' else t, 0, 0 if t != ':' else -3, 101, F); O = [[(x + .79 * p[0], p[1]) for p in q] for q in O]; plate('glass', O, .5, 5.2, g, 1.5, 3); [tube('edge', [(p[0], p[1], 2.2) for p in thin(q)], 1.35, CHROME, 8, True) for q in O]
    part('')
    # two chrome wires left and right of the time, on posts
    for s in (-1, 1):
        for r, z in ((190, 12),): tube('wire', [at(a, r, z) for a in np.linspace(90 * s - 21, 90 * s + 21, 40)], 1.9, CHROME, 14)
        for a in (90 * s - 21, 90 * s, 90 * s + 21): x, y = at(a, 190)[:2]; lathe('post', [(4.4, 0), (4.4, 1.5), (2.6, 3), (2.6, 11), (3.6, 12), (3.6, 14), (2, 15.4), (.01, 15.8)], CHROME if a != 90 * s else CREAM, 32, 30, (x, y))
    # the windows with the date (above) and the next event (below)
    for s, t, y, w in (('', 'WED 17', 128, 104), ('event', '12:30', -108, 104)):
        g = L['win' + s] = light('win' + s, P['fig'], 1.); o = rr(w, 33, 8, 0, y, 10); plate('frame', [rr(w + 7, 40, 11, 0, y, 10), o], 0, 6.5, CHROME, 1.8, 4); plate('win', [o], .2, 2., NAVY, .3); part('facts' if WATCH else ''); put(t, 14 if s else 0, y, 19.5, 2., 1.4, g, 'barlowsemicondensed_700', bevel=.3, gap=1.03)
        if s: sign(s, -34, y, 2., 20, g, 1.4, .3)
        part('')
    # three small lamps between the caps above, one arrow row below
    for i, x in enumerate((-30, 0, 30)): g = L[f'dot{i}'] = light(f'dot{i}', P['cor'], 2.); y = math.sqrt(177 ** 2 - x * x); lathe('dring', [(7.4, 0), (7.2, 1.8), (5.8, 2.2), (5.4, 1)], CHROME, 40, 0, (x, y)); lathe('dlamp', [(5.8, .4), (4.8, 2), (2.6, 2.8), (.01, 3)], g, 40, 0, (x, y))
    # flippers
    for s, p in ((1, 'fl'), (-1, 'fr')):
        part(p); x, y = -s * 62, -150; A = [(x - 9 * math.sin(a), y + 9 * math.cos(a)) for a in np.linspace(0, math.pi, 14)]; B = [(x + 47 + 4.6 * math.sin(a), y - 4.6 * math.cos(a)) for a in np.linspace(0, math.pi, 12)]; O = A + B if s > 0 else [(2 * x - a, b) for a, b in [(p_[0], p_[1]) for p_ in [(x - 9 * math.sin(a), y + 9 * math.cos(a)) for a in np.linspace(0, math.pi, 14)] + [(x + 47 + 4.6 * math.sin(a), y - 4.6 * math.cos(a)) for a in np.linspace(0, math.pi, 12)]]]
        c = np.array(O).mean(0); plate('rubber', [O], 4, 9, CREAM, 2.4, 4); plate('flip', [[tuple(c + (np.array(p_) - c) * (.93, .70)) for p_ in O]], 12, 3.4, cor, 1.2, 3); lathe('pin', [(4.4, 15), (4.4, 16.4), (3, 17.6), (.01, 18)], CHROME, 32, 30, (x, y))
    part('')
    # the tray with the balls that wait: the messages
    tray = [at(a, 212)[:2] for a in np.linspace(155, 205, 40)]; plate('tray', [ribbon(tray, 25, True)], 0, 1.4, mat('trayf', ('#123f8c', '#7a1f58', '#0c5c4c', '#7c1f18')[look], .3, 0., Coat_Weight=1., Coat_Roughness=.05, Emission_Color=('#1d6fd0', '#b03a86', '#1f9a80', '#c0392b')[look], Emission_Strength=.16), .4); tube('lip', [(*p, 2.2) for p in ribbon(tray, 25, True)], 1.5, CHROME, 10, True)
    part('facts' if WATCH else ''); sign('mail', 0, -186, .2, 19, L.setdefault('mail', light('mail', '#ffc878', 1.6)), 1.6, .3); part('')
    for i in range(2): part(f'wait{i}'); ball('b', (0, 0, 9.6), 8.6, CHROME, seg=64)
    part('ball'); ball('b', (0, 0, 9.4), 9.2, CHROME, seg=64); part('')
    studio6(.80, 11, (1, .93, .84), 46, .22)


def thin(P, d=1.6):
    """fewer points, even steps: a clean wire along an outline"""
    Q = np.array(list(P) + [P[0]]); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]); t = np.linspace(0, s[-1], max(12, int(s[-1] / d)), endpoint=False); return np.column_stack([np.interp(t, s, Q[:, 0]), np.interp(t, s, Q[:, 1])])


HIT = [(BA, ORB - 5.5), (180 - BA, ORB - 5.5), (180 + BA, ORB - 5.5), (360 - BA, ORB - 5.5)]


def path(t):
    """where the ball is: it hits cap (second % 4) at each full second. Above, left and right it runs in the outer lane; below it comes over the flippers."""
    k = int(t // 1); f = t - k; i = k % 4; g = f ** .86
    if i == 1:                                                  # from the lower right cap over the right flipper, a kick, to the lower left cap
        A, B, D, E = np.array((128., -163.)), np.array((26., -160.)), np.array((-26., -172.)), np.array((-128., -163.)); a = min(1., f / .5); b = max(0., f / .5 - 1)
        q = A + (B - A) * a + np.array((0, 9)) * math.sin(math.pi * a) * .0 if f < .5 else B + (E - B) * b + np.array((0, 34)) * math.sin(math.pi * b) * .55; return float(q[0]), float(q[1])
    a0 = HIT[i][0]; a1 = HIT[(i + 1) % 4][0] + (360 if i == 3 else 0); S = {0: (a0, 142.), 2: (218., a1), 3: (a0, a1)}[i]; a = mix(S[0], S[1], g); r = ORB - 5.5 * (math.exp(-(f / .12) ** 2) + math.exp(-((1 - f) / .12) ** 2)); x, y = at(a, r)[:2]
    if i == 0: e = ease((f - .8) / .2); x, y = mix(x, 128., e), mix(y, -163., e)
    if i == 2: e = 1 - ease(f / .2); x, y = mix(x, -128., e), mix(y, -163., e)
    return x, y


def still_lamps(n):
    """for the watch: every lamp low, or lit, or hot; the ball where the loved picture has it"""
    q = float(n.t >= LIT); h = float(n.t >= HOT); move('ball', x=path(3636.17)[0], y=path(3636.17)[1]); move('fl', a=24, about=(-62, -150)); move('fr', a=-24, about=(62, -150)); p = at(180 - 2.42, 212); move('wait0', x=p[0], y=p[1]); move('wait1', x=p[0], y=p[1])
    for i, c in enumerate(CAPS): c = c[4]; shine(L[f'cap{i}'], (.30 if c == 'cor' else .22) + .75 * q); shine(L[f'cap{i}b'], 1.6 + 9 * q)
    for i in range(36): shine(L[f'rim{i}'], 1.6 + 1.6 * q * (i % 3 == 0) + 9 * h)
    for i in range(3): shine(L[f'dot{i}'], 1.1 + 2.4 * q)


def pose(n):
    if WATCH: return still_lamps(n)
    t = n.t + 3600 if n.i is not None else 3636.17; x, y = path(t); X2, Y2 = path(t + .01); move('ball', x=x, y=y); k = int(t) % 4; f = t - int(t); w = late(n, .12); u = n.new if n.i is not None else -9.
    for i, (s, tt, a, b, c) in enumerate(CAPS):
        g = math.exp(-f / .30) if i == k else 0.; v = math.exp(-((u - .12 - .13 * ((i + 1) % 4)) / .16) ** 2) + math.exp(-((u - .78 - .1 * ((i + 1) % 4)) / .16) ** 2); q = max(g, v); shine(L[f'cap{i}'], (.30 if c == 'cor' else .22) + (.75 if c == 'cor' else .75) * q); shine(L[f'cap{i}b'], 1.6 + 9 * q); move(f'cap{i}r', z=-8 * g); move(f'cap{i}', z=-2.5 * g)
    for i in range(36): v = sum(math.exp(-((u - o - i * .017) / .07) ** 2) for o in (.0, .62)); shine(L[f'rim{i}'], 1.6 + 1.6 * (i % 3 == int(n.t * 4) % 3) + 9 * v)
    for i in range(3): shine(L[f'dot{i}'], 1.1 + 2.4 * (i == int(n.t * 4) % 3) + 5 * math.exp(-((u - .3 - .1 * i) / .1) ** 2))
    fl = math.exp(-((f - .56) / .075) ** 2) if k == 1 else 0.; end = 0.
    if n.i is not None:
        for m in (88, 114): end = max(end, math.exp(-((n.i - m) / 1.8) ** 2))
    fl = max(fl, end, math.exp(-((u - .10) / .08) ** 2)); move('fl', a=24 - 50 * fl, about=(-62, -150)); move('fr', a=-24 + 50 * fl, about=(62, -150))
    a = 180 - 15.5 * late(n, .16); d = 2.42 + max(0, abs(late(n, .1) - late(n, .26))) * 1.1
    for i, s in ((0, -1), (1, 1)): b = min(202.5, max(157.5, a + s * d)); p = at(b, 212); move(f'wait{i}', x=p[0], y=p[1])
    for i in range(4): shine(L[f'fig{i}'], 1.12 + .9 * math.exp(-((u - .05 - .1 * i) / .12) ** 2))
    for v in ('old', 'new'): shine(L['fig4' + v], 1.12 + 2. * math.exp(-(u / .16) ** 2)); move('f' + v, show=(v == 'new') == (u >= 0))
