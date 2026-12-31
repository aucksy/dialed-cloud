"""ads.closerkit: the still pictures of the day "Look closer", from the same still watches as the film. python ads/closerkit.py <still pictures> <out> [names]"""
import cmath, math, os, sys
import cv2
import numpy as np
import shots
import closer as K, words as T, cut_closer as C
from cut_pop import ink
from cut_story import jpg
from dials import srgb

F = {w['face']: i for i, w in enumerate(K.W)}; T0 = lambda k: K.W[k]['at'] + .35
SMALL = {}


def tex(src, k, close):
    if (k, close) not in SMALL: SMALL[k, close] = C.pyr(C.alive(src, k, T0(k), close))
    return SMALL[k, close]


def view(src, k, A, B, w, h):
    close = max(abs(complex(x, y) - B) for x in (0, w) for y in (0, h)) < abs(A) * (K.NEAR - .02); return C.room(tex(src, k, close), K.NEAR if close else K.HALF, A, B, w, h)


def pic(src, face, w, h, R, cx=None, cy=None, turn=0, deep=0, mid=None):
    """One watch, w x h. R: the size of the dial, cx cy: its middle, deep: how many rooms stand open in it. mid: the middle of the picture is the small round thing."""
    k = F[face]; A = R * cmath.exp(1j * math.radians(turn)); B = complex(w / 2 if cx is None else cx, h / 2 if cy is None else cy); c, r = C.hole(k)
    if mid: B = B - A * c
    def inner(k, A, B, deep):
        im = view(src, k, A, B, w, h)
        if deep:
            c, r = C.hole(k); rad = abs(A) * r; D = A * c + B; i = inner((k + 1) % K.N, A * r / K.WIN * cmath.exp(1j * math.radians(K.W[k]['roll'])), D, deep - 1); x, y = C.grid(w, h); dx, dy = x - D.real, y - D.imag; q = np.sqrt(dx * dx + dy * dy); rim = max(1.2, .03 * rad); side = (-dx * .6 - dy * .8) / (q + 1e-3)
            m = np.clip(rad - q + .5, 0, 1); mr = np.clip(rad + rim - q + .5, 0, 1); d = (rad - q) / rad; sh = np.clip(1 - d / (.10 + .10 * np.clip(side, 0, 1)), 0, 1); sh = sh * np.sqrt(sh) * (.42 + .30 * side); ring = (.50 - .34 * side + .30 * np.clip(-side, 0, 1) ** 3)[..., None] * np.float32((1., .93, .84))
            im = im * (1 - mr[..., None]) + (ring * (1 - m[..., None]) + i * ((1 - sh) * m)[..., None]) * mr[..., None]
        return im
    return T.bloom(255 * srgb(np.clip(inner(k, A, B, deep), 0, 1)), .05, w)


def write(a, face, rows, y, z, x=None, al='c', col=None):
    w = a.shape[1]; z = round(min([z] + [.88 * w / T.width(s, 'strong', 100, -.022) * 100 for s in rows]))
    for i, s in enumerate(rows): T.line(a, s, w / 2 if x is None else x, y + i * z * 1.03, 'strong', z, -.022, tuple(float(v) for v in (col or ink(K.W[F[face]]['room']))), al)


def main(src, out, only=''):
    os.makedirs(out, exist_ok=True)
    def save(name, fn):
        if only and name not in only.split(','): return
        a = fn(); jpg(os.path.join(out, name + '.jpg'), np.clip(T.grain(a, 3, .8) + .5, 0, 255).astype(np.uint8), 96); print(name, a.shape[1], a.shape[0], flush=True)
    def p(face, w, h, R, say=(), y=0, z=0, x=None, al='c', col=None, **q): a = pic(src, face, w, h, R, **q); write(a, face, say, y, z, x, al, col) if say else None; return a
    save('1-1', lambda: p('FrontDesk', 1080, 1440, 390, ['Take the white key.'], 206, 150, cy=820))
    save('1-2', lambda: p('FrontDesk', 1080, 1440, 1000, cx=540, cy=720, deep=1, turn=-8, mid=True))
    save('1-3', lambda: p('FrontDesk', 1080, 1440, 5000, cx=540, cy=720, deep=1, turn=-20, mid=True))
    save('1-4', lambda: p('Railway', 1080, 1440, 390, ['Another watch.'], 196, 150, cy=820))
    save('1-5', lambda: p('Railway', 1080, 1440, 2900, cx=540, cy=720, deep=1, turn=14, mid=True))
    save('1-6', lambda: p('WindRose', 1080, 1440, 390, ['And another.'], 196, 150, cy=820, col=(255, 255, 255)))
    save('2-1', lambda: np.vstack([np.hstack([p(K.W[r * 3 + c]['face'], 360, 480, 138, cy=240) for c in range(3)]) for r in range(3)]))
    save('3-1', lambda: p('NightSky', 1080, 1440, 440, deep=1))
    for i, t in enumerate(('', ' with words')):
        save('google-wide' + t, lambda: p('FrontDesk', 1200, 628, 252, ['Look', 'closer.'] if i else (), 290, 128, x=80, al='l', cx=850, cy=314))
        save('google-square' + t, lambda: p('DeepSix', 1200, 1200, 350 if i else 420, ['Look closer.'] if i else (), 200, 170, cy=700 if i else 600))
        save('google-tall' + t, lambda: p('NightSky', 1200, 1500, 420 if i else 460, ['Full moon?'] if i else (), 240, 200, cy=870 if i else 750))
    save('story', lambda: p('DeepSix', 1080, 1920, 354, ['Look closer.'], 430, 168, cy=1062, deep=1))
    save('pin', lambda: p('Cupola', 1000, 1500, 370, ['Look closer.'], 210, 160, cy=860))


if __name__ == '__main__': main(*sys.argv[1:4])
