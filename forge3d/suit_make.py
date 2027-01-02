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


def from_mask(m, step, soft_=.8):
    """a picture (0..1) -> how far to its edge, in dial units"""
    a = m > .5; return nd.gaussian_filter(np.where(a, .5 - nd.distance_transform_edt(a), nd.distance_transform_edt(~a) - .5), soft_) * step


def text(X, Y, s, font, size, x=0, y=0, track=0, fat=0, step=None):
    """the edge of words, drawn big and measured. x, y = the middle."""
    step = (step or abs(X[0, 1] - X[0, 0])) / 3; f = ImageFont.truetype(os.path.join(HERE, 'fonts', font + '.ttf'), int(round(size / step)))
    n, m = X.shape; n, m = n * 3, m * 3; im = Image.new('L', (m, n), 0); g = ImageDraw.Draw(im); w = [f.getlength(c) + track / step for c in s]; W = sum(w) - track / step
    b = g.textbbox((0, 0), '0' if s[0].isdigit() else 'H', font=f); px = (x - X[0, 0]) / step - W / 2; py = (Y[0, 0] - y) / step - (b[1] + b[3]) / 2
    for c, k in zip(s, w): g.text((px, py), c, font=f, fill=255); px += k
    return from_mask(np.asarray(im) / 255., step, 2.2)[1::3, 1::3] - fat


def grid(box, step):
    x0, y0, x1, y1 = box; return np.meshgrid(np.arange(x0, x1 + step, step), np.arange(y1, y0 - step, -step))


def relief(sc, mat, sd, X, Y, prof, z=0., deep=6., top=None, bend=None, H=None):
    """a cut or polished thing: prof(d) = its height d inside the edge. top = the material of flat parts."""
    step = abs(X[0, 1] - X[0, 0]); ins = sd <= 0; gy, gx = np.gradient(sd, step); g = np.maximum(np.hypot(gx, gy), .5); k = np.clip(sd, -step, 1.6 * step) / g; near = ins & (sd > -.45 * step); move = near | ~ins
    x, y = np.where(move, X - gx / g * k, X), np.where(move, Y + gy / g * k, Y)    # rows of Y go down; a point that is almost on the edge goes on the edge
    c = getattr(prof, 'crease', None); depth = np.where(near, 0, np.maximum(-sd, 0))
    if c and c > step:                                                             # the line where the slope ends: points near it go on it
        on = ins & ~near & (np.abs(sd + c) < .5 * step); kk = (sd + c) / g; x, y = np.where(on, X - gx / g * kk, x), np.where(on, Y + gy / g * kk, y); depth = np.where(on, c, depth)
    h = np.where(ins, prof(depth), prof(np.zeros(1))[0] - deep) + (0 if H is None else H); zz = z + h + (bend(x, y) if bend else 0)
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


def roof(slope, cap=99, edge=0., hw=None):
    f = lambda d: edge + np.minimum(d * slope * (1 - (.20 * d / hw if hw else 0)), cap); f.crease = cap / slope if cap < 50 else None; return f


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


def weave(sc, draft, warp, weft, yarns, p=3.2, q=None, R=240, seed=1, fibres=8, twist=2.6, fat=1.06, loose=.18, melange=.16, slub=.10, wander=.10, tilt=0., mats=('wool', 'wool'), dome=5., tone=None, back='#050506', fuzz=0, fuzz_len=(6, 20), comb=None, lift=1.0, fuzz_light=1.25, fuzz_r=.10, bare=None, wins=(), ds=1.0, fleck=None, z=0., hole=None, shift=0., plain_at=None, sink=0.):
    """draft(i, j) True = the long thread i is on top. warp(i), weft(j) = number of the yarn colour. mats = material of each yarn group (per yarn number, or one)."""
    if wins:
        h0, b0 = hole, bare; inside = lambda x, y: np.any([(np.abs(x - a) < w / 2 + 1) & (np.abs(y - b) < h / 2 + 1) for a, b, w, h in wins], 0); hole = (lambda x, y: h0(x, y) | inside(x, y)) if h0 else inside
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
                w = (m_of == mt)[:, None] & keep; l_, r_ = np.zeros_like(w), np.zeros_like(w); l_[:, 1:], r_[:, :-1] = w[:, :-1], w[:, 1:]; w = w & (l_ | r_); l_[:, 1:] = w[:, :-1]; run = np.cumsum((w & ~l_).ravel())[w.ravel()]; e = store.setdefault(str(mt), [])
                if len(run): e.append((np.bincount(run)[1:], *(v[w] for v in (x, y, zz, fr, col))))
    top = A + rw * .8
    if fuzz:                                                                       # loose wool on the cloth
        r = R * np.sqrt(rng.random(fuzz)); a = rng.uniform(0, 6.2832, fuzz); x0, y0 = r * np.cos(a), r * np.sin(a); ux, uy = x0 * ca + y0 * sa, -x0 * sa + y0 * ca; i, j = np.floor((ux - shift) / p).astype(int), np.floor(uy / q).astype(int); on = draft(i, j)
        yn = np.where(on, warp(i), weft(j)); yn = yn if plain_at is None else np.where(plain_at(x0, y0), 0, yn); col = C[yn] * fuzz_light * np.exp(.22 * rng.normal(0, 1, (fuzz, 1))); K = 8; Ln = rng.uniform(*fuzz_len, fuzz); d = rng.uniform(0, 6.2832, fuzz) if comb is None else math.radians(comb[0]) + rng.normal(0, comb[1], fuzz); bend = rng.normal(0, .10, fuzz)
        t = np.arange(K) / (K - 1); x, y, zz = [x0], [y0], []
        for k in range(1, K): x.append(x[-1] + np.cos(d) * Ln / K); y.append(y[-1] + np.sin(d) * Ln / K); d = d + bend + rng.normal(0, .06, fuzz)
        x, y = np.stack(x, 1), np.stack(y, 1); up = rng.uniform(.2, 1, fuzz)[:, None] * lift; rr = np.hypot(x, y); zz = top - rad * .55 + up * 3.0 * np.sin(np.pi * np.clip(t * .9 + .05, 0, 1))[None] - dome * (rr / R) ** 2 + z; keep = (rr < R).all(1)
        if hole is not None: keep &= ~hole(x, y).any(1)
        if bare is not None: keep &= ~bare(x, y).any(1)
        col = np.repeat(col[:, None, :], K, 1)
        if tone is not None: col = col * tone(x, y)[..., None]
        fr = np.broadcast_to(fuzz_r * (1 - .7 * t)[None], x.shape); e = store.setdefault('fuzz', []); w = np.broadcast_to(keep[:, None], x.shape); e.append((np.full(keep.sum(), K), *(v[w] for v in (x, y, zz, fr, col))))
    for mt, e in store.items():
        n, x, y, zz, fr, col = (np.concatenate(v) for v in zip(*e)); sc.add('curves', [mt], n=n.astype(np.int32), P=np.stack([x, y, zz], 1).astype(np.float32), r=fr.astype(np.float32), c=np.concatenate([col, np.ones((len(col), 1))], 1).astype(np.float32))
    turned(sc, 'back', [(.01, z - A - rw - .8 - sink), (R, z - A - rw - .8 - dome - sink)], 180); sc.mats['back'] = back    # sink: lower, where a well goes through the cloth
    return top + z


