"""ads.cut_wheel: the faces turn like a wheel behind the glass of the still watch, the wishes turn over it, the last card."""
import math, os
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
import cv2
import numpy as np
import shots
import wheel as K, words as T
from cut_story import pipe, jpg
from cut_pop import write, back, out, go, INK
from cut_tick import tone, untone, points, GLASS
from dials import bare, lin, srgb
from shots import ease

W, H, FPS = 1080, 1920, 30
N = int(K.END * FPS); L = len(K.WISH)
rgb = lambda h: np.float32([int(h[i:i + 2], 16) for i in (1, 3, 5)])


def turn(t):
    """How far the wheel is, in faces. Each step takes a fifth of a second (the last ones longer), goes a little too far and falls back, like a wheel with teeth."""
    p = 0.
    for i, a in enumerate(K.STEPS):
        long = .20 if i < len(K.STEPS) - 3 else (.32, .46, .70)[i - len(K.STEPS) + 3]; u = (t - a + long) / long          # it ARRIVES at the moment a
        if u >= 1: p = i + 1.; v = t - a; p += .045 * math.exp(-v * 16) * math.sin(v * 46) if v < .4 else 0
        elif u > 0: p = i + (u * u * (3 - 2 * u) if long < .3 else 1 - (1 - u) ** 2.2 if long > .5 else ease(0, 1, u)); break
        else: break
    return p


def hit(t): return max([math.exp(-(t - a) * 11) for a in K.STEPS if t >= a - 1e-6] or [0])


@lru_cache(None)
def plate(src):
    st = K.state(0); w, h = K.SIZE['wheel']; p = os.path.join(src, 'wheel-0000.png')
    im = np.full((h, w, 3), rgb(st['set']), np.float32) if not os.path.exists(p) else cv2.cvtColor(cv2.imread(p), cv2.COLOR_BGR2RGB).astype(np.float32)
    if im.shape[1] != w: im = cv2.resize(im, (w, h), interpolation=cv2.INTER_CUBIC)
    q = points(st, w, h); x0, y0 = np.floor(q.min(0)).astype(int) - 8; x1, y1 = np.ceil(q.max(0)).astype(int) + 8; s = int(min(int(os.environ.get('DIAL', 1000)), q[1][0] - q[0][0])); e = s / 2
    M = cv2.getPerspectiveTransform(np.float32([(0, 0), (s, 0), (s, s), (0, s)]) - .5, q - np.float32([x0, y0]) - .5); yy, xx = np.ogrid[:s, :s]
    return im, (x0, y0, x1, y1), untone(lin(im[y0:y1, x0:x1] / 255)), M, s, np.clip(e * .997 - np.hypot(xx - e + .5, yy - e + .5) + .5, 0, 1).astype(np.float32)


def dial(i, t, s):
    _, f, l = K.WISH[(K.FIRST + i) % L]; return bare(f, K.tm(K.CLOCK + t), 0, s, (('look', l),), '2026-06-17', False)[..., :3]


def screen(t, s):
    """What is behind the glass: the face that is here, and the next one that comes from above. What is fast is soft."""
    a, b = turn(t), turn(t - .5 / FPS); i = int(math.floor(a + 1e-6)); near = abs(a - round(a)) < .0015 and abs(a - b) < .0015
    if near: return dial(int(round(a)), t, s)
    G = int(s * 1.10); ims = {j: dial(j, t, s) for j in ({i, i + 1} | ({i - 1} if min(a, b) < i else set())) if j >= 0}; o = np.zeros((s, s, 3), np.float32); many = min(24, max(1, int(abs(a - b) * G / 5)))
    for u in np.linspace(0, 1, many) if many > 1 else (0,):
        p = a + (b - a) * u
        for j, im in ims.items():
            y = int(round((p - j) * G))                      # the wheel turns down
            if -s < y < s: o[max(0, y):min(s, s + y)] += im[max(0, -y):min(s, s - y)] / many
    return o


def scene(src, t):
    im, (x0, y0, x1, y1), base, M, s, m = plate(src); d = cv2.warpPerspective(np.dstack([screen(t, s) * m[..., None], m]), M, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR)
    im = im.copy(); im[y0:y1, x0:x1] = 255 * srgb(np.clip(tone(base + GLASS * d[..., :3]), 0, 1)); return im


