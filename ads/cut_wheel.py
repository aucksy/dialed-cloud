"""ads.cut_wheel: the faces turn like a wheel behind the glass of the still watch, the wishes turn over it. At "Dance." the room goes dark and the mirror ball throws its lights on the wall. The last card."""
import math, os
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
import cv2
import numpy as np
import shots
import wheel as K, words as T
from cut_story import pipe, jpg
from cut_pop import write, back, out, go, INK, WHITE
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
        long = .15 if i < len(K.STEPS) - 3 else (.32, .46, .70)[i - len(K.STEPS) + 3]; u = (t - a + long) / long          # it ARRIVES at the moment a
        if u >= 1: p = i + 1.; v = t - a; p += .040 * math.exp(-v * 30) * math.sin(v * 60) if v < .15 else 0
        elif u > 0: p = i + (u * u * (3 - 2 * u) if long < .3 else 1 - (1 - u) ** 2.2 if long > .5 else ease(0, 1, u)); break
        else: break
    return p


def hit(t): return max([math.exp(-(t - a) * 11) for a in K.STEPS if t >= a - 1e-6] or [0])


def dark(t): return ease(0, 1, (t - K.DANCE + .42) / .62)          # the lamp of the room goes out just as the wheel stops


@lru_cache(None)
def plate(src, n=0, name='wheel'):
    st = K.REELS[name][0](n); w, h = K.SIZE[name]; p = os.path.join(src, f'{name}-{n:04d}.png')
    im = np.full((h, w, 3), rgb(st['set']), np.float32) if not os.path.exists(p) else cv2.cvtColor(cv2.imread(p), cv2.COLOR_BGR2RGB).astype(np.float32)
    if im.shape[1] != w: im = cv2.resize(im, (w, h), interpolation=cv2.INTER_CUBIC)
    q = points(st, w, h); x0, y0 = np.floor(q.min(0)).astype(int) - 8; x1, y1 = np.ceil(q.max(0)).astype(int) + 8; s = int(min(int(os.environ.get('DIAL', 1000)), q[1][0] - q[0][0])); e = s / 2
    M = cv2.getPerspectiveTransform(np.float32([(0, 0), (s, 0), (s, s), (0, s)]) - .5, q - np.float32([x0, y0]) - .5); yy, xx = np.ogrid[:s, :s]
    return im, (x0, y0, x1, y1), untone(lin(im[y0:y1, x0:x1] / 255)), M, s, np.clip(e * .997 - np.hypot(xx - e + .5, yy - e + .5) + .5, 0, 1).astype(np.float32)


@lru_cache(None)
def wall(src, name='wheel'):
    """1 where the wall is, 0 where the watch stands: only the wall is another colour by day and by night."""
    a, b = (cv2.GaussianBlur(plate(src, n, name)[0], (0, 0), 2) + 4 for n in (0, 1)); f = lambda x: x / x.sum(-1, keepdims=True); d = np.abs(f(a) - f(b)).sum(-1); m = (d < .55 * np.median(d[: d.shape[0] // 4, : d.shape[1] // 5])).astype(np.uint8)
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31)); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, k); c, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); o = np.zeros_like(m); big = [x for x in c if cv2.contourArea(x) > .02 * m.size]; cv2.drawContours(o, big, -1, 1, -1)
    return 1 - cv2.GaussianBlur(o.astype(np.float32), (0, 0), 2.2)


SPOT = [(math.radians(-82 + 164 * ((i * .6180340) % 1)), -1 + 2 * ((i * .7548777) % 1), i) for i in range(150)]
TINT = np.float32([(1, .52, .62), (.40, .90, .80), (.70, .50, 1), (1, .74, .50)])          # the colours of the cut stone


