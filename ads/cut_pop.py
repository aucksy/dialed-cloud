"""ads.cut_pop: the bright film. The pictures of ads/pop.py + big words that move like what they say + the wall of nine rooms + the last card.
Out: dialed-pop.mp4, pop-square.mp4, pop-cover.jpg, pop-sheet.jpg. Pictures that are missing (a test) become flat colour, and only the moments that are there are written."""
import math, os
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
import cv2
import numpy as np
import shots
import pop as P, words as T
from cut_story import pipe, jpg
from shots import ease

W, H, FPS, N, STILL = 1080, 1920, 30, 585, 540
CX, CY = 540, 1063                       # the middle of the watch
INK, WHITE = (26, 20, 17), (255, 252, 246)
TW, TH = P.SIZE['popt']
HOOK = ('How do you', 'feel today?')
WORDS = [(60, 90, 'Fast.'), (90, 120, 'Fancy.'), (120, 150, 'Fluffy.'), (150, 180, 'Floaty.'), (180, 210, 'Fierce.'), (210, 240, 'Funky.'), (255, 298, 'Duck.'), (420, 450, 'One tap.'), (450, 482, 'New mood.')]
OUT, IN, TAP, NOTE = (299, 314), (407, 420), 405, 338          # the camera goes back; it goes in; the finger; the tile with words


