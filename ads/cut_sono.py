"""ads.cut_sono: "Sound on", a loop station of eight watches. A new watch comes near and large; the one before goes to its small window and plays on. At the end all eight play together.
Every moment comes from ads/beat.py.      python ads/cut_sono.py <plates> <dials> <out folder> [scale .5 = quick] [LOOK=seconds,...: only these pictures]"""
import math, multiprocessing, os, sys
from functools import lru_cache
import cv2
import numpy as np
import shots                              # first: the shot lists look at each other
import beat as B, sono as S, words as T
from cut_story import pipe, jpg
from cut_pop import write, back, out, go, INK
from cut_tick import tone, untone, points, hop, GLASS
from dials import lin, srgb
from shots import ease

SQ = os.environ.get('FORM') == 'square'      # the square film: its own windows, the same moments
W, H = 1080, 1080 if SQ else 1920
Z = float(os.environ.get('SCALE', 1))
KEYS = [q['k'] for q in S.ALL]
MOVE = .36                                 # seconds of a window on its way


# ---------- where the windows are: (x, y, w, h) ----------
def rows(n):
    """the small windows of n earlier watches, at the top"""
    if n < 1: return [], 0
    if SQ:
        a, b, h = (n, 0, 270) if n < 5 else (*{5: (2, 3), 6: (3, 3), 7: (3, 4)}[n], 200); return [(i * W / a, 0, W / a, h) for i in range(a)] + [(i * W / b, h, W / b, h) for i in range(b)], h * (2 if b else 1)
    if n <= 3: return [(i * W / n, 0, W / n, 480) for i in range(n)], 480
    a, b = {4: (2, 2), 5: (2, 3), 6: (3, 3), 7: (3, 4)}[n]; h = 430 if n < 7 else 330             # the desk needs a large window: its needles are small
    return [(i * W / a, 0, W / a, h) for i in range(a)] + [(i * W / b, h, W / b, h) for i in range(b)], 2 * h


