"""TYPIST: a round field of sculpted key caps that fills the whole watch. Four big keys are the time, each other key is a fact. Somebody types: one key goes down each second and its light flashes. A new minute sends a ring of light through all keys; the wrist presses the keys on the side where you lean."""
PARTS = 'APART' in globals()                                                          # taken apart for the watch (info_parts.py)
LEAN, SWING, GLOW, EXP = 9., 34., .25, .45
CAPS = [('#ece6d8', '#26262b', '#86c7b0', '#f0785f', '#2b2c33', '#f3c66b'), ('#23252d', '#f1ece0', '#3b4a63', '#e2a13a', '#ece6d8', '#54606e'), ('#f6c9cf', '#54283a', '#bcd9ea', '#fff3dc', '#6a3550', '#f3dfa0'), ('#f4f3ef', '#1c2f6b', '#2c49a8', '#e8432e', '#1c2f6b', '#dfe3ee')][look]      # cap, ink, second colour, accent, dark cap, third colour
RO, GAP = 229., 7.
KEYS = {}                                                                          # name: (x, y) of its middle
LIT = {}
#        name     x0   x1    y0   y1   colour  sign  words  text x, y
CELLS = [('d0', -240, -110, -57, 57, 0), ('d1', -110, 0, -57, 57, 0), ('d2', 0, 110, -57, 57, 0), ('d3', 110, 240, -57, 57, 0),
         ('steps', -240, -97, 57, 144, 1), ('heart', -97, 0, 57, 144, 3), ('temp', 0, 97, 57, 144, 5), ('battery', 97, 240, 57, 144, 0),
         ('mail', -240, -97, -144, -57, 0), ('rain', -97, 0, -144, -57, 1), ('rise', 0, 97, -144, -57, 0), ('city', 97, 240, -144, -57, 1),
         ('top', -240, 240, 144, 240, 2), ('long', -240, 240, -240, -144, 0)]
FACTS = dict(steps=('steps', '6432', -149, 100), heart=('heart', '68', -48.5, 100), temp=('sun', '21°', 48.5, 100), battery=('battery', '78', 147, 100), mail=('mail', '2', -145, -101), rain=('drop', '10%', -48.5, -101), rise=('sunrise', '5:24', 48.5, -101), city=('globe', '0:38', 145, -101))
SETS = [('steps', 'temp', 'mail', 'rise'), ('heart', 'battery', 'rain', 'city'), ('d0', 'd2', 'top', 'long'), ('d1', 'd3')]      # keys that are pressed in one picture: none touches another one
APART = dict(live=('words', 'd3new'), base=dict(w=(0, -1, 1), lean=False), layers={f'press{k}': dict(parts=('*',), also=True, clear=False, t=100. + k) for k in range(4)})      # the whole dial with these keys down; info_typist_take.py cuts them out
ORDER = ['heart', 'city', 'steps', 'long', 'temp', 'mail', 'battery', 'rain', 'top', 'rise']


def cell(b, d, r, n=168):
    """the outline of one key: its field of the round board, d smaller on each side, with round corners r (rectangle and circle cut each other: always convex)"""
    x0, x1, y0, y1 = [v + s * (GAP / 2 + d + r) if abs(v) < 239 else v for v, s in zip(b, (1, -1, 1, -1))]; R = RO - d - r; a = np.linspace(0, 2 * math.pi, 1440, endpoint=False); q = [(R * math.cos(t), R * math.sin(t)) for t in a]; q = [p for p in q if x0 <= p[0] <= x1 and y0 <= p[1] <= y1]
    for x in (x0, x1):
        if abs(x) < R: q += [(x, y) for y in (-math.sqrt(R * R - x * x), math.sqrt(R * R - x * x), y0, y1) if y0 - 1e-6 <= y <= y1 + 1e-6 and x * x + y * y <= R * R + 1e-3]
    for y in (y0, y1):
        if abs(y) < R: q += [(x, y) for x in (-math.sqrt(R * R - y * y), math.sqrt(R * R - y * y)) if x0 - 1e-6 <= x <= x1 + 1e-6]
    P = np.array(q); t = np.linspace(0, 2 * math.pi, n, endpoint=False); u = np.column_stack([np.cos(t), np.sin(t)]); return P[np.argmax(P @ u.T, 0)] + r * u


