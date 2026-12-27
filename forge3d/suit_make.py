"""suit_make.py <name> <out.npz>: the shapes of the suit cloth dials, made with numpy (Blender only draws them: suit_draw.py).
All sizes in dial units: the dial is 480 wide, the middle is 0,0, y goes UP, z comes to the eye. The cloth is made of real fibres: each thread is two
strands of wool, and each strand is a bundle of fibres that turn round each other."""
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as nd

HERE = os.path.dirname(os.path.abspath(__file__))
lin = lambda h: np.array([(lambda c: c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4)(int(h[i:i + 2], 16) / 255) for i in (1, 3, 5)], np.float32)
H, M, S = 10, 8, 36
HD, MD, SD = (H % 12 + M / 60) * 30, M * 6 + S / 10, S * 6


class Scene:
    def __init__(s): s.a, s.items, s.mats = {}, [], {}

    def add(s, kind, mat, **arr):
        k = f'{len(s.items):03d}'; s.items.append(dict(kind=kind, mat=mat, key=k, names=list(arr)))
        for n, v in arr.items(): s.a[k + n] = v

    def save(s, path, **more): np.savez(path, meta=json.dumps(dict(items=s.items, **more)), **s.a)


# ---------------------------------------------------------------- flat shapes: how far to the edge (inside = below 0)
def poly(X, Y, pts):
    d, ins = np.full(X.shape, 1e9), np.zeros(X.shape, bool)
    for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
        ex, ey, wx, wy = x1 - x0, y1 - y0, X - x0, Y - y0; t = np.clip((wx * ex + wy * ey) / (ex * ex + ey * ey), 0, 1)
        d = np.minimum(d, np.hypot(wx - ex * t, wy - ey * t)); ins ^= ((y0 > Y) != (y1 > Y)) & (X < (x1 - x0) * (Y - y0) / (y1 - y0 + 1e-12) + x0)
    return np.where(ins, -d, d)


def rbox(X, Y, w, h, x=0, y=0, r=0):
    a, b = np.abs(X - x) - w / 2 + r, np.abs(Y - y) - h / 2 + r
    return np.hypot(np.maximum(a, 0), np.maximum(b, 0)) + np.minimum(np.maximum(a, b), 0) - r


disc = lambda X, Y, r, x=0, y=0: np.hypot(X - x, Y - y) - r
turn = lambda X, Y, a: (X * math.cos(math.radians(a)) - Y * math.sin(math.radians(a)), X * math.sin(math.radians(a)) + Y * math.cos(math.radians(a)))   # clockwise from 12
at = lambda a, r: (r * math.sin(math.radians(a)), r * math.cos(math.radians(a)))


def from_mask(m, step):
    """a picture (0..1) -> how far to its edge, in dial units"""
    a = m > .5; return nd.gaussian_filter(np.where(a, .5 - nd.distance_transform_edt(a), nd.distance_transform_edt(~a) - .5), .8) * step


def text(X, Y, s, font, size, x=0, y=0, track=0, fat=0, step=None):
    """the edge of words, drawn big and measured. x, y = the middle."""
    step = step or abs(X[0, 1] - X[0, 0]); f = ImageFont.truetype(os.path.join(HERE, 'fonts', font + '.ttf'), int(round(size / step)))
    n, m = X.shape; im = Image.new('L', (m, n), 0); g = ImageDraw.Draw(im); w = [f.getlength(c) + track / step for c in s]; W = sum(w) - track / step
    b = g.textbbox((0, 0), '0' if s[0].isdigit() else 'H', font=f); px = (x - X[0, 0]) / step - W / 2; py = (Y[0, 0] - y) / step - (b[1] + b[3]) / 2
    for c, k in zip(s, w): g.text((px, py), c, font=f, fill=255); px += k
    return from_mask(np.asarray(im) / 255., step) - fat


def grid(box, step):
    x0, y0, x1, y1 = box; return np.meshgrid(np.arange(x0, x1 + step, step), np.arange(y1, y0 - step, -step))


