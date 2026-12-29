"""ads.dials: draws the dial of each frame. python ads/dials.py work.json out/   -> out/<n>.png and out/index.json"""
import json, math, os, sys
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
H = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [H, os.path.join(os.path.dirname(H), 'forge')]
import numpy as np
from PIL import Image
import shots


def state(kind, name, f):
    return shots.REELS[name][0](f) if kind == 'reel' else shots.STILLS[name][0]


def lin(a): return np.where(a <= .04045, a / 12.92, ((np.maximum(a, 0) + .055) / 1.055) ** 2.4).astype(np.float32)


def srgb(a): return np.where(a <= .0031308, a * 12.92, 1.055 * np.maximum(a, 1e-9) ** (1 / 2.4) - .055).astype(np.float32)


def smooth(k): k = np.clip(k, 0, 1); return k * k * (3 - 2 * k)


def finer(size):
    """The pictures of a face are small (480). Very near, their slanted edges show steps: make them finer first, with clean edges."""
    import cv2, look as L
    if not hasattr(L.Look, 'plain'): L.Look.plain = L.Look.bitmap
    n = 2 if size <= 1300 else 3 if size <= 1900 else 4
    @lru_cache(maxsize=16)
    def big(res, name, look):
        b = L.Look.plain(look[0], name)
        k = n if max(b.shape[:2]) <= 520 else 2
        a = cv2.resize(b, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC)
        s = cv2.GaussianBlur(a, (0, 0), .62 * k)
        a = np.clip(s + 1.15 * (s - cv2.GaussianBlur(s, (0, 0), .85 * k)), 0, 1)
        a[..., :3] = np.minimum(a[..., :3], a[..., 3:4])
        return a
    L.Look.bitmap = lambda self, name: big(self.res, name, _Any(self))


class _Any(tuple):
    """Carries the drawing along without being part of the key of the cache."""
    def __new__(cls, x): return super().__new__(cls, (x,))
    def __hash__(self): return 0
    def __eq__(self, o): return True


@lru_cache(maxsize=2)
def bare(face, time, tilt, size, conf, date, dark):
    """The picture of the face as light. The two of the last dial stay in memory: in the dark only the strength changes."""
    from look import look
    if size > 900 and _fine[0] != size: finer(size); _fine[0] = size
    return lin(np.asarray(look('Lucent-' + face, time=time, tilt=tilt, size=size, conf=dict(conf), date=date, ambient=dark).convert('RGB'), np.float32) / 255)


_fine = [0]


def flowing(d, size):
    import snake
    from look import look
    if size > 900 and _fine[0] != size: finer(size); _fine[0] = size
    h, m, s = map(float, d['time'].split(':'))
    draw = lambda: np.asarray(look('Lucent-' + d['face'], time=d['time'], size=size, conf={k: str(v) for k, v in d['conf'].items()}, date=d['date']).convert('RGB'), np.float32) / 255
    return lin(snake.dial(h * 3600 + m * 60 + s, d['flow'], size, draw))


