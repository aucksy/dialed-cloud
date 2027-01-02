"""wow_logo5.py: five fresh signs for Dialed (31 December 2026), black lacquer and gold.   blender -b -P wow_logo5.py -- <scene> <look> <any folder> out.png pixels samples
Shapes from marks5.json (_work/tmp/logo5/export5.py), tools from wow_logo3.py. cham = chameleon, two = two faces and an hourglass, owl / gowl, bird / gbird, peel."""
import json, os, sys
D = os.path.dirname(os.path.abspath(__file__)); T3 = open(os.path.join(D, 'wow_logo3.py'), encoding='utf8').read(); G = globals()
exec(compile(T3[:T3.index('def ten():')].replace("'marks3.json'", "'marks5.json'").replace('DX = dict(case=-8, new=-8, cut=-8, strap=-6, chrono=-10, bezel=-8)', 'DX = dict(two=-7)'), 'wow_logo3.py', 'exec'), G)
LOOK = int(look); GOLDA, PALE = (.92, .69, .29), (.97, .84, .55); DARK = DARK + ('sun',)
def edge(r=.15): return gold('edge', r, GOLDA)
def ray(x=0., y=0., c=GOLDA, r=.3): return brushed('gold', c, r, x, y)
def black(x=0., y=0.): return brushed('sun', (.017, .016, .017), .30, x, y, .86, 1.)
def deep(n='ink'): return mat(n, '#050506', .5, 0., Specular_IOR_Level=.15)
def lac(): return ground('#09090a', .36, .8, .09)


def near(P, A, B):
    """distance of the points P to the lines A-B, and the nearest point"""
    d = np.empty(len(P), np.float32); Q = np.empty((len(P), 2), np.float32); v = B - A; vv = np.maximum((v * v).sum(1), 1e-9)
    for i in range(0, len(P), 3000):
        p = P[i:i + 3000, None]; t = np.clip(((p - A) * v).sum(2) / vv, 0, 1); q = A + t[..., None] * v; k = ((p - q) ** 2).sum(2); j = k.argmin(1); r = np.arange(len(j)); d[i:i + 3000] = np.sqrt(k[r, j]); Q[i:i + 3000] = q[r, j]
    return d, Q


def segs(polys): A = [np.array(r, np.float32) for p in polys for r in p]; return np.concatenate(A), np.concatenate([np.roll(a, -1, 0) for a in A])


def puff(n, polys, z, m, top, holes=(), hole=None, side=2., step=.7, groove=None, calm=0):
    """a solid with this outline; top(d) = its height at the distance d from the edge. holes are cut out with their own edge hole(d)"""
    A, B = segs(polys); H = segs(holes) if holes else None; lo, hi = A.min(0) - 2 * step, A.max(0) + 2 * step; X, Y = np.meshgrid(np.arange(lo[0], hi[0], step), np.arange(lo[1], hi[1], step)); S = (A, B) if H is None else (np.concatenate([A, H[0]]), np.concatenate([B, H[1]])); ins = np.zeros(X.shape, bool)
    for i, y in enumerate(Y[:, 0]):
        c = (S[0][:, 1] > y) != (S[1][:, 1] > y); a, b = S[0][c], S[1][c]; xs = np.sort(a[:, 0] + (y - a[:, 1]) / (b[:, 1] - a[:, 1]) * (b[:, 0] - a[:, 0])); ins[i] = np.searchsorted(xs, X[i]) % 2 == 1
    w = ins.copy()
    for ax, s in ((0, 1), (0, -1), (1, 1), (1, -1)): w |= np.roll(w, s, ax)
    idx = np.flatnonzero(w); P = np.column_stack([X.ravel()[idx], Y.ravel()[idx]]).astype(np.float32); d, Q = near(P, A, B); I = ins.ravel()[idx]; Z = top(d); dd = d
    if H is not None: h, q = near(P, *H); Z = np.minimum(Z, hole(h)); c = h < d; Q[c] = q[c]; dd = np.minimum(d, h)
    if calm:                                                         # the ridge in the middle melts away, the edges stay
        T = np.zeros(X.size, np.float32); T[idx] = Z; T = T.reshape(X.shape); K = np.zeros(X.size, np.float32); K[idx] = np.clip((dd - 3) / 5, 0, 1) * I; K = K.reshape(X.shape)
        for _ in range(calm): T += K * ((np.roll(T, 1, 0) + np.roll(T, -1, 0) + np.roll(T, 1, 1) + np.roll(T, -1, 1)) / 4 - T)
        Z = T.ravel()[idx]
    if groove is not None: g = np.array(groove, np.float32); l, _ = near(P, g[:-1], g[1:]); Z = Z - 5 * np.exp(-(l / 1.5) ** 2) * np.clip(d / 6, 0, 1)
    P[~I] = Q[~I]; Z[~I] = 0; snap = I & (dd < step * .35); P[snap] = Q[snap]; Z[snap] = 0
    no = np.full(X.size, -1); no[idx] = np.arange(len(idx)); g = no.reshape(X.shape); F = np.stack([g[:-1, :-1], g[:-1, 1:], g[1:, 1:], g[1:, :-1]], -1).reshape(-1, 4); F = F[(F >= 0).all(1)]; J = I & ~snap; F = F[J[F].any(1)]
    E = np.stack([F, np.roll(F, -1, 1)], -1).reshape(-1, 2); key = np.sort(E, 1); _, inv, cnt = np.unique(key[:, 0].astype(np.int64) * len(P) + key[:, 1], return_inverse=True, return_counts=True); R = E[cnt[inv] == 1]; k = len(P); V = np.concatenate([np.column_stack([P, Z + z + side]), np.column_stack([P, np.full(k, z)])]); F = np.concatenate([F, np.column_stack([R[:, 1], R[:, 0], R[:, 0] + k, R[:, 1] + k])]); u, i = np.unique(F, return_inverse=True); return mesh(n, V[u], i.reshape(-1, 4), m, 40)


