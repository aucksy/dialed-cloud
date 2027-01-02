"""SUSHI BAR: the counter of a small sushi bar from above, pale cypress. A belt runs by with small plates and never stops; on the counter lies the time in black lacquer, the facts stand on small wooden name tags. At the new minute chopsticks come in and take one piece."""
exec(open(os.path.join(HERE, 'info_w5kit.py'), encoding='utf8').read(), globals())
LEAN, SWING, GLOW, EXP = 7., 20., 0., .1
OY, R0, STEP, N0 = -400., 560., 11., range(-9, 4)                                             # the middle of the belt's circle, its radius, degrees from plate to plate
GLAZE = ['#2f4f74', '#d58a6c', '#f2ece0', '#8fb5a3', '#b9c6c9']
KINDS = ['salmon', 'maki', 'tuna', 'egg', 'prawn']
SPEED = 2.2                                                                         # degrees in a second


def squircle(a, e=2.6): return (np.abs(np.cos(a)) ** e + np.abs(np.sin(a)) ** e) ** (-1 / e)
def grains(x, y, a, L, W, z0, h, seed, m):
    """a bed of rice: about 260 grains round and on a soft block"""
    g = np.random.default_rng(seed); u, v = np.meshgrid(np.linspace(0, 2 * np.pi, 8, endpoint=False), np.linspace(0, np.pi, 6)); B = np.stack([np.cos(v) * 2.5, np.sin(v) * np.cos(u) * 1.0, np.sin(v) * np.sin(u) * 1.0], -1).reshape(-1, 3); i, j = np.meshgrid(np.arange(5), np.arange(8), indexing='ij'); f = np.stack([i * 8 + j, (i + 1) * 8 + j, (i + 1) * 8 + (j + 1) % 8, i * 8 + (j + 1) % 8], -1).reshape(-1, 4); V, F, C = [], [], []; r = math.radians(-a); R = np.array([[math.cos(r), -math.sin(r), 0], [math.sin(r), math.cos(r), 0], [0, 0, 1]]); k = 0
    for q in range(300):
        t = g.uniform(0, 6.283); s = squircle(t); e = g.uniform(.1, 1.35); p = np.array([math.cos(t) * s * L / 2 * math.cos(max(0, e - .5)) ** .5, math.sin(t) * s * W / 2 * math.cos(max(0, e - .5)) ** .5, z0 + h * min(1, math.sin(e) * 1.05)]); A = np.linalg.qr(g.normal(size=(3, 3)))[0]; V.append(B * g.uniform(.85, 1.1) @ A.T + p); F.append(f + 48 * k); k += 1; C.append(np.broadcast_to(rgb('#fbf7ec') * g.uniform(.93, 1.), (48, 3)))
    V = np.concatenate(V) @ R.T + (x, y, 0); return cmesh('rice', V, np.concatenate(F), np.concatenate(C), m)


def slab(x, y, a, L, W, z0, crown, thick, colour, m, bend=.9, tail=0.):
    """a slice that lies over the rice: round edges, it hangs down at the ends"""
    def f(u, v):
        v = v * 2 - 1; r = np.maximum(np.abs(u), np.abs(v)); t = np.arctan2(v, u); q = squircle(t, 3.4); rr_ = r * np.maximum(np.abs(np.cos(t)), np.abs(np.sin(t))) ** 0; X, Y = np.cos(t) * q * r, np.sin(t) * q * r; edge = np.clip((r - .86) / .14, 0, 1); z = z0 + crown * (1 - .55 * np.abs(X) ** 2.6 * bend - .35 * np.abs(Y) ** 2.4) - thick * (1 - np.sqrt(np.clip(1 - edge ** 2, 0, 1))); wx = 1 + .03 * np.sin(Y * 5 + x); px_, py_ = X * L / 2 * wx, Y * W / 2 * (1 - tail * np.clip(X, 0, 1) ** 2) + 1.2 * np.sin(X * 2.2 + y); C = colour(X, Y, edge); k = math.radians(-a); c, s = math.cos(k), math.sin(k); return np.stack([x + px_ * c - py_ * s, y + px_ * s + py_ * c, z], -1), C
    return sheet('slab', f, 110, 110, m)


