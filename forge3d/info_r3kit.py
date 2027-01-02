"""info_r3kit.py: small helpers of batch R3 (dome, observatory2, shutter, cargo2). A face takes them with  exec(open(os.path.join(HERE, 'info_r3kit.py'), encoding='utf8').read(), globals())"""
exec(open(os.path.join(HERE, 'info_b3kit.py'), encoding='utf8').read(), globals()); exec(open(os.path.join(HERE, 'info_b6kit.py'), encoding='utf8').read(), globals())


class Pile:
    """many small pieces become one quick mesh"""
    def __init__(s): s.V, s.F, s.n = [], [], 0
    def add(s, V, F): V = np.asarray(V, float); s.V.append(V); s.F.append(np.asarray(F, int) + s.n); s.n += len(V)
    def make(s, n, m, sharp=30): return mesh(n, np.concatenate(s.V), np.concatenate(s.F), m, sharp)


def strip(S):
    """a skin over cross-sections S[k][j] = (x, y, z)"""
    S = np.asarray(S, float); k, j = S.shape[:2]; a, b = np.meshgrid(np.arange(k - 1), np.arange(j - 1), indexing='ij'); return S.reshape(-1, 3), np.stack([a * j + b, a * j + b + 1, (a + 1) * j + b + 1, (a + 1) * j + b], -1).reshape(-1, 4)


def bend(L, r, a0=0., foot=False):
    """words (outlines round 0,0) laid along a ring: read from the middle, or from the outside for the lower half (foot)"""
    s = -1 if foot else 1; out = []
    for P in L: out.append([at(a0 + s * math.degrees(p[0] / r), r + s * p[1])[:2] for p in fine(P)])
    return out


def fine(P, step=3.):
    """an outline with more points on its long sides"""
    Q = []
    for a, b in zip(P, P[1:] + P[:1]): k = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / step)); Q += [(a[0] + (b[0] - a[0]) * i / k, a[1] + (b[1] - a[1]) * i / k) for i in range(k)]
    return Q


def fact(s, t, high, font, size=None, gap=5.):
    """a sign and its number in one row, middle at 0,0"""
    W = figure(t, 0, 0, high, font, 'C')
    if not s: return W
    size = size or high * 1.35; a, b = _box(W); w = b[0] - a[0]; k = [shift(P, 0, 0, 0, size) for P in SIGNS[s]]; c, d = _box(k); u = d[0] - c[0]; full = u + gap + w
    return [[(p[0] - c[0] - full / 2, p[1]) for p in P] for P in k] + [[(p[0] - a[0] - full / 2 + u + gap, p[1]) for p in P] for P in W]


def blade(n, L, w, root, tail, z, h, m, edge=None, rim=1.3, tip=.6, shoulder=.62):
    """a strong hand that points to 12: broad, with a ridge and polished sides; edge = a second metal that shows as a fine line all round"""
    P = [(root, -tail), (w, L * shoulder), (tip, L)]; out = lambda g: [(-P[0][0] - g, P[0][1] - g), (-P[1][0] - g, P[1][1]), (-P[2][0] - g, P[2][1] + g * 1.6), (P[2][0] + g, P[2][1] + g * 1.6), (P[1][0] + g, P[1][1]), (P[0][0] + g, P[0][1] - g)]
    if edge: plate(n + 'e', [out(rim)[::-1]], z, h * .45, edge, .5, 3)
    y = np.array([-tail, -tail + root, L * shoulder, L - w * .8, L]); W = np.array([root, root, w, w * .22 + tip, tip]); R = np.array([.45, 1, 1, .8, .45]); S = [[(-a, b, z + h * .3), (-a, b, z + h * .5), (0, b, z + h * (.5 + .5 * c)), (a, b, z + h * .5), (a, b, z + h * .3)] for a, b, c in zip(W, y, R)]; V, F = strip(S); return mesh(n, V, F[:, ::-1], m, 8)