plain = lambda i, j: (i + j) % 2 == 0
twill = lambda i, j: (i + j) % 4 < 2
twill4 = lambda i, j: (i + j) % 8 < 4
fume = lambda r0, r1, low: lambda x, y: 1 - (1 - low) * (lambda t: t * t * (3 - 2 * t))(np.clip((np.hypot(x, y) - r0) / (r1 - r0), 0, 1))


def herring(n=12):
    def d(i, j): k = i % (2 * n); return np.where(k < n, (k + j) % 4 < 2, (2 * n - 1 - k + j + 2) % 4 < 2)
    return d


def groups(*g):
    seq = np.array(sum([[e[1] if isinstance(e, tuple) else k % 2] * (e[0] if isinstance(e, tuple) else e) for k, e in enumerate(g)], [])); return lambda i: seq[i % len(seq)]


# ---------------------------------------------------------------- the jeweller
def baton(sc, a, r0, r1, w, mat='gold', z=2., slope=.55, dx=0., step=.25, taper=1., top=None, cap=99):
    X, Y = grid((-w - 2, r0 - 2, w + 2, r1 + 2), step); sd = poly(X, Y, [(-w / 2 * taper, r0), (w / 2 * taper, r0), (w / 2, r1), (-w / 2, r1)]); k = len(sc.items); relief(sc, mat, sd, X, Y, roof(slope, cap, 1.6, w / 2), z, top=top, H=-.0016 * (Y - (r0 + r1) / 2) ** 2); spin(sc, k, a, dx)


def spin(sc, k, a, dx=0., up=0.):
    """turn all that was added since item k, clockwise from 12"""
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    for it in sc.items[k:]:
        n = it['key'] + ('V' if it['kind'] == 'mesh' else 'P'); V = sc.a[n]; x, y = V[:, 0] + dx, V[:, 1]; sc.a[n] = np.stack([x * c + y * s, -x * s + y * c, V[:, 2] + up], 1).astype(np.float32)


def dauphine(L, w, tail, b=.0): return [(0, L), (w / 2, b), (w * .20, -tail), (-w * .20, -tail), (-w / 2, b)]


def hand(sc, a, pts, mat, z, slope=.42, step=.25, edge=1.2):
    x, y = np.array(pts).T; X, Y = grid((x.min() - 2, y.min() - 2, x.max() + 2, y.max() + 2), step); k = len(sc.items); L = y.max(); relief(sc, mat, poly(X, Y, pts), X, Y, roof(slope, 99, edge, x.max()), z, deep=2.2, H=-.028 * L * (Y / L - .42) ** 2); spin(sc, k, a)


def seconds(sc, a, L, tail, mat, z, w=1.5, ball=None):
    X, Y = grid((-9, -tail - 9, 9, L + 2), .25); t = np.clip((Y + tail) / (L + tail), 0, 1); sd = np.maximum(np.abs(X) - (w * (1.15 - .75 * t)) / 1.6, np.maximum(-tail - Y, Y - L))
    if ball: sd = np.minimum(sd, np.abs(disc(X, Y, ball, 0, -tail + ball)) - 1.1)
    k = len(sc.items); relief(sc, mat, sd, X, Y, roof(.6, .7, .5), z, deep=1.2); spin(sc, k, a)


def cap(sc, r, mat, z):
    turned(sc, mat, [(.01, 3.2), (r * .55, 3.0), (r * .62, 2.5), (r * .80, 2.3), (r * .97, 1.7), (r, 1.0), (r, -3)], 360, z)


def bevel_ring(sc, r0, r1, mat, z, h=5., b=2.2):
    turned(sc, mat, [(r0, z - 8), (r0, z + h - b), (r0 + b, z + h), (r1 - b, z + h), (r1, z + h - b), (r1, z - 8)])


# ================================================================ the dials
KIT = False                                                                        # kit.py: every figure is a part of its own, at 0,0; the dial has none


def figures(sc, at_, draw):
    """at_ = [(figure, x, y)]: the time; draw(figure, x, y)"""
    for s, x, y in at_ if not KIT else [(d, 0, 0) for d in '0123456789']:
        i = len(sc.items); draw(s, x, y)
        if KIT: [it.update(part='digit' + s) for it in sc.items[i:]]


marks = lambda sc, i: [it.update(mark=1) for it in sc.items[i:]]                   # what stays in the light when the watch rests
moving = lambda sc, i, name: KIT and [it.update(part=name) for it in sc.items[i:]]


