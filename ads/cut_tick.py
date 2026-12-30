"""ads.cut_tick: the moving dials behind the glass of the still watches + the sound words + the wall of eight + the last card."""
import math, multiprocessing, os
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
import cv2
import numpy as np
import shots
import pop as P, tick as K, words as T
from cut_story import pipe, jpg
from cut_pop import write, back, out, go, INK, WHITE
from dials import bare, lin, srgb
from shots import ease

W, H, FPS = 1080, 1920, 30
N = int(K.END * FPS)
GLASS = .955


def tone(x):
    """What Blender does with light (Khronos PBR Neutral), for light that is not too strong."""
    m = np.maximum(x.min(-1, keepdims=True), 0); return x - np.where(m < .08, m - 6.25 * m * m, .04)


def untone(y):
    m = np.maximum(y.min(-1, keepdims=True), 0); a = np.sqrt(m / 6.25); return y + np.where(m < .04, a - 6.25 * a * a, .04)


def points(st, w, h):
    """Where four points of the dial stand in the picture."""
    q = st['cam']; az, el = math.radians(q['az']), math.radians(q['el']); d = np.array((math.sin(az) * math.cos(el), -math.sin(el), math.cos(az) * math.cos(el)))
    at = np.array(q['at'], float); pos = at + d * q['dist']; x = np.cross((0, 1, 0), d); x /= np.linalg.norm(x); y = np.cross(d, x); R = []
    for p in ((-1, 1, 0), (1, 1, 0), (1, -1, 0), (-1, -1, 0)):
        v = np.array(p, float) - pos; z = -v @ d; k = q['lens'] / 36
        R.append((w / 2 + (v @ x / z * k + q['shift'][0]) * w, h / 2 - (v @ y / z * k + q['shift'][1]) * w))
    return np.float32(R)


@lru_cache(maxsize=10)
def plate(src, name, n, w, h):
    p = os.path.join(src, f'{name}-{n:04d}.png'); st = K.REELS[name][0](n)
    if not os.path.exists(p): im = np.full((h, w, 3), [int(st['set'][i:i + 2], 16) for i in (1, 3, 5)], np.uint8)
    else: im = cv2.cvtColor(cv2.imread(p), cv2.COLOR_BGR2RGB); im = cv2.resize(im, (w, h), interpolation=cv2.INTER_CUBIC) if im.shape[1] != w else im
    q = points(st, w, h); s = int(min(1500, max(420, 1.12 * (q[1][0] - q[0][0])))); e = s / 2
    M = cv2.getPerspectiveTransform(np.float32([(0, 0), (s, 0), (s, s), (0, s)]) - .5, q - .5)
    yy, xx = np.ogrid[:s, :s]; m = np.clip(e * .997 - np.hypot(xx - e + .5, yy - e + .5) + .5, 0, 1).astype(np.float32)
    return untone(lin(im.astype(np.float32) / 255)), M, s, m


def shot(src, name, n, clock, w, h, S=None):
    """The watch n with its dial at this clock."""
    base, M, s, m = plate(src, name, n, w, h); S = S or (K.CALM if n == 20 else K.SHOTS[n])
    d = bare(S['face'], K.tm(clock), 0, s, tuple(sorted(S['conf'].items())), '2026-06-17', False)
    d = cv2.warpPerspective(np.dstack([d * m[..., None], m]), M, (w, h), flags=cv2.INTER_LINEAR)
    return 255 * srgb(np.clip(tone(base + GLASS * d[..., :3]), 0, 1))


