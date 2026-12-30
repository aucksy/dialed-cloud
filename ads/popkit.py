"""ads.popkit: the still pictures of the bright day, in the same rooms as ads/pop.py. Out: pop-<n>.jpg and pop-<n>-clean.jpg (no words)."""
import os
import shots
import pop as P
from pop import YELLOW, RED, GREEN, PINK, SKY, ORANGE, VIOLET, COBALT, LILAC, CORAL, SILVER, WARM, DARK

CREAM = '#fff1dc'
SIZES = {'post': (1080, 1440), 'story': (1080, 1920), 'pin': (1000, 1500), 'wide': (1200, 628), 'square': (1200, 1200), 'tall': (1200, 1500)}
# name, form, face, settings, room, strap, metal, lean of the hand, turn, distance, words, small words
K = [('1a', 'post', 'Donut', {}, YELLOW, '#ff7ab8', SILVER, 16, -8, 7.7, ['Strawberry.'], None), ('1b', 'post', 'Donut', {'look': 1}, '#ffd9a8', '#6b3a1e', WARM, -14, 8, 7.7, ['Chocolate.'], None),
     ('1c', 'post', 'Donut', {'look': 2}, CORAL, '#5fbdf6', SILVER, 14, -8, 7.7, ['Blueberry.'], None), ('1d', 'post', 'Donut', {'look': 3}, LILAC, '#8bc34a', SILVER, 0, 7, 7.7, ['Pistachio.'], None),
     ('2', 'post', 'Buddy', {}, SKY, '#ff7a1a', SILVER, 12, -9, 7.7, ['Someone', 'missed you.'], None),
     ('3a', 'post', 'Buddy', {'look': 2}, PINK, '#e8459a', SILVER, -10, 8, 8.3, ['How do you', 'feel today?'], None), ('3b', 'post', 'Velodrome', {}, RED, '#a80f18', DARK, 8, -8, 7.7, ['Fast.'], None),
     ('3c', 'post', 'Palace', {'look': 3}, GREEN, '#05432e', WARM, -8, 9, 7.7, ['Fancy.'], None), ('3d', 'post', 'Lightning', {'look': 3}, ORANGE, '#e06a00', DARK, 0, -7, 7.7, ['Fierce.'], None),
     ('3e', 'post', 'Tunnel', {'look': 2}, VIOLET, '#3c10b4', DARK, 6, 8, 7.7, ['Funky.'], None),
     ('google-wide', 'wide', 'Donut', {}, YELLOW, '#ff7ab8', SILVER, 16, -10, 6.6, ['How do', 'you feel', 'today?'], None), ('google-square', 'square', 'Tunnel', {'look': 2}, VIOLET, '#3c10b4', DARK, 6, 8, 9.0, ['A face for', 'every mood.'], None),
     ('google-tall', 'tall', 'Aloft', {}, SKY, '#f4efe6', SILVER, 0, -8, 8.2, ['One tap.', 'New mood.'], None), ('story', 'story', 'Buddy', {'look': 2}, PINK, '#e8459a', SILVER, -12, 9, 7.6, ['How do you', 'feel today?'], None),
     ('pin', 'pin', 'Palace', {'look': 3}, GREEN, '#05432e', WARM, -8, 9, 8.2, ['Feeling', 'fancy?'], None)]


def state(k):
    n, form, face, conf, room, strap, metal, tilt, yaw, dist, lines, small = k
    W, H = SIZES[form]; two = len(lines) > 1
    st = P.scene([(0, face, conf, room, strap, metal)], 20, max(W, 1200), dist=dist, shift=(0, 0))
    st['watch'] = st['disc'] = dict(at=(0, 0, 0), yaw=yaw, pitch=-2, about=(0, 0, -.2)); st['move'] = None; st['dial'].update(tilt=tilt, time='10:08:31')
    low = {'post': .175 if two else .13, 'story': .10, 'pin': .20, 'square': .150, 'tall': .165, 'wide': 0}[form]
    st['cam'] = {**st['cam'], 'el': 5, 'shift': (.222 if form == 'wide' else 0, -low), 'lens': 85 * {'wide': .55, 'square': .92}.get(form, 1)}
    return st, W, H


def stills(): return {'kit-pop-' + k[0]: state(k) for k in K}


def cards(src, out):
    import cv2, numpy as np, words as T
    from cut_pop import write, ink, read, jpg
    here = lambda i, n, t: (1, 0, 0, 1, 0)
    for k in K:
        n, form, room, strap, lines = k[0], k[1], k[4], k[5], k[10]; W, H = SIZES[form]; f = os.path.join(src, f'kit-pop-{n}.png')
        if not os.path.exists(f): continue
        im = cv2.cvtColor(cv2.imread(f), cv2.COLOR_BGR2RGB); im = cv2.resize(im, (W, H), interpolation=cv2.INTER_CUBIC) if im.shape[1] != W else im
        im = T.bloom(im.astype(np.float32), .06, max(W, H)); a = im.copy()
        if form == 'wide':
            z = min(150, .40 * W / max(T.width(s, 'strong', 100, -.022) for s in lines) * 100)
            for i, s in enumerate(lines): write(a, s, 70, H * .5 + (i - (len(lines) - 1) / 2) * z * 1.02 + z * .34 - 14, round(z), ink(room), here, 0, align='l')
            write(a, 'DIALED', 74, H - 44, 26, ink(room), here, 0, k='mark', track=.26, align='l')
        else:
            z = min((.235 if len(lines) == 1 else .132 if form == 'square' else .158) * W, .86 * W / max(T.width(s, 'strong', 100, -.022) for s in lines) * 100); y = {'post': .205 if len(lines) == 1 else .145, 'story': .225, 'pin': .135, 'square': .132, 'tall': .15}[form] * H
            for i, s in enumerate(lines): write(a, s, W / 2, y + i * z * 1.03, round(z), ink(room), here, 0)
            if form in ('post', 'pin', 'tall'): write(a, 'DIALED', W / 2, H - .034 * H, round(.034 * W), ink(strap), here, 0, k='mark', track=.26)      # on the strap, like the name of its maker
        for name, x in ((n, a), (n + '-clean', im)): jpg(os.path.join(out, f'pop-{name}.jpg'), np.clip(T.grain(x, 3, .9) + .5, 0, 255).astype(np.uint8), 96)
        print('pop', n, W, H)


if __name__ == '__main__':
    import sys
    cards(*sys.argv[1:3])
