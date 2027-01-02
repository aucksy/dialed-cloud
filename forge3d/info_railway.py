"""RAILWAY, second try: a true marble run of polished brass on deep warm enamel. The track climbs through two loops on the right, creeps over the bridge at the foot and rushes down through two loops on the left. The steel ball needs one minute: slow up, fast down (the speed comes from the height).
In each loop stands a small station with one fact. The time stands on the enamel in ivory and brass. New minute: the figure sinks into the enamel and the next one comes up."""
exec(compile(open(os.path.join(HERE, 'info_b1_kit.py'), encoding='utf8').read(), 'info_b1_kit.py', 'exec'), globals())
PARTS = 'APART' in globals()                                                          # taken apart for the watch (info_parts.py)
LEAN, SWING, GLOW, EXP = 11., 40., .08, .22
GROUND, IVORY, RAIL, INK = [('#8c1016', '#fff4dc', (1., .74, .37), '#4a0a0d'), ('#0a4a4a', '#fff4dc', (1., .74, .37), '#062a2b'), ('#f0a81c', '#2a1c0c', (.93, .94, .96), '#fff4dc'), ('#15213f', '#f4f1ea', (.97, .62, .45), '#0d1630')][look]
GAUGE, RR, RB = 6.2, 2.0, 14.6
SIDE = dict(w=(0, -1, 1), lean=False)
APART = dict(live=('words', 'd?', 'new'), base=SIDE, figures=dict(make=lambda d, x, y: figure(str(d), x, y, 151., -.3, 9., bpy.data.materials['ivory'], bpy.data.materials['brass'], 'jost_600'), at=[(112.2, 0)]),
             layers=dict(track=dict(parts=('track',), shade=True, **SIDE), over=dict(parts=('over',)), dots=dict(parts=('dots',), shade=True), ball=dict(parts=('ball',), shade=True)))
STATIONS = [('sun', '21°', 1, 1), ('heart', '68', 1, -1), ('steps', '6432', -1, -1), ('battery', '78%', -1, 1)]


def cross(n, A, B, r, m, seg=8):
    """many short round bars from A[i] to B[i] in one body"""
    V, F = [], []; a = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    for p, q in zip(A, B):
        p, q = np.array(p, float), np.array(q, float); t = (q - p) / np.linalg.norm(q - p); u = np.cross(t, (0, 0, 1.) if abs(t[2]) < .9 else (1., 0, 0)); u /= np.linalg.norm(u); w = np.cross(t, u); k = len(V) * seg * 2; c = r * (np.cos(a)[:, None] * u + np.sin(a)[:, None] * w); V.append(np.concatenate([p + c, q + c])); F += [(k + j, k + (j + 1) % seg, k + seg + (j + 1) % seg, k + seg + j) for j in range(seg)]
    return mesh(n, np.concatenate(V), F, m, 0)


def figure(c, x, y, size, z, h, top, side, font, edge=1.5):
    """one standing figure: a brass body with an ivory face; x, y = the middle of its ink"""
    O = glyphs(c, 0, 0, size, font); P = np.concatenate([np.array(o) for o in O]); m = (P.max(0) + P.min(0)) / 2; O = [[(x + a - m[0], y + b - m[1]) for a, b in o] for o in O]
    o = plate('body', O, z, h, side, 1.6, 4); o.data.offset = (edge - 1.6) * U; plate('face', O, z + h - .5, 1.3, top, .5, 3)


def width(c, size, font): P = np.concatenate([np.array(o) for o in glyphs(c, 0, 0, size, font)]); return P[:, 0].max() - P[:, 0].min()


