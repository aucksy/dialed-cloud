"""Blueprint 2: one sheet of true blueprint paper. A watch in the middle in fine quiet lines, eight facts of one size on one ring, each with its dimension line. Every outline goes also to parts.json: the same parts become metal later.   python info_blueprint2_prep.py <look> <folder>"""
import sys
from PIL import ImageFilter
from info_b5_draw import *
look, out = int(sys.argv[1]), sys.argv[2]; os.makedirs(out, exist_ok=True); Q = 4; N = 480 * Q; S = lambda a: math.sin(math.radians(a)); C = lambda a: math.cos(math.radians(a)); B1 = json.load(open(os.path.join(HERE, 'info_data', 'b1_fonts.json')))
BLUE, DEEP, LINE = [tuple(rgb(a) for a in q) for q in (('#0e4a92', '#062a5e', '#f1f8ff'), ('#efe8d8', '#d9cfba', '#1b2f66'), ('#8a1f30', '#560d1b', '#fff1e6'), ('#12594a', '#07352b', '#effff6'))][look]
FACTS = [(0, None, 'WED 17'), (45, 'sun', '21°'), (90, 'heart', '68'), (135, 'drop', '10%'), (180, 'steps', '6,432'), (225, 'mail', '2'), (270, 'battery', '78%'), (315, 'event', '12:30')]; RF = 183.; KW = .945
v = (np.arange(N) + .5) / Q - 240; X, Y = np.meshgrid(v, -v); R = np.hypot(X, Y)
circ = lambda x, y, r, n=240: [(x + r * S(t), y + r * C(t)) for t in np.linspace(0, 360, n, endpoint=False)]


def word(t, x, y, h, font='din', gap=.02):
    pen, o = 0., []
    for c in t: w, G = B1[font][c]; o += [[(pen + a, b) for a, b in P] for P in G]; pen += w + gap
    a = [p[0] for P in o for p in P]; m = (min(a) + max(a)) / 2; return [[(x + (p - m) * h, y + (b - .5) * h) for p, b in P] for P in o]


def gear(x, y, r, n, spokes, hub, rim=.84, tooth=3.4, sharp=False):
    P = []; s = 360 / n
    for i in range(n):
        a = i * s
        for d, h in (((0, 0), (.12, .5), (.50, 1), (.62, 0)) if sharp else ((0, 0), (.10, .55), (.20, .92), (.28, 1), (.40, 1), (.48, .92), (.58, .55), (.68, 0))): P.append((x + (r - tooth + tooth * h) * S(a + d * s), y + (r - tooth + tooth * h) * C(a + d * s)))
    W = []; ri, ro, w = hub * 1.9, r * rim - 1.5, max(1.9, r * .055)
    for i in range(spokes):
        a0, a1 = 360 / spokes * i, 360 / spokes * (i + 1); g = lambda q: math.degrees(math.asin(min(.9, (w + .6) / q))); arc = lambda q, u, z: [(x + q * S(t), y + q * C(t)) for t in np.linspace(u, z, 20)]; W.append(arc(ro, a0 + g(ro), a1 - g(ro)) + arc(ri + 2, a1 - g(ri + 2), a0 + g(ri + 2)))
    return [P] + W


def bar(p, q, r0, r1, n=24):
    """a bridge: two round ends and a slim waist"""
    a = math.degrees(math.atan2(q[0] - p[0], q[1] - p[1])); L = math.dist(p, q); f = lambda u, w: (p[0] + u * S(a) + w * C(a), p[1] + u * C(a) - w * S(a)); O = [f(-r0 * C(t), r0 * S(t)) for t in np.linspace(-68, 68, n)]; m = min(r0, r1) * .62
    s1 = [f(u, m + (r0 * .93 - m) * (1 - k) ** 2 if k < 1 else m) for u, k in ((r0 * .37 + j * L * .05, j / 5) for j in range(1, 6))]; s2 = [f(L - u, m + (r1 * .93 - m) * (1 - k) ** 2 if k < 1 else m) for u, k in ((r1 * .37 + j * L * .05, j / 5) for j in range(5, 0, -1))]; E = [f(L + r1 * C(t), r1 * S(t)) for t in np.linspace(68, -68, n)]; g = lambda G: [f((x - p[0]) * S(a) + (y - p[1]) * C(a), -((x - p[0]) * C(a) - (y - p[1]) * S(a))) for x, y in G]
    return O + s1 + s2 + E + g(s2)[::-1] + g(s1)[::-1]


