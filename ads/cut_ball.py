"""ads.cut_ball: the film of ads/ball.py. Out: dialed-ball.mp4 (1080 x 1920), ball-square.mp4, ball-wide.mp4, covers and a sheet. The film function, the parts and LOOK are those of cut_closer.py."""
import cmath, faulthandler, math, os, sys
from functools import lru_cache
import cv2
import numpy as np
import shots
import ball as K, words as T, cut_closer as C
from cut_pop import ink
from dials import lin, srgb
C.K = K; C.N = int(K.END * 30); C.NEARPX = 2400
FPS = 30
# width, height, middle of the watch and size of the dial in the whole room, middle of the words, their base line and size | six rooms: columns, how far apart, middle and scale | near: the middle and the scale
FORM = {'tall': (1080, 1920, 540, 1062, 354, 540, 410, 150, 2, (3.05, 3.60), (540, 960), 177, (540, 900), 1040),
        'square': (1080, 1080, 540, 655, 290, 540, 150, 118, 3, (3.05, 3.60), (540, 540), 114, (540, 540), 860),
        'wide': (1920, 1080, 1250, 540, 398, 392, 490, 116, 3, (3.05, 3.60), (960, 540), 150, (960, 540), 900)}
C.FORM = {k: v[:8] for k, v in FORM.items()}
smooth = C.smooth
NEARER, MIDDLE = [1., 1., 1.02, 1.08, 1.75, 1.25], [.8, .8, .8, .8, .97, .85]      # how near the camera is, and how much the ball stands in the middle
TONE = dict(red=(.62, .012, .015), steel=(.50, .53, .58), gold=(.72, .42, .10))


# ---------- the dial with and without its ball ----------
def dial(k, t, s, hide):
    import look as L
    w = K.W[k]; old = L.Look.do_Group
    if hide: L.Look.do_Group = lambda self, n, m, dst: None if n.get('name') in w['parts'] else old(self, n, m, dst)
    try: return lin(np.asarray(L.look('Lucent-' + w['face'], time=K.tm(K.SEC0 + t), tilt=0, size=s, conf={}, date=w['date']).convert('RGB'), np.float32) / 255)
    finally: L.Look.do_Group = old


@lru_cache(None)
def ball(k):
    """The ball of face k as its own picture (light and how much of it), its size in the dial, and where it was at the moment of the picture."""
    S = 960; t = (K.W[k]['land'] + K.W[k]['leave']) / 2 + .02; a, b = dial(k, t, S, False), dial(k, t, S, True); d = np.abs(srgb(a) - srgb(b)).max(2); y, x = np.mgrid[:S, :S]; p = K.way(k, t)
    if p is None:
        m = d > .5 * np.percentile(d[d > .02], 97); p = complex(np.median(x[m]), np.median(y[m])) / (S / 2) - (1 + 1j)
    X, Y = (p.real + 1) * S / 2, (p.imag + 1) * S / 2; h = np.hypot(x - X, y - Y); ring = [d[(h >= r) & (h < r + 1)].mean() for r in range(60)]
    r = next((i for i in range(4, 60) if ring[i] < .30 * max(ring[:12])), 20); print('ball', K.W[k]['face'], 'at', np.round(p, 3), 'size', round(r / S * 2, 3), flush=True)
    return r / (S / 2), p, t


def place(k, t):
    p = K.way(k, t)
    if p is None: r, p0, t0 = ball(k); p = p0 * cmath.exp(1j * math.radians(6 * (t - t0)))
    return p


def home(k, form):
    cols, (dx, dy) = FORM[form][8:10]; row = k // cols; col = k % cols if row % 2 == 0 else cols - 1 - k % cols; return complex(col * dx, row * dy), col, row


# ---------- where the ball and the camera are ----------
def hops(t):
    """(from, to, how far 0..1) while the ball is in the air"""
    for k in range(K.N - 1):
        a, b = K.W[k]['leave'], K.W[k + 1]['land']
        if a <= t < b: return k, k + 1, (t - a) / (b - a)
    return None


def hidden(k, t):
    w = K.W[k]
    if k == 0: return t < w['land'] or w['leave'] <= t < w['leave'] + 1.2 or (K.WIPE <= t < K.BACK) or t >= K.UP
    return t < w['land'] or w['leave'] <= t < min(w['leave'] + 1.2, K.WIPE)


