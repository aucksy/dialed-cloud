"""shapes.py <out>: the meshes of the 3D figures, made with numpy (Blender only draws them). puff0..9 = inflated, rope0..9 = tied from rope."""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage as nd
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve

out = sys.argv[1]; os.makedirs(out, exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__))


# ---------- inflated: a fat flat figure is the edge of a balloon; the skin rises like a film under pressure (Poisson) ----------
def puff(d, n=400, fat=21):
    S, f = 3, ImageFont.truetype(os.path.join(HERE, 'outfit_600.ttf'), int(n * .98 * 3))
    im = Image.new('L', (n * S, n * S), 0); g = ImageDraw.Draw(im)
    b = g.textbbox((0, 0), d, font=f); g.text(((n * S - b[2] - b[0]) / 2, (n * S - b[3] - b[1]) / 2), d, font=f, fill=255)
    a = np.asarray(im) > 127
    a = nd.distance_transform_edt(~a) < fat * S                                   # fatter, with round corners
    a = nd.gaussian_filter(a.astype(float), 8 * S) > .5                            # soft corners everywhere
    far = nd.gaussian_filter(np.where(a, nd.distance_transform_edt(a) - .5, .5 - nd.distance_transform_edt(~a)), 2.0) / S
    sd = far.reshape(n, S, n, S).mean((1, 3)); m = sd > 0                          # how far inside the edge, in small steps
    idx = -np.ones(m.shape, int); k = m.sum(); idx[m] = np.arange(k); ys, xs = np.nonzero(m)
    R, C, V = [np.arange(k)], [np.arange(k)], [np.full(k, 4.)]
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        j = idx[ys + dy, xs + dx]; q = j >= 0; R.append(np.arange(k)[q]); C.append(j[q]); V.append(np.full(q.sum(), -1.))
    u = spsolve(coo_matrix((np.concatenate(V), (np.concatenate(R), np.concatenate(C))), (k, k)).tocsc(), np.ones(k))
    h = np.zeros(m.shape); u = np.maximum(u, 0) / u.max(); h[m] = u ** .60 * n * .135
    # small soft folds that run from the seam to the middle
    gy, gx = np.gradient(nd.gaussian_filter(sd, 3)); rng = np.random.default_rng(int(d) + 5)
    noise = nd.gaussian_filter(rng.standard_normal(m.shape), 5.0); D = np.maximum(sd, 0); along = nd.map_coordinates(noise, [ys * 1. - gy[ys, xs] * D[ys, xs], xs - gx[ys, xs] * D[ys, xs]], order=1, mode='nearest')
    w = np.zeros(m.shape); w[m] = along / (noise.std() + 1e-9); w = nd.gaussian_filter(w, 1.5)
    h = h + np.where(m, w * .75 * np.exp(-((D - 13) / 9) ** 2), 0); h = np.where(m, nd.gaussian_filter(h, .8), 0)
    s = 2.0 / n; verts, faces = [], []; P = -np.ones(m.shape, int); grow = nd.binary_dilation(m, np.ones((3, 3)))
    for y, x in zip(*np.nonzero(grow)):
        P[y, x] = len(verts); fx, fy = x, y
        if not m[y, x]:                                                            # the outside row stands exactly on the edge line
            fx, fy = x - gx[y, x] * sd[y, x], y - gy[y, x] * sd[y, x]
        verts.append(((fx - n / 2) * s, (n / 2 - fy) * s, h[y, x] * s + .05))
    for y in range(n - 1):
        for x in range(n - 1):
            if grow[y, x] and grow[y, x + 1] and grow[y + 1, x] and grow[y + 1, x + 1] and (m[y, x] or m[y, x + 1] or m[y + 1, x] or m[y + 1, x + 1]):
                faces.append((P[y + 1, x], P[y + 1, x + 1], P[y, x + 1], P[y, x]))
    np.savez_compressed(f'{out}/puff{d}.npz', v=np.array(verts, 'f4'), f=np.array(faces, 'i4'), wide=(np.nonzero(m.any(0))[0].max() - np.nonzero(m.any(0))[0].min()) * s)
    print('puff', d, len(verts), 'top', round(h.max() * s, 3))