def soft(h, e, k=2.2): return lambda d: h * (1 - (1 - np.clip(d / e, 0, 1)) ** k) ** (1 / k)
def roof(h, e, k=1.): return lambda d: h * np.clip(d / e, 0, 1) ** k
def bar(a, r0, r1, w, z, m, x=0., y=0., h=2.): facet('mark', a, [(r0, w), (r1, w)], z, h, m, x, y, side=1.3)
def marks_(r1, l, w, L, W, z, m, skip=(), h=2.): [bar(30 * i, r1 - (L if i % 3 == 0 else l), r1, W if i % 3 == 0 else w, z, m, h=h) for i in range(12) if i not in skip]


def cham():
    """a chameleon changes its look; its back carries the hours, its eye is a watch"""
    b = gold('body', .24, GOLDA); x, y, r = S['eye']; puff('body', S['body'], 0, b, soft(22, 36, 2.), S['holes'], soft(22, 3.2), 2, .5, S['mouth'], 260)
    dial('well', r + 1, 7, onyx('ink'), x, y); rim('ring', r - 7.5, r - 1.8, 6, 20, edge(), 2.2, x, y); dial('eye', r - 7, 15, ray(x, y, PALE, .26), x, y); k = deep(); facet('hour', HR, bat(13, 5.2, 7.4, -2), 16, 1.6, k, x, y, side=.8); facet('minute', MN, bat(17.5, 4.8, 6.8, -2), 17, 1.6, k, x, y, side=.8); hub(17.5, 4, k, 0, None, x, y, 3); floor(lac()); table(1.5)


def two():
    """two faces look at each other: between them is an hourglass"""
    puff('faces', S['faces'], 3, ray(0, 0), soft(9, 5), side=2, step=.6); dial('dark', 146, 1.5, onyx('ink')); rim('case', 143, 154, 0, 19, edge(), 3.6)
    s = mat('sand', (1., .80, .42), .42, .9, Coat_Weight=.15); noise(s, 60, 6, (1, 1, 1), .006, .6); [puff(k, S[k], 1.5, s, soft(8, 14, 2), side=.5, step=.6) for k in ('sand', 'top')]; puff('jet', S['jet'], 1.5, s, soft(3, 2), side=.5, step=.5); knob('crown', 158, 17, 21, edge(), 8, 28); floor(lac()); table(1.25)


def eyes(x, y, r, a, m, k, z):
    """a small dial that is an eye"""
    e = edge(); rim('eye rim', r - 4.5, r, z - 2, z + 9, e, 2., x, y); dial('eye', r - 4, z + 3, m, x, y); [bar(30 * i, r - 15, r - 7.5, 4, z + 3, k, x, y, .6) for i in range(12)]


def owl():
    """a chronograph is an owl: two small dials are the eyes, the hands are the brows"""
    e = edge(); dial('face', 146, 4, black()); rim('case', 142, 154, 0, 19, e, 3.8); marks_(132, 14, 6.5, 19, 9, 4, ray(), (3, 9), h=.8); X, Y, R, y = 55, -19, 47, 28; g = [ray(q * X, Y, GOLDA, .27) for q in (-1, 1)]; k = onyx('ink')
    for q, m in ((-1, g[0]), (1, g[1])):
        eyes(q * X, Y, R, 0, m, k, 6); lathe('pupil', [(1e-3, 23)] + [(21.5 * s, 9 + 14 * math.sqrt(1 - s ** 2.2)) for s in np.linspace(.05, 1, 40)] + [(21.5, 7)], k, 200, 0, (q * X, Y)); lathe('glint', [(1e-3, 22.8)] + [(5.6 * s, 20.2 + 2.6 * math.sqrt(1 - s ** 2)) for s in np.linspace(.08, 1, 20)], mat('glint', '#fff3d2', .3, 0., Emission_Color='#ffeec4', Emission_Strength=.7), 96, 0, (q * X + 7, Y + 8))
    for a in (-58, 58): facet('brow', a, [(-4, 22), (86, 39), (112, .3)], 18, 3.2, ray(0, y, GOLDA, .24), 0, y)
    hub(26, 17.5, e, 6.5, k, 0, y); facet('beak', 180, [(48, 27), (56, 26), (92, .3)], 9, 3, ray(0, y, GOLDA, .24)); floor(lac()); table(1.25)