def zoom(im, z, x, y):
    h, w = im.shape[:2]; return cv2.warpAffine(im, np.float32([[z, 0, x - x * z], [0, z, y - y * z]]), (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)


def hop(t, hits): return max([math.exp(-(t - a) * 9) for a in hits if t >= a - 1e-6] or [0])


def word(im, s, t, a, b, x, y, z, k=0):
    """A sound that you can see: it jumps up at its moment and falls away before the next one."""
    if not a - .02 <= t < b: return
    lean = (-5, 4, -3, 6)[k % 4]
    def mv(i, n, u):
        v = (u - .012 * i) / .13; e = go(b - a - u, .10); r = math.radians(lean); c = (i - (n - 1) / 2) * z * .5
        return (.5 + .5 * back(v, 3.4)) * (1 - .35 * e), 0, math.sin(r) * c + (1 - out(v)) * z * .4, out(v * 4) * (1 - e), lean
    write(im, s, x, y, z, INK, mv, t - a)


def look(f, src, sq=False):
    t = f / FPS
    if t < K.WALL:
        n = next(i for i, s in enumerate(K.SHOTS) if t < s['b'] - 1e-6); S = K.SHOTS[n]
        im = shot(src, 'tick', n, S['clock'] + t - S['a'], W, H); u = (t - S['a']) / (S['b'] - S['a'])
        return T.bloom(zoom(im, 1.004 + .030 * u + .012 * hop(t, S['hits']), 540, 1084), .05, W)
    if t < K.QUIET:
        c = np.zeros((H, W, 3), np.float32)
        for n, S in enumerate(K.SHOTS):
            w, h = 540, 480; x, y = n % 2 * w, n // 2 * h; clock = (K.WALLS[n]['clock'] - 1.0 if n in (4, 6, 7) else K.WALLS[n]['clock']) + t - K.WALL
            im = shot(src, 'tickw', n, clock, w, h, K.WALLS[n])
            hits = [K.WALL + k + (S['hits'][0] % 1) for k in range(4)] if n not in (4, 6, 7) else [K.WALL + 1.5]
            c[y:y + h, x:x + w] = zoom(im, 1.004 + .05 * hop(t, hits), w / 2, h / 2)
            for k, a in enumerate(hits): word(c[y:y + h, x:x + w], S['word'], t, a, a + (.42 if n not in (4, 6, 7) else .9), w / 2, 62, 66, k + n)
        return T.bloom(c, .05, W)
    return T.bloom(zoom(shot(src, 'tick', 20, K.CALM['clock'] + t - K.QUIET, W, H), 1.0 + .012 * (t - K.QUIET) / 3.5, 540, 1063), .04, W)


def words(im, f, form):
    t, sq = f / FPS, form == 'square'; y, z = (170, 138) if sq else (452, 190)
    if t < 1:
        def mv(i, n, u):
            v = (u - .02 * i) / .2; e = go(1.10 - u, .10); return .7 + .3 * back(v, 2.6), 0, 40 * (1 - out(v)), out(v * 3) * (1 - e), 0
        write(im, 'Sound on.', 540, y, z, INK, mv, t + .12)
    if t < K.WALL:
        for S in K.SHOTS:
            for k, a in enumerate(S['hits']):
                b = min([h for h in S['hits'] if h > a] + [S['b'], a + 1.2]); word(im, S['word'], t, a, b, 540, y, z if len(S['word']) < 7 else z * .9, k)
    if t >= K.QUIET:
        a = K.QUIET
        for j, s in enumerate(('On your wrist,', 'it is silent.')):
            def mv(i, n, u):
                v = (u - .012 * i) / .5; e = go(1.75 - .15 * 0 - u, .3); return 1, 0, 26 * (1 - out(v)) - 20 * e, out(v) * (1 - e), 0
            write(im, s, 540, (128 if sq else 392) + j * (118 if sq else 150), 112 if sq else 144, INK, mv, t - a - .15 - .35 * j)
        a += 1.95; k = .74 if sq else 1; y = 116 if sq else 340; q = lambda d: ease(0, 1, (t - a - d) / .5)
        if t > a:
            def mv(i, n, u):
                v = (u - .05 * i) / .4; return 1, 0, 40 * (1 - out(v)), out(v * 2), 0
            write(im, 'DIALED', 540, y, 128 * k, INK, mv, t - a, k='mark', track=.20)
            for s, d, e, font, dl in (('Living watch faces', 74, 40, 'strong', .3), ('For watches with Wear OS 6 or later.', 138, 30, 'text', .45), ('Free to start, with in-app purchases.', 180, 30, 'text', .55)): T.line(im, s, 540, y + d * k, font, e * k, .02, INK, alpha=q(dl))


def both(a):
    f, src = a; im = look(f, src); t = f / FPS
    y0 = 420 if t < K.WALL else 480 if t < K.QUIET else 427
    sq = im[y0:y0 + W].copy(); words(im, f, 'tall'); words(sq, f, 'square')
    return [np.clip(T.grain(x, f, .9) + .5, 0, 255).astype(np.uint8) for x in (im, sq)]


def film(src, mus, dst, only=None):
    n = int(os.environ.get('CORES') or os.cpu_count()); tiles = []; small = lambda a, k: cv2.resize(a, (W // k, H // k), interpolation=cv2.INTER_AREA)
    only = only or [int(x) for x in os.environ.get('LOOK', '').split(',') if x]
    if only:
        with ProcessPoolExecutor(n) as ex:
            for f, (a, b) in zip(only, ex.map(both, [(f, src) for f in only])): jpg(os.path.join(dst, f'tick-test-{f:04d}.jpg'), a); jpg(os.path.join(dst, f'tick-test-{f:04d}-square.jpg'), b); tiles.append(small(a, 4))
        tiles += [np.zeros_like(tiles[0])] * (-len(tiles) % 8); return jpg(os.path.join(dst, 'tick-sheet.jpg'), np.vstack([np.hstack(tiles[k:k + 8]) for k in range(0, len(tiles), 8)]), 90)
    A, B = pipe(os.path.join(dst, 'dialed-tick.mp4'), W, H, 'none', N / FPS), pipe(os.path.join(dst, 'tick-square.mp4'), W, W, 'none', N / FPS)
    with multiprocessing.get_context('spawn').Pool(n, maxtasksperchild=8) as ex:      # fresh processes: the pictures of many faces fill the memory
        for f, (a, b) in enumerate(ex.imap(both, [(f, src) for f in range(N)], chunksize=5)):
            if f % 30 == 0: print('picture', f, 'of', N, flush=True)
            A.stdin.write(a.tobytes()); B.stdin.write(b.tobytes())
            if f == 15: jpg(os.path.join(dst, 'tick-cover.jpg'), a, 96)
            if len(tiles) < 40 and f == round((len(tiles) + .5) * N / 40): tiles.append(small(a, 6))
    for p in (A, B): p.stdin.close(); assert p.wait() == 0
    jpg(os.path.join(dst, 'tick-sheet.jpg'), np.vstack([np.hstack(tiles[k:k + 10]) for k in range(0, 40, 10)]), 92); print('tick', N, 'frames')


if __name__ == '__main__':
    import sys
    film(*sys.argv[1:4])
