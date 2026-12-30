"""ads.wheelkit: the still pictures of the day "Pause anywhere", from the same still watch as the film. python ads/wheelkit.py <still pictures> <out>"""
import os, sys
import cv2
import numpy as np
import shots
import wheel as K, cut_wheel as C, words as T
from cut_pop import write, INK, WHITE
from cut_story import jpg

I = {f: (n - K.FIRST) % len(K.WISH) for n, (_, f, _) in enumerate(K.WISH)}; SAY = {f: s for s, f, _ in K.WISH}
still = lambda i, n, t: (1, 0, 0, 1, 0)


def pic(src, face, w, h, z=.95, cy=None, night=False, name='wheel', cx=None):
    """One watch, w x h. z: how near (1 = the film), cy: where the middle of the dial stands."""
    t = 17.3 if night else 10.0; s = C.scene(src, t, name, lambda s: C.dial(I[face], t, s)); W0, H0 = K.SIZE[name]; X, Y = (K.XW * 1.5, K.HW * .75) if name == 'wheelw' else (K.CX * 1.5, K.CY * 1.5); k = z * w / W0 if name == 'wheelw' else z * w / 1620
    im = cv2.warpAffine(s, np.float32([[k, 0, (w / 2 if cx is None else cx) - k * X], [0, k, (h / 2 if cy is None else cy) - k * Y]]), (w, h), flags=cv2.INTER_AREA if k < .8 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    return T.bloom(np.clip(im, 0, 255).astype(np.float32), .05, w)


def fit(s, z, w): return round(min(z, .90 * w / T.width(s, 'strong', 100, -.022) * 100))


def main(src, out, only=''):
    os.makedirs(out, exist_ok=True)
    def save(name, a):
        if only and name not in only.split(','): return
        jpg(os.path.join(out, name + '.jpg'), np.clip(T.grain(a, 3, .9) + .5, 0, 255).astype(np.uint8), 96); print(name, a.shape[1], a.shape[0])
    def post(face, words, night=False, y=150, z=158, cy=850):
        a = pic(src, face, 1080, 1440, .94, cy, night)
        for i, s in enumerate(words): write(a, s, 540, y + i * z * 1.02, fit(s, z, 1080), WHITE if night else INK, still, 0)
        return a
    save('1-1', post('Fluff', ['Pick a number,', '2 to 8.'], z=138, y=166, cy=900))
    for n, f in enumerate(('Harbor', 'Elixir', 'Midnight', 'Canyon', 'Whale', 'Lantern', 'Disco')): save(f'1-{n + 2}', post(f, [SAY[f]], f == 'Disco', y=164))
    save('2-1', post('Aperture', ['Look closer.'], y=164))
    q = []
    for f in ('FirstSnow', 'Zip', 'Insomnia', 'Giant'): a = pic(src, f, 540, 720, .94, 440); write(a, SAY[f], 270, 78, fit(SAY[f], 78, 540), INK, still, 0); q.append(a)
    save('3-1', np.vstack([np.hstack(q[:2]), np.hstack(q[2:])]))
    for w in (0, 1):
        t = ' with words' if w else ''; a = pic(src, 'Fluff', 1200, 628, 1.0, None, name='wheelw', cx=846)
        if w: [write(a, s, 64, 232 + i * 92, 84, INK, still, 0, align='l') for i, s in enumerate(('One tap.', 'New mood.'))]
        save('google-wide' + t, a)
        a = pic(src, 'Harbor', 1200, 1200, 1.68 if w else 1.92, 712 if w else None, name='wheelw'); write(a, 'Book the trip.', 600, 146, 124, INK, still, 0) if w else None; save('google-square' + t, a)
        a = pic(src, 'Disco', 1200, 1500, .94, 880 if w else 750, True); write(a, 'Dance.', 600, 190, 200, WHITE, still, 0) if w else None; save('google-tall' + t, a)
    a = pic(src, 'Midnight', 1080, 1920, .945, 1096); write(a, SAY['Midnight'], 540, 424, fit(SAY['Midnight'], 150, 1080), INK, still, 0); save('story', a)
    a = pic(src, 'Canyon', 1000, 1500, .94, 890); write(a, SAY['Canyon'], 500, 190, fit(SAY['Canyon'], 150, 1000), INK, still, 0); save('pin', a)


if __name__ == '__main__': main(*sys.argv[1:4])