PARTS = {}
def add(n, x, y, z, o, h=4.): PARTS[n] = dict(x=x * KW, y=y * KW, z=z, h=h, o=[[(round(a * KW, 3), round(b * KW, 3)) for a, b in p] for p in o])
G = dict(barrel=(-34, 52, 1, 47, 84, 6, 9), centre=(16, 22, 2, 40, 72, 5, 7), third=(62, -6, 1, 35, 62, 5, 6), fourth=(48, -56, 2, 30, 54, 4, 5), escape=(8, -86, 1, 19, 15, 4, 4))
for n, (x, y, z, r, k, sp, hb) in G.items(): add(n, x, y, z, gear(x, y, r, k, sp, hb, sharp=n == 'escape', tooth=5.5 if n == 'escape' else 3.4, rim=.70 if n == 'escape' else .84))
bx, by, br = -44, -40, 46; b = gear(bx, by, br, 1, 3, 6, .86, 0); b[0] = circ(bx, by, br); add('balance', bx, by, 3, b, 5)
for i in range(12): a = i * 30 + 15; add(f'screw{i}', bx + (br - 3.6) * S(a), by + (br - 3.6) * C(a), 3, [circ(bx + (br - 3.6) * S(a), by + (br - 3.6) * C(a), 2.5, 24)], 6)
add('bridge1', 0, 0, 4, [bar((-34, 52), (62, -6), 13, 11)]); add('bridge2', 0, 0, 4, [bar((48, -56), (8, -86), 10, 9)]); add('cock', 0, 0, 4, [bar((bx, by), (-76, -76), 11, 9)])
add('case', 0, 0, 1, [circ(0, 0, 146, 360), circ(0, 0, 140, 360)], 8); add('ring', 0, 0, 5, [circ(0, 0, 138.5, 360), circ(0, 0, 113, 360)], 3.5)
JEW = [(x * KW, y * KW) for x, y in ((-34, 52), (16, 22), (62, -6), (48, -56), (8, -86), (bx, by))]


def fact(a, s, t):
    q = RF + (1.5 if a % 90 else 0); x, y = q * S(a), q * C(a)
    if a == 0: return [], word('WED', x, y + 14.5, 22.5, gap=.05) + word('17', x, y - 14.5, 22.5)
    return [[(x + p * 24, y + 15.5 + q * 24) for p, q in c] for c in SIGNS[s]], word(t, x + (2 if '°' in t else -4 if '10%' in t else 0), y - 13., 22.5)


DIM, RD = [], 150.                                                                                      # a chain of dimensions: a fine line from the middle of the works out between two facts, and below each fact an arc with an arrow at both ends
for a, *_ in FACTS:
    b = a + 22.5; w = lambda r, d: (r * S(b) + d * C(b), r * C(b) - d * S(b)); DIM.append([w(143, -.55), w(209, -.55), w(209, .55), w(143, .55)])
    q = np.linspace(a - 20.5, a + 20.5, 40); DIM.append([((RD + .55) * S(t), (RD + .55) * C(t)) for t in q] + [((RD - .55) * S(t), (RD - .55) * C(t)) for t in q[::-1]])
    for d in (-1, 1): e = a + d * 22.1; DIM.append([(RD * S(e), RD * C(e)), ((RD + 2.6) * S(e - d * 3.6), (RD + 2.6) * C(e - d * 3.6)), ((RD - 2.6) * S(e - d * 3.6), (RD - 2.6) * C(e - d * 3.6))])
json.dump(dict(parts=PARTS, jewels=JEW, dim=DIM, facts=[dict(a=a, sign=fact(a, s, t)[0], word=fact(a, s, t)[1]) for a, s, t in FACTS]), open(f'{out}/parts.json', 'w'))

# ---------- the drawing: fine lines in three weights ----------
K, M = Ink(Q), Ink(Q)                                                                                      # K = strong ink, M = the quiet lines of the works
def even(I, P, val=255):
    m = np.zeros((I.im.height, I.im.width), bool)
    for c in P: j = Image.new('1', I.im.size); ImageDraw.Draw(j).polygon(I.P(c), fill=1); m ^= np.asarray(j)
    I.im.paste(val, mask=Image.fromarray((m * 255).astype(np.uint8)))
def axis(I, p, q, w=.5):
    L = math.dist(p, q); t = 0; f = lambda s: (p[0] + (q[0] - p[0]) * s / L, p[1] + (q[1] - p[1]) * s / L)
    while t < L: I.line([f(t), f(min(L, t + 13))], w); I.line([f(min(L, t + 16)), f(min(L, t + 19))], w); t += 22