def glowing(d, size):
    """The dial of a story, as light (linear): the picture of the day in the light of the lamp, and the paint that glows by itself.
    What glows, and its colour, is the always-on picture of the face. The glow also lies softly on the dial round it, as with real paint."""
    import cv2
    raw = lambda dark: bare(d['face'], d['time'], d['tilt'], size, tuple(sorted((k, str(v)) for k, v in d['conf'].items())), d['date'], dark)
    if d.get('flow') is not None: raw = lambda dark: flowing(d, size)      # the time runs fast: the snake as one long skin
    out = np.zeros((size, size, 3), np.float32)
    day = raw(False) if d['day'] > 0 or (d['lume'] > 0 and d['near'] > 0) else None
    if d['day'] > 0:
        lit = day * np.array(d['tint'], np.float32) * d['day']
        out += lit * lamplight(day, d['pool'], size)[..., None] if d.get('pool') else lit
    if d['lume'] > 0:
        a = raw(True)
        top = a.max(2)
        p = np.ones_like(top)
        if d.get('paint'):                        # only what has the colour of the paint is paint: not the small dials, not the metal
            c = np.array(shots.hexc(d['paint']), np.float32); u = c - c.mean(); w = float(u @ u) ** .5; u /= w
            p = smooth((((a - a.mean(2, keepdims=True)) @ u) / (top + .004) / (w / c.max()) - .30) / .35)
        y, x = np.mgrid[:size, :size].astype(np.float32)
        r = np.hypot(x - size / 2, y - size / 2) / (size / 2)
        s = d['spread']                           # it wakes in the middle and runs out to the marks
        k = smooth(d['lume'] * (1 + s) - s * r)[..., None] if d['lume'] < 1 else 1.0
        L = a * p[..., None]
        core = np.clip(cv2.GaussianBlur(p * (top > .02), (0, 0), size * .0032) * 2 - 1, 0, 1)[..., None] if d.get('paint') else .5
        glow = L * (.62 + .55 * core) + a * (1 - p[..., None]) * d['rest'] * smooth(np.float32(d['lume'] * 1.6 - .6))
        L = L * k
        q = cv2.resize(L, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA)
        b = [cv2.resize(cv2.GaussianBlur(q, (0, 0), size / 4 * v), (size, size), interpolation=cv2.INTER_LINEAR) for v in (.007, .020, .060)]
        out += glow * k + d['halo'] * (.20 * b[0] + .16 * b[1] + .07 * b[2])
        if d['near'] > 0: out += d['near'] * day * (.9 * b[1] + 1.6 * b[2])
        r = np.clip((1 - r) * size / 2, 0, 1)[..., None]
        out *= r
    return out


def lamplight(day, p, size):
    """One lamp that stands low beside the dial. Its light lies on it as a pool, and it grazes: each thread, stitch and button gets a bright side and a dark side.
    The height is read from the picture itself (what is light stands up). p: x y (the middle of the pool), size, dark (what is left outside), graze, from (degrees, where the lamp stands), threads."""
    import cv2
    g = srgb(day.mean(2))
    y, x = np.mgrid[:size, :size].astype(np.float32)
    x, y = x / (size / 2) - 1, 1 - y / (size / 2)
    a = math.radians(p['from']); lx, ly = math.cos(a), math.sin(a)
    e = 0
    for s, w in ((.0011, .55), (.0026, .75), (.0065, .55)):          # thread, stitch, fold
        b = cv2.GaussianBlur(g, (0, 0), size * s)
        gx, gy = cv2.Sobel(b, cv2.CV_32F, 1, 0, ksize=3), -cv2.Sobel(b, cv2.CV_32F, 0, 1, ksize=3)
        e = e - w * (gx * lx + gy * ly) * (size * s) * .30      # the side that looks to the lamp is bright
    if p.get('round', 0) > 0:           # a flat thing on a black dial (the head of a snake, a leaf) becomes round: bright to the lamp, dark away from it
        m = smooth((g - .10) / .16)
        dome = 0
        for s, w in ((.0085, .8), (.019, 1.0)):
            b = cv2.GaussianBlur(cv2.resize(m, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA), (0, 0), size / 4 * s)
            dome = dome - w * (cv2.Sobel(b, cv2.CV_32F, 1, 0, ksize=3) * lx - cv2.Sobel(b, cv2.CV_32F, 0, 1, ksize=3) * ly) * (size / 4 * s) * .30
        e = e + p['round'] * np.clip(cv2.resize(dome, (size, size), interpolation=cv2.INTER_LINEAR), -.75, .9)
    if p['threads'] > 0:                # the picture of a cloth is small: very near we see the fine threads that it cannot hold
        u, v = x * 480 / 2, y * 480 / 2
        n = cv2.resize(np.random.default_rng(5).normal(0, 1, (240, 240)).astype(np.float32), (size, size), interpolation=cv2.INTER_CUBIC)
        t = np.sin((u + v) * 2.9 + n * 1.1) * .6 + np.sin((u - v) * 1.45 + n * 1.7) * .4
        cloth = np.clip((g - .05) / .25, 0, 1) * smooth((cv2.GaussianBlur(np.abs(g - cv2.GaussianBlur(g, (0, 0), size * .003)), (0, 0), size * .010) - .025) / .035)      # smooth metal and buttons have none
        e = e + p['threads'] * .16 * t * cloth
    r = np.hypot(x - p['x'], y - p['y'])
    pool = p['dark'] + (1 - p['dark']) * np.exp(-(r / p['size']) ** 2)
    return np.clip(pool * (1 + p['graze'] * np.clip(e, -.8, 1.6)), 0, 3)


