"""MONOBLOC: one block of titanium. The time and all the facts are milled into it and light burns on the floor of every pocket. Seconds: 60 pits round the edge light up one after the other. New minute: the floor of the figure comes up, the metal is closed for a moment, and the new figure sinks in."""
exec(compile(open(os.path.join(HERE, 'info_b1_kit.py'), encoding='utf8').read(), 'info_b1_kit.py', 'exec'), globals())
LEAN, SWING, GLOW, EXP = 11., 44., .2, .1
BAR, FIELD, HOT, LOW, FACT = [((.40, .385, .37), (.17, .168, .17), '#ffc85c', '#dc2e00', '#ffab4a'), ((.74, .75, .77), (.42, .43, .45), '#7fe6ff', '#1277ff', '#d8f4ff'), ((.05, .05, .055), (.028, .028, .032), '#ffffff', '#cfd8e8', '#e8eefc'), ((.80, .55, .36), (.42, .27, .18), '#fff0c8', '#ffb03c', '#ffe7bd')][look]
S = json.load(open(os.path.join(HERE, 'info_data', 'b1_shapes.json')))
YT, HT = 8., 110.
FACTS = [('mono_t0', 'heart', '68', -105, 1), ('mono_t1', 'sun', '21°', 0, 1), ('mono_t2', 'battery', '78%', 105, 1), ('mono_b0', 'steps', '6432', -111, 0), ('mono_b1', 'drop', '10%', -36, 0), ('mono_b2', 'mail', '2', 36, 0), ('mono_b3', 'event', '12:30', 111, 0)]
PITS = {}


def inner(P): c = np.array(P).mean(0); return [tuple(c + (np.array(p) - c) * .92) for p in P]


def build():
    body, deck = cut('body', BAR, .4, .07), [cut('deck0', FIELD, .36, .12, 'brush', 38, .30), cut('deck1', FIELD, .36, .12, 'brush', -38, .30)]; base = mat('base', tuple(c * .35 for c in FIELD), .5, 1.)
    plate('base', [disc(238)], -30, 6, base, .5); (F, cx), (N, _) = row('1008', 0, YT, HT, 'mill', .085, .155, .15), row('1009', 0, YT, HT, 'mill', .085, .155, .15); colon = [rr(17, 17, 5, cx, YT + 23), rr(17, 17, 5, cx, YT - 23)]
    flat = lambda G: [P for g in G for P in g]
    part('barold'); plate('bar', [S['mono_bar']] + flat(F) + colon, -20, 32, body, 3., 1); part('barnew'); plate('bar', [S['mono_bar']] + flat(N) + colon, -20, 32, body, 3., 1); part('')
    global HOTS; HOTS = {}
    for q in ('main', 'last'): HOTS[q] = hot(mat('hot' + q, tuple(c * .5 for c in BAR), .5, 1., Emission_Strength=1.), LOW, HOT)
    plate('floor', flat(F[:3]) + colon, -17, 3, HOTS['main'], .2)
    part('d8'); plate('d8', F[3], -17, 3, HOTS['last'], .2); part('d9'); plate('d9', N[3], -17, 3, HOTS['last'], .2); part('')
    fact = light('fact', FACT, 1.05); hot(fact, FACT, FACT, boost=2.5)
    for i, (s, g, t, x, up) in enumerate(FACTS):
        ys, yn, hn, hs = (151, 112, 31, 28) if up else (-87, -122, 26, 22)
        if i == 1: ys, yn, hn, hs = 162, 117, 35, 38
        O = [shift(P, x, ys, 0, hs) for P in SIGNS[g]] + word(t, x + (3 if '°' in t else 0), yn, hn, 'tall', gap=.04); plate(s, [S[s]] + O, -14, 14, deck[i % 2], 1.5, 1)
    plate('date', [S['mono_date']] + word('WED 17', 0, -173, 24, 'tall', gap=.07), -14, 14, deck[1], 1.5, 1); plate('lit', [inner(S[k]) for k in S if k[:5] in ('mono_',) and k != 'mono_bar'], -8.5, 1.5, fact, .2)
    # the lit floor lies only under the fields, not in the joints
    rim = []
    for i in range(60): a = i * 6; rim.append([at(a, 222)[:2] + np.array(p) for p in (shift(rr(5.2, 14, 2.6), 0, 0, a) if i % 5 == 0 else disc(2.5, n=20))])
    plate('rim', [disc(238.5, n=360), disc(207, n=360)] + rim, -20, 31, body, 1.5, 1)
    for i in range(60): a = i * 6; PITS[i] = hot(mat(f'pit{i}', FIELD, .5, 1., Emission_Strength=0.), LOW, HOT, 4., .3, .8, 1.5); plate('pit', [[at(a, 222)[:2] + np.array(p) for p in (shift(rr(5.6, 14.4, 2.8), 0, 0, a) if i % 5 == 0 else disc(2.9, n=20))]], 2, 2, PITS[i], .1)
    glints(2.2, 110.); studio(1.05, 13, (1, .965, .92), 40); lamp(330, 80, (5, 3.4), 1.0, (1, .97, .93), see='shine'); [lamp(a, 14, (9, 1.6), k, (1, .98, .95), see='shine') for a, k in ((325, 5.), (145, 2.2))]


def pose(n):
    glint(n, 980., 1330.); new = n.new; up = ease((new + .55) / .5) * (1 - ease((new - .06) / .42)); lift = 26 * up; dark = 1 - ease((new + .5) / .35) + ease((new - .1) / .42)
    move('barold', show=new < 0); move('barnew', show=new >= 0); move('d8', z=lift, show=new < 0); move('d9', z=lift, show=new >= 0)
    breath = 1 + .05 * n.pulse; shine(HOTS['main'], 1.2 * breath); shine(HOTS['last'], 1.2 * breath * min(1., max(0., dark)))
    for i in range(60):
        lit = i <= n.s; k = .95 if lit else .03; age = n.s - i
        if lit: k += 1.6 * math.exp(-age * 1.7) * ease(age / .12 + .3)
        if 0 <= new < 1.4 and i > n.s: k = max(k, .95 * (1 - ease((new * 60 / 1.0 - i) / 8)) + 1.6 * math.exp(-((new * 60 - i) / 3.5) ** 2))
        shine(PITS[i], k)
