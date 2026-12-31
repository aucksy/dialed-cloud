"""ads.ballkit: the still pictures of the film "The red ball", from the same still watches as the film. python ads/ballkit.py <Blender pictures> <out> [names]"""
import os, sys
import numpy as np
import shots
import ball as K, words as T, cut_ball as B, cut_closer as C
from cut_pop import ink
from cut_story import jpg
from dials import srgb

F = {w['face']: i for i, w in enumerate(K.W)}
SMALL = {}


def tex(src, k, close):
    if (k, close) not in SMALL: SMALL[k, close] = C.pyr(B.alive(src, k, when(k), close))
    return SMALL[k, close]


def when(k): w = K.W[k]; return w['land'] + .45 * (min(w['leave'], w['land'] + 1.5) - w['land'])


def pic(src, face, w, h, R, cx=None, cy=None, near=0):
    """One watch, w x h. R: the size of the dial, cx cy: its middle. near: this point of the picture lies on the way to the ball (0 the middle of the dial, 1 the ball itself)."""
    k = F[face]; o = complex(w / 2 if cx is None else cx, h / 2 if cy is None else cy) - near * R * B.place(k, when(k))
    close = max(abs(complex(x, y) - o) for x in (0, w) for y in (0, h)) < R * (K.NEAR - .02)
    im = C.room(tex(src, k, close), K.NEAR if close else K.HALF, complex(R), o, w, h)
    return T.bloom(255 * srgb(np.clip(im, 0, 1)), .05, w)


def write(a, face, rows, y, z, x=None, al='c'):
    w = a.shape[1]; z = round(min([z] + [.88 * w / T.width(s, 'strong', 100, -.022) * 100 for s in rows]))
    for i, s in enumerate(rows): T.line(a, s, w / 2 if x is None else x, y + i * z * 1.03, 'strong', z, -.022, tuple(float(v) for v in ink(K.W[F[face]]['room'])), al)


def main(src, out, only=''):
    os.makedirs(out, exist_ok=True)
    def save(name, fn):
        if only and name not in only.split(','): return
        a = fn(); jpg(os.path.join(out, name + '.jpg'), np.clip(T.grain(a, 3, .8) + .5, 0, 255).astype(np.uint8), 96); print(name, a.shape[1], a.shape[0], flush=True)
    def p(face, w, h, R, say=(), y=0, z=0, x=None, al='c', **q): a = pic(src, face, w, h, R, **q); write(a, face, say, y, z, x, al) if say else None; return a
    P = (1080, 1440)
    # post 1: follow the ball, from near to nearer, and the answer
    save('1-1', lambda: p('Knot', *P, 390, ['Follow', 'the ball.'], 170, 150, cy=850))
    save('1-2', lambda: p('DeepSix', *P, 1000, near=.8))
    save('1-3', lambda: p('Railway', *P, 1000, near=.8))
    save('1-4', lambda: p('Rope', *P, 1000, near=.8))
    save('1-5', lambda: p('EightStones', *P, 1150, near=.85))
    save('1-6', lambda: p('Knot', *P, 390, ['It was the', 'second hand.'], 170, 150, cy=850))
    # post 2: all six
    save('2-1', lambda: np.vstack([np.hstack([p(K.W[r * 2 + c]['face'], 540, 480, 160, cy=240) for c in range(2)]) for r in range(3)]))
    # post 3: a game, the ball is harder to find each time
    save('3-1', lambda: p('DeepSix', *P, 390, ['Find the ball.'], 196, 150, cy=820))
    save('3-2', lambda: p('Railway', *P, 400, ['Easy.'], 196, 150, cy=820))
    save('3-3', lambda: p('Rope', *P, 400, ['Hm.'], 196, 150, cy=820))
    save('3-4', lambda: p('EightStones', *P, 400, ['Look at the edge.'], 196, 150, cy=820))
    save('3-5', lambda: p('WinterGarden', *P, 400, ['Good luck.'], 196, 150, cy=820))
    for i, t in enumerate(('', ' with words')):
        save('google-wide' + t, lambda: p('Knot', 1200, 628, 252, ['Follow', 'the ball.'] if i else (), 290, 118, x=70, al='l', cx=860 if i else 600, cy=314))
        save('google-square' + t, lambda: p('Railway', 1200, 1200, 350 if i else 420, ['Follow the ball.'] if i else (), 200, 160, cy=700 if i else 600))
        save('google-tall' + t, lambda: p('EightStones', 1200, 1500, 420 if i else 460, ['Every second', 'rolls.'] if i else (), 170, 150, cy=900 if i else 750))
    save('story', lambda: p('Knot', 1080, 1920, 354, ['Follow', 'the ball.'], 400, 160, cy=1062))
    save('pin', lambda: p('Railway', 1000, 1500, 370, ['Follow the ball.'], 210, 150, cy=860))


if __name__ == '__main__': main(*sys.argv[1:4])