def plan(step):
    """step = how many watches are there (1 .. 8); 9 = the wall of eight"""
    if step == 9 and SQ: return [(i % 4 * W / 4, i // 4 * H / 2, W / 4, H / 2) for i in range(8)]
    if step == 9: return [(i % 2 * W / 2, i // 2 * H / 4, W / 2, H / 4) for i in range(8)]
    small, y = rows(step - 1); return small + [(0, y, W, H - y)]


STEPS = [(q['a'] - q.get('lead', 0), i + 1) for i, q in enumerate(B.FACES)] + [(B.STOP, 9)]


def view(r):
    """the whole watch in this window: middle x, y and radius of the dial"""
    x, y, w, h = r
    if h > 1500: return x + w / 2, y + 1090, 438
    if h > 1300: return x + w / 2, y + 800, 440
    if h > 1200: return x + w / 2, y + 728, 440
    if h > 900: return x + w / 2, y + 640, 392
    if SQ and h == H / 2: return x + w / 2, y + h * .56, w * .45
    if SQ and h < 300: return x + w / 2, y + h * .665, min(w * .405, h * .315)
    R = min(w * .405, h * .362); return x + w / 2, y + h * .605, R


def sits(r): return 440 if r[3] > 1500 else 215 if r[3] > 1300 else 190 if r[3] > 1200 else 156 if r[3] > 900 else r[3] * .165     # the foot of the large word


def windows(t):
    """[(number, rect, view)] in the order of drawing"""
    j = max(i for i, s in enumerate(STEPS) if s[0] <= t + 1e-6); a, n = STEPS[j]; new = plan(n); u = 1 - (1 - min(1., (t - a) / MOVE)) ** 3; old = plan(STEPS[j - 1][1]) if j else new; res = []
    for i in range(min(n, 8)):
        r1 = new[i]; r0 = old[i] if i < len(old) else (0, old[-1][1], W, H - old[-1][1])
        r = tuple(p + (q - p) * u for p, q in zip(r0, r1)); v = tuple(p + (q - p) * u for p, q in zip(view(r0), view(r1))); res.append((i, r, v))
    big = min(n, 8) - 1; return ([res[big]] + [q for q in res if q[0] not in (big, big - 1)] + [res[big - 1]] if n < 9 and n > 1 else res), n


def near(i, t):
    """0 .. 1: how near the camera is (at the first sound of a new watch), then it goes back"""
    q = B.FACES[i]; h = [x for x in B.hits(q['k']) if x >= q['a']][0]; e = max(h + q.get('hold', .30), q['a'] + .62); return 1 - ease(0, 1, (t - e) / .75)


# ---------- the watches ----------
@lru_cache(maxsize=12)
def plate(src, n, level):
    p = os.path.join(src, f'sonot-{n:04d}.png'); p = p if os.path.exists(p) else os.path.join(src, f'sono-{n:04d}.png')      # the tall picture, where there is one
    im = cv2.cvtColor(cv2.imread(p), cv2.COLOR_BGR2RGB); q = points(S.state(n), im.shape[1], im.shape[0])
    a = untone(lin(im.astype(np.float32) / 255))
    for _ in range(level): a = cv2.resize(a, (a.shape[1] // 2, a.shape[0] // 2), interpolation=cv2.INTER_AREA)
    return a, (q + .5) / 2 ** level - .5


@lru_cache(maxsize=1)
def there(src): return sorted(os.listdir(src))


def nearest(src, k, name):
    """the quick film has not every picture: the one that is nearest in time, of the same edition"""
    v, t = name.rsplit('-', 1) if '-' in name else ('', name); a = f'{k}-{v}-' if v else f'{k}-'; L = [f for f in there(src) if f.startswith(a)]
    f = min(L, key=lambda f: abs(float(f[len(a):-4]) - float(t)), default=None); return f and os.path.join(src, f)


@lru_cache(maxsize=24)
def dial(src, k, name, size):
    p = os.path.join(src, f'{k}-{name}.png')
    if not os.path.exists(p): p = nearest(src, k, name)
    im = cv2.imread(p) if p else None
    if im is None: im = np.full((64, 64, 3), 60, np.uint8); print('MISSING', p)
    a = lin(cv2.cvtColor(im, cv2.COLOR_BGR2RGB).astype(np.float32) / 255); s = a.shape[0]
    if s > size * 1.5: s = int(size * 1.25); a = cv2.resize(a, (s, s), interpolation=cv2.INTER_AREA)
    e = s / 2; yy, xx = np.ogrid[:s, :s]; m = np.clip(e * .997 - np.hypot(xx - e + .5, yy - e + .5) + .5, 0, 1).astype(np.float32); return np.dstack([a * m[..., None], m])


@lru_cache(maxsize=None)
def wall(src, n):
    """the colour of the room of this watch, as the light makes it"""
    a = cv2.imread(os.path.join(src, f'sono-{n:04d}.png')); w = a.shape[1]; return np.median(a[:, w // 40:w // 9].reshape(-1, 3), 0)[::-1].astype(np.float32)


def shot(P, D, n, t, w, h, x, y, R):
    """the watch n in a window w x h: the middle of the dial at x, y (dots), its radius R"""
    src = cv2.imread; level = 0; _, q = plate(P, n, 0); r0 = (q[1][0] - q[0][0]) / 2
    while r0 / 2 ** (level + 1) > R * .9 and level < 4: level += 1
    base, q = plate(P, n, level); r0 = (q[1][0] - q[0][0]) / 2; c = q.mean(0); k = R / r0; M = np.float32([[k, 0, x - k * c[0]], [0, k, y - k * c[1]]])
    pad = base.shape[0] // 2; base = cv2.copyMakeBorder(cv2.copyMakeBorder(base, pad, pad, 0, 0, cv2.BORDER_REFLECT_101), 0, 0, pad, pad, cv2.BORDER_REPLICATE); M2 = M.copy(); M2[:, 2] -= k * pad
    im = cv2.warpAffine(base, M2, (w, h), flags=cv2.INTER_CUBIC if k > 1 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    d = dial(D, KEYS[n], B.moment(KEYS[n], t)[0], int(2 * R)); s = d.shape[0]; to = q * k + np.float32([M[0, 2], M[1, 2]])
    d = cv2.warpPerspective(d, cv2.getPerspectiveTransform(np.float32([(0, 0), (s, 0), (s, s), (0, s)]) - .5, to), (w, h), flags=cv2.INTER_LINEAR)
    return 255 * srgb(np.clip(tone(np.maximum(im, 0) + GLASS * d[..., :3]), 0, 1))


# ---------- the words ----------
def said(k):
    return [float(q) + (.25 if q == B.FACES[KEYS.index(k)]['a'] else 0) for q in range(int(B.FACES[KEYS.index(k)]['a']), int(B.QUIET)) if not B.STOP <= q < B.GO] if k == 'breeze' else B.hits(k)


EARLY = .085                              # a word needs a moment to jump up: at the sound it stands there


def word(im, s, t, hs, last, x, y, z, seed=0):
    """a sound that you can see: it jumps up at its moment and falls away before the next one"""
    hs = [h - EARLY for h in hs]
    for k, a in enumerate(hs):
        b = min([h for h in hs if h > a] + [a + last])
        if not a - .02 <= t < b: continue
        lean = (-5, 4, -3, 6)[(k + seed) % 4]
        def mv(i, n, u):
            v = (u - .012 * i) / .13; e = go(b - a - u, .10); c = (i - (n - 1) / 2) * z * .5; return (.5 + .5 * back(v, 3.4)) * (1 - .35 * e), 0, math.sin(math.radians(lean)) * c + (1 - out(v)) * z * .4, out(v * 4) * (1 - e), lean
        write(im, s, x, y, z, INK, mv, t - a)


def picture(t, P, D):
    w_, h_ = int(W * Z), int(H * Z); im = np.zeros((h_, w_, 3), np.float32); q_ = lambda v: int(round(v * Z))
    if t < B.QUIET - 1e-6:
        L, n = windows(t); new = plan(n)
        for i, r in enumerate(new): im[q_(r[1]):q_(r[1] + r[3]), q_(r[0]):q_(r[0] + r[2])] = wall(P, i)          # no hole while the windows move: each place has the colour of its watch
        for i, r, v in L:
            q = B.FACES[i]; x0, y0, x1, y1 = q_(r[0]), q_(r[1]), q_(r[0] + r[2]), q_(r[1] + r[3]); w, h = x1 - x0, y1 - y0
            if w < 4 or h < 4: continue
            big = i == min(n, 8) - 1 and n < 9; X, Y, R = v; hs = B.hits(q['k'])
            f = near(i, t) if big else 0.; nx, ny, nz = q['near']; R *= 1 + (nz - 1) * f; X -= nx * R * f; Y += ny * R * f * (.8 if ny > 0 else 1)
            if big: Y += (max(Y, r[1] + sits(r) + 40 + 1.13 * R) - Y) * f                                 # near, but the word stays on the strap
            j = hop(t, hs) if q['k'] != 'breeze' else 0; R *= 1 + (.012 if big else .035) * j
            im[y0:y1, x0:x1] = shot(P, D, i, t, w, h, (X - r[0]) * Z, (Y - r[1]) * Z, R * Z)
        for i, r, v in L:                                                                  # the words lie over all windows
            q = B.FACES[i]; hs = said(q['k']); big = i == min(n, 8) - 1 and n < 9; X = r[0] + r[2] / 2
            if big: z = 190 if len(q['word']) < 6 else 168; y = r[1] + sits(r); z = z if r[3] > 1200 else z * .78 if r[3] > 900 else z * r[3] / 1240
            else: z = min(74, r[2] * .165) * min(1., r[2] / 300 + .2); y = r[1] + (r[3] * .2 if SQ and r[3] == H / 2 else min(66, r[3] * .14))
            if SQ and not big and r[3] < 300: z = min(r[3] * .19, r[2] * .19); y = r[1] + r[3] * .165
            if q['k'] == 'still' and t < .7: continue
            word(im, q['word'], t, hs, .95 if big or q['k'] in ('passport', 'paper') else .46, X * Z, y * Z, z * Z, i)
        if t < .75:
            def mv(i, n, u): v = (u - .02 * i) / .2; e = go(.84 - u, .10); return .7 + .3 * back(v, 2.6), 0, 40 * Z * (1 - out(v)), out(v * 3) * (1 - e), 0
            write(im, 'Sound on.', 540 * Z, (150 if SQ else 440) * Z, (150 if SQ else 190) * Z, INK, mv, t + .12)
        return T.bloom(im, .05, w_)
    a = B.QUIET; im = shot(P, D, 8, t, w_, h_, 540 * Z, (700 if SQ else 1090) * Z, (330 if SQ else 412) * (1 + .012 * (t - a) / 4.5) * Z)
    for j, s in enumerate(('On your wrist,', 'it is silent.')):
        def mv(i, n, u): v = (u - .012 * i) / .5; e = go(1.85 - u, .3); return 1, 0, (26 * (1 - out(v)) - 20 * e) * Z, out(v) * (1 - e), 0
        write(im, s, 540 * Z, (140 + j * 112 if SQ else 392 + j * 150) * Z, (108 if SQ else 144) * Z, INK, mv, t - a - .15 - .35 * j)
    a = B.NAME; y0 = 120 if SQ else 340; q = lambda d: ease(0, 1, (t - a - d) / .5)
    if t > a:
        def mv(i, n, u): v = (u - .05 * i) / .4; return 1, 0, 40 * Z * (1 - out(v)), out(v * 2), 0
        write(im, 'DIALED', 540 * Z, y0 * Z, (104 if SQ else 128) * Z, INK, mv, t - a, k='mark', track=.20)
        for s, d, e, font, dl in (('Living watch faces', 74, 40, 'strong', .3), ('For watches with Wear OS 6 or later.', 138, 30, 'text', .45), ('Free to start, with in-app purchases.', 180, 30, 'text', .55)): T.line(im, s, 540 * Z, (y0 + d) * Z, font, e * Z, .02, INK, alpha=q(dl))
    return T.bloom(im, .04, w_)


def one(a): f, P, D = a; return np.clip(T.grain(picture(f / B.FPS, P, D), f, .9) + .5, 0, 255).astype(np.uint8)


def film(P, D, dst):
    os.makedirs(dst, exist_ok=True); w_, h_ = int(W * Z), int(H * Z); only = [round(float(x) * B.FPS) for x in os.environ.get('LOOK', '').split(',') if x]; n = int(os.environ.get('CORES') or os.cpu_count())
    if only:
        A = [one((f, P, D)) for f in only]; A += [np.zeros_like(A[0])] * (-len(A) % 6); return jpg(os.path.join(dst, 'sono-look.jpg'), np.vstack([np.hstack(A[k:k + 6]) for k in range(0, len(A), 6)]), 90)
    V = pipe(os.path.join(dst, 'sono-square.mp4' if SQ else 'dialed-sono.mp4'), w_, h_, 'none', B.N / B.FPS)
    with multiprocessing.get_context('spawn').Pool(n, maxtasksperchild=12) as ex:
        for f, a in enumerate(ex.imap(one, [(f, P, D) for f in range(B.N)], chunksize=5)):
            V.stdin.write(a.tobytes())
            if f % 60 == 0: print('picture', f, 'of', B.N, flush=True)
    V.stdin.close(); assert V.wait() == 0
    if not SQ: jpg(os.path.join(dst, 'sono-cover.jpg'), one((round(.4 * B.FPS), P, D)), 96)


if __name__ == '__main__': film(*sys.argv[1:4])