INK = dict(gold='#ecc987', steel='#e2e6ea', rose='#eeb79d', pale='#f3dfb6', blue='#7fb0ff')
LOOKS = dict(
    houndb=[dict(n='Ivory', c=('#f3ecde', '#0e0e11'), metal='gold', well='black'), dict(n='Navy', c=('#e9edf3', '#142448'), metal='steel', well='navy'), dict(n='Wine', c=('#f2e3d6', '#561224'), metal='rose', well='wine'), dict(n='Hunter', c=('#e8d6b0', '#1b3a2b'), metal='gold', well='green')],
    chalk=[dict(n='Navy', c=('#20273f', '#8f98b4'), metal='gold'), dict(n='Charcoal', c=('#2a2c32', '#b4b7bf'), metal='steel'), dict(n='Tobacco', c=('#432a1a', '#c79f6c'), metal='gold'), dict(n='Bottle', c=('#153228', '#93ae9c'), metal='rose')],
    birdseye=[dict(n='Midnight', c=('#202b55', '#151d3a', '#a9b6d8'), metal='rose', plate='navy', ink='rose', enamel='enamel_navy'), dict(n='Onyx', c=('#2b2c32', '#141519', '#d5d8de'), metal='steel', plate='black', ink='pale', enamel='enamel_black'), dict(n='Forest', c=('#1d4433', '#102b20', '#cdb77e'), metal='gold', plate='green', ink='gold', enamel='enamel_green'), dict(n='Claret', c=('#541a2c', '#320d1a', '#e3b39d'), metal='rose', plate='wine', ink='rose', enamel='enamel_wine')],
    herringbone=[dict(n='Grey', c=('#b9bfc9', '#1b1e24'), metal='steel', plate='wine', ink='pale', thread='#d9dce2'), dict(n='Camel', c=('#d6b283', '#5b3b20'), metal='gold', plate='#2c1a0d', ink='gold', thread='#f3e3c4'), dict(n='Sky', c=('#9db4d2', '#1a2744'), metal='steel', plate='navy', ink='pale', thread='#dfe7f2'), dict(n='Coal', c=('#5e6169', '#0f1013'), metal='rose', plate='black', ink='rose', thread='#b9a49a')],
    glen=[dict(n='Grey', c=('#94979f', '#1b1e26', '#3b6fd6'), metal='steel', hands='steel', rim='navy', ink='steel', cord='#2f63c4'), dict(n='Tobacco', c=('#c0a581', '#38261a', '#d2562c'), metal='gold', hands='gold', rim='#24140b', ink='gold', cord='#c4512a'), dict(n='Claret', c=('#dccfbb', '#4a1424', '#9c2340'), metal='rose', hands='rose', rim='wine', ink='rose', cord='#8e1f36'), dict(n='Moss', c=('#97a38c', '#1b2d23', '#e0ab42'), metal='gold', hands='gold', rim='green', ink='gold', cord='#c98f2a')],
    windowpane=[dict(n='Green', c=('#1a5243', '#10392e'), metal='gold'), dict(n='Navy', c=('#223262', '#16224a'), metal='rose'), dict(n='Grey', c=('#5c6069', '#464a53'), metal='steel'), dict(n='Claret', c=('#64192c', '#450f1d'), metal='gold')],
    tweed=[dict(n='Heath', c=('#a67a4e', '#ba9063', '#553720', '#684930'), metal='gold', hide='leather_dark', ink='gold'), dict(n='Moss', c=('#75804f', '#8a9461', '#2e3820', '#3f4a2b'), metal='gold', hide='leather_dark', ink='gold'), dict(n='Lake', c=('#6f83a0', '#8a9dba', '#243044', '#35445d'), metal='steel', hide='leather_black', ink='steel'), dict(n='Rust', c=('#a5492a', '#bd6340', '#47180e', '#5d2616'), metal='gold', hide='leather_dark', ink='gold')],
    blacktie=[dict(n='Black', c=('#3a3c46', '#1b1c22'), metal='gold', satin='satin_black', ink='gold'), dict(n='Midnight', c=('#2f3b66', '#141d3c'), metal='steel', satin='satin_navy', ink='steel'), dict(n='Claret', c=('#6b1b30', '#380b19'), metal='gold', satin='satin_black', ink='gold'), dict(n='Ivory', c=('#efe7d5', '#dcd2bb'), metal='gold', satin='satin_black', ink='#2a2116')])


def hound(sc, c=('#fffaf0', '#f8f0e2'), P=286, metal='gold', lacquer='black'):
    """One giant tooth of black lacquer, with a gold edge, laid into ivory wool."""
    X, Y = grid((-242, -242, 242, 242), .33); u = P / 8; x, y = X / u + 2, Y / u + 2; dx, dy = np.floor(x % 8) < 4, np.floor(y % 8) < 4
    m = (dx & dy) | ((dx ^ dy) & (((x + y) % 4) < 2)); sd = from_mask(nd.gaussian_filter(m.astype(np.float32), 1.2), .33); rim = np.hypot(X, Y) - 236
    under = lambda a, b: nd.map_coordinates(sd, [(242 - b) / .33, (a + 242) / .33], order=0, mode='nearest') < 1.5
    top = weave(sc, twill, groups(4, 4), groups(4, 4), list(c), p=1.8, seed=5, fibres=6, twist=4.5, fuzz=110000, fuzz_len=(4, 11), comb=(-55, .7), melange=.04, slub=.05, loose=.12, dome=5.5, bare=under, back='#b9b1a2', fat=1.2, fuzz_light=1.0, fuzz_r=.16, lift=.45)
    sag = -5.5 * (X ** 2 + Y ** 2) / 238 ** 2
    relief(sc, lacquer, np.maximum(sd + 1.2, rim), X, Y, soft(3.2, 2.2), top + 1.2, deep=9, H=sag); relief(sc, metal, np.maximum(np.abs(sd) - 1.3, rim), X, Y, soft(1.3, 1.6), top + 1.5, deep=7, H=sag)
    turned(sc, metal, [(232.5, top - 9), (232.5, top + 1.5), (234.5, top + 3.6), (237.5, top + 3.6), (239.8, top)])
    for a in range(12): baton(sc, a * 30, 194 if a % 3 == 0 else 204, 226, 6.6 if a % 3 == 0 else 5.2, metal, top + 2.2, .62)
    hand(sc, HD, dauphine(112, 19, 26), metal, top + 10); hand(sc, MD, dauphine(174, 15.5, 30), metal, top + 15); seconds(sc, SD, 184, 46, metal, top + 20, ball=6.5); cap(sc, 6.8, metal, top + 21)


def houndb(sc, c=('#f3ecde', '#0e0e11'), metal='gold', well='black'):
    """A ring of fine houndstooth round a well of black lacquer; the figures are gold."""
    top = weave(sc, twill4, groups(8, 8), groups(8, 8), list(c), p=1.5, seed=5, fibres=6, twist=4, fuzz=9000, fuzz_len=(3, 8), fuzz_r=.07, lift=.5, melange=.07, slub=.06, loose=.12, dome=3, hole=lambda x, y: np.hypot(x, y) < 150, tone=fume(190, 242, .55), sink=14)
    turned(sc, well, [(.01, -9.0), (60, -9.2), (120, -10), (142, -10.6)]); turned(sc, metal, [(136, -11), (140, -7), (146, 3), (150, 5), (152.5, 5), (155, 2.5), (155, -4)])
    def draw(s, x, y): X, Y = grid((x - (134 if len(s) > 1 else 52), y - 74, x + (134 if len(s) > 1 else 52), y + 74), .25); relief(sc, metal, text(X, Y, s, 'bodonimoda_600', 126, x, y, 2, .5), X, Y, roof(.95, 2.3, 1.5), -6, top=metal + '_satin')
    figures(sc, [('10', 0, 66), ('08', 0, -41)], draw)
    words(sc, 'SAT 27', 'outfit_600', 19, 0, -119, -8.6, metal, 2.2, .3)
    for a in range(12): baton(sc, a * 30, 206 if a % 3 == 0 else 212, 229, 5.6 if a % 3 == 0 else 4.8, metal, top + 1.5, .62)
    turned(sc, metal, [(232.5, top - 9), (232.5, top + 1.5), (234.5, top + 3.6), (237.5, top + 3.6), (239.8, top)]); i = len(sc.items); brilliant(sc, 9.5, *at(0 if KIT else SD, 150.5), 6.5); moving(sc, i, 'stone')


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
    return figure(digit)


