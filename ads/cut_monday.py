"""ads.cut_monday: the moving duck behind the glass of the still watch + the messages that fall (soft plastic, with light and shadow) + the words + the last card."""
import json, math, os
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
import cv2
import numpy as np
import shots
import monday as K, words as T
from cut_story import pipe, jpg
from cut_pop import write, back, out, go, INK, WHITE
from cut_tick import tone, untone, points, GLASS
from dials import bare, lin, srgb
from shots import ease

W, H, FPS = 1080, 1920, 30
N = int(K.END * FPS)
J = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'monday.json')))
LAND = sorted([(t, int(k.split('#')[1])) for k, t in J["land"].items()])
rgb = lambda h: np.float32([int(h[i:i + 2], 16) for i in (1, 3, 5)])


# ---------- the wall and the watch ----------
def tilt(t):
    """The hand rocks slowly: the duck swims to the low side. After the wink a bit wider, like on holiday."""
    return 13 * math.sin(2 * math.pi * t / 4.8) * (1 + .5 * ease(0, 1, (t - 12) / 2))


@lru_cache(None)
def plate(src):
    st = K.state(0); w, h = K.SIZE['monday']; p = os.path.join(src, 'monday-0000.png')
    im = np.full((h, w, 3), rgb(st['set']), np.float32) if not os.path.exists(p) else cv2.cvtColor(cv2.imread(p), cv2.COLOR_BGR2RGB).astype(np.float32)
    if im.shape[1] != w: im = cv2.resize(im, (w, h), interpolation=cv2.INTER_CUBIC)
    q = points(st, w, h); x0, y0 = np.floor(q.min(0)).astype(int) - 8; x1, y1 = np.ceil(q.max(0)).astype(int) + 8; s = int(min(1500, 1.12 * (q[1][0] - q[0][0]))); e = s / 2
    M = cv2.getPerspectiveTransform(np.float32([(0, 0), (s, 0), (s, s), (0, s)]) - .5, q - np.float32([x0, y0]) - .5); yy, xx = np.ogrid[:s, :s]
    return im, (x0, y0, x1, y1), untone(lin(im[y0:y1, x0:x1] / 255)), M, s, np.clip(e * .997 - np.hypot(xx - e + .5, yy - e + .5) + .5, 0, 1).astype(np.float32)


def scene(src, t):
    im, (x0, y0, x1, y1), base, M, s, m = plate(src)
    d = bare(K.FACE, K.tm(K.CLOCK + t), round(tilt(t), 2), s, tuple(sorted(K.CONF.items())), '2026-06-15', False); d = cv2.warpPerspective(np.dstack([d * m[..., None], m]), M, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR)
    im = im.copy(); im[y0:y1, x0:x1] = 255 * srgb(np.clip(tone(base + GLASS * d[..., :3]), 0, 1)); return im


# ---------- one message: soft plastic ----------
@lru_cache(None)
def pill(k, q=2):
    """The message k lying straight: colour with its words, and how its surface leans. q = finer than the scene."""
    _, txt, col, sign, _ = K.M[k]; h = K.HGT * q; w = int(round(K.width(txt) * q)); pad = 6 * q; a = np.zeros((h + 2 * pad, w + 2 * pad, 3), np.float32) + np.float32([253, 250, 245])
    yy, xx = np.mgrid[:a.shape[0], :a.shape[1]].astype(np.float32); r = h / 2; cx = np.clip(xx, pad + r, pad + w - r); dx, dy = xx - cx, yy - (pad + r); dist = np.hypot(dx, dy) + 1e-6
    bev = .52 * r; u = np.clip((dist - (r - bev)) / bev, 0, 1); lean = .95 * u ** 1.7; nx, ny = dx / dist * lean, dy / dist * lean
    def disc(c, rad, colour):          # a small coloured button with its sign
        v = np.clip(rad - np.hypot(xx - c, yy - (pad + r)) + .5, 0, 1)[..., None]; a[:] = a * (1 - v) + colour * v
    c = pad + r; disc(c, r * .70, rgb(col)); size = K.SIZE_T * q; T.line(a, sign, c, pad + r + size * .33, 'strong', round(size * .98), color=(255, 255, 255), align='c')
    T.line(a, txt, pad + h * 1.0, pad + r + size * .335, 'strong', size, -.012, color=INK, align='l')
    return a, np.dstack([nx, ny]).astype(np.float32), w, h, pad


LIGHT = np.float32([-.42, -.62, .66]); LIGHT /= np.linalg.norm(LIGHT); HALF = LIGHT + np.float32([0, 0, 1]); HALF /= np.linalg.norm(HALF)


