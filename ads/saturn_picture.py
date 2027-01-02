"""ads.saturn_picture: the picture on the office screen: Saturn between stars, painted by code.   python ads/saturn_picture.py maps/saturn.jpg      It covers -14 .. 14 of the screen plane (x right, y up)."""
import math, os, sys
import cv2
import numpy as np
N = int(os.environ.get("SIZE", 3584)); r = np.random.default_rng(12); g = np.linspace(-14, 14, N, np.float32); X, Y = np.meshgrid(g, -g); S = N / 28
def noise(seed, a, o=6, sx=1., sy=1.):
    q = np.random.default_rng(seed); y = 0
    for k in range(o): n = max(2, int(a * 2 ** k)); y = y + cv2.resize(q.normal(size=(max(2, int(n * sy)), max(2, int(n * sx)))).astype(np.float32), (N, N), interpolation=cv2.INTER_CUBIC) * .55 ** k
    return y / y.std()
step = lambda a, b, x: (lambda u: u * u * (3 - 2 * u))(np.clip((x - a) / (b - a), 0, 1))
# the sky: deep blue, a band of warm dust from low left to high right
n1, n2 = noise(1, 5), noise(2, 4); band = np.exp(-((Y - .55 * X - 1.0 + .9 * n1) / 4.2) ** 2); img = np.stack([.010 + .030 * band + .018 * np.clip(n2, 0, 3) * band, .013 + .024 * band + .006 * np.clip(n1, 0, 3) * band, .036 + .060 * band + .014 * np.clip(-n2, 0, 3) * band], 2).astype(np.float32)
st = np.zeros((N, N, 3), np.float32)
for cnt, lo, hi, sg in ((7000, .10, .5, .75), (900, .6, 1.5, 1.1), (130, 2., 6., 1.9)):
    a = np.zeros((N, N, 3), np.float32); i, j = r.integers(4, N - 4, (2, cnt)); warm = r.uniform(-1, 1, cnt); b = r.uniform(lo, hi, cnt) * 2 * math.pi * sg * sg * .5; a[i, j] = np.stack([b * (1 + .22 * warm), b, b * (1 - .25 * warm)], 1); st += cv2.GaussianBlur(a, (0, 0), sg)
st += .10 * cv2.GaussianBlur(st, (0, 0), 9); img = img * .50 + st
# Saturn
CX, CY, R, TILT, SQ = -2.7, -.55, 2.9, math.radians(24), .27; c, s = math.cos(TILT), math.sin(TILT); x, y = (X - CX) * c + (Y - CY) * s, -(X - CX) * s + (Y - CY) * c; e = np.hypot(x, y / SQ) / R; d = np.hypot(x, y / .93) / R
L = np.array([-.62, .52, .59]); L /= np.linalg.norm(L); z = np.sqrt(np.clip(1 - d * d, 0, 1)); nx, ny = x / R, y / .93 / R; lx, ly = L[0] * c + L[1] * s, -L[0] * s + L[1] * c; lit = np.clip(nx * lx + ny * ly + z * L[2], 0, 1) ** .8
lat = ny * math.cos(.27) + z * .26; q = np.random.default_rng(4); k = np.linspace(-1.3, 1.3, 260); v = np.convolve(q.normal(size=300), np.hanning(18), 'same')[20:280]; v = v / np.abs(v).max(); b = np.interp(lat + .006 * noise(7, 8, 4, 1, 3), k, v)[..., None]
col = np.array([.86, .68, .44]) * (1 + .20 * b) + np.array([.02, .0, -.05]) * b; body = col * (lit[..., None] * 1.12 + .012); rim = np.clip((1 - z) ** 3 * lit, 0, 1)[..., None]; body = body + rim * np.array([.25, .2, .14])
# the rings: many thin lines, the dark gap, and the planet's shade on them
rr = np.linspace(1.15, 2.45, 1400); q = np.random.default_rng(9); f = np.convolve(q.normal(size=1500), np.hanning(9), 'same')[50:1450]; f2 = np.convolve(q.normal(size=1500), np.hanning(60), 'same')[50:1450]; f, f2 = f / np.abs(f).max(), f2 / np.abs(f2).max(); dens = .78 + .22 * f + .16 * f2; dens *= step(1.22, 1.34, rr) * (1 - step(2.27, 2.30, rr)); dens = np.where(rr < 1.52, dens * .42, dens); dens *= 1 - .93 * step(1.945, 1.96, rr) * (1 - step(2.02, 2.035, rr)); dens *= np.where(rr > 2.02, .80, 1); al = np.interp(e, rr, np.clip(dens, 0, 1), 0, 0)[..., None]
shade = np.hypot((x - .9 * R * (-lx) * (.6)) * 1., (y / SQ - R * 1.15) * .62) / R; dark = 1 - .93 * (1 - step(.86, 1.02, shade)); ring = np.array([.93, .80, .62]) * (.55 + .45 * al) * dark[..., None]
ball = (1 - step(1 - .6 / (R * S), 1 + .6 / (R * S), d))[..., None]; front = (y < 0)[..., None]; cast = 1 - .62 * np.interp(np.hypot(x, (y - .26 * R) / SQ) / R, rr, np.clip(dens, 0, 1), 0, 0)[..., None] * (y < .10 * R)[..., None]
back = img * (1 - al * .97) + ring * al; out = back * (1 - ball) + body * cast * ball; out = np.where(front & (ball > 0), out * (1 - al * .97) + ring * al, out); out = out + .05 * cv2.GaussianBlur(np.clip(out, 0, 2).astype(np.float32), (0, 0), 40)
u = np.clip(out, 0, 1); u = np.where(u < .0031308, 12.92 * u, 1.055 * u ** (1 / 2.4) - .055); u = u + r.normal(0, .004, u.shape); cv2.imwrite(sys.argv[1], (np.clip(u, 0, 1)[..., ::-1] * 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 93])