def look(f, src):
    t = f / FPS; s = scene(src, t); z = (1.0 + .06 * ease(0, 1, (t - 3) / 9) + .10 * ease(0, 1, (t - 13.6) / 1.4) - .12 * ease(0, 1, (t - K.NAME + .1) / .8)) * (1 + .010 * hit(t)); k = z / 1.5; cy = 1096 + 9 * hit(t) + 40 * ease(0, 1, (t - K.NAME + .1) / .8)
    return cv2.warpAffine(s, np.float32([[k, 0, 540 - k * K.CX * 1.5], [0, k, cy - k * K.CY * 1.5]]), (W, H), flags=cv2.INTER_AREA if k < .8 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


def words(im, f, form):
    t, sq = f / FPS, form == 'square'; y, z = (122, 116) if sq else (424, 158)
    def say(s, a, b, y, z):
        if not a - .02 <= t < b: return
        def mv(i, n, u): v = (u - .014 * i) / .24; e = go(b - a - u, .14); return (.8 + .2 * back(v, 2.4)) * (1 - .15 * e), 0, 34 * (1 - out(v)) - 30 * e, out(v * 2) * (1 - e), 0
        write(im, s, 540, y, z, INK, mv, t - a)
    if t < 1.5:                                             # it is there from the first picture
        def mv(i, n, u): e = go(1.5 - u, .14); return 1 - .15 * e, 0, -30 * e, 1 - e, 0
        write(im, 'Pause anywhere.', 540, y, z * .86, INK, mv, t)
    say('That is your day.', 1.6, 2.98, y, z * .86)
    if 3.0 <= t < K.ASK:                                    # the wish turns with the wheel
        a, b = turn(t), turn(t - .5 / FPS)
        for j in {int(math.floor(a)) + k for k in (-1, 0, 1)}:
            d = a - j
            if j < 3 or abs(d) > .8: continue
            s = K.WISH[(K.FIRST + j) % L][0]; size = min(z, .93 * W / T.width(s, 'strong', 100, -.022) * 100); g = go(K.ASK - t, .14)
            write(im, s, 540, y, round(size), INK, lambda i, n, u: (1 - .12 * min(1, abs(turn(t + u) - j)), 0, (turn(t + u) - j) * z * 1.5 - 30 * g, max(0, 1 - 1.7 * abs(turn(t + u) - j)) * (1 - g), 0), 0)
    say('Which one', K.ASK, K.NAME, y - z * .46, z * .92); say('did you get?', K.ASK + .12, K.NAME + .06, y + z * .50, z * .92)
    if t >= K.NAME:
        a = K.NAME; k = .74 if sq else 1; y = 112 if sq else 350; q = lambda d: ease(0, 1, (t - a - d) / .5)
        def mv(i, n, u): v = (u - .05 * i) / .4; return 1, 0, 40 * (1 - out(v)), out(v * 2), 0
        write(im, 'DIALED', 540, y, 128 * k, INK, mv, t - a, k='mark', track=.20)
        for s, d, e, font, dl in (('Living watch faces', 74, 40, 'strong', .3), ('For watches with Wear OS 6 or later.', 138, 30, 'text', .45), ('Free to start, with in-app purchases.', 180, 30, 'text', .55)): T.line(im, s, 540, y + d * k, font, round(e * (.86 if sq else 1)), color=INK, align='c', alpha=q(dl))


def both(a):
    f, src = a; im = T.bloom(look(f, src), .05, W); sq = im[475:475 + W].copy(); words(im, f, 'tall'); words(sq, f, 'square'); return [np.clip(T.grain(x, f, .9) + .5, 0, 255).astype(np.uint8) for x in (im, sq)]


def film(src, mus, dst, only=None):
    n = int(os.environ.get('CORES') or os.cpu_count()); tiles = []; small = lambda a, k: cv2.resize(a, (W // k, H // k), interpolation=cv2.INTER_AREA)
    only = only or [int(x) for x in os.environ.get('LOOK', '').split(',') if x]
    if only:
        with ProcessPoolExecutor(n) as ex:
            for f, (a, b) in zip(only, ex.map(both, [(f, src) for f in only])): jpg(os.path.join(dst, f'wheel-test-{f:04d}.jpg'), a); jpg(os.path.join(dst, f'wheel-test-{f:04d}-square.jpg'), b); tiles.append(small(a, 4))
        tiles += [np.zeros_like(tiles[0])] * (-len(tiles) % 8); return jpg(os.path.join(dst, 'wheel-sheet.jpg'), np.vstack([np.hstack(tiles[k:k + 8]) for k in range(0, len(tiles), 8)]), 90)
    A, B = pipe(os.path.join(dst, 'dialed-wheel.mp4'), W, H, 'none', N / FPS), pipe(os.path.join(dst, 'wheel-square.mp4'), W, W, 'none', N / FPS)
    with ProcessPoolExecutor(n) as ex:
        for f, (a, b) in enumerate(ex.map(both, [(f, src) for f in range(N)], chunksize=6)):
            A.stdin.write(a.tobytes()); B.stdin.write(b.tobytes())
            if f == 30: jpg(os.path.join(dst, 'wheel-cover.jpg'), a, 96)
            if len(tiles) < 40 and f == round((len(tiles) + .5) * N / 40): tiles.append(small(a, 6))
    for p in (A, B): p.stdin.close(); assert p.wait() == 0
    jpg(os.path.join(dst, 'wheel-sheet.jpg'), np.vstack([np.hstack(tiles[k:k + 10]) for k in range(0, 40, 10)]), 92); print('wheel', N, 'frames')


if __name__ == '__main__':
    import sys
    film(*sys.argv[1:4])
