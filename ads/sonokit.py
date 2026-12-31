"""ads.sonokit: the still pictures of the day "Sound on", from the watches and dials of the film: each watch at the moment of its sound.
python ads/sonokit.py <plates> <dials> <out>"""
import os, sys
import cv2
import numpy as np
import cut_sono as C, beat as B, words as T
from cut_pop import write, INK
from cut_story import jpg

LEAN = (-5, 4, -3, 5, -4, 4, -5, 3)
WORD = [q['word'] for q in B.FACES]
AT = [[h for h in B.hits(q['k']) if h >= q['a']][0] for q in B.FACES] + [B.QUIET + 1.2]; AT[0] = .79; AT[2] = 5.6; AT[7] = 16.0


def here(a): return lambda i, n, t: (1, 0, 0, 1, a)
def slope(n, z, a): return lambda i, m, t: (1, 0, np.sin(np.radians(a)) * (i - (n - 1) / 2) * z * .5, 1, a)


def pic(P, D, n, w, h, x, y, R, words=None, size=190, wy=190):
    """the watch n in a picture w x h; words: one sound, or a list of lines"""
    a = T.bloom(C.shot(P, D, n, AT[n], w, h, x, y, R).astype(np.float32), .05, w)
    if isinstance(words, str): write(a, words, x, wy, size, INK, slope(len(words), size, LEAN[n % 8]), 0)
    elif words: [write(a, s, x, wy + i * size * 1.05, size, INK, here(0), 0) for i, s in enumerate(words)]
    return a


def main(P, D, out):
    os.makedirs(out, exist_ok=True)
    def save(name, a): jpg(os.path.join(out, name + '.jpg'), np.clip(T.grain(a.astype(np.float32), 3, .9) + .5, 0, 255).astype(np.uint8), 96); print(name, a.shape[1], a.shape[0], flush=True)
    big = lambda n, w=None, s=None, wy=190: pic(P, D, n, 1080, 1440, 540, 840, 438, w, s or (190 if len(w or '') < 6 else 168), wy)
    save('1-1', big(8, ['Read this', 'out loud.'], 132, 118))
    for n in range(8): save(f'1-{n + 2}', big(n, WORD[n]))
    t = [pic(P, D, n, 360, 480, 180, 280, 150, WORD[n], 66, 62) for n in range(8)]; m = np.empty((480, 360, 3), np.float32); m[:] = C.wall(P, 8)
    for i, s in enumerate(('Which', 'sound is', 'yours?')): write(m, s, 180, 152 + i * 82, 78, INK, here(0), 0)
    t.insert(4, m); save('2-1', np.vstack([np.hstack(t[i:i + 3]) for i in (0, 3, 6)]))
    save('3-1', big(8, ['On your wrist,', 'it is silent.'], 128, 125))
    for w in (0, 1):
        e = ' with words' if w else ''; q = lambda n: WORD[n] if w else None
        save('google-wide' + e, np.hstack([pic(P, D, n, 600, 628, 300, 372, 226, q(n), 92, 78) for n in (0, 4)]))
        save('google-square' + e, np.vstack([np.hstack([pic(P, D, n + k, 600, 600, 300, 356, 216, q(n + k), 80, 80) for k in (0, 1)]) for n in (0, 4)]))
        save('google-tall' + e, pic(P, D, 6, 1200, 1500, 600, 880, 486, q(6), 186, 190))
    save('story', pic(P, D, 0, 1080, 1920, 540, 1090, 438, ['Sound on.'], 190, 440)); save('pin', pic(P, D, 7, 1000, 1500, 500, 880, 410, WORD[7], 190, 220))


if __name__ == '__main__': main(*sys.argv[1:4])