def salmon(X, Y, e): w = .5 + .5 * np.sin((X * 3.1 + np.abs(Y - .15) * 1.15) * 5.2 + .5 * np.sin(Y * 4)); k = np.clip((w - .74) / .18, 0, 1)[:, None] * .78; return rgb('#f4713a') * (1 - k) + rgb('#ffd9bd') * k
def tuna(X, Y, e): w = .5 + .5 * np.sin((X * 2.2 + Y * .9) * 7 + np.sin(Y * 3)); k = np.clip((w - .8) / .2, 0, 1)[:, None] * .22; return rgb('#a8142a') * (1 - k) + rgb('#e2707a') * k
def egg(X, Y, e): w = .5 + .5 * np.sin(Y * 15 + .6 * np.sin(X * 3)); k = (np.clip(w - .55, 0, 1) * .25 + .18 * e)[:, None]; return rgb('#ffcf45') * (1 - k) + rgb('#d98f22') * k
def prawn(X, Y, e): w = .5 + .5 * np.sin((X - .28 * Y ** 2) * 15); k = np.clip((w - .42) / .35, 0, 1)[:, None] * (.45 + .5 * np.abs(Y))[:, None]; t = np.clip((X - .72) / .1, 0, 1)[:, None]; return (rgb('#fff1e6') * (1 - k) + rgb('#f0622e') * k) * (1 - t) + rgb('#d93a1c') * t


def food(kind, m, seed):
    """the pieces of one plate, round 0,0, the long side across the belt's way"""
    Z = 7.
    if kind == 'maki':
        for i, (x, y) in enumerate(((-15, 9), (14, 11), (1, -15))):
            lathe('nori', [(13.2, Z - 2), (14.4, Z - 2), (14.6, Z + 15), (14., Z + 16.5), (13.2, Z + 15.5)], m['nori'], 60, 0, (x, y)); g = np.random.default_rng(seed + i); ball('bed', (x, y, Z + 11), 13.4, m['white'], (1, 1, .3)); k = m['rice']
            u, v = np.meshgrid(np.linspace(0, 2 * np.pi, 8, endpoint=False), np.linspace(0, np.pi, 6)); B = np.stack([np.cos(v) * 2.3, np.sin(v) * np.cos(u), np.sin(v) * np.sin(u)], -1).reshape(-1, 3); fi, fj = np.meshgrid(np.arange(5), np.arange(8), indexing='ij'); f = np.stack([fi * 8 + fj, (fi + 1) * 8 + fj, (fi + 1) * 8 + (fj + 1) % 8, fi * 8 + (fj + 1) % 8], -1).reshape(-1, 4); V, F = [], []
            for q in range(70): a, r = g.uniform(0, 6.283), math.sqrt(g.uniform(.22, 1)) * 11.6; A = np.linalg.qr(g.normal(size=(3, 3)) * (1, 1, .5))[0]; V.append(B @ A.T * .95 + (x + r * math.cos(a), y + r * math.sin(a), Z + 14.6)); F.append(f + 48 * q)
            V = np.concatenate(V); cmesh('rice', V, np.concatenate(F), np.broadcast_to(rgb('#fbf7ec'), V.shape), k); hue = '#7fb04a'; core = matte('core' + hue, hue, .3); psh(core).inputs['Coat Weight'].default_value = .5; o = plate('core', [rr(9.5, 9.5, 2.4, x, y)], Z + 8, 8.2, core, 1.2); [plate('skin', [rr(9.5, 1.5, .7, x, y + 4.3)], Z + 8.1, 8.4, m['skin'], .4)]
        return
    for i, (dx, a) in enumerate(((-14, 86), (14, 94))):
        p = TAG
        if kind == 'salmon' and i: part(p + 'take')
        grains(dx, 0, a, 42, 15, Z - 1, 9, seed + i, m['rice']); c = dict(salmon=salmon, tuna=tuna, egg=egg, prawn=prawn)[kind]; slab(dx, 0, a, 56 if kind != 'egg' else 48, 22 if kind != 'egg' else 20, Z + 9.5, 7 if kind != 'egg' else 9, 4.5 if kind != 'egg' else 8, c, m['wet'] if kind != 'egg' else m['egg'], .9 if kind != 'egg' else .25, .35 if kind == 'prawn' else 0)
        if kind == 'egg': slab(dx, 0, a + 90, 21.6, 7.5, Z + 10.3, 9, 8, lambda X, Y, e: np.broadcast_to(rgb('#1d2a22'), (len(X), 3)) * 1., m['band'], .25)
        if kind == 'prawn': t = 27; r = math.radians(90 - a + 0); ux, uy = math.cos(math.radians(-a)), math.sin(math.radians(-a)); [slab(dx + ux * 32 - uy * s * 4, uy * 32 + ux * s * 4, a + s * 22, 14, 7, Z + 5, 2, 1.5, lambda X, Y, e: np.broadcast_to(rgb('#d9401f'), (len(X), 3)) * 1., m['wet'], .3) for s in (-1, 1)]
        part(p)