def lights(im, t, src, name='wheel', a=1.):
    """The lights of the mirror ball. They come from the middle of the wrist and run over the wall, slowly in the middle and faster at the edge, and they get long there."""
    if a <= 0: return im
    h, w = im.shape[:2]; q = points(K.REELS[name][0](1), w, h); cx, cy = q.mean(0); R = (q[1][0] - q[0][0]) / 2; k = 2; L = np.zeros((h // k, w // k, 3), np.float32)
    for th, v, i in SPOT:
        u = (th + .24 * (t - K.DANCE) + math.radians(82)) % math.radians(164) - math.radians(82); D = 1.05 * R; x = cx + D * math.tan(u); far = 1 / math.cos(u); y = cy + D * far * v * 1.9
        if not (-60 < x < w + 60 and -60 < y < h + 60): continue
        z = R * .030 * (1 + .25 * (i % 3)); g = min(1, (math.radians(82) - abs(u)) * 5) * (.55 + .45 * math.cos(u)) * (.72 + .28 * math.sin(t * 1.3 + i * 2.1)); c = TINT[i % 4] * g
        ang = math.degrees(math.atan2(y - cy, x - cx))
        r = int(z * 4 / k) + 3; X, Y = int(x / k), int(y / k); x0, x1, y0, y1 = max(0, X - r), min(w // k, X + r), max(0, Y - r), min(h // k, Y + r)
        if x0 >= x1 or y0 >= y1: continue
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32); dx, dy = xx - x / k, yy - y / k; ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang)); p = np.hypot((dx * ca + dy * sa) / (z * min(2.6, far) / k), (-dx * sa + dy * ca) / (z / k))
        L[y0:y1, x0:x1] += (np.clip((1.12 - p) / .30, 0, 1) ** 1.5)[..., None] * c
    L = cv2.resize(L, (w, h), interpolation=cv2.INTER_LINEAR); L = L + .55 * cv2.resize(cv2.GaussianBlur(cv2.resize(L, (w // 8, h // 8), interpolation=cv2.INTER_AREA), (0, 0), 3), (w, h)); L *= (wall(src, name) * a)[..., None]
    b = lin(im / 255); return 255 * srgb(np.clip(b * (1 + 2.2 * L) + .20 * L, 0, 1))


def dial(i, t, s):
    _, f, l = K.WISH[(K.FIRST + i) % L]; return bare(f, K.tm(K.CLOCK + t), 0, s, (('look', l),), '2026-06-17', False)[..., :3]


def screen(t, s):
    """What is behind the glass: the face that is here, and the next one that comes from above. What is fast is soft."""
    a, b = turn(t), turn(t - .3 / FPS); i = int(math.floor(a + 1e-6)); near = abs(a - round(a)) < .003 and abs(a - b) < .003
    if near: return dial(int(round(a)), t, s)
    G = int(s * 1.10); ims = {j: dial(j, t, s) for j in ({i, i + 1} | ({i - 1} if min(a, b) < i else set())) if j >= 0}; o = np.zeros((s, s, 3), np.float32); many = min(48, max(1, int(abs(a - b) * G / 2)))
    for u in np.linspace(0, 1, many) if many > 1 else (0,):
        p = a + (b - a) * u
        for j, im in ims.items():
            y = int(round((p - j) * G))                      # the wheel turns down
            if -s < y < s: o[max(0, y):min(s, s + y)] += im[max(0, -y):min(s, s - y)] / many
    return o


def scene(src, t, name='wheel', show=None):
    n = dark(t); s = plate(src, 0, name)[4]; d = screen(t, s) if show is None else show(s); R = []
    for k, w in ((0, 1 - n), (1, n)):
        if w <= 0: continue
        im, (x0, y0, x1, y1), base, M, s, m = plate(src, k, name); q = cv2.warpPerspective(np.dstack([d * m[..., None], m]), M, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR)
        im = im.copy(); im[y0:y1, x0:x1] = 255 * srgb(np.clip(tone(base + GLASS * q[..., :3]), 0, 1)); R.append((w, im))
    im = R[0][1] if len(R) == 1 else 255 * srgb(sum(w * lin(i / 255) for w, i in R)); return lights(im, t, src, name, n)


def look(f, src):
    t = f / FPS; s = scene(src, t); z = (.945 + .035 * ease(0, 1, (t - 3) / 9) + .055 * ease(0, 1, (t - 13.6) / 1.4) - .085 * ease(0, 1, (t - K.NAME + .1) / .8)) * (1 + .010 * hit(t)); k = z / 1.5; cy = 1096 + 9 * hit(t) + 40 * ease(0, 1, (t - K.NAME + .1) / .8)
    return cv2.warpAffine(s, np.float32([[k, 0, 540 - k * K.CX * 1.5], [0, k, cy - k * K.CY * 1.5]]), (W, H), flags=cv2.INTER_AREA if k < .8 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


def words(im, f, form):
    t, sq = f / FPS, form == 'square'; y, z = (122, 116) if sq else (424, 158); C = tuple(np.float32(INK) + (np.float32(WHITE) - np.float32(INK)) * dark(t))
    def say(s, a, b, y, z):
        if not a - .02 <= t < b: return
        def mv(i, n, u): v = (u - .014 * i) / .24; e = go(b - a - u, .14); return (.8 + .2 * back(v, 2.4)) * (1 - .15 * e), 0, 34 * (1 - out(v)) - 30 * e, out(v * 2) * (1 - e), 0
        write(im, s, 540, y, z, C, mv, t - a)
    if t < 1.5:                                             # it is there from the first picture
        def mv(i, n, u): e = go(1.5 - u, .14); return 1 - .15 * e, 0, -30 * e, 1 - e, 0
        write(im, 'Pause anywhere.', 540, y, z * .86, C, mv, t)
    say('That is your day.', 1.6, 2.98, y, z * .86)
    if 3.0 <= t < K.ASK:                                    # the wish turns with the wheel
        a, b = turn(t), turn(t - .5 / FPS)
        for j in {int(math.floor(a)) + k for k in (-1, 0, 1)}:
            d = a - j
            if j < 3 or abs(d) > .8: continue
            s = K.WISH[(K.FIRST + j) % L][0]; size = min(z, .93 * W / T.width(s, 'strong', 100, -.022) * 100); g = go(K.ASK - t, .14)
            write(im, s, 540, y, round(size), C, lambda i, n, u: (1 - .12 * min(1, abs(turn(t + u) - j)), 0, (turn(t + u) - j) * z * 1.5 - 30 * g, max(0, 1 - 1.7 * abs(turn(t + u) - j)) * (1 - g), 0), 0, span=1 / 220)
    say('Which one', K.ASK, K.NAME, y - z * .46, z * .92); say('did you get?', K.ASK + .12, K.NAME + .06, y + z * .50, z * .92)
    if t >= K.NAME:
        a = K.NAME; k = .74 if sq else 1; y = 112 if sq else 350; q = lambda d: ease(0, 1, (t - a - d) / .5)
        def mv(i, n, u): v = (u - .05 * i) / .4; return 1, 0, 40 * (1 - out(v)), out(v * 2), 0
        write(im, 'DIALED', 540, y, 128 * k, C, mv, t - a, k='mark', track=.20)
        for s, d, e, font, dl in (('Living watch faces', 74, 40, 'strong', .3), ('For watches with Wear OS 6 or later.', 138, 30, 'text', .45), ('Free to start, with in-app purchases.', 180, 30, 'text', .55)): T.line(im, s, 540, y + d * k, font, round(e * (.86 if sq else 1)), color=C, align='c', alpha=q(dl))


def both(a):
    f, src = a; im = T.bloom(look(f, src), .05, W); sq = im[475:475 + W].copy(); words(im, f, 'tall'); words(sq, f, 'square'); return [np.clip(T.grain(x, f, .9) + .5, 0, 255).astype(np.uint8) for x in (im, sq)]


def film(src, mus, dst, only=None):
    n = int(os.environ.get('CORES') or os.cpu_count()); tiles = []; small = lambda a, k: cv2.resize(a, (W // k, H // k), interpolation=cv2.INTER_AREA)
    only = only or [int(x) for x in os.environ.get('LOOK', '').split(',') if x]
    if only:
        with ProcessPoolExecutor(n) as ex:
            for f, (a, b) in zip(only, ex.map(both, [(f, src) for f in only])): jpg(os.path.join(dst, f'wheel-test-{f:04d}.jpg'), a); jpg(os.path.join(dst, f'wheel-test-{f:04d}-square.jpg'), b); tiles.append(small(a, 4))
        tiles += [np.zeros_like(tiles[0])] * (-len(tiles) % 8); return jpg(os.path.join(dst, 'wheel-sheet.jpg'), np.vstack([np.hstack(tiles[k:k + 8]) for k in range(0, len(tiles), 8)]), 90)
    # many machines share the film: PART=2/6 draws one part without loss, PART=join puts the parts together
    part = os.environ.get('PART', ''); import subprocess
    if '/' in part:
        i, m = map(int, part.split('/')); R = range(N * i // m, N * (i + 1) // m)
        P = [subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{h}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264rgb', '-qp', '0', '-preset', 'veryfast', os.path.join(dst, f'{k}-{i:02d}.mkv')], stdin=subprocess.PIPE) for k, h in (('tall', H), ('square', W))]
        with ProcessPoolExecutor(n) as ex:
            for f, im in zip(R, ex.map(both, [(f, src) for f in R], chunksize=2)):
                for q, x in zip(P, im): q.stdin.write(x.tobytes())
                if f % 10 == 0: print('drawn', f, flush=True)
        for q in P: q.stdin.close(); assert q.wait() == 0
        return
    def drawn():
        if part != 'join':
            with ProcessPoolExecutor(n) as ex: yield from ex.map(both, [(f, src) for f in range(N)], chunksize=6)
            return
        read = lambda k, h: (np.frombuffer(b, np.uint8).reshape(h, W, 3) for v in sorted(x for x in os.listdir(src) if x.startswith(k + '-') and x.endswith('.mkv')) for q in [subprocess.Popen(['ffmpeg', '-v', 'error', '-i', os.path.join(src, v), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)] for b in iter(lambda: q.stdout.read(W * h * 3), b''))
        yield from zip(read('tall', H), read('square', W))
    A, B = pipe(os.path.join(dst, 'dialed-wheel.mp4'), W, H, 'none', N / FPS), pipe(os.path.join(dst, 'wheel-square.mp4'), W, W, 'none', N / FPS); c = 0
    for f, (a, b) in enumerate(drawn()):
        A.stdin.write(a.tobytes()); B.stdin.write(b.tobytes()); c += 1
        if f == 8: jpg(os.path.join(dst, 'wheel-cover.jpg'), a, 96)
        if len(tiles) < 40 and f == round((len(tiles) + .5) * N / 40): tiles.append(small(a, 6))
    for p in (A, B): p.stdin.close(); assert p.wait() == 0
    assert c == N, c
    jpg(os.path.join(dst, 'wheel-sheet.jpg'), np.vstack([np.hstack(tiles[k:k + 10]) for k in range(0, 40, 10)]), 92); print('wheel', N, 'frames')


if __name__ == '__main__':
    import sys
    film(*sys.argv[1:4])