def key(p, b, cap, H=30., r=10.):
    """one cap: straight foot, a waist that leans in, a soft hollow top"""
    part(p); R = [(cell(b, 0, r), 0.), (cell(b, .3, r), 3.)]
    for q in np.linspace(0, 1, 7)[1:]: R.append((cell(b, 5.6 * q ** .8, r + 1.5 * q), 3 + (H - 5) * q))
    for q in np.linspace(0, 1, 5)[1:]: a = q * math.pi / 2; R.append((cell(b, 5.6 + 2.4 * (1 - math.cos(a)), r + 1.5), H - 2 + 2.2 * math.sin(a)))
    loft('cap', R, cap, dish=3., sharp=0); return H + .25


def build():
    c = CAPS; stuff = [grain(matte(f'cap{i}', c[j], .40), 160, .10) for i, j in enumerate((0, 2, 4, 3, 0, 5))]; ink, pale = matte('ink', c[1], .5), matte('pale', c[0], .5); on = lambda k: pale if k == 2 else ink
    plate('floor', [disc(239)], -14, 4, mat('floor', '#08080a', .5), .5); A, B = [np.array(hexc(q[look])) for q in (('#ff7a30', '#ff9a2a', '#ff4f9a', '#ff4a2a'), ('#ff2f86', '#ff3d5a', '#5ab4ff', '#2f6bff'))]
    lathe('frame', [(231, -14), (231, 20), (232.5, 23), (237, 23.5), (240.5, 21), (241, -14)], brushed('frame', ('#d6cfc2', '#8d8f96', '#e7b7a4', '#c9ccd4')[look], .25, True), 360)
    for p, *b, k in CELLS:
        o = cell(b, 0, 10); x, y = o.mean(0); KEYS[p] = (float(x), float(y)); g = light(f'lit_{p}', '#ffffff', 2.); psh(g).inputs['Emission Color'].default_value = tuple(A + (B - A) * (x + 180) / 360); LIT[p] = g; part(''); plate(f'glow_{p}', [cell(b, -GAP / 2 - .2, 10)], -9.5, 1., g, .2)
        if p[0] == 'd' and p[1].isdigit():
            i = int(p[1]); X = (-164, -55, 55, 164)[i]
            for v in ('old', 'new') if i > 2 else ('old',): z = key(p + v, b, stuff[0], 34, 12); PARTS and part('words'); text('1008'[i] if v == 'old' else '1009'[i], X, -1, z - .6, 122, ink, 'manrope_800', .6, .12)
            continue
        z = key(p, b, stuff[k])
        if PARTS: part('words')
        if p in FACTS: s, t, X, Y = FACTS[p]; sign(s, X, Y + 17, z - .9, 25, on(k), .9, .12); text(t, X, Y - 14.5, z - .6, 33, on(k), 'manrope_800', .5, .1)
        elif p == 'top': sign('event', -56, 186, z - 1.2, 33, pale, .9, .12); text('Lunch', 20, 199, z - .8, 27, pale, 'manrope_800', .5, .1); text('12:30', 20, 172, z - .8, 32, pale, 'manrope_800', .5, .1)
        else: text('WED 17', 0, -180, z - .8, 42, ink, 'manrope_800', .5, .1)
    part(''); studio(.8, 15, (1, .96, .9), 44)


def apart(n):
    """for the watch: the keys at rest, or (t = 100 + k) those of the set k down, with their light"""
    k = int(n.t) - 100; down = SETS[k] if 0 <= k < 4 else ()
    for p in KEYS: move(p + 'old' if p[0] == 'd' and p[1].isdigit() else p, z=-10. * (p in down)); shine(LIT[p], 1.15 + 7.5 * (p in down))


def pose(n):
    if PARTS: return apart(n)
    q = n.f; hit = ORDER[n.tick % len(ORDER)]; new = n.new; X3, Y3 = KEYS['d3']
    for p, (x, y) in KEYS.items():
        press = ease(q / .09) * (1 - ease((q - .16) / .2)) if p == hit and not (n.tick == 0 and n.i is not None) else 0.; far = math.hypot(x - X3, y - Y3); ring = math.exp(-((new - .1 - far / 420) / .1) ** 2) if p != 'd3' else 0.; side = max(0., n.w * x / 175) ** 1.3
        if p == 'd3': press = 2.2 * ease((new + .22) / .2) * (1 - ease((new - .04) / .22))
        z = -10 * press - 4 * ring - 9 * side; shine(LIT[p], 1.15 + .45 * n.pulse + 7 * min(1.3, press) + 8 * ring + 3.2 * side)
        if p[0] == 'd' and p[1].isdigit():
            for v in ('old', 'new') if p == 'd3' else ('old',): move(p + v, z=z, show=p != 'd3' or (new >= 0) == (v == 'new'))
        else: move(p, z=z)