def lay(k, x, y, ang, z, dots=None):
    """Message k at a place of the film picture (x, y, turned by ang, z times as large as in the scene) -> its box, colour, cover."""
    a, n, w, h, pad = pill(k); q = 2; s = z / q; ca, sa = math.cos(ang), math.sin(ang); rx = (abs(ca) * a.shape[1] + abs(sa) * a.shape[0]) * s / 2 + 3; ry = (abs(sa) * a.shape[1] + abs(ca) * a.shape[0]) * s / 2 + 3
    X0, Y0, X1, Y1 = max(0, int(x - rx)), max(0, int(y - ry)), min(W, int(x + rx) + 1), min(H, int(y + ry) + 1)
    if X1 - X0 < 2 or Y1 - Y0 < 2: return None
    if dots is not None:
        a = a.copy(); R = K.HGT * q / 2
        for i in range(3): cv2.circle(a, (int(pad + w - R * .82 - (2 - i) * 12 * q), int(pad + R + 9 * q - 9 * q * max(0, math.sin(dots * 9 - i * 1.0)))), int(3.6 * q), tuple(float(v) for v in INK), -1, cv2.LINE_AA)
    M = np.float32([[ca * s, -sa * s, x - X0 - s * (ca * a.shape[1] / 2 - sa * a.shape[0] / 2)], [sa * s, ca * s, y - Y0 - s * (sa * a.shape[1] / 2 + ca * a.shape[0] / 2)]]); sz = (X1 - X0, Y1 - Y0)
    fl = cv2.INTER_AREA if s < .6 else cv2.INTER_LINEAR; c = cv2.warpAffine(a, M, sz, flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); g = cv2.warpAffine(n, M, sz, flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    nx, ny = g[..., 0] * ca - g[..., 1] * sa, g[..., 0] * sa + g[..., 1] * ca; nz = np.sqrt(np.clip(1 - nx * nx - ny * ny, .02, 1)); dif = nx * LIGHT[0] + ny * LIGHT[1] + nz * LIGHT[2]; spec = np.clip(nx * HALF[0] + ny * HALF[1] + nz * HALF[2], 0, 1) ** 70
    yy, xx = np.mgrid[Y0:Y1, X0:X1].astype(np.float32); ux, uy = (xx - x) * ca + (yy - y) * sa, -(xx - x) * sa + (yy - y) * ca; R = h / 2 * s; L = w / 2 * s - R; d = np.hypot(ux - np.clip(ux, -L, L), uy); cover = np.clip(R - d + .5, 0, 1)
    warm = np.float32([1.0, .985, .955]); cool = np.float32([.80, .93, .95]); f = np.clip(dif, 0, 1)[..., None]; c = c * (.44 * cool + .93 * f * warm); c = 255 * (1 - np.exp(-np.clip(c, 0, None) / 255 * .85)) / (1 - math.exp(-.85)); c = c + (190 * spec * (1 - nz) ** .5)[..., None]
    return (X0, Y0, X1, Y1), np.clip(c, 0, 255), cover


def capsule(m, x, y, ang, w, h, z, dx, dy, grow=0):
    """The same form as a shadow in a small picture (a quarter)."""
    s = z / 4; r = h / 2 * s + grow; l = (w / 2 - h / 2) * s; X, Y = (x + dx) / 4, (y + dy) / 4; c, q = math.cos(ang), math.sin(ang)
    cv2.line(m, (int((X - l * c) * 16), int((Y - l * q) * 16)), (int((X + l * c) * 16), int((Y + l * q) * 16)), 1.0, max(1, int(2 * r)), cv2.LINE_AA, 4)


# ---------- the camera ----------
def bump(t): return sum(math.exp(-(t - a) * 13) * math.sin((t - a) * 34) * (1.0 if k != 23 else 1.7) for a, k in LAND if 0 <= t - a < .5)


def camera(t):
    """How near, where the watch stands in the picture, how it leans."""
    A = ((0, 1.42, 1130), (1.5, 1.42, 1130), (6.6, 1.0, 1106), (10.8, 1.0, 1106), (11.5, 1.30, 1180), (14.6, 1.34, 1180), (15.4, 1.52, 1190), (17.5, 1.55, 1190), (18.4, 1.36, 1230), (K.END, 1.40, 1230)); i = max(j for j in range(len(A)) if A[j][0] <= t + 1e-9); a, b = A[i], A[min(i + 1, len(A) - 1)]
    u = ease(0, 1, (t - a[0]) / max(1e-6, b[0] - a[0])); z = a[1] * (b[1] / a[1]) ** u; calm = 1 if t < K.WINK else ease(0, 1, (t - 11.6) / 1.5)
    kick = 0 if t < K.WINK else .07 * math.exp(-(t - K.WINK) * 7) * math.sin((t - K.WINK) * 26)
    return max(1.0, z + kick), a[2] + (b[2] - a[2]) * u + 7 * bump(t), math.radians(.055 * tilt(t) * calm)


def top(t): return int(round(min(H - W, max(0, camera(t)[1] - (615 if t < 12 else 640)))))          # where the square picture begins


def monday(im, t, y, z):
    """It is there from the first picture. The first message knocks it away."""
    def mv(i, n, u): e = max(0, (u - LAND[0][0]) / .22); q = min(1, e); return 1 - .25 * q, (i - 3) * 60 * q, 190 * q * q - 60 * q, 1 - q ** 2, (i % 3 - 1) * 28 * q
    write(im, 'Monday.', 540, y, z, INK, mv, t)


def look(f, src, form='tall'):
    t = f / FPS; z, cy, roll = camera(t); s = scene(src, t); k = z / 1.5; c, q = math.cos(roll) * k, math.sin(roll) * k; X, Y = K.CX * 1.5, K.CY * 1.5
    im = cv2.warpAffine(s, np.float32([[c, -q, 540 - c * X + q * Y], [q, c, cy - q * X - c * Y]]), (W, H), flags=cv2.INTER_AREA if k < .8 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    put = lambda x, y: (540 + (x - K.CX) * z * math.cos(roll) - (y - K.CY) * z * math.sin(roll), cy + (x - K.CX) * z * math.sin(roll) + (y - K.CY) * z * math.cos(roll))
    if t < 2.05: monday(im, t, 440 if form == 'tall' else top(t) + 150, 205 if form == 'tall' else 170)          # behind the messages
    if f >= len(J['rows']): return im
    row, old = J['rows'][f], J['rows'][max(0, f - 1)]; far = np.zeros((H // 4, W // 4), np.float32); P = []
    for key, (x, y, a, v) in row.items():
        n = int(key); w = K.width(K.M[n][1]); xo, yo, ao, _ = old.get(key, (x, y - v / FPS, a, v)); X, Y = put(x, y)
        P.append((n, x, y, a, xo, yo, ao, w)); capsule(far, X, Y, a + roll, w, K.HGT, z, 46 * z, 62 * z)
    far = cv2.resize(cv2.GaussianBlur(far, (0, 0), 7 * z), (W, H)); im *= 1 - .30 * np.clip(far, 0, 1)[..., None] * np.float32([1, .93, .90])
    for n, x, y, a, xo, yo, ao, w in P:
        X, Y = put(x, y); near = np.zeros((H // 4, W // 4), np.float32); capsule(near, X, Y, a + roll, w, K.HGT, z, 8 * z, 13 * z)
        bx = [max(0, int((X - w * z * .6 - 60) / 4)), min(W // 4, int((X + w * z * .6 + 60) / 4)), max(0, int((Y - w * z * .6 - 60) / 4)), min(H // 4, int((Y + w * z * .6 + 60) / 4))]
        if bx[1] - bx[0] > 2 and bx[3] - bx[2] > 2:
            g = cv2.resize(cv2.GaussianBlur(near[bx[2]:bx[3], bx[0]:bx[1]], (0, 0), 2.6 * z), ((bx[1] - bx[0]) * 4, (bx[3] - bx[2]) * 4)); im[bx[2] * 4:bx[3] * 4, bx[0] * 4:bx[1] * 4] *= 1 - .34 * np.clip(g, 0, 1)[..., None]
        way = math.hypot(x - xo, y - yo) * z * .5 + abs(a - ao) * w * z * .25; many = int(min(29, max(1, way / 2.6))); acc = None
        for u in (np.linspace(0, .5, many) if many > 1 else (0,)):             # half of the time between two pictures: what is fast is soft
            x_, y_, a_ = x - (x - xo) * u, y - (y - yo) * u, a - (a - ao) * u; r = lay(n, *put(x_, y_), a_ + roll, z, t if n == 23 else None)
            if r is None: continue
            (x0, y0, x1, y1), col, cov = r
            if many == 1: im[y0:y1, x0:x1] = im[y0:y1, x0:x1] * (1 - cov[..., None]) + col * cov[..., None]; continue
            if acc is None: acc = np.zeros((H, W, 4), np.float32); box = [W, H, 0, 0]
            acc[y0:y1, x0:x1, :3] += col * cov[..., None] / many; acc[y0:y1, x0:x1, 3] += cov / many; box = [min(box[0], x0), min(box[1], y0), max(box[2], x1), max(box[3], y1)]
        if acc is not None: x0, y0, x1, y1 = box; g = acc[y0:y1, x0:x1]; im[y0:y1, x0:x1] = im[y0:y1, x0:x1] * (1 - g[..., 3:]) + g[..., :3]
    return im


# ---------- the words ----------
def words(im, f, form):
    t, sq = f / FPS, form == 'square'
    def up(a, L): 
        def mv(i, n, u):
            v = (u - .014 * i) / .26; e = go(L - u, .16); return (.8 + .2 * back(v, 2.4)) * (1 - .15 * e), 0, 34 * (1 - out(v)) - 26 * e, out(v * 2) * (1 - e), 0
        return mv
    y1 = 150 if sq else 440
    if K.SAY1 - .05 <= t < K.SAY2: [write(im, s, 540, y1 - (62 if sq else 66) + j * (112 if sq else 146), 118 if sq else 150, INK, up(0, 2.55 - .12 * j), t - K.SAY1 - .12 * j) for j, s in enumerate(('The duck', 'does not care.'))]
    if K.SAY2 - .05 <= t < K.NAME: write(im, 'Be the duck.', 540, y1 + (0 if sq else 10), 150 if sq else 184, INK, up(0, 2.85), t - K.SAY2)
    if t >= K.NAME:
        a = K.NAME; k = .74 if sq else 1; y = 112 if sq else 350; q = lambda d: ease(0, 1, (t - a - d) / .5)
        def mv(i, n, u): v = (u - .05 * i) / .4; return 1, 0, 40 * (1 - out(v)), out(v * 2), 0
        write(im, 'DIALED', 540, y, 128 * k, INK, mv, t - a, k='mark', track=.20)
        for s, d, e, font, dl in (('Living watch faces', 74, 40, 'strong', .3), ('For watches with Wear OS 6 or later.', 138, 30, 'text', .45), ('Free to start, with in-app purchases.', 180, 30, 'text', .55)): T.line(im, s, 540, y + d * k, font, round(e * (.86 if sq else 1)), color=INK, align='c', alpha=q(dl))


def both(a):
    f, src = a; t = f / FPS; im = T.bloom(look(f, src), .05, W); y0 = top(t)
    sq = (im if t >= 2.05 else T.bloom(look(f, src, 'square'), .05, W))[y0:y0 + W].copy(); words(im, f, 'tall'); words(sq, f, 'square'); return [np.clip(T.grain(x, f, .9) + .5, 0, 255).astype(np.uint8) for x in (im, sq)]


def film(src, mus, dst, only=None):
    n = int(os.environ.get('CORES') or os.cpu_count()); tiles = []; small = lambda a, k: cv2.resize(a, (W // k, H // k), interpolation=cv2.INTER_AREA)
    only = only or [int(x) for x in os.environ.get('LOOK', '').split(',') if x]
    if only:
        with ProcessPoolExecutor(n) as ex:
            for f, (a, b) in zip(only, ex.map(both, [(f, src) for f in only])): jpg(os.path.join(dst, f'monday-test-{f:04d}.jpg'), a); jpg(os.path.join(dst, f'monday-test-{f:04d}-square.jpg'), b); tiles.append(small(a, 4))
        tiles += [np.zeros_like(tiles[0])] * (-len(tiles) % 8); return jpg(os.path.join(dst, 'monday-sheet.jpg'), np.vstack([np.hstack(tiles[k:k + 8]) for k in range(0, len(tiles), 8)]), 90)
    A, B = pipe(os.path.join(dst, 'dialed-monday.mp4'), W, H, 'none', N / FPS), pipe(os.path.join(dst, 'monday-square.mp4'), W, W, 'none', N / FPS)
    with ProcessPoolExecutor(n) as ex:
        for f, (a, b) in enumerate(ex.map(both, [(f, src) for f in range(N)], chunksize=6)):
            A.stdin.write(a.tobytes()); B.stdin.write(b.tobytes())
            if f == 315: jpg(os.path.join(dst, 'monday-cover.jpg'), a, 96)
            if len(tiles) < 40 and f == round((len(tiles) + .5) * N / 40): tiles.append(small(a, 6))
    for p in (A, B): p.stdin.close(); assert p.wait() == 0
    jpg(os.path.join(dst, 'monday-sheet.jpg'), np.vstack([np.hstack(tiles[k:k + 10]) for k in range(0, 40, 10)]), 92); print('monday', N, 'frames')


if __name__ == '__main__':
    import sys
    film(*sys.argv[1:4])