def save(p, a):
    """16 bit: the dark has many fine steps."""
    import cv2
    a = srgb(np.clip(a, 0, 1))
    cv2.imwrite(p, cv2.cvtColor(np.uint16(a * 65535 + .5), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_PNG_COMPRESSION, 1])


def one(a):
    from look import look
    n, (d, size), out = a
    if 'lume' in d:           # a story
        im = glowing(d, size)
        if d.get('from'):
            y, x = np.mgrid[:size, :size]
            m = smooth((d['open'] * 1.16 - np.hypot(x - size / 2, y - size / 2) / (size / 2)) / .16)[..., None].astype(np.float32)
            im = im * m + glowing({**d, **d['from'], 'from': None}, size) * (1 - m)
        p = os.path.join(out, f'{n}.png')
        save(p, im)
        return n, p, [0.0, 0.0, 0.0]
    raw = lambda face, conf, dark=False: look('Lucent-' + face, time=d['time'], tilt=d['tilt'], size=size, conf={k: str(v) for k, v in conf.items()}, date=d.get('date', '2026-06-17'), ambient=dark or bool(d.get('ambient')))
    def draw(face, conf, dark=False):
        im = raw(face, conf, dark)
        if not dark: return im
        a = np.asarray(im.convert('RGB'), np.float32); y, x = np.mgrid[:size, :size]      # in the dark only the paint shines at the edge, not a bit of the metal ring
        edge = np.clip((np.hypot(x - size / 2, y - size / 2) / (size / 2) - .74) / .02, 0, 1); green = np.clip((a[..., 1] - np.maximum(a[..., 0], a[..., 2]) * 1.02 - 2) / 6, 0, 1)
        return Image.fromarray(np.uint8(a * (1 - edge * (1 - green))[..., None] + .5))
    k = d.get('night', 0)      # the light goes out: the always-on picture of the face comes through
    im = draw(d['face'], d['conf'], k >= 1)
    if 0 < k < 1:
        im = Image.fromarray(np.uint8(np.asarray(im.convert('RGB'), np.float32) * (1 - k) + np.asarray(draw(d['face'], d['conf'], True).convert('RGB'), np.float32) * k + .5))
    if d.get('from'):      # the new face opens from the middle, like an iris
        old, k = draw(d['from'][0], d['from'][1]), d['open']
        y, x = np.mgrid[:size, :size]
        r = np.hypot(x - size / 2, y - size / 2) / (size / 2)
        m = np.clip((k * 1.16 - r) / 0.16, 0, 1)[..., None]
        m = m * m * (3 - 2 * m)
        im = Image.fromarray(np.uint8(np.asarray(im.convert('RGB'), np.float32) * m + np.asarray(old.convert('RGB'), np.float32) * (1 - m) + .5))
    p = os.path.join(out, f'{n}.png')
    im.save(p, compress_level=1)
    v = np.asarray(im, np.float32)[: int(size * 0.55), int(size * .2): int(size * .8)] / 255   # the sky: the upper half
    return n, p, [float(c) for c in (v ** 2.2).mean((0, 1))]


TAKES = os.path.join(os.path.dirname(H), 'takes')
_J, marks = {}, {}


