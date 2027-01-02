"""the working drawing: blue paper with all dimensions (the facts), and for each part of the watch its outline (parts.json) and its own drawn picture.   python info_blueprint_prep.py <look> <folder>"""
import sys
from info_b5_draw import *
look, out = int(sys.argv[1]), sys.argv[2]; os.makedirs(out, exist_ok=True); Q = 4; N = 480 * Q; S = lambda a: math.sin(math.radians(a)); C = lambda a: math.cos(math.radians(a))
BLUE, LINE = [(rgb(a), rgb(b)) for a, b in (('#0c5596', '#f3faff'), ('#efe9da', '#1b2f66'), ('#8e1f33', '#fff1e6'), ('#125c4b', '#effff6'))][look]; F = 'jost_600'
v = (np.arange(N) + .5) / Q - 240; X, Y = np.meshgrid(v, -v)
f1, f2 = fibres(N, 3, 2600), fibres(N, 4, 1500); fold = lambda d: np.exp(-(d / 1.3) ** 2); folds = fold(X + 92 + .8 * np.sin(Y / 19)) + fold(Y + 40 + .8 * np.sin(X / 23)) * .9
paper = BLUE * (1 + .10 * cloud((N, N), 420, 1)[..., None] + .055 * cloud((N, N), 60, 5, stretch=(1, 4))[..., None] + .035 * cloud((N, N), 7, 2, n=3)[..., None]) + .05 * f1[..., None] - .03 * f2[..., None] + .13 * (folds * (.6 + .4 * cloud((N, N), 14, 9)))[..., None]
save(.5 + .05 * cloud((N, N), 8, 8, n=3) + .10 * f1 - .05 * f2 + .25 * folds, f'{out}/h.png')


def gear(x, y, r, n, spokes, hub, rim=.80, tooth=4.2, sharp=False):
    """outline with teeth, windows between the spokes, hole in the middle"""
    P = []
    for i in range(n):
        s = 360 / n; a = i * s
        for d, h in (((0, 0), (.12, .5), (.50, 1), (.62, 0)) if sharp else ((0, 0), (.10, .55), (.20, .92), (.28, 1), (.40, 1), (.48, .92), (.58, .55), (.68, 0))): P.append((x + (r - tooth + tooth * h) * S(a + d * s), y + (r - tooth + tooth * h) * C(a + d * s)))
    W = []; ri, ro, w = hub * 1.9, r * rim - 1.5, max(2.6, r * .085)
    for i in range(spokes):
        a0, a1 = 360 / spokes * i, 360 / spokes * (i + 1); g = lambda q: math.degrees(math.asin(min(.9, (w + 1.) / q))); arc = lambda q, u, z: [(x + q * S(t), y + q * C(t)) for t in np.linspace(u, z, 16)]; W.append(arc(ro, a0 + g(ro), a1 - g(ro)) + arc(ri + 3, a1 - g(ri + 3), a0 + g(ri + 3)))
    return [P] + W + [[(x + hub * .42 * S(t), y + hub * .42 * C(t)) for t in np.linspace(0, 360, 40, endpoint=False)]]


circ = lambda x, y, r, n=240: [(x + r * S(t), y + r * C(t)) for t in np.linspace(0, 360, n, endpoint=False)]
PARTS = {}                                                                                               # name: middle, layer, outlines
Z_ = .955                                                                                                # the whole watch a little smaller: room for the dimensions
def add(n, x, y, z, o, h=5): PARTS[n] = dict(x=x * Z_, y=y * Z_, z=z, h=h, o=[[(a * Z_, b * Z_) for a, b in p] for p in o])
add('barrel', -44, 40, 1, gear(-44, 40, 50, 64, 5, 9)); add('crown', 48, 60, 1, gear(48, 60, 33, 38, 4, 8)); add('third', 52, -10, 2, gear(52, -10, 37, 48, 4, 6)); add('centre', 0, 0, 3, gear(0, 0, 46, 60, 5, 8)); add('fourth', 38, -56, 3, gear(38, -56, 31, 42, 4, 5.5)); add('escape', 2, -72, 2, gear(2, -72, 21, 15, 4, 4.5, .66, 6, True))
bal = gear(-48, -52, 41, 1, 3, 6, .88, 0); bal[0] = circ(-48, -52, 41); add('balance', -48, -52, 4, bal, 6)
for i in range(12): a = i * 30 + 15; add(f'screw{i}', -48 + 43 * S(a), -52 + 43 * C(a), 4, [circ(-48 + 43 * S(a), -52 + 43 * C(a), 2.7, 24)], 6)
add('case', 0, 0, 1, [circ(0, 0, 147, 360), circ(0, 0, 138.5, 360)], 9); add('ring', 0, 0, 5, [circ(0, 0, 137, 360), circ(0, 0, 112, 360)], 4)
json.dump(PARTS, open(f'{out}/parts.json', 'w'))