def build():
    global BALL; J = json.load(open(os.path.join(prep, 'track.json'))); BALL = np.array(J['ball']).T; P = np.array(J['P']); lx, ly = J['loop']; T = np.roll(P, -1, 0) - np.roll(P, 1, 0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.column_stack([T[:, 1], -T[:, 0], 0 * T[:, 0]]); N /= np.linalg.norm(N, axis=1, keepdims=True)
    en = mat('enamel', GROUND, .42, 0., Coat_Weight=1., Coat_Roughness=.10, Coat_IOR=1.62, Specular_IOR_Level=.4); e = photo(en, 'enamel.png'); link(en, e.outputs[0], psh(en).inputs['Base Color']); psh(en).inputs['Metallic'].default_value = .55; e = photo(en, 'engraved.png', True); bump(en, e.outputs[0], .018, .4); brass, steel = metal('brass', RAIL, .11), metal('ball', (1., 1., 1.), .035, Emission_Color='#ffffff', Emission_Strength=.10); ivory = gloss('ivory', IVORY, .06); ink = matte('ink', INK, .5); satin = metal('satin', RAIL, .26)
    # the ground: one plate of enamel with a soft raised border, in a brass ring
    lathe('ground', [(0, 0), (214, 0), (220, .6), (225, 2.4), (229, 5.4), (231.5, 6.4), (233.5, 6.)], en, 720, 0); lathe('rim', [(232.4, -6), (232.4, 7.4), (233.4, 9), (235, 9.6), (238, 8.8), (240.4, 5.6), (240.6, -20)], brass, 720, 0)
    # the rails, the sleepers under them, the posts
    part('track')
    for s in (-1, 1): tube('rail', P + s * GAUGE * N, RR, brass, 12, True)
    k = np.round(np.arange(0, len(P), len(P) / round(J['L'] / 17.))).astype(int) % len(P); d = np.array([0, 0, -2.3]); cross('sleeper', P[k] - (GAUGE + 1.2) * N[k] + d, P[k] + (GAUGE + 1.2) * N[k] + d, 1.2, brass)
    A, B, last = [], [], -99.
    for i in range(0, len(P), 3):
        q = P[i]; far = np.hypot(P[:, 0] - q[0], P[:, 1] - q[1]); low = (far < 19) & (P[:, 2] < q[2] - 12)
        if low.any() or (i - last) * J['L'] / len(P) < 68: continue
        last = i; A.append((q[0], q[1], 0)); B.append((q[0], q[1], q[2] - 2.4)); lathe('foot', [(0, 3.2), (2.6, 3.2), (3.4, 2.4), (5.2, 1.6), (5.8, .8), (5.8, -.4)], brass, 40, 30, xy=q[:2])
    cross('post', A, B, 1.75, brass, 14)
    if PARTS:                                                                             # the pieces of the track that lie over another piece, once more: they cover the ball when it runs below
        part('over'); H = np.array([bool(((np.hypot(P[:, 0] - q[0], P[:, 1] - q[1]) < 26) & (P[:, 2] < q[2] - 12)).any()) for q in P]); edge = np.flatnonzero(H & ~np.roll(H, 1)); print('## over', [(int(i), P[i].round().tolist()) for i in edge], flush=True)
        for i in edge:
            j = 0
            while H[(i + j) % len(P)]: j += 1
            q = np.arange(i, i + j) % len(P); [tube('rail', P[q] + s * GAUGE * N[q], RR, brass, 12) for s in (-1, 1)]; u = k[np.isin(k, q)]; cross('sleeper', P[u] - (GAUGE + 1.2) * N[u] + d, P[u] + (GAUGE + 1.2) * N[u] + d, 1.2, brass)
    part('')
    # the four stations
    for s, t, sx, sy in STATIONS:
        x, y = sx * lx, sy * ly; lathe('sr', [(31.6, 2), (31.6, 5), (32.4, 6), (33.6, 6), (34.8, 4.8), (34.8, 0)], brass, 180, xy=(x, y)); plate('sp', [disc(32, x, y)], 0, 4, ivory, .4); part('words'); sign(s, x, y + 13, 4, 18.5, ink, .7, .12); put(t, x + (2.5 if '°' in t else 0), y - 8, 20.5, ink, 4, 'show' if len(t) > 3 else 'din', thick=.7, k=1.); part('')
    part('words'); put('WED 17', 0, 122, 23, ivory, -.2, 'din', thick=2.4, bevel=.5, gap=.06); w = 58; sign('drop', -26, -122, -.2, 26, ivory, 2.4, .5); put('10%', 12, -122, 23, ivory, -.2, 'din', thick=2.4, bevel=.5); part('')
    # the time
    F, S = 'jost_600', 151.; W = [width(c, S, F) for c in '1008']; gap, col = 13., 44.; L = sum(W) + 2 * gap + col; x = -L / 2
    for i, c in enumerate('1008'):
        part(f'd{i}'); figure(c, x + W[i] / 2, 0, S, -.3, 9., ivory, brass, F)
        if i == 3: w9 = width('9', S, F); part('new'); figure('9', x + W[i] / 2, 0, S, -.3, 9., ivory, brass, F)
        x += W[i] + (gap if i != 1 else col)
        if i == 1: mid = x - col / 2
        print('## place', i, round(x - (gap if i != 1 else col) - W[i] / 2, 2), round(W[i], 2), flush=True)
    part('dots'); [(lathe('dot', [(0, 9.2), (7.6, 9.2), (8.4, 8.6)], ivory, 60, xy=(mid, y)), lathe('dotb', [(8.2, 8.7), (9., 8.2), (10., 7.), (10., -1)], brass, 60, xy=(mid, y))) for y in (22, -22)]; part('')
    part('ball'); ball('ball', (0, 0, 0), RB, steel, seg=96); part('')
    glints(2.4, 110.); sky('#3a1c12', '#fff3e2', .62); lamp(314, 47, (1.5, 1.5), 104, (1, .955, .88), see='matt', dist=13); lamp(130, 60, (8, 8), .85, (.92, .95, 1), see='matt'); lamp(320, 44, (4.6, 4.4), 2.5, (1, .98, .94), see='shine'); lamp(333, 64, (6, .6), 9, see='shine'); lamp(104, 38, (4.6, 2.4), 2., (.9, .95, 1), see='shine'); lamp(200, 36, (5, 2), 2.2, (1, .92, .84), see='shine')


def pose(n):
    glint(n, 980., 1330.); t = n.s * 20 % 1200; i = int(t); f = t - i; p = BALL[i] * (1 - f) + BALL[(i + 1) % 1200] * f; move('ball', x=p[0], y=p[1], z=p[2] + math.sqrt((RB + RR) ** 2 - GAUGE ** 2))
    new = n.new; down = ease((new + .3) / .3); up = ease((new + .05) / .36) + .04 * spring(new - .4, 2.4, 5.); move('d3', z=-13 * down, show=new < 0); move('new', z=-13 * (1 - up), show=new >= 0)
