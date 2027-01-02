"""SATURN (the face of the app; from info_giant_prep.py, look 0 is the same): the line of the rings (colour and thickness from the middle to the edge) and the north of the planet with its six-sided storm.   python info_saturn_prep.py <look> <folder> [look]"""
import sys
from info_b6prep import *
from scipy import ndimage as nd
look, out = int(sys.argv[1]), sys.argv[2]; os.makedirs(out, exist_ok=True)
P = [dict(r=('#5f5650', '#bfa488', '#f4e8d4', '#94755f', '#d9d2ca'), p=('#24485e', '#7fa5ac', '#ecdcba', '#d3ae7c', '#b08a62', '#f7ecd4'), cool=(.80, .99, 1.28)),
     dict(r=('#4d5a78', '#a9bcd2', '#f7fafc', '#6b86b4', '#dfe4f0'), p=('#0c1f5c', '#1f55b8', '#a8dcf2', '#2f86d8', '#1746a4', '#f4fcff'), cool=(.92, .86, 1.42)),
     dict(r=('#6a4a58', '#d6a394', '#ffeadd', '#b4707a', '#ecd6d2'), p=('#3a2466', '#8a62a8', '#ffdcc6', '#f09a7c', '#c05a5e', '#fff2e8'), cool=(1.06, .82, 1.24)),
     dict(r=('#5c5f64', '#b2b5b8', '#fbfaf6', '#85888c', '#dcdcda'), p=('#6a2a10', '#b8541c', '#ffdc98', '#f0a040', '#cc6a22', '#fff0c8'), cool=(.86, 1.0, 1.16))][look]
# the rings, 70 .. 240 units from the middle
N = 8192; r = np.linspace(70, 240, N); g = np.random.default_rng(12); st = lambda a, b, x: (lambda q: q * q * (3 - 2 * q))(np.clip((x - a) / (b - a), 0, 1))
def lines(w, seed):
    """fine lines of about w units"""
    s = w * N / 170; f = nd.gaussian_filter1d(np.random.default_rng(seed).standard_normal(N), s * .45); return f / f.std()
fine = .46 * lines(.55, 1) + .34 * lines(1.2, 2) + .26 * lines(3.4, 3); wide = lines(11, 4); c = [rgb(q) for q in P['r']]
win = lambda a, b, s=.35: st(a - s, a + s, r) * (1 - st(b - s, b + s, r))
C, B, A, F = win(74, 97, .5), win(98.5, 148.5), win(193, 206.6), win(216.8, 223); f1 = win(226.2, 227.0, .25); D = win(150.4, 190.2, .5)
C2 = [win(q, q + w, .2) for q, w in ((151.2, .8), (189.4, 1.1))]
a = C * np.clip(.24 + .16 * lines(1.6, 6) + .14 * st(80, 97, r), .04, .75) + B * np.clip(.93 + .05 * fine, .6, 1) + (A + F) * np.clip(.80 + .10 * fine, .4, 1) + .55 * f1 + D * np.clip(.050 + .016 * fine + .006 * wide, .012, .11); a *= 1 - .92 * (win(105.5, 106.3, .15) + win(121.6, 122.2, .15) + win(138.3, 139.6, .2) + win(200.6, 201.1, .15))
v = np.clip(.60 + .20 * fine + .08 * wide, .10, 1.) * (1 - .42 * win(98, 109, 3) ) + .16 * win(124, 145, 5) - .10 * D; t = np.clip(.5 + .20 * wide + .12 * fine, 0, 1)[:, None]
col = c[1] * (1 - t) + c[3] * t; k = np.clip((v - .55) / .45, 0, 1)[:, None]; col = col * (1 - k) + c[2] * k; k = np.clip((.5 - v) / .4, 0, 1)[:, None]; col = col * (1 - k) + c[0] * .75 * k; k = (C + A * .55 + F * .55)[:, None]; col = col * (1 - .4 * k) + c[4] * (.55 + .5 * v[:, None]) * .4 * k
cool = (.80 * win(150, 190.6, .6) + .55 * C + .35 * win(119, 131, 4) * (.5 + .5 * np.sin(r * 1.1)))[:, None] ; g_ = col.mean(1, keepdims=True); col = col * (1 - cool) + g_ * np.array([P['cool']]) * cool
Image.fromarray((np.clip(np.tile(np.column_stack([col, a])[None], (4, 1, 1)), 0, 1) * 255 + .5).astype(np.uint8), 'RGBA').save(os.path.join(out, 'ring.png'))
# the planet from above its pole
n = 1400; y, x = np.mgrid[0:n, 0:n].astype(np.float32); x, y = (x - n / 2 + .5) / (n / 2) * 1.02, (n / 2 - y - .5) / (n / 2) * 1.02; q = np.hypot(x, y); th = np.arctan2(x, y)
def pol(beta, sq, seed):
    """noise that is stretched along the wind"""
    z = cloudy(1024, beta, seed); return nd.map_coordinates(z, [(q * 1024 * .9) % 1024, ((th / (2 * np.pi) + .5) * 1024 * 1) % 1024], order=1, mode='grid-wrap') if sq else z