def figure(d, v=.245):
    """the other figures, for seven stripes"""
    m, X = 3, range(-3, 4); a, i_ = m + .72, m - .95; arc = lambda x, a, b, E=2.5: b * max(0., 1 - min(1, abs(x) / a) ** E) ** (1 / E)
    if d == '2':  # bowl at the top, a slope, a foot
        c,h=.36,.64; out=[]
        for x in X:
            top=c+arc(x,a,h); inn=c+arc(x,i_,h-v)
            # slope: from the right side of the bowl down to the left foot
            s=lambda x: -1+v+ (x+3)/6*(1.02)
            p=[(-1,-1+v)]
            if x==-3: p=[(-1,-1+v+.10),(c-.06,top)]
            elif x==-2: p=[(-1,-.42),(c+.10,top)]
            elif x==3: p=[(-1,-1+v),(c-.36,top)]
            elif x==2: p=[(-1,-1+v),(-.22,top)]
            elif x==1: p=[(-1,-1+v),(-.42,.06),(inn,top)]
            elif x==0: p=[(-1,-1+v),(-.60,-.12),(inn,top)]
            elif x==-1: p=[(-1,-.28),(inn,top)]
            out.append(p)
        return out
    if d=='3':
        c1,h1,c2,h2=.50,.50,-.46,.54; out=[]
        for x in X:
            o1,o2=arc(x,a-.12,h1),arc(x,a,h2); i1,i2=arc(x,i_,h1-v),arc(x,i_,h2-v)
            if x==3: out.append([(c1-o1*.92,c1+o1),(c2-o2,c2+o2*.92)])
            elif x==2: out.append([(c2-o2,c1+o1)])
            elif x==-3: out.append([(c1+.04,c1+o1),(c2-o2,c2-.04)])
            elif x==-2: out.append([(c1+.10,c1+o1),(c2-o2,c2-.10)])
            elif x==-1: out.append([(c1+i1,c1+o1),(c2-o2,c2-i2)])
            else: out.append([(c1+i1,c1+o1),(c2+i2,c1-i1),(c2-o2,c2-i2)])
        return out
    if d=='4':
        out=[]
        for x in X:
            if x in (1,2): out.append([(-1,1)] if x==1 else [(-1,1)])
            elif x==3: out.append([(-.52,-.52+v)])
            else:
                t=(x+3)/4; top=-.27+ (1+.27)*((x+3.6)/4.2); out.append([(-.52,min(1,top)) if x==-3 else (-.52,-.52+v)]+([(top-.52,min(1,top))] if x>-3 else []))
        return out
    if d=='5':
        c,h=-.36,.64; out=[]
        for x in X:
            o,i=arc(x,a,h),arc(x,i_,h-v)
            if x==-3: out.append([(c-o,c-.06),(-.02,1)])
            elif x==-2: out.append([(c-o,c-.12),(-.06,1)])
            elif x==3: out.append([(c-o,c+o),(1-v,1)])
            elif x==2: out.append([(c-o,c+o),(1-v,1)])
            else: out.append([(c-o,c-i),(c+i,c+o),(1-v,1)])
        return out
    if d in '69':
        c,h=-.38,.62; out=[]
        for x in X:
            o,i=arc(x,a,h),arc(x,i_,h-v); O=arc(x,a,1); I=arc(x,i_,1-v)
            if x==-3: q=[(-O,O*.94)]
            elif x==-2: q=[(-O,O)]
            elif x==3: q=[(c-o,c+o),(.50,O)]
            elif x==2: q=[(c-o,c+o),(.56,O)]
            else: q=[(c-o,c-i),(c+i,c+o),(I,O)]
            out.append(q)
        if d=='9': out=[[(-hi,-lo) for lo,hi in q][::-1] for q in out[::-1]]
        return out
    if d=='7':
        out=[]
        for x in X:
            # the slope: from the right top to the foot
            c=-1+ (x+1.55)/4.55*2.0
            if x==3: out.append([(.22,1)])
            elif x==2: out.append([(-.16,1)])
            elif x==1: out.append([(-.62,.28),(1-v,1)])
            elif x==0: out.append([(-1,-.12),(1-v,1)])
            elif x==-1: out.append([(-1,-.56),(1-v,1)])
            else: out.append([(1-v,1)])
        return out


def gold_bars(sc, metal, digit, x0, y0, h, pitch, n, z, thick, tip=5.5, step=.25, slope=.56):
    """x0 = the middle of the first stripe"""
    for k, parts in enumerate(bars(digit, n)):                                    # each bar: a brushed top, a polished slope round it
        for lo, hi in parts:
            lo, hi = y0 + lo * h / 2, y0 + hi * h / 2; X, Y = grid((-thick / 2 - 1, lo - 1, thick / 2 + 1, hi + 1), step); e = np.clip(np.minimum(Y - lo, hi - Y) / tip, 0, 1); w = thick * (1 - (1 - e) ** 2.2)
            i = len(sc.items); relief(sc, metal, np.abs(X) - w / 2 + (w < .2), X, Y, roof(.85, 1.9, .8), z, deep=6, top=metal + '_satin'); spin(sc, i, 0, x0 + k * pitch)