def gowl():
    """the same owl, gold, with black brows"""
    e = edge(); k = onyx('ink'); d = deep('deep'); X, Y, R, y = 58, -16, 50, 35; puff('face', [[[(150 * math.sin(t), 150 * math.cos(t)) for t in np.linspace(0, 2 * math.pi, 720, endpoint=False)]]], 0, ray(0, y), soft(12, 12), side=3, step=.8)
    for q in (-1, 1): x = q * X; dial('eye', R, 15.4, black(x, Y), x, Y); rim('eye rim', R - 4.5, R, 13, 21, e, 2, x, Y); [bar(30 * i, R - 17, R - 8, 4.6, 15.6, e, x, Y, .8) for i in range(12)]; facet('look', -q * 46, bat(32, 13, 9, 0), 17, 1., ray(x, Y), x, Y, side=1.6); hub(17, 13.5, ray(x, Y), 0, None, x, Y)
    for a in (-57, 57): facet('brow', a, [(-4, 20), (98, 35), (126, .3)], 20, 7, d, 0, y)
    hub(25, 16.5, d, 6, e, 0, y); facet('beak', 180, [(37, 31), (45, 30), (82, .3)], 15.5, 7, d); floor(lac()); table(1.25)


def bird():
    """time flies: the wings are the two hands"""
    e = edge(.13); puff('bird', S['body'], 14, e, roof((17, 7)[LOOK % 2], 21, .9), side=2.5, step=.5); hub(26, 7, onyx('ink'), 0, None, 0, 0, 4, 12)
    marks_(180, 17, 8.5, 25, 12, 0, ray(), h=.8); floor(lac()); table(1.25)


def gbird():
    e = edge(); d = deep('deep'); puff('face', [[[(150 * math.sin(t), 150 * math.cos(t)) for t in np.linspace(0, 2 * math.pi, 720, endpoint=False)]]], 0, ray(0, 0), soft(12, 10), side=3, step=.8); marks_(137, 14, 7, 20, 10, 15, d, h=1.4); puff('bird', S['body'], 19, d, roof(11, 17, .9), side=2, step=.5); hub(29, 6, e, 0, None, 0, 0, 3, 12); floor(lac()); table(1.25)


def peel():
    """a new face lies under the old one: the black dial peels off like a sticker"""
    e = edge(); d = deep('deep'); R, a, r = 146., 126., 23.; D0 = (60., 48.)[LOOK % 2]; nx, ny = marks.at(a, 1); dial('gold', R, 4, ray(0, 0)); rim('case', 144, 155, 0, 17, e, 3.6); marks_(133, 15, 7.5, 22, 11, 4.2, d, h=1.2); had = set(bpy.data.objects); z0 = 7.
    q = np.concatenate([np.linspace(1, R - 4, 200), [R - 3.4]]); t = np.linspace(0, 2 * math.pi, 900, endpoint=False); V = np.concatenate([np.column_stack([k * np.sin(t), k * np.cos(t), np.full(900, 0.)]) for k in q]); i, j = np.meshgrid(np.arange(len(q) - 1), np.arange(900), indexing='ij'); j2 = (j + 1) % 900; F = np.stack([i * 900 + j, i * 900 + j2, (i + 1) * 900 + j2, (i + 1) * 900 + j], -1).reshape(-1, 4)
    def curl(V):
        u, v, h = V[:, 0] * nx + V[:, 1] * ny, -V[:, 0] * ny + V[:, 1] * nx, V[:, 2]; s = np.maximum(u - D0, 0); th = np.minimum(s / r, math.pi * .90); more = s - th * r; U_ = np.where(s > 0, D0 + (r - h) * np.sin(th) + more * np.cos(th), u); Z = np.where(s > 0, r - (r - h) * np.cos(th) + more * np.sin(th), h); return np.column_stack([U_ * nx - v * ny, U_ * ny + v * nx, Z + z0])
    mesh('front', curl(V + (0, 0, .5)), F, black(), 0); mesh('back', curl(V - (0, 0, .5)), F[:, ::-1], gold('paper', .36, (1., .86, .60)), 0)
    marks_(131, 15, 7.5, 22, 11, .5, ray(), h=.8); facet('hour', HR, pen(82, 15, 29, -1), 3, 2, ray(), 0, 0); facet('minute', MN, pen(116, 13, 24, -1), 6, 2, ray(), 0, 0); hub(8, 13.5, e)
    for o in set(bpy.data.objects) - had:
        if o.name.split('.')[0] in ('front', 'back'): continue
        k = len(o.data.vertices); c = np.empty(k * 3, np.float32); o.data.vertices.foreach_get('co', c); c = c.reshape(-1, 3) / U; c = c + np.array([o.location.x, o.location.y, o.location.z], np.float32) / U; o.location = (0, 0, 0); o.data.vertices.foreach_set('co', (curl(c) * U).astype(np.float32).ravel()); o.data.update()
    floor(lac()); table(1.25)


exec(compile(T3[T3.index('globals()[name]();'):], 'wow_logo3.py', 'exec'), G)