def view(t, form):
    """middle of the picture in the world, scale, and where that middle stands on the screen; `alone`: only the first room"""
    W, H, cx, cy, s0, *_ = FORM[form]; cols, (dx, dy), M1, s1, M2, s2 = FORM[form][8:]; far = (0j, s0, complex(cx, cy)); full = (complex((cols - 1) * dx / 2, (math.ceil(K.N / cols) - 1) * dy / 2), s1, complex(*M1))
    if t >= K.WIPE: return (0j, s0 * (1 + .012 * (t - K.WIPE) / (K.END - K.WIPE)), far[2]), True
    k = max(i for i in range(K.N) if i == 0 or t >= K.W[i - 1]['leave']); at = lambda i: home(i, form)[0] + MIDDLE[i] * place(i, t); near = lambda i: s2 * NEARER[i]; c, s = at(k), near(k)      # each jump brings us nearer: the last ball is the smallest
    if k and t < K.W[k]['land'] + .25:
        a = K.W[k - 1]['leave'] - .0; u = (t - a) / (K.W[k]['land'] + .25 - a); e = smooth(u); c = at(k - 1) * (1 - e) + c * e; s = (near(k - 1) * (1 - e) + near(k) * e) * (1 - .42 * math.sin(math.pi * u) ** 2)
    m = complex(*M2)
    def mix(p, q, e): z = math.exp(math.log(p[1]) * (1 - e) + math.log(q[1]) * e); g = e if abs(p[1] - q[1]) < 1 else (1 / z - 1 / p[1]) / (1 / q[1] - 1 / p[1]); return p[0] * (1 - g) + q[0] * g, z, p[2] * (1 - e) + q[2] * e
    if t < 1.85: return mix(far, (c, s, m), smooth((t - .75) / 1.1)), t < 1.5
    if t > K.WIDER: return mix((c, s, m), full, smooth((t - K.WIDER) / (K.WIDE_END - K.WIDER))), False
    return (c, s, m), False


# ---------- drawing ----------
def globe(r, tone):
    """a ball of paint or metal, r pixels: light and how much of it"""
    n = int(r) + 3; y, x = np.mgrid[-n:n + 1, -n:n + 1].astype(np.float32); h = np.sqrt(x * x + y * y); q = np.clip(h / r, 0, .9999); z = np.sqrt(1 - q * q); nx, ny = x / r, y / r; c = np.float32(TONE[tone])
    l = np.clip(-.48 * nx - .62 * ny + .62 * z, 0, 1); up = np.clip(.5 - .5 * ny, 0, 1); a = c * (.10 + .95 * l + .10 * up)[..., None]
    if tone != 'red': sky = 1 / (1 + np.exp(-(-ny - .05 + .25 * nx * nx) * 9)); a = c * (.16 + .55 * l + .62 * sky)[..., None]          # metal: the room lies in it
    hot = np.exp(-((nx + .36) ** 2 + (ny + .46) ** 2) / .022); soft = np.exp(-((nx + .34) ** 2 + (ny + .42) ** 2) / .12); a = a + (hot * .95 + soft * .16)[..., None]; a *= (1 - .45 * q ** 8)[..., None]
    return a.astype(np.float32), np.clip(r - h + .5, 0, 1)[..., None].astype(np.float32)


def put(im, a, m, X, Y):
    H, W = im.shape[:2]; h, w = a.shape[:2]; x0, y0 = int(round(X - w / 2)), int(round(Y - h / 2)); l, t, r, b = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if r > l and b > t: q = m[t - y0:b - y0, l - x0:r - x0]; im[t:b, l:r] = im[t:b, l:r] * (1 - q) + a[t - y0:b - y0, l - x0:r - x0] * q


def fly(im, X, Y, r, ta, tb, e, high):
    """the ball in the air, with its shadow on what lies below"""
    r = max(2., r); g = r * (1 + .5 * high); n = int(g * 2) + 6; y, x = np.mgrid[-n:n + 1, -n:n + 1].astype(np.float32); sh = .50 * (1 - .55 * high) * np.clip((g * 1.15 - np.hypot(x, y)) / (g * (.25 + .7 * high)) + .5, 0, 1)[..., None]
    if r < 600: put(im, np.zeros((2 * n + 1, 2 * n + 1, 3), np.float32), sh, X + r * (.25 + 1.5 * high), Y + r * (.35 + 2.0 * high))
    if r > 1400: im[:] = np.float32(TONE[tb]) * .8; return
    a, m = globe(r, ta); a = a if ta == tb else a * (1 - e) + globe(r, tb)[0] * e; put(im, a, m, X, Y)


