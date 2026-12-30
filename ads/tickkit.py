"""ads.tickkit: the still pictures of the day "Sound on", from the same still watches as the film. python ads/tickkit.py <still pictures> <out>"""
import os, sys
import cv2
import numpy as np
import shots
import tick as K, cut_tick as C, words as T
from cut_pop import write, INK
from cut_story import jpg

LEAN = (-5, 4, -3, 5, -4, 4, -5, 3)
NICE = (1.05, 39.5, .1, 6.0, 3.4, .0, .95, 4.0)          # seconds after its start: the moment that looks best


def here(a): return lambda i, n, t: (1, 0, 0, 1, a)
def slope(n, z, a): return lambda i, m, t: (1, 0, np.sin(np.radians(a)) * (i - (n - 1) / 2) * z * .5, 1, a)


def big(src, n, words=None, size=190, y=452):
    """The film picture of watch n, 1080 x 1920. words: lines, or one sound."""
    S = K.CALM if n == 20 else K.SHOTS[n]; im = C.shot(src, 'tick', n, S['clock'] + (1.2 if n == 20 else NICE[n]), 1080, 1920); im = T.bloom(im.astype(np.float32), .05, 1080); a = im.copy()
    if isinstance(words, str): write(a, words, 540, y, round(size * (.9 if len(words) > 6 else 1)), INK, slope(len(words), size, LEAN[n % 8]), 0)
    elif words: [write(a, s, 540, y + i * size * 1.05, size, INK, here(0), 0) for i, s in enumerate(words)]
    return a


def small(src, n, w, h, word=None, size=66, y=None):
    im = C.shot(src, 'tickw', n, K.SHOTS[n]['clock'] + NICE[n], round(h * 1.125), h); x = (im.shape[1] - w) // 2; im = T.bloom(im[:, x:x + w].astype(np.float32), .05, w)
    if word: write(im, word, w / 2, y or .13 * h, size, INK, slope(len(word), size, LEAN[n]), 0)
    return im


def main(src, out):
    os.makedirs(out, exist_ok=True); W = [s['word'] for s in K.SHOTS]
    def save(name, a, w, h): a = cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA if a.shape[1] > w else cv2.INTER_CUBIC) if a.shape[1] != w else a; jpg(os.path.join(out, name + '.jpg'), np.clip(T.grain(a, 3, .9) + .5, 0, 255).astype(np.uint8), 96); print(name, w, h)
    post = lambda a: a[250:1690]
    save('1-1', post(big(src, 20, ['Read this', 'out loud.'], 158, 426)), 1080, 1440)
    for n in range(8): save(f'1-{n + 2}', post(big(src, n, W[n])), 1080, 1440)
    save('2-1', np.vstack([np.hstack([small(src, n + k, 540, 480, W[n + k], 70, 66) for k in (0, 1)]) for n in (0, 2, 4)]), 1080, 1440)
    save('3-1', post(big(src, 20, ['On your wrist,', 'it is silent.'], 144, 432)), 1080, 1440)
    for w in (0, 1):
        t = ' with words' if w else ''; q = lambda n: W[n] if w else None
        save('google-wide' + t, np.hstack([small(src, n, 600, 628, q(n), 92, 84) for n in (1, 3)]), 1200, 628)
        save('google-square' + t, np.vstack([np.hstack([small(src, n + k, 600, 600, q(n + k), 84, 80) for k in (0, 1)]) for n in (0, 2)]), 1200, 1200)
        save('google-tall' + t, big(src, 4, q(4))[290:1640], 1200, 1500)
    save('story', big(src, 0, ['Sound on.'], 190, 452), 1080, 1920); save('pin', big(src, 6, W[6])[230:1850], 1000, 1500)


if __name__ == '__main__': main(*sys.argv[1:3])