def build():
    desk = wood('desk', '#d3ab77', '#edcfa0', 0, .55, .22); k = R0 - 54; a = np.linspace(-40, 40, 160)
    edge = lambda r: [(r * math.sin(math.radians(q)), OY + r * math.cos(math.radians(q))) for q in a]
    plate('desk', [edge(k - 4) + [(500, -400), (-500, -400)]], -20, 20, desk, 2.4); plate('back', [edge(R0 + 400) + edge(R0 + 58)[::-1]], -20, 20, wood('back', '#b98d5a', '#d8b27e', 0, .55, .22), 2.4)
    steel = brushed('steel', (.80, .81, .80), .24)
    for r in (k + .5, R0 + 53.5): plate('rail', [edge(r + 2.4) + edge(r - 2.4)[::-1]], -6, 9, steel, 1.1)
    rub = matte('belt', ('#39423f', '#4a2b2b', '#2d3a4a', '#e7e0d2')[look], .55); grain(rub, 90, .2, .006); plate('under', [edge(R0 + 56) + edge(k)[::-1]], -24, 4, matte('under', '#15110d'), .2)
    M = dict(rice=painted('rice', .42, .18, 0, .25), white=matte('white', '#f4efe2', .6), nori=matte('nori', '#16211a', .5), wet=painted('wet', .22, .10, 0, .7), egg=painted('egg', .4, .06, 0, .3, grain_=20), band=painted('band', .5, 0, 0, .15), skin=matte('skin', '#2f6a2c', .3)); noise(M['nori'], 30, 3, (1, 1, .3), .01, .5)
    for i in range(-5, 6):                                                            # the belt: round scales that lie over each other, a plate on each second one
        part('belt'); c = np.array(at(i * STEP, R0)[:2]) + (0, OY)
        for h in (-.25, .25): b = i * STEP + h * 2 * STEP / 2; q = [(at(b + s * .245 * STEP, r)[0], at(b + s * .245 * STEP, r)[1] + OY) for s, R_ in ((1, np.linspace(R0 - 49, R0 + 49, 12)), (-1, np.linspace(R0 + 49, R0 - 49, 12))) for r in R_]; plate('scale', [q], -8, 5, rub, 1.)
    for i in N0:
        p = f'd{i}'; part(p); gl = gloss(f'gl{i}', GLAZE[i % 5], .05); lathe('dish', [(0, 1), (26, 1), (28, -2), (30, -2), (31, 1.5), (42, 5), (46, 8.5), (46.8, 9.6), (46.2, 10.6), (44.6, 10.4), (40, 7.4), (30, 5.2), (0, 5)], gl, 160, 50); lathe('foot', [(43.9, 10.3), (45.4, 10.75), (46.4, 10.35)], gloss(f'rim{i}', '#a9763f' if i % 5 in (2, 3) else '#f4efe6', .1), 160, 0); food(KINDS[i % 5], M, 100 + 7 * i); part(p)
    # the time in black lacquer on the counter
    part(''); lac = gloss('lacquer', '#0d0c0d', .06); F = 'mincho_700'; yt, H = 0, 96
    for s, x in (('1', -166), ('0', -100), (':', -50), ('0', 0)): put(s, x, yt, H, 1., lac, F, 1.6, .8, wide=.78, grow=1.)
    for v in '89': part('t' + v); put(v, 66, yt, H, 1., lac, F, 1.6, .8, wide=.78, grow=1.)
    part('')
    # soy in a small bowl
    sx, sy = 151, -6; lathe('soybowl', [(16, 0), (17, 3), (30, 8), (38, 15), (40.5, 20), (39.8, 21.3), (38.3, 21), (35, 15.5), (26, 9), (0, 6)], gloss('glaze', '#f2ece0', .05), 200, 50, (sx, sy)); lathe('blue', [(38.6, 21.1), (39.8, 21.35), (40.5, 20.2)], gloss('blue', '#2f4f74', .1), 200, 0, (sx, sy)); part('soy'); lathe('soy', [(0, 13.6), (33.5, 13.6), (34.6, 14.2)], mat('soy', '#1e0a04', .05, 0., Coat_Weight=1., Coat_Roughness=.02), 160, 0, (sx, sy)); part('')
    # name tags of wood
    tag = wood('tag', '#efd9b0', '#fdf0d4', 90, .9, .1); ink = matte('ink', '#16130f', .55); red = matte('red', '#c23a22', .55); g = np.random.default_rng(5)
    def label(s, t, x, y, w, a, h=35):
        plate('tag', [shift(rr(w, h, 3), x, y, a)], .2, 5.5, tag, 1.); i = 22; wd = len(t.replace(',', '').replace(':', '').replace('°', '')) * 12.3 + (5 if set(t) & set(',:°') else 0) + (5 if '%' in t else 0); r = math.radians(-a); u0 = -(i + 7 + wd) / 2 if s else -wd / 2 - 3.5; X = lambda u, v=0: (x + u * math.cos(r) - v * math.sin(r), y + u * math.sin(r) + v * math.cos(r))
        if s: p = X(u0 + i / 2); sign(s, *p, 5.5, i, red, .5, .1, a); p = X(u0 + i + 7 + wd / 2)
        else: p = X(0)
        put(t, *p, 18.5, 5.65, ink, 'jost_600', .12, .04, a)
    label('steps', '6,432', -129, -91, 112, -1.2); label('heart', '68', -28, -92, 74, 1.); label('battery', '78%', 62, -91, 92, -.6); label('sun', '21°', 154, -92, 76, 1.4); label('', 'WED 17 JUN', -74, -139, 142, .8); label('event', '12:30', 72, -139, 126, -.8)
    # chopsticks on a rest
    st = gloss('stick', '#8c2a1c', .12); rest = gloss('rest', '#2f4f74', .06); ball('rest', (-82, -184, 3), 8, rest, (1, 2, .7))
    for y0, y1 in ((-181, -182.5), (-188, -190)): tube('stick', [(-112, y0, 9), (100, y1, 4)], np.array([1.3, 3.1]), st, 14)
    for b in (0, 1): part(f'chop{b}'); tube('chop', line([(0, 0, 0), (110, 12, 26), (250, 26, 60)], 24), np.linspace(1.5, 4.2, 24), st, 16); tube('tip', [(0, 0, 0), (26, 2.8, 6.2)], np.array([1.62, 2.1]), matte('tip', '#1a1210', .4), 12)
    part(''); sun(322, 48, 3.3, (1, .95, .86), 3.5); sky('#a9a296', '#f2f5f7', .7); lamp(318, 62, (4.6, 4.4), 4.5, (1, .97, .92), see='shine'); lamp(345, 74, (5, .8), 7, see='shine'); lamp(110, 50, (6, 3), 1., (.9, .95, 1), see='shine')