# ---------- rope: the middle line of each figure, then strands of yarns that wind round it ----------
arc = lambda cx, cy, rx, ry, a, b, n=60: [(cx + rx * math.cos(math.radians(a + (b - a) * i / n)), cy + ry * math.sin(math.radians(a + (b - a) * i / n))) for i in range(n + 1)]
LINES = {
    '0': arc(0, 0, .43, .74, 100, 460), '1': [(-.36, .34)] + arc(-.09, .57, .17, .17, 135, 0, 24) + [(.08, -.78)],
    '2': arc(0, .33, .42, .41, 170, -28) + [(-.44, -.74), (.48, -.74)], '3': arc(-.02, .44, .40, .31, 150, -92, 50) + arc(-.05, .0, .13, .13, 90, 270, 24) + arc(-.02, -.45, .45, .32, 92, -150, 50),
    '4': [(.20, -.78), (.20, .74), (-.46, -.30), (.50, -.30)], '5': [(.40, .72), (-.30, .72), (-.36, .10)] + arc(-.02, -.28, .45, .46, 128, -145, 60),
    '6': [(.26, .76), (.06, .50)] + arc(0, -.30, .43, .44, 150, 505, 90), '7': [(-.44, .72), (.44, .72), (-.14, -.78)],
    '8': [(.40 * math.sin(2 * t) * (1.12 if math.cos(t) < 0 else .98), .74 * math.cos(t)) for t in np.linspace(.0, 2 * math.pi, 120)],
    '9': [(-.26, -.76), (-.06, -.50)] + arc(0, .30, .43, .44, 330, 685, 90)}


def rope(d, r=.125):
    p = np.array(LINES[d], float); closed = d in '08'
    seg = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; n = 900; t = np.linspace(0, seg[-1], n)
    q = np.c_[np.interp(t, seg, p[:, 0]), np.interp(t, seg, p[:, 1])]
    sm = 26 / (seg[-1] / 3.4)                                                      # a rope has no sharp corner
    if d == '3': sm *= .55
    q = nd.gaussian_filter1d(q[:-1] if closed else q, sm, axis=0, mode='wrap' if closed else 'nearest'); q = np.r_[q, q[:1]] if closed else q
    ds = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; L = ds[-1]; t = np.linspace(0, L, n); q = np.c_[np.interp(t, ds, q[:, 0]), np.interp(t, ds, q[:, 1])]
    # where the rope crosses itself the later part goes over the first
    z = np.zeros(n); far = np.hypot(q[:, None, 0] - q[None, :, 0], q[:, None, 1] - q[None, :, 1]); gap = np.abs(t[:, None] - t[None, :]); gap = np.minimum(gap, L - gap) if closed else gap
    for i, j in zip(*np.nonzero((far < .02) & (gap > .5))):
        if i > j: z = np.maximum(z, 2.0 * r * np.exp(-((t - t[i]) / .20) ** 2))
    if not closed:                                                                 # both ends dive into the plate
        for e in (t, L - t): z -= .55 * np.clip(1 - e / .16, 0, 1) ** 1.6
    P = np.c_[q, z + r]; T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]
    A = np.cross(np.array([0, 0, 1.]), T); A /= np.linalg.norm(A, axis=1)[:, None]; B = np.cross(T, A)
    turns = round(L / .46); V, F, K = [], [], []; base = 0; R1, R2 = r * .52, r * .47
    for s in range(3):
        a = 2 * math.pi * (s / 3 + turns * t / L); c = P + R1 * (np.cos(a)[:, None] * A + np.sin(a)[:, None] * B)
        for y in range(9):
            b = 2 * math.pi * (y / 9) - 2 * math.pi * round(turns * 1.9) * t / L + a * 0
            yr = R2 * .36; e = c + (R2 - yr * .8) * (np.cos(b)[:, None] * A + np.sin(b)[:, None] * B); m = 7
            for k in range(m):
                w = 2 * math.pi * k / m; V.append(e + yr * (math.cos(w) * A + math.sin(w) * B))
            i = np.arange(n - 1)
            for k in range(m): F.append(np.c_[base + k * n + i, base + k * n + i + 1, base + (k + 1) % m * n + i + 1, base + (k + 1) % m * n + i]); K.append(np.full(n - 1, 1 if (s == 0 and y in (0, 1, 2, 3, 4)) else 0))
            base += m * n
    ends = [] if closed else [P[int(n * .045 / L * 1)], P[-1 - int(n * .045 / L)]]
    np.savez_compressed(f'{out}/rope{d}.npz', v=np.concatenate(V).astype('f4'), f=np.concatenate(F).astype('i4'), k=np.concatenate(K).astype('i4'), ends=np.array(ends, 'f4'), wide=q[:, 0].max() - q[:, 0].min() + 2 * r)
    print('rope', d, len(np.concatenate(V)), 'long', round(L, 2))


for d in sys.argv[3]: (puff if sys.argv[2] == 'puff' else rope)(d)