def chalk(sc, c=('#20273f', '#8f98b4'), metal='gold', pitch=11, n=7, h=172, stack=False):
    """Soft stripes of wool; where the time is, each stripe grows into a cut bar of gold."""
    m = 6; p = pitch / m; s = (lambda x, y: (np.abs(x) < 86) & (np.abs(y + 142) < 18)) if not stack else None
    near = lambda x, y: (np.abs(y) < h / 2 + 4) & (np.abs(x) < (2 * n + 3) * pitch) if not stack else (np.abs(y) < h + 12) & (np.abs(x) < (n + 1.5) * pitch)
    gold_at = (lambda x, y: near(x, y) & (np.abs(x - np.round(x / pitch) * pitch) < pitch * .46)) if not KIT else None
    top = weave(sc, lambda i, j: np.where(i % m == 0, True, (i + j) % 4 < 2), lambda i: np.where(i % m == 0, 1, 0), lambda j: 0 * j, list(c), p=p, q=1.9, seed=7, fibres=6, twist=12, fuzz=130000, fuzz_len=(3, 9), comb=(-88, .22), melange=.14, slub=.06, loose=.14, dome=3, fuzz_light=1.0, fuzz_r=.10, lift=.4, shift=-.5 * p, plain_at=s, tone=fume(120, 245, .46), bare=gold_at)
    if stack: spots = [('1', -(n + .5) * pitch, h / 2 + 8), ('0', pitch, h / 2 + 8), ('0', -(n) * pitch, -h / 2 - 8), ('8', pitch, -h / 2 - 8)]
    else: spots = [('1', -(2 * n + 2) * pitch, 0), ('0', -(n + 1) * pitch, 0), ('0', 2 * pitch, 0), ('8', (n + 3) * pitch, 0)]
    figures(sc, spots, lambda s, x, y: gold_bars(sc, metal, s, round(x / pitch) * pitch if not KIT else -(n - 1) / 2 * pitch, y, h, pitch, n, top + .8, pitch * .76))
    if not stack:
        X, Y = grid((-90, -160, 90, -124), .2); words(sc, 'SAT 27 DEC', 'outfit_600', 23, 0, -142, top - .5, metal, 3.0, .3)
        i = len(sc.items); ball(sc, 'pearl', 6.2, 0, 0, top + 5); marks(sc, i)


def brilliant(sc, r, x, y, z, mat='diamond'):
    """a cut stone: a flat table with eight long and eight short facets, flat shaded"""
    a8, b8 = np.arange(8) * np.pi / 4, (np.arange(8) + .5) * np.pi / 4; V = [(x, y, z + r * .62)] + [(x + .54 * r * math.cos(a), y + .54 * r * math.sin(a), z + r * .60) for a in a8] + [(x + .80 * r * math.cos(b), y + .80 * r * math.sin(b), z + r * .36) for b in b8] + [(x + r * math.cos(a), y + r * math.sin(a), z) for a in a8]; F = []
    for k in range(8): n = (k + 1) % 8; F += [(0, 1 + k, 1 + n), (1 + k, 9 + k, 1 + n), (1 + n, 9 + k, 9 + n), (9 + k, 17 + k, 17 + n), (1 + n, 9 + k, 17 + n), (1 + n, 17 + n, 9 + n)]
    sc.add('mesh', [mat], V=np.array(V, np.float32), F=np.array(F, np.int32))