for n in ('barrel', 'third', 'escape', 'centre', 'fourth', 'balance', 'bridge1', 'bridge2', 'cock'):
    p = PARTS[n]; x, y = p['x'], p['y']; M.poly(p['o'][0], 0) if n in ('bridge1', 'bridge2', 'cock') else None
    for o in p['o']: M.line(o, .8, close=True)
    if n in G: r = G[n][3] * KW; M.ring(x, y, r * .90, .5); M.ring(x, y, G[n][6] * 1.45, .6); axis(M, (x - r - 6, y), (x + r + 6, y)); axis(M, (x, y - r - 6), (x, y + r + 6))
    if n in ('bridge1', 'bridge2', 'cock'): c = np.array(p['o'][0]); lo, hi = c.min(0), c.max(0); im = Image.new('1', M.im.size); ImageDraw.Draw(im).polygon(M.P(p['o'][0]), fill=1); H = Ink(Q); [H.line([(u, lo[1]), (u + hi[1] - lo[1], hi[1])], .45) for u in np.arange(lo[0] - (hi[1] - lo[1]), hi[0], 3.4)]; M.im.paste(255, mask=Image.fromarray(np.minimum(np.asarray(H.im), np.asarray(im) * 255).astype(np.uint8)))
for i in range(12): M.line(PARTS[f'screw{i}']['o'][0], .6, close=True)
a = np.linspace(0, 6 * 2 * np.pi, 500); r = 7 + 18 * a / a[-1]; M.line(np.stack([bx * KW + r * np.sin(a), by * KW + r * np.cos(a)], -1), .55)
for x, y in JEW: M.oval(x, y, 4.6, v=0); M.ring(x, y, 4.6, .8); M.ring(x, y, 2., .7)
for q in (146, 140): K.ring(0, 0, q * KW, .9)
[M.line([(138 * S(a + 1.1), 138 * C(a + 1.1)), (132.3 * S(a - 1.1), 132.3 * C(a - 1.1))], .5) for a in np.arange(0, 360, 2.)]
for q in (138.5, 113): K.ring(0, 0, q * KW, .8)
for i in range(60): a = i * 6; K.line([(128 * S(a), 128 * C(a)), (122.5 * S(a), 122.5 * C(a))], .9 if i % 5 else 1.2)
for c in DIM: K.poly(c)
for a, s, t in FACTS: g, w = fact(a, s, t); even(K, g) if g else None; even(K, w)
B = Ink(Q); [I.ring(0, 0, q, .7) for I in (K, B) for q in (215, 230)]
for I, i in [(I, i) for I in (K, B) for i in range(120)]: a = i * 3; I.line([(230 * S(a), 230 * C(a)), ((222.5 if i % 10 == 0 else 226) * S(a), (222.5 if i % 10 == 0 else 226) * C(a))], .8)
T = Ink(Q)
for i in range(60): a = i * 6; T.line([(128 * S(a), 128 * C(a)), (122.5 * S(a), 122.5 * C(a))], 1.3)
save(T.out(), f'{out}/ticks.png')
# ---------- the paper ----------
grid = np.maximum(np.clip(1.5 - np.abs((X + 12) % 24 - 12) * Q, 0, 1), np.clip(1.5 - np.abs((Y + 12) % 24 - 12) * Q, 0, 1)) * .085
f1, f2 = fibres(N, 3, 3400, 70), fibres(N, 4, 2000); FX, FY = -63., -63.; crease = lambda d: np.exp(-(d / .9) ** 2); cr = np.clip(crease(X - FX + .5 * cloud((N, N), 60, 21, n=2)) + crease(Y - FY + .5 * cloud((N, N), 60, 22, n=2)), 0, 1); k = np.clip((R / 240) ** 2.2 * .75 + .16 * cloud((N, N), 700, 1) + .10 * cloud((N, N), 260, 5, stretch=(1, 3)), 0, 1)[..., None]
paper = (BLUE * (1 - k) + DEEP * k) * (1 + .035 * cloud((N, N), 60, 6)[..., None] + .04 * cloud((N, N), 6, 2, n=3)[..., None]) + .035 * f1[..., None] - .02 * f2[..., None]; paper = paper + (np.array([.32, .50, .72]) - paper) * (cr * np.clip(.48 + .30 * cloud((N, N), 9, 9), 0, .9))[..., None]
save(.5 + .05 * cloud((N, N), 7, 8, n=3) + .10 * f1 - .05 * f2, f'{out}/h.png')
strong, soft_ = bite(K.out(), 5, .10, 4), np.asarray(Image.fromarray((np.clip(M.out(), 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3)), np.float32) / 255; wear = np.clip(.98 - .10 * np.clip(cloud((N, N), 200, 6), 0, 1), 0, 1); save(lay(paper, LINE, np.maximum(np.maximum(strong * .97, soft_ * .80), grid) * wear), f'{out}/base.png'); save(lay(paper, LINE, np.maximum(np.maximum(bite(B.out(), 5, .10, 4) * .97, soft_ * .10), grid) * wear), f'{out}/bare.png')