def relief(sc, mat, sd, X, Y, prof, z=0., deep=6., top=None, bend=None):
    """a cut or polished thing: prof(d) = its height d inside the edge. top = the material of flat parts."""
    step = abs(X[0, 1] - X[0, 0]); ins = sd <= 0; gy, gx = np.gradient(sd, step); g = np.maximum(np.hypot(gx, gy), 1e-6); k = np.clip(sd, 0, 1.6 * step) / g
    x, y = np.where(ins, X, X - gx / g * k), np.where(ins, Y, Y + gy / g * k)      # rows of Y go down
    h = np.where(ins, prof(np.maximum(-sd, 0)), prof(np.zeros(1))[0] - deep); zz = z + h + (bend(x, y) if bend else 0)
    grow = nd.binary_dilation(ins, np.ones((3, 3))); q = grow[:-1, :-1] & grow[1:, :-1] & grow[:-1, 1:] & grow[1:, 1:] & (ins[:-1, :-1] | ins[1:, :-1] | ins[:-1, 1:] | ins[1:, 1:])
    idx = np.arange(sd.size).reshape(sd.shape); F = np.stack([idx[1:, :-1][q], idx[1:, 1:][q], idx[:-1, 1:][q], idx[:-1, :-1][q]], 1)
    use = np.unique(F); new = np.full(sd.size, -1); new[use] = np.arange(len(use)); V = np.stack([x.ravel()[use], y.ravel()[use], zz.ravel()[use]], 1).astype(np.float32); F = new[F].astype(np.int32)
    arr = dict(V=V, F=F)
    if top:                                                                        # flat = brushed, slope = polished
        P = V[F]; n = np.cross(P[:, 1] - P[:, 0], P[:, 3] - P[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-9; arr['K'] = (n[:, 2] > .985).astype(np.int32)
    sc.add('mesh', [mat, top] if top else [mat], **arr)


def turned(sc, mat, prof, seg=1440, z=0.):
    """a turned ring: prof = [(r, z), ...] from inside to outside"""
    a = np.arange(seg) * 2 * np.pi / seg; r, h = np.array(prof, float).T; m = len(r)
    V = np.stack([np.outer(np.cos(a), r).ravel(), np.outer(np.sin(a), r).ravel(), np.tile(h + z, seg)], 1).astype(np.float32); i, k = np.meshgrid(np.arange(seg), np.arange(m - 1), indexing='ij'); i, k = i.ravel(), k.ravel(); j = (i + 1) % seg
    sc.add('mesh', [mat], V=V, F=np.stack([i * m + k, i * m + k + 1, j * m + k + 1, j * m + k], 1).astype(np.int32))


roof = lambda slope, cap=99, edge=0.: lambda d: edge + np.minimum(d * slope, cap)
def soft(r, cap): return lambda d: cap * np.sqrt(np.clip(1 - (1 - np.clip(d / r, 0, 1)) ** 2, 0, 1))    # a round edge


# ---------------------------------------------------------------- the loom
def smooth_noise(rng, n, L, step, octave=3):
    """n rows of a soft wave along a thread, about -1..1"""
    out, a = np.zeros((n, L), np.float32), 1.
    for _ in range(octave):
        m = max(4, int(L / step) + 3); k = rng.standard_normal((n, m)).astype(np.float32); t = np.arange(L) / step; i = np.minimum(t.astype(int), m - 2); f = t - i; f = f * f * (3 - 2 * f); out += a * (k[:, i] * (1 - f) + k[:, i + 1] * f); step, a = step / 2.3, a * .55
    return out / 1.4


def field(rng, size, scale, octave=2):
    """a soft wave over the whole cloth: a function of x, y"""
    n = int(size / scale) + 4; g = sum(.6 ** o * nd.zoom(rng.standard_normal((n * 2 ** o, n * 2 ** o)), 2 ** (octave - 1 - o), order=3)[:n * 2 ** (octave - 1), :n * 2 ** (octave - 1)] for o in range(octave)); g /= g.std(); k = 2 ** (octave - 1) / scale
    return lambda x, y: nd.map_coordinates(g, [(np.asarray(y) + size / 2) * k + 1, (np.asarray(x) + size / 2) * k + 1], order=1, mode='nearest')


def weave(sc, draft, warp, weft, yarns, p=3.2, q=None, R=240, seed=1, fibres=8, twist=2.6, fat=1.06, loose=.18, melange=.16, slub=.10, wander=.10, tilt=0., mats=('wool', 'wool'), dome=5., tone=None, back='#050506', fuzz=0, fuzz_len=(6, 20), comb=None, lift=1.0, fuzz_light=1.25, fuzz_r=.10, ds=1.0, fleck=None, z=0., hole=None, shift=0., plain_at=None):
    """draft(i, j) True = the long thread i is on top. warp(i), weft(j) = number of the yarn colour. mats = material of each yarn group (per yarn number, or one)."""
    q = q or p; rng = np.random.default_rng(seed); C = np.stack([lin(c) for c in yarns]); n_i, n_j = int(R / p) + 2, int(R / q) + 2; I, J = np.arange(-n_i, n_i), np.arange(-n_j, n_j)
    T = draft(I[None, :], J[:, None]); T = np.broadcast_to(T, (len(J), len(I))); wave = field(rng, 2 * R + 40, 95), field(rng, 2 * R + 40, 95); rw, rf = p / 2 * fat, q / 2 * fat; A = (rw + rf) / 2 * .62; ca, sa = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
    store = {}
    for way in (0, 1):
        ids, pos, step, over, rad = (I, (I + .5) * p + shift, q, T.T, rw) if way == 0 else (J, (J + .5) * q, p, ~T, rf)
        nT = over.shape[1]; s0 = -nT / 2 * step; L = int(2 * R / ds) + 1; s = np.linspace(-R, R, L); u = (s - s0) / step - .5; k = np.clip(np.floor(u).astype(int), 0, nT - 2); f = np.clip(u - k, 0, 1); f = f * f * (3 - 2 * f)
        lev = np.where(over, 1., -1.).astype(np.float32); zc = (lev[:, k] * (1 - f) + lev[:, k + 1] * f) * A                         # up and down between the cross threads
        N = len(ids); fatn = 1 + slub * smooth_noise(rng, N, L, 26 / ds); side = wander * rad * smooth_noise(rng, N, L, 14 / ds); yr = rng.normal(0, 1, N)
        yarn = (warp if way == 0 else weft)(ids)
        ph = rng.uniform(0, 6.28, N)[:, None]; sp = 2 * math.pi * s[None] / (twist * 2 * rad)
        for b in range(fibres):
            ply = b % 2; rho = rad * .46 * math.sqrt((b // 2 + .35) / (fibres / 2)); a0 = b // 2 * 2.39996 + rng.uniform(-.3, .3, N)[:, None]
            jig = 1 + loose * smooth_noise(rng, N, L, 9 / ds, 2); a = ph + sp + ply * math.pi; a2 = a0 - sp * 1.7
            ox = (rad * .44 * np.cos(a) + rho * np.cos(a2)) * fatn * jig; oz = (rad * .44 * np.sin(a) + rho * np.sin(a2)) * fatn * jig * .80
            off = pos[:, None] + side + ox; zz = zc + oz; along = np.broadcast_to(s[None], off.shape); x, y = (off, along) if way == 0 else (along, off)
            x, y = x + 1.1 * wave[0](x, y), y + 1.1 * wave[1](x, y); x, y = x * ca - y * sa, x * sa + y * ca; rr = np.hypot(x, y); keep = rr < R
            if hole is not None: keep &= ~hole(x, y)
            keep_n = keep.sum(1); col = C[yarn][:, None, :] * np.exp(melange * rng.normal(0, 1, (N, 1, 1)) + .05 * yr[:, None, None] + .10 * smooth_noise(rng, N, L, 30 / ds, 2)[..., None])
            if fleck: 
                share, cols, run = fleck; g = smooth_noise(rng, N, L, run / ds, 1); w = np.clip((g - np.quantile(g, 1 - share)) * 6, 0, 1)[..., None]; col = col * (1 - w) + np.stack([lin(c) for c in cols])[rng.integers(0, len(cols), N)][:, None, :] * w
            if plain_at is not None: col = np.where(plain_at(x, y)[..., None], C[0] * (col.mean(-1, keepdims=True) / np.maximum(C[yarn].mean(-1)[:, None, None], 1e-6)), col)
            if tone is not None: col = col * tone(x, y)[..., None]
            col = np.broadcast_to(col, (*off.shape, 3)); zz = zz - dome * (rr / R) ** 2 + z; fr = np.broadcast_to((rad * .30 * fatn), off.shape)
            m_of = np.array(mats)[yarn] if len(mats) == len(yarns) else np.full(N, mats[0])
            for mt in np.unique(m_of):
                w = (m_of == mt)[:, None] & keep; e = store.setdefault(str(mt), []); cnt = w.sum(1); e.append((cnt[cnt > 1], *(v[w & (cnt > 1)[:, None]] for v in (x, y, zz, fr, col))))
    top = A + rw * .8
    if fuzz:                                                                       # loose wool on the cloth
        r = R * np.sqrt(rng.random(fuzz)); a = rng.uniform(0, 6.2832, fuzz); x0, y0 = r * np.cos(a), r * np.sin(a); ux, uy = x0 * ca + y0 * sa, -x0 * sa + y0 * ca; i, j = np.floor((ux - shift) / p).astype(int), np.floor(uy / q).astype(int); on = draft(i, j)
        yn = np.where(on, warp(i), weft(j)); yn = yn if plain_at is None else np.where(plain_at(x0, y0), 0, yn); col = C[yn] * fuzz_light * np.exp(.22 * rng.normal(0, 1, (fuzz, 1))); K = 8; Ln = rng.uniform(*fuzz_len, fuzz); d = rng.uniform(0, 6.2832, fuzz) if comb is None else math.radians(comb[0]) + rng.normal(0, comb[1], fuzz); bend = rng.normal(0, .10, fuzz)
        t = np.arange(K) / (K - 1); x, y, zz = [x0], [y0], []
        for k in range(1, K): x.append(x[-1] + np.cos(d) * Ln / K); y.append(y[-1] + np.sin(d) * Ln / K); d = d + bend + rng.normal(0, .06, fuzz)
        x, y = np.stack(x, 1), np.stack(y, 1); up = rng.uniform(.2, 1, fuzz)[:, None] * lift; rr = np.hypot(x, y); zz = top - rad * .55 + up * 3.0 * np.sin(np.pi * np.clip(t * .9 + .05, 0, 1))[None] - dome * (rr / R) ** 2 + z; keep = (rr < R).all(1)
        if hole is not None: keep &= ~hole(x, y).any(1)
        col = np.repeat(col[:, None, :], K, 1)
        if tone is not None: col = col * tone(x, y)[..., None]
        fr = np.broadcast_to(fuzz_r * (1 - .7 * t)[None], x.shape); e = store.setdefault('fuzz', []); w = np.broadcast_to(keep[:, None], x.shape); e.append((np.full(keep.sum(), K), *(v[w] for v in (x, y, zz, fr, col))))
    for mt, e in store.items():
        n, x, y, zz, fr, col = (np.concatenate(v) for v in zip(*e)); sc.add('curves', [mt], n=n.astype(np.int32), P=np.stack([x, y, zz], 1).astype(np.float32), r=fr.astype(np.float32), c=np.concatenate([col, np.ones((len(col), 1))], 1).astype(np.float32))
    turned(sc, 'back', [(.01, z - A - rw - .8), (R, z - A - rw - .8 - dome)], 180); sc.mats['back'] = back
    return top + z


plain = lambda i, j: (i + j) % 2 == 0
twill = lambda i, j: (i + j) % 4 < 2
fume = lambda r0, r1, low: lambda x, y: 1 - (1 - low) * (lambda t: t * t * (3 - 2 * t))(np.clip((np.hypot(x, y) - r0) / (r1 - r0), 0, 1))


def herring(n=12):
    def d(i, j): k = i % (2 * n); return np.where(k < n, (k + j) % 4 < 2, (2 * n - 1 - k + j + 2) % 4 < 2)
    return d


def groups(*g):
    seq = np.array(sum([[e[1] if isinstance(e, tuple) else k % 2] * (e[0] if isinstance(e, tuple) else e) for k, e in enumerate(g)], [])); return lambda i: seq[i % len(seq)]


# ---------------------------------------------------------------- the jeweller
def baton(sc, a, r0, r1, w, mat='gold', z=2., slope=.55, dx=0., step=.25, taper=1., top=None, cap=99):
    X, Y = grid((-w - 2, r0 - 2, w + 2, r1 + 2), step); sd = poly(X, Y, [(-w / 2 * taper, r0), (w / 2 * taper, r0), (w / 2, r1), (-w / 2, r1)]); k = len(sc.items); relief(sc, mat, sd, X, Y, roof(slope, cap, 1.6), z, top=top); spin(sc, k, a, dx)


def spin(sc, k, a, dx=0., up=0.):
    """turn all that was added since item k, clockwise from 12"""
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    for it in sc.items[k:]:
        n = it['key'] + ('V' if it['kind'] == 'mesh' else 'P'); V = sc.a[n]; x, y = V[:, 0] + dx, V[:, 1]; sc.a[n] = np.stack([x * c + y * s, -x * s + y * c, V[:, 2] + up], 1).astype(np.float32)


def dauphine(L, w, tail, b=.0): return [(0, L), (w / 2, b), (w * .20, -tail), (-w * .20, -tail), (-w / 2, b)]


def hand(sc, a, pts, mat, z, slope=.42, step=.25, edge=1.2):
    x, y = np.array(pts).T; X, Y = grid((x.min() - 2, y.min() - 2, x.max() + 2, y.max() + 2), step); k = len(sc.items); relief(sc, mat, poly(X, Y, pts), X, Y, roof(slope, 99, edge), z, deep=2.2); spin(sc, k, a)


def seconds(sc, a, L, tail, mat, z, w=1.5, ball=None):
    X, Y = grid((-9, -tail - 9, 9, L + 2), .25); t = np.clip((Y + tail) / (L + tail), 0, 1); sd = np.maximum(np.abs(X) - (w * (1.15 - .75 * t)) / 1.6, np.maximum(-tail - Y, Y - L))
    if ball: sd = np.minimum(sd, np.abs(disc(X, Y, ball, 0, -tail + ball)) - 1.1)
    k = len(sc.items); relief(sc, mat, sd, X, Y, roof(.6, .7, .5), z, deep=1.2); spin(sc, k, a)


def cap(sc, r, mat, z):
    turned(sc, mat, [(.01, 3.2), (r * .55, 3.0), (r * .62, 2.5), (r * .80, 2.3), (r * .97, 1.7), (r, 1.0), (r, -3)], 360, z)


def bevel_ring(sc, r0, r1, mat, z, h=5., b=2.2):
    turned(sc, mat, [(r0, z - 8), (r0, z + h - b), (r0 + b, z + h), (r1 - b, z + h), (r1, z + h - b), (r1, z - 8)])


# ================================================================ the dials
def hound(sc, c=('#e9e0cf', '#cfc3ad'), P=286, metal='gold'):
    """One giant tooth of black lacquer, with a gold edge, laid into ivory wool."""
    top = weave(sc, twill, groups(4, 4), groups(4, 4), list(c), p=3.1, seed=5, fuzz=9000, fuzz_len=(5, 16), melange=.10, dome=3)
    X, Y = grid((-242, -242, 242, 242), .33); u = P / 8; x, y = X / u + 2 , Y / u + 2; kx, ky = np.floor(x % 8), np.floor(y % 8); dx, dy = kx < 4, ky < 4
    m = (dx & dy) | ((dx ^ dy) & (((x + y) % 4) < 2)); sd = from_mask(nd.gaussian_filter(m.astype(np.float32), 1.2), .33); rim = np.hypot(X, Y) - 238.5
    relief(sc, 'black', np.maximum(sd + 1.1, rim), X, Y, soft(3.0, 2.2), top - .6, deep=5)
    relief(sc, metal, np.maximum(np.abs(sd) - 1.15, rim), X, Y, soft(1.2, 1.5), top + .1, deep=5)
    for a in range(12): baton(sc, a * 30, 203 if a % 3 == 0 else 211, 228, 5.4 if a % 3 == 0 else 4.2, metal, top + 1.5)
    hand(sc, HD, dauphine(112, 17, 26), metal, top + 9); hand(sc, MD, dauphine(178, 14, 30), metal, top + 14); seconds(sc, SD, 188, 46, metal, top + 19, ball=6.5); cap(sc, 6.5, metal, top + 20)


def houndb(sc, c=('#ece4d4', '#0d0d0f'), metal='gold'):
    """A ring of fine houndstooth round a well of black lacquer; the figures are gold."""
    top = weave(sc, twill, groups(4, 4), groups(4, 4), list(c), p=3.3, seed=5, fuzz=9000, fuzz_len=(5, 16), melange=.10, dome=3, hole=lambda x, y: np.hypot(x, y) < 138, tone=fume(190, 242, .35))
    turned(sc, 'black', [(.01, -9.0), (60, -9.2), (120, -10), (142, -10.6)]); turned(sc, metal, [(136, -11), (140, -7), (146, 3), (150, 5), (152.5, 5), (155, 2.5), (155, -4)])
    for s, y in (('10', 58), ('08', -58)):
        X, Y = grid((-130, y - 70, 130, y + 70), .25); relief(sc, metal, text(X, Y, s, 'bodonimoda_600', 132, 0, y, 2, .5), X, Y, roof(.85, 2.6, 1.5), -6, top=metal + '_satin')
    for a in range(12): baton(sc, a * 30, 212, 229, 4.6, metal, top + 1.5)


def bars(digit, n=7):
    """a figure on n stripes: for each stripe the pieces (from, to), -1 = the foot, 1 = the top"""
    m = (n - 1) / 2; X = np.arange(n) - m; a, v = m + .72, .245; E = 2.5
    arc = lambda x, a, b: b * max(0., 1 - min(1, abs(x) / a) ** E) ** (1 / E)
    if digit == '0': return [[(-arc(x, a, 1), arc(x, a, 1))] if abs(x) > m - 1.5 else [(arc(x, m - .95, 1 - v), arc(x, a, 1)), (-arc(x, a, 1), -arc(x, m - .95, 1 - v))] for x in X]
    if digit == '1': return [[] if x < -m + 1 or x > 1.5 else ([(-1, 1)] if x > -.5 else [(1 - .30 - .11 * (-x), 1 - .10 * (-x))]) for x in X]
    if digit == '8':
        out = []; c1, h1, c2, h2 = .515, .485, -.465, .535
        for x in X:
            o1, o2 = arc(x, a - .12, h1), arc(x, a, h2); i1, i2 = arc(x, m - .95, h1 - v), arc(x, m - .95, h2 - v)
            if abs(x) > m - .5: out.append([(c1 - o1 * .92, c1 + o1), (c2 - o2, c2 + o2 * .92)])
            elif abs(x) > m - 1.5: out.append([(c2 - o2, c1 + o1)])
            else: out.append([(c1 + i1, c1 + o1), (c2 + i2, c1 - i1), (c2 - o2, c2 - i2)])
        return out
    raise ValueError(digit)


def gold_bars(sc, metal, digit, x0, y0, h, pitch, n, z, thick, tip=5.5, step=.25, slope=.56):
    """x0 = the middle of the first stripe"""
    for k, parts in enumerate(bars(digit, n)):
        for lo, hi in parts:
            lo, hi = y0 + lo * h / 2, y0 + hi * h / 2; X, Y = grid((-thick / 2 - 1, lo - 1, thick / 2 + 1, hi + 1), step); e = np.clip(np.minimum(Y - lo, hi - Y) / tip, 0, 1); w = thick * (1 - (1 - e) ** 2.2)
            i = len(sc.items); relief(sc, metal, np.abs(X) - w / 2 + (w < .2), X, Y, roof(slope, 99, .4), z, deep=2.5); spin(sc, i, 0, x0 + k * pitch)


def chalk(sc, c=('#18213c', '#9aa3b8'), metal='gold', pitch=11, n=7, h=172, stack=False):
    """Soft stripes of wool; where the time is, each stripe grows into a cut bar of gold."""
    m = 3; p = pitch / m; s = (lambda x, y: (np.abs(x) < 86) & (np.abs(y + 142) < 18)) if not stack else None
    top = weave(sc, twill, lambda i: np.where(i % m == 0, 1, 0), lambda j: 0 * j, list(c), p=p, q=3.4, seed=7, fuzz=70000, fuzz_len=(6, 22), comb=(-80, .6), melange=.20, dome=3, fuzz_light=1.05, shift=-.5 * p, plain_at=s, tone=fume(120, 245, .30))
    if stack: spots = [('1', -(n + .5) * pitch, h / 2 + 8), ('0', pitch, h / 2 + 8), ('0', -(n) * pitch, -h / 2 - 8), ('8', pitch, -h / 2 - 8)]
    else: spots = [('1', -(2 * n + 2) * pitch, 0), ('0', -(n + 1) * pitch, 0), ('0', 2 * pitch, 0), ('8', (n + 3) * pitch, 0)]
    for s, x, y in spots: gold_bars(sc, metal, s, round(x / pitch) * pitch, y, h, pitch, n, top - .8, pitch * .74)
    if not stack:
        X, Y = grid((-90, -160, 90, -124), .2); relief(sc, metal, text(X, Y, 'SAT 27 DEC', 'outfit_600', 23, 0, -142, 3.0), X, Y, roof(.8, 1.0, .8), top - .6)
        ball(sc, 'pearl', 5.6, 0, 200 - 400 * S / 60, top + 3.5)


def ball(sc, mat, r, x, y, z, n=48):
    a, b = np.meshgrid(np.linspace(0, 2 * np.pi, n + 1), np.linspace(0, np.pi, n // 2 + 1), indexing='ij'); V = np.stack([x + r * np.cos(a) * np.sin(b), y + r * np.sin(a) * np.sin(b), z + r * np.cos(b)], -1).reshape(-1, 3).astype(np.float32); k = n // 2 + 1
    i, j = np.meshgrid(np.arange(n), np.arange(n // 2), indexing='ij'); i, j = i.ravel(), j.ravel(); sc.add('mesh', [mat], V=V, F=np.stack([i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j], 1).astype(np.int32))


DIALS = dict(hound=hound, houndb=houndb, chalk=chalk, chalkb=lambda sc: chalk(sc, pitch=12, n=9, h=184, stack=True))

if __name__ == '__main__':
    name, out = sys.argv[1:3]; sc = Scene(); DIALS[name](sc); sc.save(out, back=sc.mats.get('back', '#050506')); print(name, len(sc.items), 'parts,', sum(v.nbytes for v in sc.a.values()) // 2 ** 20, 'MB', flush=True)