def page(a):
    """One picture of the real app (app/src/test/.../FilmTest.kt), ready for the glass of the phone."""
    import cv2
    p, out = a
    take, n = p['take'], int(p['n'])
    if take not in _J:
        rows = json.load(open(os.path.join(TAKES, take + '.json')))
        _J[take], marks[take] = {r['n']: r for r in rows if 't' in r}, [r for r in rows if 'mark' in r]
    J = _J[take]
    im = cv2.cvtColor(cv2.imread(os.path.join(TAKES, f'{take}-{n:04d}.jpg')), cv2.COLOR_BGR2RGB).astype(np.float32)
    h, w = im.shape[:2]
    for x0, y0, x1, y1, word in J[n]['hide']:          # words about money, and numbers that change: the light of the page closes over them
        l, v = {'Unlocked': (96, 10), 'New': (34, 14)}.get(word, (16, 8))
        x0, y0, x1, y1 = max(4, x0 - l), max(0, y0 - v), min(w - 5, x1 + (34 if word == 'New' else 12)), min(h, y1 + v)
        if x1 <= x0 or y1 <= y0: continue
        a, b = im[y0:y1, x0 - 4:x0].mean(1, keepdims=True), im[y0:y1, x1:x1 + 4].mean(1, keepdims=True)
        k = np.linspace(0, 1, x1 - x0, dtype=np.float32)[None, :, None]
        im[y0:y1, x0:x1] = a * (1 - k) + b * k
    done = next((r['n'] for r in marks[take] if r['mark'] == 'done'), 1 << 30)
    if take == 'path' and n >= done:                    # "You have worn 0 of ..." and its marks
        y0, y1, x0, x1 = 1700, 1850, 300, 936
        k = np.linspace(0, 1, x1 - x0, dtype=np.float32)[None, :, None]
        im[y0:y1, x0:x1] = im[y0:y1, x0 - 6:x0].mean(1, keepdims=True) * (1 - k) + im[y0:y1, x1:x1 + 6].mean(1, keepdims=True) * k
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    # the touch: a soft light where the finger is, that goes out when it lifts
    for back in range(0, 13):
        r = J.get(n - back)
        if r and r['finger']:
            i = 0
            while J.get(n - back - i, {}).get('finger') and i < 6: i += 1
            k, R = (i / 6 if back == 0 else 1 - back / 13), 62 + 5.5 * back
            d = np.hypot(x - r['finger'][0], y - r['finger'][1])
            m = (0.30 * np.clip((R - d) / 5, 0, 1) + 0.42 * np.exp(-((d - R) / 4.5) ** 2) + 0.16 * np.exp(-(d / (R * 1.7)) ** 2)) * k
            im = im * (1 - m[..., None]) + np.array((255, 246, 230), np.float32) * m[..., None]
            break
    c = p.get('gone', 0)                       # the dial has left the glass
    if c > 0:
        d = np.hypot(x - w / 2, y - 786.5)
        im *= (1 - c * np.clip((392 - d) / 6, 0, 1))[..., None]
    c = p.get('dark', 0)
    if c > 0: im *= 1 - c
    m = np.clip(18 - np.hypot(x - w / 2, y - 60), 0, 1)[..., None]      # the small camera
    im = im * (1 - m) + np.array((3, 3, 4), np.float32) * m
    q = os.path.join(out, f"page-{abs(hash(json.dumps(p, sort_keys=True)))}-{take}-{n}.png")
    cv2.imwrite(q, cv2.cvtColor(np.clip(im + .5, 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_PNG_COMPRESSION, 1])
    return q


if __name__ == '__main__':
    work, out = json.load(open(sys.argv[1])), os.path.abspath(sys.argv[2])
    os.makedirs(out, exist_ok=True)
    seen, todo, idx, pages = {}, [], {}, {}
    for w in work:
        st = state(*w)
        if st.get('phone'):
            pages['/'.join(map(str, w))] = {k: st['phone'][k] for k in ('take', 'n', 'gone', 'dark') if k in st['phone']}
        if st['dial'] is None: continue
        key = json.dumps([st['dial'], st['size']], sort_keys=True)
        if key not in seen:
            seen[key] = len(todo)
            todo.append((len(todo), (st['dial'], st['size']), out))
        idx['/'.join(map(str, w))] = seen[key]
    with ProcessPoolExecutor(os.cpu_count()) as ex:
        res = {n: (p, c) for n, p, c in ex.map(one, todo)}
        shown = dict(zip(pages, ex.map(page, [(p, out) for p in pages.values()])))
    json.dump({'/'.join(map(str, w)): [*(res[idx[k]] if k in idx else (None, [0, 0, 0])), shown.get(k)] for w in work for k in ['/'.join(map(str, w))]}, open(os.path.join(out, 'index.json'), 'w'))
    print(len(work), 'frames,', len(todo), 'dials')
