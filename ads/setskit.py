"""ads.setskit: the picture posts of ads/sets.py. python ads/setskit.py <Blender pictures> <out> [names]"""
import os, sys
import numpy as np
import shots
import sets as K, words as T, cut_closer as C
C.K = K; C.N = 60
from cut_pop import ink
from cut_story import jpg
from dials import srgb

F = {w['face']: i for i, w in enumerate(K.W)}; SMALL = {}


def pic(src, face, w, h, R, cx=None, cy=None, at=0j):
    """One watch, w x h. R: the size of the dial, cx cy: its middle. at: this point of the dial (x, y down, the dial is 1) goes to the middle of the picture instead."""
    k = F[face]; o = complex(w / 2 if cx is None else cx, h / 2 if cy is None else cy) - R * at; close = max(abs(complex(x, y) - o) for x in (0, w) for y in (0, h)) < R * (K.NEAR - .02)
    if (k, close) not in SMALL: SMALL[k, close] = C.pyr(C.alive(src, k, 0, close))
    return T.bloom(255 * srgb(np.clip(C.room(SMALL[k, close], K.NEAR if close else K.HALF, complex(R), o, w, h), 0, 1)), .05, w)


def main(src, out, only=''):
    C.arrive = lambda k: 0; os.makedirs(out, exist_ok=True)
    def p(name, face, rows=(), R=395, z=150, **q):
        if only and name not in only.split(','): return
        w, h = 1080, 1440; a = pic(src, face, w, h, R, **(q or dict(cy=(850 if len(rows) > 1 else 820) if rows else 720)))
        if rows:
            z = round(min([z] + [.88 * w / T.width(s, 'strong', 100, -.022) * 100 for s in rows]))
            for i, s in enumerate(rows): T.line(a, s, w / 2, (170 if len(rows) > 1 else 200) + i * z * 1.03, 'strong', z, -.022, tuple(float(v) for v in ink(K.W[F[face]]['room'])), 'c')
        jpg(os.path.join(out, name + '.jpg'), np.clip(T.grain(a, 3, .8) + .5, 0, 255).astype(np.uint8), 96); print(name, flush=True)
    p('cat-1', 'Library', ['Find the cat.'])
    p('cat-2', 'Library', R=1250, at=.36 - .42j)
    p('cat-3', 'MorningPaper', ['And this one?'])
    p('cat-4', 'MorningPaper', R=1500, at=.10 + .34j)
    for i, (f, s) in enumerate((('Silk', ['Pick your', 'cloth.']), ('Linen', ['Linen.']), ('Tartan', ['Tartan.']), ('Camel', ['Camel.']), ('Corduroy', ['Corduroy.']))): p(f'cloth-{i + 1}', f, s)
    for i, (f, s) in enumerate((('SeaWindow', ['Where are', 'you today?']), ('Lido', ['In the pool.']), ('Observatory', ['In the sun.']), ('StoneGarden', ['In the garden.']), ('Saturn', ['Far away.']))): p(f'place-{i + 1}', f, s)


if __name__ == '__main__': main(*sys.argv[1:4])
