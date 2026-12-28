"""ads.kits: all still pictures of one day from one JSON file, ads/kits/<name>.json.

{"name": "midnight", "clock": "01:50:18", "pictures": [
   {"n": "mood", "size": "post", "face": "Abyss", ...all keys of a shot (ads/stories/HOW.md), only fixed numbers...,
    "zoom": 1, "words": {"at": "top", "lines": ["Some things only wake", "in the dark."], "small": "Night Watch"}, "clean": true}]}

Out: <kit>-<n>.jpg, and with "clean": true also <kit>-<n>-clean.jpg (the same picture without words).
On the laptop, after each new face or time:  python ads/kits.py need <kit> "D:/.../_work/wardrobe/faces"
"""
import glob, json, os, sys
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, H)
import story

SIZES = {'post': (1080, 1440), 'story': (1080, 1920), 'pin': (1000, 1500), 'wide': (1200, 628), 'square': (1200, 1200), 'tall': (1200, 1500)}
ZOOM = {'wide': .55, 'square': .92}
MINE = ('n', 'size', 'zoom', 'words', 'clean')


def kits(): return [json.load(open(p, encoding='utf-8')) for p in sorted(glob.glob(os.path.join(H, 'kits', '*.json')))]


def state(K, p):
    n = f"kit-{K['name']}-{p['n']}"
    story.GIVEN[n] = {'name': n, 'length': 1, 'style': K.get('style', 2), 'clock': K.get('clock', '10:08:36'), 'date': K.get('date', '2026-06-17'),
                      'shots': [{'from': 0, 'to': 1, **{k: v for k, v in p.items() if k not in MINE}}]}
    st = story.scene(n, 0)
    st['cam']['lens'] *= p.get('zoom', 1) * ZOOM.get(p.get('size', 'post'), 1)
    return n, (st, *SIZES[p.get('size', 'post')])


def stills(): return dict(state(K, p) for K in kits() for p in K['pictures'])


def side(img, w, k):
    """A soft dark veil from the left edge to nothing at w."""
    import numpy as np
    v = np.clip((w - np.arange(img.shape[1], dtype=np.float32)) / w, 0, 1)
    img *= (1 - k * v * v * (3 - 2 * v))[None, :, None]


def write(img, w):
    """top: head at the top, name at the foot. left: head at the left, in the middle of the height."""
    import cards, words as T
    W, Hh = img.shape[1], img.shape[0]
    L, small = w.get('lines', []), w.get('small')
    at = w.get('at', 'top')
    if at == 'top':
        s = min(w.get('px', .078) * W, *(.86 * W / T.width(x, 'head', 100) * 100 for x in L)) if L else 0
        y = w.get('y', .108 if Hh > 1.2 * W else .118) * Hh + (.045 * Hh if Hh > 1.7 * W else 0)
        T.shade(img, .02 * Hh, y + len(L) * s * 1.18 + (.16 if small else .12) * Hh, w.get('veil', .9))
        for i, x in enumerate(L): T.line(img, x, W / 2, y + i * s * 1.16, 'head', s, .002, T.IVORY)
        if small: T.line(img, small, W / 2, y + (len(L) - 1) * s * 1.16 + .058 * W, 'text', .031 * W, .02, T.IVORY, alpha=.88)
        if not w.get('foot', True) or Hh < 1.2 * W or Hh > 1.7 * W: return      # square and story: the place shows our name beside the picture, and the watch needs the room
        T.shade(img, Hh, Hh * .84, .86)
        T.line(img, 'DIALED', W / 2 + 5, Hh - (.062 if Hh < 1.7 * W else .15) * Hh, 'mark', .0305 * W, .30, T.IVORY)
    else:
        x0 = .062 * W
        s = min(w.get('px', .098 if Hh > .9 * W else .060) * W, *(w.get('room', .44) * W / T.width(x, 'head', 100) * 100 for x in L))
        side(img, w.get('veil_w', .56) * W, w.get('veil', .8))
        y = Hh * w.get('y', .5) - (len(L) - 1) * s * .58
        for i, x in enumerate(L): T.line(img, x, x0, y + i * s * 1.16, 'head', s, .002, T.IVORY, align='l')
        y += (len(L) - 1) * s * 1.16
        if small: T.line(img, small, x0, y + s * .78, 'text', .0195 * W if Hh < .9 * W else .028 * W, .02, T.IVORY, align='l', alpha=.86)
        T.line(img, 'DIALED', x0, Hh - .085 * Hh, 'mark', .0195 * W if Hh < .9 * W else .0305 * W, .30, T.IVORY, align='l')


def cards(src, out):
    import cv2, numpy as np, words as T
    for K in kits():
        for p in K['pictures']:
            n, (W, Hh) = f"kit-{K['name']}-{p['n']}", SIZES[p.get('size', 'post')]
            f = os.path.join(src, n + '.png')
            if not os.path.exists(f): continue
            im = cv2.cvtColor(cv2.imread(f), cv2.COLOR_BGR2RGB)
            if im.shape[1] != W: im = cv2.resize(im, (W, Hh), interpolation=cv2.INTER_CUBIC)
            im = T.bloom(im.astype(np.float32), .22 if p.get('night') else .10, max(W, Hh))
            for name, word in ((n[4:], p.get('words')), (n[4:] + '-clean', None)):
                if name.endswith('-clean') and not (p.get('clean') and p.get('words')): continue
                a = im.copy()
                if word: write(a, word)
                cv2.imwrite(os.path.join(out, name + '.jpg'), cv2.cvtColor(np.clip(T.grain(a, 3, 1.2) + .5, 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 96])
                print(name, W, Hh)


if __name__ == '__main__' and sys.argv[1] == 'need':
    import need
    K = next(k for k in kits() if k['name'] == sys.argv[2])
    need.films([state(K, p)[1][0] for p in K['pictures']], sys.argv[3])