def glint(im, t, scr, form, ss):
    """a short star of light where the ball lands"""
    for k, w in enumerate(K.W):
        u = (t - w['land'] - .02) / .34
        if not 0 <= u < 1: continue
        r = ball(k)[0] * ss; p = scr(home(k, form)[0] + place(k, t)); n = int(r * 7) + 4; y, x = np.mgrid[-n:n + 1, -n:n + 1].astype(np.float32) / r; b = math.sin(math.pi * u ** .6) * (1 - .4 * u); a = .5 * u; X, Y = x * math.cos(a) + y * math.sin(a), y * math.cos(a) - x * math.sin(a)
        l = np.exp(-np.abs(X) / 1.5 - (Y / .13) ** 2) + np.exp(-np.abs(Y) / 1.5 - (X / .13) ** 2) + .55 * np.exp(-(x * x + y * y) / 1.1); l *= np.clip((7 - np.hypot(x, y)) / 3, 0, 1)
        H, W = im.shape[:2]; x0, y0 = int(round(p.real)) - n, int(round(p.imag)) - n; q = 2 * n + 1; l_, t_, r_, b_ = max(0, x0), max(0, y0), min(W, x0 + q), min(H, y0 + q)
        if r_ > l_ and b_ > t_: im[t_:b_, l_:r_] += (l * b * 1.5)[t_ - y0:b_ - y0, l_ - x0:r_ - x0, None] * np.float32((1., .95, .84))


@lru_cache(12)
def words(src, form, i):
    say = K.SAY[i][2]; W, H, cx, cy, s0, x, y, z = C.FORM[form]; q = C.FAR / 2 / K.HALF / s0; c = ink(K.W[0]['room'])
    if say is None:
        y0, b, g, m = {'tall': (384, 122, (74, 134, 178), (42, 31)), 'square': (158, 84, (50, 92, 124), (32, 24)), 'wide': (470, 122, (76, 142, 186), (42, 31))}[form]
        L = [('DIALED', y0, b, 'mark', .20), ('Living watch faces', y0 + g[0], m[0], 'strong', 0), ('For watches with Wear OS 6 or later.', y0 + g[1], m[1], 'strong', 0), ('Free to start, with in-app purchases.', y0 + g[2], m[1], 'strong', 0)]
    else: L = [(s, y + j * z * 1.02, z, 'strong', -.022) for j, s in enumerate(say)]
    o = np.zeros((int(H * q), int(W * q), 3), np.float32)
    for s, yy, z, f, tr in L: T.line(o, s, (x + (z * tr / 2 if tr > 0 else 0)) * q, yy * q, f, int(round(z * q)), tr, (1, 1, 1), 'c')
    m = o[..., 0]; r, l = np.where(m.max(1) > 0)[0], np.where(m.max(0) > 0)[0]; m = m[r[0]:r[-1] + 1, l[0]:l[-1] + 1, None]; return int(round(C.FAR / 2 + l[0] - cx * q)), int(round(C.FAR / 2 + r[0] - cy * q)), m, np.float32(c)


def alive(src, k, t, close):
    far, sf, near, sn = C.plate(src, k); im, (x0, m, R, base, disc) = (near, sn) if close else (far, sf); s = int(2 * round(R)); d = np.float32(dial(k, t, s, hidden(k, t))); o = m / 2 - s / 2; d = cv2.warpAffine(d, np.float32([[1, 0, o], [0, 1, o]]), (m, m), flags=cv2.INTER_LINEAR)
    im = im.copy(); im[x0:x0 + m, x0:x0 + m] = C.u8(srgb(np.clip(C.tone(base + C.GLASS * d * disc), 0, 1))); return im