def rgb(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
def ink(room): r, g, b = rgb(room); return WHITE if .30 * r + .59 * g + .11 * b < 128 else INK
def back(u, k=1.9): u = min(1., max(0., u)) - 1; return 1 + (k + 1) * u ** 3 + k * u * u
def out(u, k=3): return 1 - (1 - min(1., max(0., u))) ** k


# ---------- letters that can grow, turn and jump ----------
@lru_cache(None)
def glyph(k, size, ch):
    f = T.font(k, size); a, d = f.getmetrics(); g = T.glyph(k, size, ch); return cv2.resize(g, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA), a / 2


def write(img, text, x, y, size, color, move, t, k='strong', track=-.022, align='c', span=1 / 60):
    """move(i, n, t) -> scale, dx, dy, alpha, angle. Many looks inside one picture: what is fast is soft."""
    Q, place = 2, T.places(text, k, size, track)
    w0 = place[1] / T.S; x0 = x - (w0 / 2 if align == 'c' else 0); n = len(text)
    top, bot = int(max(0, y - size * 1.7)), int(min(img.shape[0], y + size * .9)); hh = bot - top
    if hh <= 0: return
    acc = np.zeros((hh * Q, img.shape[1] * Q), np.float32); f = T.font(k, size)
    a, b = move(0, n, t - span), move(0, n, t + span); far = abs(a[1] - b[1]) + abs(a[2] - b[2]) + abs(a[0] - b[0]) * size + abs(a[4] - b[4]) * size / 90; many = min(25, max(3, int(far / 4)))
    for s in np.linspace(-1, 1, many):
        m = np.zeros_like(acc)
        for i, ch in enumerate(text):
            if ch == ' ': continue
            z, dx, dy, al, an = move(i, n, t + s * span)
            if al <= 0 or z <= .02: continue
            g, base = glyph(k, size, ch); wide = f.getlength(ch) / T.S
            px, py = x0 + place[0][i] / T.S + wide / 2 + dx, y - size * .36 + dy          # it turns and grows about its own middle
            c, q = math.cos(math.radians(an)) * z, math.sin(math.radians(an)) * z
            gx, gy = g.shape[1] / 2, base - size * .36 * Q
            M = np.float32([[c, -q, px * Q - c * gx + q * gy], [q, c, (py - top) * Q - q * gx - c * gy]])
            np.maximum(m, cv2.warpAffine(g, M, (m.shape[1], m.shape[0]), flags=cv2.INTER_LINEAR) * min(1., al), out=m)
        acc += m / many
    a = cv2.resize(acc, (img.shape[1], hh), interpolation=cv2.INTER_AREA)[..., None]
    img[top:bot] = img[top:bot] * (1 - a) + np.array(color, np.float32) * a


def go(v, d=.12): return out(1 - v / d, 2) if v < d else 0.      # the last moment of a word: 0 .. 1


def mood(word, L):
    """How this word moves. L = how long it is there, in seconds."""
    def fast(i, n, t):
        e = go(L - t, .15); return 1, -1150 * math.exp(-max(0, t) * 15) + 1300 * e ** 1.6, 0, 1 if t > -.02 else 0, 0
    def fancy(i, n, t):
        u = (t - .055 * i) / .30; e = go(L - t); return back(u, 1.4) * (1 - .3 * e), 0, 46 * (1 - out(u)) - 40 * e, out(u * 2) * (1 - e), -38 * (1 - out(u, 2.4)) * (1 if i % 2 else -1)
    def fluffy(i, n, t):
        u = (t - .028 * i) / .34; e = go(L - t); return (.25 + .75 * back(u, 3.6)) * (1 + .035 * math.sin(t * 9 + i)) * (1 - .4 * e), 0, 0, out(u * 3) * (1 - e), 0
    def floaty(i, n, t):
        u = (t - .03 * i) / .42; e = go(L - t, .16); return 1, 0, 90 * (1 - out(u)) + 17 * math.sin(6.6 * t - i * .8) * out(u) - 70 * e, out(u * 1.5) * (1 - e), 3 * math.sin(5 * t + i)
    def fierce(i, n, t):
        k = math.exp(-max(0, t) * 24); s = math.exp(-max(0, t - .06) * 13) * (t > .06); e = go(L - t); return (1 + 1.1 * k) * (1 + .25 * e), (i - (n - 1) / 2) * 120 * k + 13 * s * math.sin(t * 118), 8 * s * math.cos(t * 97), min(1, (t + .02) / .05) * (1 - e), 0
    def funky(i, n, t):
        b = t / .25; j = math.floor(b); q = out((b - j) * 2.2, 3); a, c = (1 if (i + j) % 2 else -1), (1 if (i + j - 1) % 2 else -1); h = c + (a - c) * q; h = h if j > 0 else a * q; e = go(L - t)
        return back(t / .2, 1.6) * (1 - .3 * e), 0, 21 * h, (1 - e) * (t > 0), 6.5 * h
    def duck(i, n, t):
        h = sum(math.sin(min(1, max(0, (t - a) / .2)) * math.pi) for a in (0.02, .77)); e = go(L - t, .1); return 1 + .05 * h, 0, -20 * h, (t > -.005) * (1 - e), (5 if i % 2 else -5) * h      # it is just there; it hops when it squeaks
    def tap(i, n, t):
        u = (t - (.0 if i < 3 else .09)) / .2; e = go(L - t); return .6 + .4 * back(u, 2.6), 0, 0, out(u * 3) * (1 - e), 0
    def new(i, n, t):
        u = (t - .022 * i) / .3; e = go(L - t, .16); return 1, 0, 150 * (1 - back(u, 1.5)) - 90 * e, out(u * 2.5) * (1 - e), 0
    return dict(fast=fast, fancy=fancy, fluffy=fluffy, floaty=floaty, fierce=fierce, funky=funky, duck=duck, one=tap, new=new)[word.split('.')[0].split()[0].lower()]


# ---------- pictures ----------
def room(f):
    if f < 60: return next(r[3] for r in reversed(P.NEAR) if r[0] <= f)
    rows = P.MAIN if f < 330 else P.WALL[P.PICK] + [P.END]
    return next((r[3] for r in reversed(rows) if r[0] <= f), rows[0][3])


def read(src, name, n, size, col):
    p = os.path.join(src, f'{name}-{n:04d}.png')
    if not os.path.exists(p): return np.full((size[1], size[0], 3), rgb(col), np.float32)
    im = cv2.cvtColor(cv2.imread(p), cv2.COLOR_BGR2RGB)
    return (cv2.resize(im, size, interpolation=cv2.INTER_CUBIC) if im.shape[1] != size[0] else im).astype(np.float32)


def note(c, f, x, y):
    """The tile that speaks. Its paper grows from the middle, then one line on each beat."""
    u = (f - NOTE) / 8
    if u <= 0: return
    part = c[y:y + TH, x:x + TW]; q = out(u, 2.2) * 460
    yy, xx = np.ogrid[:TH, :TW]; a = np.clip(q - np.hypot(xx - TW / 2, yy - TH / 2), 0, 1)[..., None].astype(np.float32)
    part[:] = part * (1 - a) + np.array((255, 247, 232), np.float32) * a
    for j, (g, s) in enumerate(((345, 'A face'), (352, 'for every'), (360, 'mood.'))):
        def mv(i, n, t):
            v = (t - .012 * i) / .24; return .7 + .3 * back(v, 2.2), 0, 34 * (1 - out(v)), out(v * 2.5), 0
        write(part, s, 40, 330 + j * 92, 84, INK, mv, (f - g) / FPS, align='l')


def wall(src, f, size=(W, H)):
    """Nine rooms. The camera goes back from the middle one, or into the one that is touched."""
    c = np.zeros((TH * 3, TW * 3, 3), np.float32)
    for p in range(9):
        y, x = p // 3 * TH, p % 3 * TW
        if p == 4 and f >= NOTE + 8: continue
        c[y:y + TH, x:x + TW] = read(src, 'popt', f * 10 + p, (TW, TH), next(r[3] for r in reversed(P.WALL[p]) if r[0] <= f))
    note(c, f, TW, TH)
    at = P.PICK
    if f >= TAP - 12:                    # a finger: a soft round spot, then a ring
        px, py = (at % 3 + .5) * TW, (at // 3 + .5) * TH + 26; yy, xx = np.ogrid[:c.shape[0], :c.shape[1]]; d = np.hypot(xx - px, yy - py).astype(np.float32)
        u = (f - TAP) / 12; r = 58 * back((f - TAP + 12) / 8, 1.5) * (1 - .22 * math.exp(-((f - TAP) / 2.2) ** 2)); a = .42 * np.clip(r - d, 0, 1) * (1 - ease(0, 1, u))
        if u > 0: a = np.maximum(a, np.clip(9 * (1 - u) + 1 - np.abs(d - 58 - 210 * out(u)), 0, 1) * .9 * (1 - u))
        c = c * (1 - a[..., None]) + 255 * a[..., None]
    big = None
    if f < 312: big = (4, read(src, 'pop', f, (W, H), P.MAIN[-1][3]))
    elif f >= 404: big = (at, read(src, 'pop', f, (W, H), room(f)))
    def zoom(g):
        if g < 360: u, fx, fy = 1 - out((g - OUT[0]) / (OUT[1] - OUT[0]), 3.2), .5, .5
        else: u, fx, fy = min(1., max(0., (g - IN[0]) / (IN[1] - IN[0]))) ** 2.3, 1., .5
        return 3 ** u, fx * W, fy * H
    fast = abs(math.log(zoom(f + .5)[0] / zoom(f - .5)[0]))
    acc = np.zeros((H, W, 3), np.float32); S = np.linspace(-.28, .28, min(21, 3 + int(fast * 90))) if fast > 1e-4 else (0.,)
    for s in S:
        z, fx, fy = zoom(f + s); k = z * W / (3 * TW)
        im = cv2.warpAffine(c, np.float32([[k, 0, fx - fx * z], [0, k, fy - fy * z]]), (W, H), flags=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        if big and z > 1.3:
            p, b = big; k = z / 3; tx, ty = p % 3 * W / 3 * z + fx - fx * z, p // 3 * H / 3 * z + fy - fy * z
            M = np.float32([[k, 0, tx], [0, k, ty]]); w = min(1., (z - 1.3) / .7)
            q = cv2.warpAffine(np.dstack([b, np.ones((H, W), np.float32)]), M, (W, H), flags=cv2.INTER_LINEAR); a = q[..., 3:] * w; im = im * (1 - a) + q[..., :3] * w
        acc += im / len(S)
    return np.clip(acc, 0, 255)


# ---------- words on the picture ----------
def words(img, f, form):
    t, sq = f / FPS, form == 'square'
    if f < 60:
        z = 118 if sq else 154; y = 150 if sq else 372
        for j, s in enumerate(HOOK):
            def mv(i, n, u):
                v = (u - .016 * i) / .26; e = go(2.14 - .25 * j - u, .10); return .75 + .25 * back(v, 2.2), 0, 60 * (1 - out(v)), out(v * 2.5) * (1 - e), 0
            write(img, s, 540, y + j * z * 1.04, z, ink(room(f)), mv, t + .12 - .25 * j)
    for a, b, s in WORDS:
        if a - 1 <= f < b:
            z = 200 if len(s) < 8 else 186; z = z * .80 if sq else z * 1.12
            z = min(z, 900 / T.width(s, 'strong', 100, -.022) * 100)
            write(img, s, 540, 176 if sq else 500, round(z), ink(room(max(a, f))), mood(s, (b - a) / FPS), t - a / FPS)
    a = 490 / FPS
    if t >= a - .1:                      # the last card
        y = 660 if sq else 1108; col = WHITE; q = lambda d: ease(0, 1, (t - a - d) / .5); k = 1 if not sq else .82
        def mv(i, n, u):
            v = (u - .045 * i) / .36; return 1, 0, 54 * (1 - out(v)), out(v * 2), 0
        write(img, 'DIALED', 540 + 13, y, 128 * k, col, mv, t - a, k='mark', track=.20)
        T.line(img, 'Living watch faces', 540, y + 74 * k, 'strong', 40 * k, .02, col, alpha=q(.35))
        T.line(img, 'For watches with Wear OS 6 or later.', 540, y + 138 * k, 'text', 30 * k, .02, col, alpha=.92 * q(.6))
        T.line(img, 'Free to start, with in-app purchases.', 540, y + 180 * k, 'text', 30 * k, .02, col, alpha=.92 * q(.7))


def both(a):
    f, src = a
    im = wall(src, f) if P.W1 <= f < P.LAND else read(src, 'pop', min(f, STILL - 1), (W, H), room(f))
    im = T.bloom(im, .06, W)
    up = ease(0, 1, (f - P.UP) / 26); y0 = int(round((CY - 540 - 96) * (1 - up) + (652 - 330) * up)) if f >= 60 else 420
    if f >= P.W1: y0 = int(round(y0 + (420 - y0) * (1 - ease(0, 1, (f - IN[0]) / 13)) * ease(0, 1, (f - P.W1) / 13)))
    if up > 0:                           # on the last card the strap melts into the wall: a quiet place for the words
        k = np.clip((np.arange(H, dtype=np.float32) - 985) / 260, 0, 1); k = (k * k * (3 - 2 * k) * up)[:, None, None]; im = im * (1 - k) + cv2.GaussianBlur(im[:, 30:90].mean(1), (1, 61), 20).reshape(H, 1, 3) * k
    sq = im[y0:y0 + W].copy()
    words(im, f, 'tall'); words(sq, f, 'square')
    return [np.clip(T.grain(x, f, .9) + .5, 0, 255).astype(np.uint8) for x in (im, sq)]


def cover(src, out):
    im = T.bloom(read(src, 'pop', 285, (W, H), P.YELLOW), .06, W); still = lambda i, n, t: (1, 0, 0, 1, 0)
    for j, s in enumerate(HOOK): write(im, s, 540, 440 + j * 168, 162, INK, still, 0)
    write(im, 'DIALED', 553, 1610, 74, INK, still, 0, k='mark', track=.24)
    jpg(os.path.join(out, 'pop-cover.jpg'), np.clip(T.grain(im, 3, .9) + .5, 0, 255).astype(np.uint8), 96)


def film(src, mus, out):
    there = lambda f: all(os.path.exists(os.path.join(src, f'popt-{f * 10 + p:04d}.png')) for p in range(9) if f * 10 + p in P.TILES) if P.W1 <= f < P.LAND else os.path.exists(os.path.join(src, f'pop-{f:04d}.png'))
    have = [f for f in range(STILL) if there(f) or f in {int(x) for x in os.environ.get('LOOK', '').split(',') if x}]
    ready = all(os.path.exists(os.path.join(src, f'pop-{f:04d}.png')) for f in P.FULL) and all(os.path.exists(os.path.join(src, f'popt-{g:04d}.png')) for g in P.TILES)
    n = int(os.environ.get('CORES') or os.cpu_count()); cover(src, out); tiles = []; small = lambda a, k: cv2.resize(a, (W // k, H // k), interpolation=cv2.INTER_AREA)
    if not ready:
        with ProcessPoolExecutor(n) as ex:
            for f, (a, b) in zip(have, ex.map(both, [(f, src) for f in have])):
                jpg(os.path.join(out, f'pop-test-{f:04d}.jpg'), a); jpg(os.path.join(out, f'pop-test-{f:04d}-square.jpg'), b)
                a = small(a, 4); cv2.putText(a, f'{f / FPS:.2f}', (6, 16), 0, .45, (20, 20, 20), 1, cv2.LINE_AA); tiles.append(a)
        tiles += [np.zeros_like(tiles[0])] * (-len(tiles) % 8)
        jpg(os.path.join(out, 'pop-sheet.jpg'), np.vstack([np.hstack(tiles[k:k + 8]) for k in range(0, len(tiles), 8)]), 90)
        return print('pop test,', len(have), 'pictures')
    sound = os.path.join(mus, 'pop.wav')
    A, B = pipe(os.path.join(out, 'dialed-pop.mp4'), W, H, sound, N / FPS), pipe(os.path.join(out, 'pop-square.mp4'), W, W, sound, N / FPS)
    with ProcessPoolExecutor(n) as ex:
        for f, (a, b) in enumerate(ex.map(both, [(f, src) for f in range(N)], chunksize=4)):
            A.stdin.write(a.tobytes()); B.stdin.write(b.tobytes())
            if len(tiles) < 40 and f == round((len(tiles) + .5) * N / 40): tiles.append(small(a, 6))
    for p in (A, B): p.stdin.close(); assert p.wait() == 0
    jpg(os.path.join(out, 'pop-sheet.jpg'), np.vstack([np.hstack(tiles[k:k + 10]) for k in range(0, 40, 10)]), 92)
    print('pop', N, 'frames, sound:', os.path.exists(sound))


if __name__ == '__main__':
    import sys
    film(*sys.argv[1:4])