def wind(seed, rows, colsn, beta=1.6):
    z = cloudy(1024, beta, seed); z = nd.zoom(z[:rows, :colsn], (1024 / rows, 1024 / colsn), order=3)[:1024, :1024]; w = np.linspace(0, 1, 128)[None]; z[:, -128:] = z[:, -128:] * (1 - w) + z[:, :1] * w; return nd.map_coordinates(z, [np.clip(q * 990, 0, 1023), (th / (2 * np.pi) + .5) * 1023], order=1)
w1, w2, w3 = wind(1, 80, 60), wind(2, 200, 90, 1.3), wind(3, 420, 120, 1.0); hexq = q * (1 + .062 * np.cos(6 * th) * np.exp(-((q - .33) / .20) ** 2)); s = hexq + .006 * w1 + .004 * w2 * st(.05, .5, q) + .0015 * w3
K = [(0, 0), (.045, 0), (.06, 1), (.10, .4), (.17, 1.2), (.24, .7), (.315, 1.5), (.335, 2.6), (.37, 3.2), (.42, 2.2), (.47, 2.0), (.52, 3.1), (.58, 3.9), (.63, 2.3), (.70, 2.0), (.76, 3.3), (.81, 2.6), (.87, 3.6), (.92, 2.8), (.97, 2.3), (1.1, 3)]; m = np.interp(s, *zip(*K)) + .14 * w2 + .12 * w3; pc = np.array([rgb(z) for z in P['p']]); i = np.clip(m, 0, 4.999); j = i.astype(int); f = (i - j)[..., None]; im = pc[j] * (1 - f) + pc[np.minimum(j + 1, 5)] * f; im *= (1 + .05 * w2 + .05 * w3)[..., None]
for a0, r0, sz in ((40, .455, .020), (130, .60, .016), (205, .505, .013), (262, .455, .015), (318, .62, .022), (350, .77, .014)):
    dx, dy = x - r0 * np.sin(np.radians(a0)), y - r0 * np.cos(np.radians(a0)); u, vv = dx * np.cos(np.radians(a0)) - dy * np.sin(np.radians(a0)), dx * np.sin(np.radians(a0)) + dy * np.cos(np.radians(a0)); d = np.hypot(u / 1.7, vv) / sz; im = mixin(im, np.exp(-d ** 4), pc[5], .7); im = mixin(im, np.exp(-((d - 1.25) / .25) ** 2), pc[4], .35)
save(im, out, 'planet.png')
if len(sys.argv) > 3:
    n = 900; y, x = np.mgrid[0:n, 0:n] / n * 480 - 240; R = np.hypot(x, y); u = np.clip((R - 70) / 170 * N, 0, N - 1).astype(int); q = np.where((R > 70)[..., None], col[u] * a[u][..., None], 0); p = nd.zoom(im, (124 / 480 * n / 1400,) * 2 + (1,), order=1); o = (n - len(p)) // 2; mm = np.hypot(*np.mgrid[-1:1:len(p) * 1j, -1:1:len(p) * 1j]) < .98; q[o:o + len(p), o:o + len(p)][mm] = p[mm]; save(q, out, 'try-giant.png')