def pose(n):
    turn = SPEED * (n.t - 36) + 3.2; wrap = math.floor(turn / (STEP * 1) + .5); move('belt', turn - wrap * STEP, about=(0, OY)); tremb = .5 * late(n, .06)
    D = {}
    for i in N0: a = i * STEP + turn + tremb; p = at(a, R0); D[i] = (p[0], p[1] + OY, a); move(f'd{i}', a, x=p[0], y=p[1] + OY)
    # the chopsticks take the second piece of the salmon that passes at the new minute
    i = min((q for q in D if KINDS[q % 5] == 'salmon'), key=lambda q: abs(q * STEP + SPEED * 24.6 + 3.2 - 4)); x, y, a = D[i]; q = n.new; r = math.radians(-a); gx, gy = x + 14 * math.cos(r), y + 14 * math.sin(r); come = ease((q + .9) / .8); go = ease((q - .45) / 1.1); grip = ease((q - .0) / .25); lift = ease((q - .22) / .4)
    ox, oy = (1 - come) * 190 + go * 210, (1 - come) * 170 + go * 190; up = 34 * lift + 20 * (1 - come); show = -.95 < q < 1.6; w = mix(13.5, 10.2, grip)
    move(f'd{i}take', a, x=x + go * 210, y=y + go * 190, z=up, show=q < 1.6)
    for b in (0, 1): move(f'chop{b}', -40 + (4 if b else -4) * (1 - .4 * grip), x=gx + ox + (-1 if b else 1) * w * math.cos(r), y=gy + oy + (-1 if b else 1) * w * math.sin(r), z=17 + up, show=show)
    for j in D:
        if KINDS[j % 5] == 'salmon' and j != i: move(f'd{j}take', D[j][2], x=D[j][0], y=D[j][1])
    k = ease((n.new + .12) / .35); move('t8', z=-5 * k, show=k < 1); move('t9', z=-5 * (1 - k), show=k > 0)
    s = late(n, .1); move('soy', 0, about=(151, -6, 14), tip=6 * abs(s), toward=270 if s > 0 else 90)