def ball(sc, mat, r, x, y, z, n=48):
    a, b = np.meshgrid(np.linspace(0, 2 * np.pi, n + 1), np.linspace(0, np.pi, n // 2 + 1), indexing='ij'); V = np.stack([x + r * np.cos(a) * np.sin(b), y + r * np.sin(a) * np.sin(b), z + r * np.cos(b)], -1).reshape(-1, 3).astype(np.float32); k = n // 2 + 1
    i, j = np.meshgrid(np.arange(n), np.arange(n // 2), indexing='ij'); i, j = i.ravel(), j.ravel(); sc.add('mesh', [mat], V=V, F=np.stack([i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j], 1).astype(np.int32))


def polar(sc, mat, r0, r1, h, z=0., nr=60, na=2880):
    """a ring that is cut by an engine: h(angle, 0..1) = height"""
    a = np.arange(na) * 2 * np.pi / na; r = np.linspace(r0, r1, nr); A, R = np.meshgrid(a, r, indexing='ij'); V = np.stack([R * np.sin(A), R * np.cos(A), z + h(A, (R - r0) / (r1 - r0))], -1).reshape(-1, 3).astype(np.float32); i, k = np.meshgrid(np.arange(na), np.arange(nr - 1), indexing='ij'); i, k = i.ravel(), k.ravel(); j = (i + 1) % na
    sc.add('mesh', [mat], V=V, F=np.stack([i * nr + k, j * nr + k, j * nr + k + 1, i * nr + k + 1], 1).astype(np.int32))


def words(sc, s, font, size, x, y, z, mat='gold', track=1., fat=.15, h=1.0):
    w = size * .45 * len(s) + track * len(s) + 20; X, Y = grid((x - w, y - size * .75, x + w, y + size * .75), .2); relief(sc, mat, text(X, Y, s, font, size, x, y, track, fat), X, Y, roof(.8, h, .5), z, deep=3, top=mat + '_satin')


def window(sc, s, x, y, w, h, z, frame, plate, ink, size=20, font='outfit_600', r=4., b=3.2, track=1.2):
    """a small window with a polished frame and words on a deep plate"""
    X, Y = grid((x - w / 2 - 6, y - h / 2 - 6, x + w / 2 + 6, y + h / 2 + 6), .22); sd = rbox(X, Y, w, h, x, y, r)
    relief(sc, plate, sd - 1, X, Y, lambda d: 0 * d, z - 1.6, deep=2); relief(sc, frame, np.maximum(sd - b, -sd), X, Y, lambda d: 1.4 + np.minimum(d * .9, 1.6), z, deep=6); words(sc, s, font, size, x, y, z - 1.5, ink, track, .15, .5)


def stitches(sc, r, n, length, color, z, thick=1.0, mat='silk'):
    """small hand stitches in a ring"""
    K = 14; t = np.linspace(-1, 1, K); P, C, Rr, N = [], [], [], []; rng = np.random.default_rng(3); c = lin(color)
    for a in range(n):
        a0 = 2 * math.pi * (a + .5) / n + rng.normal(0, .002)
        for f in range(7):
            q = f * 2.4; o = (0, 0) if f == 0 else (thick * .55 * math.cos(q), thick * .55 * math.sin(q)); ph = t * length / 2 / r; tw = t * 3 + q; rr = r + (thick * .55 * np.cos(tw) if f else 0); h = z + thick * 1.5 * np.sqrt(np.clip(1 - t ** 4, 0, 1)) - .8 + (thick * .55 * np.sin(tw) if f else 0)
            P.append(np.stack([rr * np.sin(a0 + ph), rr * np.cos(a0 + ph), h], 1)); C.append(np.tile([*(c * rng.uniform(.8, 1.15)), 1], (K, 1))); Rr.append(np.full(K, thick * .36)); N.append(K)
    sc.add('curves', [mat], n=np.array(N, np.int32), P=np.concatenate(P).astype(np.float32), r=np.concatenate(Rr).astype(np.float32), c=np.concatenate(C).astype(np.float32))


def track(sc, r0, r1, mat, z, big=0., n=60, w=.9, skip=lambda k: False):
    for k in range(n):
        if skip(k): continue
        X, Y = grid((-3, r0 - big - 1, 3, r1 + 1), .25); i = len(sc.items); relief(sc, mat, rbox(X, Y, w * (1.6 if big and k % 5 == 0 else 1), r1 - r0 + (big if k % 5 == 0 else 0), 0, (r0 + r1 - (big if k % 5 == 0 else 0)) / 2), X, Y, roof(.8, .5, .3), z, deep=1.5); spin(sc, i, k * 360 / n)


def birdseye(sc, c=('#202b55', '#151d3a', '#a9b6d8'), metal='rose', plate='navy', ink='rose', enamel='enamel_navy'):
    """His watch: midnight cloth with small glints of silk, a ring of deep blue enamel, rose gold."""
    eye = lambda i, j: (i % 4 < 2) & ((j + (i // 4 % 2) * 4) % 8 < 3)
    top = weave(sc, lambda i, j: np.where(i % 4 < 2, eye(i, j), (i + j) % 2 == 0), lambda i: np.where(i % 4 < 2, 2, 0), lambda j: 0 * j + 1, list(c), p=1.55, q=1.5, fibres=6, twist=4, wins=[(0, -98, 88, 29)], R=186, seed=4, fuzz=1500, fuzz_len=(3, 8), fuzz_r=.07, melange=.12, slub=.05, dome=4, mats=('wool', 'wool', 'silk'), tone=fume(80, 188, .50), fat=1.12)
    polar(sc, enamel, 186, 234, lambda a, u: (.42 * np.abs(np.sin(a * 108 + 1.2 * np.sin(u * math.pi * 2))) - .2) * np.sin(np.pi * u) ** .4 + 2.2 - 2.2 * (u - .5) ** 2, top - 3, 40, 5760)
    bevel_ring(sc, 183, 189, metal, top - 1, 4.2, 2.4); turned(sc, metal, [(232, top - 4), (232, top + 1.5), (234, top + 4), (237, top + 4), (239.5, top + .5)])
    for a in range(12):
        big = a % 3 == 0; X, Y = grid((-9, 176, 9, 228), .25); k = len(sc.items); relief(sc, metal, poly(X, Y, [(0, 180), (5.4 if big else 4.2, 212), (0, 226 if big else 221), (-5.4 if big else -4.2, 212)]), X, Y, roof(.62, 99, .8), top + 2.6, deep=5); spin(sc, k, a * 30); marks(sc, k)
    window(sc, 'SAT 27', 0, -98, 88, 29, top, metal, plate, ink, 19)
    hand(sc, HD, dauphine(108, 17, 26), metal, top + 9); hand(sc, MD, dauphine(166, 13.5, 30), metal, top + 14); seconds(sc, SD, 176, 46, metal, top + 19, 1.4, 6); cap(sc, 6.5, metal, top + 20)


def herringbone(sc, c=('#b9bfc9', '#1b1e24'), metal='steel', plate='wine', ink='pale', thread='#d9dce2'):
    """The overcoat: soft grey wool, steel cut like a diamond, one drop of wine red."""
    top = weave(sc, herring(18), lambda i: 0 * i, lambda j: 0 * j + 1, list(c), p=2.95, q=2.75, wins=[(0, -98, 90, 30)], seed=8, fuzz=52000, fuzz_len=(6, 20), comb=(-90, .9), melange=.30, slub=.16, dome=5, tone=fume(110, 245, .34), fuzz_light=.95, fuzz_r=.085)
    turned(sc, metal, [(232.5, top - 6), (232.5, top + 1.5), (234.5, top + 3.6), (237.5, top + 3.6), (239.8, top)]); stitches(sc, 225, 120, 5.0, thread, top, .75)
    for a in range(12):
        for dx in ((-5.2, 5.2) if a == 0 else (0,)): baton(sc, a * 30, 168 if a % 3 == 0 else 182, 212, 7.2 if a % 3 == 0 and a else 6.0, metal, top + 1, .62, dx)
    window(sc, 'SAT 27', 0, -98, 90, 30, top, metal, plate, ink, 19.5)
    hand(sc, HD, dauphine(108, 19, 26), metal, top + 9); hand(sc, MD, dauphine(166, 15, 30), metal, top + 14); seconds(sc, SD, 176, 46, metal, top + 19, 1.4, 6); cap(sc, 6.8, metal, top + 20)


def glen(sc, c=('#94979f', '#1b1e26', '#3b6fd6'), metal='steel', hands='steel', rim='navy', ink='steel', cord='#2f63c4'):
    """The check of kings: fine grey wool, hands of blue steel, a button of mother-of-pearl that turns with the seconds."""
    seq = np.array(sum([[e[1]] * e[0] for e in [(4, 0), (4, 1)] * 5 + [(2, 0), (2, 1)] * 10], [])); n = len(seq); seq[19:21] = 2; k = lambda i: seq[(i + 20) % n]
    well = lambda x, y: np.hypot(x, y + 94) < 45
    top = weave(sc, twill, k, k, list(c), p=1.8, fibres=6, twist=4, R=194, seed=6, fuzz=3500, fuzz_len=(3, 8), fuzz_r=.07, melange=.12, dome=4, tone=fume(110, 200, .62), wins=[(0, 98, 88, 29)], hole=well, sink=14)
    turned(sc, rim, [(188, top - 3), (192, top - 1.2), (212, top - .6), (236, top - 1.6)]); bevel_ring(sc, 189, 194.5, metal, top - 1, 4.0, 2.3); turned(sc, metal, [(232.5, top - 6), (232.5, top + 1.5), (234.5, top + 3.6), (237.5, top + 3.6), (239.8, top)])
    for a in range(12):
        for dx in ((-4.6, 4.6) if a == 0 else (0,)): baton(sc, a * 30, 199, 227, 5.6 if a % 3 == 0 and a else 4.6, metal, top + .6, .62, dx)
    i = len(sc.items); turned(sc, rim, [(.01, -9), (40, -9), (44, -8)]); turned(sc, metal, [(41, -9), (42, 1), (44, 4.2), (47.5, 4.2), (49.5, 1.5), (49.5, -5)])
    X, Y = grid((-38, -38, 38, 38), .22); R = np.hypot(X, Y); holes = np.minimum.reduce([disc(X, Y, 3.3, a, b) for a in (-6.4, 6.4) for b in (-6.4, 6.4)]); sd = np.maximum(R - 35, -holes)
    relief(sc, 'mop', sd, X, Y, soft(3, 3.2), -5, H=2.2 * np.exp(-((R - 27) / 5) ** 2) - 2.4 * np.exp(-(R / 17) ** 4)); 
    for q in (45, -45):                                                            # the thread that holds it
        t = np.linspace(-1, 1, 24); P = []; ca, sa = math.cos(math.radians(q)), math.sin(math.radians(q))
        for f in range(12):
            o, h = 1.5 * math.cos(f * 2.4) * math.sqrt(f / 11), 1.5 * math.sin(f * 2.4) * math.sqrt(f / 11); u = t * 9.4; P.append(np.stack([u * ca - o * sa, u * sa + o * ca, -1.2 + h * .7 + (2.4 if q > 0 else 1.2) - 6.5 * np.abs(t) ** 6], 1))
        P = np.concatenate(P); sc.add('curves', ['silk'], n=np.full(12, 24, np.int32), P=P.astype(np.float32), r=np.full(len(P), .55, np.float32), c=np.tile([*lin(cord), 1], (len(P), 1)).astype(np.float32))
    spin(sc, i + 2, 0 if KIT else SD); moving(sc, i + 2, 'button')
    for it in sc.items[i:]: sc.a[it['key'] + ('V' if it['kind'] == 'mesh' else 'P')][:, 1] -= 94
    window(sc, 'SAT 27', 0, 98, 88, 29, top, metal, rim, ink, 19)
    hand(sc, HD, dauphine(112, 19, 26), hands, top + 9); hand(sc, MD, dauphine(176, 15, 30), hands, top + 14); cap(sc, 6.8, metal, top + 16)


def windowpane(sc, c=('#1a5243', '#10392e'), metal='gold'):
    """The country suit: deep green wool in a window frame of gold wire, one figure in each window."""
    q = 60
    top = weave(sc, plain, lambda i: 0 * i, lambda j: 0 * j + 1, list(c), p=2.5, seed=9, fuzz=16000, fuzz_len=(4, 12), fuzz_r=.08, melange=.20, dome=4, tone=fume(120, 245, .42))
    i = len(sc.items)
    X, Y = grid((-240, -240, 240, 240), .33); lines = np.minimum.reduce([np.abs(X - v) for v in (-120, 0, 120)] + [np.abs(Y - v) for v in (-120, 0, 120)]); relief(sc, metal, np.maximum(lines - 1.25, np.hypot(X, Y) - 236), X, Y, soft(1.25, 1.5), top - .5, deep=4)
    for a in (-120, 0, 120):
        for b in (-120, 0, 120):
            X, Y = grid((a - 9, b - 9, a + 9, b + 9), .22); relief(sc, metal, (np.abs(X - a) + np.abs(Y - b)) / 1.4142 - 4.6, X, Y, roof(.7, 99, 1.4), top - .5, deep=4)
    marks(sc, i)
    def draw(s, x, y): X, Y = grid((x - 60, y - 60, x + 60, y + 60), .22); relief(sc, metal, text(X, Y, s, 'outfit_600', 124, x, y), X, Y, roof(.75, 2.6, 1.6), top, top=metal + '_satin')
    figures(sc, [('1', -q - 2, q), ('0', q, q), ('0', -q, -q), ('8', q, -q)], draw)
    for s, x, y, z in () if KIT else (('SAT', -q, 168, 28), ('27', q, 168, 28), ('6,482', -q + 3, -160, 25), ('84%', q - 3, -160, 25), ('72', -172, q, 27), ('24°', 174, q, 27), ('30%', -172, -q, 25), ('6:14', 172, -q, 25)): words(sc, s, 'outfit_600', z, x, y, top - .4, metal)


def tweed(sc, c=('#a67a4e', '#ba9063', '#553720', '#684930'), metal='gold', hide='leather_dark', ink='gold'):
    """The country house: rich wool with drops of colour, woven leather buttons, old gold."""
    top = weave(sc, twill, lambda i: (i * 7 + i // 3) % 2, lambda j: 2 + (j * 5 + j // 4) % 2, list(c), p=3.3, seed=11, slub=.30, melange=.34, fuzz=26000, fuzz_len=(5, 16), dome=5, tone=fume(110, 245, .42), fleck=(.045, ['#c8622a', '#2f7a72', '#d9b45a', '#e8dcc4', '#7d2a34'], 20), fuzz_r=.09)
    turned(sc, metal, [(232.5, top - 6), (232.5, top + 1.5), (234.5, top + 3.6), (237.5, top + 3.6), (239.8, top)])
    for a in range(12):
        if a % 3: baton(sc, a * 30, 184, 216, 6, metal, top + 1, .62)
        else:
            x0, y0 = at(a * 30, 196); X, Y = grid((-25, -25, 25, 25), .25); R = np.hypot(X, Y); u, v = X / 14, Y / 14; iu, iv = np.round(u), np.round(v); on = (iu + iv) % 2 == 0; fu, fv = (u - iu) * 2, (v - iv) * 2; A = np.where(on, fu, fv); B = np.where(on, fv, fu); strip = 2.6 * np.sqrt(np.clip(1 - (A * .97) ** 2, 0, 1)) * (1 - .30 * B ** 2) + .25 * np.cos(A * 9)
            i = len(sc.items); relief(sc, hide, R - 21.5, X, Y, soft(21.5, 9), top - 1, deep=8, H=nd.gaussian_filter(strip, 1.2)); spin(sc, i, 45)
            for it in sc.items[i:]: sc.a[it['key'] + 'V'][:, 0] += x0; sc.a[it['key'] + 'V'][:, 1] += y0
    X, Y = grid((-66, -128, 66, -70), .22); relief(sc, hide, rbox(X, Y, 104, 38, 0, -98, 19), X, Y, soft(4, 2.6), top - .4); words(sc, 'SAT 27', 'outfit_600', 20, 0, -98, top + 1.7, ink, 1.4, .1, .4)
    leaf = lambda L, w, t: [(0, L), (w * .22, L * .86), (w * .5, L * .52), (w * .42, L * .26), (w * .16, L * .08), (w * .16, -t), (-w * .16, -t), (-w * .16, L * .08), (-w * .42, L * .26), (-w * .5, L * .52), (-w * .22, L * .86)]
    hand(sc, HD, leaf(112, 22, 24), metal, top + 9); hand(sc, MD, leaf(172, 18, 28), metal, top + 14); seconds(sc, SD, 176, 46, metal, top + 19, 1.4, 6); cap(sc, 6.8, metal, top + 20)


def blacktie(sc, c=('#3a3c46', '#1b1c22'), metal='gold', satin='satin_black', ink='gold'):
    """The dinner suit: a shawl collar of silk satin, fine pleats, studs of onyx in gold."""
    top = weave(sc, lambda i, j: (i + 2 * j) % 4 < 2, lambda i: 0 * i, lambda j: 0 * j + 1, list(c), p=2.4, seed=21, fuzz=9000, fuzz_len=(5, 14), melange=.22, dome=3, tone=fume(150, 245, .5), hole=lambda x, y: (np.abs(x) < 90 * (1 - np.clip((240 - y) / 402, 0, 1) ** 1.35) + 7) & (y > -150))
    X, Y = grid((-240, -240, 240, 240), .4); ax = np.abs(X); s = np.clip((240 - Y) / 402, 0, 1.3); xi = 90 * (1 - np.clip(s, 0, 1) ** 1.35) - np.clip(s - 1, 0, 1) * 200; xo = xi + 66 * np.clip(np.sin(np.pi * np.clip(.16 + .84 * s, 0, 1)), 0, 1) ** .62; rim = np.hypot(X, Y) - 238
    u = (ax - 15) / 11.5; f = u - np.floor(u); pl = np.where(ax > 15, 1.7 * f ** .7, 2.4) ; relief(sc, 'cotton', np.maximum(np.maximum((ax - xi - 14) * .94, rim), -146 - Y), X, Y, lambda d: 0 * d, -2.4, deep=4, H=nd.gaussian_filter(pl, .8) + .10 * np.sin(X * 4.2) * np.sin(Y * 4.2))
    q = np.clip((ax - xi) / np.maximum(xo - xi, 1), 0, 1); d1 = np.clip((ax - xi) / 20, 0, 1); roll = 10 * np.sqrt(np.clip(1 - (1 - d1) ** 2, 0, 1)) + 2.4 * np.sin(q * np.pi) + .8 * np.sin(Y / 47 + q * 2.0) * q; relief(sc, satin, np.maximum(np.maximum(xi - ax, ax - xo) * .94, rim), X, Y, soft(2.0, 1.5), top - 1.5, deep=9, H=nd.gaussian_filter(roll, 1.5))
    for y in (88, 44, -44, -88):
        i = len(sc.items); turned(sc, metal, [(5.0, 1), (5.6, 3.4), (6.6, 4.0), (7.8, 3.2), (8.2, 0), (8.2, -3)], 180, .6); turned(sc, 'onyx', [(.01, 5.6), (1.5, 5.4), (3, 4.9), (4.4, 3.9), (5.4, 2.6)], 180, .6); marks(sc, i)
        for it in sc.items[i:]: sc.a[it['key'] + 'V'][:, 1] += y
    X, Y = grid((-84, 124, 84, 212), .3); a = np.abs(X); y = Y - 168; half = 10.5 + 26 * (lambda t: t * t * (3 - 2 * t))(np.clip((a - 4) / 62, 0, 1)) - 2 * np.clip((a - 60) / 14, 0, 1) + 1.2 * np.sin(a / 11); sd = np.maximum(np.maximum(np.abs(y) - half, a - 73 - 2 * np.cos(y / 16)), 3 - a) * .92
    fold = 6.5 * np.exp(-((y - 4 * np.sin(X / 20)) / (3 + a * .12)) ** 2) * np.exp(-a / 40) - 5 * np.exp(-((y - 11 - .10 * a) / (2.6 + a * .07)) ** 2) * np.exp(-a / 36) - 5 * np.exp(-((y + 11 + .10 * a) / (2.6 + a * .07)) ** 2) * np.exp(-a / 36); relief(sc, satin, sd, X, Y, soft(15, 9), top + 1, deep=10, H=nd.gaussian_filter(fold, 1.5))
    X, Y = grid((-14, 150, 14, 186), .25); relief(sc, satin, rbox(X, Y, 21, 27, 0, 168, 7) + .7 * np.sin((Y - 168) / 5), X, Y, soft(9, 7), top + 8, deep=10, H=nd.gaussian_filter(1.3 * np.sin(X / 2.8 + (Y - 168) / 13), 1))
    X, Y = grid((-22, -212, 22, -168), .25); relief(sc, satin, disc(X, Y, 16.5, 0, -190), X, Y, soft(14, 7), top - .5, deep=6)
    turned(sc, metal, [(232.5, top - 6), (232.5, top + 1.5), (234.5, top + 3.6), (237.5, top + 3.6), (239.8, top)])
    for a in range(12):
        if a in (0, 6, 1, 11): continue
        baton(sc, a * 30, 188 if a % 3 == 0 else 198, 222, 5.4, metal, top + 1, .62)
    X, Y = grid((108, -28, 176, 8), .25); lx, ly = turn(X - 142, Y + 8, 5); relief(sc, 'cotton', rbox(lx, ly, 50, 9, 0, 0, .8), X, Y, soft(2, 1.4), top - .6, deep=3)
    X, Y = grid((104, -36, 182, 2), .25); lx, ly = turn(X - 142, Y + 19, 5); relief(sc, 'cloth_black', rbox(lx, ly, 64, 15, 0, 0, 1), X, Y, soft(2, 1.6), top - .4, deep=3)
    words(sc, 'SAT 27', 'outfit_600', 20.5, -142, -26, top - .4, ink, 1.4)
    hand(sc, HD, dauphine(108, 17, 26), metal, top + 14); hand(sc, MD, dauphine(168, 13.5, 30), metal, top + 19); seconds(sc, SD, 176, 46, metal, top + 24, 1.4, 6); cap(sc, 6.6, metal, top + 25)


EXPOSURE = dict(hound=.22, chalk=.25, birdseye=.2, herringbone=.12, tweed=.15)
coloured = lambda fn, name: lambda sc, k=0: fn(sc, **{a: b for a, b in LOOKS[name][k].items() if a != 'n'})
DIALS = {n: coloured(fn, n) for n, fn in dict(birdseye=birdseye, herringbone=herringbone, glen=glen, windowpane=windowpane, tweed=tweed, blacktie=blacktie, houndb=houndb, chalk=chalk).items()}
DIALS.update(hound=lambda sc, k=0: hound(sc), chalkb=lambda sc, k=0: chalk(sc, pitch=12, n=9, h=184, stack=True))

if __name__ == '__main__':
    name, out = sys.argv[1:3]; name, _, k = name.partition('.'); sc = Scene(); DIALS[name](sc, int(k or 0)); sc.save(out, back=sc.mats.get('back', '#050506'), exposure=EXPOSURE.get(name, 0.)); print(name, len(sc.items), 'parts,', sum(v.nbytes for v in sc.a.values()) // 2 ** 20, 'MB', flush=True)
