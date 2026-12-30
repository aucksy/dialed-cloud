"""info_b6kit.py: small helpers of batch 6 (pinball, pool, cargo, metro). A face takes them with  exec(open(os.path.join(HERE, 'info_b6kit.py'), encoding='utf8').read(), globals())"""
_caps = {}


def _box(L): P = np.array([p for q in L for p in q]); return P.min(0), P.max(0)


def figure(t, x, y, high, font, align='C', gap=1.):
    """the outlines of words whose capital letters are exactly `high` high, with their middle at x, y"""
    if font not in _caps: a, b = _box(glyphs('H', 0, 0, 100., font)); _caps[font] = (100. / (b[1] - a[1]), (a[1] + b[1]) / 200.)
    k, up = _caps[font]; s = high * k; L = glyphs(t, 0, 0, s, font, 'CENTER', gap); a, b = _box(L); dx = {'C': -(a[0] + b[0]) / 2, 'L': -a[0], 'R': -b[0]}[align]; return [[(x + dx + p[0], y - up * s + p[1]) for p in q] for q in L]


def wide(t, high, font, gap=1.): a, b = _box(figure(t, 0, 0, high, font, 'C', gap)); return b[0] - a[0]
def put(t, x, y, high, z, h, m, font, align='C', bevel=.4, gap=1.): return plate(t, figure(t, x, y, high, font, align, gap), z, h, m, bevel, 2)


def route(P, r=14, n=9):
    """a line with round corners"""
    out = [tuple(P[0])]
    for a, b, c in zip(P, P[1:], P[2:]):
        a, b, c = [np.array(q, float) for q in (a, b, c)]; u, v = a - b, c - b; q = min(r, np.linalg.norm(u) * .5, np.linalg.norm(v) * .5); p, s = b + u / np.linalg.norm(u) * q, b + v / np.linalg.norm(v) * q
        for t in np.linspace(0, 1, n): out.append(tuple((1 - t) ** 2 * p + 2 * t * (1 - t) * b + t * t * s))
    return out + [tuple(P[-1])]


def ribbon(P, w, cap=False):
    """the outline of a band w wide along the points P (cap = round ends)"""
    P = np.array(P, float)[:, :2]; T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9; N = np.column_stack([-T[:, 1], T[:, 0]]) * w / 2; A, B = P + N, P - N; q = np.radians(np.linspace(0, 180, 9)[1:-1])
    end = lambda c, d, n: [tuple(c + n * math.cos(a) + d * (w / 2) * math.sin(a)) for a in q] if cap else []
    return [tuple(p) for p in A] + end(P[-1], T[-1], N[-1]) + [tuple(p) for p in B[::-1]] + end(P[0], -T[0], -N[0])


def bow(a0, a1, r, n=40): return [at(a, r)[:2] for a in np.linspace(a0, a1, n)]