def frame(src, t, form, get):
    W, H = FORM[form][:2]; cols, (dx, dy) = FORM[form][8:10]; rows = math.ceil(K.N / cols); (c, s, M), alone = view(t, form); (c2, s2, M2), a2 = view(min(t + .6 / FPS, K.END - 1e-3), form); jump = a2 != alone and abs(s2 - s) > 50
    ext = 0 if jump else abs((c2 - c) * s) + abs(s2 / s - 1) * math.hypot(W, H) / 2 * .8; n = int(min(28, max(1, ext / 3))); acc = np.zeros((H, W, 3), np.float32)
    for j in range(n):
        g = 0 if jump else j / n; cc, ss, MM = c * (1 - g) + c2 * g, s * (1 - g) + s2 * g, M * (1 - g) + M2 * g; im = np.zeros((H, W, 3), np.float32); tj = t + .6 / FPS * g
        scr = lambda p: (p - cc) * ss + MM
        for k in range(1 if alone else K.N):
            G, col, row = home(k, form); a, b = scr(G - complex(dx, dy) / 2), scr(G + complex(dx, dy) / 2)
            x0, x1, y0, y1 = (0, W, 0, H) if alone else (0 if col == 0 else int(round(a.real)), W if col == cols - 1 else int(round(b.real)), 0 if row == 0 else int(round(a.imag)), H if row == rows - 1 else int(round(b.imag)))
            x0, x1, y0, y1 = max(0, x0), min(W, x1), max(0, y0), min(H, y1)
            if x1 <= x0 or y1 <= y0: continue
            o = scr(G); close = max(abs(complex(x, y) - o) for x in (x0, x1) for y in (y0, y1)) < ss * (K.NEAR - .02)
            im[y0:y1, x0:x1] = C.room(get(k, close, form, alone), K.NEAR if close else K.HALF, complex(ss), o - complex(x0, y0), x1 - x0, y1 - y0)
        # the ball in the air
        q = hops(tj); w0 = K.W[0]; last = K.N - 1
        if q:
            a, b, u = q; pa, pb = home(a, form)[0] + place(a, tj), home(b, form)[0] + place(b, tj); h = 4 * u * (1 - u); p = scr(pa * (1 - u) + pb * u); r = (ball(a)[0] * (1 - u) + ball(b)[0] * u) * ss * (1 + 1.6 * h); fly(im, p.real, p.imag - h * .30 * ss, r, K.W[a]['tone'], K.W[b]['tone'], smooth((u - .3) / .4), h)
        elif K.W[last]['leave'] <= tj < K.WIPE:
            u = (tj - K.W[last]['leave']) / (K.WIPE - K.W[last]['leave']); p = scr(home(last, form)[0] + place(last, tj)); p = p * (1 - u) + complex(W / 2, H / 2) * u; r0 = ball(last)[0] * ss; fly(im, p.real, p.imag, r0 * (1500 / r0) ** (u ** 1.3), 'gold', 'gold', 0, u)
        elif K.WIPE <= tj < K.BACK:
            u = (tj - K.WIPE) / (K.BACK - K.WIPE); v = 1 - (1 - u) ** 2; p = complex(W / 2, H / 2) * (1 - v) + scr(place(0, tj)) * v; r0 = ball(0)[0] * ss; fly(im, p.real, p.imag, 1500 * (r0 / 1500) ** (u ** .7), 'gold', 'red', smooth((u - .1) / .5), 1 - u)
        elif tj < w0['land']: u = tj / w0['land']; p = scr(place(0, tj)); fly(im, p.real, p.imag - (1 - u * u) * (p.imag + 80), ball(0)[0] * ss * (1.8 - .8 * u), 'red', 'red', 0, 1 - u * u)
        elif tj >= K.UP: u = (tj - K.UP) / (K.END - K.UP); v = 1 - (1 - u) ** 2; p = scr(place(0, tj)); fly(im, p.real, p.imag - v * (p.imag + 80), ball(0)[0] * ss * (1 + .8 * v), 'red', 'red', 0, v)
        glint(im, tj, scr, form, ss)
        acc += im
    return T.bloom(255 * srgb(np.clip(acc / n, 0, 1)), .05, W)


def one(a):
    f, src, forms = a; faulthandler.dump_traceback_later(600, exit=True); t = f / FPS; memo = {}
    def get(k, close, form, alone):
        i = next((i for i, (a, b, _) in enumerate(K.SAY) if a <= t < b), None) if k == 0 and alone and not close else None; key = (k, close, form if i is not None else '')
        if key not in memo:
            if (k, close) not in memo: memo[k, close] = alive(src, k, t, close)
            im = memo[k, close]
            if i is not None: X, Y, m, c = words(src, form, i); h, v = m.shape[:2]; im = im.copy(); im[Y:Y + h, X:X + v] = np.clip(im[Y:Y + h, X:X + v] * (1 - m) + c * m + .5, 0, 255).astype(np.uint8)
            memo[key] = [im] if close else C.pyr(im)
        return memo[key]
    return [np.clip(T.grain(frame(src, t, form, get), f, .8) + .5, 0, 255).astype(np.uint8) for form in forms]


def film(src, mus, dst, only=None):
    C.one = one; C.NAME = 'ball'; C.film(src, mus, dst, only)


if __name__ == '__main__': film(*sys.argv[1:4])