def draw(I, n, w=1.1):
    p = PARTS[n]; x, y = p['x'], p['y']
    for o in p['o']: I.line(o, w, close=True)
    if n in ('barrel', 'crown', 'third', 'centre', 'fourth', 'escape'):
        r = max(math.hypot(a - x, b - y) for a, b in p['o'][0]); I.ring(x, y, r * .9, .7); [I.line([(x + r * .9 * S(a + 4), y + r * .9 * C(a + 4)), (x + r * .80 * S(a - 4), y + r * .80 * C(a - 4))], .5) for a in np.arange(0, 360, 6 if n != 'escape' else 12)]; I.ring(x, y, r * .80, .7)
    if n == 'ring':
        for i in range(60): a = i * 6; b = i % 5 == 0; I.line([(133 * Z_ * S(a), 133 * Z_ * C(a)), ((117 if b else 125) * Z_ * S(a), (117 if b else 125) * Z_ * C(a))], 4.2 if b else 1.3)
    if n == 'case': [I.line([(147 * Z_ * S(a + 1.6), 147 * Z_ * C(a + 1.6)), (138.5 * Z_ * S(a - 1.6), 138.5 * Z_ * C(a - 1.6))], .5) for a in np.arange(0, 360, 2.4)]


K = Ink(Q)                                                                                               # the sheet: a fine grid, axis lines, the whole drawing, the dimensions
grid = np.maximum(np.clip(1.6 - np.abs((X + 12) % 24 - 12) * Q, 0, 1), np.clip(1.6 - np.abs((Y + 12) % 24 - 12) * Q, 0, 1)) * .13
for n in ('case', 'barrel', 'crown', 'third', 'fourth', 'escape', 'balance', 'ring'): draw(K, n, 1.)
def axis(p, q, w=.7):                                                                                     # long, short, long
    L = math.dist(p, q); t = 0; f = lambda s: (p[0] + (q[0] - p[0]) * s / L, p[1] + (q[1] - p[1]) * s / L)
    while t < L: K.line([f(t), f(min(L, t + 15))], w); K.line([f(min(L, t + 18)), f(min(L, t + 21))], w); t += 24
axis((0, 152), (0, 164)); axis((-150, 98), (150, 98)) if 0 else None
def arrow(x, y, a, s=9): K.poly([(x, y), (x - s * S(a) + 2.4 * C(a), y - s * C(a) - 2.4 * S(a)), (x - s * S(a) - 2.4 * C(a), y - s * C(a) + 2.4 * S(a))])
y = 180                                                                                                   # steps = the width
for d in (-1, 1): K.line([(d * 111, y - 8), (d * 111, y + 8)], .9); K.line([(d * 65, y), (d * 111, y)], 1.1); arrow(d * 111, y, d * 90)
K.sign('steps', -50, y, 25); K.text('6,432', 16, y, 34, F)
for d in (-1, 1): a = 90 + d * 10.5; K.line([(146 * S(a), 146 * C(a)), (219 * S(a), 219 * C(a))], .9); arrow(151 * S(a), 151 * C(a), a + 90 * d - d * 3, 8)      # 21 degrees = a true angle of 21 degrees
K.ring(0, 0, 151, 1.1, a0=79.5, a1=100.5); K.text('21°', 189, -8, 36, F); K.sign('sun', 187, 17, 21)
K.ring(-200, -8, 8.5, 2.1); K.line([(-209, -19), (-191, 3)], 2.1); K.sign('heart', -183, 17, 20); K.text('68', -167.5, -8, 34, F)            # heart = the diameter of the balance wheel, which beats
K.line([(-208, -26), (-150, -26)], 1.1)
K.text('78%', -130, 119, 34, F); K.sign('battery', -112, 149, 25); K.text('2×', 134, 119, 36, F); K.sign('mail', 112, 149, 25)
K.text('10%', -130, -119, 34, F); K.sign('drop', -112, -150, 25); [(K.line([(110, y - 9 * d), (110, y + 4 * d)], 2.), arrow(110, y + 11 * d, 0 if d > 0 else 180, 10), K.text(t, 137, y, 28, F), K.ring(158, y + 8, 2.8, 1.4)) for t, y, d in (('24', -111, 1), ('14', -138, -1))]      # the high and the low of the day
K.line([(-94, -164), (94, -164)], 1.4); K.text('WED 17 JUN', 0, -179, 28, F, gap=.2); K.line([(-94, -164), (-94, -193), (94, -193), (94, -164)], 1.4); K.text('SHEET 25 / 52', 0, -205, 18.5, F, gap=.3)
K.ring(0, 0, 227, .7)
ink = np.maximum(bite(K.out(), 5, .12, 4), grid); wear = np.clip(.97 - .16 * np.clip(cloud((N, N), 200, 6), 0, 1), 0, 1); save(lay(paper, LINE, ink * wear), f'{out}/base.png')
for n in ('case', 'barrel', 'crown', 'third', 'centre', 'fourth', 'escape', 'balance', 'ring'): I = Ink(Q); draw(I, n, 1.25); save(lay(paper + .035, LINE, np.maximum(bite(I.out(), 6, .10, 4), grid * .6)), f'{out}/p_{n}.png')
I = Ink(Q); draw(I, 'ring', .1); save(I.out(), f'{out}/ticks.png')
